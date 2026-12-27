"""The dogs' bets TAB has taken, as they are taken (26 Dec 2026, founder: "Send a bet here when we take it"). READ ONLY:
it asks BetMatic for the day's bet records and sends, changes and cancels nothing.

    python betmatic/gh_taken.py 2026-12-26 --known 3 [--minutes 8] [--every 6]
    python betmatic/gh_taken.py 2026-12-26 --logs cranbourne-r5       the bot's own log of each order in that race (all = every race)

It waits until more than `known` of the day's orders have been bet, gives the race's other orders a few seconds, then
seals the day's records to the card key and stops (a running job's log can't be read, so it ends to say so). With
nothing new it seals what there is after `minutes`. The records name dogs and prices, so the public log prints counts
only. Only labels gh-DAY- are read: no other code's bets are looked at.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import requests                            # noqa: E402
from greyhound import sealed               # noqa: E402

LABEL = re.compile(r"^gh-(\d{4}-\d\d-\d\d)-(.+?)-r(\d+)-n(\d+)-s(\d+)")


def records(bm, day: str) -> list:
    """The day's orders that BetMatic has tried: [{venue, race, n, s, took, amount, odds, at, why, status, profit,
    deduction, fields}]. status is BetMatic's own result once TAB has settled the bet: Won, Lost or Refund ("" until
    then); profit is BetMatic's dollars. fields are the names of what BetMatic holds on the record, never the values."""
    d = date.fromisoformat(day)
    out = []
    # an order can be made and bet up to four days before the race (Saturday's city meeting opens on the Wednesday)
    for x in bm.get_all("/bet/", date_from=str(d - timedelta(days=4)), date_to=str(d + timedelta(days=1)), code="Greyhounds"):
        m = LABEL.match(str(x.get("label") or "")) if isinstance(x, dict) else None
        if not m or m[1] != day:
            continue
        took = x.get("submit_result") == "Success"
        out.append({"venue": m[2], "race": int(m[3]), "n": int(m[4]), "s": int(m[5]), "took": took,
                    "amount": x.get("amount"), "odds": x.get("current_odds"), "at": x.get("submit_time") or x.get("created_at"),
                    "why": "" if took else str(x.get("submit_error") or x.get("submit_result") or "")[:120],
                    "status": str(x.get("status") or ""), "profit": x.get("profit"), "fields": sorted(x),
                    "deduction": next((v for k, v in x.items() if "deduction" in k), None)})
    return out


def logs(bm, day: str, race: str) -> list:
    """The bot's log of each of the day's orders in one race (venue-rN), or in every race ("all"):
    [{label, made, fired, odds, max_odds, log, bets}]."""
    d = date.fromisoformat(day)
    want = f"gh-{day}-" if race == "all" else f"gh-{day}-{race}-n"
    held = [n for n in bm.get_all("/notification/", date_from=str(d - timedelta(days=4)), date_to=str(d + timedelta(days=1)), code="Greyhounds")
            if isinstance(n, dict) and str(n.get("label") or "").startswith(want)]

    def one(n):
        got = {}
        for k, path in (("log", f"/bot/logs/{n['id']}/"), ("bets", f"/bet/notification/{n['id']}/")):
            try:
                got[k] = bm.get(path)
            except requests.RequestException as e:
                got[k] = type(e).__name__
        rows = got["bets"].get("bets", []) if isinstance(got["bets"], dict) else got["bets"]
        return {"label": n["label"], "made": n.get("created_at"), "fired": n.get("triggered_at"), "attempts": n.get("max_attempts"),
                "delay": n.get("delay_between_attempts"), "odds": n.get("odds"), "max_odds": n.get("max_odds"), "log": got["log"],
                "bets": [{k: b.get(k) for k in ("amount", "current_odds", "submit_result", "submit_error", "submit_time", "created_at")}
                         for b in rows if isinstance(b, dict)]}
    with ThreadPoolExecutor(4) as ex:                # reads only, as gh_timing.py does
        return list(ex.map(one, held))


def wait(bm, day: str, known: int, minutes: float, every: float, clock=time.monotonic, sleep=time.sleep, settle: float = 5) -> list:
    """The day's records once more than `known` orders have been bet, or as they stand after `minutes`."""
    end, got = clock() + 60 * minutes, []
    while True:
        try:
            got = records(bm, day)
        except requests.RequestException as e:             # one bad answer is not the end of the watch
            print(f"BetMatic did not answer ({type(e).__name__}); trying again")
        if sum(r["took"] for r in got) > known:
            sleep(settle)                                  # the bot is still working through the race
            try:
                got = records(bm, day)
            except requests.RequestException:
                pass
            return got
        if clock() + every > end:
            return got
        sleep(every)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("day")
    ap.add_argument("--known", type=int, default=0)
    ap.add_argument("--minutes", type=float, default=8)
    ap.add_argument("--every", type=float, default=6)
    ap.add_argument("--logs", default="", help="venue-rN (or all): those orders in the bot's own log, sealed")
    a = ap.parse_args()
    from betmatic_send import BM
    if a.logs:
        got = logs(BM(), a.day, a.logs)
        print(f"{a.day}: the bot's log of {len(got)} orders ({a.logs if a.logs == 'all' else 'one race'})")
        print("\n".join(sealed.seal(json.dumps({"day": a.day, "logs": got}).encode())[0]))
        return 0
    got = wait(BM(), a.day, a.known, a.minutes, a.every)
    took = [r for r in got if r["took"]]
    print(f"{a.day}: {len(took)} orders bet ({a.known} known before), {len(got) - len(took)} tried and not taken, "
          f"on {len({(r['venue'], r['race'], r['n']) for r in took})} dogs in {len({(r['venue'], r['race']) for r in took})} races; "
          f"{sum(bool(r['status']) for r in took)} of those orders settled")
    lines, _ = sealed.seal(json.dumps({"day": a.day, "records": got}).encode())
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
