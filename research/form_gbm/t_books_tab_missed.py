"""When TAB's open misses but another bookie's own open fills: did those bets pay, split by how long after TAB that bookie
opened, and would TAB's own later price (9am) have paid on the same horses? Local only."""
import sys, numpy as np, collections
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
from t_books_mbl_check14 import capB, METRO, idx, norm
OTH = ["sportsbet", "ladbrokes", "neds", "pointsbet", "unibet", "betr", "tabtouch", "betdeluxe"]
R = collections.defaultdict(lambda: [0, 0.0, 0.0])
def add(key, B):
    for _, s, o, pr in B: R[key][0] += 1; R[key][1] += s; R[key][2] += pr
for st in ("VIC", "NSW", "QLD"):
    ds, pf = (f"out/_ds_oof_{st}.npz", f"ch/{st}/p_oof_blend9.npy") if st == "VIC" else (f"out/_ds_pool_{st}.npz", f"ch/{st}-pool/p_own.npy")
    D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]
    date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    names = np.asarray(D["name"]).astype(str); trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]; metro = np.isin(trk, list(METRO))
    recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, names)]; hi = 30.0 if st in ("VIC", "NSW") else 15.0
    g = lambda k: np.array([r.get(k, np.nan) for r in recs], float)
    tf, tm, t9 = g("tab_first"), g("tab_min"), g("tab_0900")
    def bets(price):
        cov = np.bincount(ri, weights=~np.isfinite(price), minlength=D["n_races"]) == 0
        DD = dict(D); DD["open"] = price; return capB(L.bets(DD, np.where(cov[ri], p, np.nan), lo=1.6, hi=hi, cap=6.0), metro)
    Bt = bets(tf); tab_hit = set(Bt[:, 0].astype(int))
    B9 = bets(t9); tab9 = {int(i): row for i, *row in B9}
    for k in OTH:
        f, m = g(f"{k}_first"), g(f"{k}_min"); Bk = bets(f)
        for row in Bk:
            i = int(row[0]); lag = (m[i] - tm[i]) if np.isfinite(m[i]) and np.isfinite(tm[i]) else np.nan
            when = "same time (within 1h of TAB)" if np.isfinite(lag) and lag < 60 else "1h+ after TAB"
            if i in tab_hit: add(("TAB also filled", when), [row])
            else:
                add(("TAB missed", when), [row])
                if k == "sportsbet" and i in tab9: add(("TAB missed: TAB at 9am on same horse", when), [[i] + tab9[i]])
print("| case | when the other bookie opened | bets | staked | profit | ROI |\n|---|---|---|---|---|---|")
for (c, w), (n, s, pr) in sorted(R.items()):
    print(f"| {c} | {w} | {n} | {s:.0f}u | {pr:+.0f}u | {100*pr/max(s,1):+.0f}% |")
