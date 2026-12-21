"""Round 92 (Test 117): the staking check, and what Betfair's SP says we should have won (21 Dec 2026, founder: "a
staking check, the higher the units, the higher the ROI should be, and what does Betfair SP tell us our units won
should be versus what it is, because thats more of a reliable indicator, beating SP and Betfair theoretical wins").

The open model's live rule (the 2-point margin at TAB's first price after its deduction, our fair price under $15, a
quarter of Kelly capped at 5% of the bank, in units of 1.87% of the bank), on a fit saved by round 91 in the walk
cache (ROUND92_FIT, default r91_VIC: Victoria, walked without Isolynx, Test 113), Feb 2025 on. Nothing is refitted.

Stated before the run, for every bet and then by stake size and by the edge at the price paid:
  - realised: units won and the return per unit staked;
  - what BSP says: each bet's expected return at the price paid if BSP's chance were the truth, staked as bet, summed
    (raw BSP, BSP's own chances; and the corrected BSP, Test 80's judge), and BSP's expected winners against the
    winners (A/E), with the luck in the realised units (its standard deviation if BSP's chances were the truth);
  - beating BSP: how often the price paid at TAB's open was longer than BSP, and the price paid over BSP.
A quarter of Kelly sizes a bet by the edge over the price less one, so a short-priced dog with a modest edge can be
staked more than a long one with a big edge: the return per unit should rise with the EDGE, and with the stake only as
far as the stake follows the edge. Both are shown.

    WALK_CACHE_USE / WALK_ISO_USE = the saved walk the fit was built on (757325cdb1056d6d for r91_VIC)
    ROUND92_FIT=r91_VIC
    python research/greyhound/topaz_round92.py DIR LABEL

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
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round73 as R73       # noqa: E402

UNIT_SHARE = 0.0187
DOLLARS = 50.0
STAKE_EDGES = [0.0, 0.5, 1.0, 1.5, 2.0, 2.6, np.inf]          # units of 1.87% of the bank; the 5% cap is 2.67 units
EDGE_EDGES = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, np.inf]      # the model's expected value at the price paid


def row(name, t, m, paid, u, q_raw, q_cor) -> str:
    """name | bets | units staked | mean price paid | winners | A/E raw BSP | A/E corrected | realised units (per unit)
    | raw BSP units (per unit) | corrected BSP units (per unit) | luck (SD) | paid over BSP | paid longer than BSP"""
    y = m & np.isfinite(q_raw) & np.isfinite(q_cor)
    n = int(y.sum())
    if not n:
        return f"| {name} | 0 |" + " |" * 11
    s, pr, won = u[y], paid[y], t.won.values[y].astype(float)
    real = (s * np.where(won == 1, pr - 1, -1.0)).sum()
    ev_raw = (s * (pr * q_raw[y] - 1)).sum()
    ev_cor = (s * (pr * q_cor[y] - 1)).sum()
    luck = np.sqrt((s ** 2 * pr ** 2 * q_cor[y] * (1 - q_cor[y])).sum())
    tot = s.sum()
    cells = [name, f"{n:,}", f"{tot:,.0f}", f"${pr.mean():.2f}", f"{int(won.sum()):,}",
             f"{won.sum() / q_raw[y].sum():.3f}", f"{won.sum() / q_cor[y].sum():.3f}",
             f"{real:+,.1f} ({real / tot:+.1%})", f"{ev_raw:+,.1f} ({ev_raw / tot:+.1%})",
             f"{ev_cor:+,.1f} ({ev_cor / tot:+.1%})", f"{luck:.1f}"]
    if "bsp" in t:
        b = t.bsp.values.astype(float)[y]
        ok = np.isfinite(b) & (b > 1)
        cells += [f"{np.median(pr[ok] / b[ok]):.3f}" if ok.any() else "", f"{(pr[ok] > b[ok]).mean():.0%}" if ok.any() else ""]
    else:
        cells += ["", ""]
    return "| " + " | ".join(cells) + " |"


HEAD = ("| group | bets | units staked | mean price paid | winners | A/E against raw BSP | A/E against corrected BSP | "
        "realised units (per unit) | raw BSP says (per unit) | corrected BSP says (per unit) | luck (SD) | price paid "
        "over BSP, median | paid longer than BSP |\n|" + "---|" * 13)


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    tag = os.environ.get("ROUND92_FIT", "r91_VIC").strip()
    print(f"# {label}: round 92, the staking check and what BSP says (fit {tag})\n")
    if not os.environ.get("BETWATCH_DIR", ""):
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, tag, "c_v"):
        print(f"corr_{tag} is not in the walk cache: nothing to test")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    paid = R68.paid_price(t)
    pm = R67.model_chance(t, "c_v")
    u = R73.raw_kelly(pm, paid) / UNIT_SHARE
    m = R68.margin_bets(t, pm, 0.02) & (u > 0)
    q_raw, q_cor = t.p_bsp.values.astype(float), t.q_bsp.values.astype(float)
    ev = pm * paid - 1
    print(f"Runners that ran at TAB's first price: {len(t):,}; {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    for pname, lo, hi in [("Feb 2025 on", R63.SINCE, None)] + R63.HALVES:
        per = R63.R36.in_period(t, lo, hi) & m
        print(f"## {pname}\n\n### Every bet\n\n{HEAD}")
        print(row("all", t, per, paid, u, q_raw, q_cor))
        print(f"\n### By stake (units of 1.87% of the bank)\n\n{HEAD}")
        for a, b in zip(STAKE_EDGES[:-1], STAKE_EDGES[1:]):
            nm = f"{a:g} to {b:g}" if np.isfinite(b) else f"{a:g} or more (the cap)"
            print(row(nm, t, per & (u >= a) & (u < b), paid, u, q_raw, q_cor))
        print(f"\n### By the edge at the price paid (our chance x price paid - 1)\n\n{HEAD}")
        for a, b in zip(EDGE_EDGES[:-1], EDGE_EDGES[1:]):
            nm = f"{a:.0%} to {b:.0%}" if np.isfinite(b) else f"{a:.0%} or more"
            print(row(nm, t, per & (ev >= a) & (ev < b), paid, u, q_raw, q_cor))
        print()
    since = R63.R36.in_period(t, R63.SINCE, None) & m
    s = R68.staked(t.assign(p_bsp=t.q_bsp), since, paid, u)
    if s["n"]:
        print(f"Feb 2025 on at ${DOLLARS:.0f} a unit: {s['staked'] * DOLLARS:,.0f} staked; the corrected BSP says "
              f"{s['units'] * DOLLARS:+,.0f}; realised {s['real'] * DOLLARS:+,.0f}; the gap is "
              f"{(s['real'] - s['units']) / s['luck']:+.1f} standard deviations of luck.\n")
    print(f"{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 92"))
