"""Which band-sheet orders TAB's first price has fired so far today, in one pass (18 Dec 2026, founder, on a morning he
could not load TAB: "on the races that have fixed odds what would of ran").

The morning watch (topaz_morning.py) answers this only when it seals its ledger at the end of the watch, around 8am;
this answers it now, by the watch's own rules: a race counts once TAB has priced its whole field (full_fields), each
dog's order is the band its first price falls in (topaz_sheet.fired), and placed is False when TAB opened the market
before the sheet was made (sheet_detect). The rows hold Betwatch's data, so they are SEALED to the card key; the log
prints counts only."""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topaz_morning as M   # noqa: E402  (sets the repository root on sys.path too)


def main() -> int:
    day = os.environ.get("MORNING_DAY", "").strip() or datetime.now(M.MEL).strftime("%Y-%m-%d")
    sheet = M.topaz_sheet.load_sheet(os.environ.get("CARDS_DIR", ""), day)
    if sheet.empty:
        print(f"No band sheet for {day} in CARDS_DIR")
        return 1
    races = [M.B.compact(r) for r in M.B.fetch_day(M.B._session(), day)]
    now = datetime.now(M.MEL)
    full = M.full_fields(races)
    facts = M.T.open_field(races)
    rows = []
    if len(facts) and full:
        sf = facts[facts.bw_race.isin(full)]
        rows = M.sheet_detect(M.topaz_sheet.fired(sheet, sf), races, now, day)
    print(f"{day} at {now:%H:%M} Melbourne: {M.health_line(M.feed_health(races))}; {len(full)} fields full; "
          f"{len(rows)} band-sheet orders fired at TAB's first price, {sum(bool(r.get('placed')) for r in rows)} "
          "after the sheet was made")
    from greyhound import sealed
    lines, sha = sealed.seal(json.dumps({"day": day, "at": now.isoformat(), "rows": rows}, default=str).encode())
    print(f"sealed, sha256 {sha}")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
