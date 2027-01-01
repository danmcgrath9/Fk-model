"""When is each day's card final? (22 Dec 2026, founder: "do it earliest that you can comfortably say all fields are out")

The band sheet goes to BetMatic the night before, and since 20 Nov a tenth of its bets were lost to markets TAB opened
before it existed (Shepparton the evening before, Sandown and The Meadows on the Wednesday). It can go earlier only once
every race of the day has its field drawn and that field stays put. This looks at the days ahead and says, meeting by
meeting: races, races with a drawn field (4 or more dogs in a box), dogs in a box, reserves, dogs scratched, races where
GRV has priced every dog, and what has changed since the last look (kept in FIELDS_DIR, the Actions cache): races added
or gone, races whose boxes or dogs changed, and dogs scratched since.

    python research/greyhound/topaz_fields_ready.py DIR LABEL      FIELDS_DAYS=8 FIELDS_DIR=... (TOPAZ_API_KEY)

WAITING FOR ONE MEETING (23 Dec 2026, founder: "Keep checking every 5 minutes"): with WAIT_DAY and WAIT_TRACK set it looks
at that meeting alone every WAIT_EVERY minutes, and at whether TAB has opened it (Betwatch, BETWATCH_API_KEY), and ends
when GRV has priced and tipped every race (our model reads the tips), when TAB has opened every race first, or after WAIT_MINUTES.

Counts and track names only: no dog, price or rating is printed.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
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


def same_track(a: str, b: str) -> bool:
    """'The Meadows', 'Meadows (MEP)' and 'THE MEADOWS' are one track."""
    n = [re.sub(r"[^a-z]", "", re.sub(r"\([^)]*\)", "", re.sub(r"^\s*the\s+", "", str(x).lower()))) for x in (a, b)]
    return bool(n[0]) and n[0] == n[1]


def meeting(client, day: str, track: str, ids: list, workers: int = 8) -> tuple:
    """({race number: field} for one meeting, its race ids: the first look finds them, later ones ask for them alone)."""
    import topaz_price_upcoming as P
    races = [r for r in (client.races("VIC", day, day) or []) if isinstance(r, dict)]
    races, _ = P.state_races(P._on_day(races, day), "VIC")
    races = [r for r in races if not ids or r.get("raceId") in ids]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        got = list(ex.map(lambda r: client._get(f"race/{r.get('raceId')}/runs") or [], races))
    out, mine = {}, []
    for r, runs in zip(races, got):
        runs = [u for u in runs if isinstance(u, dict)]
        if not any(same_track(u.get("trackName") or u.get("track") or "", track) for u in runs):
            continue
        mine.append(r.get("raceId"))
        f, n = field(runs), str(P.pick(r, P.RACE_ALIASES["raceNumber"]))
        f["tips"] = r.get("tip1") not in (None, "", 0, "0")
        if n not in out or len(f["box"]) > len(out[n]["box"]):
            out[n] = f
    return out, mine


def tab_open(day: str, track: str) -> tuple:
    """(races of the meeting with a TAB price, races Betwatch lists for it)."""
    from greyhound import betwatch as B
    races = [B.compact(r) for r in B.fetch_day(B._session(), day)]
    races = [r for r in races if same_track(r["track"], track)]
    return sum(any(B.first_price(u) for u in r["runners"]) for r in races), len(races)


def wait(look_once, tab_once, minutes: float, every: float, say=print, clock=time.monotonic, sleep=time.sleep) -> str:
    """Look until the meeting is ready: "ready" (every race drawn, priced and tipped by GRV), "tab" (TAB opened every race first)
    or "time". look_once() -> {race number: field}; tab_once() -> (opened, listed). One failed look is said, not fatal."""
    t0 = clock()
    while True:
        began, m, tab = clock(), None, None
        try:
            m = look_once()
        except Exception as e:                                       # noqa: BLE001  (the next look is minutes away)
            say(f"- GRV could not be read ({type(e).__name__})")
        try:
            tab = tab_once()
        except Exception as e:                                       # noqa: BLE001
            say(f"- TAB could not be read ({type(e).__name__})")
        at = pd.Timestamp.now(tz="Australia/Melbourne")
        ready = sum(f["priced"] and f.get("tips", True) and len(f["box"]) >= DRAWN for f in m.values()) if m else 0
        say(f"- {at:%H:%M}: GRV has priced and tipped {ready if m is not None else '?'} of {len(m) if m is not None else '?'} races; TAB has "
            f"opened {tab[0] if tab else '?'} of {tab[1] if tab else '?'}", flush=True)
        if m and ready == len(m):
            return "ready"
        if tab and tab[1] and tab[0] == tab[1]:
            return "tab"
        if clock() - t0 + every * 60 > minutes * 60:
            return "time"
        sleep(max(0.0, every * 60 - (clock() - began)))


def wait_main(day: str, track: str) -> int:
    from greyhound.topaz import TopazClient
    client, ids = TopazClient(max_per_minute=45), []

    def look_once():
        m, mine = meeting(client, day, track, ids)
        ids[:] = mine or ids
        return m
    print(f"# Waiting for {track} on {day}\n")
    end = wait(look_once, lambda: tab_open(day, track), float(os.environ.get("WAIT_MINUTES") or 300),
               float(os.environ.get("WAIT_EVERY") or 5))
    print({"ready": "\nREADY: every race is drawn, priced and tipped by GRV", "tab": "\nTAB OPENED FIRST: every race is open",
           "time": "\nNOT READY: the time ran out"}[end])
    return 0


GRV_SAYS = ("startPrice", "rating", "comment", "isBestBet", "weightInKg", "totalFormCount", "careerPrizeMoney")


def said(races: list, runs: dict) -> dict:
    """What GRV has filled in for a meeting so far: per field, the share of dogs in a box that have it, and the races with
    a first tip and with the analyst's comment. runs = {race id: the race's runs, /runs with /runs/form merged in}."""
    dogs = [u for r in races for u in runs.get(r.get("raceId"), []) if u.get("boxNumber") not in (None, "")
            and u.get("scratched") is not True]
    has = lambda v: v not in (None, "", 0, "0")                                                      # noqa: E731
    out = {k: sum(has(u.get(k)) for u in dogs) for k in GRV_SAYS}
    return {"races": len(races), "dogs": len(dogs), **out, "tip1": sum(has(r.get("tip1")) for r in races),
            "analystComment": sum(has(r.get("analystComment")) for r in races)}


def class_read(races: list, runs: dict) -> tuple:
    """How many races' raceType the model's race_class reads, can't read, or finds empty, and the texts it can't read
    (GRV's words, so sealed and never printed). The model takes a race it can't read as having no class."""
    from topaz_round3 import race_class
    text = {}
    for r in races:
        said_by = [str(u.get("raceType")).strip() for u in runs[r.get("raceId")] if u.get("raceType") not in (None, "")]
        text[r.get("raceId")] = said_by[0] if said_by else ""
    t = pd.Series(text, dtype=object)
    got = race_class(t).notna() if len(t) else pd.Series(dtype=bool)
    return int(got.sum()), int((~got & t.ne("")).sum()), int((~got & t.eq("")).sum()), sorted(t[~got & t.ne("")])


def inputs_main(days: list) -> int:
    """FIELDS_INPUTS=day,day: how much of what our model reads has GRV published, meeting by meeting. Counts only.
    FIELDS_STATE picks the state, one GRV approved (VIC when blank)."""
    import topaz_price_upcoming as P
    from greyhound.topaz import TopazClient
    state = (os.environ.get("FIELDS_STATE", "") or "VIC").strip().upper()
    if state not in ("VIC", "SA", "WA", "TAS"):
        print(f"not an approved state: {state}")
        return 1
    client = TopazClient(max_per_minute=45)
    cols, unread = ["races", "dogs", *GRV_SAYS, "tip1", "analystComment"], {}
    print("| day | meeting | " + " | ".join(cols) + " | class read / not read / no race type |\n|" + "---|" * (len(cols) + 3))
    for day in days:
        races = [r for r in (client.races(state, day, day) or []) if isinstance(r, dict)]
        races, _ = P.state_races(P._on_day(races, day), state)
        with ThreadPoolExecutor(max_workers=8) as ex:
            a = list(ex.map(lambda r: client._get(f"race/{r.get('raceId')}/runs") or [], races))
            b = list(ex.map(lambda r: client._get(f"race/{r.get('raceId')}/runs/form") or [], races))
        meet, runs = {}, {}
        for r, x, y in zip(races, a, b):
            form = {u.get("dogId"): u for u in y if isinstance(u, dict)}
            x = [u for u in (x or y) if isinstance(u, dict)]
            runs[r.get("raceId")] = [{**form.get(u.get("dogId"), {}), **{k: v for k, v in u.items() if v not in (None, "")}} for u in x]
            name = next((str(u.get("trackName") or u.get("track")) for u in x if u.get("trackName") or u.get("track")), "?")
            meet.setdefault(name, []).append(r)
        if state == "VIC":                               # the card is priced from whichever of the two lists is fuller
            up = {r.get("raceId"): r for r in (client._get("race/upcoming", params={"from": f"{day} 00:00"}) or []) if isinstance(r, dict)}
            has = lambda r, k: r.get(k) not in (None, "", 0, "0")                                        # noqa: E731
            both = [(r, up[r.get("raceId")]) for r in races if r.get("raceId") in up]
            print(f"<!-- {day}: {len(both)} races on /race/upcoming too; " + ", ".join(
                f"{k} here only {sum(has(a, k) and not has(b, k) for a, b in both)}, there only {sum(has(b, k) and not has(a, k) for a, b in both)}"
                for k in ("tip1", "tip2", "tip3", "tip4", "analystComment")) + " -->")
        for name, rs in sorted(meet.items()):
            t = said(rs, runs)
            yes, no, none, words = class_read(rs, runs)
            if words:
                unread[f"{day} {name}"] = words
            print(f"| {day} | {name} | " + " | ".join(str(t[c]) for c in cols) + f" | {yes} / {no} / {none} |")
    if unread:
        from greyhound.sealed import seal
        print("\nthe race types not read, sealed (GRV's words are personal use and this log is public):")
        print("\n".join(seal(json.dumps(unread).encode())[0]))
    return 0


def main(d, label):
    if os.environ.get("FIELDS_INPUTS", "").strip():
        return inputs_main([x.strip() for x in os.environ["FIELDS_INPUTS"].split(",") if x.strip()])
    if os.environ.get("WAIT_DAY", "").strip():
        return wait_main(os.environ["WAIT_DAY"].strip(), os.environ.get("WAIT_TRACK", "").strip() or "The Meadows")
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
