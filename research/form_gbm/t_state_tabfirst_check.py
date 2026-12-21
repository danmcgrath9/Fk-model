"""The rule's bets at TAB's first price (Betwatch) instead of Form King's average open, 2026, per state. Local only.
A race counts only when every runner has a TAB first price. Same staking, same 6x ceiling."""
import sys, re, pickle, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
tab = {}
for (d, _t, _r, n), v in pickle.load(open("../bwnat/tabfirst.pkl", "rb")).items(): tab[(d, n)] = v

def summ(B, q, won):
    if not len(B): return "0 | | | | |"
    i = B[:, 0].astype(int); s = B[:, 1]; o = B[:, 2]
    exp = (s * ((o - 1) * (1 - L.DED) * q[i] - (1 - q[i]))).sum()
    return f"{len(B)} | {s.sum():.0f}u | {B[:,3].sum():+.0f}u ({100*B[:,3].sum()/s.sum():+.0f}%) | {exp:+.0f}u ({100*exp/s.sum():+.0f}%) | {won[i].sum():.0f} / {q[i].sum():.1f}"

print("| state | set | price used | bets | staked | profit | expected at Betfair SP | winners / BSP expected |\n|---|---|---|---|---|---|---|---|")
for st in sys.argv[1:]:
    D = b.load(f"out/_ds_oof_{st}.npz"); p = np.load(f"ch/{st}/p_oof_blend9.npy")
    ri = D["race_idx"]; date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    names = np.asarray(D["name"]).astype(str)
    tf = np.array([tab.get((d, norm(n)), np.nan) for d, n in zip(date, names)])
    q = np.asarray(D["q"], float); won = np.asarray(D["finish"], float) == 1
    has = np.bincount(ri, weights=~np.isfinite(tf), minlength=D["n_races"]) == 0
    p_cov = np.where(has[ri], p, np.nan)              # races where TAB's first price is known for every runner
    DT = dict(D); DT["open"] = tf
    n26 = len(set(ri[date >= "2026-01-01"])); ncov = len(set(ri[(date >= "2026-01-01") & has[ri]]))
    for lab, lo, hi in (("rated $1.60-$15", 1.6, 15.0), ("rated $15-$30", 15.0, 30.0)):
        for src, DD in (("Form King open", D), ("TAB first price", DT)):
            B = L.bets(DD, p_cov, lo=lo, hi=hi, cap=6.0)
            if lo == 15.0 and len(B): B = B[1 / p[B[:, 0].astype(int)] > 15.0]
            print(f"| {st} ({ncov}/{n26} races) | {lab} | {src} | {summ(B, q, won)} |")
    m = has[ri] & np.isfinite(p) & (1 / np.where(np.isfinite(p), p, 1) > 15) & (1 / np.where(np.isfinite(p), p, 1) <= 30) & np.isfinite(D["open"])
    r = tf[m] / np.asarray(D["open"], float)[m]
    print(f"| {st} | rated $15-$30, every runner | TAB first / Form King open | median {np.median(r):.2f} | TAB higher {np.mean(r>1.001)*100:.0f}% | lower {np.mean(r<0.999)*100:.0f}% | | |")
