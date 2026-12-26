"""The orders a dogs' send left waiting on a dog that has been scratched since (27 Dec 2026). The 3am send puts three later
days in, and scratchings come out the afternoon before a meeting. BetMatic hands such an order to the bot all the same, and
the bot tries it again and again while other races' orders wait (README, Test 138).

    python betmatic/out_orders.py LEDGER OUT.csv --day 2026-12-28 --states VIC SA WA TAS

Writes the ledger's rows on scratched dogs to OUT, for `betmatic_send.py cancel OUT`. Nothing is sent to BetMatic from here.
Betwatch says who is out, matched by name within the race (greyhound/betwatch.py scratched_in); it lists a race only once a
bookmaker has priced it. A race TAB has already priced is left alone: its orders have fired. Counts only are printed.
Exits 3 when there is none, 1 when Betwatch does not answer.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys

from open_now import opened, out_of_it


def waiting(ledger: list) -> list:
    """The ledger's rows that hold an order, each with its race: the label up to the dog's number."""
    return [{**r, "date": "", "venue": re.sub(r"-n\d+-s\d+.*$", "", r["label"])} for r in ledger if r["notification_ids"].strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ledger"); ap.add_argument("out")
    ap.add_argument("--day", required=True); ap.add_argument("--states", nargs="+", required=True)
    a = ap.parse_args()
    from greyhound import betwatch as B
    from sheet_once import race
    try:
        feed = [B.compact(r) for r in B.fetch_day(B._session(), a.day, locations=tuple(a.states))]
    except Exception as e:                                       # the kind only: the log is public
        print(f"Betwatch did not answer ({type(e).__name__}): who is scratched is not known")
        return 1
    with open(a.ledger, newline="") as fh:
        had = list(csv.DictReader(fh))
    rows = waiting(had)
    gone, unseen = opened(rows, feed)
    dead = [o for o in out_of_it(rows, feed) if race(o) not in gone]
    print(f"{a.day}: {len(rows)} orders in {len({race(o) for o in rows})} races, {len(unseen)} of the races not in Betwatch's list yet, "
          f"{len(gone)} already priced by TAB; {len(dead)} orders on {len({(race(o), o['horse']) for o in dead})} scratched dog(s)")
    if not dead:
        return 3
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(had[0]), extrasaction="ignore")
        w.writeheader()
        w.writerows(dead)
    return 0


if __name__ == "__main__":
    sys.exit(main())
