"""Read the nflverse files in nfl/data/ and build ONE table: a row per skill-position player per game.

The base is the snap-count file, not the stats file: the stats file only holds a player-week if he
recorded a stat, so a receiver who played 30 snaps without a target is missing from it, and every
per-game average built on it alone would be too high. Snap counts list everyone who took the field.
Stats are joined on and a missing stat is a real zero.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
FIRST_SEASON = 2013   # the 2012 snap-count file is published empty
SKILL = ("QB", "RB", "WR", "TE")

STAT_COLS = [
    "completions", "attempts", "passing_yards", "passing_tds", "passing_interceptions",
    "sacks_suffered", "passing_air_yards", "carries", "rushing_yards", "rushing_tds",
    "receptions", "targets", "receiving_yards", "receiving_tds", "receiving_air_yards",
]
# One code per franchise, the current one, everywhere: the stats file already uses today's codes for
# old seasons (LV for the 2013 Raiders) while the schedule and snap files keep the code of the day.
FRANCHISE = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA"}
_SUFFIX = re.compile(r"\b(jr|sr|ii|iii|iv|v)\b")


def norm_name(s: str) -> str:
    """'A.J. Brown Jr.' -> 'aj brown'. Used only as a fallback join key within one team-game."""
    s = _SUFFIX.sub("", re.sub(r"[^a-z ]", "", str(s).lower()))
    return " ".join(s.split())


def seasons_on_disk(prefix: str) -> list[int]:
    return sorted(int(p.stem.rsplit("_", 1)[1]) for p in DATA.glob(f"{prefix}_*.parquet"))


def read_seasons(prefix: str, first: int = FIRST_SEASON, columns=None) -> pd.DataFrame:
    frames = []
    for s in seasons_on_disk(prefix):
        if s < first:
            continue
        frames.append(pd.read_parquet(DATA / f"{prefix}_{s}.parquet", columns=columns))
    if not frames:
        raise FileNotFoundError(f"no {prefix}_*.parquet in {DATA}; run nfl/fetch_data.py")
    return pd.concat(frames, ignore_index=True)


@lru_cache(maxsize=1)
def games() -> pd.DataFrame:
    g = pd.read_csv(DATA / "games.csv")
    g = g[g.season >= FIRST_SEASON].copy()
    g["home_team"] = g.home_team.replace(FRANCHISE)
    g["away_team"] = g.away_team.replace(FRANCHISE)
    g["kickoff"] = pd.to_datetime(g.gameday + " " + g.gametime.fillna("13:00"))
    g["played"] = g.home_score.notna()
    return g.reset_index(drop=True)


@lru_cache(maxsize=1)
def players() -> pd.DataFrame:
    return pd.read_parquet(DATA / "players.parquet")


def team_games() -> pd.DataFrame:
    """One row per team per game, with the betting line seen from that team's side.

    nflverse's spread_line is how many points the HOME team is favoured by (positive = home
    favourite), so a team's expected margin is +spread at home and -spread away.
    """
    g = games()
    keep = ["game_id", "season", "game_type", "week", "gameday", "kickoff", "played", "roof",
            "total_line", "div_game"]
    home = g[keep].assign(team=g.home_team, opp=g.away_team, home=1, exp_margin=g.spread_line,
                          rest=g.home_rest, qb_id=g.home_qb_id, points=g.home_score,
                          points_against=g.away_score)
    away = g[keep].assign(team=g.away_team, opp=g.home_team, home=0, exp_margin=-g.spread_line,
                          rest=g.away_rest, qb_id=g.away_qb_id, points=g.away_score,
                          points_against=g.home_score)
    tg = pd.concat([home, away], ignore_index=True)
    tg["exp_points"] = tg.total_line / 2 + tg.exp_margin / 2
    return tg.sort_values(["kickoff", "game_id", "team"]).reset_index(drop=True)


def snap_counts() -> pd.DataFrame:
    sc = read_seasons("snap_counts")
    pl = players()[["gsis_id", "pfr_id"]].dropna().drop_duplicates("pfr_id")
    sc = sc.merge(pl, left_on="pfr_player_id", right_on="pfr_id", how="left").drop(columns="pfr_id")
    sc["name_key"] = sc.player.map(norm_name)
    return sc


def player_stats() -> pd.DataFrame:
    cols = ["player_id", "player_display_name", "position", "position_group", "season", "week",
            "season_type", "game_id", "team", "opponent_team"] + STAT_COLS
    ps = read_seasons("stats_player_week", columns=cols)
    ps["team"] = ps.team.replace(FRANCHISE)
    ps["opponent_team"] = ps.opponent_team.replace(FRANCHISE)
    ps["name_key"] = ps.player_display_name.map(norm_name)
    return ps


def player_games(report: dict | None = None) -> pd.DataFrame:
    """Every QB/RB/WR/TE who took an offensive snap, one row per game, stats joined (0 if none).

    `report`, if given, is filled with the join counts so the data check can print them.
    """
    sc = snap_counts()
    ps = player_stats()
    ps = ps[ps.position_group.isin(SKILL)].copy()
    sc_skill = sc[sc.position.isin(("QB", "RB", "WR", "TE", "FB", "HB")) & (sc.offense_snaps > 0)].copy()

    # 1) join on the player id (snap file's PFR id mapped to the NFL's GSIS id)
    by_id = sc_skill.dropna(subset=["gsis_id"]).drop_duplicates(["game_id", "gsis_id"])
    m = ps.merge(by_id[["game_id", "gsis_id", "offense_snaps", "offense_pct"]],
                 left_on=["game_id", "player_id"], right_on=["game_id", "gsis_id"], how="left")
    # 2) fallback: same game, same normalised name (covers players with no PFR id on file)
    miss = m.offense_snaps.isna()
    by_name = sc.drop_duplicates(["game_id", "name_key"], keep=False)[
        ["game_id", "name_key", "offense_snaps", "offense_pct"]]
    fb = m.loc[miss, ["game_id", "name_key"]].merge(by_name, on=["game_id", "name_key"], how="left")
    m.loc[miss, "offense_snaps"] = fb.offense_snaps.values
    m.loc[miss, "offense_pct"] = fb.offense_pct.values
    m["in_stats"] = True

    # 3) players in the snap file with no stats row: they played and recorded nothing
    have = set(zip(m.game_id, m.player_id))
    extra = by_id[[k not in have for k in zip(by_id.game_id, by_id.gsis_id)]].copy()
    pos = players().set_index("gsis_id").position_group
    extra["position_group"] = extra.gsis_id.map(pos)
    extra = extra[extra.position_group.isin(SKILL)]
    g = games().set_index("game_id")
    ex = pd.DataFrame({
        "player_id": extra.gsis_id.values, "player_display_name": extra.player.values,
        "position": extra.position.values, "position_group": extra.position_group.values,
        "season": extra.season.values, "week": extra.week.values,
        "season_type": np.where(extra.game_type.values == "REG", "REG", "POST"),
        "game_id": extra.game_id.values, "team": None, "opponent_team": None,
        "offense_snaps": extra.offense_snaps.values, "offense_pct": extra.offense_pct.values,
        "in_stats": False,
    })
    # team in the schedule's spelling: the snap file's team code can differ (LAR vs LA)
    ex["_snap_team"] = extra.team.values
    home, away = ex.game_id.map(g.home_team), ex.game_id.map(g.away_team)
    alias = FRANCHISE
    st = ex._snap_team.replace(alias)
    ex["team"] = np.where(st == home, home, np.where(st == away, away, None))
    # relocated clubs: fall back to "the side that is not the opponent"
    opp_code = extra.opponent.replace(alias).values
    ex["team"] = ex.team.where(ex.team.notna(), np.where(opp_code == home, away, np.where(opp_code == away, home, None)))
    ex["opponent_team"] = np.where(ex.team == home, away, home)
    ex = ex.drop(columns="_snap_team").dropna(subset=["team"])
    for c in STAT_COLS:
        ex[c] = 0.0

    out = pd.concat([m.drop(columns=["gsis_id", "name_key"]), ex], ignore_index=True)
    out[STAT_COLS] = out[STAT_COLS].fillna(0.0)
    out = out.merge(games()[["game_id", "kickoff", "game_type"]], on="game_id", how="left")
    out = out.dropna(subset=["kickoff"])
    out = out.sort_values(["kickoff", "game_id", "team", "player_id"]).reset_index(drop=True)
    if report is not None:
        touched = (m.attempts + m.carries + m.targets) > 0
        report.update(
            stats_rows=int(len(m)), stats_rows_touched=int(touched.sum()),
            snap_matched_by_id=int((~miss).sum()),
            snap_matched_by_name=int((miss & m.offense_snaps.notna()).sum()),
            snap_unmatched=int(m.offense_snaps.isna().sum()),
            snap_unmatched_touched=int((m.offense_snaps.isna() & touched).sum()),
            snap_only_rows=int(len(ex)),
        )
    return out
