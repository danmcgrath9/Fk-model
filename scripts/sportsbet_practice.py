#!/usr/bin/env python3
"""$1 practice orders at Sportsbet's open (founder, 24 Dec 2026: "let's do $1 practices on those starting next open").

For each meeting sheet of record (PREFIX-betmatic-preopen.csv, already cut to the top 3 rated a race), writes
PREFIX-sportsbet-practice.csv: ONE order a horse, 1 unit, at that horse's lowest minimum (its first order's), so the
practice asks exactly "would this have been a bet at Sportsbet's first price". Sent at $1 a unit to the Sportsbet session
(fk-betmatic: unit 1, bookie Sportsbet), labels end -sb. It measures whether BetMatic fires at Sportsbet's open, how fast,
whether Sportsbet accepts, and whether a second session slows the TAB one. Real stakes at Sportsbet need his word.

    python3.13 scripts/sportsbet_practice.py data/state_bets/2026-12-26-quirindi-betmatic-preopen.csv [...]
"""
import csv, sys

for fn in sys.argv[1:]:
    rows = list(csv.DictReader(open(fn)))
    best = {}
    for r in rows:
        k = (r["race"], r["number"])
        if k not in best or float(r["min_odds"]) < float(best[k]["min_odds"]):
            best[k] = r
    out = fn.replace("-betmatic-preopen.csv", "-sportsbet-practice.csv")
    assert out != fn, fn
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader()
        for k in sorted(best, key=lambda k: (int(k[0]), int(k[1]))):
            r = dict(best[k]); r.update(stake_units="1", stake_dollars="1", order="1 of 1", total_if_all_fire="1u", note="sportsbet $1 practice")
            w.writerow(r)
    print(f"{out}: {len(best)} orders, ${len(best)} if every one fired")
