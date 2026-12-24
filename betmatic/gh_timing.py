"""How fast the dogs' Market Open orders really were (25 Dec 2026, after the founder passed on what the thoroughbred side
learned: few orders a race, biggest first). READ ONLY: it asks BetMatic when each order was fired and what the bot logged,
and sends, changes and cancels nothing.

    python betmatic/gh_timing.py 2026-12-14 2026-12-22 [--races 5]      orders MADE from the first day up to the second

BetMatic lists every order made on those days (GET /notification/, Sydney days, the second one left out); the dogs' are the
ones labelled gh-. For a sample of each race day's races, spread over the day: the seconds from BetMatic firing the race's first order
(triggered_at) to the bot having the first and the last of them, to the bot's last step, and how that grows with the number
of orders; how many orders the bot never logged; how many dogs had more than one order bet. Counts and seconds only: no
dog, race, price or stake is printed, because the sheet holds GRV's values and the Actions logs are public.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import requests                            # noqa: E402
from betmatic_send import BM, results      # noqa: E402

STAMP = re.compile(r"\[(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d)\] ?(.*)")


OWN = set("""skipped skip queued checking bots bot price odds max min maximum minimum balance bet placed success successful failed
error attempt attempts retry retrying waiting market open closed not available low lower higher high than insufficient funds
session sessions review rejected accepted scratched suspended stopped cancelled started received placing found loading login
page stake amount limit reached current required runner runners race""".split())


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
                out.append((t, plain(m[2])))
    return sorted(out, key=lambda x: x[0])           # the bot's own order within a second


def plain(line: str) -> str:
    """The bot's words with every name and number out: lower-case words, and the capitalised ones known to be its own."""
    w = re.findall(r"[A-Za-z]+", re.sub(r"^[^:]*?, [^:|]*? ?:", "", line))
    return " ".join(x.lower() for x in w if x.islower() and len(x) > 1 or x.lower() in OWN)[:90]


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


def listed(bm, a: str, b: str) -> dict:
    """{race day: {race: [the orders BetMatic holds for it]}} of the dogs' orders made from day a up to day b."""
    out: dict = {}
    for n in bm.get_all("/notification/", date_from=a, date_to=b, code="Greyhounds"):
        lab = str(n.get("label") or "") if isinstance(n, dict) else ""
        if lab.startswith("gh-") and race_key(lab) and not n.get("is_canceled"):
            out.setdefault(lab[3:13], {}).setdefault(race_key(lab), []).append(n)
    return out


def dog(lab: str) -> str:
    return re.search(r"-n(\d*)-s\d+", lab)[1]


def read(bm, race: list) -> list:
    """What the bot logged and bet on each fired order of a race; nothing is asked about a race that never fired."""
    out = [{"fired": when(n["triggered_at"]) if n.get("triggered_at") else None, "steps": [], "bet": False,
            "dog": dog(n["label"]), "id": n.get("id")} for n in race]

    def ask(o):
        try:
            o["steps"] = steps(bm.get(f"/bot/logs/{o['id']}/"))
            got = bm.get(f"/bet/notification/{o['id']}/")
            recs = got.get("bets", results(got)) if isinstance(got, dict) else got
            o["bet"] = any(isinstance(x, dict) and x.get("submit_result") == "Success" for x in (recs if isinstance(recs, list) else [recs]))
        except requests.HTTPError:
            pass
    with ThreadPoolExecutor(4) as ex:                # reads only; BetMatic puts no limit on its data endpoints
        list(ex.map(ask, [o for o in out if o["fired"]]))
    return out


def bets_on(bm, a: str, b: str) -> None:
    """Every record of a dogs' bet on those days (GET /bet/): how many TAB took, why the rest failed, how many dogs were bet
    by more than one of our orders, and how long after BetMatic's record was made the bet went in."""
    rows = [x for x in bm.get_all("/bet/", date_from=a, date_to=b, code="Greyhounds") if isinstance(x, dict)]
    took = [x for x in rows if x.get("submit_result") == "Success"]
    ours = [x for x in took if str(x.get("label") or "").startswith("gh-")]
    print(f"bet records for the dogs: {len(rows)}; TAB took {len(took)}, {len(ours)} of them from our orders")
    why = Counter((plain(str(x.get("submit_result"))) or "no result", plain(str(x.get("submit_error") or ""))) for x in rows if x not in took)
    for (r, e), n in why.most_common(8):
        print(f"  {n}: {r}{': ' + e if e else ''}")
    dogs = Counter(re.sub(r"-s\d+.*$", "", x["label"]) for x in ours)
    print(f"  our orders bet on {len(dogs)} dogs; {sum(n > 1 for n in dogs.values())} of them by more than one order")
    days = Counter(x["label"][3:13] for x in ours)
    print("  by race day: " + (", ".join(f"{d} {n}" for d, n in sorted(days.items())) or "none"))
    wait = [when(x["submit_time"]) - when(x["created_at"]) for x in ours if when(x.get("submit_time")) and when(x.get("created_at"))]
    if wait:
        print(f"  seconds from the record being made to the bet: median {median(wait):.0f}, {min(wait):.0f} to {max(wait):.0f}")
    worked(rows)


def worked(rows: list) -> None:
    """How fast the bot really works a race: BetMatic makes a record for every order it tried (a refused one has no
    submit_time, so the record's own time is used), so a race's records in time order give the seconds between one and the next. Only races with three or more tries inside ten minutes count."""
    races, tries = {}, Counter()
    for x in rows:
        lab, t = str(x.get("label") or ""), when(x.get("created_at"))
        if lab.startswith("gh-") and t:
            races.setdefault(re.sub(r"-n\d+.*$", "", lab), []).append((t, lab))
            tries[lab] += 1
    gaps, spans, alls = [], [], []
    for v in races.values():
        t = sorted(a for a, _ in v)
        t = [a for a in t if a - t[0] <= 600]
        if len(t) < 3:
            continue
        gaps += [b - a for a, b in zip(t, t[1:])]
        spans.append(t[-1] - t[0])
        alls.append(len(t))
    if not spans:
        print(f"  no race with three or more orders tried ({len(races)} races, {sum(tries.values())} timed records)")
        return
    print(f"  {len(spans)} races with three or more orders tried, {median(alls):.0f} a race ({min(alls)} to {max(alls)}): first try to last "
          f"{median(spans):.0f} seconds ({min(spans):.0f} to {max(spans):.0f}); between one try and the next, median {median(gaps):.1f}, "
          f"mean {sum(gaps) / len(gaps):.1f}; orders tried more than once: {sum(n > 1 for n in tries.values())} of {len(tries)}")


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
    ap.add_argument("first")
    ap.add_argument("last")
    ap.add_argument("--races", type=int, default=5, help="0 = the bets on record only")
    a = ap.parse_args()
    t0 = time.monotonic()
    bm, every, last, spans = BM(), [], Counter(), []
    bets_on(bm, a.first, a.last)
    if not a.races:
        return 0
    days = listed(bm, a.first, a.last)
    print(f"{len(days)} race days with dogs' orders, read in {time.monotonic() - t0:.0f} seconds")
    for day, by in sorted(days.items()):
        fired = {k: v for k, v in by.items() if any(n.get("triggered_at") for n in v)}
        print(f"{day}: {len(by)} races, {sum(map(len, by.values()))} orders not cancelled; {len(fired)} races fired")
        rs = []
        for k in sample(sorted(fired, key=lambda k: min(str(n["triggered_at"]) for n in fired[k] if n.get("triggered_at"))), a.races):
            got = read(bm, fired[k])
            rs.append(race_times(got))
            last.update(" > ".join(dict.fromkeys(w for _, w in o["steps"])) for o in got if o["steps"])
            spans += [o["steps"][-1][0] - o["steps"][0][0] for o in got if o["steps"]]
        if rs:
            show(rs)
            every += rs
    if every:
        print("every day read:")
        show(every)
        print(f"orders the bot was still trying 20 seconds after it first had them: {sum(x > 20 for x in spans)} of {len(spans)}")
        print("the bot's words on an order, commonest first (dogs' names and numbers taken out):")
        for w, n in last.most_common(15):
            print(f"  {n}: {w or '(nothing in lower case)'}")
    print(f"{time.monotonic() - t0:.0f} seconds")
    return 0


if __name__ == "__main__":
    sys.exit(main())
