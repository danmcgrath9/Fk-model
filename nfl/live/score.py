"""Score the paper projections against what happened.

For every player, game and stat, take the LATEST projection made before that game kicked off
(anything stamped at or after kick-off is ignored), and compare it with the box score. A player
who did not take a snap is void, as the bet would have been. Writes nfl/live/scorecard.csv (one
row per scored line) and nfl/live/SCORECARD.md (the summary). One unreadable file is skipped and
named, not fatal.

    python nfl/live/score.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from nfl import load  # noqa: E402
from nfl.project import LABEL, STATS  # noqa: E402

LIVE = Path(__file__).resolve().parent
MIN_TO_JUDGE = 200


def read_projections(notes: list[str]) -> pd.DataFrame:
    frames = []
    for f in sorted((LIVE / "projections").glob("*.csv")):
        try:
            frames.append(pd.read_csv(f).assign(file=f.name))
        except Exception as e:  # noqa: BLE001
            notes.append(f"skipped {f.name}: {e}")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def score(proj: pd.DataFrame, pg: pd.DataFrame) -> pd.DataFrame:
    proj = proj[proj.made_at_utc < proj.kickoff_utc]                    # ISO strings sort as times
    proj = proj.sort_values("made_at_utc").drop_duplicates(["game_id", "player_id", "stat"], keep="last")
    played = pg.set_index(["game_id", "player_id"])
    games_done = set(pg.game_id)
    proj = proj[proj.game_id.isin(games_done)].copy()
    if proj.empty:
        return proj
    key = list(zip(proj.game_id, proj.player_id))
    proj["void"] = [k not in played.index for k in key]
    actual = []
    for (gid, pid), stat in zip(key, proj.stat):
        actual.append(float(played.at[(gid, pid), STATS[stat]["y"]]) if (gid, pid) in played.index else np.nan)
    proj["actual"] = actual
    return proj


def summary(sc: pd.DataFrame, notes: list[str]) -> str:
    L = ["# NFL paper scorecard", "",
         "Written by `python nfl/live/score.py` on " + pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M UTC") +
         ". Projections committed before kick-off, scored after. No bets.", ""]
    if sc.empty:
        return "\n".join(L + ["Nothing to score yet."] + [f"- {n}" for n in notes])
    live = sc[~sc.void]
    L += [f"{sc.game_id.nunique()} games, {len(live):,} lines scored, {int(sc.void.sum())} void (did not play).", "",
          "| Stat | Lines | Model miss | Season avg miss | Last-5 avg miss | Inside 25-75% range (want 50%) | Inside 10-90% range (want 80%) | Over the stand-in line: stated / actual |",
          "|---|---|---|---|---|---|---|---|"]
    for stat in STATS:
        j = live[live.stat == stat]
        if j.empty:
            continue
        tag = "" if len(j) >= MIN_TO_JUDGE else " (too few to mean anything)"
        L.append(f"| {LABEL[stat]} | {len(j):,}{tag} | {(j.actual - j.projection).abs().mean():.2f} | "
                 f"{(j.actual - j.season_avg).abs().mean():.2f} | {(j.actual - j.last5_avg).abs().mean():.2f} | "
                 f"{((j.actual >= j.q25) & (j.actual <= j.q75)).mean():.0%} | {((j.actual >= j.q10) & (j.actual <= j.q90)).mean():.0%} | "
                 f"{j.p_over_stand_in.mean():.0%} / {(j.actual > j.stand_in_line).mean():.0%} |")
    L += [""] + [f"- {n}" for n in notes]
    return "\n".join(L)


def main() -> int:
    notes: list[str] = []
    proj = read_projections(notes)
    sc = score(proj, load.player_games()) if len(proj) else proj
    if len(sc):
        sc.to_csv(LIVE / "scorecard.csv", index=False)
    text = summary(sc, notes)
    (LIVE / "SCORECARD.md").write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
