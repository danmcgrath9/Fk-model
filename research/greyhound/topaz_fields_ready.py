"""When is each day's card final? (22 Dec 2026, founder: "do it earliest that you can comfortably say all fields are out")

The band sheet goes to BetMatic the night before, and since 20 Nov a tenth of its bets were lost to markets TAB opened
before it existed (Shepparton the evening before, Sandown and The Meadows on the Wednesday). It can go earlier only once
every race of the day has its field drawn and that field stays put. This looks at the days ahead and says, meeting by
meeting: races, races with a drawn field (4 or more dogs in a box), dogs in a box, reserves, dogs scratched, races where
GRV has priced every dog, and what has changed since the last look (kept in FIELDS_DIR, the Actions cache): races added
or gone, races whose boxes or dogs changed, and dogs scratched since.

    python research/greyhound/topaz_fields_ready.py DIR LABEL      FIELDS_DAYS=8 FIELDS_DIR=... (TOPAZ_API_KEY)

Counts and track names only: no dog, price or rating is printed.
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

DRAWN = 4                          # dogs in a box for a race to count as drawn (the card's own floor)


def field(runs: list) -> dict:
    """One race as it stands: {box: dog} for dogs in a box and running, how many reserves, scratched dogs, and whether
    GRV has a price for every dog running."""
    box, reserves, out, priced = {}, 0, set(), True
    for u in runs:
        if not isinstance(u, dict) or u.get("dogId") is None:
            continue
        if u.get("scratched") is True:
            out.add(str(u["dogId"]))
        elif u.get("boxNumber") in (None, ""):
            reserves += 1
        else:
            box[str(u["boxNumber"])] = str(u["dogId"])
            p = pd.to_numeric(u.get("startPrice"), errors="coerce")
            priced &= bool(pd.notna(p) and p > 1)
    return {"box": box, "reserves": reserves, "out": sorted(out), "priced": priced and bool(box)}


def changed(old: dict, new: dict) -> tuple:
    """(races whose dogs or boxes differ other than by a scratching, dogs scratched since) between two looks at a
    meeting, {race number: field}."""
    moved, gone = 0, 0
    for n in set(old) & set(new):
        since = set(new[n]["out"]) - set(old[n]["out"])
        gone += len(since)
        before = {b: d for b, d in old[n]["box"].items() if d not in new[n]["out"]}
        now = new[n]["box"]
        if any(now.get(b) != d for b, d in before.items()) or (set(now) - set(before) and not since):
            moved += 1
    return moved, gone


def look(client, days: list, workers: int = 8) -> dict:
    """{day: {track: {race number: field}}} for Victoria."""
    import topaz_price_upcoming as P
    out = {d: {} for d in days}
    for d in days:
        races = [r for r in (client.races("VIC", d, d) or []) if isinstance(r, dict)]
        races, _ = P.state_races(P._on_day(races, d), "VIC")
        with ThreadPoolExecutor(max_workers=workers) as ex:
            got = list(ex.map(lambda r: client._get(f"race/{r.get('raceId')}/runs") or [], races))
        for r, runs in zip(races, got):
            runs = [u for u in runs if isinstance(u, dict)]
            name = next((str(u.get("trackName") or u.get("track")) for u in runs if u.get("trackName") or u.get("track")),
                        f"meeting {r.get('meetingId')}")
            f = field(runs)
            m = out[d].setdefault(name, {})
            n = str(P.pick(r, P.RACE_ALIASES["raceNumber"]))
            if n not in m or len(f["box"]) > len(m[n]["box"]):          # a race listed twice counts once
                m[n] = f
    return out


def main(d, label):
    from greyhound.topaz import TopazClient
    n = int(os.environ.get("FIELDS_DAYS", "8") or 8)
    now = pd.Timestamp.now(tz="Australia/Melbourne")
    days = [(now + pd.Timedelta(days=i)).strftime("%Y-%m-%d") for i in range(1, n + 1)]
    print(f"# {label}: fields drawn, as at {now:%a %d %b %H:%M} Melbourne\n")
    got = look(TopazClient(max_per_minute=45), days)
    store = Path(os.environ.get("FIELDS_DIR", "greyhound/cache/fields")) / "fields.json"
    kept = json.loads(store.read_text()) if store.exists() else {"at": "", "days": {}}
    print("| day | meeting | races | drawn | dogs in a box | reserves | scratched | every dog priced by GRV | since the "
          f"last look ({kept['at'] or 'none'}): races changed / dogs scratched / races added |\n|" + "---|" * 9)
    for day in days:
        if not got[day]:
            print(f"| {pd.Timestamp(day):%a %d %b} | none listed | | | | | | | |")
        for track, m in sorted(got[day].items()):
            old = (kept["days"].get(day) or {}).get(track)
            if old is None:
                since = "new"
            else:
                a, b = changed(old, m)
                since = f"{a} / {b} / {len(set(m) - set(old))}"
            print(f"| {pd.Timestamp(day):%a %d %b} | {track} | {len(m)} | {sum(len(f['box']) >= DRAWN for f in m.values())} | "
                  f"{sum(len(f['box']) for f in m.values())} | {sum(f['reserves'] for f in m.values())} | "
                  f"{sum(len(f['out']) for f in m.values())} | {sum(f['priced'] for f in m.values())} | {since} |")
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps({"at": f"{now:%a %d %b %H:%M}", "days": got}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "fields"))
