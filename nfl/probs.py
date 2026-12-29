"""Step 2: turn a projection into the chance of going over any line.

The spread of outcomes around a projection is taken from what ACTUALLY happened around earlier
out-of-sample projections of about the same size, not from an assumed bell curve. For a
projection of m, take the K earlier out-of-sample player-games whose projection was nearest to m,
rescale each of their outcomes by m / (their projection), and read probabilities straight off that
set. Yardage is lumpy and lopsided (a 60-yard catch, a zero); this copes without a formula.

Out of sample twice over: the projections in the reference set were themselves made by models
that had not seen those games (project.py), and a season is only ever priced from reference
seasons before it.

    python nfl/probs.py      # calibration tables -> nfl/docs/STEP2_RESULTS.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nfl import load  # noqa: E402
from nfl.project import FIRST_TEST, LABEL, SELECT_SEASONS, STATS, baselines, scored_population  # noqa: E402

DOCS = Path(__file__).resolve().parent / "docs"
LIVE = Path(__file__).resolve().parent / "live"
K = {"pass_yds": 500, "rush_yds": 1500, "rec_yds": 1500, "receptions": 1500}   # neighbours used
MIN_PROJ = {"pass_yds": 50.0, "rush_yds": 5.0, "rec_yds": 5.0, "receptions": 0.5}  # below this, no price
QUANTS = (0.10, 0.25, 0.50, 0.75, 0.90)


class Spread:
    """The reference set for one stat: earlier out-of-sample (projection, outcome) pairs."""

    def __init__(self, proj, actual, k: int):
        proj, actual = np.asarray(proj, float), np.asarray(actual, float)
        ok = np.isfinite(proj) & np.isfinite(actual) & (proj > 0)
        order = np.argsort(proj[ok])
        self.m, self.y, self.k = proj[ok][order], actual[ok][order], int(min(k, ok.sum()))
        if self.k < 200:
            raise ValueError(f"only {ok.sum()} reference games: too few to fit a spread")

    def _samples(self, m: np.ndarray) -> np.ndarray:
        """For each projection, its K nearest reference outcomes rescaled to that projection."""
        m = np.asarray(m, float)
        pos = np.searchsorted(self.m, m)
        lo = np.clip(pos - self.k // 2, 0, len(self.m) - self.k)
        idx = lo[:, None] + np.arange(self.k)[None, :]
        return self.y[idx] * (m[:, None] / self.m[idx])

    def prob_over(self, m, line) -> np.ndarray:
        """Chance the outcome beats the line. A tie on a whole-number line counts as half (a push)."""
        s = self._samples(m)
        line = np.asarray(line, float)[:, None]
        return (s > line).mean(1) + 0.5 * (s == line).mean(1)

    def quantiles(self, m, qs=QUANTS) -> np.ndarray:
        return np.quantile(self._samples(m), qs, axis=1).T


def half_line(x: pd.Series) -> pd.Series:
    """A stand-in line: the average, moved to the nearest .5 so there is no push."""
    return np.floor(x) + 0.5


def load_pairs(view: str) -> pd.DataFrame:
    """Scored-population player-games with the chosen projection per stat, in long form."""
    df = pd.read_parquet(load.DATA / "features.parquet")
    oos = pd.read_parquet(load.DATA / f"oos_{view}.parquet")
    chosen = json.loads((load.DATA / "chosen.json").read_text())
    df = df.merge(oos.drop(columns=["player_display_name", "position_group", "season", "week", "game_type", "team"]),
                  on=["game_id", "player_id"], how="inner")
    parts = []
    for stat, cfg in STATS.items():
        m = scored_population(df, stat)
        b = baselines(df.loc[m], stat)
        parts.append(pd.DataFrame({
            "stat": stat, "game_id": df.loc[m, "game_id"], "player_id": df.loc[m, "player_id"],
            "season": df.loc[m, "season"], "game_type": df.loc[m, "game_type"],
            "proj": df.loc[m, f"{stat}_{chosen[stat]}"], "actual": df.loc[m, cfg["y"]],
            "season_avg": b["season_avg"], "last5_avg": b["last5_avg"]}))
    return pd.concat(parts, ignore_index=True)


def price_walk_forward(pairs: pd.DataFrame) -> pd.DataFrame:
    """Price every season from the reference seasons before it. The first season has none and is skipped."""
    out = []
    for stat in STATS:
        p = pairs[(pairs.stat == stat) & (pairs.proj >= MIN_PROJ[stat])]
        for s in sorted(p.season.unique()):
            ref = p[p.season < s]
            if len(ref) < 400:
                continue
            sp = Spread(ref.proj, ref.actual, K[stat])
            cur = p[p.season == s].copy()
            cur["line"] = half_line(cur.season_avg.clip(lower=0))
            cur["p_over"] = sp.prob_over(cur.proj.values, cur.line.values)
            q = sp.quantiles(cur.proj.values)
            for i, qq in enumerate(QUANTS):
                cur[f"q{int(qq * 100)}"] = q[:, i]
            out.append(cur)
    return pd.concat(out, ignore_index=True)


def report(priced: pd.DataFrame) -> str:
    judged = priced[~priced.season.isin(SELECT_SEASONS) & (priced.game_type == "REG")]
    L = [f"Regular-season player-games {int(judged.season.min())}-{int(judged.season.max())}, each priced only from "
         "seasons before it. Stand-in line = the player's season average moved to the nearest .5 "
         "(NOT a bookmaker's line: it is only a place to test whether a stated chance comes true).", "",
         "## Do the ranges hold what they say", "",
         "| Stat | Player-games | Inside the 25%-75% range (should be 50%) | Inside the 10%-90% range (should be 80%) | Below the middle figure (should be 50%) |",
         "|---|---|---|---|---|"]
    for stat in STATS:
        j = judged[judged.stat == stat]
        L.append(f"| {LABEL[stat]} | {len(j):,} | {((j.actual >= j.q25) & (j.actual <= j.q75)).mean():.1%} | "
                 f"{((j.actual >= j.q10) & (j.actual <= j.q90)).mean():.1%} | {(j.actual < j.q50).mean():.1%} |")
    L += ["", "## Does a stated chance come true", "",
          "Each row: bets the model gave that chance of going over the stand-in line, and how often they did. "
          "The range is 95% for the observed share.", ""]
    bins = [0, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 1.0001]
    for stat in STATS:
        j = judged[judged.stat == stat]
        L += [f"### {LABEL[stat]}", "", "| Model's chance of over | Player-games | Average stated | Went over | 95% range |", "|---|---|---|---|---|"]
        cut = pd.cut(j.p_over, bins, right=False)
        for iv, grp in j.groupby(cut, observed=True):
            n, hit = len(grp), (grp.actual > grp.line).mean()
            se = np.sqrt(hit * (1 - hit) / n)
            note = "" if n >= 200 else " (too few to judge)"
            L.append(f"| {iv.left:.0%} to {min(iv.right, 1):.0%} | {n:,}{note} | {grp.p_over.mean():.1%} | {hit:.1%} | "
                     f"{max(hit - 1.96 * se, 0):.1%} to {min(hit + 1.96 * se, 1):.1%} |")
        over = (j.actual > j.line).astype(float)
        brier, flat = ((j.p_over - over) ** 2).mean(), ((over.mean() - over) ** 2).mean()
        L += ["", f"Brier score {brier:.4f} against {flat:.4f} for always quoting the overall over rate "
                  f"({over.mean():.1%}); lower is better.", ""]
    return "\n".join(L)


def main() -> int:
    DOCS.mkdir(exist_ok=True)
    text = ["# Step 2 results: probabilities\n",
            "Written by `python nfl/probs.py` on " + pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M UTC") +
            ". Every figure is printed by that script.\n"]
    for view, title in (("fri", "Final-injury-report view"), ("ina", "Inactive-list view")):
        pairs = load_pairs(view)
        if view == "fri":           # the live script prices from this file, so it is committed
            ref = pairs[["stat", "season", "proj", "actual"]].round(3)
            ref.to_csv(LIVE / "reference_fri.csv.gz", index=False)
            (LIVE / "model_choice.json").write_text((load.DATA / "chosen.json").read_text())
        priced = price_walk_forward(pairs)
        priced.to_parquet(load.DATA / f"priced_{view}.parquet", index=False)
        text += [f"# {title}\n", report(priced)]
    out = "\n".join(text)
    (DOCS / "STEP2_RESULTS.md").write_text(out + "\n")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
