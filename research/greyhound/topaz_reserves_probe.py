"""Reserves and scratchings, the night before and on the day (23 Dec 2026). Counts and field names only.

On 23 Dec TAB opened seven of Victoria's 52 races and one of SA's with a dog our card did not have, or with a reserve
in a box our card had empty, and none was priced. Two questions before the card can carry them:

  1. History (the cached months): when a dog in a box is scratched and the race has reserves, how often does one get
     the box, and is it the first in order?
  2. Now (today's and tomorrow's races on Topaz): what a reserve's row holds before the race: a number, a price, form.

    PROBE_STATES=VIC,SA,WA python research/greyhound/topaz_reserves_probe.py greyhound/cache/topaz LABEL
"""
import gzip
import json
import os
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def num(v):
    x = pd.to_numeric(v, errors="coerce")
    return float(x) if pd.notna(x) else None


def history(d: Path, state: str, frm: str) -> None:
    c, order, gone_boxes = Counter(), Counter(), Counter()
    for f in sorted(d.glob(f"runs_{state}_*.json.gz")):
        if f.name[len(f"runs_{state}_"):][:7] < frm:
            continue
        races = {}
        for u in json.load(gzip.open(f, "rt", encoding="utf-8")):
            races.setdefault(u.get("raceId"), []).append(u)
        for runs in races.values():
            c["races"] += 1
            rug = {id(u): num(u.get("rugNumber")) for u in runs}
            res = sorted((u for u in runs if (rug[id(u)] or 0) > 8), key=lambda u: rug[id(u)])
            out = [u for u in runs if u.get("scratched") is True and (rug[id(u)] or 9) <= 8]
            if not out:
                continue
            c["races with a scratching"] += 1
            gone_boxes[len(out)] += 1
            if not res:
                c["... and no reserve listed"] += 1
                continue
            c["... and a reserve listed"] += 1
            ran = [u for u in res if u.get("scratched") is not True and num(u.get("boxNumber"))]
            c["... a reserve ran"] += bool(ran)
            c["... every empty box filled or every reserve used"] += len(ran) >= min(len(out), len([u for u in res if u.get("scratched") is not True]))
            if len(out) == 1 and ran:
                first = next((u for u in res if u.get("scratched") is not True), None)
                order["the first reserve not scratched" if ran[0] is first else "another"] += 1
                order["in the scratched dog's box" if num(ran[0].get("boxNumber")) == (num(out[0].get("boxNumber")) or rug[id(out[0])])
                      else "in a different box"] += 1
    print(f"- {state}, from {frm}: " + "; ".join(f"{k} {v:,}" for k, v in c.items()))
    print(f"  - dogs scratched a race: {dict(sorted(gone_boxes.items()))}; one scratched and a reserve ran: {dict(order)}")


def who(d: Path, state: str, frm: str) -> None:
    """Which reserve gets the box when it is not the first in order, and races short a box with no scratching listed."""
    c, pick, short = Counter(), Counter(), Counter()
    bix = {}
    for f in sorted(d.glob(f"races_{state}_*.json.gz")):
        for r in json.load(gzip.open(f, "rt", encoding="utf-8")):
            bix[r.get("raceId")] = bool(r.get("isBixSix"))
    for f in sorted(d.glob(f"runs_{state}_*.json.gz")):
        if f.name[len(f"runs_{state}_"):][:7] < frm:
            continue
        races = {}
        for u in json.load(gzip.open(f, "rt", encoding="utf-8")):
            races.setdefault(u.get("raceId"), []).append(u)
        for rid, runs in races.items():
            rug = {id(u): num(u.get("rugNumber")) or 0 for u in runs}
            res = sorted((u for u in runs if rug[id(u)] > 8), key=lambda u: rug[id(u)])
            if not res:
                continue
            out = [u for u in runs if u.get("scratched") is True and rug[id(u)] <= 8]
            have = {rug[id(u)] for u in runs if 1 <= rug[id(u)] <= 8}
            ran = [u for u in res if u.get("scratched") is not True and num(u.get("boxNumber"))]
            k = ("bix six" if bix.get(rid) else "ordinary") + (", a scratching listed" if out else ", none listed")
            short[k + f", {8 - len(have)} numbers missing" + (", a reserve ran" if ran else ", no reserve ran")] += 1
            if len(out) == 1 and len(ran) == 1 and len(res) >= 2:
                live = [u for u in res if u.get("scratched") is not True]
                c["two or more reserves, one ran"] += 1
                pick["order: " + str([id(u) for u in res].index(id(ran[0])) + 1) + f" of {len(res)}"] += 1
                pick["the rest scratched" if len(live) == 1 else "another reserve still listed"] += 1
                for name, best in (("rating", max), ("startPrice", min), ("careerPrizeMoney", max)):
                    v = [num(u.get(name)) for u in live]
                    if len(live) > 1 and all(x is not None for x in v) and len(set(v)) > 1:
                        pick[f"best {name}: " + ("yes" if num(ran[0].get(name)) == best(v) else "no")] += 1
    print(f"- {state}: {dict(c)}; {dict(sorted(pick.items()))}")
    print(f"  - races with reserves: {dict(sorted(short.items()))}")


def now(client, state: str, day: str) -> None:
    import topaz_price_upcoming as P
    races = [r for r in (client.races(state, day, day) or []) if isinstance(r, dict)]
    races, _ = P.state_races(P._on_day(races, day), state)
    ids = list(dict.fromkeys(r.get("raceId") for r in races))
    with ThreadPoolExecutor(max_workers=6) as ex:
        runs = dict(zip(ids, ex.map(lambda i: client._get(f"race/{i}/runs") or [], ids)))
        form = dict(zip(ids, ex.map(lambda i: client._get(f"race/{i}/runs/form") or [], ids)))
    c, keys = Counter(), Counter()
    for i in ids:
        rr = [u for u in runs[i] if isinstance(u, dict)]
        ff = {u.get("dogId"): u for u in form[i] if isinstance(u, dict)}
        out = [u for u in rr if u.get("scratched") is True]
        res = [u for u in rr if u.get("boxNumber") in (None, "") and u.get("scratched") is not True]
        c["races"] += 1
        c["runs"] += len(rr)
        c["scratched"] += len(out)
        c["scratched, box kept on the row"] += sum(u.get("boxNumber") not in (None, "") for u in out)
        c["scratched, late flag"] += sum(bool(u.get("isLateScratching")) for u in out)
        c["no box, not scratched (reserves)"] += len(res)
        c["reserves with a price"] += sum((num(u.get("startPrice")) or 0) > 1 for u in res)
        c["reserves with a rug number"] += sum(num(u.get("rugNumber")) is not None for u in res)
        c["reserves with form"] += sum(u.get("dogId") in ff for u in res)
        c["rug over 8, in a box"] += sum((num(u.get("rugNumber")) or 0) > 8 and u.get("boxNumber") not in (None, "") for u in rr)
        full = {num(u.get("boxNumber")) for u in rr if u.get("scratched") is not True}
        c["races with an empty box after a scratching"] += any(u.get("boxNumber") not in (None, "") and num(u.get("boxNumber")) not in full for u in out)
        c["... and a reserve waiting"] += bool(res) and any(u.get("boxNumber") not in (None, "") and num(u.get("boxNumber")) not in full for u in out)
        for u in res:
            keys.update(k for k, v in u.items() if v not in (None, "", []))
        keys["_"] += len(res)
    print(f"- {state} {day}: " + "; ".join(f"{k} {v:,}" for k, v in c.items()))
    n = keys.pop("_", 0)
    if n:
        print(f"  - a reserve's row holds (share of {n}): " + ", ".join(f"{k} {v / n:.0%}" for k, v in keys.most_common()))


def main(d: str, label: str) -> int:
    from greyhound.topaz import TopazClient
    print(f"# {label}\n\n## 1. The cached months\n")
    states = os.environ.get("PROBE_STATES", "VIC,SA,WA").split(",")
    for st in states:
        history(Path(d), st, os.environ.get("PROBE_FROM", "2025-01"))
        who(Path(d), st, os.environ.get("PROBE_FROM", "2025-01"))
    print("\n## 2. As Topaz has it now\n")
    client = TopazClient(max_per_minute=60)
    t = pd.Timestamp.now(tz="Australia/Melbourne")
    print(f"at {t:%a %H:%M} Melbourne\n")
    for i in (0, 1):
        for st in states:
            now(client, st, (t + pd.Timedelta(days=i)).strftime("%Y-%m-%d"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "reserves"))
