"""Pre-game features, one row per skill-position player per game.

THE RULE: every feature of a game is computed from games that kicked off before it, plus things
published before kick-off (the betting line, the injury report, the inactive list). Nothing from
the game itself. `tests/test_nfl.py` changes one game's box score and asserts that none of that
game's features move.

Two views of who is missing, because a bet can be placed at two different moments:
  fri  what the FINAL INJURY REPORT says (Out / Doubtful / Questionable) plus players already on
       reserve lists. A Questionable player is NOT assumed out.
  ina  the INACTIVE LIST, published about 90 minutes before kick-off: everyone not active is out.
Neither uses who actually took the field. (A player who is active and does not play a snap is not
knowable before kick-off, and is not used.)

    python nfl/features.py        # writes nfl/data/features.parquet
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nfl import load  # noqa: E402

# short names used in feature columns -> the stat column they are built from
BASE = {
    "snaps": "offense_snaps", "snap_pct": "offense_pct", "tgt": "targets", "car": "carries",
    "att": "attempts", "rec": "receptions", "rec_yds": "receiving_yards", "rush_yds": "rushing_yards",
    "pass_yds": "passing_yards", "air": "receiving_air_yards", "cmp": "completions",
    "tgt_share": "tgt_share", "car_share": "car_share",
}
HALF_LIVES = (3, 8)          # games; 3 = recent form, 8 = about half a season
EFF_HALF_LIFE = 16           # efficiency is noisy game to game: read it over about a season
TEAM_HALF_LIFE = 5
DEF_HALF_LIFE = 8
OUT_DECAY = 0.6              # weight on a missing teammate's share per team game he has already missed
VIEWS = ("fri", "ina")


def _post_ewm(df: pd.DataFrame, by: str, cols: list[str], hl: float) -> pd.DataFrame:
    """Exponentially weighted mean per group INCLUDING the current row. df must be sorted by time."""
    out = df.groupby(by, sort=False)[cols].ewm(halflife=hl, min_periods=1).mean()
    return out.reset_index(level=0, drop=True).reindex(df.index)


def _prior(df: pd.DataFrame, by, values: pd.DataFrame) -> pd.DataFrame:
    """Shift a per-row table one game back within each group: the value BEFORE this game."""
    keys = [df[b] for b in ([by] if isinstance(by, str) else by)]
    return values.groupby(keys, sort=False).shift(1)


def team_table(df: pd.DataFrame, qb_fill: dict | None = None) -> pd.DataFrame:
    """One row per team per game: what the offence did, and (as prior averages) what it usually does
    and what the opposing defence usually allows."""
    agg = dict(team_tgt=("targets", "sum"), team_car=("carries", "sum"), team_att=("attempts", "sum"),
               team_pass_yds=("passing_yards", "sum"), team_rush_yds=("rushing_yards", "sum"),
               team_sacks=("sacks_suffered", "sum"), team_snaps=("offense_snaps", "max"))
    tt = df.groupby(["game_id", "team"], sort=False).agg(**agg)
    played = df.groupby(["game_id", "team"], sort=False).targets.count() > 0
    tt[~played.reindex(tt.index).values] = np.nan            # future games: unknown, not zero
    pos = df.pivot_table(index=["game_id", "team"], columns="position_group",
                         values=["receiving_yards", "targets"], aggfunc="sum")
    pos.columns = [f"{'recyds' if a == 'receiving_yards' else 'tgt'}_{b}" for a, b in pos.columns]
    tt = tt.join(pos[[c for c in pos.columns if c.split("_")[1] in ("WR", "TE", "RB")]])
    tt.loc[tt.team_tgt.isna(), [c for c in tt.columns if c.startswith(("recyds_", "tgt_"))]] = np.nan
    tt["team_plays"] = tt.team_att + tt.team_car + tt.team_sacks
    tg = load.team_games().set_index(["game_id", "team"])
    tt = tt.join(tg[["kickoff", "opp", "home", "exp_margin", "total_line", "exp_points", "rest",
                     "roof", "div_game", "qb_id", "game_type"]]).reset_index()
    tt = tt.sort_values(["kickoff", "game_id", "team"]).reset_index(drop=True)
    tt["team_gidx"] = tt.groupby("team").cumcount()

    off_cols = ["team_plays", "team_att", "team_car", "team_pass_yds", "team_rush_yds", "team_snaps", "team_tgt"]
    off = _prior(tt, "team", _post_ewm(tt, "team", off_cols, TEAM_HALF_LIFE))
    off.columns = [f"t_{c[5:]}_ewm" for c in off_cols]
    tt = pd.concat([tt, off], axis=1)
    tt["t_pass_rate_ewm"] = tt.t_att_ewm / tt.t_plays_ewm

    # the defence's history: this row's offence totals are what `opp` allowed in this game
    def_cols = ["team_plays", "team_att", "team_car", "team_pass_yds", "team_rush_yds",
                "recyds_WR", "recyds_TE", "recyds_RB", "tgt_WR", "tgt_TE", "tgt_RB"]
    d = _prior(tt, "opp", _post_ewm(tt, "opp", def_cols, DEF_HALF_LIFE))
    d.columns = ["d_plays", "d_att", "d_car", "d_pass_yds", "d_rush_yds",
                 "d_recyds_WR", "d_recyds_TE", "d_recyds_RB", "d_tgt_WR", "d_tgt_TE", "d_tgt_RB"]
    tt = pd.concat([tt, d], axis=1)
    tt["d_ypa"] = tt.d_pass_yds / tt.d_att
    tt["d_ypc"] = tt.d_rush_yds / tt.d_car
    if qb_fill:                      # live only: a starter for games whose schedule row names none yet
        fill = pd.Series([qb_fill.get(k) for k in zip(tt.game_id, tt.team)], index=tt.index)
        tt["qb_id"] = tt.qb_id.where(tt.qb_id.notna(), fill)
    prev_qb = tt.groupby("team").qb_id.shift(1)
    tt["qb_change"] = np.where(tt.qb_id.isna() | prev_qb.isna(), np.nan, (tt.qb_id != prev_qb).astype(float))
    return tt


def availability(df: pd.DataFrame, tt: pd.DataFrame) -> pd.DataFrame:
    """Per team per game, the usual workload of teammates who are out, under each view.

    A teammate's share is his exponentially weighted share after his LAST game, counted only if
    that game was for this team, and discounted by OUT_DECAY for every team game he has already
    missed (the others' own averages have absorbed his absence by then).
    """
    ros = load.read_seasons("roster_weekly", columns=["season", "week", "team", "gsis_id", "status", "position"])
    ros = ros[ros.position.isin(("QB", "RB", "WR", "TE", "FB")) & ros.gsis_id.notna()].copy()
    ros["team"] = ros.team.replace(load.FRANCHISE)
    ros = ros.drop_duplicates(["season", "week", "team", "gsis_id"])
    inj = load.read_seasons("injuries", columns=["season", "week", "team", "gsis_id", "report_status", "practice_status"])
    inj["team"] = inj.team.replace(load.FRANCHISE)
    inj = inj.dropna(subset=["gsis_id"]).drop_duplicates(["season", "week", "team", "gsis_id"])
    ros = ros.merge(inj, on=["season", "week", "team", "gsis_id"], how="left")
    g = load.games()[["game_id", "season", "week"]]
    sched = tt[["game_id", "team", "kickoff", "team_gidx"]].merge(g, on="game_id")
    ros = ros.merge(sched, on=["season", "week", "team"], how="inner")

    played = df[~df.future].sort_values("kickoff")
    last = played[["player_id", "game_id", "kickoff", "team", "position_group", "tgt_share_post",
                   "car_share_post", "snap_pct_post"]].merge(
        tt[["game_id", "team", "team_gidx"]], on=["game_id", "team"], how="left")
    last = last.rename(columns={"team": "last_team", "team_gidx": "last_gidx", "player_id": "gsis_id"}).drop(columns="game_id")
    ros = pd.merge_asof(ros.sort_values("kickoff"), last.sort_values("kickoff"), on="kickoff", by="gsis_id",
                        allow_exact_matches=False)
    ros = ros[ros.last_team == ros.team].copy()
    missed = (ros.team_gidx - ros.last_gidx - 1).clip(lower=0)
    ros["w"] = np.where(missed <= 8, OUT_DECAY ** missed, 0.0)
    rs = ros.report_status.fillna("")
    known_reserve = ~ros.status.isin(("ACT", "INA"))
    ros["out_fri"] = rs.isin(("Out", "Doubtful")) | known_reserve
    ros["out_ina"] = ros.status != "ACT"
    ros["q_fri"] = (rs == "Questionable") & ~ros.out_fri

    rows = []
    for v, flag in (("fri", "out_fri"), ("ina", "out_ina"), ("q", "q_fri")):
        x = ros[ros[flag]]
        a = x.assign(tgt=x.w * x.tgt_share_post, car=x.w * x.car_share_post, snap=x.w * x.snap_pct_post)
        tot = a.groupby(["game_id", "team"])[["tgt", "car"]].sum().rename(columns={"tgt": f"vac_tgt_{v}", "car": f"vac_car_{v}"})
        bypos = a.pivot_table(index=["game_id", "team"], columns="position_group", values="snap", aggfunc="sum")
        bypos.columns = [f"vac_snap_{c}_{v}" for c in bypos.columns]
        rows.append(tot.join(bypos, how="outer"))
    team_av = pd.concat(rows, axis=1).fillna(0.0).reset_index()

    own = ros[["game_id", "team", "gsis_id", "report_status", "practice_status", "status", "w", "tgt_share_post",
               "car_share_post", "snap_pct_post", "out_fri", "q_fri"]].rename(columns={"gsis_id": "player_id"})
    return team_av, own, set(zip(sched.game_id, sched.team)) & set(zip(ros.game_id, ros.team))


def build(pg: pd.DataFrame | None = None, future: pd.DataFrame | None = None,
          qb_fill: dict | None = None) -> pd.DataFrame:
    """Feature table. `future` = rows for games not yet played (stats empty); they get features too."""
    df = (load.player_games() if pg is None else pg).copy()
    df["future"] = False
    if future is not None and len(future):
        f = future.copy()
        f["future"] = True
        df = pd.concat([df, f], ignore_index=True)
    df = df.sort_values(["kickoff", "game_id", "team", "player_id"]).reset_index(drop=True)

    tot = df.groupby(["game_id", "team"], sort=False)[["targets", "carries"]].transform("sum")
    df["tgt_share"] = (df.targets / tot.targets.where(tot.targets > 0)).where(~df.future)
    df["car_share"] = (df.carries / tot.carries.where(tot.carries > 0)).where(~df.future)

    # ---- the player's own history -------------------------------------------------------------
    df = df.sort_values(["player_id", "kickoff"]).reset_index(drop=True)
    cols = list(BASE.values())
    grp = df.groupby("player_id", sort=False)
    feats = {}
    for hl in HALF_LIVES:
        post = _post_ewm(df, "player_id", cols, hl)
        pri = _prior(df, "player_id", post)
        for short, c in BASE.items():
            feats[f"p_{short}_ewm{hl}"] = pri[c]
        if hl == 8:
            for short in ("tgt_share", "car_share", "snap_pct"):
                df[f"{short}_post"] = post[BASE[short]].groupby(df.player_id, sort=False).ffill()
    eff_post = _post_ewm(df, "player_id", cols, EFF_HALF_LIFE)
    eff = _prior(df, "player_id", eff_post)
    feats["p_ypt"] = eff.receiving_yards / eff.targets.where(eff.targets > 0)
    feats["p_catch"] = eff.receptions / eff.targets.where(eff.targets > 0)
    feats["p_adot"] = eff.receiving_air_yards / eff.targets.where(eff.targets > 0)
    feats["p_ypc"] = eff.rushing_yards / eff.carries.where(eff.carries > 0)
    feats["p_ypa"] = eff.passing_yards / eff.attempts.where(eff.attempts > 0)
    feats["p_cmp_pct"] = eff.completions / eff.attempts.where(eff.attempts > 0)
    for short in ("tgt", "car", "att"):
        feats[f"p_{short}_ewm16"] = eff[BASE[short]]
        feats[f"p_{short}_per_snap"] = eff[BASE[short]] / eff.offense_snaps.where(eff.offense_snaps > 0)
    last = grp[cols].shift(1)
    roll = grp[cols].rolling(5, min_periods=1).mean().reset_index(level=0, drop=True).reindex(df.index)
    l5 = _prior(df, "player_id", roll)
    sgrp = df.groupby(["player_id", "season"], sort=False)
    n_season = sgrp.cumcount()
    filled = df[cols].fillna(0)             # a game not yet played adds nothing to the running total
    csum = filled.groupby([df.player_id, df.season], sort=False).cumsum()
    for short, c in BASE.items():
        if short in ("tgt_share", "car_share"):
            continue
        feats[f"p_{short}_last"] = last[c]
        feats[f"p_{short}_l5"] = l5[c]
        feats[f"p_{short}_s2d"] = (csum[c] - filled[c]) / n_season.where(n_season > 0)
    feats["p_games_season"] = n_season
    feats["p_games_career"] = grp.cumcount()
    feats["p_days_since"] = (df.kickoff - grp.kickoff.shift(1)).dt.days
    df = pd.concat([df, pd.DataFrame(feats, index=df.index)], axis=1)
    bd = pd.to_datetime(load.players().drop_duplicates("gsis_id").set_index("gsis_id").birth_date, errors="coerce")
    df["p_age"] = (df.kickoff - df.player_id.map(bd)).dt.days / 365.25
    df["pos_code"] = df.position_group.map({"QB": 0, "RB": 1, "WR": 2, "TE": 3}).astype(float)

    # ---- team, opponent, game ---------------------------------------------------------------
    tt = team_table(df, qb_fill)
    tcols = ["game_id", "team", "opp", "home", "exp_margin", "total_line", "exp_points", "rest", "roof",
             "div_game", "qb_id", "qb_change", "team_gidx", "team_snaps", "team_plays"] + \
            [c for c in tt.columns if c.startswith(("t_", "d_"))]
    df = df.merge(tt[tcols], on=["game_id", "team"], how="left")
    df["indoor"] = df.roof.isin(("dome", "closed")).astype(float)
    df["playoff"] = (df.game_type != "REG").astype(float)
    for stat in ("recyds", "tgt"):          # what the defence allows to THIS player's position
        v = np.full(len(df), np.nan)
        for pos in ("WR", "TE", "RB"):
            m = (df.position_group == pos).values
            v[m] = df.loc[m, f"d_{stat}_{pos}"].values
        df[f"d_{stat}_pos"] = v
    df = df.drop(columns=[c for c in df.columns if c.startswith(("d_recyds_", "d_tgt_")) and not c.endswith("_pos")])

    # the starting quarterback's own form (the starter named for the game)
    qb = df.loc[df.position_group == "QB", ["player_id", "game_id", "p_ypa", "p_att_ewm8", "p_games_career"]]
    qb = qb.rename(columns={"player_id": "qb_id", "p_ypa": "qb_ypa", "p_att_ewm8": "qb_att_ewm8",
                            "p_games_career": "qb_games"}).drop_duplicates(["qb_id", "game_id"])
    df = df.merge(qb, on=["qb_id", "game_id"], how="left")
    df["is_starting_qb"] = (df.player_id == df.qb_id).astype(float)

    # ---- who is out ---------------------------------------------------------------------------
    team_av, own, covered = availability(df, tt)
    df = df.merge(team_av, on=["game_id", "team"], how="left")
    df = df.merge(own, on=["game_id", "team", "player_id"], how="left", suffixes=("", "_own"))
    vac = [c for c in team_av.columns if c.startswith("vac_")]
    has_roster = pd.Series(list(zip(df.game_id, df.team))).isin(covered).values
    df[vac] = df[vac].fillna(0.0)
    df.loc[~has_roster, vac] = np.nan                               # no roster file for the game: unknown, not zero
    # a Doubtful / Questionable player who is himself in the table must not count as his own missing teammate
    for flag, v in (("out_fri", "fri"), ("q_fri", "q")):
        me = df[flag].fillna(False).astype(bool)
        df.loc[me, f"vac_tgt_{v}"] -= (df.w * df.tgt_share_post_own)[me].fillna(0)
        df.loc[me, f"vac_car_{v}"] -= (df.w * df.car_share_post_own)[me].fillna(0)
        for pos in ("QB", "RB", "WR", "TE"):
            col = f"vac_snap_{pos}_{v}"
            if col in df:
                mm = me & (df.position_group == pos)
                df.loc[mm, col] -= (df.w * df.snap_pct_post_own)[mm].fillna(0)
    for v in ("fri", "ina", "q"):           # missing snap share at the player's own position
        x = np.full(len(df), np.nan)
        for pos in ("QB", "RB", "WR", "TE"):
            col = f"vac_snap_{pos}_{v}"
            if col in df:
                m = (df.position_group == pos).values
                x[m] = df.loc[m, col].values
        df[f"vac_snap_pos_{v}"] = x
    has_roster = pd.Series(has_roster, index=df.index)
    df["own_q"] = (df.report_status == "Questionable").astype(float).where(has_roster)
    df["own_practice"] = df.practice_status.map({"Full Participation in Practice": 0.0,
                                                 "Limited Participation in Practice": 1.0,
                                                 "Did Not Participate In Practice": 2.0}).fillna(-1.0).where(has_roster)
    drop = [c for c in df.columns if c.endswith(("_post", "_post_own")) or c in ("w", "out_fri", "q_fri", "status")
            or (c.startswith("vac_snap_") and "_pos_" not in c)]
    df = df.drop(columns=drop)
    return df.sort_values(["kickoff", "game_id", "team", "player_id"]).reset_index(drop=True)


COMMON = [
    "pos_code", "p_age", "p_games_season", "p_games_career", "p_days_since",
    "home", "exp_margin", "total_line", "exp_points", "rest", "indoor", "div_game", "playoff",
    "qb_change", "qb_ypa", "qb_att_ewm8", "qb_games", "is_starting_qb",
    "t_plays_ewm", "t_att_ewm", "t_car_ewm", "t_pass_yds_ewm", "t_rush_yds_ewm", "t_snaps_ewm",
    "t_pass_rate_ewm", "d_plays", "d_att", "d_car", "d_ypa", "d_ypc", "d_recyds_pos", "d_tgt_pos",
    "p_ypt", "p_catch", "p_adot", "p_ypc", "p_ypa", "p_cmp_pct",
    "p_tgt_ewm16", "p_car_ewm16", "p_att_ewm16", "p_tgt_per_snap", "p_car_per_snap", "p_att_per_snap",
] + [f"p_{s}_ewm{h}" for s in BASE for h in HALF_LIVES] + \
    [f"p_{s}_{k}" for s in BASE if s not in ("tgt_share", "car_share") for k in ("last", "l5", "s2d")]
VIEW_FEATURES = {
    "fri": ["vac_tgt_fri", "vac_car_fri", "vac_snap_pos_fri", "vac_tgt_q", "vac_car_q", "vac_snap_pos_q",
            "own_q", "own_practice"],
    "ina": ["vac_tgt_ina", "vac_car_ina", "vac_snap_pos_ina", "own_q", "own_practice"],
}


def feature_list(view: str) -> list[str]:
    return COMMON + VIEW_FEATURES[view]


def main() -> int:
    df = build()
    out = load.DATA / "features.parquet"
    df.to_parquet(out, index=False)
    print(f"{len(df):,} player-games, {df.shape[1]} columns -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
