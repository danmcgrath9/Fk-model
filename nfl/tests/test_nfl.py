"""Tests for the NFL props code. The data-backed ones skip if nfl/data/ has not been fetched."""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nfl import features as F  # noqa: E402
from nfl import fetch_data, load  # noqa: E402
from nfl.probs import Spread, half_line  # noqa: E402
from nfl.project import boot_gain, mae  # noqa: E402

HAVE_DATA = (load.DATA / "games.csv").exists() and bool(load.seasons_on_disk("snap_counts"))
needs_data = pytest.mark.skipif(not HAVE_DATA, reason="run nfl/fetch_data.py first")


def test_norm_name():
    assert load.norm_name("A.J. Brown") == "aj brown"
    assert load.norm_name("Marvin Harrison Jr.") == "marvin harrison"
    assert load.norm_name("Kenneth Walker III") == "kenneth walker"
    assert load.norm_name("Ja'Marr Chase") == "jamarr chase"


def test_current_season_runs_september_to_february():
    assert fetch_data.current_season(dt.date(2026, 12, 29)) == 2026
    assert fetch_data.current_season(dt.date(2027, 2, 7)) == 2026      # the Super Bowl belongs to 2026
    assert fetch_data.current_season(dt.date(2027, 9, 10)) == 2027


def test_half_line_never_lands_on_a_whole_number():
    # 4.0 -> 4.5, 4.9 -> 4.5, 67.3 -> 67.5: a .5 line cannot push
    assert list(half_line(pd.Series([4.0, 4.9, 67.3]))) == [4.5, 4.5, 67.5]


def test_mae_by_hand():
    # misses of 2, 0 and 4 -> average 2.0
    assert mae([10, 20, 30], [12, 20, 26]) == pytest.approx(2.0)


def test_boot_gain_sign_and_range():
    y = np.arange(200.0)
    good, bad = y + 1.0, y + 3.0                    # model misses by 1, baseline by 3 -> gain exactly 2
    games = np.repeat(np.arange(50), 4)
    g, lo, hi = boot_gain(y, good, bad, games)
    assert g == pytest.approx(2.0) and lo == pytest.approx(2.0) and hi == pytest.approx(2.0)


def test_spread_probabilities_behave():
    rng = np.random.default_rng(0)
    m = rng.uniform(20, 100, 20000)
    y = m * rng.lognormal(mean=0.0, sigma=0.5, size=m.size)       # median outcome = the projection
    sp = Spread(m, y, 1500)
    q = np.array([60.0, 60.0, 60.0])
    p = sp.prob_over(q, np.array([30.0, 60.0, 120.0]))
    assert p[0] > p[1] > p[2]                                     # a higher line is harder to beat
    assert p[1] == pytest.approx(0.5, abs=0.04)                   # the median line is a coin flip
    # lognormal(0, 0.5): P(Y > 2m) = P(Z > ln2/0.5 = 1.386) = 0.083
    assert p[2] == pytest.approx(0.083, abs=0.03)
    qs = sp.quantiles(np.array([60.0]))[0]
    assert list(qs) == sorted(qs)
    assert qs[2] == pytest.approx(60.0, rel=0.06)


def test_spread_push_counts_half():
    m = np.full(1000, 5.0)
    y = np.tile([4.0, 5.0, 6.0, 5.0], 250)                        # a quarter under, half exactly 5, a quarter over
    sp = Spread(m, y, 1000)
    assert sp.prob_over(np.array([5.0]), np.array([5.0]))[0] == pytest.approx(0.25 + 0.5 * 0.5)
    assert sp.prob_over(np.array([5.0]), np.array([4.5]))[0] == pytest.approx(0.75)


def test_spread_refuses_a_tiny_reference_set():
    with pytest.raises(ValueError):
        Spread(np.ones(50), np.ones(50), 1500)


@needs_data
def test_expected_margin_points_the_right_way():
    tg = load.team_games()
    tg = tg[tg.played & tg.exp_margin.notna()]
    fav = tg[tg.exp_margin >= 7]
    # a side favoured by a touchdown or more should win by a clear margin on average, and each
    # game appears once from each side with opposite signs
    assert (fav.points - fav.points_against).mean() > 5
    both = tg.groupby("game_id").exp_margin.sum()
    assert both.abs().max() < 1e-9


@needs_data
def test_every_played_game_has_both_teams_and_no_duplicate_rows():
    pg = load.player_games()
    assert not pg.duplicated(["game_id", "player_id"]).any()
    g = load.games()
    n = pg.groupby("game_id").team.nunique()
    assert g[g.played].game_id.map(n).eq(2).all()


@needs_data
def test_a_games_own_box_score_moves_none_of_its_features():
    """The leak test. Rewrite one game's stats; that game's features must not change at all,
    and later games' features must (otherwise the test proves nothing)."""
    pg = load.player_games()
    pg = pg[pg.season >= pg.season.max() - 1].reset_index(drop=True)
    last_season = pg[pg.season == pg.season.max()]
    weeks = sorted(last_season.week.unique())
    target = last_season[last_season.week == weeks[len(weeks) // 2]].game_id.iloc[0]
    base = F.build(pg)

    changed = pg.copy()
    hit = changed.game_id == target
    for c in load.STAT_COLS:
        changed.loc[hit, c] = changed.loc[hit, c] * 3 + 7
    changed.loc[hit, "offense_snaps"] = changed.loc[hit, "offense_snaps"] + 20
    changed.loc[hit, "offense_pct"] = (changed.loc[hit, "offense_pct"] * 0.5)
    after = F.build(changed)

    cols = sorted(set(F.feature_list("fri")) | set(F.feature_list("ina")))
    key = ["game_id", "player_id"]
    a = base.set_index(key)[cols]
    b = after.set_index(key)[cols].reindex(a.index)
    in_game = a.index.get_level_values("game_id") == target
    pd.testing.assert_frame_equal(a[in_game], b[in_game], check_exact=False, rtol=1e-12, atol=1e-12)

    teams = set(pg.loc[hit, "team"])
    kick = pg.loc[hit, "kickoff"].iloc[0]
    later = base[(base.kickoff > kick) & base.team.isin(teams)].set_index(key).index
    moved = ~np.isclose(a.loc[later].to_numpy(float), b.loc[later].to_numpy(float), equal_nan=True)
    assert moved.any(), "later games should see the rewritten game in their history"


@needs_data
def test_future_rows_get_features_and_no_outcome():
    """A game that has not been played gets a full feature row built only from the past."""
    pg = load.player_games()
    pg = pg[pg.season >= pg.season.max() - 1].reset_index(drop=True)
    last_game = pg[pg.kickoff == pg.kickoff.max()].game_id.iloc[0]
    held = pg[pg.game_id == last_game].copy()
    fut = held[["player_id", "player_display_name", "position", "position_group", "season", "week",
                "season_type", "game_id", "team", "opponent_team", "kickoff", "game_type"]].copy()
    full = F.build(pg)
    asif = F.build(pg[pg.game_id != last_game], future=fut)
    cols = [c for c in F.feature_list("fri") if not c.startswith(("vac_", "own_"))]
    key = ["game_id", "player_id"]
    a = full[full.game_id == last_game].set_index(key)[cols].sort_index()
    b = asif[asif.game_id == last_game].set_index(key)[cols].sort_index()
    assert asif[asif.game_id == last_game].future.all()
    pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-9, atol=1e-9)


def _hold_out_last_game(monkeypatch):
    """Pretend the most recent played game has not happened: unplayed in the schedule, absent from the stats."""
    g = load.games().copy()
    gid = g[g.played].sort_values("kickoff").game_id.iloc[-1]
    g.loc[g.game_id == gid, ["played", "home_score", "away_score"]] = [False, np.nan, np.nan]
    pg = load.player_games()
    truth = pg[pg.game_id == gid]
    pg = pg[pg.game_id != gid].reset_index(drop=True)
    monkeypatch.setattr(load, "games", lambda: g)
    monkeypatch.setattr(load, "player_games", lambda report=None: pg)
    return gid, g[g.game_id == gid].iloc[0], truth


@needs_data
def test_live_run_refuses_a_game_with_no_injury_report(monkeypatch):
    from nfl.live import weekly
    gid, row, _ = _hold_out_last_game(monkeypatch)
    real = weekly.read_injuries
    wk = int(row.week)

    def without_this_week(season):
        inj = real(season)
        return inj[inj.week != wk]

    monkeypatch.setattr(weekly, "read_injuries", without_this_week)
    now = weekly.kickoff_utc(pd.Series([row.kickoff])).iloc[0] - pd.Timedelta(hours=10)
    res, skipped, due = weekly.project(now, [])
    assert list(due.game_id) == [gid]
    assert res.empty                                    # nothing projected ...
    assert list(skipped.game_id) == [gid]               # ... and the game is named as refused
    assert "no injury report" in skipped.reason.iloc[0]


@needs_data
@pytest.mark.skipif(not (Path(__file__).resolve().parents[1] / "live" / "reference_fri.csv.gz").exists(),
                    reason="run nfl/probs.py first")
def test_live_run_projects_a_held_out_game_before_kickoff(monkeypatch):
    from nfl.live import weekly
    gid, row, truth = _hold_out_last_game(monkeypatch)
    now = weekly.kickoff_utc(pd.Series([row.kickoff])).iloc[0] - pd.Timedelta(hours=10)
    res, skipped, due = weekly.project(now, [])
    assert skipped.empty and set(res.game_id) == {gid}
    assert (res.made_at_utc < res.kickoff_utc).all()                  # stamped before kick-off
    assert (res.projection > 0).all()
    assert (res.q10 <= res.q50).all() and (res.q50 <= res.q90).all()
    assert res[res.stat == "pass_yds"].team.nunique() == 2            # one starting quarterback a side
    # nobody the injury report ruled out is projected
    inj = weekly.read_injuries(int(row.season))
    out = inj[(inj.week == int(row.week)) & inj.report_status.isin(("Out", "Doubtful"))].gsis_id
    assert not res.player_id.isin(out).any()
    # and the projections are in the right postcode: closer to what happened than a flat zero
    j = res[res.stat == "rec_yds"].merge(truth[["player_id", "receiving_yards"]], on="player_id")
    assert len(j) >= 4
    assert (j.projection - j.receiving_yards).abs().mean() < j.receiving_yards.abs().mean()
