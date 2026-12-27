"""The bets BetMatic confirmed placed on one race day, as a short ledger, so BetMatic's own SETTLED result (Won, Lost or
Refund, its profit and any deduction) can be read back after the races (founder, 28 Dec 2026: "they should be able to
pull actual results from betmatic").
    python3.13 scripts/placed_ledger.py write YYYY-MM-DD   -> data/state_bets/<date>-bets-placed-ledger.csv
    (commit and push it, run the fk betmatic workflow: action status on that file, then pull)
    python3.13 scripts/placed_ledger.py read YYYY-MM-DD    -> one line per bet and the day's total
BetMatic only knows the bets its bot placed: bets made by hand in the TAB app are not in it."""
import csv, glob, json, sys

act, day = sys.argv[1], sys.argv[2]
out = f"data/state_bets/{day}-bets-placed-ledger.csv"
raw = f"data/state_bets/{day}-bets-placed-placed.jsonl"
ok = lambda r: any(x.get("submit_result") == "Success" for x in r.get("records") or [])
if act == "write":
    lab, rows, hdr = set(), {}, []
    for f in glob.glob(f"data/*/{day}-*placed.jsonl"):
        lab |= {r["label"] for r in map(json.loads, open(f)) if ok(r)}
    for f in sorted(glob.glob(f"data/*/{day}-*ledger*.csv")):
        if f == out: continue
        rd = csv.DictReader(open(f))
        for r in rd:
            if r.get("label") in lab:
                hdr = max(hdr, rd.fieldnames, key=len); rows.setdefault(r["label"], r)
    if not rows: sys.exit(f"{day}: BetMatic confirms no bet placed")
    with open(out, "w", newline="") as h:
        w = csv.DictWriter(h, hdr, extrasaction="ignore"); w.writeheader(); w.writerows(rows.values())
    print(f"{out}: {len(rows)} bets" + (f"; no ledger row for {sorted(lab - set(rows))}" if lab - set(rows) else ""))
else:
    nm = {r["label"]: r for r in csv.DictReader(open(out))}
    last = {r["label"]: r for r in map(json.loads, open(raw))}
    tot = {}
    for k, r in last.items():
        for x in r.get("records") or []:
            if x.get("submit_result") != "Success": continue
            s = x["status"] or "not settled"
            print(f"{k[3:]:42s} {nm[k]['horse']:22s} ${x['amount']:g} at ${x['current_odds']:g} {s} {x['profit']:+.2f} {x['status_notes'] or ''}")
            t = tot.setdefault(s, [0, 0.0, 0.0]); t[0] += 1; t[1] += x["amount"]; t[2] += x["profit"]
    print("; ".join(f"{s}: {n} bets, ${a:g}, {p:+.2f}" for s, (n, a, p) in tot.items()))
