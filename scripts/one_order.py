"""one_order.py cancel OUT PREFIX...  |  one_order.py trim SHEET...

One order a horse (founder, 24 Dec 2026: "This needs to be fixed"). BetMatic's bot works through triggered orders one at a
time, about 2 seconds each, and at Orange R5 it spent 3 minutes on others' second and third price steps while two opening bets
(4.89u) shortened. The first order already fires at any price from the minimum to the ceiling; the later steps only added
stake at bigger prices (15% of opening units since 14 Oct).

cancel: write every later order of the named, unopened meetings (from their ledgers) to OUT for fk-betmatic's cancel action.
  Each horse's lowest-priced order is never in it. Meetings go in the order named.
trim: keep only each horse's first row in an order sheet, so the sheet of record matches what is live. The full ladder stays
  in the meeting's -all.csv."""
import csv, sys

mode, args = sys.argv[1], sys.argv[2:]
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
        low = {}
        for r in R:
            if round(float(r["stake_units"]) * 50) < 1: continue
            k = (r["race"], r["number"] or r["horse"])
            if k not in low or float(r["min_odds"]) < float(low[k]["min_odds"]): low[k] = r
        keep = {id(r) for r in low.values()}; T = [r for r in R if id(r) in keep]
        for r in T: r["order"] = "1 of 1"; r["total_if_all_fire"] = f"{float(r['stake_units']):.2f}u"
        with open(f, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(R[0])); w.writeheader(); w.writerows(T)
        print(f"{f}: {len(R)} rows to {len(T)}")
else:
    sys.exit(__doc__)
