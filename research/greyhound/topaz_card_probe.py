"""Is there a card at all? (counts and track names only; no GRV values)

    python research/greyhound/topaz_card_probe.py DIR LABEL     PROBE_DAY=YYYY-MM-DD (default tomorrow, Melbourne)

Asks Topaz for a day's races three ways and counts what comes back, by meeting date and owning authority:
/race/upcoming from the day's start (what the VIC price run asks), /race/upcoming with no 'from', and /race by
authority for each approved state. Written for 21 Dec 2026, when the VIC card for the 22nd came back empty at 10:42pm
while the SA card for the same day had 22 races by authority.
"""
from __future__ import annotations

import collections
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import topaz_price_upcoming as P  # noqa: E402
from greyhound.topaz import TopazClient  # noqa: E402


def _summary(name: str, races) -> None:
    races = [r for r in (races or []) if isinstance(r, dict)]
    by = collections.Counter((str(P.pick(r, P.RACE_ALIASES["meetingDate"]) or "")[:10],
                              str(r.get("owningAuthorityCode") or "?").strip().upper()) for r in races)
    print(f"{name}: {len(races)} races")
    for (d, a), n in sorted(by.items()):
        print(f"    {d or 'no date'} {a}: {n}")


def _tracks(races, day: str, state: str) -> None:
    tr = collections.Counter(str(r.get("trackName") or r.get("track") or "?") for r in (races or [])
                             if isinstance(r, dict)
                             and str(P.pick(r, P.RACE_ALIASES["meetingDate"]) or "")[:10] == day)
    if tr:
        print(f"    {state} tracks on {day}: " + ", ".join(f"{t} ({n})" for t, n in sorted(tr.items())))


def main(d, label):
    day = os.environ.get("PROBE_DAY", "").strip() or (pd.Timestamp.now(tz="Australia/Melbourne")
                                                      + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    print(f"# {label}: is there a card for {day}?\n")
    client = TopazClient(max_per_minute=60)
    up = client._get("race/upcoming", params={"from": f"{day} 00:00"})
    _summary(f"/race/upcoming from {day} 00:00", up)
    _summary("/race/upcoming with no 'from'", client._get("race/upcoming"))
    nxt = (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    prv = (pd.Timestamp(day) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    seen = False
    for frm, to in ((day, day), (prv, day), (day, nxt), (nxt, nxt), (f"{day}T00:00:00", f"{day}T23:59:59")):
        rs = [r for r in (client.races("VIC", frm, to) or []) if isinstance(r, dict)]
        starts = sorted(str(r.get("raceStart") or r.get("startTime") or "") for r in rs)
        tracks = collections.Counter(str(r.get("trackName") or r.get("trackCode") or "?") for r in rs)
        print(f"/race VIC from {frm} to {to}: {len(rs)} races; starts {starts[0] if starts else '-'} to "
              f"{starts[-1] if starts else '-'}; " + ", ".join(f"{t} ({n})" for t, n in sorted(tracks.items())))
        if rs and not seen:
            print("    race fields: " + ", ".join(sorted(rs[0].keys())))
            seen = True
    for st in ("VIC", "SA", "WA", "TAS"):
        rs = client.races(st, day, nxt)
        _summary(f"/race by authority {st}, {day} to {nxt}", rs)
        _tracks(rs, day, st)
        _tracks(rs, nxt, st)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "card probe"))
