"""How fast the dogs' Market Open orders really were (25 Dec 2026, after the founder passed on what the thoroughbred side
learned: few orders a race, biggest first). READ ONLY: it asks BetMatic when each order was fired and what the bot logged,
and sends, changes and cancels nothing.

    python betmatic/gh_timing.py LEDGER.csv [LEDGER.csv ...] [--races 5]

For a sample of each ledger's races, spread over the day: the seconds from BetMatic firing the race's first order
(triggered_at) to the bot having the first and the last of them, to the bot's last step, and how that grows with the number
of orders; how many orders the bot never logged; how many dogs had more than one order bet. Counts and seconds only: no
dog, race, price or stake is printed, because the sheet holds GRV's values and the Actions logs are public.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import requests                            # noqa: E402
from betmatic_send import BM, results      # noqa: E402

STAMP = re.compile(r"\[(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d)\] ?(.*)")


def race_key(lab: str) -> str:
    m = re.match(r"^(.*?-r\d+)-n\d*-s\d+", lab)
    return m.group(1) if m else ""


def when(s) -> float | None:
    """A BetMatic time as seconds; one with no zone is read as UTC."""
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).timestamp()


def steps(logs) -> list:
    """[(seconds, words)] for the bot's lines on one order, in time order. The bot's clock carries no zone, so its times are
    only good to a whole number of half hours: near() puts them beside BetMatic's."""
    out = []
    for g in logs if isinstance(logs, list) else []:
        for x in g.get("logs") or []:
            m = STAMP.search(str(x.get("log")))
            if m:
                t = datetime.strptime(m[1], "%Y/%m/%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
                out.append((t, " ".join(re.findall(r"\b[a-z]{2,}\b", re.sub(r"^.*? :", "", m[2])))[:60]))
    return sorted(out)


def near(t: float, ref: float) -> float:
    """t moved by the whole half hours that bring it nearest ref: the seconds between them."""
    d = t - ref
    return d - 1800 * round(d / 1800)


def sample(keys: list, n: int) -> list:
    if len(keys) <= n:
        return keys
    return [keys[round(i * (len(keys) - 1) / (n - 1))] for i in range(n)] if n > 1 else keys[:1]


def slope(xy: list) -> float:
    mx, my = sum(x for x, _ in xy) / len(xy), sum(y for _, y in xy) / len(xy)
    v = sum((x - mx) ** 2 for x, _ in xy)
    return sum((x - mx) * (y - my) for x, y in xy) / v if v else float("nan")


def race_times(orders: list) -> dict | None:
    """orders: [{fired, steps, bet, dog}] of one race."""
    fired = [o["fired"] for o in orders if o["fired"]]
    if not fired:
        return None
    t0 = min(fired)
    got = sorted(near(o["steps"][0][0], t0) for o in orders if o["steps"])
    done = sorted(near(o["steps"][-1][0], t0) for o in orders if o["steps"])
    bets = Counter(o["dog"] for o in orders if o["bet"])
    return {"n": len(orders), "fire_span": max(fired) - t0, "got": got, "done": done, "unseen": sum(not o["steps"] for o in orders),
            "bets": sum(bets.values()), "dogs_bet": len(bets), "doubled": sum(v > 1 for v in bets.values())}


def read(bm, rows: list) -> list:
    out = []
    for r in rows:
        for i in (r.get("notification_ids") or "").split("&"):
            if not i:
                continue
            n = next((x for x in results(bm.get("/notification/", label=r["label"], page_size=100))
                      if isinstance(x, dict) and str(x.get("id")) == i), {})
            fired = when(n["triggered_at"]) if n.get("triggered_at") and not n.get("is_canceled") else None
            logs, bet = [], False
            if fired:
                try:
                    logs = steps(bm.get(f"/bot/logs/{i}/"))
                    got = bm.get(f"/bet/notification/{i}/")
                    recs = got.get("bets", results(got)) if isinstance(got, dict) else got
                    bet = any(isinstance(x, dict) and x.get("submit_result") == "Success" for x in (recs if isinstance(recs, list) else [recs]))
                except requests.HTTPError:
                    pass
            out.append({"fired": fired, "steps": logs, "bet": bet, "dog": r["number"]})
            time.sleep(0.1)
    return out


def show(rs: list) -> None:
    q = lambda v: f"{median(v):.0f} ({min(v):.0f} to {max(v):.0f})" if v else "none"   # noqa: E731
    seen = [r for r in rs if r["got"]]
    print(f"  {len(rs)} races fired, orders a race {q([r['n'] for r in rs])}; BetMatic fired a race's orders over {q([r['fire_span'] for r in rs])} seconds")
    print(f"  seconds from the race's first fire, median (range): first order with the bot {q([r['got'][0] for r in seen])}; "
          f"last order with the bot {q([r['got'][-1] for r in seen])}; last step {q([r['done'][-1] for r in seen])}")
    print(f"  orders the bot never logged: {sum(r['unseen'] for r in rs)} of {sum(r['n'] for r in rs)}; "
          f"bets on: {sum(r['bets'] for r in rs)} on {sum(r['dogs_bet'] for r in rs)} dogs, {sum(r['doubled'] for r in rs)} dogs bet twice")
    xy = [(r["n"], r["got"][-1]) for r in seen]
    if len(xy) >= 5:
        print(f"  each extra order in a race puts the last one {slope(xy):+.2f} seconds later")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ledgers", nargs="+")
    ap.add_argument("--races", type=int, default=5)
    a = ap.parse_args()
    bm, every, last = BM(), [], Counter()
    for fn in sorted(a.ledgers):
        rows = [r for r in csv.DictReader(open(fn)) if r.get("notification_ids")]
        by: dict = {}
        for r in rows:
            by.setdefault(race_key(r["label"]), []).append(r)
        by.pop("", None)
        day, rs = re.sub(r"[^0-9-]", "", os.path.basename(fn))[:10], []
        for k in sample(sorted(by), a.races):
            orders = read(bm, by[k])
            t = race_times(orders)
            if t:
                rs.append(t)
            last.update(o["steps"][-1][1] for o in orders if o["steps"])
        print(f"{day}: {len(by)} races and {len(rows)} orders in the ledger")
        if rs:
            show(rs)
            every += rs
        else:
            print("  none of the sampled races fired (cancelled, or never reached)")
    if every:
        print("every day read:")
        show(every)
        print("the bot's last word on an order, commonest first (dogs' names and numbers taken out):")
        for w, n in last.most_common(12):
            print(f"  {n}: {w or '(nothing in lower case)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
