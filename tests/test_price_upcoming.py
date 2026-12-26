"""research/greyhound/topaz_price_upcoming.py: the bet window, the input families and the sealed card's shape."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("lightgbm")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import topaz_price_upcoming as PU  # noqa: E402
import topaz_v1 as V1              # noqa: E402


def test_bet_window_is_the_test_12_rule():
    assert PU.bet_window(0.25) == (8.0, 13.0)          # a 50% edge needs $6.00, so the band's floor rules
    assert PU.bet_window(0.15) == (10.0, 13.0)          # 1.5 / 0.15 = $10
    assert PU.bet_window(0.10) is None                  # needs $15, above the $13 band
    assert PU.bet_window(1.5 / 13) == (13.0, 13.0)        # exactly $13 needed: a one-price window


def test_every_model_input_has_a_family():
    cols = V1.NUM + [f"{c}_rel" for c in V1.REL] + ["pv_DANGER", "pv_len", "tip_rank", "tip_top", "mkt_lsp_mean5"]
    fams = {c: PU.family(c) for c in cols}
    assert fams["elo_rel"] == "who beat whom (Elo)" and fams["margin_elo"] == "who beat whom (Elo)"
    assert fams["pv_DANGER"] == "GRV's preview" and fams["tip_rank"] == "GRV's tips"
    assert fams["box"] == "box and the draw" and fams["box_ratio"] == "box and the draw"
    assert fams["time_rating_band_rel"] == "time and split ratings" and fams["mkt_lsp_mean5"] == "market history"
    assert PU.family("trk_inside") == "the track's character" and PU.family("dog_type_surprise_rel") == "the track's character"
    assert PU.family("dog_won_91D") == "record and recent form"
    unplaced = sorted(c for c, f in fams.items() if f == "other")
    assert len(unplaced) <= 6, unplaced


def test_card_payload_keeps_the_asked_track_and_all_the_edges():
    card = pd.DataFrame({"race_id": [1, 1, 1, 2, 2], "track_name": ["Sandown Park"] * 3 + ["Healesville"] * 2,
                         "track": ["SAP"] * 3 + ["HVL"] * 2, "race_number": [1, 1, 1, 4, 4],
                         "start_time": ["2026-11-05T19:00:00"] * 3 + ["2026-11-05T13:00:00"] * 2,
                         "distance": [515] * 3 + [300] * 2, "grade": ["Mixed 4/5"] * 3 + ["5"] * 2,
                         "box": [1, 2, 3, 1, 2], "dog_name": ["A", "B", "C", "D", "E"],
                         "p_model": [0.6, 0.3, 0.1, 0.8, 0.2], "grv_price": [1.9, 3.0, 9.0, 1.3, 10.0],
                         "topaz_rating": [98, 90, 80, 95, 85], "tip_rank": [1, 2, 0, 1, np.nan],
                         "is_best_bet": [True, False, False, False, False], "last5": ["11211", "2", "x", "1", "3"]})
    card["our_price"] = 1 / card.p_model
    book = card.groupby("race_id").grv_price.transform(lambda s: (1 / s).sum())
    contrib = np.array([[0.4, 0.1], [0.0, 0.1], [-0.4, -0.2], [0.3, 0.0], [-0.3, 0.0]])
    out = PU.card_payload(card, contrib, ["who beat whom (Elo)", "box and the draw"], book, "2026-11-05", 1000, ["SANDOWN"])
    assert out["tracks"] == ["Sandown Park"] and len(out["races"]) == 1 and out["races"][0]["d"] == 515
    r = out["races"][0]["r"]
    assert [x[1] for x in r] == ["A", "B", "C"] and r[0][5] == 1 and r[0][6] == 1 and r[1][5] == 2
    elo = out["fam"].index("who beat whom (Elo)")
    assert [elo, round(100 * (np.exp(0.4) - 1))] in r[0][8]
    # E at Healesville: 20% at $10 is a 100% edge inside $8-$13, kept as a paper bet though the track is not shown
    assert out["edges"] == [["Healesville", "4", "2", "E", 0.2, 10.0]]


def test_saved_model_predicts_the_same_after_align(tmp_path, monkeypatch):
    import topaz_walk as W
    rng = np.random.default_rng(0)
    n = 4000
    X = pd.DataFrame({"a": rng.normal(size=n), "b": rng.normal(size=n),
                      "track": pd.Categorical(rng.choice(["MEP", "SAP"], n)),
                      "grade": pd.Categorical(rng.choice(["4", "5"], n)), "sex": pd.Categorical(rng.choice(["D", "B"], n))})
    race = pd.Series(np.repeat(np.arange(n // 8), 8))
    y = pd.Series(np.where(np.arange(n) % 8 == 0, 1.0, 0.0))
    monkeypatch.setattr(W, "ROUNDS_A", 20)
    bst = W.fit_fixed(X, y.values, race, np.ones(n), 20)
    monkeypatch.setattr(PU, "MODEL_DIR", tmp_path)
    bst.save_model(str(tmp_path / "model.txt"))
    (tmp_path / "meta.json").write_text('{"cols": ["a", "b", "track", "grade", "sex"], "fit_races": 500, "last_day": "x", "trained": "y"}')
    loaded, meta = PU.load_model()
    # tonight's frame has its columns in another order, one extra input and the categories as plain text
    tonight = X.assign(extra=1.0)[["extra", "sex", "b", "grade", "a", "track"]].astype({"track": str, "grade": str, "sex": str})
    Xa = PU.align(tonight, meta["cols"])
    assert list(Xa.columns) == meta["cols"]
    assert np.allclose(loaded.predict(Xa, raw_score=True), bst.predict(X, raw_score=True))
    assert loaded.predict(Xa, pred_contrib=True).shape == (n, 6)


def test_history_files_start_at_the_given_month(tmp_path):
    for n in ("runs_VIC_2019-12.json.gz", "runs_VIC_2020-01.json.gz", "races_VIC_2021-05.json.gz",
              "runs_VIC_upcoming.json.gz", "notes.txt"):
        (tmp_path / n).write_text("x")
    names = lambda fs: [f.name for f in fs]                                          # noqa: E731
    assert names(PU.history_files(tmp_path)) == ["races_VIC_2021-05.json.gz", "runs_VIC_2019-12.json.gz",
                                                 "runs_VIC_2020-01.json.gz", "runs_VIC_upcoming.json.gz"]
    assert names(PU.history_files(tmp_path, "2020-01")) == ["races_VIC_2021-05.json.gz", "runs_VIC_2020-01.json.gz",
                                                            "runs_VIC_upcoming.json.gz"]


def test_compare_prices_measures_two_builds_of_one_card():
    a = pd.DataFrame({"race_id": [1, 1, 2, 2], "dog": [10, 11, 20, 21], "p_model": [0.6, 0.4, 0.3, 0.7]})
    b = pd.DataFrame({"race_id": [1, 1, 2, 2], "dog": [10, 11, 20, 21], "p_model": [0.5, 0.5, 0.35, 0.65]})
    c = PU.compare_prices(a, b)
    # differences 0.1, 0.1, 0.05, 0.05; race 1's top pick ties in b (argmax takes the first, dog 10), race 2 agrees
    assert c["n"] == 4 and c["races"] == 2 and abs(c["mean_abs"] - 0.075) < 1e-12 and abs(c["max_abs"] - 0.1) < 1e-12
    assert c["top_same"] == 2 and c["corr"] > 0.9


def test_fetch_day_calls_every_race_at_once_and_keeps_the_card_order():
    import threading
    from greyhound.topaz import TopazClient
    sys.path.insert(0, os.path.dirname(__file__))
    from test_topaz import Resp

    races = [{"raceId": r, "meetingDate": "2026-11-06", "meetingId": 9, "trackCode": "SAN", "distance": 515,
              "incomingGrade": "5", "raceStart": f"2026-11-06T0{r}:00:00Z"} for r in (3, 1, 2)]

    class ByPath:                                   # answers by path, so thread order cannot matter
        def __init__(self):
            self.seen, self.lock = [], threading.Lock()

        def get(self, url, headers=None, params=None, timeout=None):
            with self.lock:
                self.seen.append(url.split("/v1/", 1)[-1] if "/v1/" in url else url)
            if url.endswith("race/upcoming"):
                return Resp(200, races)
            if url.rstrip("/").endswith("/race"):           # by authority: a smaller card, so upcoming's is kept
                return Resp(200, races[:1])
            rid = int(url.rstrip("/").split("/race/")[1].split("/")[0])
            if url.endswith("/runs/form"):
                return Resp(200, [{"runId": rid * 10, "dogId": rid, "rating": 80, "startPrice": 3.0}])
            return Resp(200, [{"runId": rid * 10, "dogId": rid, "boxNumber": 1, "dogName": f"D{rid}"},
                              {"runId": rid * 10 + 1, "dogId": rid + 100, "boxNumber": None, "dogName": "reserve"}])

    s = ByPath()
    c = TopazClient("k", session=s, sleep=lambda _: None, max_per_minute=100000)
    rows, got_races, names = PU.fetch_day(c, "2026-11-06", workers=4)
    assert [r["raceId"] for r in rows] == [3, 1, 2]                  # /race/upcoming's order, one runner each
    assert all(r["rating"] == 80 and r["startPrice"] == 3.0 for r in rows)      # the form row merged by run
    assert c.calls == 8 and len(s.seen) == 8                         # upcoming, by authority, two a race
    assert names["endpoint"] == "/race/upcoming"


def test_rule_bets_blend_then_the_tested_rule(monkeypatch):
    # one race, our chances 50/50; GRV $1.50 and $6.00 (66.7% + 16.7%, so 80/20 with the book out); blend weights 1, 0
    monkeypatch.setenv("PRICE_BLEND", "1,0")
    card = pd.DataFrame({"race_id": [1, 1], "p_model": [0.5, 0.5], "grv_price": [1.5, 6.0], "track_name": ["X", "X"],
                         "track": ["X", "X"], "race_number": [1, 1], "box": [1, 2], "dog_name": ["A", "B"]})
    card["grv_pct"] = 1 / card.grv_price
    bets, w = PU.rule_bets(card)
    # blended $2.00 each; B's $6 is 3x it, A's $1.50 is not 1.3x. Kelly on 0.5 x 0.5 + 0.5 x 0.2 = 0.35 at $6:
    # (0.35 x 6 - 1) / 5 = 0.22, x75 = 16.5 units, capped at 4
    assert w == [1.0, 0.0] and len(bets) == 1
    assert bets[0][3] == "B" and bets[0][5] == 0.5 and bets[0][6] == 6.0 and bets[0][7] == 4.0


def test_vic_card_falls_back_to_races_by_authority_when_upcoming_is_empty(monkeypatch):
    # 21 Dec 2026: /race/upcoming from the day's start answered with no races while /race by authority held the card
    from greyhound.topaz import TopazClient
    sys.path.insert(0, os.path.dirname(__file__))
    from test_topaz import Resp

    monkeypatch.setenv("PRICE_STATE", "VIC")
    races = [{"raceId": r, "meetingId": 9, "trackCode": "SAN", "distance": 515, "owningAuthorityCode": "VIC",
              "incomingGrade": "5", "raceStart": f"2026-12-22T0{r}:00:00Z"} for r in (1, 2)]

    class ByPath:
        def get(self, url, headers=None, params=None, timeout=None):
            if url.endswith("race/upcoming"):
                return Resp(200, [])
            if url.rstrip("/").endswith("/race"):
                assert params["owningauthoritycode"] == "VIC" and params["from"] == params["to"] == "2026-12-22"
                return Resp(200, races)
            rid = int(url.rstrip("/").split("/race/")[1].split("/")[0])
            if url.endswith("/runs/form"):
                return Resp(200, [{"runId": rid * 10, "dogId": rid, "rating": 80}])
            return Resp(200, [{"runId": rid * 10, "dogId": rid, "boxNumber": 1, "dogName": f"D{rid}"}])

    c = TopazClient("k", session=ByPath(), sleep=lambda _: None, max_per_minute=100000)
    rows, got, names = PU.fetch_day(c, "2026-12-22", workers=2)
    assert [r["raceId"] for r in rows] == [1, 2]
    assert names["endpoint"].startswith("/race by authority") and names["other_states"] == 0


def test_a_race_listed_twice_goes_on_the_card_once():
    """22 Dec 2026: Topaz listed all 11 Angle Park races under two raceIds, 64 dogs as 128 runners. The race record
    carries no track name, so the copies are told by their dogs, through the whole fetch."""
    from greyhound.topaz import TopazClient
    sys.path.insert(0, os.path.dirname(__file__))
    from test_topaz import Resp
    # race 1 twice (same dogs), race 2 twice (one copy a dog short), and race 1 at another track the same day
    field = {10: [1, 2, 3], 11: [1, 2, 3], 20: [4, 5, 6], 21: [4, 5], 30: [7, 8, 9]}
    number = {10: 1, 11: 1, 20: 2, 21: 2, 30: 1}
    races = [{"raceId": r, "raceNumber": number[r], "owningAuthorityCode": "SA", "raceStart": "2026-12-22T08:05:00Z"}
             for r in field]

    class ByPath:
        def get(self, url, headers=None, params=None, timeout=None):
            if url.rstrip("/").endswith("/race"):
                return Resp(200, races)
            rid = int(url.rstrip("/").split("/race/")[1].split("/")[0])
            return Resp(200, [{"runId": rid * 100 + d, "dogId": d, "boxNumber": i + 1, "dogName": f"D{d}"}
                              for i, d in enumerate(field[rid])])

    old = os.environ.get("PRICE_STATE")
    os.environ["PRICE_STATE"] = "SA"
    try:
        c = TopazClient("k", session=ByPath(), sleep=lambda _: None, max_per_minute=100000)
        rows, got, names = PU.fetch_day(c, "2026-12-22", workers=2)
    finally:
        os.environ.pop("PRICE_STATE") if old is None else os.environ.update(PRICE_STATE=old)
    assert [r["raceId"] for r in got] == [11, 20, 30] and names["copies"] == 2     # the newer on a tie, else the fuller
    assert sorted(r["dogId"] for r in rows) == [1, 2, 3, 4, 5, 6, 7, 8, 9]         # every dog once


def test_races_with_no_dogs_known_are_never_taken_for_copies():
    races = [{"raceId": 40, "raceNumber": 1}, {"raceId": 41, "raceNumber": 1}]
    assert PU.once_each(races, {40: set(), 41: set()}) == (races, 0)


def test_a_reserve_takes_the_scratched_dogs_box():
    def u(dog, rug, box, out=False):
        return {"dogId": dog, "rugNumber": rug, "boxNumber": box, "scratched": out}
    full = [u(i, i, i) for i in range(1, 9)]
    res = [u(9, 9, None), u(10, 10, None)]
    assert PU.reserves_in(full + res) == {}                                   # nobody out: the reserves wait
    one = [u(3, 3, 3, True) if d["dogId"] == 3 else d for d in full]
    assert PU.reserves_in(one + res) == {9: 3}                                # GRV keeps the box on the row
    assert PU.reserves_in([u(3, 3, None, True) if d["dogId"] == 3 else d for d in full] + res) == {9: 3}      # or not
    assert PU.reserves_in(one + [u(9, 9, None, True), u(10, 10, None)]) == {10: 3}        # the first is out too
    assert PU.reserves_in(one + [u(9, 9, 3), u(10, 10, None)]) == {}          # GRV has already written the box in
    assert PU.reserves_in(full[:6] + res) == {}                               # boxes never drawn stay empty
    two = [u(d["dogId"], d["rugNumber"], d["boxNumber"], d["dogId"] in (2, 7)) for d in full]
    assert PU.reserves_in(two + res) == {9: 2, 10: 7}


def test_the_card_carries_the_reserve_who_gets_a_run_and_the_scratched_names():
    from greyhound.topaz import TopazClient
    sys.path.insert(0, os.path.dirname(__file__))
    from test_topaz import Resp
    race = {"raceId": 1, "meetingDate": "2026-12-23", "meetingId": 9, "trackCode": "MEP", "distance": 525}
    runs = [{"runId": i, "dogId": i, "dogName": f"D{i}", "rugNumber": i, "boxNumber": i if i < 9 else None,
             "scratched": i == 1, "startPrice": 5.0} for i in range(1, 11)]

    class S:
        def get(self, url, headers=None, params=None, timeout=None):
            if url.endswith("race/upcoming"):
                return Resp(200, [race])
            if url.rstrip("/").endswith("/race"):
                return Resp(200, [])
            return Resp(200, [dict(r) for r in runs])

    rows, _, names = PU.fetch_day(TopazClient("k", session=S(), sleep=lambda _: None, max_per_minute=100000), "2026-12-23")
    assert sorted((r["dogName"], r["boxNumber"]) for r in rows) == [("D2", 2), ("D3", 3), ("D4", 4), ("D5", 5), ("D6", 6),
                                                                   ("D7", 7), ("D8", 8), ("D9", 1)]
    assert names["reserves_in"] == 1 and names["scratched"] == ["D1"]


def sa_card(monkeypatch, feed, key="k", n=8):
    """One SA race of n dogs and two reserves as GRV's record has it (nobody marked scratched), through the whole fetch."""
    from greyhound import betwatch as B
    from greyhound.topaz import TopazClient
    sys.path.insert(0, os.path.dirname(__file__))
    from test_topaz import Resp
    race = {"raceId": 1, "raceNumber": 4, "meetingDate": "2026-12-27", "owningAuthorityCode": "SA", "distance": 512}
    runs = [{"runId": i, "dogId": i, "dogName": f"D{i}'s", "rugNumber": i, "boxNumber": i if i <= n else None} for i in [*range(1, n + 1), 9, 10]]

    class S:
        def get(self, url, headers=None, params=None, timeout=None):
            return Resp(200, [race] if url.rstrip("/").endswith("/race") else [dict(r) for r in runs])

    def day(s, d, locations=()):
        assert (d, locations) == ("2026-12-27", ("SA",))
        if isinstance(feed, Exception):
            raise feed
        return feed
    monkeypatch.setenv("PRICE_STATE", "SA")
    monkeypatch.setenv("BETWATCH_API_KEY", key)
    monkeypatch.setattr(B, "_session", lambda: None)
    monkeypatch.setattr(B, "compact", lambda r: r)
    monkeypatch.setattr(B, "fetch_day", day)
    rows, _, names = PU.fetch_day(TopazClient("k", session=S(), sleep=lambda _: None, max_per_minute=100000), "2026-12-27")
    return {r["dogName"]: r["boxNumber"] for r in rows}, names


def fed(out, n=10, number=4):
    return {"number": number, "runners": [{"name": f"D{i}S", "scratched": "2026-12-26T05:21:00Z" if i in out else None} for i in range(1, n + 1)]}


def test_a_dog_betwatch_has_scratched_comes_off_another_states_card(monkeypatch, capsys):
    whole = {f"D{i}'s": i for i in range(1, 9)}
    got, names = sa_card(monkeypatch, [fed({4, 10}), {"number": 5, "runners": [{"name": "D5S", "scratched": "x"}]}])
    assert got == {**{k: v for k, v in whole.items() if v != 4}, "D9's": 4}          # the first reserve has its box
    assert "D4's" in names["scratched"] and names["reserves_in"] == 1
    out = capsys.readouterr().out
    assert "lists 1 of the 1 races and has 2 more dogs scratched, in 1 of them" in out and "D4" not in out
    assert sa_card(monkeypatch, [])[0] == whole                                      # not listed yet
    assert sa_card(monkeypatch, [fed({4})], key="")[0] == whole                      # no key
    assert sa_card(monkeypatch, RuntimeError("D4 secret"))[0] == whole               # no answer: the card goes on
    assert "secret" not in capsys.readouterr().out
    assert sa_card(monkeypatch, [fed({1, 2, 3, 4, 5})])[0] == whole                  # a feed that empties a race is not believed


def test_which_races_are_ready_to_go_early(tmp_path, monkeypatch):
    card = pd.DataFrame({"race_id": [1.0, 1.0, 2.0, 2.0, 3.0, 3.0], "track_name": ["Sale"] * 6, "track": ["SAL"] * 6, "race_number": ["1", "1", "2", "2", "3", "3"]})
    races = [{"raceId": 1, "tip1": 4, "analystComment": "x"}, {"raceId": 2, "tip1": None, "analystComment": "x"}, {"raceId": 3, "tip1": 1, "analystComment": ""}]
    for state, want in (("VIC", ["1"]), ("TAS", ["1", "2", "3"])):               # GRV tips Victoria only
        monkeypatch.setenv("PRICE_STATE", state)
        PU.keep_ready(card, races, "2026-12-28", tmp_path)
        got = pd.read_csv(tmp_path / "ready_2026-12-28.csv", dtype=str)
        assert list(got.race) == want and set(got.venue) == {"SALE"}
