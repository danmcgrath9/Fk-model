"""The live ladder against the backtest's: python research/harness/test_bw_ladder.py. On made-up races, for every horse and every price TAB could open it at, what the live orders add up to is what
Test 38 had on it (to the least extra worth an order); only our 3 shortest; and the flat sheet is what it was."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import bw_paper as P, bw_ladder2 as L
from bw_ladder import known
from bw_preopen import GRID

g = np.random.default_rng(7); W = {"VIC": (.6, .6), "covered": (.6, .7), "none": (.55, .65)}; rows = []
for r in range(150):
    n = int(g.integers(4, 13)); q = g.dirichlet(np.ones(n) * 1.5); rows += [dict(race=f"r{r}", number=i + 1, horse_name=f"H{r}-{i}", p_model=q[i], covered=bool(r % 3), state=["VIC", "NSW", "WA"][r % 3]) for i in range(n)]
x = pd.DataFrame(rows); m = type("M", (), {"w": W}); got, flat = P.ladders(m, x), P.sheet_orders(m, x); assert set(got) == set(flat) == set(x.race)
y = x.assign(gone=0.0, p0=x.p_model, grp=np.where(~x.covered, "none", np.where(x.state.eq("VIC"), "VIC", "covered"))); lo, hi = P.ranges(y, W, P.FOLLOW, P.BOOK)[.10].T; D = L.ladder(lo, hi, known(y, W, P.FOLLOW, P.BOOK), L.SHAPES["edge"]); rank = y.groupby("race").p0.rank(ascending=False, method="first").to_numpy()
seen = worst = 0
for i, q in enumerate(y.itertuples()):
    mine = [o for o in got[q.race] if o[0] == q.number]; f = [o for o in flat[q.race] if o[0] == q.number]; assert bool(f) == (lo[i] == lo[i])
    if rank[i] > 3 or lo[i] != lo[i]:
        assert not mine; continue
    assert mine[0][2:4] == f[0][2:4] and mine[0][5] == 1 and {o[3] for o in mine} == {round(float(hi[i]), 2)} and sum(o[4] for o in mine) <= P.UNIT * .5 + .01, (mine, f)
    for o in GRID:
        on = sum(z[4] for z in mine if z[2] <= o + .0051 and o <= z[3]); near = np.abs(o - lo[i] * L.STEPS).min() < .006 and o != GRID[np.abs(GRID - lo[i]).argmin()]
        due = P.UNIT * L.on(D[i:i + 1], [lo[i]], [o])[0] if lo[i] - 1e-9 <= o <= hi[i] + 1e-9 else 0.0
        if not near:
            seen += 1; worst = max(worst, abs(on - due)); assert -.002 <= due - on < P.LEAST + .002, (q.horse_name, o, on, due, mine)
assert seen > 5000; print(f"all passed: {seen:,} opening prices, live and backtest never more than {worst:.3f} units apart; {np.mean([len(v) for v in got.values()]):.1f} orders a race, at most {max(len(v) for v in got.values())}")
