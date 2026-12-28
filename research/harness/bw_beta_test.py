"""Test 39: a sheet made from Betwatch's beta feed (29 Dec 2026, founder: "Can we pull drivers and trainers from somewhere else").

    python research/harness/bw_beta_test.py BETFAIR_DIR BETWATCH_DIR LABEL      (as bw_thin.py, and BETWATCH_BETA_API_KEY)

Test 36 said a card made days ahead is good enough once it has the real drivers and trainers. The beta feed has them days ahead, in its own spelling, but not the
race's name, class or handicap the way the model learned them, and its history starts in the second half of 2026.

RULES, WRITTEN BEFORE ANY RESULT WAS SEEN
1. 18 race days (12 Saturdays, 6 others) from the first day the beta feed has, races it lists, form stopping three days before. The beta card: its drivers, trainers and
   distance, names as bw_beta.as_history spells them; the rest guessed by bw_thin.thin. A runner it does not name counts as having no driver.
2. Test 35's rule 2, unchanged: at TAB's first price at a 10% edge, its bets worth at least two thirds of the usual sheet's at BSP and at least +10%, and at least half its units.
   All six live states. Fewer than 10 days, or under 60 bets on the usual sheet, is no test: the answer is then no.
Counts and scores only.
"""
import os, sys
from datetime import date
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
import bw_beta, bw_thin as T
import pandas as pd

FIRST, CARD = date(2026, 8, 1), {}          # CARD: (day, track, race number, horse) -> (driver, trainer, distance), filled before any process starts
plain, pick = T.thin, T.days


def thin(rows, hist, real=()):
    if real != "beta":
        return plain(rows, hist, real)
    book = bw_beta.spelling(hist); got = [CARD.get((str(d)[:10], t, int(r), h), (None, None, None)) for d, t, r, h in zip(rows.bw_date, rows.bw_track, rows.race_number, rows.horse_name)]
    return plain(rows.assign(driver=[bw_beta.as_history(g[0], book["driver"]) for g in got], trainer=[bw_beta.as_history(g[1], book["trainer"]) for g in got], bw_distance=pd.to_numeric([g[2] for g in got], errors="coerce")), hist, ("driver", "trainer", "bw_distance"))


def days(all_days):
    from greyhound import betwatch as B
    from bw_data import runner_rows
    s = bw_beta.session(); st, have = {}, []
    for d in pick([x for x in all_days if x >= FIRST]):
        n = 0
        for x in (x for r in bw_beta.fetch_day(s, d, states=st) for x in runner_rows(B.compact(r))):
            CARD[(str(d), x["bw_track"], x["race_number"], x["horse_name"])] = (x["driver"], x["trainer"], x["bw_distance"]); n += 1
        have += [d] if n else []
    print(f"the beta feed has {len(have)} of the days picked, {len(CARD):,} runners" + (f"; from {have[0]} to {have[-1]}" if have else ""), flush=True)
    if len(have) < 10:
        sys.exit("fewer than 10 days: no test, so the answer is no")
    return have


if __name__ == "__main__":
    T.thin, T.days, T.LIVE, T.KEEP = thin, days, ("VIC", "NSW", "QLD", "TAS", "SA", "WA"), {"beta card": "beta", "thin + driver, trainer": T.WHO}
    T.main(*sys.argv[1:4])
