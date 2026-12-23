"""swap_orders.py prepare OUT PREFIX... [--bw FILE...] | merge OUT

Update orders already on BetMatic after a re-price, replacing only the ones that changed (the 2% rule in
nogap_sheet.py), in one cancel job and one send job for any number of meetings (founder, 23 Dec 2026: the
meeting-by-meeting changeover was "taking to long").

prepare: for each sheet prefix (e.g. data/live_bets/2026-12-27-seymour) run nogap_sheet.py --ledger, then write
  OUT-cancel.csv  every meeting's orders to cancel   -> fk-betmatic action cancel
  OUT.csv         every changed horse's rows          -> fk-betmatic action send (labels still live are skipped)
  A meeting any --bw Betwatch file shows as open, or one without a ledger, is skipped and named. Commit and push
  before dispatching. Exit 3: nothing changed anywhere.
merge: after the send, move each row of OUT-ledger.csv into its meeting's ledger and check every meeting's ledger
  against its sheet (prints "OK" or the counts missing / extra). Commit and push afterwards."""
import csv, glob, io, os, re, subprocess, sys
csv.field_size_limit(10**9)
here = os.path.dirname(os.path.abspath(__file__))
n = lambda s: re.sub(r"[^a-z]", "", s.lower())
lab = lambda o, k: f"fk-{o['date']}-{o['venue'].lower().replace(' ', '')}-r{o['race']}-n{o['number']}-s{k}"
ALIAS = {"beaumont": "newcastle"}


def wanted(sheet):
    step, out = {}, {}
    for o in csv.DictReader(open(sheet)):
        k = (o["race"], o["number"]); step[k] = step.get(k, 0) + 1
        if round(float(o["stake_units"]) * 50) >= 1: out[lab(o, step[k])] = k
    return out


mode, OUT = sys.argv[1], sys.argv[2]
if mode == "prepare":
    args = sys.argv[3:]; bw = []
    if "--bw" in args: i = args.index("--bw"); bw = args[i + 1:]; args = args[:i]
    opened = set()
    for f in bw:
        t = open(f).read(); a = t.find("CSV-BEGIN"); b = t.find("CSV-END")
        if a < 0: sys.exit(f"{f}: not a Betwatch output")
        opened |= {n(r["track"]) for r in csv.DictReader(io.StringIO(t[a + 9:b].strip())) if r["tab_first"]}
    cancel, send, hd_l, hd_s = [], [], None, None
    for P in args:
        sh = f"{P}-betmatic-preopen.csv"; v = n(next(csv.DictReader(open(sh)))["venue"])
        if any(v in x or x in v or ALIAS.get(v, "#") in x for x in opened): print(f"SKIP {P}: market open"); continue
        if not os.path.exists(f"{P}-betmatic-preopen-ledger.csv"): print(f"SKIP {P}: no ledger (first send, or rebuild it)"); continue
        r = subprocess.run([sys.executable, os.path.join(here, "nogap_sheet.py"), sh, "--ledger"], capture_output=True, text=True)
        if r.returncode == 3: print(f"{P}: nothing to change"); continue
        if r.returncode: print(f"STOP {P}: exit {r.returncode} {r.stdout} {r.stderr[-300:]}"); continue
        drop = list(csv.DictReader(open(f"{P}-betmatic-preopen-ledger-gapcancel.csv")))
        kept = {x["label"] for x in csv.DictReader(open(f"{P}-betmatic-preopen-ledger.csv"))}
        need = {k for l, k in wanted(sh).items() if l not in kept}
        rows = list(csv.DictReader(open(sh))); hd_s = hd_s or list(rows[0])
        cancel += drop; send += [o for o in rows if (o["race"], o["number"]) in need]
        if drop: hd_l = hd_l or list(drop[0])
        print(f"{P}: {r.stdout.strip()}; horses to resend {len(need)}")
    if not send and not cancel: sys.exit(3)
    with open(OUT + "-cancel.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=hd_l or ["label", "race", "number", "horse", "min_odds", "max_odds", "stake", "notification_ids", "message"]); w.writeheader(); w.writerows(cancel)
    with open(OUT + ".csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=hd_s or ["date"]); w.writeheader(); w.writerows(send)
    print(f"TOTAL cancel {len(cancel)} orders, send sheet {len(send)} rows: {OUT}-cancel.csv, {OUT}.csv")
elif mode == "merge":
    L = list(csv.DictReader(open(OUT + "-ledger.csv")))
    files = {}
    for f in glob.glob("data/live_bets/*-betmatic-preopen.csv") + glob.glob("data/state_bets/*-betmatic-preopen.csv"):
        r = next(csv.DictReader(open(f)), None)
        if r: files[(r["date"], n(r["venue"]))] = f
    touched, bad = set(), []
    for r in L:
        m = re.match(r"fk-(\d{4}-\d\d-\d\d)-([a-z]+)-r", r["label"]); f = files.get((m.group(1), m.group(2)))
        if not r["notification_ids"] or not f: bad.append(f"{r['label']}: {r['message'][:70]}"); continue
        lf = f.replace(".csv", "-ledger.csv"); touched.add(f)
        if r["label"] in {x["label"] for x in csv.DictReader(open(lf))}: continue
        with open(lf, "a", newline="") as fh: csv.DictWriter(fh, fieldnames=list(r)).writerow(r)
    for b in bad: print("NOT PLACED", b)
    for f in sorted(touched):
        led = {x["label"] for x in csv.DictReader(open(f.replace(".csv", "-ledger.csv"))) if x["notification_ids"]}
        want = set(wanted(f))
        print(os.path.basename(f)[:-21], "OK %d" % len(want) if want == led else f"sheet {len(want)} ledger {len(led)} MISSING {len(want - led)} EXTRA {len(led - want)}")
else:
    sys.exit(__doc__)
