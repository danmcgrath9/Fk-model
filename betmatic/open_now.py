"""Leaves out of a dogs' sheet every race TAB has already priced (26 Dec 2026). A Market Open order made on an open market
fires at once, at whatever the price is by then, and the sheet is for TAB's FIRST price (18 Dec 2026: orders sent into open
markets, one of them a second bet on a dog the founder had already backed). TAB opens some meetings days ahead: four of
Sunday 27 December's Sale races were priced on the Thursday.

    python betmatic/open_now.py SHEET.csv OUT.csv --day 2026-12-27 --states VIC SA

Betwatch says which races have a TAB price. A sheet race is matched to the feed's race holding most of its dogs, by name, so
neither a track's name nor a renumbered race can hide it. If Betwatch does not answer it stops (exit 1) and nothing goes.
It lists a day days ahead only once a bookmaker has priced a race on it, so a later day with no race listed has none open,
as long as it lists today's races; with neither, it is taken as broken.
A race the feed does not list is kept and counted. Counts and meetings only are printed. Exits 3 when nothing is left.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from sheet_once import race, read          # noqa: E402


def norm(s) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(s).upper())


def opened(rows: list, feed: list) -> tuple:
    """(the sheet's races TAB has priced, the sheet's races the feed does not list). feed: betwatch.compact races."""
    from greyhound.betwatch import first_price
    where, priced = {}, {}
    for i, r in enumerate(feed):
        priced[i] = any(first_price(ru) for ru in r.get("runners") or [])
        for ru in r.get("runners") or []:
            where.setdefault(norm(ru.get("name")), []).append(i)
    out, unseen = set(), set()
    dogs: dict = {}
    for o in rows:
        dogs.setdefault(race(o), set()).add(norm(o["horse"]))
    for k, names in dogs.items():
        hits = Counter(i for n in names for i in where.get(n, []))
        if not hits:
            unseen.add(k)
            continue
        most = max(hits.values())
        tied = [i for i, c in hits.items() if c == most]       # a dog that is also a reserve elsewhere: its race number decides
        same = [i for i in tied if str(feed[i].get("number")) == k[2]] or tied
        if any(priced[i] for i in same):
            out.add(k)
    return out, unseen


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet"); ap.add_argument("out")
    ap.add_argument("--day", required=True); ap.add_argument("--states", nargs="+", required=True)
    a = ap.parse_args()
    from greyhound import betwatch as B
    today = datetime.now(ZoneInfo("Australia/Melbourne")).strftime("%Y-%m-%d")
    later, now = a.day > today, []
    try:
        s = B._session()
        feed = [B.compact(r) for r in B.fetch_day(s, a.day, locations=tuple(a.states))]
        if later and not feed:
            now = B.fetch_day(s, today, locations=("VIC", "SA", "WA", "TAS"))
    except Exception as e:                                       # the kind only: the log is public
        print(f"Betwatch did not answer ({type(e).__name__}): which races are open is not known, so nothing goes")
        return 1
    if not feed:
        if not later or not now:
            print("Betwatch lists no race that day: which races are open is not known, so nothing goes")
            return 1
        print(f"Betwatch lists no race that day yet ({len(now)} today): none is priced")
    rows = read(a.sheet)
    gone, unseen = opened(rows, feed)
    left = [o for o in rows if race(o) not in gone]
    by = Counter(v for _, v, _ in gone)
    print(f"{len(gone)} race(s) TAB has already priced are left out" + (": " + ", ".join(f"{v} {n}" for v, n in sorted(by.items())) if by else "")
          + f"; {len({race(o) for o in left})} races and {len(left)} orders to go"
          + (f"; {len(unseen)} of them not in Betwatch's list" if unseen else ""))
    if not left:
        return 3
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(left)
    return 0


if __name__ == "__main__":
    sys.exit(main())
