"""lean.py DATASET.npz CHANCES.npy STATE [metro,track,names]: does leaning our chance toward the opening price help a state?
p' = p^(1-w) x (1/open)^w, renormalised in the race (Victoria's metro fix is w=0.2 at its metro tracks). 2026, 6x ceiling."""
import sys, numpy as np, statelab as L, bench as b
path, pf, state = sys.argv[1:4]; metro = [x.lower() for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else []
D = b.load(path); p0 = np.load(pf).astype(float); ri = D["race_idx"]; nR = D["n_races"]
date = np.asarray(D["date"]).astype(str)[ri]; trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]
o = np.asarray(D["open"], float); ok = np.isfinite(o) & (o > 1) & np.isfinite(p0)
ism = np.isin(trk, metro) if metro else np.zeros(len(ri), bool)
def lean(w, where):
    p = p0.copy(); raw = np.where(ok, p0 ** (1 - w) * (1 / np.where(ok, o, 2.0)) ** w, p0)
    tot = np.bincount(ri, weights=np.where(np.isfinite(raw), raw, 0), minlength=nR)[ri]; q = raw / tot
    full = np.bincount(ri, weights=~ok, minlength=nR)[ri] == 0
    m = where & full; p[m] = q[m]; return p
def score(p, hi, drop=None):
    B = L.bets(D, p, cap=6.0, hi=hi); i = B[:, 0].astype(int); d = date[i]; k = d >= "2026-01-01"
    if drop is not None: k &= ~drop[i]
    B = B[k]; d = d[k]; h1 = B[d < "2026-06-03", 3].sum(); h2 = B[d >= "2026-06-03", 3].sum()
    mu = sum(B[np.char.startswith(d, f"2026-{m:02d}"), 3].sum() > 0 for m in range(1, 13))
    return len(B), B[:, 1].sum(), h1, h2, mu
print(f"## {state}: leaning to the open (2026, 6x ceiling)\n\n| where | lean | rated up to | bets | staked | profit | ROI | first half | second half | months up |\n|---|---|---|---|---|---|---|---|---|---|")
allr = np.ones(len(ri), bool); R = {}
for name, where, drop in ([("every track", allr, None)] + ([("metro leaned, rest as is", ism, None), ("metro only", ism, ~ism), ("no metro", allr & False, ism)] if metro else [])):
    for w in ((0.0,) if name == "no metro" else (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)):
        for hi in (15.0, 12.0, 10.0, 8.0):
            n, st, h1, h2, mu = score(lean(w, where), hi, drop); R[(name, w, hi)] = (h1, h2)
            print(f"| {name} | {w:.1f} | ${hi:.0f} | {n} | {st:.0f}u | {h1+h2:+.0f}u | {(h1+h2)/max(st,1e-9):+.1%} | {h1:+.0f}u | {h2:+.0f}u | {mu}/12 |")
for a, bb, nm in ((0, 1, "first"), (1, 0, "second")):
    k = max(R, key=lambda x: R[x][a]); print(f"\nBest on the {nm} half: {k} -> on the other half {R[k][bb]:+.0f}u (every track, no lean, $15: {R[('every track',0.0,15.0)][bb]:+.0f}u)")
