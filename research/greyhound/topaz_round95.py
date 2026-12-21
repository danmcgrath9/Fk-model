"""Round 95 (Test 120): the back order resting far above our price on the dogs we rate short, sized (21 Dec 2026).

Test 118 tried 288 rules on Betfair in each of four states. One family was ahead in all four: a back order resting at
1.5x or 2x our price whose price is under $6, so a dog the open model rates under $3 or $4, counted as filled when
Betfair's highest price matched before the off reached the order. At 2x: 614 fills in the four states, ahead after 8%
commission in six of eight state-halves, and the corrected BSP says the price taken was 3% to 31% over fair in all
eight. This round cuts the same data finer. It is the same data, so it proves nothing new by itself; it is here to size
the rule and to say what a live record would have to show.

Stated before the run:

  1. The order at k x our price, k = 1.5, 1.75, 2, 2.5, 3, by OUR price: under $2, $2 to $3, $3 to $4, $4 to $6,
     $6 to $10. Filled when the highest price matched before the off is at least the order's price. Paid at the
     order's price, less 8% on a win.
  2. Where the filled dogs ended: BSP against the order's price (still at or over it, between our price and it, back
     to our price or shorter), and how often each won against BSP's count.
  3. How much money: the files give a runner's money matched before the off, its average matched price and its
     lowest and highest. The share of that money matched at or over a price P cannot be more than
     (average - lowest) / (P - lowest). That is a ceiling on what the order could have been filled for, not an
     estimate: the true figure can be far under it.
  4. Dollars a month at a flat $10 a fill, and at the smaller of $50 and the ceiling.

    ROUND95_FIT=r91_VIC  WALK_CACHE_USE / WALK_ISO_USE = the walk the fit was saved on
    python research/greyhound/topaz_round95.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_round12 as R12       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round93 as R93       # noqa: E402

COMM = R93.COMM
MIN, MAX, WAP, VOL = R93.MIN, R93.MAX, R93.WAP, R93.VOL
KS = (1.5, 1.75, 2.0, 2.5, 3.0)
OURS = [("under $2", 1.0, 2.0), ("$2 to $3", 2.0, 3.0), ("$3 to $4", 3.0, 4.0), ("$4 to $6", 4.0, 6.0),
        ("$6 to $10", 6.0, 10.0)]
SHORT = (1.0, 3.0)          # Test 118's cell: the order at 2x our price under $6


def ceiling(P, vol, wap, lo):
    """The most money that can have been matched at or over P: vol x (wap - lo) / (P - lo), no more than vol."""
    with np.errstate(divide="ignore", invalid="ignore"):
        share = np.where(P > lo, (wap - lo) / (P - lo), 1.0)
    return np.clip(share, 0, 1) * vol


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    tag = os.environ.get("ROUND95_FIT", "r91_VIC").strip()
    print(f"# {label}: round 95, the back order far above our price, sized (fit {tag}, {COMM:.0%} commission)\n")
    x, R, XR, q_lab, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, tag, "c_v"):
        print(f"corr_{tag} is not in the walk cache: nothing to test")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    t["pm"] = R67.model_chance(t, "c_v")
    t = t.drop(columns=[c for c in R93.EXTRA + ["_dn"] if c in t])
    n0 = len(t)
    R12.EXTRA[:] = R93.EXTRA
    t, have = R12.add_betfair_extra(t)
    assert len(t) == n0, "Betfair's file duplicated runners"
    for c in R93.EXTRA:
        if c not in t:
            t[c] = np.nan

    since = R63.R36.in_period(t, R63.SINCE, None)
    halves = [R63.R36.in_period(t, lo, hi) for _, lo, hi in R63.HALVES]
    won = t.won.values.astype(float)
    q = t.q_bsp.values.astype(float)
    pm = t.pm.values.astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ours = np.where(pm > 0, 1 / pm, np.nan)
    B = t.WIN_BSP.where(t.WIN_BSP > 1).values.astype(float)
    hi, lo = t[MAX].where(t[MAX] > 1).values.astype(float), t[MIN].where(t[MIN] > 1).values.astype(float)
    wap = t[WAP].where(t[WAP] > 1).values.astype(float)
    vol = t[VOL].values.astype(float)
    base = since & np.isfinite(q) & np.isfinite(ours) & np.isfinite(B) & np.isfinite(hi) & np.isfinite(lo)
    dates = pd.to_datetime(t.date.values)
    months = max(1.0, (dates[base].max() - dates[base].min()).days / 30.44) if base.any() else 1.0
    print(f"Runners from {R63.SINCE} with BSP, our price and a price matched before the off: {int(base.sum()):,} in "
          f"{t.race_id[base].nunique():,} races over {months:.1f} months. {(time.monotonic() - t0) / 60:.0f} minutes "
          f"in.\n")

    print(f"## 1. The order at k x our price, by our price\n\n{R93.HEAD}")
    with np.errstate(invalid="ignore"):
        for k in KS:
            P = k * ours
            for nm, a, b in OURS:
                print(R93.rule(f"back order at {k:g}x our price, our price {nm}", "back",
                               base & (hi >= P) & (ours >= a) & (ours < b), P, won, q, halves, says=True))

    print("\n## 2. Where the filled dogs ended (the order at 2x our price, our price under $3)\n")
    with np.errstate(invalid="ignore"):
        P = 2.0 * ours
        f = base & (hi >= P) & (ours >= SHORT[0]) & (ours < SHORT[1])
        n = int(f.sum())
        print(f"Fills: {n:,} of {int((base & (ours >= SHORT[0]) & (ours < SHORT[1])).sum()):,} runners we rate under "
              f"$3 ({n / months:.1f} a month).\n")
        print("| BSP ended | fills | share | winners | BSP's count | A/E | after 8% commission, per unit | corrected BSP "
              "says, per unit |\n|---|---|---|---|---|---|---|---|")
        for nm, m in (("at or over the order's price", B >= P), ("between 1.2x our price and the order's price",
                                                                  (B < P) & (B >= 1.2 * ours)),
                      ("under 1.2x our price", B < 1.2 * ours), ("all fills", np.ones(len(t), bool))):
            mm = f & m
            if not mm.any():
                print(f"| {nm} | 0 | | | | | | |")
                continue
            r = R93.real("back", won[mm], P[mm])
            print(f"| {nm} | {int(mm.sum()):,} | {mm.sum() / max(1, n):.0%} | {int(won[mm].sum()):,} | "
                  f"{q[mm].sum():.1f} | {won[mm].sum() / q[mm].sum():.3f} | {r.mean():+.1%} | "
                  f"{R93.implied('back', q[mm], P[mm]).mean():+.1%} |")

        print("\n## 3. How much money, at most\n")
        cap = ceiling(P, vol, wap, lo)
        ok = f & np.isfinite(cap) & np.isfinite(wap)
        if ok.any():
            c = cap[ok]
            print(f"Fills with the money and the average matched price: {int(ok.sum()):,}. The runner's money matched "
                  f"before the off: a median ${np.nanmedian(vol[ok]):,.0f}. The ceiling on the money matched at or over "
                  f"the order's price: a median ${np.median(c):,.0f}, a quarter under ${np.quantile(c, 0.25):,.0f}, a "
                  f"quarter over ${np.quantile(c, 0.75):,.0f}; under $20 on {np.mean(c < 20):.0%} of fills, under $100 "
                  f"on {np.mean(c < 100):.0%}.")
            print(f"The highest price matched over the average matched price: a median {np.median(hi[ok] / wap[ok]):.2f}x; "
                  f"the order's price over the average matched price: a median {np.median(P[ok] / wap[ok]):.2f}x. "
                  f"The highest price matched over the order's price: a median {np.median(hi[ok] / P[ok]):.2f}x.\n")
            print("## 4. Dollars a month\n")
            r = R93.real("back", won[ok], P[ok])
            ev = R93.implied("back", q[ok], P[ok])
            print("| stake a fill | staked a month | realised a month | corrected BSP says a month |\n|---|---|---|---|")
            for nm, s in (("$10 flat", np.full(int(ok.sum()), 10.0)), ("the smaller of $50 and the ceiling",
                                                                         np.minimum(50.0, c)),
                          ("the smaller of $50 and a quarter of the ceiling", np.minimum(50.0, c / 4))):
                print(f"| {nm} | ${s.sum() / months:,.0f} | {(s * r).sum() / months:+,.0f} | "
                      f"{(s * ev).sum() / months:+,.0f} |")
        else:
            print("No fills carry the money and the average matched price.")

    print(f"\n## 5. What passed\n\n{R93.TRIED[0]} cells tried. Positive after commission in both halves, on at least "
          f"{R93.MIN_BETS} bets a half: {len(R93.PASSED)}.\n")
    if R93.PASSED:
        print("| rule | side | bets | return per unit, mean of the halves | t |\n|---|---|---|---|---|")
        for name, side, nb, roi, tv in sorted(R93.PASSED, key=lambda v: -v[4] if np.isfinite(v[4]) else 0):
            print(f"| {name} | {side} | {nb:,} | {roi:+.1%} | {tv:+.1f} |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 95"))
