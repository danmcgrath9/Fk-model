"""Metro $12 cap check at TAB's first price (Betwatch), VIC own-state out-of-fold chances. Flat 1u and rule-like stakes."""
import sys, re, pickle, numpy as np, collections
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b, betmatic_orders as BO
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
tab = {}
for (d, _t, _r, n), v in pickle.load(open("../bwnat/tabfirst.pkl", "rb")).items(): tab[(d, n)] = v
D = b.load("out/_ds_oof_VIC.npz"); p = np.load("ch/VIC/p_oof_blend9.npy")
ri = D["race_idx"]; date = np.asarray(D["date"]).astype(str)[ri]; names = np.asarray(D["name"]).astype(str)
trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]
metro = np.array([any(t.startswith(m) for m in BO.METRO) for t in trk])
tf = np.array([tab.get((d, norm(n)), np.nan) for d, n in zip(date, names)])
q = np.asarray(D["q"], float); won = np.asarray(D["finish"], float) == 1
has = (np.bincount(ri, weights=~np.isfinite(tf), minlength=D["n_races"]) == 0)[ri]
print("dates", min(date), max(date), "metro runners", metro.sum(), "with TAB first", (metro & has).sum(), "SHADE", BO.SHADE, "tracks", sorted(set(trk[metro]))[:8])
ok = metro & has & np.isfinite(p) & (p > 0)
ours = 1 / np.where(ok, p, 1)
k_ = BO.METRO_C ** 0.82 * np.where(ok, p, 1) ** (0.82 * BO.METRO_W); ex_ = 1 / (0.78 - 0.82 * (1 - BO.METRO_W))
mn = BO.SHADE * (1.2 / k_) ** ex_; ms = BO.SHADE * (BO.SHORT_EDGE / k_) ** ex_
need = np.where(tf < 4, ms, mn)
bet = ok & (ours >= 1.6) & (ours <= 30) & (tf >= need) & (tf < 6 * ours)
ch = (BO.METRO_C * np.where(ok, p, 1) ** BO.METRO_W * tf ** -(1 - BO.METRO_W)) ** 0.82 * tf ** -0.22   # metro-fix chance at the open
periods = (("Jul 2025 - May 2026 (before the test window)", "2025-07-01", "2026-06-02"), ("3 Jun - 31 Oct 2026 (what the cap was fitted on)", "2026-06-03", "2026-10-31"), ("1 Nov - 23 Dec 2026 (since the cap)", "2026-11-01", "2026-12-31"), ("ALL", "2025-07-01", "2026-12-31"))
bands = (("under $12", 0, 12), ("$12 to $15", 12, 15), ("$15 to $20", 15, 20), ("$20+", 20, 999), ("ALL $12+", 12, 999))
for lab, a, z in periods:
    print("\n" + lab, "| metro races covered:", len(set(ri[ok & (date >= a) & (date <= z)])))
    for bl, lo, hi in bands:
        m = bet & (date >= a) & (date <= z) & (tf >= lo) & (tf < hi)
        n = m.sum()
        if not n: print(f"  {bl:10s} 0 bets"); continue
        pl = np.where(won[m], (tf[m] - 1) * (1 - L.DED), -1.0)
        print(f"  {bl:10s} {n:4d} bets  won {won[m].sum():3d}  model expected {ch[m].sum():5.1f}  Betfair expected {q[m].sum():5.1f}  flat 1u {pl.sum():+7.1f}u ({100*pl.mean():+.0f}%)  avg open ${tf[m].mean():.1f}")
