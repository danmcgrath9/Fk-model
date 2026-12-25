"""The new blend's live path on made-up races: what is saved prices as the backtest's own code does."""
import gzip
import json
import os
import pickle
import sys
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "research", "greyhound"), ROOT, os.path.dirname(os.path.abspath(__file__))]
pytest.importorskip("jax")
pytest.importorskip("optax")
pytest.importorskip("lightgbm")
import open_brief as OB                     # noqa: E402
import open_brief_methods as OM             # noqa: E402
import topaz_best                           # noqa: E402
import topaz_blend as B                     # noqa: E402
import topaz_morning as M                   # noqa: E402
import topaz_round70 as R70                 # noqa: E402
from test_open_brief_methods import world   # noqa: E402


@pytest.fixture(scope="module")
def fitted():
    """Both halves fitted on made-up races to February 2025, and March's races with the walk's own chances for them."""
    old, R70.WALK_ROUNDS = R70.WALK_ROUNDS, 60
    try:
        t = world(races=900)
        t["x_lp_ours"] = t["x_gap"] = t["x_lp_tab"] = 0.0
        t["x_tab_book"], t["x_n_bet"] = 1.0, 6.0
        lt = np.log(t.tab.values)
        t["x_lp_tab"], t["x_lp_ours"] = lt.astype("float32"), (lt + 0.3 * t.x_a).astype("float32")
        r = pd.DataFrame({"race_id": t.race_id + 10 ** 6, "date": t.date - pd.Timedelta(days=30), "dog": t.dog,
                          "track": t.x_track, "distance": 400.0, "box": 1.0, "field": 6.0, "a": t.x_a, "h_finish": 1.0,
                          "h_won": t.won.astype(float), "h_margin": 0.0, "h_time": 23.0, "h_split": 5.0, "h_p_sp": t.q,
                          "h_p_mkt": t.q})
        b = OB.Brief(t, r, {"inputs": ["x_a", "x_noise", "x_lp_ours", "x_lp_tab", "x_gap", "x_tab_book", "x_n_bet"],
                            "cats": ["x_track"]})
        month, m = pd.Period("2025-03", "M"), (t.date >= "2025-03-01").values
        view = OB.Brief_view(b, r[r.date < "2025-03-01"])
        S = OM.sequences(t.assign(track_now=t.x_track.values), OM.run_tokens(r), 4)
        g = OM.gbm_fit(t[~m], view, month)
        n = OM.net_fit(t[~m], view, month, OM.run_tokens(view.runs), S[~m], fits=2, epochs=2, width=24, seq_width=8, last=4)
        parts = {"gbm": g, "net": n, "margin": B.MARGIN, "trained": "x", "inputs": b.meta["inputs"], "cats": b.meta["cats"]}
        late, race = t[m].reset_index(drop=True), t.race_id.values[m]
        whole = OB.mix([OB.share(OM.gbm_score(g, late), race), OB.share(OM.net_score(n, late, S[m]), race)], race)
        n["params"] = [B.plain_arrays(p) for p in n["params"]]
        return pickle.loads(pickle.dumps(parts)), late, S[m], whole
    finally:
        R70.WALK_ROUNDS = old


def test_saved_parts_price_without_jax_as_the_walk_does(fitted):
    parts, t, S, walked = fitted
    p, g, n = B.score(parts, t, S)
    assert np.abs(p - walked).max() < 1e-5
    assert np.allclose(pd.Series(p).groupby(t.race_id.values).sum(), 1) and np.std(n - g) > 0


def card_and_facts(t, S):
    """A night's card holding what is known before TAB opens, and Betwatch's field at TAB's first price."""
    n = len(t)
    name = [f"Dog {i}" for i in range(n)]
    ours = np.exp(t.x_lp_ours.astype(float).values)
    card = pd.DataFrame({"day": "2026-12-24", "race_key": t.race_id.astype(str), "venue": "P", "race_no": t.race_id.astype(str),
                         "box": "1", "dog_name": name, "race_id": t.race_id, "dog": t.dog,
                         "p_iso": ours / pd.Series(ours).groupby(t.race_id.values).transform("sum").values,
                         "x_a": t.x_a, "x_noise": t.x_noise, "x_track": t.x_track, "_row": np.arange(n)})
    facts = pd.DataFrame({"date": "2026-12-24", "bw_race": ["r%05d" % v for v in t.race_id], "dog_name": [x.upper() for x in name],
                          "price": t.price, "emergency": False, "venue": "P", "race_no": "1", "start": "x", "tab_first_t": "x"})
    return {"card": card, "S": S}, facts


def test_a_race_priced_at_tabs_open_gets_the_backtests_own_chance(fitted):
    parts, t, S, _ = fitted
    t = t.copy()
    for c, v in (("x_tab_book", (1 / t.price).groupby(t.race_id).transform("sum")), ("x_n_bet", 6.0)):
        t[c] = np.asarray(v, "float32") if np.ndim(v) else v
    c, facts = card_and_facts(t, S)
    ours = c["card"].p_iso.values
    tab = OB.share(1 / t.price.values, t.race_id.values)
    want, _, _ = B.score(parts, B.with_open(t, ours, tab, t.x_tab_book.values, t.x_n_bet.values), S)
    x = B.at_open(facts.sample(frac=1, random_state=1), c, parts)             # the feed's order does not matter
    got = x.set_index("_row").p_best.sort_index().values
    assert len(x) == len(t) and np.abs(got - want).max() < 1e-6
    price = x.price.values
    assert (x.best_bet.values == ((x.p_best - 1 / price >= 0.009 - 1e-12) & (1 / x.p_best < 15)
                                  & (x.best_kelly > 0)).values).all() and x.best_bet.any()
    assert (topaz_best.bets(x.p_best.values, price) <= x.best_bet.values).all()                 # its margin is the smaller


def test_a_race_with_a_dog_not_on_the_card_is_not_priced(fitted):
    parts, t, S, _ = fitted
    c, facts = card_and_facts(t, S)
    first = facts.bw_race.iloc[0]
    facts.loc[0, "dog_name"] = "STRANGER"
    x = B.at_open(facts, c, parts)
    assert first not in set(x.bw_race) and x.bw_race.nunique() == t.race_id.nunique() - 1


def test_the_watch_prices_with_the_blend_alone_and_stops_when_every_race_is_priced(monkeypatch):
    race = {"id": "r1", "date": "2026-12-24", "track": "P", "number": 1, "start": "2026-12-24T03:00:00Z", "runners": [
        {"id": i, "number": i, "name": f"DOG {i}", "scratched": None,
         "books": {"Tab": {"flucs": [[3.0 + i, "2026-12-23T20:00:00Z"]], "last": [3.0 + i, "2026-12-23T20:00:00Z"]}}}
        for i in range(1, 5)]}
    now = [datetime(2026, 12, 23, 20, 1, tzinfo=timezone.utc)]
    monkeypatch.setattr(M.topaz_iso, "at_open", lambda *a: pytest.fail("the current models were asked"))

    def sleep(s):
        now[0] += timedelta(seconds=s)
    asked = []

    def pricer(facts, races, at):
        asked.append(len(facts))
        return facts, [{"model": B.NAME, "placed": True}]
    bets, polls, seen, _ = M.watch("2026-12-24", None, None, None, now[0] + timedelta(hours=3), 30, lambda: [race],
                                   clock=lambda: now[0], sleep=sleep, pricer=pricer)
    assert asked == [4] and polls == 1 and seen == {"r1"} and bets == [{"model": "new blend", "placed": True}]


def test_the_watch_waits_for_the_card_when_the_feed_lists_only_some_races(monkeypatch):
    """26 Dec 2026: at 6:02am the feed listed 3 of the day's 36 races, all priced, and the watch ended there."""
    def race(k):
        return {"id": k, "date": "2026-12-26", "track": "P", "number": 1, "start": "2026-12-26T03:00:00Z", "runners": [
            {"id": f"{k}{i}", "number": i, "name": f"DOG {k}{i}", "scratched": None,
             "books": {"Tab": {"flucs": [[3.0 + i, "2026-12-25T18:00:00Z"]], "last": [3.0 + i, "2026-12-25T18:00:00Z"]}}}
            for i in range(1, 5)]}
    now = [datetime(2026, 12, 25, 19, 2, tzinfo=timezone.utc)]

    def sleep(s):
        now[0] += timedelta(seconds=s)
    feeds = [[race("a")], [race("a")], [race("a"), race("b")]]
    left = list(feeds)
    _, polls, seen, _ = M.watch("2026-12-26", None, None, None, now[0] + timedelta(hours=3), 30, lambda: left.pop(0),
                                clock=lambda: now[0], sleep=sleep, pricer=lambda f, r, at: (f, []), expect=2)
    assert polls == 3 and seen == {"a", "b"}


def test_a_past_day_is_carded_as_the_night_before_had_it(tmp_path):
    def rows(day, rid):
        return [{"raceId": rid, "meetingDate": day + "T00:00:00", "dogId": i, "place": i, "resultTime": 23.1, "startPrice": 4.0,
                 "weightInKg": 30.0, "prizeMoney": 500 // i, "scratched": i == 3, "rating": 70} for i in range(1, 5)]
    for ym, days in (("2026-11", ["2026-11-30"]), ("2026-12", ["2026-12-04", "2026-12-05", "2026-12-06"]), ("2027-01", ["2027-01-01"])):
        B.write(tmp_path / f"runs_SA_{ym}.json.gz", [r for k, d in enumerate(days) for r in rows(d, int(ym[-2:]) * 10 + k)])
    B.write(tmp_path / "races_VIC_2026-12.json.gz", [{"raceId": 1, "meetingDate": "2026-12-04"}, {"raceId": 2, "meetingDate": "2026-12-05"}])
    got, races = B.night_before(tmp_path, "2026-12-05", {"SA": [{"raceId": 121, "prizeMoney1": 1450}]})
    assert {r["prizeMoney"] for r in got["SA"]} == {1450}                  # the race's first prize, not what each dog won
    assert {r["prizeMoney"] for r in B.night_before(tmp_path, "2026-12-05")[0]["SA"]} == {None}
    assert [r["dogId"] for r in got["SA"]] == [1, 2, 4] and not got["VIC"] and [r["raceId"] for r in races] == [2]
    assert all(r[k] is None for r in got["SA"] for k in ("place", "resultTime", "startPrice", "weightInKg")) and got["SA"][0]["rating"] == 70
    d = B.stage(tmp_path, "2026-12-05", got, races, past=True)
    held = {f.name: {r["meetingDate"][:10] for r in B.read(f)} for f in d.glob("*.json.gz")}
    assert held == {"runs_SA_2026-11.json.gz": {"2026-11-30"}, "runs_SA_2026-12.json.gz": {"2026-12-04"},
                    "runs_SA_upcoming.json.gz": {"2026-12-05"}, "races_VIC_2026-12.json.gz": {"2026-12-04"},
                    "races_VIC_upcoming.json.gz": {"2026-12-05"}}


def test_kept_cards_carry_ours_on_from_the_research_walk(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_DIR", str(tmp_path / "model"))
    monkeypatch.setenv("CARDS_DIR", str(tmp_path / "cards"))
    for d in ("model", "cards", "walk"):
        (tmp_path / d).mkdir()
    pd.DataFrame({"race_id": [1, 1], "dog": ["7", "8"], "p_a": [.4, .6], "p_b": [.4, .6]}).to_csv(
        tmp_path / "walk" / f"walk_{B.WALK}.csv.gz", index=False)
    pd.to_pickle({"card": pd.DataFrame({"race_id": [1, 2], "dog": ["7", "9"], "p_iso": [.9, 1.0]})}, tmp_path / "cards" / "blend_2026-12-24.pkl.gz")
    assert B.out_of_sample(tmp_path / "walk") == 2
    w = pd.read_csv(tmp_path / "walk" / "walk_live.csv.gz")
    assert w.p_a.tolist() == [.4, .6, 1.0] and (w.p_a == w.p_b).all()                            # the walk's chance stands
    assert json.loads((tmp_path / "walk" / "walk_live.json").read_text())[0][0] == "live"
    B.out_of_sample(tmp_path / "walk")
    with gzip.open(tmp_path / "model" / "ours_walk.csv.gz", "rt") as fh:                          # kept for next week's train
        assert len(fh.read().split()) == 3
