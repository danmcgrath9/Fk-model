"""Round 87: the open model's bets doubled up (12 Dec 2026, from the list of new ways to win the founder approved: "Yeah
check each way")

Two bets that each return +15% a unit staked return about +32% as a fixed-odds double (1.15 x 1.15), when the races
are different and the outcomes independent. TAB pays a fixed-odds multi at the product of the legs' prices, each leg
after its own deduction. The cost is the swings: a double needs both to win.

Stated before the run. The open model's bets (Test 98's fit, corr_r79, read from the walk cache: round 86 saves it), the
2-point margin, fair price under $15, February 2025 to 12 November 2026, at TAB's first price after its deduction.
Within a day, in race order, each bet is joined with the next bet in a different race:

  - singles: every bet alone, 1 unit each (the baseline)
  - doubles: the day's bets in pairs (an odd one out stays a single)
  - trebles: the day's bets in threes (what is left over stays as a double or a single)

For each: tickets, units staked, the corrected BSP's return a unit staked (the product of the legs' corrected BSP
chances times the price, less 1) with its standard error, realised units, the share of tickets that won, the longest
losing run, the deepest fall and losing months, flat. Then a bank of 100 staked a quarter of Kelly on each ticket's own
model chance (capped at 5% of the bank, as the card), tickets in date and race order: the bank at the end and its
deepest fall. Bets on one day are staked one after another, not at once, which flatters every scheme a little and each
the same.

    python research/greyhound/topaz_round87.py DIR LABEL   (BETWATCH_DIR, ISOLYNX_DIR, WALK_CACHE_USE, WALK_ISO_USE)

Counts, sums and rates only: no race, dog or price is printed.
"""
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

TAG = "r79"


def tickets(day: np.ndarray, race: np.ndarray, idx: np.ndarray, size: int) -> list:
    """The day's bets (row indices idx, already in date and race order) in groups of `size`, each leg in a different
    race; whatever is left at the end of a day stays as a smaller ticket."""
    out = []
    for d in pd.unique(day[idx]):
        rows = list(idx[day[idx] == d])
        while rows:
            leg = [rows.pop(0)]
            j = 0
            while len(leg) < size and j < len(rows):
                if race[rows[j]] not in {race[k] for k in leg}:
                    leg.append(rows.pop(j))
                else:
                    j += 1
            out.append(leg)
    return out


def judge(tks: list, paid, q, pm, won, month) -> dict:
    """Flat 1 unit a ticket, and a bank of 100 at a quarter Kelly on the ticket's model chance (capped)."""
    pr = np.array([np.prod(paid[k]) for k in tks])
    qq = np.array([np.prod(q[k]) for k in tks])
    pp = np.array([np.prod(pm[k]) for k in tks])
    hit = np.array([bool(np.all(won[k] == 1)) for k in tks])
    real = np.where(hit, pr - 1, -1.0)
    ok = np.isfinite(qq)
    ev = qq[ok] * pr[ok] - 1
    cum = np.cumsum(real)
    fall = float(np.max(np.maximum.accumulate(np.r_[0, cum]) - np.r_[0, cum]))
    run = best = 0
    for h in hit:
        run = 0 if h else run + 1
        best = max(best, run)
    mon = pd.Series(real).groupby(np.array([month[k[0]] for k in tks])).sum()
    bank, peak, worst = 100.0, 100.0, 0.0
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.clip(np.nan_to_num(R67.KELLY * (pr * pp - 1) / (pr - 1)), 0, R67.CAP)
    for fi, h, p in zip(f, hit, pr):
        stake = bank * fi
        bank += stake * (p - 1) if h else -stake
        peak = max(peak, bank)
        worst = max(worst, 1 - bank / peak)
    legs = np.array([len(k) for k in tks])
    return dict(n=len(tks), legs=legs, staked=float(len(tks)), ev=float(ev.mean()) if ok.any() else np.nan,
                se=float(ev.std(ddof=1) / np.sqrt(ok.sum())) if ok.sum() > 1 else np.nan, ev_units=float(ev.sum()),
                real=float(real.sum()), hit=float(hit.mean()), run=best, fall=fall,
                lose=f"{int((mon < 0).sum())} of {len(mon)}", bank=bank, worst=worst)


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    print(f"# {label}: round 87, the open model's bets doubled up\n")
    if not os.path.isdir(os.environ.get("BETWATCH_DIR", "")):
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, TAG, "c_v"):
        print(f"Test 98's fit (corr_{TAG}) is not in the walk cache: run round 86 first")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    paid = R68.paid_price(t)
    pv = R67.model_chance(t, "c_v")
    since = R63.R36.in_period(t, R63.SINCE, None)
    bet = R68.margin_bets(t, pv, 0.02) & since
    won = t.won.values.astype(float)
    qb = t.q_bsp.values.astype(float)
    day = pd.to_datetime(t.date.values).normalize().values
    race = t.race_id.values
    month = pd.to_datetime(t.date.values).to_period("M").astype(str).values
    order = np.lexsort((race, day))
    idx = order[bet[order]]
    print(f"The open model's bets, the 2-point margin, fair price under $15, Feb 2025 on: {len(idx):,} on "
          f"{len(pd.unique(day[idx])):,} days ({(time.monotonic() - t0) / 60:.0f} minutes in)\n")
    print("| tickets | legs (1 / 2 / 3) | units staked, flat | corrected BSP a unit staked (SE) | corrected BSP units | "
          "realised units | tickets that won | longest losing run | deepest fall, flat | losing months | bank of 100 at "
          "a quarter Kelly, at the end | its deepest fall |\n|" + "---|" * 12)
    for name, size in (("singles", 1), ("doubles", 2), ("trebles", 3)):
        j = judge(tickets(day, race, idx, size), paid, qb, pv, won, month)
        legs = " / ".join(f"{int((j['legs'] == k).sum()):,}" for k in (1, 2, 3))
        print(f"| {name}: {j['n']:,} | {legs} | {j['staked']:,.0f} | {j['ev']:+.1%} ({j['se']:.1%}) | "
              f"{j['ev_units']:+,.1f} | {j['real']:+,.1f} | {j['hit']:.1%} | {j['run']} | {j['fall']:.1f} | {j['lose']} | "
              f"{j['bank']:,.0f} | {j['worst']:.0%} |")
    print("\nEach half, doubles against singles (corrected BSP a unit staked / realised units / bank of 100 at the end):\n")
    print("| period | singles | doubles |\n|---|---|---|")
    for pname, lo, hi in R63.HALVES:
        per = R63.R36.in_period(t, lo, hi)
        ih = idx[per[idx]]
        cells = []
        for size in (1, 2):
            j = judge(tickets(day, race, ih, size), paid, qb, pv, won, month)
            cells.append(f"{j['ev']:+.1%} / {j['real']:+,.1f} / {j['bank']:,.0f}")
        print(f"| {pname} | " + " | ".join(cells) + " |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 87")
