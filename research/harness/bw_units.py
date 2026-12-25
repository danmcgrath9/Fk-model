"""Test 32: how to split the money, and how big to go (26 Dec 2026).

    python research/harness/bw_units.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

Founder: "do testing on different unit sizes", and of TAB cutting bigger bets, "we can try and adjust". Real money is the bet sheet at a flat $25 in
VIC, NSW, QLD and TAS, so that is what is tested: the sheet's own bets at TAB's first price, 10% edge, prices to $30.50.

RULES, WRITTEN BEFORE ANY RESULT WAS SEEN
1. Every plan stakes the same total, so none wins by betting more.
2. A plan replaces flat only if it beats flat on BOTH profit and profit per unit of drawdown in all three of Jul to Dec 2025, the first half of 2026
   and the second, AND its worth at BSP (far less luck in it) is not below flat's in 2026. Otherwise: flat.
3. The bank: a year of race days drawn at random with replacement, a day's bets kept together. All of a day's stakes go on before its first result, so a
   bank is bust when it cannot cover the day's bets. Asked at the tested return, at half of it, and with no edge at all.
What this cannot see: TAB refusing or cutting a stake. Every bet here is filled in full at the first price. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bw_drift import trained
from bw_sheet import usable, follow, ranges

LIVE = ("VIC", "NSW", "QLD", "TAS"); BANDS = ((1, 3), (3, 5), (5, 8), (8, 12), (12, 20), (20, 31)); DAYS, SIMS, MIX = 365, 4000, 200
# o = the price taken, q = our chance with TAB's first price in it, p0 = our chance before TAB opened. "order" = can be set before TAB opens.
PLANS = {
    "flat (now)": lambda b: np.ones(len(b)),
    "to win a set amount": lambda b: 1 / (b.tab_open - 1),
    "half way: 1 / root of (price - 1)": lambda b: 1 / np.sqrt(b.tab_open - 1),
    "by our chance (order)": lambda b: b.p0,
    "half stake over $10": lambda b: np.where(b.tab_open > 10, .5, 1.0),
    "a win capped at 10 units": lambda b: np.minimum(1.0, 10 / (b.tab_open - 1)),
    "by edge, to 50%": lambda b: np.clip(b.q * b.tab_open - 1, .02, .5),
    "Kelly's shape": lambda b: np.clip((b.q * b.tab_open - 1) / (b.tab_open - 1), .002, None),
}


def returns(b):
    """Won or lost for one unit on each bet, at the price taken less any later scratching's deduction; and its worth at BSP."""
    back = 1 + (b.tab_open - 1) * (1 - b.late_out); return np.where(b.won == 1, back - 1, -1.0), (b.p_bsp * back - 1).to_numpy()


def down(x):
    """The deepest fall from a peak of a running total that starts at nothing."""
    c = np.concatenate([[0.0], np.cumsum(x)]); return float((np.maximum.accumulate(c) - c).max())


def streak(lost):
    n = m = 0
    for z in lost:
        n = n + 1 if z else 0; m = max(m, n)
    return m


def score(b, w):
    """One plan over one set of bets, staking len(b) units in all."""
    r, v = returns(b); s = np.asarray(w, float); s = s * len(b) / s.sum(); p = s * r; day = pd.Series(p).groupby(b.date.to_numpy()).sum(); mon = day.groupby(pd.to_datetime(day.index).to_period("M")).sum()
    k = np.isfinite(v); d = down(day.to_numpy())
    return {"n": len(b), "u": p.sum(), "roi": p.sum() / len(b), "worth": (s * v)[k].sum() / s[k].sum(), "down": d, "per": p.sum() / max(d, 1e-9), "month": mon.min(), "up": (mon > 0).mean(), "months": len(mon), "big": s.max(), "s": s, "p": p}


def gap(b, s, sims=2000, seed=0):
    """95% range of a plan's return minus flat's, whole race days drawn with replacement."""
    r, _ = returns(b); g = pd.DataFrame({"a": s * r, "s": s, "f": r, "n": 1.0}).groupby(b.date.to_numpy()).sum().to_numpy(); i = np.random.default_rng(seed).integers(0, len(g), (sims, len(g))); z = g[i].sum(1)
    return np.quantile(z[:, 0] / z[:, 1] - z[:, 2] / z[:, 3], [.025, .975])


def bank(b, s, share, seed=0):
    """A year ahead, in units. share = how much of the tested return is real (1, .5, 0): winners are dropped at random until the return is that.
    -> per run: the bank it took never to miss a day's bets, the deepest fall from a peak, the year's profit."""
    g = np.random.default_rng(seed); r, _ = returns(b); s = np.asarray(s, float); roi = (s * r).sum() / s.sum(); keep = (1 + share * roi) / (1 + roi) if roi > 0 else 1.0
    code, _ = pd.factorize(b.date.to_numpy()); n = code.max() + 1; out = np.bincount(code, s, n)
    pnl = np.stack([np.bincount(code, s * np.where((r > 0) & (g.random(len(r)) > keep), -1.0, r), n) for _ in range(MIX)], 1)
    d = g.integers(0, n, (SIMS, DAYS)); x = pnl[d, g.integers(0, MIX, d.shape)]; c = np.cumsum(x, 1); before = np.concatenate([np.zeros((SIMS, 1)), c[:, :-1]], 1)
    peak = np.maximum.accumulate(np.concatenate([np.zeros((SIMS, 1)), c], 1), 1)[:, 1:]
    return (out[d] - before).max(1), (peak - c).max(1), c[:, -1]


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 32, unit sizes\n"); P, cut, w = trained(bf_dir, bw_dir, label, clock); v, t = (usable(x) for x, _ in P.values()); c, _, book = follow(v); S = {}
    for when, x in (("Jul to Dec 2025", v), ("2026", t)):
        lo, hi = ranges(x, w, c, book)[.10].T; st = P[when][1].reindex(x.index); b = x.assign(q=st * (1 - x.late_first / x.bt), lo=lo, hi=hi)
        b = b[b.state.astype(str).isin(LIVE) & (b.tab_open >= b.lo - 1e-9) & (b.tab_open <= b.hi + 1e-9)].sort_values(["date", "race", "number"]); S[when] = b
    a = S["2026"]; S["2026, first half"], S["2026, second half"] = a[a.date < cut], a[a.date >= cut]; R = {k: {n: score(b, f(b)) for n, f in PLANS.items()} for k, b in S.items()}
    for k, b in S.items():
        print(f"\n## {k}: {len(b):,} bets, {int(b.won.sum())} winners, {b.date.nunique()} race days {clock()}\n\n| plan | units | return | minus flat (95%) | worth at BSP | deepest fall | profit per unit of fall | worst month | months in front | biggest bet |\n|---|---|---|---|---|---|---|---|---|---|")
        for n, z in R[k].items():
            l, h = gap(b, z["s"]); print(f"| {n} | {z['u']:+,.0f} | {z['roi']:+.1%} | {l:+.1%} to {h:+.1%} | {z['worth']:+.1%} | {z['down']:.0f} | {z['per']:.1f} | {z['month']:+.0f} | {z['up']:.0%} of {z['months']} | {z['big']:.1f} |")
    f = "flat (now)"; parts = ("Jul to Dec 2025", "2026, first half", "2026, second half")
    print("\n## Rule 2: does anything replace flat?\n")
    ok = [n for n in PLANS if n != f and all(R[k][n]["u"] > R[k][f]["u"] and R[k][n]["per"] > R[k][f]["per"] for k in parts) and R["2026"][n]["worth"] >= R["2026"][f]["worth"]]
    for n in PLANS:
        if n != f:
            print(f"- {n}: more profit in {sum(R[k][n]['u'] > R[k][f]['u'] for k in parts)} of 3, more per unit of fall in {sum(R[k][n]['per'] > R[k][f]['per'] for k in parts)} of 3, worth {R['2026'][n]['worth'] - R['2026'][f]['worth']:+.1%}: {'YES' if n in ok else 'no'}")
    r, vv = returns(a); print("\n## 2026 by the price taken, flat\n\n| price | bets, winners | return | worth at BSP | share of profit |\n|---|---|---|---|---|")
    for l, h in BANDS:
        m = ((a.tab_open >= l) & (a.tab_open < h)).to_numpy()
        if m.any():
            print(f"| ${l} to ${h} | {m.sum():,}, {int(a.won[m].sum())} | {r[m].mean():+.1%} | {np.nanmean(vv[m]):+.1%} | {r[m].sum() / r.sum():.0%} |")
    n = a.groupby("date").size(); print(f"\nbets a race day: middle {n.median():.0f}, 1 day in 20 over {n.quantile(.95):.0f}, most {n.max()}; longest run of losers {streak(a.won.to_numpy() != 1)}")
    print(f"\n## The bank for a year ({SIMS:,} runs of {DAYS} race days), in units\n\n| plan | return that is real | 5% chance of bust | 1% chance | middle fall | 1 in 20 fall | middle year | bad year (1 in 20) | losing years |\n|---|---|---|---|---|---|---|---|---|")
    for p in dict.fromkeys([f, "to win a set amount", *ok]):
        for share in (1, .5, 0):
            need, fall, year = bank(a, R["2026"][p]["s"], share)
            print(f"| {p} | {('all', 'half', 'none')[(1, .5, 0).index(share)]} | {np.quantile(need, .95):.0f} | {np.quantile(need, .99):.0f} | {np.median(fall):.0f} | {np.quantile(fall, .95):.0f} | {np.median(year):+,.0f} | {np.quantile(year, .05):+,.0f} | {(year < 0).mean():.1%} |")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
