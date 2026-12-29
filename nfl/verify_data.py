"""Check the nflverse data before anything is built on it, and write the match rates down.

    python nfl/verify_data.py          # prints the table and writes nfl/docs/DATA_CHECK.md

What "official" means here. The NFL's own published numbers are not reachable from the build box,
and Pro Football Reference forbids scraping. Two independent sources ARE inside the nflverse
release, each collected separately from the play-by-play that the player stats are built from:
  - Next Gen Stats (the NFL's own tracking feed, published by the league): passing, receiving and
    rushing lines for players above a volume threshold, 2016 on.
  - Pro Football Reference's advanced rushing table (carries), 2018 on.
A third check rebuilds the four prop stats straight from play-by-play for the seasons fetched with
`fetch_data.py --pbp`, which tests the stats file against its own source.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nfl import load  # noqa: E402

DOCS = Path(__file__).resolve().parent / "docs"


def rate(a: pd.Series, b: pd.Series) -> tuple[int, float, float]:
    """n compared, share exactly equal, share within 1."""
    ok = a.notna() & b.notna()
    d = (a[ok] - b[ok]).abs()
    return int(ok.sum()), float((d < 0.5).mean()), float((d <= 1.0).mean())


def main() -> int:
    rows: list[tuple[str, str, str]] = []
    rep: dict = {}
    pg = load.player_games(rep)
    g = load.games()
    played = g[g.played]

    # 1. coverage: every played game has both teams in the player table
    tg = pg.groupby("game_id").team.nunique()
    both = played.game_id.map(tg).fillna(0).eq(2)
    rows.append(("Games played, %d to %d (incl. playoffs)" % (played.season.min(), played.season.max()),
                 f"{len(played):,}", ""))
    rows.append(("...with both teams' players in the table", f"{int(both.sum()):,}", f"{both.mean():.2%}"))
    reg = played[played.game_type == "REG"].groupby("season").size()
    rows.append(("Regular-season games per finished season", ", ".join(sorted({str(v) for v in reg.iloc[:-1]})),
                 "256 to 2020, 272 from 2021 (2022: 271, one game cancelled)"))

    # 2. snap counts joined to stats
    rows.append(("Stat rows (QB/RB/WR/TE) with a pass, carry or target", f"{rep['stats_rows_touched']:,}", ""))
    rows.append(("...matched to a snap count",
                 f"{rep['stats_rows_touched'] - rep['snap_unmatched_touched']:,}",
                 f"{1 - rep['snap_unmatched_touched'] / rep['stats_rows_touched']:.3%}"))
    rows.append(("Players who took snaps but have no stat row (added as true zeros)", f"{rep['snap_only_rows']:,}", ""))

    # 3. against Next Gen Stats (the league's own feed)
    ps = load.player_stats()
    for fname, pairs in (
        ("ngs_passing", [("attempts", "attempts"), ("completions", "completions"), ("pass_yards", "passing_yards")]),
        ("ngs_receiving", [("targets", "targets"), ("receptions", "receptions"), ("yards", "receiving_yards")]),
        ("ngs_rushing", [("rush_attempts", "carries"), ("rush_yards", "rushing_yards")]),
    ):
        ngs = pd.read_parquet(load.DATA / f"{fname}.parquet")
        ngs = ngs[(ngs.week > 0) & (ngs.season >= load.FIRST_SEASON)]
        ngs = ngs.rename(columns={a: "ngs_" + a for a, _ in pairs})
        m = ngs.merge(ps, left_on=["season", "week", "player_gsis_id"], right_on=["season", "week", "player_id"], how="left")
        found = m.player_id.notna().mean()
        rows.append((f"NFL Next Gen Stats {fname.split('_')[1]} player-weeks, {ngs.season.min()} to {ngs.season.max()}",
                     f"{len(ngs):,}", f"{found:.2%} found in the stats file"))
        for a, b in pairs:
            n, exact, near = rate(m["ngs_" + a], m[b])
            rows.append((f"...{b} equal to Next Gen's figure", f"{n:,}", f"{exact:.2%} exact, {near:.2%} within 1"))

    # 4. against Pro Football Reference carries
    pfr = load.read_seasons("advstats_week_rush", first=2018)
    ids = load.players()[["gsis_id", "pfr_id"]].dropna().drop_duplicates("pfr_id")
    m = pfr.merge(ids, left_on="pfr_player_id", right_on="pfr_id", how="left").merge(
        ps, left_on=["game_id", "gsis_id"], right_on=["game_id", "player_id"], how="left", suffixes=("_pfr", ""))
    n, exact, near = rate(m.carries_pfr, m.carries)
    rows.append((f"Pro Football Reference carries, {pfr.season.min()} to {pfr.season.max()}", f"{n:,}",
                 f"{exact:.2%} exact, {near:.2%} within 1"))

    # 5. rebuilt from play-by-play (only the seasons fetched)
    for s in load.seasons_on_disk("play_by_play"):
        cols = ["game_id", "passer_player_id", "receiver_player_id", "rusher_player_id", "passing_yards",
                "receiving_yards", "rushing_yards", "complete_pass", "two_point_attempt"]
        pb = pd.read_parquet(load.DATA / f"play_by_play_{s}.parquet", columns=cols)
        pb = pb[pb.two_point_attempt != 1]
        got = ps[ps.season == s].set_index(["game_id", "player_id"])
        for who, col, stat in (("passer_player_id", "passing_yards", "passing_yards"),
                               ("rusher_player_id", "rushing_yards", "rushing_yards"),
                               ("receiver_player_id", "receiving_yards", "receiving_yards"),
                               ("receiver_player_id", "complete_pass", "receptions")):
            agg = pb.dropna(subset=[who]).groupby(["game_id", who])[col].sum()
            agg.index.names = ["game_id", "player_id"]
            j = pd.concat([agg.rename("pbp"), got[stat].rename("stat")], axis=1, join="inner")
            n, exact, near = rate(j.pbp, j.stat)
            rows.append((f"{s} {stat} rebuilt from play-by-play", f"{n:,}", f"{exact:.2%} exact, {near:.2%} within 1"))

    # 6. what the injury and roster files hold (needed for decision-time inputs)
    inj = load.read_seasons("injuries")
    per = inj.groupby("season").agg(rows=("gsis_id", "size"), out=("report_status", lambda x: (x == "Out").sum()),
                                    weeks=("week", "nunique"))
    rows.append(("Injury report rows per season (one per player per week, final status)",
                 f"{int(per.rows.min()):,} to {int(per.rows.max()):,}",
                 f"{inj.season.min()} to {inj.season.max()}; current season through week {int(inj[inj.season == inj.season.max()].week.max())}"))
    rw = load.read_seasons("roster_weekly", columns=["season", "week", "gsis_id", "status"])
    ina = rw[rw.status == "INA"].groupby("season").size()
    rows.append(("Game-day inactives per season (weekly roster status INA)", f"{int(ina.min()):,} to {int(ina.max()):,}",
                 f"{rw.season.min()} to {rw.season.max()}"))
    latest = pg[pg.season == pg.season.max()]
    rows.append((f"Latest data: season {int(pg.season.max())}", f"through week {int(latest.week.max())}",
                 f"{latest.game_id.nunique()} games"))

    out = ["| Check | Count | Result |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in rows]
    text = "\n".join(out)
    print(text)
    DOCS.mkdir(exist_ok=True)
    stamp = pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M UTC")
    (DOCS / "DATA_CHECK.md").write_text(
        "# NFL data check\n\nWritten by `python nfl/verify_data.py` on " + stamp +
        ". Every figure below is printed by that script; nothing is typed in by hand.\n\n" + text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
