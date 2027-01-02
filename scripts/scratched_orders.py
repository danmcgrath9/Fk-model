"""Orders on scratched horses in meetings whose race has not opened at TAB yet.

Founder, 28 Dec 2026: "Yep you can" (cancel orders on scratched horses before every market opens). The bot retries an
order on a scratched horse about 60 times and tries nothing else meanwhile, so one left in place makes it late to the
next open (Naracoorte R5 Ratnaraj, 28 Dec, 1m18s late; Randwick, 23 Dec).

  python3.13 scripts/scratched_orders.py BETWATCH.md OUT-ledger.csv LEDGER.csv ...
Then commit, push and run fk-betmatic `cancel` on OUT. Rows already listed in data/state_bets/scratched-cancelled.txt
are left out. Prints counts only.
"""
import csv, io, os, re, sys

DONE = "data/state_bets/scratched-cancelled.txt"
ALIAS = {"yarraglen": "yarravalley", "beaumont": "newcastle", "morphettvilleparks": "morphettville", "murraybridgegh": "murraybridge", "fanniebay": "darwin", "pioneerpark": "alicesprings", "devonportsynthetic": "devonport"}


def key(s):
    return re.sub(r"[^a-z]", "", (s or "").lower())


def main(bw, out, ledgers):
    lines = open(bw).read().splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith("date,state,track"))
    scr, opened = set(), set()
    for r in csv.DictReader(io.StringIO("\n".join(lines[i:]))):
        if not r.get("name") or r["track"].endswith(" T"):
            continue
        t = key(r["track"])
        if r["scr_min"]:
            scr.add((r["date"], t, r["race"], key(r["name"])))
        first = (r["tab_first"] or "").split(":")[0]
        if first and float(first) > 1.01:
            opened.add((r["date"], t, r["race"]))
    done = set(open(DONE).read().split()) if os.path.exists(DONE) else set()
    rows, hdr = [], None
    for f in ledgers:
        rd = csv.DictReader(open(f))
        for r in rd:
            hdr = hdr or rd.fieldnames
            m = re.match(r"fk-(\d{4}-\d\d-\d\d)-(.+)-r\d+-n", r["label"])
            t = ALIAS.get(key(m[2]), key(m[2]))
            if (m[1], t, r["race"], key(r["horse"])) in scr and (m[1], t, r["race"]) not in opened \
                    and r["notification_ids"] and r["notification_ids"] not in done:
                rows.append(r)
    if rows:
        with open(out, "w", newline="") as g:
            w = csv.DictWriter(g, hdr, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
    print(len(rows), "orders to cancel:", sorted({(r["label"][14:].split("-r")[0], "R" + r["race"], r["horse"]) for r in rows}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
