"""What it has taken to win or place in a feature race, on Form King's ratings: for each named race window (track, distance,
month-day range) and each year, the richest race of that distance on that track, and the ratings of its first three.
Ratings only, no names and no prices. DB only, no credits.

    python scripts/race_standard.py
"""
from __future__ import annotations

import os
import sys
from collections import defaultdict
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fk import fields as F  # noqa: E402

RACES = [("Sangster Stakes and Goodwood", "morphettville", 1200, "04-18", "05-20"),
         ("Irwin Stakes", "morphettville", 1100, "04-01", "05-10"),
         ("William Reid Stakes", "moonee valley", 1200, "03-10", "04-02"),
         ("Kingsford Smith Cup", "eagle farm", 1300, "05-15", "06-06"),
         ("Stradbroke Handicap", "eagle farm", 1400, "06-05", "06-17"),
         ("Tattersall's Tiara", "eagle farm", 1400, "06-18", "07-03")]
num = lambda v: float(v) if isinstance(v, (int, float)) and v else None
with psycopg.connect(os.environ["DATABASE_URL"].strip()) as c:
    for name, track, dist, lo, hi in RACES:
        print(f"\n{name} ({track.title()} {dist}m)")
        for year in range(2024, 2027):
            races = defaultdict(dict)
            for hid, d, raw in c.execute("select horse_id, event_date::date, raw from fk.past_events where event_date >= %s and event_date < %s::date + 1",
                                         (f"{year}-{lo}", f"{year}-{hi}")):
                if raw.get("trial"): continue
                r = F.run_ratings(raw)
                if not r["track"] or not r["track"].lower().startswith(track) or r["track"].lower() != track or r["distance"] != dist: continue
                prize = num(raw.get("totalPrizemoney")) or num(raw.get("totalPrizeMoney")) or 0
                races[(str(d), prize, r["runners"])][hid] = (r["finish"], r["wfaRat"] or r["wfa"], r["atWeights"], r["raceRating"])
            if not races:
                print(f"  {year}: no run held"); continue
            keep = [kv for kv in races.items() if kv[0][1] >= 400000] or [max(races.items(), key=lambda kv: (kv[0][1], len(kv[1])))]
            for (d, prize, n), runs in sorted(keep):
                top = sorted((v for v in runs.values() if v[0] and v[0] <= 4), key=lambda v: v[0])
                f = lambda x: "-" if x is None else f"{x:.1f}"
                print(f"  {d} prize ${prize:,.0f}, {n} ran, {len(runs)} held: " + "; ".join(f"{v[0]}: WFA {f(v[1])} at weights {f(v[2])}" for v in top)
                      + (f"; race rating {f(top[0][3])}" if top else ""))
