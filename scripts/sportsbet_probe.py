#!/usr/bin/env python3
"""Timing probes at Sportsbet's open (24 Dec 2026). One Market Open order a race, on the top-rated horse on the sheet,
with a minimum price no market reaches (PROBE_MIN), so it can never place a bet. It fires when Sportsbet opens the race
and BetMatic's own record gives the time it fired and the price the bot read. That measures the one thing the follow-TAB
plan depends on: how long after TAB's open Sportsbet opens (the founder sees 10 to 15 minutes; Betwatch's stamps say the
same minute). No money on any horse, so it does not break "other bookies only on horses TAB's open filled".

    python3.13 scripts/sportsbet_probe.py data/state_bets/2026-12-26-quirindi-betmatic-preopen.csv [...]

Writes PREFIX-sportsbet-probe.csv. Send: fk-betmatic, unit 1, bookie Sportsbet, tag sbp (labels end -sbp, apart from the
$1 follow orders' -sb).
"""
import csv, sys

PROBE_MIN = "500"
for fn in sys.argv[1:]:
    rows = list(csv.DictReader(open(fn)))
    top = {}
    for r in rows:
        if r["race"] not in top or float(r["our_price"]) < float(top[r["race"]]["our_price"]):
            top[r["race"]] = r
    out = fn.replace("-betmatic-preopen.csv", "-sportsbet-probe.csv")
    assert out != fn, fn
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader()
        for rc in sorted(top, key=int):
            r = dict(top[rc]); r.update(min_odds=PROBE_MIN, max_odds="", stake_units="1", stake_dollars="1", order="1 of 1",
                                        total_if_all_fire="0u", note="sportsbet timing probe: cannot place")
            w.writerow(r)
    print(f"{out}: {len(top)} probes")
