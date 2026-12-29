"""bw_send.py against a pretend BetMatic: python research/harness/test_bw_send.py"""
import csv, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_send as L

DB, T, REFUSE, STUCK, MODE = [], [0.0], set(), set(), {"rc": 0, "deaf": False}
class BM:
    def get(self, p, **k):
        if p == "/notification/": return {"results": [n for n in DB if n["label"].startswith(k["label"])][(k.get("page", 1) - 1) * 2:k.get("page", 1) * 2] if "page" in k else [n for n in DB if n["label"] == k["label"]], "total_pages": 1 + sum(n["label"].startswith(k["label"]) for n in DB) // 2}
        if p == "/notification/scheduled/": return [n for n in DB if not n["is_canceled"] and not n["is_triggered"]]
        i = p.split("/")[3]; n = next(n for n in DB if n["id"] == i)
        return {"bets": [{"amount": "50", "current_odds": 3.0, "submit_result": "Success", "status": ""}] if n["is_triggered"] else []}
    def post(self, p, body=None):
        n = next(n for n in DB if n["id"] == p.split("/")[2])
        if n["is_triggered"] or n["id"] in STUCK: return 400, ""
        n["is_canceled"] = True; return 200, "OK"
def send(fn, unit, session):
    assert unit in (50, 25, 100) and session == "638379"
    if MODE["rc"]: return 1, "session is not running"
    out = []
    for r in csv.DictReader(open(fn)):
        l = L.S.label(r, int(r["step"]), "", "Harness"); stake = L.S.whole_stake(float(r["stake_units"]) * unit)
        if r["horse"] in REFUSE: out.append([l, "", "SKIPPED: not in schedule"]); continue
        if any(n["label"] == l and not n["is_canceled"] for n in DB): continue          # betmatic_send's own rule
        DB.append({"id": str(len(DB) + 1), "label": l, "is_canceled": False, "is_triggered": False, "lo": r["min_odds"], "unit": unit, "stake": stake, "tip": {"odds": float(r["min_odds"]), "max_odds": float(r["max_odds"])}}); out.append([l, DB[-1]["id"], ""])
    if MODE["deaf"]: raise L.subprocess.TimeoutExpired("x", 1)
    with open(fn.replace(".csv", "-ledger.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["label", "notification_ids", "message"]); w.writerows(out)
    return 0, "ok"
new = lambda: L.Sender("2026-12-24", 50, "638379", ["VIC", "QLD"], BM, send, lambda: T[0])
R = lambda track, race, st, *o: {"track": track, "state": st, "race": race, "orders": [list(x) for x in o]}
live = lambda: sorted((n["label"].split("2026-12-24-")[1], n["lo"]) for n in DB if not n["is_canceled"])
def one_each(): l = [x[0] for x in live()]; assert len(l) == len(set(l)), l

s = new(); O = {"a": R("MELTON", 1, "VIC", (1, "A", 2.0, 30.5), (4, "D", 5.0, 30.5)), "b": R("ALBION PARK", 2, "QLD", (3, "C", 3.0, 30.5)), "c": R("PENRITH", 1, "NSW", (2, "N", 2.0, 30.5))}
assert s.sync(O) == {"cancelled": 0, "sent": 3, "refused": 0, "waiting": 3} and len(live()) == 3 and not any("penrith" in x[0] for x in live()); assert s.sync(O) is None
# the card changes: D scratched, A's range moves, E comes in
O["a"]["orders"] = [[1, "A", 2.2, 30.5], [5, "E", 8.0, 30.5]]; r = s.sync(O); assert (r["cancelled"], r["sent"]) == (2, 2), r; one_each()
assert live() == [("albionpark-r2-n3-s1", "3.00"), ("melton-r1-n1-s1", "2.20"), ("melton-r1-n5-s1", "8.00")], live()
# an order that will not cancel (already firing) stays, once, and that horse is not sent again
STUCK.add(s.on[("b", 3, 1)]["id"]); O["b"]["orders"] = [[3, "C", 4.0, 30.5]]; r = s.sync(O); assert r["sent"] == 0; T[0] += 999; s.sync(O); assert ("albionpark-r2-n3-s1", "3.00") in live(); one_each(); STUCK.clear()
# refused by BetMatic: tried again only after 4 minutes, then goes
REFUSE.add("G"); O["d"] = R("MELTON", 3, "VIC", (7, "G", 2.5, 30.5)); assert s.sync(O)["refused"] == 1; assert s.sync(O) is None; REFUSE.clear(); T[0] += 241; assert s.sync(O)["sent"] == 1
# sent, but we never heard back: found by its label, not sent twice
MODE["deaf"] = True; O["e"] = R("MELTON", 4, "VIC", (2, "H", 2.5, 30.5)); assert s.sync(O)["sent"] == 1; MODE["deaf"] = False; T[0] += 999; assert s.sync(O) is None; one_each()
# a race opens: no more changes to it; fired ones are recorded, an unfired one is cancelled after 3 minutes
O["a"]["open_by"] = "08:00:00"; O["a"]["orders"] = [[1, "A", 9.0, 30.5]]; assert s.sync(O) is None
next(n for n in DB if n["id"] == s.on[("a", 1, 1)]["id"])["is_triggered"] = True; assert s.after_open(O) == 0; T[0] += 181; assert s.after_open(O) == 2
assert s.on[("a", 1, 1)]["end"] == "fired" and s.on[("a", 1, 1)]["bets"][0]["amount"] == "50" and s.on[("a", 5, 1)]["end"].endswith("cancelled") and s.after_open(O) == 0; print(s.counts())
# a restart: everything waiting is cancelled, the fired bet stands and its horse is never sent again even if the race looks unopened
z = new(); z.clear("restart"); assert [x[0] for x in live()] == ["melton-r1-n1-s1"], live(); O["a"].pop("open_by"); z.sync(O); one_each(); assert len(live()) == 4, live()
assert ("melton-r1-n1-s1", "2.20") in live()
# BetMatic not running: nothing sent, said plainly, tried again later
z.clear("end"); MODE["rc"] = 1; y = new(); r = y.sync(O); assert r["sent"] in (0, 1) and y.problem == "session is not running"; MODE["rc"] = 0; T[0] += 241; assert y.sync(O)["sent"] >= 3 and not y.problem; one_each()
# far too many orders: a fault, nothing sent
n = len(DB); y = new(); assert y.sync({i: R("MELTON", i, "VIC", *[(j, f"X{i}{j}", 2.0, 30.5) for j in range(1, 9)]) for i in range(20, 31)}) is None and len(DB) == n and "nothing sent" in y.problem
# the switch, read every poll (26 Dec 2026)
W = lambda **k: L.json.dumps({"day": "2026-12-26", "unit": 25, "states": "VIC, NSW", **k}); D = "2026-12-26"
assert L.wanted(W(), D) == (25, ["NSW", "VIC"]) and L.wanted(W(), "2026-12-27") is None and L.wanted(W(day=""), D) is None and L.wanted(W(day="every"), "2027-01-03") == (25, ["NSW", "VIC"])
for bad in (W(unit=2500), W(unit=0), W(unit="25"), W(unit=True), W(states=""), W(states="VIC,XX"), "{", "{}", ""):
    try: L.wanted(bad, D); raise SystemExit(f"took a bad switch: {bad}")
    except (ValueError, KeyError): pass
DB.clear(); STUCK.clear(); O = {"a": R("MELTON", 1, "VIC", (1, "A", 2.0, 30.5), (4, "D", 5.0, 30.5)), "b": R("PENRITH", 2, "NSW", (3, "C", 3.0, 30.5))}
units = lambda: sorted((n["label"].split("2026-12-24-")[1], n["unit"]) for n in DB if not n["is_canceled"])
s = L.Sender("2026-12-24", 25, "638379", ["VIC"], BM, send, lambda: T[0]); s.clear("start"); s.ready = True
assert s.sync(O)["sent"] == 2 and not s.turn((25, ["VIC"])) and len(live()) == 2                                             # the same switch: nothing moves
assert s.turn((50, ["VIC", "NSW"])) and not live() and s.sync(O)["sent"] == 3 and {u for _, u in units()} == {50}; one_each()   # new stake and state: at once
STUCK.add(s.on[("a", 1, 1)]["id"]); assert s.turn(None) and [x[0] for x in live()] == ["melton-r1-n1-s1"] and s.sync(O) is None     # off: one will not cancel, and is kept
assert s.turn((25, ["VIC", "NSW"])) and s.sync(O)["sent"] == 2; one_each(); assert ("melton-r1-n1-s1", 50) in units()             # on again: that horse is not sent twice
s.turn(None); STUCK.clear(); T[0] += 241; assert s.sync(O) is None and not live() and s.sync(O) is None and not s.on               # off: asked again until it goes
class Down(BM):
    def post(self, *a, **k): raise TimeoutError
s.turn((25, ["VIC"])); s.sync(O); s.bm = Down
try: s.turn(None); raise SystemExit("off without cancelling")
except TimeoutError: assert s.unit == 25 and len(s.on) == 2                                                                     # BetMatic away: still on, still watched, tried again
s.bm = BM; assert s.turn(None) and not live()
# sent days ahead, then taken over by another run (bw_ahead.py): small moves leave an order alone, a real one replaces it, a fired one is never sent again
DB.clear(); O = {"MELTON|1": R("MELTON", 1, "VIC", (1, "A", 2.0, 30.5), (4, "D", 5.0, 30.5), (5, "E", 6.0, 30.5)), "MELTON|2": R("MELTON", 2, "VIC", (2, "F", 4.0, 30.5))}
keys = {("melton", 1): "MELTON|1", ("melton", 2): "MELTON|2"}; a = L.Sender("2026-12-24", 25, "638379", ["VIC"], BM, send, lambda: T[0], slack=.03); a.adopt(keys); assert not a.on and a.sync(O)["sent"] == 4
DB[2]["is_triggered"] = True; b = L.Sender("2026-12-24", 25, "638379", ["VIC"], BM, send, lambda: T[0], slack=.03); b.adopt(keys); assert len(b.on) == 4 and b.sync(O) is None
O["MELTON|1"]["orders"] = [[1, "A", 2.05, 30.5], [4, "D", 5.5, 30.5], [5, "E", 7.0, 30.5]]; r = b.sync(O); assert (r["cancelled"], r["sent"]) == (1, 1), r; one_each()
assert live() == [("melton-r1-n1-s1", "2.00"), ("melton-r1-n4-s1", "5.50"), ("melton-r1-n5-s1", "6.00"), ("melton-r2-n2-s1", "4.00")], live()
c = L.Sender("2026-12-24", 50, "638379", ["VIC"], BM, send, lambda: T[0], slack=.03); c.adopt(keys); c.sync(O); one_each(); assert ("melton-r1-n5-s1", 25) in units() and sum(u == 50 for _, u in units()) == 3      # a new stake replaces what is waiting
z = L.Sender("2026-12-24", 0, "", [], BM, send, lambda: T[0]); assert z.clear("the morning run")[0] == 3 and [x[0] for x in live()] == ["melton-r1-n5-s1"]
# a second run for one track sees, sends and clears only that track (27 Dec 2026)
DB.clear(); O = {"a": R("MELTON", 1, "VIC", (1, "A", 2.0, 30.5)), "b": R("CARRICK", 1, "TAS", (3, "C", 3.0, 30.5))}; L.Sender("2026-12-24", 25, "638379", ["VIC"], BM, send, lambda: T[0]).sync(O)
c = L.Sender("2026-12-24", 25, "638379", ["VIC", "TAS"], BM, send, lambda: T[0], only=["CARRICK"]); assert c.clear("start") == (0, 0) and c.sync(O)["sent"] == 1 and len(live()) == 2
assert c.clear("end") == (1, 0) and [x[0] for x in live()] == ["melton-r1-n1-s1"]
# THE LADDER (28 Dec 2026): several orders a horse, one highest price, each only the extra
assert L.wanted(W(stakes="ladder"), D) == (25, ["NSW", "VIC"], "ladder") and L.wanted(W(stakes="flat"), D) == (25, ["NSW", "VIC"])
try: L.wanted(W(stakes="kelly"), D); raise SystemExit("took a bad plan")
except ValueError: pass
DB.clear(); STUCK.clear(); H = lambda no, name, lo, *u: [[no, name, round(lo * m, 2), 30.5, x, i + 1] for i, (m, x) in enumerate(zip((1, 1.25, 1.5, 2), u)) if x]
RL = lambda track, race, st, *h: {**R(track, race, st, *[(x[0][0], x[0][1], x[0][2], 30.5) for x in h]), "ladder": [o for x in h for o in x]}
lad = lambda **k: L.Sender("2026-12-24", k.pop("unit", 100), "638379", ["VIC"], BM, send, lambda: T[0], plan="ladder", **k); held = lambda: {n["label"].split("2026-12-24-")[1]: n["stake"] for n in DB if not n["is_canceled"]}
O = {"a": RL("MELTON", 1, "VIC", H(1, "A", 2.0, .7, .3, .2, .5), H(4, "D", 5.0, .9, 0, .4)), "b": RL("MELTON", 2, "VIC", H(2, "F", 4.0, 1.1))}; s = lad()
assert s.sync(O)["sent"] == 7 and held() == {"melton-r2-n2-s1": 110, "melton-r1-n4-s1": 90, "melton-r1-n1-s1": 70, "melton-r1-n1-s4": 50, "melton-r1-n4-s3": 40, "melton-r1-n1-s2": 30, "melton-r1-n1-s3": 20}, held()
assert [n["label"][-2:] for n in DB] == ["s1"] * 3 + ["s4", "s3", "s2", "s3"] and {n["tip"]["max_odds"] for n in DB} == {30.5} and s.sync(O) is None; one_each()     # first orders first, biggest first
fires = lambda o, h="melton-r1-n1-": sum(n["stake"] for n in DB if not n["is_canceled"] and h in n["label"] and n["tip"]["odds"] <= o <= n["tip"]["max_odds"])
assert [fires(o) for o in (1.9, 2, 2.4, 2.5, 3, 3.9, 4, 30, 31)] == [0, 70, 70, 100, 120, 120, 170, 170, 0]                    # they add up to what each price has earned
# the card changes: only the steps that moved are replaced, under their own labels
O["a"]["ladder"] = H(1, "A", 2.0, .7, .3, .2) + H(4, "D", 5.0, .9, 0, .5); r = s.sync(O); assert (r["cancelled"], r["sent"]) == (2, 1) and held()["melton-r1-n4-s3"] == 50 and "melton-r1-n1-s4" not in held(), held(); one_each()
# one step will not cancel (it may be firing): that horse is left alone whole, from then on; the others are not
STUCK.add(s.on[("a", 1, 2)]["id"]); O["a"]["ladder"] = H(1, "A", 3.0, .8, .4, .3) + H(4, "D", 6.0, .9); s.sync(O); T[0] += 999; s.sync(O); one_each(); assert held()["melton-r1-n4-s1"] == 90 and "melton-r1-n4-s3" not in held() and sum(v for k, v in held().items() if "r1-n1-" in k) <= 120; STUCK.clear()
# a restart after one step has fired: the rest are cancelled and that horse gets nothing more, though the race looks unopened
next(n for n in DB if n["label"].endswith("r2-n2-s1") and not n["is_canceled"])["is_triggered"] = True; O["b"]["ladder"] = H(2, "F", 4.0, .5, .5, .5); z = lad(); z.clear("restart"); assert list(held()) == ["melton-r2-n2-s1"]
z.ready = True; r = z.sync(O); one_each(); assert [k for k in held() if "r2" in k] == ["melton-r2-n2-s1"] and r["refused"] == 0 and r["sent"] == 4, (held(), r)
# taken over by another run: every step known, none doubled; a new stake replaces every step still waiting; small moves in the stake leave it alone
keys = {("melton", 1): "a", ("melton", 2): "b"}; b = lad(slack=.03); b.adopt(keys); assert b.sync(O) is None and len(b.on) == 5
O["a"]["ladder"][1][4] += .03; assert b.sync(O) is None; c = lad(unit=50, slack=.03); c.adopt(keys); c.sync(O); one_each(); assert held()["melton-r1-n4-s1"] == 45 and held()["melton-r2-n2-s1"] == 110
# flat to ladder and back, while running; then off
f = L.Sender("2026-12-24", 25, "638379", ["VIC"], BM, send, lambda: T[0]); f.ready = True; DB.clear(); assert f.sync(O)["sent"] == 3 and set(held().values()) == {25}
assert f.turn((100, ["VIC"], "ladder")) and not held() and f.sync(O)["sent"] == 7 and not f.turn((100, ["VIC"], "ladder")); assert f.turn((100, ["VIC"])) and not held() and f.sync(O)["sent"] == 3 and set(held().values()) == {100}; assert f.turn(None) and not held()
# never sent: too many horses, a horse over its limit, two ceilings, one step twice
for bad in (H(1, "A", 2.0, .5) + H(2, "B", 2.0, .5) + H(3, "C", 2.0, .5) + H(4, "D", 2.0, .5), H(1, "A", 2.0, 1, 1), H(1, "A", 2.0, .5) + [[1, "A", 3.0, 20.0, .5, 2]], H(1, "A", 2.0, .5) + H(1, "A", 2.2, .5)):
    DB.clear(); s = lad(); assert s.sync({"a": dict(O["a"], ladder=bad)}) is None and not DB and "nothing sent" in s.problem and s.sync({"b": O["b"]})["sent"] == 3 and not s.problem
# a big card goes in batches, every first order before any second
DB.clear(); s = lad(); O = {i: RL("MELTON", i, "VIC", *[H(j, f"X{i}{j}", 2.0, .6, .2, .2) for j in (1, 2, 3)]) for i in range(1, 13)}; got = [s.sync(O)["sent"] for _ in range(2)]; assert got == [60, 48] and s.sync(O) is None and all(n["label"].endswith("s1") for n in DB[:36]) and len(DB) == 108; one_each()
# a later run of the same day takes the orders over as they stand (29 Dec 2026): nothing cancelled, nothing doubled; what opened in between is tidied up
import bw_paper as P, pandas as pd
for shift in (0, 4):
    DB.clear(); STUCK.clear(); T[0] += 9999; mk = lambda: L.Sender("2026-12-24", 100, "638379", ["VIC"], BM, send, lambda: T[0], plan="ladder", only=["MELTON"] if shift else (), shift=shift, slack=.01)
    O = {"a": RL("MELTON", 1, "VIC", H(1, "A", 3.0, .8, .4, .3)), "b": RL("MELTON", 2, "VIC", H(2, "F", 4.0, .5, .5)), "c": RL("MELTON", 3, "VIC", H(3, "G", 5.0, .6))}
    a = mk(); a.ready = True
    while a.sync(O): pass
    n = len(DB); assert n == 6, n
    DB[0]["is_triggered"] = True                                                                                     # A's first order fired while nobody watched
    O["a"].update(open_by="11:00:00", ladder=[], orders=[]); b = mk(); P.live_step(b, O, True, True)
    assert b.ready and len(DB) == n and not any(x["is_canceled"] for x in DB) and len(b.on) == 6 and [x["bets"] for x in b.on.values() if x.get("end") == "fired"][0], (len(DB), len(b.on))
    T[0] += 200; P.live_step(b, O, True, True); assert sum(x["is_canceled"] for x in DB) == 2 and len(DB) == n           # A's other two steps go 3 minutes on; the races still to open keep theirs
    c = mk(); P.live_step(c, O, True); assert all(x["is_canceled"] or x["is_triggered"] for x in DB[:n])                   # a first run of the day still starts afresh
u = pd.Timestamp("2026-12-29 02:00"); m = lambda k: u + pd.Timedelta(minutes=k)
assert not P.day_done(["x", "y"], {}, {"x": m(-20)}, {"x": m(60), "y": m(60)}, u) and P.day_done(["x", "y"], {}, {"x": m(-20)}, {"x": m(60), "y": m(-1)}, u) and not P.day_done(["x"], {}, {"x": m(-5)}, {"x": m(60)}, u)
print("all passed")
