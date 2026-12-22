"""Test 26: what to do when a pick drifts, on the BSP-taught model (22 Dec 2026).

    python research/harness/bw_drift.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

The live rule skips a pick that TAB has pushed 25% or more past its first price (Test 14: 0 winners from 7, the OLD model). Asked by the
founder after Dark Velocity went $4.60 to $7.00 in five minutes. The same bets as Test 25 (full, to Dec), split by TAB's move since its
first price, at the price THEN (not on yet) and at the first price (already on). The cap is chosen on Jul to Dec 2025, then read on 2026.
WORTH = BSP's chance x the price taken, less deductions. Counts and scores only.
"""
import sys, os, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_scr
import bw_proof as T
from bw_books2 import read as delays, DELAY
from hx_data import load as load_bf
from bw_live import FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import SECT_ALL
from bw_vic import stage2
from bw_better import build, by_race
from bw_bsp import add_bsp
from hx_ratings import price

SEEDS = 2
AT = (1, 5, 15, 30)      # minutes after TAB's first price
assert set(AT) <= set(DELAY)
H = "| bets, winners | returned (95% range) | $ at $100 | WORTH at BSP (95% range) | middle bet's worth | worth at TAB's last | worth, halves |\n|---|---|---|---|---|---|---|---|"
MOVES = (("shortened 10%+", 0, .9), ("shortened under 10%", .9, .9999), ("held", .9999, 1.0001), ("drifted under 10%", 1.0001, 1.1), ("drifted 10% to 25%", 1.1, 1.25), ("drifted 25%+", 1.25, 999))
CAPS = (1.0001, 1.10, 1.25, 1.50, 2.0, 999)


def trained(bf_dir, bw_dir, label, clock):
    """Test 25's model: {period: (runners with TAB's later prices and scratchings, our price with TAB first)}, 2026's middle day, stage-2 weights.
    p_model on each frame is our price with no price of today's in it."""
    d, ok, new, mkt, tim = build(bw_dir, label, clock); d = add_bsp(d, load_bf(bf_dir)); X = FEATS + SECT_ALL + new + mkt + tim + CATS; u = d.loc[ok]
    lates = bw_scr.read(bw_dir, TRAIN_END[:7]).merge(delays(bw_dir, TRAIN_END[:7])[["race", "number"] + [f"d{m}" for m in DELAY]], on=["race", "number"], how="left")
    tr, va, te = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date >= TEST_START]; full = u[u.date < VALID_END]
    def ready(z):
        x = z.merge(lates, on=["race", "number"], how="left").set_index(z.index); x["bt"] = (1 / x.tab_open).groupby(x.race).transform("sum") + x.late_first; return x
    sm = lambda s, x: pd.Series(price(s, x.race, 1.0), x.index); pv = pl = 0; rounds = []
    for s in range(SEEDS):
        m = by_race(tr, X, 3000, va, s, "target"); rounds.append(m.best_iteration); pv = pv + m.predict(va[X]) / SEEDS
        pl = pl + by_race(full, X, int(m.best_iteration * 1.1), None, s, "target").predict(te[X]) / SEEDS
    v = va.assign(p_model=sm(pv, va)); sv, w = stage2(v, v, True); st, _ = stage2(v, te.assign(p_model=sm(pl, te)), True)
    print(f"<!-- rounds {rounds}, weights {w} {clock()} -->", flush=True)
    P = {"Jul to Dec 2025": (ready(v), sv), "2026": (ready(te.assign(p_model=sm(pl, te))), st)}
    return P, np.sort(te.date.unique())[te.date.nunique() // 2], w


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 26, picks that drift\n"); P, cut, _ = trained(bf_dir, bw_dir, label, clock)
    for e in (.10, .05):
        for when, (x, p) in P.items():
            b = T.bets(x, p, e); c = cut if when == "2026" else None
            print(f"\n## {when}, {e:.0%} edge\n\n| on at TAB's first price " + H); T.line("all", b, cut=c)
            for m in AT:
                z = b[b[f"d{m}"] > 1]; r = z[f"d{m}"] / z.tab_open
                print(f"\n### by TAB's move after {m:g} minutes ({len(b) - len(z)} with no price then)\n\n| bet at the price then " + H)
                for n, lo, hi in MOVES:
                    T.line(n, z[(r >= lo) & (r < hi)], f"d{m}", c)
                print("\n| the same bets, already on at the first price " + H)
                for n, lo, hi in MOVES:
                    T.line(n, z[(r >= lo) & (r < hi)], cut=c)
            r = b.tab_last / b.tab_open; print("\n### by TAB's move to its LAST price (known only afterwards), on at the first price\n\n| " + H)
            for n, lo, hi in MOVES:
                T.line(n, b[(r >= lo) & (r < hi)], cut=c)
    for when, (x, p) in P.items():
        b = T.bets(x, p, .10); lo = np.ceil(110 / b.q) / 100
        print(f"\n## {when}: which cap? At least 1.1 x our price, up to the cap x TAB's first, 10% edge\n\n| minutes, cap " + H)
        for m in AT:
            q = b[f"d{m}"]
            for k in CAPS:
                T.line(f"{m:g} min, {'no cap' if k > 9 else 'no drift at all' if k < 1.01 else f'{k:.2f}x'}", b[(q >= lo - 1e-9) & (q < k * b.tab_open - 1e-6)], f"d{m}", cut if when == "2026" else None)
        print("\n| NOT a pick at the first price, 10% value once drifted " + H)
        a = x[x.late_n.notna() & (x.bt >= 1) & (x.tab_last > 1)]; q0 = p.reindex(a.index) * (1 - a.late_first / a.bt); a = a[q0 * a.tab_open < 1.10]; q0 = q0[a.index]
        for m in AT:
            T.line(f"{m:g} min", a[q0 * a[f"d{m}"] >= 1.10], f"d{m}", cut if when == "2026" else None)
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
