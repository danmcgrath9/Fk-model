"""Test 37: Kelly before the open, by several orders a horse (28 Dec 2026).

    python research/harness/bw_ladder.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

Founder: "Im surprised different Kelly stakings don't help us get a better ROI". Test 32 says they do; Test 33 found no way to send one, because an order
carries one stake and is sent before there is a price. But an order also carries a lowest AND a highest price. So a horse's range is cut into steps, each its own
order with its own stake, and TAB's opening price can only be inside one of them. The stake at every price is worked out before the open, the way the range already is
(the rest of the field guessed from our own price and TAB's usual book).

RULES, WRITTEN BEFORE ANY RESULT WAS SEEN
1. The sheet's own bets, 10% edge, the six states now live, only races TAB opened on race morning (Test 34: what the sheet can really get).
2. Every plan stakes the same total. The steps (where they fall and what each stakes) are fitted on the bets of Jul to Dec 2025 only: thirds or halves of the stakes the shape asks for,
   each step staking its own average.
3. A plan replaces flat only as in Test 32: more profit AND more profit per unit of deepest fall in all three of Jul to Dec 2025, the first half of 2026 and the second, with worth at BSP
   not below flat's in 2026. Only plans that can be sent count. If several pass: the most profit per unit of fall in 2026.
What this cannot see: TAB refusing or cutting the bigger stakes, and BetMatic handling more orders. Every bet is filled at the first price. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bw_drift import trained
from bw_early import read, WHEN
from bw_preopen import edges, GRID
from bw_sheet import usable, follow, ranges
from bw_units import LIVE, score, gap, bank, returns

SIX = LIVE + ("SA", "WA")
SHAPES = {"Kelly": lambda e, o: np.clip(e / (o - 1), .002, None), "edge": lambda e, o: np.clip(e, .02, .5)}


def spot(o):
    """The place on the price grid of an opening price."""
    return np.clip(np.searchsorted(GRID, np.asarray(o, float) + 1e-9, side="right") - 1, 0, len(GRID) - 1)


def known(x, w, c, book):
    """Our edge on each runner at every price TAB could open it at, worked out before the open (the same sum as bw_sheet.ranges)."""
    out = np.full((len(x), len(GRID)), np.nan, np.float32); at = np.arange(len(x)); f0, gone, grp = x.p0.clip(1e-4).to_numpy(), x.gone.to_numpy(), x.grp.to_numpy()
    for i in pd.Series(at).groupby(x.race.to_numpy()).indices.values():
        f = f0[i] if gone[i[0]] <= 0 else np.append(f0[i], gone[i[0]]); out[i] = edges(f, f ** c, book, *w[grp[i[0]]])[:len(i)]
    return out


def fit_steps(s, n):
    """Where the steps change and what each stakes, from the 2025 bets' own stakes."""
    cuts = np.quantile(s, np.arange(1, n) / n); k = np.searchsorted(cuts, s, side="right"); return cuts, np.array([s[k == i].mean() for i in range(n)])


def orders(lo, hi, stakes, cuts):
    """How many orders a horse needs: the runs of one step between its lowest and highest price."""
    k = np.searchsorted(cuts, stakes[lo:hi + 1], side="right"); return 1 + int((np.diff(k) != 0).sum())


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"; print(f"# {label}: Test 37, Kelly in steps\n"); R, _ = read(bw_dir); morning = set(R.race[R["when"] == WHEN[0]])
    P, cut, w = trained(bf_dir, bw_dir, label, clock); v, t = (usable(x) for x, _ in P.values()); c, _, book = follow(v); B, O = {}, {}
    for when, x in (("Jul to Dec 2025", v), ("2026", t)):
        lo, hi = ranges(x, w, c, book)[.10].T; x = x.assign(q=P[when][1].reindex(x.index) * (1 - x.late_first / x.bt), lo=lo, hi=hi); E = known(x, w, c, book)
        o = x.lo.notna().to_numpy() & x.state.astype(str).isin(SIX).to_numpy() & x.race.isin(morning).to_numpy(); O[when] = (x[o], E[o])
        i = o & (x.tab_open >= x.lo - 1e-9).to_numpy() & (x.tab_open <= x.hi + 1e-9).to_numpy(); B[when] = x[i].assign(seen=E[i, spot(x.tab_open[i])]).sort_values(["date", "race", "number"])
        if when == "2026":
            b = x[(x.tab_open >= x.lo - 1e-9) & (x.tab_open <= x.hi + 1e-9) & x.state.astype(str).isin(LIVE)]; print(f"\ncheck, four states and any time (Test 32: 2,952 bets, +702): {len(b):,} bets, {returns(b)[0].sum():+,.0f}")
    v5 = B["Jul to Dec 2025"]; PLANS = {"flat (now)": lambda b: np.ones(len(b))}; STEPS = {}
    for n, f in SHAPES.items():
        PLANS[f"{n}, with TAB's price (cannot be sent)"] = lambda b, f=f: f((b.q * b.tab_open - 1).to_numpy(), b.tab_open.to_numpy())
        guess = lambda b, f=f: f(b.seen.to_numpy(float), b.tab_open.to_numpy()); PLANS[f"{n}, a step for every price"] = guess
        for k in (2, 3):
            cuts, pay = fit_steps(guess(v5), k); PLANS[f"{n}, {k} steps"] = lambda b, g=guess, cuts=cuts, pay=pay: pay[np.searchsorted(cuts, g(b), side="right")]; STEPS[f"{n}, {k} steps"] = (f, cuts, pay)
    a = B["2026"]; B["2026, first half"], B["2026, second half"] = a[a.date < cut], a[a.date >= cut]; Z = {k: {n: score(b, f(b)) for n, f in PLANS.items()} for k, b in B.items()}; flat = "flat (now)"
    for k, b in B.items():
        print(f"\n## {k}: {len(b):,} bets, {int(b.won.sum())} winners, {b.date.nunique()} race days {clock()}\n\n| plan | units | return | minus flat (95%) | worth at BSP | deepest fall | profit per unit of fall | worst month | biggest bet |\n|---|---|---|---|---|---|---|---|---|")
        for n, z in Z[k].items():
            l, h = gap(b, z["s"]); print(f"| {n} | {z['u']:+,.0f} | {z['roi']:+.1%} | {l:+.1%} to {h:+.1%} | {z['worth']:+.1%} | {z['down']:.0f} | {z['per']:.1f} | {z['month']:+.0f} | {z['big']:.1f} |")
    print("\n## Rule 3\n"); parts = ("Jul to Dec 2025", "2026, first half", "2026, second half"); ok = []
    for n in STEPS:
        u, d = (sum(Z[k][n][m] > Z[k][flat][m] for k in parts) for m in ("u", "per")); g = Z["2026"][n]["worth"] - Z["2026"][flat]["worth"]; yes = u == d == 3 and g >= 0; ok += [n] * yes
        print(f"- {n}: more profit in {u} of 3, more per unit of fall in {d} of 3, worth {g:+.1%}: {'YES' if yes else 'no'}")
    x, E = O["2026"]; lo, hi = spot(x.lo), spot(x.hi); races = x.race.nunique(); print(f"\n## What it takes, 2026\n\nnow: {len(x) / races:.1f} orders a race\n")
    for n, (f, cuts, pay) in STEPS.items():
        many = [orders(l, h, f(E[i], GRID), cuts) for i, (l, h) in enumerate(zip(lo, hi))]; s = PLANS[n](a); k = len(a) / s.sum()
        print(f"- {n}: {sum(many) / races:.1f} orders a race, at most {max(many)} a horse; stakes at $100 a bet on average: " + ", ".join(f"${100 * k * p:.0f} ({(s == p).mean():.0%} of bets)" for p in pay))
    best = max(ok, key=lambda n: Z["2026"][n]["per"]) if ok else None; print(f"\nchosen: {best or 'none, flat stays'}")
    shown = [flat] + [n for n in (best or "Kelly, 3 steps",)]
    print("\n| 2026 by state | bets, winners | " + " | ".join(f"{n}: units, return" for n in shown) + " |\n|---|---|" + "---|" * len(shown)); r = returns(a)[0]
    for s in SIX:
        m = a.state.astype(str).eq(s).to_numpy(); print(f"| {s} | {m.sum()}, {int(a.won[m].sum())} | " + " | ".join((lambda q: f"{(q * r)[m].sum():+.0f}, {(q * r)[m].sum() / q[m].sum():+.1%}")(Z["2026"][n]["s"]) for n in shown) + " |")
    print("\n| bank for a year, units | return that is real | 5% chance of bust | 1% chance | middle fall | 1 in 20 fall |\n|---|---|---|---|---|---|")
    for n in shown:
        for share in (1, .5):
            need, fall, _ = bank(a, Z["2026"][n]["s"], share); print(f"| {n} | {'all' if share == 1 else 'half'} | {np.quantile(need, .95):.0f} | {np.quantile(need, .99):.0f} | {np.median(fall):.0f} | {np.quantile(fall, .95):.0f} |")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
