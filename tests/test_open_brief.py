"""The open brief: the lock, the walk's blinds and the score, on hand-worked numbers."""
import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import open_brief as OB          # noqa: E402


def table(days, dogs=4, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for i, d in enumerate(days):
        q = rng.dirichlet(np.ones(dogs) * 3)
        w = rng.choice(dogs, p=q)
        for j in range(dogs):
            rows.append(dict(race_id=1000 + i, dog=f"{i}-{j}", date=pd.Timestamp(d), won=int(j == w), p_book=q[j],
                             price=round(0.9 / q[j], 2), ded=0.0, n_later=0, q=q[j], full=True, tab=q[j], p_open=q[j],
                             x_a=float(rng.normal())))
    return pd.DataFrame(rows)


def saved(tmp_path, t):
    late = (t.date >= OB.HOLDOUT).values
    for where, part in (("search", t[~late]), ("vault", t[late])):
        (tmp_path / where).mkdir()
        part.reset_index(drop=True).to_pickle(tmp_path / where / "races.pkl.gz", compression="gzip")
        (tmp_path / where / "meta.json").write_text(json.dumps({"inputs": ["x_a"], "cats": []}))
    return tmp_path


def test_the_search_stops_if_it_ever_holds_a_locked_race(tmp_path):
    d = saved(tmp_path, table(["2026-08-30", "2026-08-31", "2026-09-01"]))
    assert OB.load(d / "search").t.race_id.nunique() == 2
    assert OB.load(d / "search", final=True).t.race_id.nunique() == 3
    t = table(["2026-08-31", "2026-09-01"])
    t.to_pickle(d / "search" / "races.pkl.gz", compression="gzip")
    with pytest.raises(RuntimeError, match="2026-09-01"):
        OB.load(d / "search")


def test_a_method_sees_only_the_races_before_and_no_result_of_the_races_it_prices():
    b = OB.Brief(table(["2024-10-05", "2024-11-05", "2024-12-20", "2025-01-10"]), None, {"inputs": ["x_a"], "cats": []})
    seen = []

    def method(train, price, view, month):
        seen.append((str(month), sorted(train.date.dt.strftime("%Y-%m").unique()),
                     sorted(price.date.dt.strftime("%Y-%m").unique())))
        assert price[OB.RESULTS].isna().all().all() and train.won.notna().all()
        return np.full(len(price), 5.0)                     # any positive scale
    p = OB.walk(method, b, say=lambda s: None)
    assert seen == [("2024-11", ["2024-10"], ["2024-11", "2024-12"]),
                    ("2025-01", ["2024-10", "2024-11", "2024-12"], ["2025-01"])]
    assert np.isnan(p[:4]).all() and np.allclose(p[4:], 0.25)        # October is before the walk; the rest sum to one
    assert b.t.won.notna().all()                                     # the blanks are on a copy


def test_a_method_that_leaves_a_runner_unpriced_stops():
    b = OB.Brief(table(["2024-11-05"]), None, {"inputs": [], "cats": []})
    with pytest.raises(ValueError):
        OB.walk(lambda tr, pr, v, m: np.r_[np.nan, np.ones(len(pr) - 1)], b, say=lambda s: None)


def test_the_live_rule_by_hand():
    # $4.00 with a 10% deduction pays 1 + 3 x 0.9 = 3.70, which needs 27.03%; our 35% is 7.97 points over
    # a quarter of Kelly: 0.25 x (3.70 x 0.35 - 1) / 2.70 = 0.0273148, over 0.0187 = 1.46069 units
    # BSP at 30% says 1.46069 x (3.70 x 0.30 - 1) = +0.160676; the dog lost, so realised is -1.46069
    t = pd.DataFrame({"race_id": [1, 1], "date": pd.to_datetime(["2025-03-01"] * 2), "price": [4.0, 1.5],
                      "ded": [0.1, 0.0], "q": [0.30, 0.70], "full": [True, True], "won": [0, 1], "n_later": [0, 0]})
    p = np.array([0.35, 0.65])
    m, paid, u = OB.bets(t, p)
    assert m.tolist() == [True, False] and paid[0] == pytest.approx(3.7) and u[0] == pytest.approx(1.46069, abs=1e-4)
    v, r, n, staked = OB.day_units(t, p, np.ones(2, bool))
    assert n == 1 and v.sum() == pytest.approx(0.160676, abs=1e-5) and r.sum() == pytest.approx(-1.46069, abs=1e-4)
    assert staked == pytest.approx(1.46069, abs=1e-4)


def test_score_against_the_open_model_by_hand():
    t = pd.DataFrame({"race_id": [1, 1], "date": pd.to_datetime(["2025-03-01"] * 2), "price": [2.0, 2.0],
                      "ded": [0.0, 0.0], "q": [0.5, 0.5], "full": [True, True], "won": [1, 0], "n_later": [0, 0],
                      "tab": [0.8, 0.2]})
    s = OB.score(t, np.array([0.6, 0.4]), np.array([0.7, 0.3]), "2025-02-01", OB.HOLDOUT)
    assert s["ll"] == pytest.approx(-np.log(0.6)) and s["ll_gain"] == pytest.approx(np.log(0.6 / 0.7))
    # distance: 0.5 ln(0.5 / 0.6) + 0.5 ln(0.5 / 0.4) = 0.020411; TAB's 0.5 ln(0.5/0.8) + 0.5 ln(0.5/0.2) = 0.223144
    assert s["dist"] == pytest.approx(20.411, abs=1e-2) and s["closed"] == pytest.approx(1 - 20.411 / 223.144, abs=1e-3)


def test_mixing_a_model_with_itself_changes_nothing():
    race = np.array([1, 1, 1])
    p = np.array([0.5, 0.3, 0.2])
    assert np.allclose(OB.mix([p, p], race), p)
    assert np.allclose(OB.mix([p, np.array([0.2, 0.3, 0.5])], race, [1.0, 0.0]), p)


def test_the_same_bets_and_money_judges_the_ranking_not_the_confidence():
    """TAB misprices each dog. One model knows the truth; one knows it with noise; one ranks as the noisy one does and is
    half as sure. The live rule gives the last two different money; at the same bets and money they come out near
    alike, and the model that knows the truth beats both."""
    t = table([d.strftime("%Y-%m-%d") for d in pd.date_range("2025-01-01", periods=400)], dogs=6, seed=3)
    rng = np.random.default_rng(1)
    race, truth = t.race_id.values, np.log(t.q.values)
    miss = rng.normal(0, 0.3, len(t))
    tab = OB.softmax(truth + miss, race)
    t["price"] = 0.95 / tab
    noisy = truth + rng.normal(0, 0.2, len(t))
    sure = OB.softmax(noisy, race)
    half = OB.softmax((noisy + np.log(tab)) / 2, race)
    m = np.ones(len(t), bool)
    b, _, u = OB.bets(t, sure)
    itself, less, best = (OB.matched(t, p, sure, m) for p in (sure, half, OB.softmax(truth, race)))
    assert itself["n"] == b.sum() > 100 and itself["gain"] == pytest.approx(0, abs=1e-2)
    assert less["n"] == best["n"] == b.sum()
    for o in (less, best):
        assert o["staked"] == pytest.approx(u[b].sum(), rel=1e-4)
    assert OB.bets(t, half)[0].sum() < 0.7 * b.sum()                  # half as sure bets far fewer by the live rule
    assert best["per"] > itself["per"] and best["said"] == pytest.approx(best["per"])      # the truth is worth what it says
    assert itself["said"] > itself["per"]                                                  # noise promises too much
    assert abs(less["per"] - itself["per"]) < 0.25 * itself["per"]


def test_learnt_weights_find_the_mix_that_made_the_truth():
    """BSP's chances are TAB's to the 0.4 times a model's to the 0.8: the weights come back, from earlier races only."""
    t = table([d.strftime("%Y-%m-%d") for d in pd.date_range("2024-11-01", periods=420)], dogs=6, seed=5)
    rng = np.random.default_rng(2)
    race = t.race_id.values
    a, c = OB.softmax(rng.normal(size=len(t)), race), OB.softmax(rng.normal(size=len(t)), race)
    t["tab"], t["q"] = a, OB.softmax(0.4 * np.log(a) + 0.8 * np.log(c), race)
    p, w = OB.learnt([c], t)
    assert w == pytest.approx([0.4, 0.8], abs=0.01)
    early = (t.date < "2025-03-01").values
    assert np.isnan(p[early]).all() and np.allclose(p[~early], t.q[~early], atol=1e-3)


def test_the_states_are_read_apart(capsys):
    a, c = table(["2025-03-01"] * 40, seed=1), table(["2025-04-01"] * 40, seed=2)
    c["race_id"] += 5000
    t = pd.concat([a.assign(state="VIC"), c.assign(state="SA")], ignore_index=True)
    t["price"], t["p_open"] = 1.3 / t.q, OB.softmax(np.log(t.q) + 0.1, t.race_id.values)
    b = OB.Brief(t, None, {"inputs": [], "cats": []})
    OB.report({"the open model": t.p_open.values, "x": t.q.values}, b, [("all", "2025-02-01", OB.HOLDOUT)])
    out = capsys.readouterr().out
    assert "| SA | x | 40 |" in out and "| VIC | x | 40 |" in out
    OB.report({"the open model": a.p_open.values}, OB.Brief(a, None, {}), [("all", "2025-02-01", OB.HOLDOUT)])
    assert "By state" not in capsys.readouterr().out


def test_the_verdict_is_read_at_the_same_bets_and_money():
    s = dict(ll_gain=0.002, ll_se=0.001, u_gain=-60.0, same=dict(gain=20.0, se=8.0))
    assert OB.verdict(s).startswith("PASSED") and "-60.0" in OB.verdict(s)          # fewer by the live rule, still a pass
    assert OB.verdict({**s, "same": dict(gain=-1.0, se=8.0)}).startswith("NOT PASSED")
    assert OB.verdict({**s, "ll_gain": -0.001}).startswith("NOT PASSED")
    assert OB.verdict({**s, "same": {}}).startswith("NOT PASSED")


def test_the_final_run_end_to_end(tmp_path, monkeypatch, capsys):
    import json as J
    import open_brief_methods as OM
    search = pd.concat([table(["2025-03-01"] * 30, seed=1).assign(state="VIC"),
                        table(["2026-05-01"] * 30, seed=2).assign(state="SA")], ignore_index=True)
    search["race_id"] = search.groupby(["state", "race_id"]).ngroup()
    vault = pd.concat([table([d] * 25, seed=i).assign(state=st) for i, (d, st) in enumerate(
        [("2026-09-05", "VIC"), ("2026-10-05", "SA"), ("2026-11-05", "VIC"), ("2026-12-05", "SA")], 3)], ignore_index=True)
    vault["race_id"] = 9000 + vault.groupby(["date", "race_id"]).ngroup()
    late = vault.date >= np.datetime64("2026-12-01")
    for x in (search, vault):
        x["price"], x["p_open"] = 1.3 / x.q, OB.softmax(np.log(x.q) + 0.1 * (x.dog.astype(str).str[-1] == "1"), x.race_id.values)
    seen = []

    def fake(train, price, view, month):                              # BSP itself, so it must pass where BSP exists
        assert price.won.isna().all() and price.q.isna().all() and train.date.max() < np.datetime64(month.start_time)
        seen.append(str(month))
        return price.price.astype(float).rdiv(1.0).values
    vault.loc[late, "q"], vault.loc[late, "full"] = np.nan, False
    for part, x in (("search", search), ("vault", vault)):
        (tmp_path / part).mkdir()
        x.to_pickle(tmp_path / part / "races.pkl.gz")
    (tmp_path / "search" / "meta.json").write_text(J.dumps({"inputs": [], "cats": []}))
    spec = {"name": "x", "tries": ["a", "b"], "weights": [0.5, 0.5], "states": ["SA", "VIC"]}
    (tmp_path / "open_brief_final.json").write_text(J.dumps(spec))
    monkeypatch.setattr(OB, "HERE", tmp_path)
    monkeypatch.setattr(OB, "OUT", tmp_path)
    monkeypatch.setattr(OM, "method", lambda n: fake)
    monkeypatch.setattr(OM, "needs_runs", lambda n: False)
    assert OB.main(["final"]) == 0
    out = capsys.readouterr().out
    assert set(seen) == {"2026-09", "2026-11"}                        # only the refits the locked months need
    assert "PASSED" in out and "| the locked months | x | 100 |" in out and "| December (no BSP yet) | x | 25 |" in out
    assert "By state, 2026-09-01 to the end" in out
    (tmp_path / "open_brief_final.json").write_text(J.dumps({**spec, "states": ["VIC"]}))
    assert OB.main(["final"]) == 1 and "nothing read" in capsys.readouterr().out
    (tmp_path / "open_brief_opened.json").write_text("{}")
    assert OB.main(["final"]) == 1 and "opened once already" in capsys.readouterr().out


# ---- what a live card can read of a dog's earlier runs (22 Dec 2026) --------------------------------------------------

def past(months=5, dogs=12, seed=0):
    """Four-dog races every third day, each with a BSP chance and a different starting price chance."""
    rng = np.random.default_rng(seed)
    rows = []
    for i, d in enumerate(pd.date_range("2026-01-02", periods=months * 10, freq="3D")):
        pick = rng.permutation(dogs)[:4]
        b, s = rng.dirichlet(np.ones(4) * 3), rng.dirichlet(np.ones(4) * 3)
        order = rng.permutation(4)
        for j in range(4):
            rows.append(dict(race_id=i, dog=f"d{pick[j]}", date=d, track="A", distance=400, field=4, box=j + 1, h_finish=order[j] + 1.0,
                             h_margin=float(order[j]), h_won=float(order[j] == 0), h_time=23.0 + order[j] / 10, h_split=5.0,
                             h_p_sp=s[j], h_p_mkt=b[j]))
    return pd.DataFrame(rows)


def test_a_runs_bsp_is_out_on_the_eighth_of_the_next_month():
    import open_brief_methods as OM
    run = np.array(["2026-11-30", "2026-11-01", "2026-11-30", "2026-10-31", "2026-12-01", "2025-12-31", "2025-12-31"], "datetime64[D]")
    race = np.array(["2026-12-07", "2026-12-08", "2026-12-08", "2026-12-01", "2026-12-31", "2026-01-07", "2026-01-08"], "datetime64[D]")
    assert OM.published(run, race).tolist() == [False, True, True, True, False, False, True]


def test_the_market_rating_as_published_is_the_rating_a_live_morning_would_work_out():
    """Each race day worked out from scratch: the runs published by that day at BSP, the ones since at their starting price."""
    import open_brief_harness as HX
    import open_brief_methods as OM
    runs = past()
    P = HX.prepare(runs)
    got = HX.ratings_as_published(P, HX.MARKET)
    day = P["day"].astype("datetime64[D]")
    want = np.zeros_like(got)
    for d in np.unique(day):
        known = np.repeat(OM.published(day, d), P["end"] - P["cut"])
        o = HX.ratings({**P, "pm": np.where(known, P["pm"], P["ps"])}, True, **HX.MARKET)
        now = np.repeat(day == d, P["end"] - P["cut"])
        want[now] = o[now]
    assert np.allclose(got, want) and not np.allclose(got, HX.ratings(P, True, **HX.MARKET))


def test_a_dogs_earlier_runs_are_read_at_what_was_known(monkeypatch):
    import open_brief_methods as OM
    runs = past()
    t = runs[runs.date >= "2026-04-01"].reset_index(drop=True).assign(track_now="A")
    seen = {}
    for how in ("bsp", "sp", "pub"):
        monkeypatch.setattr(OM, "MARKET_AS", how)
        bank = OM.run_tokens(runs)
        seen[how] = OM.sequences(t, bank, 4)
    mkt, sp = bank[3].index("mkt"), bank[3].index("sp")
    assert np.array_equal(seen["sp"][..., mkt], seen["sp"][..., sp], equal_nan=True)
    there, day = seen["bsp"][..., -1] == 1, t.date.values.astype("datetime64[D]")[:, None]
    out = OM.published(day - np.nan_to_num(seen["bsp"][..., -3] * 365.25).round().astype("timedelta64[D]"), day)
    assert (there & out).any() and (there & ~out).any()
    assert np.array_equal(seen["pub"][there & out], seen["bsp"][there & out], equal_nan=True)
    assert np.array_equal(seen["pub"][there & ~out], seen["sp"][there & ~out], equal_nan=True)


def test_a_version_named_for_what_it_reads_puts_the_setting_back(monkeypatch):
    import open_brief_methods as OM
    seen = []
    monkeypatch.setattr(OM, "gbm", lambda *a, **k: seen.append(OM.MARKET_AS) or 1)
    assert OM.method("gbm_same_pub")() == 1 and OM.method("gbm_same_sp")() == 1 and OM.method("gbm_same")() == 1
    assert seen == ["pub", "sp", "bsp"] and OM.MARKET_AS == "bsp"
    assert OM.needs_runs("net_big_pub") and OM.needs_runs("gbm_rate_sp") and "published" in OM.about("net_big_pub")
