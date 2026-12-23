"""one_order.py cancel OUT PREFIX...  |  one_order.py trim SHEET...
one_order.py drop CANCELLED PREFIX...  |  one_order.py requeue OUT PREFIX...

One order a horse (founder, 24 Dec 2026: "This needs to be fixed"). BetMatic's bot works through triggered orders one at a
time, about 2 seconds each, and at Orange R5 it spent 3 minutes on others' second and third price steps while two opening bets
(4.89u) shortened. The first order already fires at any price from the minimum to the ceiling; the later steps only added
stake at bigger prices (15% of opening units since 14 Oct).

cancel: write every later order of the named, unopened meetings (from their ledgers) to OUT for fk-betmatic's cancel action.
  Each horse's lowest-priced order is never in it. Meetings go in the order named.
trim: keep only each horse's first row in an order sheet, so the sheet of record matches what is live. The full ladder stays
  in the meeting's -all.csv.
drop: after the cancel, take the cancelled labels out of the meetings' ledgers.
requeue: every order under $80 that sits ahead of an $80+ one in the same race (the bot mostly follows the order they were
  sent in) goes to OUT-cancel.csv and OUT.csv, to be cancelled and sent again behind it; the $80+ orders are never touched.
  Then swap_orders.py merge OUT."""
import csv, sys


def first_only(rows):
    """Each horse's lowest-priced row that is worth at least $1 at $50 a unit, in the order given."""
    low = {}
    for r in rows:
        if round(float(r["stake_units"]) * 50) < 1: continue
        k = (r["race"], r["number"] or r["horse"])
        if k not in low or float(r["min_odds"]) < float(low[k]["min_odds"]): low[k] = r
    keep = {id(r) for r in low.values()}; out = [r for r in rows if id(r) in keep]
    for r in out: r["order"] = "1 of 1"; r["total_if_all_fire"] = f"{float(r['stake_units']):.2f}u"
    return out


mode, args = (sys.argv[1], sys.argv[2:]) if __name__ == "__main__" and len(sys.argv) > 1 else ("import" if __name__ != "__main__" else "", [])
if mode == "cancel":
    out, rows, head = args[0], [], None
    for p in args[1:]:
        L = list(csv.DictReader(open(f"{p}-betmatic-preopen-ledger.csv"))); head = head or list(L[0]); low = {}
        for r in L:
            k = (r["race"], r["number"])
            if k not in low or float(r["min_odds"]) < float(low[k]["min_odds"]): low[k] = r
        keep = {id(r) for r in low.values()}; drop = [r for r in L if id(r) not in keep]; rows += drop
        assert not {r["label"] for r in low.values()} & {r["label"] for r in drop}, p
        print(f"{p}: {len(low)} main orders stay, {len(drop)} to cancel")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=head); w.writeheader(); w.writerows(rows)
    print(f"TOTAL to cancel {len(rows)}: {out}")
elif mode == "trim":
    for f in args:
        R = list(csv.DictReader(open(f)))
        if not R: continue
        T = first_only(R)
        with open(f, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(R[0])); w.writeheader(); w.writerows(T)
        print(f"{f}: {len(R)} rows to {len(T)}")
elif mode == "drop":
    gone = {r["notification_ids"] for r in csv.DictReader(open(args[0]))}
    for p in args[1:]:
        f = f"{p}-betmatic-preopen-ledger.csv"; L = list(csv.DictReader(open(f))); K = [r for r in L if r["notification_ids"] not in gone]
        with open(f, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(L[0])); w.writeheader(); w.writerows(K)
        print(f"{p}: ledger {len(L)} to {len(K)}, sheet {sum(1 for _ in csv.DictReader(open(p + '-betmatic-preopen.csv')))}")
elif mode == "requeue":
    out, C, S = args[0], [], []
    for p in args[1:]:
        L = list(csv.DictReader(open(f"{p}-betmatic-preopen-ledger.csv"))); by = {}; mv = set()
        for r in L: by.setdefault(r["race"], []).append(r)
        for v in by.values():
            v.sort(key=lambda r: int(r["notification_ids"].split("&")[0]))
            for i, r in enumerate(v):
                if float(r["stake"]) < 80 and any(float(x["stake"]) >= 80 for x in v[i + 1:]): mv.add((r["race"], r["number"])); C.append(r)
        s = [r for r in csv.DictReader(open(f"{p}-betmatic-preopen.csv")) if (r["race"], r["number"]) in mv]; S += s
        assert len(s) == len(mv), (p, len(s), len(mv)); print(f"{p}: {len(mv)} of {len(L)} move behind")
    for f, rows in ((out + "-cancel.csv", C), (out + ".csv", S)):
        with open(f, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"TOTAL {len(C)}")
elif mode != "import":
    sys.exit(__doc__)
