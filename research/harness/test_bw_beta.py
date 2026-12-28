"""bw_beta.card and the beta run's separate labels: who owns a race, and that two runs never touch each other's orders. No network.  python research/harness/test_bw_beta.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import bw_beta, bw_send
from bw_send import Sender

up = lambda p: int(p.notna().sum()) >= 2
def race(n, id_, price=np.nan, driver="J SMITH", state="VIC"):
    return pd.DataFrame([dict(bw_race=id_, bw_track="MILDURA", bw_state=state, race_number=n, number=k, horse_name=f"H{n}{k}", scratched=False, driver=driver, tab_open=price) for k in (1, 2, 3)])
none = pd.DataFrame(); same = lambda d: d.assign(filled=True)
rows, over = bw_beta.card(none, pd.concat([race(1, "b1"), race(2, "b2", driver=None)]), same, up)
assert set(rows.bw_race) == {"MILDURA|1"} and rows.filled.all() and not over                    # no driver, no price
rows, over = bw_beta.card(pd.concat([race(1, "x1"), race(2, "x2", 3.0)]), pd.concat([race(1, "b1"), race(2, "b2"), race(3, "b3")]), same, up)
assert over == {"MILDURA|1"} and set(rows.bw_race) == {"MILDURA|2", "MILDURA|3"} and rows[rows.bw_race == "MILDURA|2"].tab_open.eq(3).all()      # 1 is the morning run's, 2 is open, 3 is ours
assert bw_beta.card(none, none, same, up)[0].empty and bw_beta.person("JANE VAN DYK (C 3)") == "J VAN DYK"

class Feed(bw_beta.Cards):                                     # the morning run and the days-ahead sender: the usual card wins wherever it has drivers
    def __init__(self, d): self.d = bw_beta.tag(d)
    def day(self, day): return self.d
    def thin(self, d): return d.assign(filled=True)
f = Feed(pd.concat([race(n, f"b{n}") for n in (1, 2, 3, 4)] + [race(5, "b5", driver=None)])); old = pd.concat([race(1, "x1"), race(2, "x2", 3.0, None), race(3, "x3", driver=None)])
rows, use = f.fill(old, "d", up); assert use == {"MILDURA|3", "MILDURA|4"} and rows.bw_race.nunique() == 4 and not rows.duplicated(["bw_race", "number"]).any()      # 1 usual, 2 open, 3 no drivers there, 4 not listed there, 5 nobody has drivers
assert set(rows[rows.filled.eq(True)].bw_race) == use and f.fill(none, "d", up)[1] == {f"MILDURA|{n}" for n in (1, 2, 3, 4)}
assert Feed(none).fill(none, "d", up)[0].empty and Feed(none).fill(old, "d", up)[0].bw_race.nunique() == 3
from bw_ahead import cards
rows, opened = cards(none, old, False, None, up, (f.day("d"), f.thin)); assert opened == {"MILDURA|2"} and set(rows.bw_race) == {"MILDURA|1", "MILDURA|3", "MILDURA|4"} and set(rows[rows.filled.eq(True)].bw_race) == use
assert set(cards(none, old, False, None, up)[0].bw_race) == {"MILDURA|1"}                             # without the beta feed, as before

class BM:
    """Enough of BetMatic: orders by label, cancel, bets."""
    held = {}; stuck = set()
    def get(self, path, **q):
        return {"total_pages": 1, "results": [n for n in self.held.values() if str(n["label"]).startswith(q.get("label", ""))]} if path == "/notification/" else []
    def post(self, path):
        i = path.split("/")[2]
        if i in self.stuck: return 400, {}
        self.held[i]["is_canceled"] = True; return 200, {}
def send(fn, unit, session):
    import csv
    r = list(csv.DictReader(open(fn))); seen.extend(r)
    with open(fn.replace(".csv", "-ledger.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["label", "notification_ids", "message"])
        for o in r:
            l = bw_send.S.label({"date": "2026-12-29", "venue": o["venue"], "race": o["race"], "number": o["number"]}, int(o["step"]), "", "Harness"); i = str(len(BM.held) + 1); BM.held[i] = {"id": i, "label": l, "is_canceled": False}; w.writerow([l, i, ""])
    return 0, "ok"
seen = []
mk = lambda **k: Sender("2026-12-29", 100, "1", ["VIC"], bm=BM, send=send, plan="ladder", **k)
sheet = {f"MILDURA|{r}": {"track": "MILDURA", "state": "VIC", "race": r, "orders": [], "ladder": [[1, f"H{r}1", 4.0, 30.5, .5, 1], [1, f"H{r}1", 5.0, 30.5, .3, 2]]} for r in (1, 2)}
beta, main = mk(only=["MILDURA"], shift=4), mk()
assert beta.sync(sheet)["sent"] == 4 and {o["step"] for o in seen} == {"5", "6"} and all(x["label"][-1] in "56" for x in beta.on.values())
assert main.sync({k: v for k, v in sheet.items() if k == "MILDURA|1"})["sent"] == 2                   # the usual card for race 1 lands: the main run's own labels are free
BM.stuck = {next(x["id"] for q, x in beta.on.items() if q == ("MILDURA|1", 1, 2))}
assert beta.release({"MILDURA|1"}) == {"handed over": 1, "would not cancel": 1} and beta.release({"MILDURA|1"}) is None
assert beta.sync({"MILDURA|2": sheet["MILDURA|2"]}) is None and sum(not n["is_canceled"] for n in BM.held.values()) == 5
BM.stuck = set(); assert beta.clear("end") == (3, 0) and all(not n["is_canceled"] for n in BM.held.values() if n["label"][-1] in "12")     # its own only
assert mk(only=["MILDURA"]).clear("x") == (2, 0)
print("all passed")
