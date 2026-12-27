"""Test 133: the band sheet with the race's prize filled and blank, priced only at the band TAB's first price falls in."""
import os
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "research", "greyhound"))
import open_brief as OB        # noqa: E402
import topaz_prize_sheet as S  # noqa: E402
import topaz_round80 as R80    # noqa: E402
import topaz_round81 as R81    # noqa: E402
import topaz_round82 as R82    # noqa: E402


def field(races=60, n=6, seed=3):
    g = np.random.default_rng(seed)
    N = races * n
    race = np.repeat(np.arange(races), n)
    day = np.repeat(pd.date_range("2025-02-03", periods=races, freq="2D").values, n)
    price = np.round(np.exp(g.uniform(np.log(1.6), np.log(30), N)), 2)
    price[:2] = [1.05, 60.0]                                  # off both ends of the ladder: no order can fire
    X = pd.DataFrame({"lp_ours": np.log(R80.race_share(g.normal(0, 1, N), race)), "prize": g.normal(0, 1, N),
                      "lp_tab": 0.0, "gap": 0.0, "tab_book": 1.2})
    late = np.repeat(g.integers(0, 2, races), n)
    R = pd.DataFrame({"race_id": race, "date": day, "price": price, "n_bet": (n + late).astype(float)})
    y = X.lp_ours.values + 0.6 * X.prize.values + g.normal(0, .2, N)
    par = dict(objective="regression", num_leaves=7, min_data_in_leaf=5, verbose=-1, seed=1)
    bst = [lgb.train(par, lgb.Dataset(X, y * s), num_boost_round=20) for s in (.3, .5)]
    models = [(pd.Period("2025-02", "M"), bst[0]), (pd.Period("2025-04", "M"), bst[1])]
    t = pd.DataFrame({"race_id": race, "date": day, "price": price, "ded": late * .1, "n_later": late.astype(float),
                      "won": 0, "q": R80.race_share(X.lp_ours.values, race), "full": True})
    return R, X, models, t


def test_two_ends_of_one_band_give_the_whole_ladders_bets():
    R, X, models, t = field()
    inv, later = S.field_prices(R, X.lp_ours.values, np.full(len(R), 1.2))
    bet, paid, u = S.sheet_bets(t, S.band_chances(R, X, inv, later, models))
    # the whole ladder, as round 82 prices it
    P = np.full((len(R), len(R81.GRID)), np.nan)
    for (M, b), rows in zip(models, (R.date < "2025-04-01", R.date >= "2025-04-01")):
        i = np.flatnonzero(rows.values)
        sh = R80.Sheet(X.iloc[i], X.lp_ours.values[i], inv[i], later[i], R.race_id.values[i],
                       lambda Z, m=b: m.predict(Z, raw_score=True), hold_book=False)
        P[i] = np.column_stack([sh.chance(np.full(len(i), g)) for g in R81.GRID])
    valid, ks = R82.band_orders(P, R82.paid_at(R81.GRID, t.ded.values), OB.MARGIN, 1.0)
    hit, k = R81.fire(valid, ks, R81.band_of(t.price.values, R81.GRID))
    want = np.where(hit, np.clip(k, 0, OB.CAP) / OB.UNIT, 0.0)
    assert 10 < bet.sum() < len(t) and not bet[:2].any()
    assert (bet == (want > 0)).all() and np.allclose(u, want)
    assert np.allclose(paid, 1 + (t.price - 1) * (1 - t.ded))


def test_only_the_search_months_and_whole_races_are_priced():
    R, X, models, t = field()
    inv, later = S.field_prices(R, X.lp_ours.values, np.full(len(R), 1.2))
    inv[13] = np.nan                                          # race 2 cannot be priced
    e = S.band_chances(R, X, inv, later, models, hi="2025-05-01")
    on = np.isfinite(e).all(axis=1)
    assert not on[R.race_id == 2].any() and not on[(R.date >= "2025-05-01").values].any()
    assert on[((R.race_id == 3) & (R.date < "2025-05-01")).values].all()


def test_the_field_shares_the_book_left_by_later_scratchings():
    R = pd.DataFrame({"race_id": [1, 1, 1], "n_bet": [4., 4., 4.]})
    inv, later = S.field_prices(R, np.log([.5, .3, .2]), np.full(3, 1.2))
    # one of four came out after the open: a quarter of the 1.2 book is its, 0.9 is shared by the three that ran
    assert np.allclose(later, 0.3) and np.allclose(inv, [.45, .27, .18])


def test_the_tab_open_model_prices_the_blank_rows_with_the_same_fit(monkeypatch):
    R, X, _, _ = field(races=80)
    blank = X.assign(prize=np.nan)
    seen = []

    def walk(R_, X_):
        import lightgbm
        b = lightgbm.train(dict(objective="regression", num_leaves=7, min_data_in_leaf=5, verbose=-1),
                           lightgbm.Dataset(X_[["lp_ours", "prize"]], X_.lp_ours + X_.prize), num_boost_round=20)
        seen.append(b.bst)
        out = np.full(len(X_), np.nan)
        out[100:] = b.predict(X_.iloc[100:][["lp_ours", "prize"]])
        return out, []
    monkeypatch.setattr(S.R80, "walk_tab_open", walk)
    real = lgb.train
    f, b = S.tab_open_twice(R, X, blank)
    assert lgb.train is real
    assert np.isnan(b[:100]).all() and np.allclose(b[100:], seen[0].predict(blank.iloc[100:][["lp_ours", "prize"]]))
    assert np.allclose(f[100:], seen[0].predict(X.iloc[100:][["lp_ours", "prize"]])) and np.abs(f[100:] - b[100:]).max() > .01


def test_the_report_runs_and_the_difference_is_filled_less_blank(capsys):
    R, X, models, t = field()
    inv, later = S.field_prices(R, X.lp_ours.values, np.full(len(R), 1.2))
    a = S.sheet_bets(t, S.band_chances(R, X, inv, later, models))
    none = (np.zeros(len(t), bool), a[1], np.zeros(len(t)))
    S.report(t, {"the band sheet": none}, {"the band sheet": a})
    out = capsys.readouterr().out
    units = S.tally(t, a, np.ones(len(t), bool))["units"]
    assert f"| all 19 months | the band sheet | filled | {int(a[0].sum()):,} |" in out and f"{units:+,.1f} (" in out


def test_before_grv_publishes_the_preview_every_input_built_from_it_is_nought():
    import pytest
    df = pd.DataFrame({"pv_FAST": [1., 0.], "pv_len": [40, 12], "pv_bestbet": [1., 0.], "tip_rank": [1., 0.], "race_tips": [4., 4.],
                       "analyst_len": [90, 90], "has_suggested": [1., 1.], "tip_top": [1., 0.], "grv_rating": [80., 70.],
                       "race_prize_log": [7., 7.]})
    b = S.P.without(df, "preview")
    gone = [c for c in df if c not in ("grv_rating", "race_prize_log")]
    assert (b[gone] == 0).all().all() and b[["grv_rating", "race_prize_log"]].equals(df[["grv_rating", "race_prize_log"]])
    assert S.P.without(df, "prize").race_prize_log.isna().all() and S.P.without(df, "prize").pv_len.equals(df.pv_len)
    with pytest.raises(ValueError):
        S.P.without(df.drop(columns="tip_rank"), "preview")


def test_the_card_before_the_tips_are_out_reads_as_the_test_has_it():
    from greyhound.races import tip_features
    d = pd.DataFrame({"race_id": [1, 1], "dog": [5, 6], "box": [1, 2]})
    r = pd.DataFrame({"race_id": [1], "tips": [[]], "analyst_len": [0], "has_suggested": [0.]})
    out, cols = tip_features(d, r)
    assert set(cols) == set(S.P.TIPS) and (out[cols] == 0).all().all()


def test_a_race_grv_has_put_nothing_out_for():
    import pytest
    import topaz_prize as P
    df = pd.DataFrame({"pv_len": [5.0], "pv_bestbet": [1.0], "pv_WIN": [1.0], "tip_rank": [1.0], "race_tips": [4.0], "analyst_len": [9.0],
                       "has_suggested": [1.0], "tip_top": [1.0], "grv_rating": [88.0], "elo": [1500.0], P.PRIZE: [7.0]})
    b = P.without(df, "grv")
    assert np.isnan(b.grv_rating[0]) and b.elo[0] == 1500 and b[P.PRIZE][0] == 7
    assert (b[[c for c in df if c.startswith("pv_") or c in P.TIPS]] == 0).all().all() and df.grv_rating[0] == 88
    assert P.without(df, "preview").grv_rating[0] == 88                  # Test 134 left the rating in
    with pytest.raises(ValueError, match="rating"):
        P.without(df.drop(columns="grv_rating"), "grv")
