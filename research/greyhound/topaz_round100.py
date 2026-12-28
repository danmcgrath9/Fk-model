"""Test 141: the thoroughbreds' way of staking and laddering, on the dogs (28 Dec 2026).

The founder passed on how the thoroughbred model stakes and places its orders. The dogs already ladder their orders, send before the
open and cap a dog at 5 units. Not yet tried here:

  1. the stake's shape: k = (sqrt(chance x price) - 1) / (price - 1), and the family it sits in, edge^g / (price - 1), each at the
     live sheet's total stake, so only who gets the money changes
  2. the chance pulled towards the market before staking, fitted here (each half's stakes use the other half's fit)
  3. the stake doubled when TAB opens far over our price
  4. more or less of Kelly
  5. one ceiling for every order on a dog, so a price that moves cannot fall between two orders

ROUND100_PARTS=6 then asks how far to go the other way (part 1 found the money belongs further up the edge, not flatter): higher powers, our
chance cut before Kelly, and Kelly on the edge BSP says a bet is worth, each half's line fitted on the other half. ROUND100_PARTS=7 finds
the constant the live sheet uses for the edge squared (his yes, 28 Dec) and reads the sheet at the ones in ROUND100_LEAN.

Who is bet never changes: the live rule. Scored on Test 135's kept ladder as BetMatic bets it (first look 1 second after the price, 0.55 for
each order after it), paid the price shown and the price TAB's feed shows 40 seconds later (Test 139).

    BSP_STATE=VIC WALK_ALSO=... python research/greyhound/topaz_round100.py DIR LABEL         (WALK_CACHE_DIR)

growth: what the bets add to the log of a bank of 53.5 units if the corrected BSP is right, in hundredths; it is the measure Kelly
stakes for, and it takes back what a too-large bet risks. Counts, sums and rates only.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import open_brief as OB            # noqa: E402
import sheet_orders as O           # noqa: E402
import topaz_round98 as R98        # noqa: E402
import topaz_round99 as R99        # noqa: E402

GRID = np.asarray(R98.GRID, float)
TOP = 5.0
PARTS = os.environ.get("ROUND100_PARTS", "1,2,3,4,5").split(",")
LAGS = (0, 40)


def rule(z: dict) -> tuple:
    """(allowed at each ladder price, the price paid there, our chance there)."""
    P = z["P"].astype(float)
    got = 1 + (GRID[None, :] - 1) * (1 - z["ded"][:, None])
    with np.errstate(divide="ignore", invalid="ignore"):
        ok = np.isfinite(P) & (P - 1 / got >= OB.MARGIN - 1e-12) & (1 / P < OB.FAIR_MAX) & np.isfinite(z["pred"])[:, None]
    return ok, got, P


def banded(k: np.ndarray, ok: np.ndarray, top: float = TOP) -> np.ndarray:
    """Units at each band: the smaller of its two ends, 0 unless the rule holds at both."""
    k = np.where(ok, np.clip(np.nan_to_num(k), 0, top), 0.0)
    return np.where(ok[:, :-1] & ok[:, 1:], np.minimum(k[:, :-1], k[:, 1:]), 0.0)


def expected(s: np.ndarray, z: dict) -> float:
    """Units the band stakes put on at TAB's first price."""
    lo, hi = O.cents(GRID)
    p = z["price"][:, None]
    return float(s[(p >= lo - 1e-9) & (p <= hi + 1e-9) & z["full"][:, None].astype(bool)].sum())


def scaled(k: np.ndarray, ok: np.ndarray, z: dict, want: float, top: float = TOP) -> float:
    """What k is multiplied by for the sheet to stake `want` units, the cap still on. No result is read."""
    lo, hi = 0.0, 1.0
    while expected(banded(k * hi, ok, top), z) < want and hi < 1e6:
        hi *= 2
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if expected(banded(k * mid, ok, top), z) < want else (lo, mid)
    return hi


def to_stake(k: np.ndarray, ok: np.ndarray, z: dict, want: float, top: float = TOP) -> np.ndarray:
    return banded(k * scaled(k, ok, z, want, top), ok, top)


def pull(P: np.ndarray, t: np.ndarray, q: np.ndarray, m: np.ndarray, steps: int = 50) -> np.ndarray:
    """(c, a, b) of chance = exp(c) P^a t^-b, least squares on BSP's chance weighted by 1 / chance."""
    X = np.c_[np.ones(m.sum()), np.log(P[m]), -np.log(t[m])]
    y, w = q[m], np.array([0.0, 1.0, 0.0])
    for _ in range(steps):
        mu = np.exp(np.clip(X @ w, -10, 0))
        d = np.linalg.solve(X.T @ (X * mu[:, None]) + 1e-9 * np.eye(3), X.T @ (y - mu))
        w = w + d
        if np.abs(d).max() < 1e-10:
            break
    return w


def outcome(o: pd.DataFrame, bet: tuple, z: dict) -> dict:
    """Test 135's score, and the growth and the falls of the bank, a dog's orders together."""
    a = R98.score(o, bet, z, np.ones(len(z["date"]), bool))
    row, u, n = o.row.values, o.u.values, len(z["date"])
    y = bet[0] & z["full"][row].astype(bool)
    paid = 1 + (np.where(y, bet[1], 1.0) - 1) * (1 - z["ded"][row])
    on, win = (np.bincount(row, weights=np.where(y, v, 0.0), minlength=n) for v in (u, u * (paid - 1)))
    q = np.clip(np.nan_to_num(z["q"]), 0, 1)
    a["growth"] = float(100 * (q * np.log1p(win * OB.UNIT) + (1 - q) * np.log1p(-on * OB.UNIT)).sum())
    real = pd.Series(np.where(on > 0, np.where(z["won"] == 1, win, -on), 0.0)).groupby(z["date"]).sum()
    a["fall"], a["most"] = R98.fall(real), float(on.max())
    return a


def limited(o: pd.DataFrame, bet: tuple, z: dict, most: float) -> pd.DataFrame:
    """The same orders at a book that lets each dog win at most `most` units: a bigger bet is cut to that, the orders unchanged."""
    row, n = o.row.values, len(z["date"])
    win = np.bincount(row, weights=np.where(bet[0], o.u.values * (np.where(bet[0], bet[1], 1.0) - 1), 0.0), minlength=n)
    return o.assign(u=o.u.values * np.minimum(1.0, most / np.maximum(win, 1e-9))[row])


def table(title: str, which: dict, z: dict, base: str) -> None:
    halves = [z["date"] < np.datetime64(OB.HALF), z["date"] >= np.datetime64(OB.HALF)]
    for lag in LAGS:
        print(f"\n### {title}, paid the price shown {'at the time' if not lag else f'{lag} seconds later'}\n")
        print("| sheet | dogs bet | units staked | corrected BSP units | per unit | against live (SE) | each half | growth | realised units | "
              "deepest fall, realised | most on a dog |\n" + "|---" * 11 + "|")
        ref = outcome(which[base], R99.as_given(which[base], z["path"], 1, 0.55, lag), z)["day"]
        for name, o in which.items():
            o, most = o if isinstance(o, tuple) else (o, None)
            bet = R99.as_given(o, z["path"], 1, 0.55, lag)
            o = o if most is None else limited(o, bet, z, most)
            a, d = outcome(o, bet, z), None
            d = a["day"].sub(ref, fill_value=0.0)
            print(f"| {name} | {a['dogs']:,} | {a['staked']:,.0f} | {a['units']:+,.1f} | {a['units'] / max(a['staked'], 1e-9):+.1%} | "
                  f"{d.sum():+,.1f} ({d.std() * np.sqrt(len(d)):.1f}) | " + ", ".join(f"{R98.score(o, bet, z, h)['units']:+,.1f}" for h in halves)
                  + f" | {a['growth']:.1f} | {a['real']:+,.1f} | {a['fall']:.1f} | {a['most']:.1f} |", flush=True)


def main(d: str, label: str) -> int:
    t0 = time.monotonic()
    print(f"# {label}")
    z = dict(np.load(Path(os.environ["WALK_CACHE_DIR"]) / R98.KEPT, allow_pickle=False))
    race = z["race"]
    ok, got, P = rule(z)
    with np.errstate(divide="ignore", invalid="ignore"):
        edge = np.where(ok, got * P - 1, 0.0)
        quarter = OB.KELLY * edge / (got - 1) / OB.UNIT
        own = 1 / np.exp(z["ours"])[:, None]                       # our price with no market in it
    make = lambda s: R98.orders(O.small(s, z["pred"], race, GRID, top=TOP), race)                 # noqa: E731
    live = banded(quarter, ok)
    want = expected(live, z)
    base = "live: a quarter of Kelly"
    liveo = make(live)
    print(f"\nthe live sheet stakes {want:,.0f} units at TAB's first price; the rows of parts 1 and 2 are scaled to that")

    if "1" in PARTS:
        a = {base: liveo, "the thoroughbreds' shape, sqrt(chance x price) - 1": make(to_stake((np.sqrt(1 + edge) - 1) / (got - 1), ok, z, want))}
        for g in (0.5, 0.75, 1.25, 1.5):
            a[f"edge to the power {g}"] = make(to_stake(edge ** g / (got - 1), ok, z, want))
        a["the same to win on every dog"] = make(to_stake(ok / (got - 1), ok, z, want))
        a["the same stake on every dog"] = make(to_stake(ok * 1.0, ok, z, want))
        table("1. The stake's shape", a, z, base)

    first = z["price"]
    paid = 1 + (first - 1) * (1 - z["ded"])
    p1 = z["open"].astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        m = np.isfinite(p1) & (p1 > 0) & (first > 1) & (p1 - 1 / paid >= OB.MARGIN) & (1 / p1 < OB.FAIR_MAX) & z["full"].astype(bool) & np.isfinite(z["q"])
    early = z["date"] < np.datetime64(OB.HALF)
    if "2" in PARTS:
        c = np.zeros_like(P)
        for name, here, there in (("Feb 2025 to Jan 2026", early, ~early), ("Feb to Aug 2026", ~early, early)):
            w = pull(p1, paid, z["q"], m & there)
            print(f"\nthe pull used in {name}, fitted on the other half's {int((m & there).sum()):,} bets: chance = {np.exp(w[0]):.3f} x p^{w[1]:.3f} x t^-{w[2]:.3f}")
            with np.errstate(divide="ignore", invalid="ignore"):
                c[here] = np.where(ok[here], np.exp(w[0] + w[1] * np.log(P[here]) - w[2] * np.log(got[here])), 0.0)
        with np.errstate(divide="ignore", invalid="ignore"):
            e2 = np.clip(np.where(ok, got * c - 1, 0.0), 0, None)
        b = {base: liveo, "Kelly on the pulled chance": make(to_stake(e2 / (got - 1), ok, z, want)),
             "sqrt shape on the pulled chance": make(to_stake((np.sqrt(1 + e2) - 1) / (got - 1), ok, z, want))}
        table("2. The chance pulled towards the market", b, z, base)

    if "3" in PARTS:
        with np.errstate(divide="ignore", invalid="ignore"):
            fair = np.where(ok, 1 / P, np.inf)
            x = {base: liveo}
            for t in (1.3, 1.5):
                x[f"doubled at {t}x the open model's price"] = make(banded(quarter * (1 + (got >= t * fair) * (fair < 8)), ok))
            for t in (1.5, 2.2):
                x[f"doubled at {t}x our own price"] = make(banded(quarter * (1 + (GRID[None, :] >= t * own) * (own < 8)), ok))
        table("3. Doubled on the big overlays", x, z, base)

    if "4" in PARTS:
        k = {base: liveo}
        for f in (0.30, 0.35, 0.5):
            k[f"{f:.0%} of Kelly, at most 5 units"] = make(banded(quarter * f / OB.KELLY, ok))
        k["35% of Kelly, at most 10 units"] = R98.orders(O.small(banded(quarter * 0.35 / OB.KELLY, ok, 10.0), z["pred"], race, GRID, top=10.0), race)
        table("4. More of Kelly", k, z, base)

    if "5" in PARTS:
        same = liveo.assign(hi=liveo.groupby("row").hi.transform("max"))
        top = float(O.cents(GRID)[1][-1])
        inner = int((liveo.hi < liveo.groupby("row").hi.transform("max") - 1e-9).sum())
        print(f"\n{inner:,} of the live sheet's {len(liveo):,} orders have a lower ceiling than their dog's widest order")
        table("5. The ceilings", {base: liveo, "every order to its dog's highest ceiling": same, f"every order to ${top:g}": liveo.assign(hi=top)}, z, base)
    if "6" in PARTS:
        with np.errstate(divide="ignore", invalid="ignore"):
            e1, v1 = paid * p1 - 1, paid * z["q"] - 1
        print("\n### What a bet is worth by corrected BSP, against the edge we claimed, at TAB's first price\n\n| our edge | bets | our edge, average | corrected BSP's | "
              "Feb 2025 to Jan 2026 | Feb to Aug 2026 |\n|---|---|---|---|---|---|")
        for lo, hi in ((0, .05), (.05, .1), (.1, .15), (.15, .2), (.2, .3), (.3, 9)):
            y = m & (e1 >= lo) & (e1 < hi)
            print(f"| {lo:.0%} to {hi:.0%} | {int(y.sum()):,} | " + " | ".join(f"{v[at].mean():+.1%}" if at.any() else "" for v, at in (
                (e1, y), (v1, y), (v1, y & early), (v1, y & ~early))) + " |")
        real = np.zeros_like(edge)
        for name, here, there in (("Feb 2025 to Jan 2026", early, ~early), ("Feb to Aug 2026", ~early, early)):
            y = m & there
            wt = 1 / np.clip(paid[y] - 1, .2, None)                  # a long shot's worth is the noisier
            slope, zero = np.polyfit(e1[y], v1[y], 1, w=wt)
            print(f"\nthe line used in {name}, fitted on the other half: worth = {zero:+.3f} + {slope:.3f} x our edge")
            real[here] = np.where(ok[here], np.clip(zero + slope * edge[here], 0, None), 0.0)
        g = {base: liveo}
        for n in (1.5, 1.75, 2.0, 2.5):
            g[f"edge to the power {n:g}"] = make(to_stake(edge ** n / (got - 1), ok, z, want))
        for cut in (.02, .04, .06):
            g[f"our chance cut {cut:.0%}, then Kelly"] = make(to_stake(np.where(ok, np.clip(got * P * (1 - cut) - 1, 0, None), 0.0) / (got - 1), ok, z, want))
        g["Kelly on what BSP says the edge is worth"] = make(to_stake(real / (got - 1), ok, z, want))
        table("6. More on the big edges, the same money in all", g, z, base)
        ten = lambda k: R98.orders(O.small(to_stake(k, ok, z, want, 10.0), z["pred"], race, GRID, top=10.0), race)          # noqa: E731
        table("7. The same with at most 10 units on a dog", {base: liveo, "a quarter of Kelly": ten(quarter), "edge to the power 1.5": ten(edge ** 1.5 / (got - 1)),
              "edge to the power 2": ten(edge ** 2 / (got - 1)), "Kelly on what BSP says the edge is worth": ten(real / (got - 1))}, z, base)
    if "7" in PARTS:                                             # the live constant (topaz_sheet.LEAN), 28 Dec 2026
        two = np.nan_to_num(edge ** 2 / (got - 1))
        h = scaled(two, ok, z, want)
        print(f"\nedge squared: scale {h:.2f} units, {h * OB.UNIT:.4f} of the bank")
        way = {base: liveo, "edge to the power 2, that scale": make(banded(two * h, ok))}
        for r in (float(v) for v in os.environ.get("ROUND100_LEAN", "").split(",") if v):
            way[f"edge to the power 2, {r:g} of the bank"] = make(banded(two * r / OB.UNIT, ok))
        for w in (float(v) for v in os.environ.get("ROUND100_TOWIN", "").split(",") if v):     # a book that lets a bet win only so much
            for name in (base, "edge to the power 2, 1.21 of the bank"):
                way[f"{name}, TAB lets a dog win {w:g} units"] = (way[name], w)
        table("8. The live constant", way, z, base)
        print("\n| sheet | orders a race that has any | dogs at 5 units | at 3 or more | at 1 or more | under half a unit |\n|---|---|---|---|---|---|")
        for name, o in way.items():
            o, most = o if isinstance(o, tuple) else (o, None)
            bet = R99.as_given(o, z["path"], 1, 0.55, 40)
            o = o if most is None else limited(o, bet, z, most)
            on = np.bincount(o.row.values, weights=np.where(bet[0], o.u.values, 0.0), minlength=len(z["date"]))
            on = on[on > 0]
            print(f"| {name} | {len(o) / len(np.unique(race[o.row.values])):.1f} | " + " | ".join(f"{int(v.sum()):,} ({v.mean():.0%})" for v in (
                on >= 4.95, on >= 2.95, on >= 0.95, on < 0.45)) + " |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Test 141: the thoroughbreds' staking on the dogs"))
