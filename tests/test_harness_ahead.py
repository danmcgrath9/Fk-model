import sys
from datetime import date
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); sys.path.insert(0, str(R / "research/harness"))
import bw_ahead as A, bw_send
D = date(2026, 12, 29)


def entry(name, r, no, nm, **k):
    return {"code": "Harness", "name": name, "event_number": r, "startTime": "2026-12-29T18:14:00+11:00", "runners": no, "runner_names": nm, "country": "AU", **k}


def test_schedule_rows():
    h = pd.DataFrame({"bw_track": ["MELTON", "BATHURST"], "bw_state": ["VIC", "NSW"], "bw_start": pd.to_datetime(["2026-12-01", "2026-12-02"], utc=True), "horse_name": ["CHARLIE'S ACE", "PATIRO"]})
    e = [entry("MELTON", 1, "1,2,4", "CHARLIES ACE#&#PATIRO NZ#&#NEW ONE"), entry("ADDINGTON", 1, "1", "A", country="NZ"), entry("NOWHERE", 1, "1", "A"), entry("BATHURST", 2, "1,2", "A"), entry("BATHURST", 3, "1,2", "A#&#"), entry("BATHURST", 4, "1", "A", startTime="2026-12-30T18:00:00+11:00"), entry("BATHURST", 5, "1", "A", code="Galloping")]
    f, strange = A.schedule_rows(e, D, A.places(h), A.names(h))
    assert strange == {"NOWHERE"} and set(f.bw_race) == {"MELTON|1"} and list(f.number) == [1, 2, 4] and list(f.horse_name) == ["CHARLIE'S ACE", "PATIRO", "NEW ONE"] and set(f.bw_state) == {"VIC"}
    assert f.bw_start.iloc[0] == pd.Timestamp("2026-12-29 07:14", tz="UTC") and set(f.bw_date) == {"2026-12-29"}


def test_cards_prefers_the_full_card_and_leaves_open_races_alone():
    row = lambda t, r, n, **k: {"bw_race": f"id{r}", "bw_track": t, "race_number": r, "number": n, "driver": "D", "tab_open": np.nan, "scratched": False, **k}
    bw = pd.DataFrame([row("MELTON", r, n, **k) for r, k in ((1, {}), (2, {"tab_open": 3.0}), (3, {"driver": None})) for n in (1, 2, 3)]); s = pd.DataFrame([{"bw_race": f"MELTON|{r}", "number": 1} for r in (1, 2, 3, 4)])
    opened = lambda p: p.notna().all()
    rows, o = A.cards(s, bw, True, lambda q: q.assign(thin=1), opened); assert o == {"MELTON|2"} and set(rows.bw_race[rows.thin == 1]) == {"MELTON|3", "MELTON|4"} and set(rows.bw_race) == {"MELTON|1", "MELTON|3", "MELTON|4"}
    rows, o = A.cards(s, bw, False, None, opened); assert set(rows.bw_race) == {"MELTON|1"}
    assert A.cards(pd.DataFrame(), pd.DataFrame(), True, None, opened)[1] == set()


class M:
    today = None
    def inputs(self, rows): return rows.assign(race=rows.bw_race, TRACK=rows.bw_track, state="VIC", start="x")


def test_day_sends_leaves_and_hands_over():
    db, log = [], []
    class BM:
        def get(self, p, **k): return {"results": [n for n in db if n["label"].startswith(k["label"])], "total_pages": 1} if p == "/notification/" else {"bets": []}
        def post(self, p, body=None): next(n for n in db if n["id"] == int(p.split("/")[2]))["is_canceled"] = True; return 200, "OK"
    def send(fn, unit, session):
        import csv
        for r in csv.DictReader(open(fn)):
            l = bw_send.S.label(r, int(r["step"]), "", "Harness"); assert not any(n["label"] == l and not n["is_canceled"] for n in db)
            db.append({"id": len(db) + 1, "label": l, "is_canceled": False, "is_triggered": False, "stake": bw_send.S.whole_stake(unit * float(r["stake_units"])), "tip": {"odds": float(r["min_odds"]), "max_odds": float(r["max_odds"]), "competition": {"runners": "1,2", "runner_names": "A NZ#&#B"}}})
        return 0, "ok"
    make = lambda d, u, s, plan="flat": bw_send.Sender(d, u, "638379", s, BM, send, lambda: 0.0, slack=.03, plan=plan); st = lambda m, x: {k: [[int(q.number), q.horse_name, lo[q.horse_name] * f, 30.5, z, i] for q in g.itertuples() for i, f, z in ((1, 1, .7), (2, 1.25, .4))] for k, g in x.groupby("race")}; lo = {"A": 2.0, "B": 5.0}; mk = lambda m, x: {k: [[int(q.number), q.horse_name, lo[q.horse_name], 30.5] for q in g.itertuples()] for k, g in x.groupby("race")}
    card = lambda b="B", drv="D": pd.DataFrame([{"bw_race": "MELTON|1", "bw_track": "MELTON", "race_number": 1, "number": n, "horse_name": h, "scratched": False, "driver": drv, "trainer": "T", "barrier": 0, "class": "C", "bw_distance": 1720} for n, h in ((1, "A"), (2, b))])
    ok = lambda m, r: log.append(m.today) or True; live = lambda: sorted((n["label"].split("29-")[1], n["tip"]["odds"], n["stake"]) for n in db if not n["is_canceled"]); on = (25, ["VIC"])
    w = A.Day(D); assert w.sheet(M(), card(), set(), ok, mk, st) and log == [D] and w.send(on, make)["sent"] == 2 and not w.sheet(M(), card(), set(), ok, mk, st) and w.send(on, make) is None
    z = A.Day(D); z.sheet(M(), card(), set(), ok, mk, st); assert z.send(on, make) is None and len(z.live.on) == 2                       # the next run takes them over: nothing is sent again
    lo["C"] = 5.0; z.sheet(M(), card("C"), set(), ok, mk, st); r = z.send(on, make); assert (r["cancelled"], r["sent"]) == (1, 1)            # another horse at number 2, at the very same price: replaced
    y = A.Day(D); y.sheet(M(), card("C"), set(), ok, mk, st); y.live = None; assert y.send(on, make)["cancelled"] == 1                        # BetMatic still names the old one there: not trusted by number alone
    y.sheet(M(), pd.DataFrame(), {"MELTON|1"}, ok, mk, st); assert "open_by" in y.orders["MELTON|1"] and y.send(on, make) is None and len(live()) == 2   # TAB is up: left alone
    v = A.Day(D); v.sheet(M(), card("C"), set(), ok, mk, st); v.send((25, ["NSW"]), make); assert not live()                                 # the state came off the switch between runs
    v = A.Day(D); v.sheet(M(), card(), set(), ok, mk, st); assert v.send(on, make)["sent"] == 2 and v.send((50, ["VIC"]), make)["sent"] == 2 and {x[2] for x in live()} == {50}      # a new stake
    assert A.Day(D).send(None, make) == {"cancelled": 2, "would not cancel": 0} and not live() and A.Day(D).send(None, make) is None       # off: that day's waiting orders go
    v = A.Day(D); v.sheet(M(), card(), set(), ok, mk, st); flat = v.send(on, make); assert flat["sent"] == 2                                # then the ladder is switched on: the flat orders go, the ladder comes
    t = (100, ["VIC"], "ladder"); r = v.send(t, make); assert r["sent"] == 4 and sorted(x[2] for x in live()) == [40, 40, 70, 70] and v.send(t, make) is None
    u = A.Day(D); u.sheet(M(), card(), set(), ok, mk, st); assert u.send(t, make) is None and len(u.live.on) == 4                          # the next run takes every step over: none sent again
