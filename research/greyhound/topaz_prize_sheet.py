"""Test 133: the race's prize filled on the live card, scored on the band sheet itself (23 Dec 2026).

Test 132 (topaz_prize.py) priced every race with the prize filled and blank and scored the OPEN MODEL. The band sheet is
what goes to BetMatic, and it reads the prize twice more: through the TAB-open model, which predicts the rest of the
field's prices, and through the open model at each price on the ladder. So this scores the sheet.

One set of models, fitted as the live ones are (the prize filled), prices every race twice, filled and blank. The sheet
is Test 101's as round 82 judged it: the rest of the field at the TAB-open model's prices, not moving, 28 ladder prices,
2 points, a quarter of Kelly capped at 5%, each price read after TAB's deduction. The order that fires is the one on the
band TAB's first price falls in, so only that band's two ends are priced (the other 27 bands cannot fire).

    BSP_STATE=VIC WALK_WEIGHT=lagged ... WALK_TO=2026-09-01 python research/greyhound/topaz_prize_sheet.py DIR LABEL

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

import open_brief as OB            # noqa: E402
import topaz_prize as P            # noqa: E402
import topaz_round80 as R80        # noqa: E402
import topaz_round81 as R81        # noqa: E402

PERIODS = [("all 19 months", OB.SCORE_FROM, OB.HOLDOUT), ("Feb 2025 to Jan 2026", OB.SCORE_FROM, OB.HALF),
           ("Feb to Aug 2026", OB.HALF, OB.HOLDOUT)]


def tab_open_twice(R: pd.DataFrame, X: pd.DataFrame, blank: pd.DataFrame) -> tuple:
    """Round 80's TAB-open model walked on the filled inputs, each race priced from both sets."""
    import lightgbm as lgb
    out, real = np.full(len(R), np.nan), lgb.train
    lgb.train = lambda *a, **k: P.Twice(real(*a, **k), blank, out)
    try:
        filled, _ = R80.walk_tab_open(R, X)
    finally:
        lgb.train = real
    return filled, out


def field_prices(R: pd.DataFrame, pred: np.ndarray, book: np.ndarray) -> tuple:
    """(each runner's predicted 1 / TAB price, the race's predicted 1 / price summed over dogs scratched after the
    open), as round 82 has them."""
    race, nb = R.race_id.values, R.n_bet.values.astype(float)
    nl = np.clip(nb - pd.Series(np.ones(len(R))).groupby(race).transform("sum").values, 0, None)
    return book * (1 - nl / nb) * R80.race_share(pred, race), book * nl / nb


def band_chances(R: pd.DataFrame, X: pd.DataFrame, inv: np.ndarray, later: np.ndarray, models: list,
                 lo: str = OB.SCORE_FROM, hi: str = OB.HOLDOUT) -> np.ndarray:
    """Each runner's open-model chance at the two ends of the ladder band TAB's first price falls in (runners x 2), nan
    off the ladder, outside [lo, hi), and in a race the sheet cannot price."""
    d, race, lp = R.date.values, R.race_id.values, X.lp_ours.values.astype(float)
    j = R81.band_of(R.price.values.astype(float), R81.GRID)
    out = np.full((len(R), 2), np.nan)
    for i, (M, bst) in enumerate(models):
        end = models[i + 1][0].start_time.to_datetime64() if i + 1 < len(models) else np.datetime64("2100-01-01")
        at = (d >= max(M.start_time.to_datetime64(), np.datetime64(lo))) & (d < min(end, np.datetime64(hi)))
        bad = pd.unique(race[at & ~(np.isfinite(inv) & np.isfinite(later) & np.isfinite(lp))])
        rows = np.flatnonzero(at & ~np.isin(race, bad))
        if bst is None or not len(rows):
            continue
        sh = R80.Sheet(X.iloc[rows], lp[rows], inv[rows], later[rows], race[rows],
                       lambda Z, b=bst: b.predict(Z, raw_score=True), hold_book=False)
        for e in (0, 1):
            out[rows, e] = sh.chance(R81.GRID[np.maximum(j[rows], 0) + e])
    out[j < 0] = np.nan
    return out


def sheet_bets(t: pd.DataFrame, ends: np.ndarray) -> tuple:
    """(the sheet's order fired, the price paid after TAB's deduction, its stake in units): the live rule at both ends
    of the band, each read at the price paid there, the smaller of the two quarter-Kelly stakes."""
    price = t.price.values.astype(float)
    keep = 1 - t.ded.fillna(0).values.astype(float)
    g = R81.GRID[np.maximum(R81.band_of(price, R81.GRID), 0)[:, None] + np.arange(2)]
    got = 1 + (g - 1) * keep[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        ok = np.isfinite(ends) & (ends - 1 / got >= OB.MARGIN - 1e-12) & (1 / ends < OB.FAIR_MAX)
        k = np.clip(OB.KELLY * (got * ends - 1) / (got - 1), 0, OB.CAP) / OB.UNIT
    u = np.where(ok.all(axis=1), np.nan_to_num(k).min(axis=1), 0.0)
    return u > 0, 1 + (price - 1) * keep, u


def tally(t: pd.DataFrame, bet: tuple, m: np.ndarray) -> dict:
    """The bets in m with a BSP: how many, units staked, corrected BSP units, realised units, and BSP units by day."""
    b, paid, u = bet
    y = b & m & t.full.values.astype(bool)
    v = np.where(y, u * (paid * t.q.values.astype(float) - 1), 0.0)
    r = np.where(y, u * np.where(t.won.values == 1, paid - 1, -1.0), 0.0)
    return dict(n=int(y.sum()), staked=float(u[y].sum()), units=float(v.sum()), real=float(r.sum()),
                day=pd.Series(v[m]).groupby(t.date.values[m]).sum())


def report(t: pd.DataFrame, blank: dict, filled: dict) -> None:
    """blank, filled: {name: a bet tuple}, one line each a period, the filled one beside its difference by day."""
    d, clean = t.date.values, t.n_later.fillna(0).values == 0

    def per(s):
        return f"{s['units'] / s['staked']:+.1%}" if s["staked"] else ""
    print(f"| period | model | {P.WHAT} | bets | units staked | corrected BSP per unit | corrected BSP units | units more "
          "(SE) | realised units |\n|" + "---|" * 9)
    for pname, lo, hi in PERIODS + [("all 19 months, nothing scratched after the open", OB.SCORE_FROM, OB.HOLDOUT)]:
        m = (d >= np.datetime64(lo)) & (d < np.datetime64(hi)) & (clean if "nothing" in pname else True)
        for name in blank:
            a, b = tally(t, blank[name], m), tally(t, filled[name], m)
            diff = b["day"] - a["day"]
            for lab, s, more in (("blank", a, ""),
                                 ("filled", b, f"{diff.sum():+,.1f} ({diff.std() * np.sqrt(len(diff)):.1f})")):
                print(f"| {pname} | {name} | {lab} | {s['n']:,} | {s['staked']:,.0f} | {per(s)} | {s['units']:+,.1f} | "
                      f"{more} | {s['real']:+,.1f} |")
    m = (d >= np.datetime64(OB.SCORE_FROM)) & (d < np.datetime64(OB.HOLDOUT))
    print("\n| model | who makes the bet | bets | units staked | corrected BSP per unit | corrected BSP units | realised "
          "units |\n|" + "---|" * 7)
    for name in blank:
        (b0, paid, u0), (b1, _, u1) = blank[name], filled[name]
        for lab, bet in ((f"both, the {P.WHAT} blank", (b0 & b1, paid, u0)), (f"both, the {P.WHAT} filled", (b0 & b1, paid, u1)),
                         ("only with it filled", (b1 & ~b0, paid, u1)), ("only with it blank", (b0 & ~b1, paid, u0))):
            s = tally(t, bet, m)
            print(f"| {name} | {lab} | {s['n']:,} | {s['staked']:,.0f} | {per(s)} | {s['units']:+,.1f} | "
                  f"{s['real']:+,.1f} |")


def main(d: str, label: str) -> int:
    t0 = time.monotonic()
    t, R, XR, XRb, models, filled, blank = P.priced_twice(d, label, t0)
    if not ((t.race_id.values == R.race_id.values).all() and len(t) == len(XR) and (XR.index == np.arange(len(XR))).all()):
        raise ValueError("the table and the inputs are not row for row")
    book = R80.usual_book(R)
    pf, pb = tab_open_twice(R, XR, XRb)
    print(f"- the TAB-open model: its log chance {np.nanmean(np.abs(pf - pb)):.4f} apart on average; "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in")
    sheet = {}
    for k, X, pred in (("filled", XR, pf), ("blank", XRb, pb)):
        inv, later = field_prices(R, pred, book)
        sheet[k] = sheet_bets(t, band_chances(R, X, inv, later, models))
        print(f"- the sheet priced, {P.WHAT} {k}: {(time.monotonic() - t0) / 60:.0f} minutes in")
    print()
    report(t, {"the band sheet": sheet["blank"], "the open model": OB.bets(t, blank)},
           {"the band sheet": sheet["filled"], "the open model": OB.bets(t, filled)})
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "the race's prize, on the band sheet"))
