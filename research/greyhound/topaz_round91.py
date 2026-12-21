"""Round 91 (Test 113): the open model on another state's own races (21 Dec 2026, founder: "Just got approved for
other states"; GRV approved our Topaz access for SA, Tasmania and WA that morning)

Test 112 found TAB's first price as soft in every state as in Victoria, with no model. This walks the open model
(Test 98, round 79) on one state's races, the way it was walked on Victoria's, with two changes the data forces:

  - ours with Isolynx is stood in by ours. Our Isolynx pull is Victoria's, so the state's walk of ours (no Isolynx)
    is named in both places (WALK_CACHE_USE and WALK_ISO_USE). Run on Victoria with Victoria's walk without Isolynx
    in both places, the same script says what losing Isolynx costs, so the states are read against a like-for-like
    Victoria.
  - TAB's prices come from the all-states Betwatch pull (gh topaz betwatch=australia: betwatch_AU_G files through
    BETWATCH_GLOB), joined to the state's runners by date and name as Victoria's are.

Everything else is Test 98's: the base walk's settings (the env input, as the 12 Dec rebuild: WALK_GRV_RATING,
WALK_RELIABLE, WALK_LEAD, WALK_SP_WEIGHT=0.5, WALK_TRACK, WALK_REFIT_EVERY=6, WALK_TO=2026-11-13), the label (BSP
corrected, fitted May 2023 to Jan 2025), TAB's first book as the offset, the inputs known on a live morning, the
refits, scored February 2025 on. The bets are the live rule's: the 2-point margin at TAB's first price after its
deduction, our fair price under $15, a quarter of Kelly capped at 5% of the bank, in units of 1.87% of the bank (Test
98's average bet, the live tracker's unit), and in dollars at $50 a unit.

Stated before the run: the walk, its distance to BSP and winners' log loss beside TAB's first book; the quarter-Kelly
bets by the corrected BSP and realised, Feb 2025 on and by half, and by three months; the 2-point margin flat. The
fit is saved in the walk cache as corr_r91_<STATE> (race, dog and our price only).

    ROUND91_STATE=SA                (the label for the saved fit; the runs in DIR are the state's)
    ROUND91_WALK=<signature>        (optional: a saved walk of ours to read by name; else walked and saved under its
                                     signature, which is printed)
    python research/greyhound/topaz_round91.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_round50 as R50       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round64 as R64       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round70 as R70       # noqa: E402
import topaz_round73 as R73       # noqa: E402
import topaz_round79 as R79       # noqa: E402
import topaz_v1 as V1             # noqa: E402
import topaz_walk as W            # noqa: E402

UNIT_SHARE = 0.0187               # Test 98's average quarter-Kelly bet, the live tracker's unit
DOLLARS = 50.0                    # founder, 20 Dec 2026: backtests at $50 a unit


def ours_walk(d: str, t0: float) -> str:
    """The name of the state's walk of ours (no Isolynx): ROUND91_WALK if given, else walked (or read) under its
    signature and saved in the walk cache. Empty when it could not be saved."""
    name = os.environ.get("ROUND91_WALK", "").strip()
    if name:
        print(f"Ours: the saved walk {name}, named\n")
        return name
    os.environ.pop("WALK_CACHE_USE", None)
    df, num, rel, note = R50.base(d)
    print(note)
    first = pd.Period(R50.FIRST, "M")
    sig = W.walk_signature(df, num, rel, first, 6)
    print(f"\nRunners: {len(df):,}; inputs: {len(num)}; {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    df, log = W.walk_cached(df, num, rel, first, t0, 6)
    for m, s in log:
        if "priced by" not in s:
            print(f"- {m}: {s}")
    if any("time guard" in s for _, s in log):
        print("\nOurs: NOT saved (the time guard stopped it)")
        return ""
    print(f"\nOurs walked and saved as {sig}: {int(df.p_a.notna().sum()):,} runners priced. "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    return sig


def dollars(units: float) -> str:
    return f"{'+' if units >= 0 else '-'}${abs(units) * DOLLARS:,.0f}"


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    state = os.environ.get("ROUND91_STATE", "").strip().upper() or "STATE"
    bdir = os.environ.get("BETWATCH_DIR", "")
    print(f"# {label}: round 91, the open model on {state}'s own races\n")
    if not bdir or not os.path.isdir(bdir):
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    if not os.environ.get("WALK_CACHE_DIR", ""):
        print("No WALK_CACHE_DIR: the walk of ours could not be saved or named, so nothing is run")
        return 1
    print(f"Betwatch files read: {os.environ.get('BETWATCH_GLOB', 'betwatch_VIC_G_*.json.gz')}, "
          f"{len(list(Path(bdir).glob(os.environ.get('BETWATCH_GLOB', 'betwatch_VIC_G_*.json.gz'))))} months\n")

    print("## 1. Ours, walked forward on this state's races (no Isolynx)\n")
    name = ours_walk(d, t0)
    if not name:
        return 1
    os.environ["WALK_CACHE_USE"] = name
    os.environ["WALK_ISO_USE"] = name               # ours stands in for ours with Isolynx

    print("## 2. The open model's inputs, at TAB's first price\n")
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    keep, drop = R79.live_inputs(inputs)
    race, dates = R.race_id.values, R.date.values.astype("datetime64[ns]")
    ran = x.is_ran.astype(bool).values
    yr = pd.Series(pd.to_datetime(R.date.values).year)
    print(f"Runners that ran at TAB's first price: {len(R):,} in {R.race_id.nunique():,} races, "
          f"{pd.to_datetime(R.date).min():%b %Y} to {pd.to_datetime(R.date).max():%b %Y}; by year: "
          + ", ".join(f"{y} {n:,} races" for y, n in R.groupby(yr.values).race_id.nunique().items()) + "\n")
    print(f"Inputs: {len(inputs)}; known on the morning: {len(keep)}; dropped as BSP-based: {len(drop)}. "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in.\n")

    print("## 3. The open model, walked\n")
    p, log, share = R70.walk_faster(R.assign(off=off_tab), XR[keep], q, use)
    print("; ".join(log) + "\n")
    print("Its inputs by share of gain: " + ", ".join(f"{k} {v:.1%}" for k, v in share.head(20).items()) + "\n")

    clean = (R.n_later.fillna(0).values == 0)
    ok = use & clean & (dates >= np.datetime64(R64.SPLIT)) & np.isfinite(p)
    if not ok.any():
        print("No clean races with a BSP from February 2025: nothing to score")
        return 1
    tab_d = R64.distance(tab[ok], q[ok], race[ok])
    dd = R64.distance(p[ok], q[ok], race[ok])
    print(f"## 4. Distance to BSP, Feb 2025 on, clean races ({int(ok.sum()):,} runners)\n\n| price | distance to BSP "
          "(thousandths) | of TAB's distance closed | winners' log loss |\n|---|---|---|---|")
    print(f"| TAB's first book | {tab_d:.2f} | | {V1.ll(tab[ok], R.won.values[ok]):.4f} |")
    print(f"| the open model | {dd:.2f} | {1 - dd / tab_d:+.1%} | {V1.ll(p[ok], R.won.values[ok]):.4f} |\n")

    s_tab = pd.Series(R.p_book.values).groupby(race).transform("sum").values
    x["c_v"] = x.p_book
    x.loc[R["index"].values, "c_v"] = p * s_tab
    cdir = os.environ.get("WALK_CACHE_DIR", "")
    Path(cdir).mkdir(parents=True, exist_ok=True)
    x.loc[ran, ["race_id", "dog", "c_v"]].to_csv(Path(cdir) / f"corr_r91_{state}.csv.gz", index=False,
                                                 float_format="%.9g")
    t = x[ran].reset_index(drop=True)
    t["c_v"] = x.c_v.values[ran]
    t["q_bsp"], _ = R58.corrected_bsp(t)
    tq = t.assign(p_bsp=t.q_bsp)
    paid = R68.paid_price(t)
    pm = R67.model_chance(t, "c_v")
    bets = R68.margin_bets(t, pm, 0.02)
    u = R73.raw_kelly(pm, paid) / UNIT_SHARE
    m = bets & (u > 0)
    periods = [("Feb 2025 on", R63.SINCE, None)] + R63.HALVES

    print("## 5. The live rule: the 2-point margin, fair under $15, a quarter of Kelly in units of 1.87% of the bank\n")
    print("| period | bets | units staked | corrected BSP per unit staked (SE) | corrected BSP units | realised units | "
          "luck in the realised units (SD) | deepest fall, realised | losing months |\n|" + "---|" * 9)
    for pname, lo, hi in periods:
        per = R63.R36.in_period(t, lo, hi)
        print(f"| {pname} | " + R73.kelly_row(t, tq, m & per, paid, u) + " |")
    since = R63.R36.in_period(t, R63.SINCE, None)
    s = R68.staked(tq, m & since, paid, u)
    if s["n"]:
        months = R67.months_in(t, since)
        print(f"\nFeb 2025 on, at ${DOLLARS:.0f} a unit: {s['n']:,} bets ({s['n'] / months:.0f} a month), "
              f"{s['staked']:,.0f} units staked (${s['staked'] * DOLLARS:,.0f}); by the corrected BSP "
              f"{s['units']:+,.1f} units ({dollars(s['units'])}, {s['units'] / months:+.1f} a month); realised "
              f"{s['real']:+,.1f} units ({dollars(s['real'])}), {s['real'] / s['staked']:+.1%} on turnover.\n")

    print("## 6. By three months: bets, corrected BSP units / realised units\n")
    print("| three months | bets | corrected BSP / realised |\n|---|---|---|")
    for bname, lo, hi in R68.blocks(R63.SINCE, None):
        per = R63.R36.in_period(t, lo, hi)
        s = R68.staked(tq, m & per, paid, u)
        print(f"| {bname} | {s['n'] if s['n'] else 0:,} | "
              + (f"{s['units']:+,.1f} / {s['real']:+,.1f} |" if s["n"] else "no BSP yet |"))

    print("\n## 7. The same bets flat, one unit each\n")
    print("| period | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | "
          "corrected BSP units |\n|" + "---|" * 8)
    for pname, lo, hi in periods:
        per = R63.R36.in_period(t, lo, hi)
        print(f"| {pname} | " + R67.cells(t, tq, bets & per, paid, R67.months_in(t, per)) + " |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 91"))
