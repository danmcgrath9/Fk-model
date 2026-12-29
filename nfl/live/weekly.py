"""Paper projections for games about to kick off. Nothing is bet or sent anywhere.

Each run: refresh this season's nflverse files, find games kicking off within the next
WINDOW_HOURS that have not started, and for each one whose teams have an injury report on file,
project every player a book would post a line for and write
    nfl/live/projections/<season>_wk<week>_<made-at UTC>.csv
The file name and the made_at_utc column are the timestamp; the workflow commits it before
kick-off, and score.py only ever scores a projection made before its game started.

IT REFUSES rather than guesses:
  - a game with no injury report on file for either team is NOT projected (it would mean treating
    everyone as available), and the run exits with code 2 so the workflow goes red and GitHub
    tells you;
  - any failure to download or read the data ends the run with the reason in nfl/live/STATUS.md,
    never a half-written projection file.
Exit codes: 0 = projected, or nothing due yet. 2 = refused / stopped, see STATUS.md.

    python nfl/live/weekly.py                      # now
    python nfl/live/weekly.py --now 2026-12-27T10:00Z --no-refresh --dry-run   # replay, write nothing
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from nfl import features as F  # noqa: E402
from nfl import fetch_data, load  # noqa: E402
from nfl.probs import K, MIN_PROJ, QUANTS, Spread, half_line  # noqa: E402
from nfl.project import LABEL, STATS, baselines, predict, scored_population, train_models  # noqa: E402

LIVE = Path(__file__).resolve().parent
OUT = LIVE / "projections"
WINDOW_HOURS = 40      # the final injury report is out about two days before a game
VIEW = "fri"           # nflverse has no live inactive list, so the live run is the injury-report view


class Refuse(Exception):
    """Stop cleanly with a reason the owner can read."""


def kickoff_utc(kick: pd.Series) -> pd.Series:
    """games.csv kick-off times are US Eastern wall-clock."""
    return kick.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")


def refresh(season: int, notes: list[str]) -> None:
    """Re-download this season's files. One bad file is noted, not fatal: the old copy stays."""
    todo = [(tag, fname) for tag, fname in fetch_data.SINGLE_FILES.values() if fname in ("games.csv", "players.parquet")]
    todo += [(tag, pat.format(s=season)) for name, (tag, pat, first) in fetch_data.SEASON_TABLES.items()
             if name in ("stats_player_week", "snap_counts", "injuries", "roster_weekly")]
    for tag, fname in todo:
        try:
            if not fetch_data.download(f"{fetch_data.BASE}/{tag}/{fname}", load.DATA / fname):
                notes.append(f"{fname}: not published (404); kept the copy on disk")
        except Exception as e:  # noqa: BLE001
            notes.append(f"{fname}: download failed ({e}); kept the copy on disk")
    load.games.cache_clear()
    load.players.cache_clear()


def read_injuries(season: int) -> pd.DataFrame:
    inj = pd.read_parquet(load.DATA / f"injuries_{season}.parquet",
                          columns=["season", "week", "team", "gsis_id", "report_status"])
    inj["team"] = inj.team.replace(load.FRANCHISE)
    return inj


def due_games(now: pd.Timestamp) -> pd.DataFrame:
    g = load.games().copy()
    g["kickoff_utc"] = kickoff_utc(g.kickoff)
    hrs = (g.kickoff_utc - now).dt.total_seconds() / 3600
    return g[(~g.played) & (hrs > 0) & (hrs <= WINDOW_HOURS)].copy()


def future_rows(due: pd.DataFrame, pg: pd.DataFrame, notes: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Who to project: active skill players on each team's roster, minus those the report rules out."""
    season = int(due.season.iloc[0])
    ros = pd.read_parquet(load.DATA / f"roster_weekly_{season}.parquet",
                          columns=["season", "week", "team", "gsis_id", "full_name", "position", "status"])
    ros["team"] = ros.team.replace(load.FRANCHISE)
    inj = read_injuries(season)
    known = set(pg.player_id)
    rows, skipped, games_ok = [], [], []
    for g in due.itertuples():
        missing = [t for t in (g.home_team, g.away_team) if not ((inj.week == g.week) & (inj.team == t)).any()]
        if missing:
            skipped.append(dict(game_id=g.game_id, kickoff_utc=g.kickoff_utc, reason="no injury report on file for " + " and ".join(missing)))
            continue
        for team, opp in ((g.home_team, g.away_team), (g.away_team, g.home_team)):
            r = ros[(ros.week == g.week) & (ros.team == team)]
            if r.empty:                                        # roster for the week not published: use the latest
                last = ros[ros.team == team].week.max()
                r = ros[(ros.week == last) & (ros.team == team)]
                notes.append(f"{team}: week {g.week} roster not published, used week {last}")
            r = r[(r.status == "ACT") & r.position.isin(("QB", "RB", "WR", "TE", "FB")) & r.gsis_id.isin(known)]
            out = inj[(inj.week == g.week) & (inj.team == team) & inj.report_status.isin(("Out", "Doubtful"))].gsis_id
            r = r[~r.gsis_id.isin(out)]
            for p in r.itertuples():
                rows.append(dict(player_id=p.gsis_id, player_display_name=p.full_name, position=p.position,
                                 position_group="RB" if p.position == "FB" else p.position, season=g.season,
                                 week=g.week, season_type="REG" if g.game_type == "REG" else "POST",
                                 game_id=g.game_id, team=team, opponent_team=opp, kickoff=g.kickoff, game_type=g.game_type))
        games_ok.append(g.game_id)
    fut = pd.DataFrame(rows)
    # games whose schedule row names no starting quarterback yet: the active QB with the most recent attempts
    qb_fill = {}
    if len(fut):
        recent = pg.sort_values("kickoff").groupby("player_id").tail(3).groupby("player_id").attempts.mean()
        for g in due[due.game_id.isin(games_ok)].itertuples():
            for team, named in ((g.home_team, g.home_qb_id), (g.away_team, g.away_qb_id)):
                if isinstance(named, str) and named:
                    continue
                qbs = fut[(fut.game_id == g.game_id) & (fut.team == team) & (fut.position_group == "QB")].player_id
                if len(qbs):
                    pick = recent.reindex(qbs).fillna(0).idxmax()
                    qb_fill[(g.game_id, team)] = pick
                    notes.append(f"{g.game_id} {team}: no starter named in the schedule, used the active QB with most recent attempts")
    return fut, pd.DataFrame(skipped), qb_fill


def project(now: pd.Timestamp, notes: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    due = due_games(now)
    if due.empty:
        return pd.DataFrame(), pd.DataFrame(), due
    pg = load.player_games()
    fut, skipped, qb_fill = future_rows(due, pg, notes)
    if fut.empty:
        return pd.DataFrame(), skipped, due
    df = F.build(pg, future=fut, qb_fill=qb_fill)
    feats = F.feature_list(VIEW)
    models = train_models(df[~df.future], feats)
    test = df[df.future]
    pred = predict(models, test, feats)
    chosen = json.loads((LIVE / "model_choice.json").read_text())
    ref = pd.read_csv(LIVE / "reference_fri.csv.gz")
    inj_seen = read_injuries(int(due.season.iloc[0]))
    has_tags = inj_seen[inj_seen.report_status.notna()].groupby(["week", "team"]).size()
    kick = due.set_index("game_id").kickoff_utc
    out = []
    for stat, cfg in STATS.items():
        m = scored_population(test.assign(future=False), stat)
        t = test[m]
        proj = pred.loc[t.index, f"{stat}_{chosen[stat]}"]
        keep = proj >= MIN_PROJ[stat]
        t, proj = t[keep], proj[keep]
        if t.empty:
            continue
        r = ref[ref.stat == stat]
        sp = Spread(r.proj, r.actual, K[stat])
        q = sp.quantiles(proj.values)
        b = baselines(t, stat)
        line = half_line(b["season_avg"].clip(lower=0))
        o = pd.DataFrame({
            "made_at_utc": now.strftime("%Y-%m-%dT%H:%MZ"), "season": t.season.values, "week": t.week.values,
            "game_id": t.game_id.values, "kickoff_utc": t.game_id.map(kick).dt.strftime("%Y-%m-%dT%H:%MZ").values,
            "team": t.team.values, "opp": t.opp.values, "player_id": t.player_id.values,
            "player": t.player_display_name.values, "pos": t.position_group.values, "stat": stat,
            "projection": proj.round(2).values})
        for i, qq in enumerate(QUANTS):
            o[f"q{int(qq * 100)}"] = q[:, i].round(1)
        o["season_avg"] = b["season_avg"].round(2).values
        o["last5_avg"] = b["last5_avg"].round(2).values
        o["stand_in_line"] = line.values
        o["p_over_stand_in"] = sp.prob_over(proj.values, line.values).round(3)
        o["questionable"] = t.own_q.fillna(0).astype(int).values
        o["team_report_has_designations"] = [int((w, tm) in has_tags.index) for w, tm in zip(t.week, t.team)]
        o["model"] = chosen[stat]
        out.append(o)
    res = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    return res.sort_values(["kickoff_utc", "game_id", "team", "stat", "projection"],
                           ascending=[True, True, True, True, False]).reset_index(drop=True) if len(res) else res, skipped, due


def write_status(now: pd.Timestamp, headline: str, lines: list[str]) -> None:
    LIVE.mkdir(exist_ok=True)
    (LIVE / "STATUS.md").write_text(
        "# NFL paper projections: last run\n\n" + f"Run at {now.strftime('%Y-%m-%d %H:%M')} UTC. **{headline}**\n\n" +
        "\n".join(f"- {x}" for x in lines) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", help="pretend it is this UTC time (replays only)")
    ap.add_argument("--no-refresh", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print, write nothing")
    a = ap.parse_args(argv)
    now = pd.Timestamp(a.now).tz_convert("UTC") if a.now else pd.Timestamp.now("UTC")
    notes: list[str] = []
    try:
        if not a.no_refresh:
            refresh(fetch_data.current_season(now.date()), notes)
        res, skipped, due = project(now, notes)
    except Exception as e:  # noqa: BLE001  one bad file must end in a readable stop, not a stack trace
        reason = f"{type(e).__name__}: {e}"
        print("STOPPED:", reason)
        traceback.print_exc()
        if not a.dry_run:
            write_status(now, "STOPPED, nothing projected", [reason] + notes)
        return 2
    lines = list(notes)
    if due.empty:
        headline = f"Nothing due: no game kicks off in the next {WINDOW_HOURS} hours"
        code = 0
    else:
        done = sorted(res.game_id.unique()) if len(res) else []
        lines.insert(0, f"Games kicking off within {WINDOW_HOURS} hours: {len(due)}; projected: {len(done)}")
        for s in skipped.itertuples():
            lines.append(f"REFUSED {s.game_id} (kick-off {s.kickoff_utc:%Y-%m-%d %H:%M} UTC): {s.reason}")
        if len(res):
            headline = f"Projected {len(done)} game(s), {res.player_id.nunique()} players, {len(res)} lines"
            code = 2 if len(skipped) else 0
            if not a.dry_run:
                OUT.mkdir(parents=True, exist_ok=True)
                wk = int(res.week.iloc[0])
                f = OUT / f"{int(res.season.iloc[0])}_wk{wk:02d}_{now.strftime('%Y%m%dT%H%MZ')}.csv"
                res.to_csv(f, index=False)
                lines.append(f"Wrote {f.relative_to(ROOT)}")
        else:
            headline = "REFUSED: games are due but none has an injury report on file"
            code = 2
    print(headline)
    for x in lines:
        print(" -", x)
    if len(res):
        print(res.groupby("stat").size().to_string())
    if not a.dry_run:
        write_status(now, headline, lines)
    return code


if __name__ == "__main__":
    sys.exit(main())
