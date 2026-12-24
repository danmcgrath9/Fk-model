#!/usr/bin/env python3
"""$1 practice orders at Sportsbet, FOLLOWING TAB (founder, 24 Dec 2026: "let's do $1 practices on those starting next
open", then "I thought we only do horses that are taken at open?").

The rule on record (21 Dec 2026, t_books_tab_missed.py): another bookmaker is bet only on a horse TAB's open filled
(+27% on stake); its own open on a horse TAB missed roughly breaks even (+3% / -4%). So a practice order goes ONLY on a
horse that was a bet at TAB's opening price, never on every rated horse. The first cut of this script wrote an order for
every top-3 horse and was pulled the same hour, unsent.

After a meeting (or race) opens at TAB, name the horses that were opening bets as RACE-NUMBER:

    python3.13 scripts/sportsbet_practice.py data/state_bets/2026-12-26-quirindi-betmatic-preopen.csv 1-5 3-2 6-11

Writes PREFIX-sportsbet-practice.csv: one order a horse, 1 unit, at that horse's lowest minimum (its first order's).
Sent at $1 a unit to the Sportsbet session (fk-betmatic: unit 1, bookie Sportsbet; when=open if Sportsbet has not priced
the race yet, when=now if it has), labels end -sb. It measures whether BetMatic fires at Sportsbet's open, how fast,
whether Sportsbet accepts, and whether a second session slows the TAB one. Real stakes at Sportsbet need his word.
"""
import csv, os, sys

fn, picks = sys.argv[1], {tuple(x.split("-")) for x in sys.argv[2:]}
if not picks:
    sys.exit("name the horses TAB's open filled as RACE-NUMBER (e.g. 1-5 3-2); no horses, no practice orders")
rows = list(csv.DictReader(open(fn)))
best = {}
for r in rows:
    k = (r["race"], r["number"])
    if k in picks and (k not in best or float(r["min_odds"]) < float(best[k]["min_odds"])):
        best[k] = r
missing = sorted(picks - set(best))
if missing:
    sys.exit(f"not on the sheet: {missing}")
out = fn.replace("-betmatic-preopen.csv", "-sportsbet-practice.csv")
assert out != fn, fn
old = list(csv.DictReader(open(out))) if os.path.exists(out) else []
have = {(r["race"], r["number"]) for r in old}
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader()
    w.writerows(old)                      # a race that opened earlier keeps its rows (and its labels)
    for k in sorted(set(best) - have, key=lambda k: (int(k[0]), int(k[1]))):
        r = dict(best[k]); r.update(stake_units="1", stake_dollars="1", order="1 of 1", total_if_all_fire="1u", note="sportsbet $1 practice, TAB opening bet")
        w.writerow(r)
print(f"{out}: {len(old) + len(set(best) - have)} orders ({len(set(best) - have)} new)")
