"""Test 141's check: does the money belong further up the edge on races Test 141 did not use? (28 Dec 2026)

Test 141 asked how the live sheet's stakes should be shared out, on Victoria, February 2025 to August 2026. Here every scale and line
is fitted on those races only, then used as it stands on South Australia, Western Australia and Tasmania over the same months. The
locked months (1 September 2026 on) stay locked: they were spent on Test 130, and a later change is judged on races from 22 December on.

THE CHOICE, written down before the other states were read (28 Dec 2026): the edge to the power 1.5. On Victoria its growth is within
1% of the best (1.75) at the price 40 seconds later, and 2 and 2.5 earn more only with deeper falls and less growth. It passes if, on SA,
WA and Tasmania together, it makes more a unit than live over the whole period and in both halves. The other rows are for the picture.
Growth is for a unit that moves with the bank. The founder stakes a fixed $50 a unit, where profit and the deepest fall are what count,
so 2 and 2.5 are read beside it on those two (2.5 added the same day, still before the other states were read).

The open model's chances at TAB's first price, the live rule for who is bet, at most 5 units on a dog. Counts and rates only.

    python research/greyhound/stake_check.py
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import open_brief as OB            # noqa: E402

TOP = 5.0
LIVE = "live: a quarter of Kelly"


def edges(t: pd.DataFrame) -> tuple:
    """(the live rule's bets with a result, the price paid, the edge claimed)."""
    p, price = t.p_open.values.astype(float), t.price.values.astype(float)
    paid = 1 + (price - 1) * (1 - t.ded.fillna(0).values.astype(float))
    with np.errstate(divide="ignore", invalid="ignore"):
        m = np.isfinite(p) & (price > 1) & (p - 1 / paid >= OB.MARGIN - 1e-12) & (1 / p < OB.FAIR_MAX)
        return m, paid, np.where(m, paid * p - 1, 0.0)


def shapes(line: tuple) -> dict:
    """{name: stake before scaling, from (price paid, edge)}."""
    zero, slope = line
    return {LIVE: lambda paid, e: e / (paid - 1),
            **{f"edge to the power {n:g}": (lambda paid, e, n=n: e ** n / (paid - 1)) for n in (1.25, 1.5, 1.75, 2.0, 2.5)},
            "Kelly on what BSP says the edge is worth": lambda paid, e: np.clip(zero + slope * e, 0, None) / (paid - 1)}


def scale(k: np.ndarray, want: float) -> float:
    lo, hi = 0.0, 1.0
    while np.clip(k * hi, 0, TOP).sum() < want and hi < 1e7:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if np.clip(k * mid, 0, TOP).sum() < want else (lo, mid)
    return hi


def line_of(paid, e, q) -> tuple:
    slope, zero = np.polyfit(e, paid * q - 1, 1, w=1 / np.clip(paid - 1, .2, None))
    return float(zero), float(slope)


def row(u: np.ndarray, t: pd.DataFrame, paid: np.ndarray) -> dict:
    won, day = t.won.values == 1, t.date.values.astype("datetime64[D]")
    real = pd.Series(np.where(won, u * (paid - 1), -u)).groupby(day).sum().sort_index()
    c = np.r_[0.0, real.cumsum().values]
    q = t.q.values.astype(float)
    return dict(staked=u.sum(), real=real.sum(), fall=(np.maximum.accumulate(c) - c).max(), day=pd.Series(u * (paid * q - 1)).groupby(day).sum(),
                growth=100 * (q * np.log1p(u * OB.UNIT * (paid - 1)) + (1 - q) * np.log1p(-u * OB.UNIT)).sum())


def main() -> int:
    b = OB.load(OB.OUT / "search")
    t = b.t[b.t.date.values >= np.datetime64(OB.SCORE_FROM)].reset_index(drop=True)
    m, paid, e = edges(t)
    state, half = t.state.values.astype(str), t.date.values >= np.datetime64(OB.HALF)
    has = t.full.values.astype(bool) & np.isfinite(t.q.values.astype(float))
    fit = m & has & (state == "VIC")
    line = line_of(paid[fit], e[fit], t.q.values[fit].astype(float))
    sh = shapes(line)
    # every shape on Victoria's 19 months at the live sheet's total there; that scale is then kept
    at = {LIVE: OB.KELLY / OB.UNIT}
    want = np.clip(sh[LIVE](paid[fit], e[fit]) * at[LIVE], 0, TOP).sum()
    at.update({n: scale(f(paid[fit], e[fit]), want) for n, f in sh.items() if n != LIVE})
    print("# Test 141's check: the shares fitted on Victoria to August 2026, used on the other states\n")
    print(f"worth = {line[0]:+.3f} + {line[1]:.3f} x our edge; scales: " + ", ".join(f"{n} {v:.2f}" for n, v in at.items()))
    other = state != "VIC"
    groups = [("Victoria (fitted here)", fit), ("SA, WA and Tasmania", m & has & other), ("SA, WA and Tasmania, Feb 2025 to Jan 2026", m & has & other & ~half),
              ("SA, WA and Tasmania, Feb to Aug 2026", m & has & other & half), *[(s, m & has & (state == s)) for s in ("SA", "WA", "TAS")]]
    for name, g in groups:
        if not g.any():
            print(f"\n### {name}: none")
            continue
        x = t[g].reset_index(drop=True)
        print(f"\n### {name}: {int(g.sum()):,} bets\n\n| shares | units staked | corrected BSP units | per unit | more than live, per unit staked (SE) | growth | realised units | per unit | "
              "deepest fall |\n" + "|---" * 9 + "|")
        live = None
        for n, f in sh.items():
            u = np.clip(f(paid[g], e[g]) * at[n], 0, TOP)
            a = row(u, x, paid[g])
            live = a if live is None else live
            v, d = a["day"].sum(), a["day"] / a["staked"] - live["day"] / live["staked"]
            mid = f"{v:+,.1f} | {v / a['staked']:+.1%} | {d.sum():+.1%} ({d.std() * np.sqrt(len(d)):.1%}) | {a['growth']:.1f}"
            print(f"| {n} | {a['staked']:,.0f} | {mid} | {a['real']:+,.1f} | {a['real'] / a['staked']:+.1%} | {a['fall']:.1f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
