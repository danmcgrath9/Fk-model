"""Which band-sheet orders TAB's first price has fired so far today, in one pass (18 Dec 2026, founder, on a morning he
could not load TAB: "on the races that have fixed odds what would of ran").

The morning watch (topaz_morning.py) answers this only when it seals its ledger at the end of the watch, around 8am;
this answers it now, by the watch's own rules: a race counts once TAB has priced its whole field (full_fields), each
dog's order is the band its first price falls in (topaz_sheet.fired), and placed is False when TAB opened the market
before the sheet was made (sheet_detect). The rows hold Betwatch's data, so they are SEALED to the card key; the log
prints counts only. Beside them, every approved state's prices at that minute (prices_now), sealed too."""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topaz_morning as M   # noqa: E402  (sets the repository root on sys.path too)


STATES = ("VIC", "SA", "WA", "TAS")          # the states GRV approved


def prices_now(day: str) -> list:
    """Every approved state's races today with each dog's prices now: what a bet of this morning's would get at this
    minute, and which dogs of a race our card does not have (reserves, scratchings)."""
    out = []
    for r in (M.B.compact(x) for x in M.B.fetch_day(M.B._session(), day, locations=STATES)):
        out.append({"track": r["track"], "state": r["location"], "race": r["number"], "start": r["start"], "status": r["status"],
                    "results": r["results"],
                    "dogs": [{"n": d["number"], "box": d["barrier"], "dog": d["name"], "res": d["emergency"], "out": d["scratched"],
                              "tab_open": M.B.first_price(d),
                              **{k: (d["books"].get(k) or {}).get("last") for k in ("Tab", "Sportsbet", "Ladbrokes", "Bet365")}}
                             for d in r["runners"]]})
    return out


def main() -> int:
    day = os.environ.get("MORNING_DAY", "").strip() or datetime.now(M.MEL).strftime("%Y-%m-%d")
    now = datetime.now(M.MEL)
    rows, paper, races, full = [], [], [], set()
    for state in STATES:                                 # each state's own sheet against its own races
        cards = os.path.join(os.environ.get("SHEETS_DIR", ""), state)
        sheet = M.topaz_sheet.load_sheet(cards, day)
        if sheet.empty:                                  # the races and their prices are still sealed
            print(f"{state}: no band sheet for {day}")
        here = [M.B.compact(r) for r in M.B.fetch_day(M.B._session(), day, locations=(state,))]
        there = M.full_fields(here)
        facts = M.T.open_field(here)
        races, full = races + here, full | set(there)
        if len(facts) and there and len(sheet):
            sf = facts[facts.bw_race.isin(there)]
            small = M.topaz_sheet.load_sheet(cards, day, M.topaz_sheet.SMALL)
            rows += [{**b, "state": state} for b in M.sheet_detect(M.topaz_sheet.fired(sheet, sf), here, now, day)]
            paper += [{**b, "state": state} for b in M.sheet_detect(M.topaz_sheet.fired(small, sf, M.topaz_sheet.SMALL), here, now, day)]
    print(f"{day} at {now:%H:%M} Melbourne: {M.health_line(M.feed_health(races))}; {len(full)} fields full; "
          f"{len(rows)} band-sheet orders fired at TAB's first price, {sum(bool(r.get('placed')) for r in rows)} "
          f"after the sheet was made; the small sheet: {len(paper)} dogs")
    from greyhound import sealed
    lines, sha = sealed.seal(json.dumps({"day": day, "at": now.isoformat(), "rows": rows, "small": paper, "races": prices_now(day)}, default=str).encode())
    print(f"sealed, sha256 {sha}")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
