"""Test 38: the thoroughbreds' ladder on harness (28 Dec 2026).

    python research/harness/bw_ladder2.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

Founder handed over docs/STAKING_AND_ORDERS.md. Test 37 cut a horse's price range into separate steps, one order each. BetMatic keeps retrying an order whose price is OVER its highest
(docs/BETMATIC_RUNDOWN.md), so a price that moved between two steps could bet both or neither. The thoroughbred ladder has no such hole: every order on a horse has the SAME highest
price and carries only the EXTRA stake its lowest price has earned, so the stakes add up to what the price deserves. This is that ladder with harness's own numbers.

THE LADDER: orders at 1, 1.25, 1.5 and 2 times the horse's lowest price, as far as its highest price. What should be on at each is the shape at the NEXT step's price (the last at its own),
never less than the step before. The shapes: Kelly = edge / (price - 1); root = (sqrt(1 + edge) - 1) / (price - 1), the thoroughbreds' cut-down edge; edge itself, to 50%. The edge at every
price is worked out before the open, with TAB's price already pulling on our chance (bw_sheet's blend, our version of their p^0.82 x t^-0.22).

RULES, WRITTEN BEFORE ANY RESULT WAS SEEN
1. The sheet's own bets: 10% edge, the six live states, races TAB opened on race morning.
2. Same total staked for every plan. No horse gets more than 3 times the average stake; that cap is set on Jul to Dec 2025 and used on 2026.
3. A ladder replaces flat only with more profit AND more profit per unit of deepest fall in all three of Jul to Dec 2025 and the two halves of 2026, and worth at BSP not below flat's in
   2026. If several pass: the best worth at BSP in Jul to Dec 2025, so 2026 does not choose.
4. Fewer orders: the chosen plan (flat if none) with only our 3 shortest runners a race. Reported, not chosen here.
What this cannot see: TAB cutting or refusing bigger stakes, and later orders in a race getting a worse price. Every bet is filled at the first price. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bw_drift import trained
from bw_early import read, WHEN
from bw_ladder import SIX, known, spot
from bw_preopen import GRID
from bw_sheet import usable, follow, ranges
from bw_units import LIVE, score, gap, bank, returns

STEPS, MOST, SMALL = np.array([1, 1.25, 1.5, 2.0]), 3.0, .05
SHAPES = {"Kelly": lambda e, o: np.clip(e, 0, None) / (o - 1), "root": lambda e, o: (np.sqrt(1 + np.clip(e, 0, None)) - 1) / (o - 1), "edge": lambda e, o: np.clip(e, 0, .5)}


def ladder(lo, hi, E, f):
    """What should be on once each step's price is reached (runners x steps), nan past the highest price. Never falls from one step to the next."""
    lo, hi = np.asarray(lo, float)[:, None], np.asarray(hi, float)[:, None]; at = lo * STEPS; nxt = np.minimum(np.column_stack([at[:, 1:], at[:, -1:]]), hi)
    out = f(np.take_along_axis(np.asarray(E, float), spot(nxt), 1), nxt); return np.where(at <= hi + 1e-9, np.maximum.accumulate(out, 1), np.nan)


def on(L, lo, o):
    """What is on when TAB opens at o: the last step reached. A step that does not exist (past the ceiling) adds nothing."""
    k = (np.asarray(lo, float)[:, None] * STEPS <= np.asarray(o, float)[:, None] + 1e-9).sum(1); return np.nanmax(np.where(np.arange(len(STEPS)) < k[:, None], L, np.nan), 1)


def cap(s, most=MOST):
    """The highest stake such that nothing is over `most` times the average stake it leaves."""
    c = s.max()
    for _ in range(200):
        c = most * np.minimum(s, c).mean()
    return c


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"; print(f"# {label}: Test 38, a ladder with one ceiling\n"); R, _ = read(bw_dir); morning = set(R.race[R["when"] == WHEN[0]])
    P, cut, w = trained(bf_dir, bw_dir, label, clock); v, t = (usable(x) for x, _ in P.values()); c, _, book = follow(v); B, O = {}, {}; five = "Jul to Dec 2025"
    for when, x in ((five, v), ("2026", t)):
        lo, hi = ranges(x, w, c, book)[.10].T; x = x.assign(q=P[when][1].reindex(x.index) * (1 - x.late_first / x.bt), lo=lo, hi=hi, rank=x.groupby("race").p0.rank(ascending=False, method="first")); E = known(x, w, c, book)
        o = x.lo.notna().to_numpy() & x.state.astype(str).isin(SIX).to_numpy() & x.race.isin(morning).to_numpy(); x, E = x[o], E[o]
        i = ((x.tab_open >= x.lo - 1e-9) & (x.tab_open <= x.hi + 1e-9)).to_numpy(); O[when] = (x, E); b = x[i]; e = E[i]; s = {n: on(ladder(b.lo, b.hi, e, f), b.lo, b.tab_open) for n, f in SHAPES.items()}
        B[when] = b.assign(**{f"s_{n}": z for n, z in s.items()}).sort_values(["date", "race", "number"])
    caps = {n: cap(B[five][f"s_{n}"].to_numpy()) for n in SHAPES}; flat = "flat (now)"
    PLANS = {flat: lambda b: np.ones(len(b)), **{f"{n} ladder": lambda b, n=n: np.minimum(b[f"s_{n}"].to_numpy(), caps[n]) for n in SHAPES}}
    a = B["2026"]; B["2026, first half"], B["2026, second half"] = a[a.date < cut], a[a.date >= cut]; Z = {k: {n: score(b, f(b)) for n, f in PLANS.items()} for k, b in B.items()}
    for k, b in B.items():
        print(f"\n## {k}: {len(b):,} bets, {int(b.won.sum())} winners, {b.date.nunique()} race days {clock()}\n\n| plan | units | return | minus flat (95%) | worth at BSP | deepest fall | profit per unit of fall | worst month | biggest bet |\n|---|---|---|---|---|---|---|---|---|")
        for n, z in Z[k].items():
            l, h = gap(b, z["s"]); print(f"| {n} | {z['u']:+,.0f} | {z['roi']:+.1%} | {l:+.1%} to {h:+.1%} | {z['worth']:+.1%} | {z['down']:.0f} | {z['per']:.1f} | {z['month']:+.0f} | {z['big']:.1f} |")
    print("\n## Rule 3\n"); parts = (five, "2026, first half", "2026, second half"); ok = []
    for n in PLANS:
        if n != flat:
            u, d = (sum(Z[k][n][m] > Z[k][flat][m] for k in parts) for m in ("u", "per")); g = Z["2026"][n]["worth"] - Z["2026"][flat]["worth"]; yes = bool(u == d == 3 and g >= 0); ok += [n] if yes else []
            print(f"- {n}: more profit in {u} of 3, more per unit of fall in {d} of 3, worth {g:+.1%}: {'YES' if yes else 'no'}")
    best = max(ok, key=lambda n: Z[five][n]["worth"]) if ok else None; print(f"\nchosen: {best or 'none, flat stays'}")
    x, E = O["2026"]; races = x.race.nunique(); k5 = {n: len(B[five]) / PLANS[n](B[five]).sum() for n in PLANS}
    for n in SHAPES:                                              # what the live sheet needs: dollars = unit x scale x min(shape, cap), both set on Jul to Dec 2025 alone
        z = B[five][f"s_{n}"].to_numpy(); print(f"- live, {n}: scale {k5[f'{n} ladder']:.4f}, cap {caps[n]:.4f} (highest seen {z.max():.4f}, average before scaling {z.mean():.4f}, {(z > caps[n]).sum()} of {len(z)} cut by the cap)")
    print(f"\n## What it takes, 2026\n\nnow: {len(x) / races:.1f} orders a race, at most {x.groupby('race').size().max()}\n")
    for n, f in SHAPES.items():
        L = np.minimum(ladder(x.lo, x.hi, E, f), caps[n]) * k5[f"{n} ladder"]; add = np.diff(np.column_stack([np.zeros(len(L)), L]), axis=1); real = np.nan_to_num(add) >= SMALL; m = pd.Series(real.sum(1)).groupby(x.race.to_numpy()).sum(); three = pd.Series(real.sum(1) * (x["rank"].to_numpy() <= 3)).groupby(x.race.to_numpy()).sum()
        s = 100 * k5[f"{n} ladder"] * PLANS[f"{n} ladder"](a); day = pd.Series(s).groupby(a.date.to_numpy()).sum()
        print(f"- {n} ladder: {m.mean():.1f} orders a race, 1 race in 20 over {m.quantile(.95):.0f}, at most {m.max()}; only our 3 shortest: {three.mean():.1f}, 1 in 20 over {three.quantile(.95):.0f}. At $100 on average: 1 in 10 under ${np.quantile(s, .1):.0f}, middle ${np.median(s):.0f}, 1 in 10 over ${np.quantile(s, .9):.0f}, most ${s.max():.0f}; staked a day: middle ${day.median():,.0f}, 1 in 20 over ${day.quantile(.95):,.0f}, most ${day.max():,.0f}")
    day = 100 * a.groupby("date").size(); print(f"- flat $100: staked a day: middle ${day.median():,.0f}, 1 in 20 over ${day.quantile(.95):,.0f}, most ${day.max():,.0f}")
    shown = [flat] + (ok or ["root ladder"]); r, val = returns(a)
    print("\n| 2026 by state | bets, winners | " + " | ".join(f"{n}: units, return" for n in shown) + " |\n|---|---|" + "---|" * len(shown))
    for s in SIX:
        m = a.state.astype(str).eq(s).to_numpy(); print(f"| {s} | {m.sum()}, {int(a.won[m].sum())} | " + " | ".join((lambda q: f"{(q * r)[m].sum():+.0f}, {(q * r)[m].sum() / q[m].sum():+.1%}")(Z["2026"][n]["s"]) for n in shown) + " |")
    print("\n## Only our 3 shortest runners a race, 2026 (stakes as above, not made up to the same total)\n\n| plan | bets, winners | units | return | worth at BSP | share of all profit |\n|---|---|---|---|---|---|"); m = (a["rank"] <= 3).to_numpy()
    for n in shown:
        q = Z["2026"][n]["s"]; g = m & np.isfinite(val); print(f"| {n} | {m.sum():,}, {int(a.won[m].sum())} | {(q * r)[m].sum():+,.0f} | {(q * r)[m].sum() / q[m].sum():+.1%} | {(q * val)[g].sum() / q[g].sum():+.1%} | {(q * r)[m].sum() / (q * r).sum():.0%} |")
    print("\n## Are the chances honest? 2026 bets, our chance with TAB's price in it\n\n| we said | bets | said | won |\n|---|---|---|---|"); z = pd.cut(a.q, [0, .1, .2, .3, .4, .5, 1])
    for k, g in a.groupby(z, observed=True):
        print(f"| {k.left:.0%} to {k.right:.0%} | {len(g)} | {g.q.mean():.1%} | {g.won.mean():.1%} |")
    print("\n| bank for a year, units | return that is real | 5% chance of bust | 1% chance | middle fall | 1 in 20 fall |\n|---|---|---|---|---|---|")
    for n in shown:
        for share in (1, .5):
            need, fall, _ = bank(a, Z["2026"][n]["s"], share); print(f"| {n} | {'all' if share == 1 else 'half'} | {np.quantile(need, .95):.0f} | {np.quantile(need, .99):.0f} | {np.median(fall):.0f} | {np.quantile(fall, .95):.0f} |")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
