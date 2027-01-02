"""Each race on a greyhound band sheet is sent to BetMatic once, whatever happens to the sheet afterwards.

22 Dec 2026, founder: "do it earliest that you can comfortably say all fields are out". The sheet now goes early in the
afternoon the day before (Saturday's city meetings on the Wednesday), and a later run sends only what was not ready
then. The sender's own check is by label, and a sheet priced again can give a dog more price bands, whose labels are
new: that would put a second set of orders on a dog already bet (18 Dec 2026: a resend doubled Big Darryl). So a race is
written down as sent BEFORE its first order goes, and is left out of every later send of that day.

    python betmatic/sheet_once.py join SHEET.csv VIC=a.csv SA=b.csv ...
    python betmatic/sheet_once.py pick SHEET.csv SENT.csv OUT.csv [--venues "SANDOWN PARK,THE MEADOWS"] [--ready A.csv ...]
    python betmatic/sheet_once.py mark OUT.csv SENT.csv
    python betmatic/sheet_once.py release SENT.csv LEDGER.csv [LEDGER.csv ...] --pending IDS.txt
    python betmatic/sheet_once.py answers [--minutes 20]

join puts the states' sheets into one, in the order given (26 Dec 2026, founder: "do all states"); a state with no file did
not race, or was not priced, and is named. pick writes the sheet's rows for races not in SENT (and, with --venues, only those meetings) and prints counts; it exits
3 when nothing is left. mark adds OUT's races to SENT. Counts only: no dog or price is printed.

--ready (26 Dec 2026, founder, asked whether each 3am send should take every later meeting that is ready: "Yes ... send all
to betmatic") keeps only the races those files list: the price run writes one for each day (ready_DAY.csv: fields drawn, and
in Victoria GRV's tips out). A race in none of them waits for a later night; a missing file lists no race.

release (23 Dec 2026, founder: the dogs' waiting orders were in the way of his horses, "cancel your order and put them in
at 3am") takes a cancelled day's races off the record so they can go in once more. It runs only after a cancel, on his
word, and refuses the whole day while BetMatic still lists any order from the ledgers as waiting (IDS.txt).

answers (3 Jan 2027: the 3am send died in its first second because betmatic.app's address could not be looked up, and it
was back soon after) waits until BetMatic's site takes a connection. It logs in to nothing and sends nothing, so the send
after it still happens once.
"""
from __future__ import annotations

import argparse
import csv
import os
import socket
import sys
import time
from datetime import datetime, timezone

FIELDS = ["date", "venue", "race", "sent_at"]


def race(o: dict) -> tuple:
    return o["date"], str(o["venue"]).strip().upper(), str(o["race"]).strip()


def read(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def join(out: str, parts: list) -> int:
    rows, names = [], None
    for p in parts:
        state, _, path = p.partition("=")
        if not os.path.exists(path):
            print(f"{state}: no sheet that day")
            continue
        got = read(path)
        with open(path, newline="") as fh:
            head = next(csv.reader(fh), [])
        if names and head != names:
            print(f"{state}: its sheet has other columns: nothing joined")
            return 1
        names = head
        print(f"{state}: {len({race(o) for o in got})} races, {len(got)} orders")
        rows += got
    if not names:
        return 1
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=names)
        w.writeheader()
        w.writerows(rows)
    return 0


def pick(sheet: str, sent: str, out: str, venues: str = "", ready: list | None = None) -> int:
    rows, done = read(sheet), {race(o) for o in read(sent)}
    want = {v.strip().upper() for v in venues.split(",") if v.strip()}
    unknown = want - {race(o)[1] for o in rows}
    if unknown:
        print("not on the sheet: " + ", ".join(sorted(unknown)))
    left = [o for o in rows if race(o) not in done and (not want or race(o)[1] in want)]
    races = {race(o) for o in rows}
    if ready is not None:
        ok = {race(o) for f in ready for o in read(f)}
        wait = {race(o) for o in left} - ok
        left = [o for o in left if race(o) in ok]
        print(f"{len(wait)} races not ready yet, left for a later night"
              + (": " + ", ".join(sorted({k[1] for k in wait})) if wait else ""))
    print(f"the sheet: {len(races)} races with orders, {len(races & done)} already sent and left out; "
          f"{len({race(o) for o in left})} races and {len(left)} orders to send"
          + (f" at {len(want)} named meeting(s)" if want else ""))
    if not left:
        return 3
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(left)
    return 0


def mark(out: str, sent: str) -> int:
    done = read(sent)
    have = {race(o) for o in done}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    new = sorted({race(o) for o in read(out)} - have)
    with open(sent, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(done + [dict(zip(FIELDS, (*k, now))) for k in new])
    print(f"{len(new)} races written down as sent, {len(done) + len(new)} for the day")
    return 0


def release(sent: str, ledgers: list, pending: str) -> int:
    """Take the ledgers' races off the day's record, only if none of their orders is still waiting on BetMatic."""
    rows = [r for fn in ledgers for r in read(fn)]
    ids = {i for r in rows for i in (r.get("notification_ids") or "").split("&") if i}
    if not ids:
        print("the ledgers hold no orders: nothing released")
        return 1
    with open(pending) as fh:
        waiting = ids & {x.strip() for x in fh if x.strip()}
    if waiting:
        print(f"{len(waiting)} of {len(ids)} orders are still waiting on BetMatic: nothing released, cancel first")
        return 1
    done = read(sent)
    with open(sent, "w", newline="") as fh:
        csv.DictWriter(fh, fieldnames=FIELDS).writeheader()
    print(f"none of {len(ids)} orders is waiting on BetMatic; {len(done)} races taken off the day's record")
    return 0


def answers(minutes: float = 20, every: float = 20, host: str = "betmatic.app") -> int:
    """Wait for BetMatic's site to take a connection: 0 when it does, 1 when it has not by the end."""
    end, misses = time.monotonic() + minutes * 60, 0
    while True:
        try:
            socket.create_connection((host, 443), timeout=15).close()
            if misses:
                print(f"BetMatic answered after {misses} missed tries")
            return 0
        except OSError as e:
            misses += 1
            if misses == 1:
                print(f"BetMatic is not answering ({type(e).__name__}): waiting up to {minutes:g} minutes")
            if time.monotonic() >= end:
                print(f"BetMatic did not answer in {minutes:g} minutes: nothing sent")
                return 1
            time.sleep(every)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    j = sp.add_parser("join")
    j.add_argument("out")
    j.add_argument("parts", nargs="+")
    p = sp.add_parser("pick")
    for n in ("sheet", "sent", "out"):
        p.add_argument(n)
    p.add_argument("--venues", default="")
    p.add_argument("--ready", nargs="*", default=None)
    m = sp.add_parser("mark")
    for n in ("out", "sent"):
        m.add_argument(n)
    r = sp.add_parser("release")
    r.add_argument("sent")
    r.add_argument("ledgers", nargs="+")
    r.add_argument("--pending", required=True)
    w = sp.add_parser("answers")
    w.add_argument("--minutes", type=float, default=20)
    a = ap.parse_args()
    if a.cmd == "answers":
        sys.exit(answers(a.minutes))
    if a.cmd == "join":
        sys.exit(join(a.out, a.parts))
    if a.cmd == "release":
        sys.exit(release(a.sent, a.ledgers, a.pending))
    sys.exit(pick(a.sheet, a.sent, a.out, a.venues, a.ready) if a.cmd == "pick" else mark(a.out, a.sent))
