"""Orders on horses BetMatic's own race list says are scratched, before the market opens.

Betwatch lists a race only once a market is up (29 Dec 2026: Captain Happy, Gawler R8, scratched 3:07pm, orders still on at the 4:39pm open), so
scripts/scratched_orders.py cannot see a race before that. BetMatic's schedule drops scratched horses, and a PRACTICE send (dry_run=yes) names them.

  python3.13 scripts/scratched_betmatic.py sheet BETWATCH.md OUT.csv      one row a horse, every sent meeting from today with no market up yet
  python3.13 scripts/scratched_betmatic.py find LOG OUT.csv LEDGER-OUT.csv   the live orders of the horses the practice run called scratched
"""
import csv, datetime, glob, io, os, re, sys
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scratched_orders import ALIAS, DONE, key


def sent():
    t = datetime.datetime.now(ZoneInfo("Australia/Melbourne")).date().isoformat()
    for f in sorted(glob.glob("data/live_bets/*-betmatic-preopen-ledger.csv") + glob.glob("data/state_bets/*-betmatic-preopen-ledger.csv")):
        if os.path.basename(f)[:10] >= t:
            yield f, f.replace("-ledger.csv", ".csv")


def sheet(bw, out):
    lines = open(bw).read().splitlines(); i = next(k for k, l in enumerate(lines) if l.startswith("date,state,track"))
    up = {(r["date"], key(r["track"]), r["race"]) for r in csv.DictReader(io.StringIO("\n".join(lines[i:])))
          if r.get("name") and (r["tab_first"] or "").split(":")[0] not in ("", "1.01")}
    rows, hdr = {}, None
    for led, sh in sent():
        rd = csv.DictReader(open(sh))
        for r in rd:
            hdr = hdr or rd.fieldnames; v = key(r["venue"]); v = ALIAS.get(v, v)
            if (r["date"], v, r["race"]) not in up:
                rows.setdefault((r["date"], r["venue"], r["race"], r["number"]), r)
    with open(out, "w", newline="") as g:
        w = csv.DictWriter(g, hdr, extrasaction="ignore"); w.writeheader(); w.writerows(rows.values())
    print(len(rows), "horses in", len({k[:2] for k in rows}), "meetings to check")


def find(log, sh, out):
    bad = set()
    for l in open(log):
        m = re.search(r"fk-(\d{4}-\d\d-\d\d)-([a-z0-9]+)-r(\d+)-n(\d+)-s\d+.*not running \(scratched\)", l)
        if m: bad.add(m.groups())
    done = set(open(DONE).read().split()) if os.path.exists(DONE) else set(); rows, hdr = [], None
    for led, _ in sent():
        rd = csv.DictReader(open(led))
        for r in rd:
            hdr = hdr or rd.fieldnames; m = re.match(r"fk-(\d{4}-\d\d-\d\d)-([a-z0-9]+)-r(\d+)-n(\d+)-s", r["label"])
            if m and m.groups() in bad and r["notification_ids"] and r["notification_ids"] not in done: rows.append(r)
    if rows:
        with open(out, "w", newline="") as g:
            w = csv.DictWriter(g, hdr, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print(len(rows), "orders to cancel:", sorted({(r["label"][3:].split("-n")[0], r["number"], r["horse"]) for r in rows}))


if __name__ == "__main__":
    {"sheet": sheet, "find": find}[sys.argv[1]](*sys.argv[2:])
