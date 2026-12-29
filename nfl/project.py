"""Step 1: the projection, walk-forward by season, scored only on seasons it never trained on.

Projection = volume x efficiency, three models multiplied together:
    snaps                      (how much he plays)
  x opportunities per snap     (pass attempts, carries or targets per snap)
  x yield per opportunity      (yards per attempt / carry / target, catches per target)
and, as a second opinion, one "direct" model that predicts the stat itself from the same inputs.
`blend` is the plain average of the two. Which of the three is used is CHOSEN on 2018-2020 and
then JUDGED on 2021 onward, so the judged seasons had no say in the choice.

Walk-forward: to project season S the models are trained on every season before S, nothing else.
Model settings are fixed here, up front; they were not tuned on any scored season.

    python nfl/project.py            # both views; writes nfl/data/oos_<view>.parquet and docs/STEP1_RESULTS.md
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nfl import features as F  # noqa: E402
from nfl import load  # noqa: E402

DOCS = Path(__file__).resolve().parent / "docs"
FIRST_TEST = 2018                 # five seasons (2013-2017) of training before the first scored one
SELECT_SEASONS = (2018, 2019, 2020)   # used to pick chain / direct / blend
PARAMS = dict(objective="regression", n_estimators=400, learning_rate=0.03, num_leaves=15,
              min_child_samples=80, subsample=0.8, subsample_freq=1, colsample_bytree=0.7,
              reg_lambda=5.0, verbose=-1, n_jobs=4, random_state=7)

# stat -> the box-score column, the opportunity it is built from, and who it applies to
STATS = {
    "pass_yds": dict(y="passing_yards", opp="attempts", short="pass_yds", pos=("QB",)),
    "rush_yds": dict(y="rushing_yards", opp="carries", short="rush_yds", pos=("QB", "RB")),
    "rec_yds": dict(y="receiving_yards", opp="targets", short="rec_yds", pos=("RB", "WR", "TE")),
    "receptions": dict(y="receptions", opp="targets", short="rec", pos=("RB", "WR", "TE")),
}
LABEL = {"pass_yds": "Passing yards", "rush_yds": "Rushing yards", "rec_yds": "Receiving yards",
         "receptions": "Receptions"}


def scored_population(df: pd.DataFrame, stat: str) -> pd.Series:
    """Roughly who a book posts a line for. Fixed before any result was looked at.

    Passing: the named starting quarterback. Rushing: backs averaging 8+ carries coming in, and
    starting quarterbacks averaging 4+. Receiving and receptions: anyone averaging 4+ targets.
    All need 3+ career games, and regular season only (playoffs are reported on their own).
    """
    base = (df.p_games_career >= 3) & ~df.future
    if stat == "pass_yds":
        return base & (df.position_group == "QB") & (df.is_starting_qb == 1)
    if stat == "rush_yds":
        rb = (df.position_group == "RB") & (df.p_car_ewm8 >= 8)
        qb = (df.position_group == "QB") & (df.is_starting_qb == 1) & (df.p_car_ewm8 >= 4)
        return base & (rb | qb)
    return base & df.position_group.isin(("RB", "WR", "TE")) & (df.p_tgt_ewm8 >= 4)


def baselines(df: pd.DataFrame, stat: str) -> dict[str, pd.Series]:
    s = STATS[stat]["short"]
    season = df[f"p_{s}_s2d"].fillna(df[f"p_{s}_ewm8"])     # first game of a season: fall back to form
    return {"season_avg": season, "last5_avg": df[f"p_{s}_l5"]}


def fit(X: pd.DataFrame, y: pd.Series, w: pd.Series | None = None) -> lgb.LGBMRegressor:
    m = lgb.LGBMRegressor(**PARAMS)
    m.fit(X, y, sample_weight=w)
    return m


def train_models(train: pd.DataFrame, feats: list[str]) -> dict:
    """Every model needed to project one season, trained on `train` only."""
    out = {}
    tr = train[train.offense_snaps.notna()]
    out["snaps"] = fit(tr[feats], tr.offense_snaps)
    for stat, cfg in STATS.items():
        pos = tr[tr.position_group.isin(cfg["pos"])]
        opp = cfg["opp"]
        if f"rate_{opp}" not in out:                       # targets per snap is shared by two stats
            r = pos[pos.offense_snaps > 0]
            out[f"rate_{opp}"] = fit(r[feats], r[opp] / r.offense_snaps, r.offense_snaps)
        e = pos[pos[opp] > 0]
        out[f"eff_{stat}"] = fit(e[feats], e[cfg["y"]] / e[opp], e[opp])
        out[f"direct_{stat}"] = fit(pos[feats], pos[cfg["y"]])
    return out


def predict(models: dict, test: pd.DataFrame, feats: list[str]) -> pd.DataFrame:
    X = test[feats]
    out = pd.DataFrame(index=test.index)
    out["snaps_hat"] = np.clip(models["snaps"].predict(X), 0, None)
    for stat, cfg in STATS.items():
        rate = np.clip(models[f"rate_{cfg['opp']}"].predict(X), 0, None)
        eff = models[f"eff_{stat}"].predict(X)
        out[f"{stat}_chain"] = out.snaps_hat * rate * eff
        out[f"{stat}_direct"] = models[f"direct_{stat}"].predict(X)
        out[f"{stat}_blend"] = (out[f"{stat}_chain"] + out[f"{stat}_direct"]) / 2
        applies = test.position_group.isin(cfg["pos"]).values
        for k in ("chain", "direct", "blend"):
            out.loc[~applies, f"{stat}_{k}"] = np.nan
    return out


def walk_forward(df: pd.DataFrame, view: str, first: int = FIRST_TEST, verbose: bool = True) -> pd.DataFrame:
    feats = F.feature_list(view)
    done = df[~df.future]
    parts = []
    for s in sorted(x for x in done.season.unique() if x >= first):
        t = time.time()
        models = train_models(done[done.season < s], feats)
        test = done[done.season == s]
        parts.append(predict(models, test, feats))
        if verbose:
            print(f"  {view} {s}: trained on {int((done.season < s).sum()):,} rows, scored {len(test):,} ({time.time() - t:.0f}s)", flush=True)
    return pd.concat(parts)


def mae(a, b) -> float:
    return float(np.mean(np.abs(np.asarray(a) - np.asarray(b))))


def boot_gain(y, model, base, games, n=1000, seed=11) -> tuple[float, float, float]:
    """Mean gain (baseline miss minus model miss) and a 95% range, resampling whole games."""
    d = np.abs(np.asarray(y) - np.asarray(base)) - np.abs(np.asarray(y) - np.asarray(model))
    codes, _ = pd.factorize(np.asarray(games))
    k = codes.max() + 1
    sums, cnts = np.bincount(codes, d, k), np.bincount(codes, minlength=k)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, k, size=(n, k))
    g = sums[pick].sum(1) / cnts[pick].sum(1)
    return float(d.mean()), float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))


def scorecard(df: pd.DataFrame, oos: dict[str, pd.DataFrame]) -> str:
    L = []
    judged = sorted(s for s in df.loc[oos["fri"].index, "season"].unique() if s not in SELECT_SEASONS)
    reg = df.game_type == "REG"

    # 1) choose the variant on the selection seasons, final-injury-report view
    L += ["## Which projection is used (chosen on %d-%d only)" % (SELECT_SEASONS[0], SELECT_SEASONS[-1]), "",
          "Average miss per player-game (mean absolute error). Final-injury-report view.", "",
          "| Stat | volume x efficiency | direct | blend of the two | chosen |", "|---|---|---|---|---|"]
    chosen = {}
    p = oos["fri"]
    for stat, cfg in STATS.items():
        m = scored_population(df, stat) & reg & df.season.isin(SELECT_SEASONS) & df.index.isin(p.index)
        y = df.loc[m, cfg["y"]]
        r = {k: mae(y, p.loc[m, f"{stat}_{k}"]) for k in ("chain", "direct", "blend")}
        chosen[stat] = min(r, key=r.get)
        L.append(f"| {LABEL[stat]} | {r['chain']:.2f} | {r['direct']:.2f} | {r['blend']:.2f} | {chosen[stat]} |")

    # 2) judged seasons
    for view, title in (("fri", "after the final injury report"), ("ina", "after the inactive list (about 90 minutes before kick-off)")):
        p = oos[view]
        L += ["", f"## Judged seasons, {title}", "",
              "| Season | Stat | Player-games | Model | Season avg | Last-5 avg |", "|---|---|---|---|---|---|"]
        for s in judged:
            for stat, cfg in STATS.items():
                m = scored_population(df, stat) & reg & (df.season == s) & df.index.isin(p.index)
                y = df.loc[m, cfg["y"]]
                b = baselines(df.loc[m], stat)
                L.append(f"| {s} | {LABEL[stat]} | {int(m.sum()):,} | {mae(y, p.loc[m, f'{stat}_{chosen[stat]}']):.2f} | "
                         f"{mae(y, b['season_avg']):.2f} | {mae(y, b['last5_avg']):.2f} |")
        L += ["", f"Pooled over {judged[0]}-{judged[-1]} ({title}). Gain = the average's miss minus the model's; "
                  "the range is 95%, resampling whole games.", "",
              "| Stat | Player-games | Model | Season avg | Last-5 avg | Gain on season avg | Gain on last-5 avg | Seasons model beat both |",
              "|---|---|---|---|---|---|---|---|"]
        rows = [(LABEL[s], s, pd.Series(True, index=df.index)) for s in STATS]
        rows.insert(1, ("Passing yards, established starters only (20+ attempts a game coming in)", "pass_yds",
                        df.p_att_ewm8 >= 20))
        for label, stat, extra in rows:
            cfg = STATS[stat]
            m = scored_population(df, stat) & extra & reg & df.season.isin(judged) & df.index.isin(p.index)
            y, pred = df.loc[m, cfg["y"]], p.loc[m, f"{stat}_{chosen[stat]}"]
            b = baselines(df.loc[m], stat)
            g1 = boot_gain(y, pred, b["season_avg"], df.loc[m, "game_id"])
            g2 = boot_gain(y, pred, b["last5_avg"], df.loc[m, "game_id"])
            wins = 0
            for s in judged:
                ms = m & (df.season == s)
                bs = baselines(df.loc[ms], stat)
                e = mae(df.loc[ms, cfg["y"]], p.loc[ms, f"{stat}_{chosen[stat]}"])
                wins += e < min(mae(df.loc[ms, cfg["y"]], bs["season_avg"]), mae(df.loc[ms, cfg["y"]], bs["last5_avg"]))
            L.append(f"| {label} | {int(m.sum()):,} | {mae(y, pred):.2f} | {mae(y, b['season_avg']):.2f} | "
                     f"{mae(y, b['last5_avg']):.2f} | {g1[0]:+.2f} ({g1[1]:+.2f} to {g1[2]:+.2f}) | "
                     f"{g2[0]:+.2f} ({g2[1]:+.2f} to {g2[2]:+.2f}) | {wins} of {len(judged)} |")

    # 3) what the inactive list is worth over the final injury report
    L += ["", "## What waiting for the inactive list is worth", "",
          f"Same player-games, {judged[0]}-{judged[-1]}: miss with the final injury report minus miss with the inactive list.", "",
          "| Stat | Miss, injury report | Miss, inactive list | Gain from waiting (95% range) |", "|---|---|---|---|"]
    for stat, cfg in STATS.items():
        m = scored_population(df, stat) & reg & df.season.isin(judged) & df.index.isin(oos["fri"].index)
        y = df.loc[m, cfg["y"]]
        a, b = oos["fri"].loc[m, f"{stat}_{chosen[stat]}"], oos["ina"].loc[m, f"{stat}_{chosen[stat]}"]
        g = boot_gain(y, b, a, df.loc[m, "game_id"])
        L.append(f"| {LABEL[stat]} | {mae(y, a):.2f} | {mae(y, b):.2f} | {g[0]:+.3f} ({g[1]:+.3f} to {g[2]:+.3f}) |")

    # 4) snaps and playoffs
    p = oos["fri"]
    m = df.position_group.isin(("RB", "WR", "TE")) & (df.p_snaps_ewm8 >= 15) & (df.p_games_career >= 3) & reg & \
        df.season.isin(judged) & df.index.isin(p.index) & df.offense_snaps.notna() & df.p_snaps_l5.notna() & df.p_snaps_last.notna()
    L += ["", "## The snaps model on its own", "",
          f"Backs, receivers and tight ends averaging 15+ snaps coming in, {judged[0]}-{judged[-1]}, {int(m.sum()):,} player-games.", "",
          "| Model | Season avg | Last-5 avg | Last game |", "|---|---|---|---|",
          f"| {mae(df.loc[m, 'offense_snaps'], p.loc[m, 'snaps_hat']):.2f} | "
          f"{mae(df.loc[m, 'offense_snaps'], df.loc[m, 'p_snaps_s2d'].fillna(df.loc[m, 'p_snaps_ewm8'])):.2f} | "
          f"{mae(df.loc[m, 'offense_snaps'], df.loc[m, 'p_snaps_l5']):.2f} | {mae(df.loc[m, 'offense_snaps'], df.loc[m, 'p_snaps_last']):.2f} |"]
    L += ["", "## Playoffs (not in the tables above)", "",
          f"Playoff games {judged[0]}-{judged[-1]}, final-injury-report view. Small samples: read the range, not the point.", "",
          "| Stat | Player-games | Model | Season avg | Last-5 avg | Gain on the better average (95% range) |", "|---|---|---|---|---|---|"]
    for stat, cfg in STATS.items():
        m = scored_population(df, stat) & ~reg & df.season.isin(judged) & df.index.isin(p.index)
        if m.sum() < 30:
            L.append(f"| {LABEL[stat]} | {int(m.sum())} | too few to say | | | |")
            continue
        y, pred = df.loc[m, cfg["y"]], p.loc[m, f"{stat}_{chosen[stat]}"]
        b = baselines(df.loc[m], stat)
        best = min(b, key=lambda k: mae(y, b[k]))
        g = boot_gain(y, pred, b[best], df.loc[m, "game_id"])
        L.append(f"| {LABEL[stat]} | {int(m.sum()):,} | {mae(y, pred):.2f} | {mae(y, b['season_avg']):.2f} | "
                 f"{mae(y, b['last5_avg']):.2f} | {g[0]:+.2f} ({g[1]:+.2f} to {g[2]:+.2f}) |")
    return "\n".join(L), chosen


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="rebuild the feature table first")
    ap.add_argument("--reuse", action="store_true", help="re-score saved projections; no retraining")
    a = ap.parse_args(argv)
    fp = load.DATA / "features.parquet"
    if a.rebuild or not fp.exists():
        F.build().to_parquet(fp, index=False)
    df = pd.read_parquet(fp)
    oos = {}
    for view in F.VIEWS:
        if a.reuse:
            saved = pd.read_parquet(load.DATA / f"oos_{view}.parquet")
            idx = df.reset_index().merge(saved[["game_id", "player_id"]], on=["game_id", "player_id"])["index"]
            cols = [c for c in saved.columns if c == "snaps_hat" or c.endswith(("_chain", "_direct", "_blend"))]
            oos[view] = saved[cols].set_axis(idx.values)
            continue
        oos[view] = walk_forward(df, view)
        keep = df.loc[oos[view].index, ["game_id", "player_id", "player_display_name", "position_group", "season",
                                        "week", "game_type", "team"]]
        pd.concat([keep, oos[view]], axis=1).to_parquet(load.DATA / f"oos_{view}.parquet", index=False)
    text, chosen = scorecard(df, oos)
    stamp = pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M UTC")
    last = df[df.season == df.season.max()]
    head = (f"# Step 1 results: the projection\n\nWritten by `python nfl/project.py` on {stamp}. Data through season "
            f"{int(df.season.max())} week {int(last.week.max())}. Every figure is printed by that script.\n\n"
            "Miss = mean absolute error per player-game, in the stat's own units (yards, catches). Lower is better.\n\n")
    DOCS.mkdir(exist_ok=True)
    (DOCS / "STEP1_RESULTS.md").write_text(head + text + "\n")
    (load.DATA / "chosen.json").write_text(pd.Series(chosen).to_json())
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
