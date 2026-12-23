"""nogap_sheet.py SHEET.csv [--ledger]: rewrite an order sheet built before 23 Dec 2026 in the no-gaps shape
(betmatic_orders.no_gaps: the under-$4 steps lose their $3.99 ceiling, the $4+ steps hold only what they add).
No re-pricing: the same minimums and the same stake at each open price, re-cut so a moving price cannot fall between steps.

With --ledger (a sheet already sent to BetMatic): the ledger beside it is split. Rows whose label now carries a
different minimum, maximum or stake, or no longer exists, move to <sheet>-ledger-gapcancel.csv (to be cancelled); the
rest stay. A send of the rewritten sheet then places only the cancelled labels again, because a label still live on
BetMatic is skipped. Prints "changed N, kept M". Exit 3: nothing to change. Exit 4: no ledger."""
import csv, sys, os, importlib.util
fn = sys.argv[1]; led = "--ledger" in sys.argv
here = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv; sys.argv = ["betmatic_orders"]
spec = importlib.util.spec_from_file_location("bo", os.path.join(here, "..", "research", "form_gbm", "betmatic_orders.py"))
bo = importlib.util.module_from_spec(spec); spec.loader.exec_module(bo); sys.argv = _argv
rows = list(csv.DictReader(open(fn)))
if not rows: sys.exit(3)
new = bo.no_gaps([dict(r) for r in rows])
new.sort(key=lambda x: (int(x["race"]), x["horse"], float(x["min_odds"])))
same = [tuple(r.values()) for r in new] == [tuple(r.values()) for r in sorted(rows, key=lambda x: (int(x["race"]), x["horse"], float(x["min_odds"])))]


def labels(rs):
    out, step = {}, {}
    for o in rs:
        k = (o.get("date"), o["venue"], o["race"], o["number"]); step[k] = step.get(k, 0) + 1
        stake = round(float(o["stake_units"]) * 50)
        if stake < 1: continue
        out[f"fk-{o['date']}-{o['venue'].lower().replace(' ', '')}-r{o['race']}-n{o['number']}-s{step[k]}"] = (
            f"{float(o['min_odds']):.2f}", f"{float(o['max_odds']):.2f}", stake)
    return out


if not led:
    if same: sys.exit(3)
    with open(fn, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(new)
    print(f"{fn}: rewritten, {len(rows)} -> {len(new)} orders"); sys.exit(0)
lf = fn[:-4] + "-ledger.csv"
if not os.path.exists(lf): sys.exit(4)
L = list(csv.DictReader(open(lf)))
want = labels(new)
keep, drop = [], []
for r in L:
    w_ = want.get(r["label"])
    live = bool(r["notification_ids"])
    ok = w_ and live and (f"{float(r['min_odds']):.2f}", f"{float(r['max_odds']):.2f}" if r["max_odds"] else "", int(float(r["stake"]))) == w_
    (keep if ok or not live else drop).append(r)
if not drop and same: sys.exit(3)
with open(fn, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(new)
hd = list(L[0])
with open(lf, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=hd); w.writeheader(); w.writerows([r for r in keep if r["notification_ids"]])
with open(fn[:-4] + "-ledger-gapcancel.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=hd); w.writeheader(); w.writerows(drop)
tosend = len([k for k in want if k not in {r["label"] for r in keep if r["notification_ids"]}])
print(f"changed {len(drop)}, kept {len([r for r in keep if r['notification_ids']])}, to send {tosend}, sheet {len(rows)} -> {len(new)} orders")
