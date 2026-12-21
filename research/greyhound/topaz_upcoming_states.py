"""Which states /race/upcoming now answers with (21 Dec 2026). GRV approved our Topaz access for SA, Tasmania and WA
that morning, and /race/upcoming takes no state, so the nightly pricer (topaz_price_upcoming.fetch_day) now keeps a
race on its owningAuthorityCode. This checks the codes the feed carries, before the night's card relies on them.

    python research/greyhound/topaz_upcoming_states.py DIR LABEL     (TOPAZ_API_KEY; UPCOMING_DAY, default today)

Counts only: races by owningAuthorityCode and by meeting date, and what the pricer's filter keeps for each state.
"""
import collections
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_price_upcoming as P  # noqa: E402
from greyhound.preview import SYDNEY  # noqa: E402
from greyhound.topaz import TopazClient  # noqa: E402


def main(d, label):
    day = os.environ.get("UPCOMING_DAY", "").strip() or pd.Timestamp.now(tz=SYDNEY).strftime("%Y-%m-%d")
    client = TopazClient(max_per_minute=60)
    races = [r for r in (client._get("race/upcoming", params={"from": f"{day} 00:00"}) or []) if isinstance(r, dict)]
    print(f"# {label}: /race/upcoming from {day}\n\n{len(races)} races in the answer\n")
    codes = collections.Counter(str(r.get("owningAuthorityCode")) for r in races)
    by = collections.Counter((str(r.get("owningAuthorityCode")), str(r.get("raceStart") or r.get("startTime") or "")[:10])
                             for r in races)
    print("| owningAuthorityCode | races |\n|---|---|")
    for k, n in sorted(codes.items()):
        print(f"| {k} | {n} |")
    print("\n| code | raceStart date | races |\n|---|---|---|")
    for (k, dd), n in sorted(by.items()):
        print(f"| {k} | {dd} | {n} |")
    print("\nThe pricer's filter (state_races), on the day's races:\n")
    today = [r for r in races if str(P.pick(r, P.RACE_ALIASES["meetingDate"]) or day)[:10] == day]
    for st in ("VIC", "SA", "WA", "TAS", "NSW", "QLD", "NT"):
        keep, other = P.state_races(today, st)
        print(f"- {st}: {len(keep)} kept, {other} left off")
    # the other doors to a state's card: /race/upcoming with the authority, and /race by authority and date
    nxt = (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    print("\n| state | /race/upcoming with owningauthoritycode | /race today | /race tomorrow | runs in its first race "
          "today (/runs, /runs/form) |\n|---|---|---|---|---|")
    for st in ("SA", "WA", "TAS", "VIC"):
        cells = []
        try:
            u = client._get("race/upcoming", params={"from": f"{day} 00:00", "owningauthoritycode": st}) or []
            cells.append(f"{len(u)} ({', '.join(sorted({str(r.get('owningAuthorityCode')) for r in u}))})")
        except Exception as e:                      # the kind only
            cells.append(f"refused ({type(e).__name__})")
        first = None
        for dd in (day, nxt):
            try:
                rr = client.races(st, dd, dd)
                cells.append(f"{len(rr)} ({', '.join(sorted({str(r.get('owningAuthorityCode')) for r in rr}))})")
                if dd == day and rr:
                    first = rr[0].get("raceId")
            except Exception as e:
                cells.append(f"refused ({type(e).__name__})")
        if first is not None:
            try:
                a = client._get(f"race/{first}/runs") or []
                b = client._get(f"race/{first}/runs/form") or []
                cells.append(f"{len(a)}, {len(b)}")
            except Exception as e:
                cells.append(f"refused ({type(e).__name__})")
        else:
            cells.append("no race")
        print(f"| {st} | " + " | ".join(cells) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz upcoming states"))
