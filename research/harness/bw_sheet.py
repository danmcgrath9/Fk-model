"""Test 27: a sheet of orders waiting at BetMatic BEFORE TAB opens, on the BSP-taught model (22 Dec 2026).

    python research/harness/bw_sheet.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Founder: "ideally the order sits there before the odds come out?" Test 16 said no for the OLD model (14 orders fired in 13,401 races).
The new model's price with none of today's prices in it is far better, so it is asked again. Two sheets, both made with no price of today's:
  RANGE: Test 16's method. The edge of our blend at every price TAB could open the horse at, the rest of the field guessed from our own
         price and TAB's usual book; the order carries the lowest and highest price that clear the edge.
  PLAIN: our own price x a margin as the minimum, x a second number as the maximum. Both numbers chosen on Jul to Dec 2025 (worth in total).
Scored at TAB's first price against the live rule. A horse scratched after TAB opened was still in the field when the sheet was made: it is
put back as one runner of TAB's share. Still kind to the sheet: final drivers, and every order filled at the first price.
WORTH = BSP's chance x the price taken, less deductions. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_proof as T
from bw_drift import trained, H
from bw_preopen import edges, GRID
from bw_vic import STATES

NEEDS, MARGIN, TOP = (.05, .10, .15, .20), (1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0), (1.5, 2.0, 2.5, 3.0, 4.0, 99)


def usable(x):
    """Races whose whole field has a real TAB first book, and our own price as it stood with the later scratchings still in."""
    x = x[x.late_n.notna() & (x.bt >= 1) & (x.tab_last > 1)].copy(); x["gone"] = x.late_first / x.bt; x["p0"] = x.p_model * (1 - x.gone)
    x["grp"] = np.where(~x.covered.astype(bool), "none", np.where(x.state.astype(str).eq("VIC"), "VIC", "covered")); return x


def follow(x):
    """How TAB's opening shares follow our price (within race), and TAB's usual book."""
    a, b = np.log(x.p_model.clip(1e-4)), np.log(x.p_tab_open); a, b = a - a.groupby(x.race).transform("mean"), b - b.groupby(x.race).transform("mean")
    return float((a * b).sum() / (a * a).sum()), float(np.corrcoef(a, b)[0, 1] ** 2), float(x.groupby("race").bt.first().median())


def ranges(x, w, c, book):
    """{edge: (lowest, highest price)} for every runner, nan where no opening price clears it."""
    out = {n: np.full((len(x), 2), np.nan) for n in NEEDS}; at = np.arange(len(x)); f0, gone, grp = x.p0.clip(1e-4).to_numpy(), x.gone.to_numpy(), x.grp.to_numpy()
    for i in pd.Series(at).groupby(x.race.to_numpy()).indices.values():
        f = f0[i] if gone[i[0]] <= 0 else np.append(f0[i], gone[i[0]]); e = edges(f, f ** c, book, *w[grp[i[0]]])[:len(i)]
        for n in NEEDS:
            ok = e >= n; h = ok.any(1); out[n][i[h], 0] = GRID[ok[h].argmax(1)]; out[n][i[h], 1] = GRID[len(GRID) - 1 - ok[h][:, ::-1].argmax(1)]
    return out


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 27, orders waiting before TAB opens\n"); P, cut, w = trained(bf_dir, bw_dir, label, clock)
    v, t = (usable(x) for x, _ in P.values()); c, r2, book = follow(v); worth = lambda b: (b.p_bsp * (1 + (b.tab_open - 1) * (1 - b.late_out)) - 1).sum()
    print(f"TAB's opening share ~ our price^{c:.2f} (within-race R2 {r2:.2f}); usual book {book:.0%}; {t.race.nunique():,} races in 2026")
    inside = lambda x, m, k: x[(x.tab_open >= m / x.p0 - 1e-9) & (x.tab_open <= k * m / x.p0)]
    m, k = max(((m, k) for m in MARGIN for k in TOP), key=lambda z: worth(inside(v, *z))); print(f"plain sheet, chosen on 2025: at least {m:g} x our price, at most {k:g} x that\n")
    for when, x, st, h in (("Jul to Dec 2025", v, P["Jul to Dec 2025"][1], None), ("2026", t, P["2026"][1], cut)):
        live = T.bets(x, st.reindex(x.index), .10); R = ranges(x, w, c, book); print(f"\n## {when} {clock()}\n\n| " + H); T.line("live rule at TAB's first price", live, cut=h)
        for d in (1, 5):
            q = live[f"d{d}"]; T.line(f"live rule {d} minutes later", live[(q >= np.ceil(110 / live.q) / 100 - 1e-9) & (q <= 1.25 * live.tab_open)], f"d{d}", h)
        S = {}
        for n in NEEDS:
            lo, hi = R[n].T; S[f"range sheet, {n:.0%} edge"] = (x[(x.tab_open >= lo - 1e-9) & (x.tab_open <= hi + 1e-9)], int(np.isfinite(lo).sum()))
        for a in MARGIN:
            S[f"plain sheet, {a:g}x to {a * k:g}x"] = (inside(x, a, k), len(x))
        for n, (b, o) in S.items():
            T.line(n, b, cut=h); i = b.index.isin(live.index); print(f"|  - {o:,} orders, {len(b) / max(o, 1):.0%} fire; {i.sum()} of the {len(live)} live picks |")
        for n in ("range sheet, 5% edge", "range sheet, 10% edge", f"plain sheet, {m:g}x to {m * k:g}x"):
            b = S[n][0]; i = b.index.isin(live.index); T.line(f"{n}: live picks too", b[i], cut=h); T.line(f"{n}: not live picks", b[~i], cut=h)
            for s in STATES if when == "2026" else ():
                T.line(f"{n}: {s}", b[b.state.astype(str) == s], cut=h)
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
