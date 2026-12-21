"""Round 93 (Test 118): rules on Betfair, for an API key (21 Dec 2026, founder: "I'd love to find some rules based on
betfair SP like laying drifters etc that I could give you the API Key and we make a profit ... see if anything sticks
like 1.6x drifting our price lay").

What is already known (Tests 1, 7, 25): BSP is fair from $1 to $21; no structural or weak-model angle backs or lays at
BSP after 8% commission; and BSP prices the drift (a dog that drifts on Betfair wins what its BSP says). What had not
been tested: the OPEN MODEL's price (Test 98, out of sample from Feb 2025, saved by round 91) against Betfair, and
orders that rest on Betfair at our price and are only filled when the exchange trades through them.

Every rule is stated here before the run. Our price is 1 / the open model's chance (known minutes after TAB's open).
Betfair's free files give, per runner: BSP, the highest and lowest price matched before the off, and the average
price matched before the off (volume weighted). Betwatch gives TAB's first price and its last before the jump.

  A. At BSP, when BSP is at least k x our price (the market has drifted past our price): back it, and lay it. The
     founder's rule is the lay at k = 1.6.
  B. At BSP, when BSP is at most our price / k (the market is shorter than us): back it, and lay it.
  C. At BSP, when TAB's last price is at least k x TAB's first (a TAB drifter), and when it is at most first / k (a
     TAB firmer): back and lay. Known a minute before the jump, so it can be sent as a bet at BSP.
  D. At BSP, when BSP is at least k x TAB's first price, and at most first / k: back and lay. (Needs the projected
     BSP at the jump.)
  E. Orders resting at our price: a back order at k x our price, counted as filled when the highest price matched
     before the off reached it; a lay order at our price / k, filled when the lowest price matched reached it. Filled
     at the order's price, not the extreme. This is the most a resting order could have got: the files do not say
     how much money traded at the extreme, or whether it traded before our price existed.
  F. At the average price matched before the off: back when it is at least k x our price, lay when it is at most our
     price / k, and the founder's lay when it is at least 1.6 x our price. What a bet taken at the going Betfair
     price in the last minutes gets.

A back wins (price - 1) less 8% commission, or loses 1. A lay (the backer's stake is 1) wins 1 less 8%, or loses
(price - 1). Shown per unit of the backer's stake, and for lays on the money at risk as well. A rule passes when it
is positive after commission in BOTH halves (Feb 2025 to Jan 2026, Feb 2026 on) on at least 200 bets a half; t is the
whole period's return over its standard error, and with 288 cells tried a pass needs a t well over 3 to be more than
chance (on made-up prices with no edge in them, a handful of cells pass by luck alone).

    ROUND93_FIT=r91_VIC  WALK_CACHE_USE / WALK_ISO_USE = the walk the fit was saved on
    python research/greyhound/topaz_round93.py DIR LABEL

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
import gbm_v0                     # noqa: E402
import topaz_round12 as R12       # noqa: E402
import topaz_round51 as R51       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round65 as R65       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_v1 as V1             # noqa: E402

COMM = 0.08
MIN, MAX = "WIN_PREPLAY_MIN_PRICE_TAKEN", "WIN_PREPLAY_MAX_PRICE_TAKEN"
WAP, VOL, BVOL = "WIN_PREPLAY_WEIGHTED_AVERAGE_PRICE_TAKEN", "WIN_PREPLAY_VOLUME", "WIN_BSP_VOLUME"
EXTRA = ["WIN_BSP", MIN, MAX, WAP, VOL, BVOL]
BANDS = [("under $15", 1.0, 15.0), ("under $6", 1.0, 6.0), ("$6 to $15", 6.0, 15.0), ("$15 to $40", 15.0, 40.0)]
RATIO_BANDS = [0.0, 0.5, 0.7, 0.85, 1.0, 1.2, 1.6, 2.5, np.inf]
MIN_BETS = 200          # a pass needs this many bets in each half: 5 bets that all lost is not a rule
TRIED, PASSED = [0], []


def real(side: str, won: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Each bet's return per unit of the backer's stake after commission."""
    if side == "back":
        return np.where(won == 1, (p - 1) * (1 - COMM), -1.0)
    return np.where(won == 1, -(p - 1), 1 - COMM)


def implied(side: str, q: np.ndarray, p: np.ndarray) -> np.ndarray:
    """The same return if the corrected BSP's chance q were the truth."""
    if side == "back":
        return q * (p - 1) * (1 - COMM) - (1 - q)
    return (1 - q) * (1 - COMM) - q * (p - 1)


def rule(name: str, side: str, m: np.ndarray, p: np.ndarray, won: np.ndarray, q: np.ndarray, halves: list,
         says: bool = False) -> str:
    """rule | side | bets 1st / 2nd | mean price | A/E against corrected BSP | after commission per unit | t | BSP says
    per unit (orders away from BSP only) | on the money at risk (lays) | both halves"""
    m = m & np.isfinite(p) & (p > 1) & np.isfinite(q)
    TRIED[0] += 1
    cells, rois = {"n": [], "ae": [], "roi": [], "ev": [], "risk": []}, []
    for h in halves:
        mm = m & h
        n = int(mm.sum())
        cells["n"].append(f"{n:,}")
        if not n:
            for k in ("ae", "roi", "ev", "risk"):
                cells[k].append("")
            rois.append(np.nan)
            continue
        r = real(side, won[mm], p[mm])
        rois.append(r.mean())
        cells["ae"].append(f"{won[mm].sum() / q[mm].sum():.3f}")
        cells["roi"].append(f"{r.mean():+.1%}")
        cells["ev"].append(f"{implied(side, q[mm], p[mm]).mean():+.1%}" if says else "")
        cells["risk"].append(f"{r.sum() / (p[mm] - 1).sum():+.2%}" if side == "lay" else "")
    n = int(m.sum())
    if n > 1:
        r = real(side, won[m], p[m])
        sd = r.std(ddof=1)
        t = r.mean() / (sd / np.sqrt(n)) if sd > 1e-9 else np.nan
    else:
        t = np.nan
    ok = all(np.isfinite(v) and v > 0 for v in rois) and all((m & h).sum() >= MIN_BETS for h in halves)
    if ok:
        PASSED.append((name, side, n, float(np.mean(rois)), float(t)))
    j = lambda k: " / ".join(cells[k]) if any(cells[k]) else ""      # noqa: E731
    return (f"| {name} | {side} | {j('n')} | {'$' + format(p[m].mean(), '.2f') if n else ''} | {j('ae')} | {j('roi')} | "
            f"{t:+.1f} | {j('ev')} | {j('risk')} | {'yes' if ok else 'no'} |")


HEAD = ("| rule | side | bets (1st / 2nd half) | mean price | A/E against corrected BSP (1st / 2nd) | after 8% commission, "
        "per unit (1st / 2nd) | t | corrected BSP says, per unit (1st / 2nd) | on the money at risk (1st / 2nd) | both "
        "halves |\n|" + "---|" * 10)


def banded(title: str, sel: np.ndarray, band_on: np.ndarray, p: np.ndarray, won, q, halves, sides=("back", "lay"),
           says: bool = False):
    for side in sides:
        for bname, lo, hi in BANDS:
            print(rule(f"{title}, {bname}", side, sel & (band_on >= lo) & (band_on < hi), p, won, q, halves, says))


def ratio_table(title: str, r: np.ndarray, won: np.ndarray, q_raw: np.ndarray, q: np.ndarray, halves: list):
    print(f"| {title} | runners | winners | A/E against raw BSP (1st / 2nd) | A/E against corrected BSP (1st / 2nd) |\n"
          "|---|---|---|---|---|")
    ok = np.isfinite(r) & np.isfinite(q) & np.isfinite(q_raw)
    for a, b in zip(RATIO_BANDS[:-1], RATIO_BANDS[1:]):
        m = ok & (r >= a) & (r < b)
        if m.sum() < 200:
            continue
        ae = lambda qq: " / ".join(f"{won[m & h].sum() / qq[m & h].sum():.3f}" if (m & h).any() else ""    # noqa: E731
                                   for h in halves)
        nm = f"{a:g}x to {b:g}x" if np.isfinite(b) else f"{a:g}x or more"
        print(f"| {nm} | {int(m.sum()):,} | {int(won[m].sum()):,} | {ae(q_raw)} | {ae(q)} |")
    print()


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    tag = os.environ.get("ROUND93_FIT", "r91_VIC").strip()
    print(f"# {label}: round 93, rules on Betfair (fit {tag}, {COMM:.0%} commission)\n")
    bdir = os.environ.get("BETWATCH_DIR", "")
    if not bdir:
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    x, R, XR, q_lab, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, tag, "c_v"):
        print(f"corr_{tag} is not in the walk cache: nothing to test")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    t["pm"] = R67.model_chance(t, "c_v")
    t = t.drop(columns=[c for c in EXTRA + ["_dn"] if c in t])
    n0 = len(t)
    R12.EXTRA[:] = EXTRA
    t, have = R12.add_betfair_extra(t)
    assert len(t) == n0, "Betfair's file duplicated runners"
    for c in EXTRA:
        if c not in t:
            t[c] = np.nan
    t["_dn"] = gbm_v0.norm_name(t.dog_name.fillna(""))
    t["_date"] = pd.to_datetime(t.date.values)
    bw = R65.tab_and_books(bdir)
    if len(bw):
        t = t.merge(bw[["date", "_dn", "tab_last"]].rename(columns={"date": "_date"}), on=["_date", "_dn"], how="left")
    else:
        t["tab_last"] = np.nan
    assert len(t) == n0, "Betwatch duplicated runners"

    since = R63.R36.in_period(t, R63.SINCE, None)
    halves = [R63.R36.in_period(t, lo, hi) for _, lo, hi in R63.HALVES]
    won = t.won.values.astype(float)
    q, q_raw = t.q_bsp.values.astype(float), t.p_bsp.values.astype(float)
    pm = t.pm.values.astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ours = np.where(pm > 0, 1 / pm, np.nan)
    B = t.WIN_BSP.where(t.WIN_BSP > 1).values.astype(float)
    hi, lo = t[MAX].where(t[MAX] > 1).values.astype(float), t[MIN].where(t[MIN] > 1).values.astype(float)
    wap = t[WAP].where(t[WAP] > 1).values.astype(float)
    t0p = t.price.where(t.price > 1).values.astype(float)
    t1p = t.tab_last.where(t.tab_last > 1).values.astype(float)
    base = since & np.isfinite(q) & np.isfinite(ours) & np.isfinite(B)
    print(f"Runners that ran at TAB's first price from {R63.SINCE}: {int(since.sum()):,}; with BSP, the corrected BSP and "
          f"our price: {int(base.sum()):,} in {t.race_id[base].nunique():,} races; of them with a price matched before "
          f"the off {int((base & np.isfinite(hi) & np.isfinite(lo)).sum()):,}, with an average matched price "
          f"{int((base & np.isfinite(wap)).sum()):,}, with TAB's last price {int((base & np.isfinite(t1p)).sum()):,}. "
          f"Betfair columns read: {', '.join(have)}. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    for c, what in ((VOL, "matched before the off"), (BVOL, "matched at BSP")):
        v = t[c].values.astype(float)[base]
        if np.isfinite(v).any():
            per_race = pd.Series(v).groupby(t.race_id.values[base]).sum()
            print(f"Money {what}: a median ${np.nanmedian(v):,.0f} a runner, ${per_race.median():,.0f} a race "
                  f"(a quarter of races under ${per_race.quantile(0.25):,.0f}).")
    print()

    print("## 1. Does anything we know say what BSP does not?\n")
    full = pd.Series(base).groupby(t.race_id.values).transform("all").values
    tt = t.assign(pm=np.where(base, pm, np.nan))
    for (fname, flo, fhi), (aname, alo, ahi) in ((R63.HALVES[0], R63.HALVES[1]), (R63.HALVES[1], R63.HALVES[0])):
        try:
            w = R51.fit_weights(tt[full], ["p_bsp", "pm"], flo, fhi or "2100-01-01")
            app = full & R63.R36.in_period(t, alo, ahi)
            pb = R51.apply_weights(tt[app], ["p_bsp", "pm"], w).values
            wa = won[app]
            print(f"BSP blended with our price, weights fitted on {fname} (BSP {w[0]:.3f}, ours {w[1]:.3f}), scored on "
                  f"{aname}: winner log loss BSP {V1.ll(q_raw[app], wa):.4f}, corrected BSP {V1.ll(q[app], wa):.4f}, "
                  f"ours {V1.ll(pm[app], wa):.4f}, the blend {V1.ll(pb, wa):.4f} ({int(wa.sum()):,} races).")
        except Exception as e:                           # a blend that cannot be fitted is said, not hidden
            print(f"The blend of BSP and our price could not be fitted on {fname}: {type(e).__name__}")
    print()
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio_table("BSP over our price", np.where(base, B / ours, np.nan), won, q_raw, q, halves)
        ratio_table("TAB's last price over TAB's first", np.where(base, t1p / t0p, np.nan), won, q_raw, q, halves)
        ratio_table("BSP over TAB's first price", np.where(base, B / t0p, np.nan), won, q_raw, q, halves)
        ratio_table("the average price matched before the off over our price", np.where(base, wap / ours, np.nan), won,
                    q_raw, q, halves)
        ratio_table("BSP over the average price matched before the off", np.where(base, B / wap, np.nan), won, q_raw, q,
                    halves)

    print(f"## 2. A and B: bets at BSP against our price\n\n{HEAD}")
    with np.errstate(invalid="ignore"):
        for k in (1.2, 1.4, 1.6, 2.0, 2.5):
            banded(f"A. BSP at least {k:g}x our price", base & (B >= k * ours), B, B, won, q, halves)
        for k in (1.2, 1.4, 1.6, 2.0):
            banded(f"B. BSP at most our price / {k:g}", base & (B <= ours / k), B, B, won, q, halves)

    print(f"\n## 3. C and D: bets at BSP on TAB's move\n\n{HEAD}")
    with np.errstate(invalid="ignore"):
        for k in (1.2, 1.4, 1.6, 2.0):
            banded(f"C. TAB's last price at least {k:g}x its first", base & (t1p >= k * t0p), B, B, won, q, halves)
        for k in (1.2, 1.4, 1.6, 2.0):
            banded(f"C. TAB's last price at most its first / {k:g}", base & (t1p <= t0p / k), B, B, won, q, halves)
        for k in (1.3, 1.6, 2.0):
            banded(f"D. BSP at least {k:g}x TAB's first price", base & (B >= k * t0p), B, B, won, q, halves)
        for k in (1.3, 1.6, 2.0):
            banded(f"D. BSP at most TAB's first price / {k:g}", base & (B <= t0p / k), B, B, won, q, halves)

    print("\n## 4. E: orders resting at our price, filled when Betfair traded through them\n")
    with np.errstate(invalid="ignore"):
        for k in (1.1, 1.2, 1.3, 1.5, 2.0):
            cand = base & np.isfinite(hi) & (k * ours < 1000)
            print(f"A back order at {k:g}x our price: filled on {(cand & (hi >= k * ours)).sum() / max(1, cand.sum()):.0%} "
                  f"of {int(cand.sum()):,} runners with a price matched before the off.")
        for k in (1.1, 1.2, 1.3, 1.5, 2.0):
            cand = base & np.isfinite(lo) & (ours / k > 1.01)
            print(f"A lay order at our price / {k:g}: filled on {(cand & (lo <= ours / k)).sum() / max(1, cand.sum()):.0%} "
                  f"of {int(cand.sum()):,}.")
        print(f"\n{HEAD}")
        for k in (1.1, 1.2, 1.3, 1.5, 2.0):
            P = k * ours
            banded(f"E. back order at {k:g}x our price", base & np.isfinite(hi) & (hi >= P), P, P, won, q, halves,
                   sides=("back",), says=True)
        for k in (1.1, 1.2, 1.3, 1.5, 2.0):
            P = ours / k
            banded(f"E. lay order at our price / {k:g}", base & np.isfinite(lo) & (lo <= P) & (P > 1.01), P, P, won, q,
                   halves, sides=("lay",), says=True)

    print(f"\n## 5. F: at the average price matched before the off\n\n{HEAD}")
    with np.errstate(invalid="ignore"):
        for k in (1.2, 1.4, 1.6, 2.0):
            banded(f"F. average matched price at least {k:g}x our price", base & (wap >= k * ours), wap, wap, won, q,
                   halves, says=True)
        for k in (1.2, 1.4, 1.6, 2.0):
            banded(f"F. average matched price at most our price / {k:g}", base & (wap <= ours / k), wap, wap, won, q,
                   halves, says=True)

    print(f"\n## 6. What passed\n\n{TRIED[0]} cells tried. Positive after commission in both halves, on at least "
          f"{MIN_BETS} bets a half: {len(PASSED)}.\n")
    if PASSED:
        print("| rule | side | bets | return per unit, mean of the halves | t |\n|---|---|---|---|---|")
        for name, side, n, roi, tv in sorted(PASSED, key=lambda v: -v[4] if np.isfinite(v[4]) else 0):
            print(f"| {name} | {side} | {n:,} | {roi:+.1%} | {tv:+.1f} |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 93"))
