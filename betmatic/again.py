"""Takes the dogs' orders still waiting for a day off BetMatic, race by race, and lets each cleared race be sent once more
(28 Dec 2026, founder, asked whether to cancel the 588 orders for Tuesday to Thursday and send those races again at the new
unit: "Cancel them and make them $50").

    python betmatic/again.py SENT.csv LEDGER.csv [LEDGER.csv ...] --day 2026-12-29 --states VIC SA WA TAS [--send]

A race goes back on the list to send only when BetMatic itself shows EVERY one of its orders cancelled and none fired, read
again after the cancels. Otherwise its record stays, so it can never carry two sets of orders (18 Dec 2026: a resend doubled
Big Darryl). Left exactly as they are: a race TAB has priced, a race with an order that fired or a bet on it, and a race
with an order BetMatic does not list. BetMatic's waiting list covers the last 24 hours only, so its full list is read here.
Counts only are printed. Without --send nothing changes. Exits 1 if Betwatch does not answer or a race did not come clear.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from open_now import opened                # noqa: E402
from sheet_once import FIELDS, race, read  # noqa: E402

CODE = "Greyhounds"
STATES = ("VIC", "SA", "WA", "TAS")


def prefix(o: dict) -> str:
    """The start of every label a race's orders carry: gh-2026-12-29-sandownpark-r4-n"""
    from betmatic_send import label
    return label({**o, "number": ""}, 1, "", CODE).rsplit("-s", 1)[0]


def fired(n: dict) -> bool:
    return bool(n.get("is_triggered") or n.get("triggered_at"))


def held(bm, day: str) -> list:
    """Every order made for the dogs from five days before the race day, cancelled and fired ones too."""
    d = date.fromisoformat(day)
    return [n for n in bm.get_all("/notification/", date_from=str(d - timedelta(days=5)), date_to=str(d + timedelta(days=1)), code=CODE) if isinstance(n, dict)]


def bets(bm, day: str) -> list:
    """The labels of the dogs' orders BetMatic holds a bet record for, taken by TAB or not."""
    d = date.fromisoformat(day)
    return [str(x.get("label") or "") for x in bm.get_all("/bet/", date_from=str(d - timedelta(days=5)), date_to=str(d + timedelta(days=1)), code=CODE) if isinstance(x, dict)]


def sort(sent: list, ledger: list, on: list, tried: list, priced: set) -> dict:
    """{race: (kind, its orders on BetMatic still waiting)}. kind: priced, fired, unlisted, waiting, or clear."""
    out = {}
    for o in sent:
        p, k = prefix(o), race(o)
        mine = [n for n in on if str(n.get("label") or "").startswith(p)]
        ids = {i for r in ledger if r["label"].startswith(p) for i in (r["notification_ids"] or "").split("&") if i}
        wait = [n for n in mine if not n.get("is_canceled") and not fired(n)]
        kind = ("priced" if k in priced else "fired" if any(map(fired, mine)) or any(t.startswith(p) for t in tried)
                else "unlisted" if not ids or ids - {str(n.get("id")) for n in mine} else "waiting" if wait else "clear")
        out[k] = (kind, wait)
    return out


def cancel(bm, orders: list) -> Counter:
    said = Counter()
    for n in orders:
        for k in range(4):
            code, _ = bm.post(f"/notification/{n['id']}/cancel/")
            if code < 500:
                break
            time.sleep(2 * (k + 1))
        said[code] += 1
    return said


def swap(bm, sent_fn: str, ledger: list, day: str, feed, send: bool) -> int:
    """feed() gives the day's races from Betwatch; it is asked again after the cancels."""
    sent = read(sent_fn)
    dogs = [{**o, "horse": r["horse"]} for o in sent for r in ledger if r["label"].startswith(prefix(o))]
    look = lambda: sort(sent, ledger, held(bm, day), bets(bm, day), opened(dogs, feed())[0])
    say = lambda s: ", ".join(f"{v} {k}" for k, v in sorted(Counter(k for k, _ in s.values()).items())) or "none"
    was = look()
    todo = [n for k, w in was.values() if k == "waiting" for n in w]
    print(f"{day}: {len(sent)} races sent ({say(was)}); {len(todo)} waiting orders to cancel")
    if not send:
        print("dry run: nothing cancelled")
        return 0
    if todo:
        print("cancelled, by BetMatic's answer: " + ", ".join(f"{c} x{n}" for c, n in sorted(cancel(bm, todo).items())))
    now = look()
    clear = {k for k, (kind, _) in now.items() if kind == "clear"}
    with open(sent_fn, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows([o for o in sent if race(o) not in clear])
    stuck = [k for k, (kind, _) in was.items() if kind == "waiting" and k not in clear]
    print(f"now: {say(now)}; {len(clear)} races may be sent once more, {len(sent) - len(clear)} left as they are"
          + (f"; {len(stuck)} DID NOT COME CLEAR and will not be sent again" if stuck else ""))
    return 1 if stuck else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sent"); ap.add_argument("ledgers", nargs="+")
    ap.add_argument("--day", required=True); ap.add_argument("--states", nargs="+", required=True)
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args()
    from greyhound import betwatch as B
    today = datetime.now(ZoneInfo("Australia/Melbourne")).strftime("%Y-%m-%d")

    def feed():
        s = B._session()
        got = [B.compact(r) for r in B.fetch_day(s, a.day, locations=tuple(a.states))]
        # a later day with no race listed has none priced, as long as today's are listed (open_now.py)
        if not got and not (a.day > today and B.fetch_day(s, today, locations=STATES)):
            raise RuntimeError("no race listed")
        return got

    ledger = [r for f in a.ledgers for r in read(f) if (r.get("notification_ids") or "").strip()]
    if not read(a.sent) or not ledger:
        print(f"{a.day}: nothing on record as sent")
        return 0
    from betmatic_send import BM
    try:
        return swap(BM(), a.sent, ledger, a.day, feed, a.send)
    except (B.BetwatchError, RuntimeError) as e:                 # the kind only: the log is public
        print(f"Betwatch did not answer ({type(e).__name__}): which races are open is not known, so no race is let go again")
        return 1


if __name__ == "__main__":
    sys.exit(main())
