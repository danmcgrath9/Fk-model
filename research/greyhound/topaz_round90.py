"""Round 90: a second window at TAB's price, and the fastest beginner shaded (12 Dec 2026)

Two follow-ups from the 12 Dec run (Tests 105 and 107; the founder: "find more winning bets").

1. Test 107 (round 89): ten minutes after a late scratching, the open model's 2-point rule at TAB's price then made
   +9.6% realised flat and +7.7% a bet against the corrected BSP, ahead in both halves. Is that the scratching, or would
   the same rule find the same at TAB's price at any moment on the day? The control: races with no dog scratched after
   TAB's first price, the 2-point rule (fair price under $15) at TAB's price 600, 300, 120, 60 and 30 minutes before the
   start, each bet chosen afresh at that price, split into dogs the open model already backed at TAB's first price and
   new ones. If the new bets beat the corrected BSP here as well, the late scratching is not the cause: TAB's price on
   the day is a second window. If they do not, the scratching is.

2. Test 105 (round 86): the open model over-rates the fastest beginner in the field: A/E 0.953 (SE 0.023) on the rail,
   0.954 (0.028) wide, below 1 in both halves; Betfair's corrected BSP the same, TAB's first book not. Shade that dog's
   chance by 3, 5 and 8%, and by the shade the first half alone gives (one less its A/E there, applied to the second
   half only), the rest of the field taking the difference so each race still adds to one; then the open model's bets
   at TAB's first price less the deduction, by halves, with the bets each shade drops and adds.

Stated before the run: a shade is worth taking only if the second half's bets improve at the shade the first half
picked; a better total across both halves at a shade chosen after seeing both is not enough.

    python research/greyhound/topaz_round90.py DIR LABEL   (BETWATCH_DIR, ISOLYNX_DIR, WALK_CACHE_DIR with corr_r79)

Counts, sums and rates only: no race, dog or price is printed.
"""
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gbm_v0                     # noqa: E402
import topaz_lines as L           # noqa: E402
import topaz_round50 as R50       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round86 as R86       # noqa: E402
import topaz_v1 as V1             # noqa: E402

TAG = "r79"
WINDOWS = (600, 300, 120, 60, 30)  # minutes before the start
MARGIN, BAND = 0.02, (0.0, 15.0)
SHADES = (0.0, 0.03, 0.05, 0.08)


def shaded(pv: np.ndarray, fast: np.ndarray, s: float, race: np.ndarray) -> np.ndarray:
    """The open model's chance with the fastest beginner's cut by s and the race scaled back to its own total."""
    w = np.where(fast, pv * (1 - s), pv)
    tot = pd.Series(pv).groupby(race).transform("sum").values
    sw = pd.Series(w).groupby(race).transform("sum").values
    with np.errstate(divide="ignore", invalid="ignore"):
        return w * tot / sw


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    bdir, iso_dir = os.environ.get("BETWATCH_DIR", ""), os.environ.get("ISOLYNX_DIR", "")
    print(f"# {label}: round 90, a second window at TAB's price, and the fastest beginner shaded\n")
    if not bdir or not os.path.isdir(bdir) or not iso_dir or not os.path.isdir(iso_dir):
        print("Betwatch (BETWATCH_DIR) and Isolynx (ISOLYNX_DIR) are both needed: nothing to test")
        return 1
    from greyhound.isolynx import table
    orig, memo = R50.base, {}

    def base_lines(dd):
        """Round 50's base with the speed map added, read for the groups only (as round 86)."""
        if "v" not in memo:
            df, num, rel, note = orig(dd)
            df, _, _ = L.add_lines(df, table(iso_dir))
            for c in R86.COLS:
                if c not in df:
                    df[c] = np.nan
            memo["v"] = (df, list(dict.fromkeys(list(num) + R86.COLS)), rel, note)
        df, num, rel, note = memo["v"]
        return df.copy(), list(num), list(rel), note

    R50.base = base_lines
    try:
        x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    finally:
        R50.base = orig
    if not R67.read_saved(x, TAG, "c_v"):
        print(f"Test 98's fit (corr_{TAG}) is not in the walk cache: run round 86 first")
        return 1
    ran = x.is_ran.astype(bool).values
    in_r = np.zeros(len(x), bool)
    in_r[R["index"].values] = True        # runners the walk priced; the rest of corr_ carries TAB's book, not ours
    t = x[ran].reset_index(drop=True)
    race = t.race_id.values
    priced = pd.Series(in_r[ran]).groupby(race).transform("all").values
    pv = np.where(priced, R67.model_chance(t, "c_v"), np.nan)

    to_t = np.full(len(x), -1)
    to_t[np.flatnonzero(ran)] = np.arange(int(ran.sum()))
    G = pd.DataFrame(np.nan, index=np.arange(len(t)), columns=R86.COLS)
    G.iloc[to_t[R["index"].values]] = XR[R86.COLS].reset_index(drop=True).values
    sr = G.lm_speed_rank.values.astype(float)
    fast = sr == 1

    t["q_bsp"], _ = R58.corrected_bsp(t)
    tq = t.assign(p_bsp=t.q_bsp)
    paid = R68.paid_price(t)
    since = R63.R36.in_period(t, R63.SINCE, None)
    h1 = R63.R36.in_period(t, R63.HALVES[0][1], R63.HALVES[0][2])
    pbsp = t.q_bsp.values.astype(float)
    won = t.won.values.astype(float)
    have = since & np.isfinite(pbsp) & np.isfinite(pv)
    periods = (("all", since), (R63.HALVES[0][0], since & h1), (R63.HALVES[1][0], since & ~h1))
    open_bets = R68.margin_bets(t, pv, MARGIN, BAND) & since
    print(f"Runners Feb 2025 on with the open model's chance and a corrected BSP: {int(have.sum()):,}; the open "
          f"model's bets at TAB's first price: {int(open_bets.sum()):,}. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")

    # 1. The second window
    R86.LATER = WINDOWS
    lp = R86.later_prices(bdir)
    k = pd.DataFrame({"date": pd.to_datetime(t.date.values).normalize(),
                      "_dn": gbm_v0.norm_name(t.dog_name.fillna("")).values})
    lj = k.merge(lp, on=["date", "_dn"], how="left")
    assert len(lj) == len(t), "Betwatch duplicated runners"
    print("## 1. A second window: the 2-point rule chosen afresh at TAB's price before the start\n")
    print("Races with no dog scratched after TAB's first price, February 2025 on, with TAB's price on every dog that "
          "ran at that moment. Realised at TAB's price then; the corrected BSP's column is TAB's price then against "
          "Betfair's corrected chance.\n")
    print("| minutes before | races | TAB's book then (median) | which bets | period | bets | a month | A/E | realised flat "
          "ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |\n|" + "---|" * 12)
    first = ~pd.Series(race).duplicated().values
    for m in WINDOWS:
        p = lj[f"tab@{m}"].values.astype(float)
        full = pd.Series(np.isfinite(p) & (p > 1)).groupby(race).transform("all").values
        s = pd.Series(np.where(full, 1 / p, np.nan)).groupby(race).transform("sum").values
        sc = full & have
        nrace = int((sc & first).sum())
        book = np.nanmedian(s[sc & first]) if nrace else np.nan
        with np.errstate(divide="ignore", invalid="ignore"):
            fair = 1 / pv
            bets = sc & (pv - 1 / p >= MARGIN) & (fair > BAND[0]) & (fair < BAND[1])
        for bname, bm in (("every bet", bets), ("already backed at the open", bets & open_bets),
                          ("new", bets & ~open_bets)):
            for pname, pm in periods:
                print(f"| {m} | {nrace:,} | {book:.3f} | {bname} | {pname} | "
                      f"{R67.cells(t, tq, bm & pm, p, R67.months_in(t, pm))} |")
    print()

    # 2. The fastest beginner shaded
    print("## 2. The fastest beginner in the field, shaded\n")
    fm = have & fast
    ae_h1 = won[fm & h1].sum() / pv[fm & h1].sum()
    s1 = max(0.0, 1 - ae_h1)
    print(f"The fastest beginner: {int(fm.sum()):,} runners Feb 2025 on, A/E {won[fm].sum() / pv[fm].sum():.3f}; first "
          f"half {ae_h1:.3f}, so the first half's shade is {s1:.1%}.\n")
    print("| shade | period | fastest beginners' A/E | winners' log loss | bets | a month | A/E | realised flat ROI | "
          "realised units | corrected BSP per bet (SE) | corrected BSP units | bets dropped (their realised units) | "
          "bets added (their realised units) |\n|" + "---|" * 13)
    for sname, s, pers in [(f"{x_:.0%}", x_, periods) for x_ in SHADES] + \
                          [(f"{s1:.1%} (the first half's)", s1, periods[2:])]:
        ps = shaded(pv, fast, s, race)
        b = R68.margin_bets(t, ps, MARGIN, BAND) & since
        for pname, pm in pers:
            ae = won[fm & pm].sum() / ps[fm & pm].sum()
            lm = have & pm
            ll = V1.ll(ps[lm], won[lm])
            dr, ad = open_bets & ~b & pm, b & ~open_bets & pm
            real = lambda mm: np.where(won[mm] == 1, paid[mm] - 1, -1.0).sum()   # noqa: E731
            print(f"| {sname} | {pname} | {ae:.3f} | {ll:.4f} | {R67.cells(t, tq, b & pm, paid, R67.months_in(t, pm))} "
                  f"| {int(dr.sum()):,} ({real(dr):+,.1f}) | {int(ad.sum()):,} ({real(ad):+,.1f}) |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "round 90"))
