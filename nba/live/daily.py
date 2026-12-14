"""Daily paper projections for today's NBA games, made BEFORE tip-off and saved with a timestamp.

Data, all free and published (no scraping by us):
  * box scores and the season schedule: SportsDataVerse's public release files on GitHub
    (github.com/sportsdataverse/sportsdataverse-data, from ESPN, refreshed through the season).
    Checked against the official NBA data on 2025/26: 99.9% of player-games matched; points,
    rebounds, assists and threes identical in 99.7-99.9%, minutes within 1 in 99.8%.
  * who is out: the NBA's official injury report (nbainjuries), the latest one filed.
Model: the same features and LightGBM settings as project.py, trained on every finished game
from 2021/22 to yesterday; "who plays tonight" from the injury report exactly as at_report.py
does it (Out/Doubtful missing, Questionable half). Spread of outcomes: live/variance.json,
fitted on 2023/24 out-of-sample misses (probability.py).

Writes nba/live/projections/<date>_<HHMM>ET.csv, and scores earlier days against what
happened in nba/live/scorecard.csv. Paper only: nothing is bet, nothing is sent. (Needs lightgbm with scikit-learn, nbainjuries with Java.)

    python nba/live/daily.py                                   # today, US Eastern
    python nba/live/daily.py --replay 2026-10-30 2026-12-13    # rebuild missed days, saved apart
"""
from __future__ import annotations

import json
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import at_report as ar  # noqa: E402
import features as F  # noqa: E402
import injuries_check as ic  # noqa: E402
import project as pr  # noqa: E402

ET = ZoneInfo("America/New_York")
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
CACHE = HERE.parent / "data" / "sdv"
FIRST_SEASON = 2022                      # SportsDataVerse names a season by its end year
ESPN_TO_NBA = {"GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}


def fetch(path: str, refresh: bool) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / path.split("/")[-1]
    if refresh or not out.exists():
        urllib.request.urlretrieve(f"{SDV}/{path}", out)
    return out


def load(current: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    boxes = [pd.read_parquet(fetch(f"espn_nba_player_boxscores/player_box_{s}.parquet", s == current))
             for s in range(FIRST_SEASON, current + 1)]
    sched = pd.read_parquet(fetch(f"espn_nba_schedules/nba_schedule_{current}.parquet", True))
    return pd.concat(boxes, ignore_index=True), sched


def to_box(e: pd.DataFrame) -> pd.DataFrame:
    """ESPN rows -> the box-score shape features.py expects (regular season, played only)."""
    e = e[(e.season_type == 2) & (e.did_not_play != True) & (e.minutes.fillna(0) > 0)].copy()  # noqa: E712
    b = pd.DataFrame({
        "gameId": e.game_id.astype(int), "personId": e.athlete_id.astype(int), "teamId": e.team_id.astype(int),
        "opp_teamId": e.opponent_team_id.astype(int), "date": pd.to_datetime(e.game_date).dt.strftime("%Y-%m-%d"),
        "season": e.season.astype(int) - 1, "home": e.home_away.eq("home"),
        "team": e.team_abbreviation.replace(ESPN_TO_NBA), "name": e.athlete_display_name,
        "min": e.minutes.astype(float), "starter": e.starter.astype(float),
        "pts": e.points, "reb": e.rebounds, "ast": e.assists, "fg3m": e.three_point_field_goals_made,
        "fg3a": e.three_point_field_goals_attempted, "fga": e.field_goals_attempted,
        "fta": e.free_throws_attempted, "tov": e.turnovers, "stl": e.steals, "blk": e.blocks,
        "team_pts": e.team_score.astype(float), "opp_pts": e.opponent_team_score.astype(float)})
    team_min = b.groupby(["gameId", "teamId"])["min"].transform("sum")
    b["game_minutes"] = 48 + 5 * ((team_min / 5 - 48) / 5).round().clip(lower=0)
    b["game_ok"] = True
    return b


def slate(sched: pd.DataFrame, day: str) -> pd.DataFrame:
    s = sched[(pd.to_datetime(sched.game_date).dt.strftime("%Y-%m-%d") == day) & (sched.type_id == 1)]
    return s[["game_id", "start_date", "home_id", "away_id", "home_abbreviation", "away_abbreviation"]]


def placeholders(box: pd.DataFrame, games: pd.DataFrame, day: str, raw: pd.DataFrame,
                 rep: pd.DataFrame | None = None) -> pd.DataFrame:
    """Tonight's rows, one per candidate player; stats blank, every feature from earlier games.

    A team that has played this season: everyone on its most recent game sheet (played or
    not), plus anyone tonight's injury report lists for it as Available, Probable or
    Questionable (a player back from injury is not on the last sheet).
    A team's first game of the season: last season's players whose latest appearance was for
    it within 200 days and who are not on another team's sheet this season. This is the weak
    spot: SportsDataVerse publishes no preseason sheets, so an offseason departure who has not
    played elsewhere yet still looks like a member (replay of opening night 2025: 42 of 180
    projected players did not play)."""
    season = int(box.season.max()) + 1                      # SportsDataVerse naming
    r = raw[(raw.season == season) & raw.season_type.isin([2, 3])
            & (pd.to_datetime(raw.game_date).dt.strftime("%Y-%m-%d") < day)]
    last_game = r.sort_values("game_date").groupby("team_id").game_id.last()
    sheet = r[r.game_id.isin(last_game.values)][["team_id", "athlete_id", "athlete_display_name", "team_abbreviation"]]
    sheet = sheet.dropna(subset=["team_id", "athlete_id"])          # a few sheet rows carry no player id
    on_sheet = dict(zip(sheet.athlete_id.astype(int), sheet.team_id.astype(int)))
    last = box.sort_values("date").groupby("personId").tail(1)
    recent = last[pd.to_datetime(last.date) >= pd.to_datetime(day) - timedelta(days=200)]
    # tonight's report: players listed as likely to play, by full name, to any player we know
    back = {}
    if rep is not None and not rep.empty:
        rr = rep.dropna(subset=["Player Name", "Current Status"])
        rr = rr[rr["Current Status"].isin(["Available", "Probable", "Questionable"])].copy()
        parts = rr["Player Name"].str.split(",", n=1, expand=True)
        rr["full"] = (parts[1].fillna("") + parts[0]).map(ic.norm)
        rr["team"] = rr["Team"].map(ic.TEAMS)
        known = last.assign(full=last.name.map(ic.norm)).drop_duplicates("full", keep=False)
        hit = rr.merge(known[["full", "personId", "name"]], on="full")
        back = {(t, int(p)): n for t, p, n in zip(hit.team, hit.personId, hit.name)}
    rows = []
    for g in games.itertuples():
        for team, opp, home in [(g.home_id, g.away_id, True), (g.away_id, g.home_id, False)]:
            team = int(team)
            mine = sheet[sheet.team_id == team]
            cand = {int(pid): (nm, ESPN_TO_NBA.get(ab, ab)) for pid, nm, ab in
                    mine[["athlete_id", "athlete_display_name", "team_abbreviation"]].itertuples(index=False)}
            ab = next(iter(cand.values()))[1] if cand else None
            if not cand:                                   # first game of the season
                for pl in recent[recent.teamId == team].itertuples():
                    if on_sheet.get(pl.personId, team) == team:
                        cand.setdefault(pl.personId, (pl.name, pl.team))
                ab = next(iter(cand.values()))[1] if cand else None
            for (t, pid), nm in back.items():
                if t == ab:
                    cand.setdefault(pid, (nm, ab))
            for pid, (nm, abb) in cand.items():
                rows.append({"gameId": int(g.game_id), "personId": int(pid), "teamId": team,
                             "opp_teamId": int(opp), "date": day, "home": home, "team": abb, "name": nm,
                             "season": int(box.season.max()), "game_ok": True, "game_minutes": 48,
                             "starter": np.nan, "tip": g.start_date})
    return pd.DataFrame(rows)


def appear_rate(box: pd.DataFrame, tonight: pd.DataFrame, n: int = 5) -> dict:
    """Share of his team's last n games THIS season each candidate actually played in (no
    current-season game yet: everyone counts as playing). A sheet carries healthy players who
    sit; counting them as certain to play crowds the rotation and pulled every projection down
    (replay of 2025/26: bias -2.0 minutes). Last season's games are left out: they made every
    new signing look like a player who never plays (bias +2.5)."""
    out = {}
    season = int(tonight.season.max())
    for team, g in tonight.groupby("teamId"):
        tg = box[(box.teamId == team) & (box.season == season)]
        last = tg.drop_duplicates("gameId").sort_values("date").gameId.tail(n)
        if last.empty:
            continue
        played = tg[tg.gameId.isin(last)].groupby("personId").gameId.nunique() / len(last)
        for p in g.personId:
            # softened: halfway between "certain" and the recent rate (the raw rate overshot,
            # +2.9 minutes on a mid-season replay day, as returning players read as sitters)
            out[int(p)] = 0.5 + 0.5 * float(played.get(p, 0.0))
    return out


def latest_report(now_et: datetime):
    """The newest official injury report filed by now (15-minute files since Dec 2025)."""
    from nbainjuries import injury
    t = now_et.replace(second=0, microsecond=0, tzinfo=None)
    t -= timedelta(minutes=t.minute % 15)
    for _ in range(12):
        try:
            return t, injury.get_reportdata(t, return_df=True)
        except Exception:
            t -= timedelta(minutes=15)
    return None, None


def report_status(rep: pd.DataFrame, tonight: pd.DataFrame, day: str, label: str) -> pd.DataFrame:
    """Report rows -> (date, personId, report_time, Current Status), by team + full name, or
    team + last name and first initial when the full name differs (Jr., accents)."""
    if rep is None or rep.empty:
        return pd.DataFrame({"date": pd.Series(dtype=str), "personId": pd.Series(dtype=int),
                             "report_time": pd.Series(dtype=str), "Current Status": pd.Series(dtype=str)})
    rep = rep.dropna(subset=["Player Name", "Current Status"]).copy()
    rep["team"] = rep["Team"].map(ic.TEAMS)
    parts = rep["Player Name"].str.split(",", n=1, expand=True)
    rep["full"] = (parts[1].fillna("") + parts[0]).map(ic.norm)
    rep["key"] = [ic.name_key(last, first) for last, first in zip(parts[0], parts[1].fillna(""))]
    t = tonight[["personId", "team", "name"]].drop_duplicates("personId").copy()
    np_ = t.name.str.split(" ", n=1, expand=True)
    t["full"] = t.name.map(ic.norm)
    t["key"] = [ic.name_key(last, first) for first, last in zip(np_[0], np_[1].fillna(""))]
    a = rep.merge(t[["team", "full", "personId"]], on=["team", "full"], how="inner")
    b = rep[~rep.full.isin(a.full)].merge(t[["team", "key", "personId"]], on=["team", "key"], how="inner")
    s = pd.concat([a, b]).drop_duplicates("personId")
    return pd.DataFrame({"date": day, "personId": s.personId.astype(int), "report_time": f"{day} {label}",
                         "Current Status": s["Current Status"].astype(str)}).astype({"date": str, "report_time": str})


def pregame_rows(folder: Path | None = None) -> pd.DataFrame:
    """One row per player-game: from the LAST projection file made before that game's tip."""
    rows = []
    for f in sorted((folder or HERE / "projections").glob("*.csv")):
        p = pd.read_csv(f)
        if p.empty:
            continue
        try:
            made = pd.Timestamp(f"{f.stem[:10]} {f.stem[11:13]}:{f.stem[13:15]}", tz=ET)
        except ValueError:
            # one bad name (2026-10-30_noneET.csv) crashed every run for six weeks: skip, say so
            print(f"skipping {f.name}: name is not <date>_<HHMM>ET")
            continue
        p = p[pd.to_datetime(p.tip, utc=True) > made]
        rows.append(p.assign(made=made))
    if not rows:
        return pd.DataFrame()
    return pd.concat(rows).sort_values("made").groupby(["gameId", "personId"]).tail(1)


def all_pregame_rows() -> pd.DataFrame:
    """Live projections, plus REPLAYED ones (projections/replay/, made afterwards with the
    injury report as filed 30 minutes before tip) only for games no live file covers.
    Every row says which it is in `source`; the two are never blended for one game."""
    live = pregame_rows().assign(source="live")
    rep = pregame_rows(HERE / "projections" / "replay").assign(source="replay")
    if len(live) and len(rep):
        rep = rep[~rep.gameId.isin(live.gameId)]
    return pd.concat([x for x in (live, rep) if len(x)], ignore_index=True) if len(live) + len(rep) else live


def score_past(box: pd.DataFrame) -> pd.DataFrame:
    """scorecard.csv: per game day, the average miss of the last pre-game projection, for all
    projected players and for those averaging 20+ minutes, beside a naive baseline (his
    recent minutes average) for minutes."""
    p = all_pregame_rows()
    if p.empty:
        return p
    a = p.merge(box[["date", "personId", "min", "pts", "reb", "ast", "fg3m"]], on=["date", "personId"])
    if a.empty:
        return a
    out = []
    for (day, src, grp), g in a.assign(grp=np.where(a.min_ewm5 >= 20, "20+ min", "10-20 min")).groupby(
            ["date", "source", "grp"]):
        out.append({"date": day, "source": src, "players": grp, "n": len(g),
                    "miss_min": (g.min_proj - g["min"]).abs().mean(),
                    "miss_min_naive": (g.min_ewm5 - g["min"]).abs().mean(),
                    **{f"miss_{s}": (g[f"{s}_proj"] - g[s]).abs().mean() for s in ["pts", "reb", "ast", "fg3m"]}})
    pd.DataFrame(out).round(3).to_csv(HERE / "scorecard.csv", index=False)
    return a


def calibrate(a: pd.DataFrame, today: str) -> None:
    """Rolling recalibration (tested on 2024/25-2025/26: closes the 2-4 point gap in points
    over-rates): per stat, the logit shift that makes our P(over) match what happened over
    the last 30 days, on synthetic half-point lines around each projection. Saved for pricing
    against real lines; needs 500+ player-games, else 0."""
    import probability as pb
    from scipy import optimize
    var = {k: np.array(v) for k, v in json.loads((HERE / "variance.json").read_text()).items()}
    a = a[(pd.to_datetime(a.date) >= pd.to_datetime(today) - timedelta(days=30)) & (a.min_ewm5 >= 20)]
    rng = np.random.default_rng(0)
    out = {"made": today, "window_days": 30, "players": int(len(a))}
    for st in pr.TARGETS:
        if len(a) < 500:
            out[st] = 0.0
            continue
        mu = np.maximum(a[f"{st}_proj"].to_numpy(), 0.05)
        line = np.maximum(np.floor(mu + rng.uniform(-3, 3, len(mu)) * (1.5 if st == "pts" else 0.6)) + 0.5, 0.5)
        o, _ = pb.p_over_under(mu, line, var[st])
        z = pb.logit(o)
        y = (a[st].to_numpy() > line).astype(float)
        out[st] = float(optimize.minimize_scalar(lambda c: np.sum(np.logaddexp(0, c + z) - y * (c + z)),
                                                 bounds=(-1, 1), method="bounded").x)
    (HERE / "calibration.json").write_text(json.dumps(out, indent=1))


def project_slate(now: datetime, day: str, raw: pd.DataFrame, sched: pd.DataFrame,
                  box_all: pd.DataFrame) -> tuple[str, pd.DataFrame] | None:
    """Project the games on `day` that tip off more than 5 minutes after `now`, using only box
    scores from before `day` and the latest official injury report filed by `now`. None when
    there is nothing to project; raises NoReport when no report can be found (we refuse
    rather than treat every player as available: 30 Oct 2026, 236 rows all "not listed")."""
    games = slate(sched, day)
    games = games[pd.to_datetime(games.start_date, utc=True) > pd.Timestamp(now) + pd.Timedelta(minutes=5)]
    if games.empty:
        return None
    box = box_all[box_all.date < day]
    when, rep = latest_report(now)
    if rep is None:
        raise NoReport(f"{day} {now:%H:%M} ET: no official injury report found in the 3 hours before")
    tonight = placeholders(box, games, day, raw, rep)
    df = F.build(pd.concat([box, tonight.drop(columns=["tip"])], ignore_index=True))
    label = when.strftime("%H:%M")
    status = report_status(rep, tonight, day, label)
    train = df[(df.date < pd.Timestamp(day)) & df.min_ewm5.notna() & df["min"].notna()]
    test = df[df.date == pd.Timestamp(day)].copy()
    av = ar.availability_at(test, status, label, 0, prior=appear_rate(box, tonight))
    x = test.drop(columns=ar.AVAIL).merge(av, on=["gameId", "teamId", "personId"], how="left")
    if day not in _MODELS:   # training rows are all before `day`, so one fit serves every slot that day
        tr = train[train["min"] >= 1]
        _MODELS[day] = (lgb.LGBMRegressor(**pr.PARAMS, random_state=1).fit(train[F.FEATURES_MIN], train["min"]),
                        {st: lgb.LGBMRegressor(**pr.PARAMS, random_state=2).fit(
                            tr[F.FEATURES_RATE], tr[st] / tr["min"], sample_weight=tr["min"]) for st in pr.TARGETS})
    m_min, m_rate = _MODELS[day]
    x["min_proj"] = np.clip(m_min.predict(x[F.FEATURES_MIN]), 0, 48)
    for st in pr.TARGETS:
        x[f"{st}_proj"] = x.min_proj * np.clip(m_rate[st].predict(x[F.FEATURES_RATE]), 0, None)
    x = x.merge(tonight[["gameId", "personId", "tip"]], on=["gameId", "personId"])
    out = x[(x.min_ewm5 >= 10) & ~x.own_status.isin(["Out", "Doubtful"])]
    cols = ["date", "tip", "gameId", "team", "personId", "name", "own_status", "min_ewm5", "min_proj",
            *[f"{s}_proj" for s in pr.TARGETS]]
    out = out[cols].sort_values(["tip", "gameId", "team", "min_proj"], ascending=[True, True, True, False])
    print(f"{day}: {len(games)} games, {len(out)} players projected, injury report {label} ET "
          f"({len(status)} players matched to it)")
    num = out.select_dtypes("number").columns.drop(["gameId", "personId"])
    return label, out.assign(**out[num].round(2), report=f"{day} {label}")


class NoReport(Exception):
    pass


_MODELS: dict = {}


def replay(first: str, last: str) -> int:
    """Rebuild missed days as they would have run live: for each distinct tip-off time, the
    projection made 30 minutes before it, with the report filed by then. Saved apart, in
    projections/replay/<date>_<HHMM>ET.csv (HHMM = the moment it stands in for), and scored
    under source "replay", never mixed with live rows."""
    days = pd.date_range(first, last).strftime("%Y-%m-%d")
    current = int(last[:4]) + (1 if int(last[5:7]) >= 8 else 0)
    raw, sched = load(current)
    box_all = to_box(raw)
    dest_dir = HERE / "projections" / "replay"
    dest_dir.mkdir(parents=True, exist_ok=True)
    refused = []
    for day in days:
        tips = pd.to_datetime(slate(sched, day).start_date, utc=True).drop_duplicates().sort_values()
        for tip in tips:
            now = (tip.tz_convert(ET) - pd.Timedelta(minutes=30)).to_pydatetime()
            try:
                got = project_slate(now, day, raw, sched, box_all)
            except NoReport as e:
                print(f"REFUSED {e}")
                refused.append(f"{day} {now:%H:%M}")
                continue
            if got is not None:
                got[1].to_csv(dest_dir / f"{day}_{now:%H%M}ET.csv", index=False)
    print(f"replay {first} to {last}: {len(days)} days, {len(refused)} tip slots refused (no report): {refused}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--replay"]:
        replay(argv[1], argv[2])
        current = int(argv[2][:4]) + (1 if int(argv[2][5:7]) >= 8 else 0)
        raw, _ = load(current)
        scored = score_past(to_box(raw))
        if len(scored):
            calibrate(scored, argv[2])
        return 0
    now = datetime.now(ET)
    day = now.strftime("%Y-%m-%d")
    current = int(day[:4]) + (1 if int(day[5:7]) >= 8 else 0)
    raw, sched = load(current)
    box = to_box(raw)
    scored = score_past(box)
    if len(scored):
        calibrate(scored, day)
    try:
        got = project_slate(now, day, raw, sched, box)
    except NoReport as e:
        print(f"{e}; nothing projected.")
        return 1
    if got is None:
        print(f"{day}: no NBA games left to tip off.")
        return 0
    label, out = got
    dest = HERE / "projections" / f"{day}_{label.replace(':', '')}ET.csv"
    dest.parent.mkdir(exist_ok=True)
    out.to_csv(dest, index=False)
    print(f"-> {dest.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
