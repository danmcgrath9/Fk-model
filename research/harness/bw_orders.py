"""Test 33: stakes an order can carry BEFORE TAB opens, and leaving out the orders that hardly ever fire (26 Dec 2026).

    python research/harness/bw_orders.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

After Test 32: Kelly's shape and staking by edge beat a flat stake, but both need TAB's price, and a sheet order is sent before there is one. And on the
first real day BetMatic took 30 to 75 seconds to get to a bet, with 77 of 90 orders coming to nothing: a horse at $2.60 was $2.20 by the time its turn came.
(Corrected the same morning from the bot's own log: those seconds were TAB's page still showing no price, not a queue. See the audit in docs/HARNESS_PHASE1.md.)

RULES, WRITTEN BEFORE ANY RESULT WAS SEEN
1. Everything fitted (the stake's shape, how far TAB's open strays from its usual price) is fitted on Jul to Dec 2025 and judged on 2026 only.
2. A stake plan replaces flat only if it beats flat on profit AND profit per unit of deepest fall in both halves of 2026, with worth at BSP not below flat's.
3. Orders are left out by the lowest chance of firing first. The cut chosen is the one leaving out most orders that keeps 97% of flat's 2025 profit AND 97% of
   its 2025 worth; 2026 then says whether that held.
Every order is filled at the first price here, so the speed gained is not in the figures. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bw_drift import trained
from bw_sheet import usable, follow, ranges
from bw_units import LIVE, score, gap, returns

CUTS = (0, .01, .02, .03, .05, .08, .12)


def usual(x, c, book):
    """The price TAB would usually open each runner at, from our own price alone."""
    s = x.p0.clip(1e-4) ** c; return 1 / (book * s / s.groupby(x.race).transform("sum"))


def normal(z):
    from math import erf
    return np.array([.5 * (1 + erf(v / 2 ** .5)) for v in np.asarray(z, float)])


def chance(lo, hi, typ, mu, sd):
    """The chance TAB opens inside the order's range."""
    f = lambda o: normal((np.log(o / typ) - mu) / sd); return np.where(np.isfinite(lo), f(np.nan_to_num(hi, nan=2.0)) - f(np.nan_to_num(lo, nan=2.0)), 0.0)


def shape(b):
    """What an order knows: our chance, and how far its lowest price sits above TAB's usual one."""
    return np.column_stack([np.ones(len(b)), np.log(b.p0.clip(1e-4)), np.log(b.lo / b.typ), np.log(b.p0.clip(1e-4)) ** 2])


def fitted(b, y):
    """A stake guessed before the open: the average of what the plan would have staked, given what the order knows (least squares on 2025)."""
    w, *_ = np.linalg.lstsq(shape(b), y, rcond=None); low = np.quantile(y, .05); return lambda z: np.clip(shape(z) @ w, max(low, 1e-3), None)


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 33, what an order can carry\n"); P, cut, w = trained(bf_dir, bw_dir, label, clock); v, t = (usable(x) for x, _ in P.values()); c, _, book = follow(v); O, B = {}, {}; mu = sd = None
    for when, x in (("2025", v), ("2026", t)):
        lo, hi = ranges(x, w, c, book)[.10].T; st = P["Jul to Dec 2025" if when == "2025" else when][1].reindex(x.index); x = x.assign(q=st * (1 - x.late_first / x.bt), lo=lo, hi=hi, typ=usual(x, c, book)); x = x[x.state.astype(str).isin(LIVE)]
        if mu is None:
            e = np.log(x.tab_open / x.typ); mu, sd = float(e.mean()), float(e.std())
        o = x[x.lo.notna()]; o = o.assign(fire=chance(o.lo.to_numpy(), o.hi.to_numpy(), o.typ.to_numpy(), mu, sd)); O[when] = o; B[when] = o[(o.tab_open >= o.lo - 1e-9) & (o.tab_open <= o.hi + 1e-9)].sort_values(["date", "race", "number"])
    v, a = B["2025"], B["2026"]; print(f"TAB's open against its usual price: middle {np.exp(mu):.2f} x, spread {sd:.2f}\n")
    kelly = lambda b: np.clip((b.q * b.tab_open - 1) / (b.tab_open - 1), .002, None).to_numpy(); edge = lambda b: np.clip(b.q * b.tab_open - 1, .02, .5).to_numpy()
    S = {"flat (now)": lambda b: np.ones(len(b)), "Kelly, guessed before the open": fitted(v, kelly(v)), "edge, guessed before the open": fitted(v, edge(v)), "by our chance": lambda b: b.p0, "half by chance, half flat": lambda b: b.p0 / b.p0.mean() + 1,
         "to win a set amount at the lowest price": lambda b: 1 / (b.lo - 1), "Kelly with TAB's price (cannot be sent)": kelly, "edge with TAB's price (cannot be sent)": edge}
    H = {"2026": a, "2026, first half": a[a.date < cut], "2026, second half": a[a.date >= cut]}; R = {k: {n: score(b, f(b)) for n, f in S.items()} for k, b in H.items()}; f = "flat (now)"
    for k, b in H.items():
        print(f"\n## {k}: {len(b):,} bets {clock()}\n\n| stake | units | return | minus flat (95%) | worth at BSP | deepest fall | profit per unit of fall | worst month | biggest bet |\n|---|---|---|---|---|---|---|---|---|")
        for n, z in R[k].items():
            l, h = gap(b, z["s"]); print(f"| {n} | {z['u']:+,.0f} | {z['roi']:+.1%} | {l:+.1%} to {h:+.1%} | {z['worth']:+.1%} | {z['down']:.0f} | {z['per']:.1f} | {z['month']:+.0f} | {z['big']:.1f} |")
    print("\n## Rule 2\n")
    for n in S:
        if n != f:
            u, d = (sum(R[k][n][m] > R[k][f][m] for k in list(H)[1:]) for m in ("u", "per")); g = R["2026"][n]["worth"] - R["2026"][f]["worth"]; print(f"- {n}: profit {u} of 2, per unit of fall {d} of 2, worth {g:+.1%}: {'YES' if u == d == 2 and g >= 0 else 'no'}")
    print("\n## Leaving orders out, flat stakes\n\n| chance of firing at least | 2025 orders a race, bets, units, worth | 2026 orders a race, bets, winners | units | return | worth | deepest fall | busiest day's orders |\n|---|---|---|---|---|---|---|---|"); keep, base = 0, None
    for q in CUTS:
        o5, b5, o6, b6 = (z[z.fire >= q] for z in (O["2025"], v, O["2026"], a)); r5, w5 = returns(b5); r6, w6 = returns(b6); n5, n6 = (len(z) / z0.race.nunique() for z, z0 in ((o5, O["2025"]), (o6, O["2026"]))); base = base or (r5.sum(), np.nansum(w5)); z = score(b6, np.ones(len(b6)))
        if r5.sum() >= .97 * base[0] and np.nansum(w5) >= .97 * base[1]:
            keep = q
        print(f"| {q:.0%} | {n5:.1f}, {len(b5):,}, {r5.sum():+.0f}, {np.nansum(w5):+.0f} | {n6:.1f}, {len(b6):,}, {int(b6.won.sum())} | {r6.sum():+,.0f} | {r6.mean():+.1%} | {np.nanmean(w6):+.1%} | {z['down']:.0f} | {o6.groupby('date').size().max()} |")
    print(f"\nRule 3 picks {keep:.0%}\n\n| 2026, orders by chance of firing | orders | said to fire | fired |\n|---|---|---|---|"); o = O["2026"]; i = o.index.isin(a.index)
    for l, h in zip((0,) + CUTS[1:] + (.2, .4), CUTS[1:] + (.2, .4, 1.01)):
        m = ((o.fire >= l) & (o.fire < h)).to_numpy(); print(f"| {l:.0%} to {min(h, 1):.0%} | {m.sum():,} | {o.fire[m].mean():.1%} | {i[m].mean():.1%} |" if m.any() else f"| {l:.0%} to {min(h, 1):.0%} | 0 | | |")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
