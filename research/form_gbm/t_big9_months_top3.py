"""Month by month 2026: TAB at its open, then the 8 other over-$5M bookies on TAB-filled horses at their own first price. Current rules."""
import sys, pickle, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
from books_check14 import idx, norm, METRO
BIG = ["tab","sportsbet","betdeluxe","pointsbet","neds","ladbrokes","unibet","betr","palmerbet"]; out = {}
for st in sys.argv[1:]:
    ds, pf = ("out/_ds_oof_VIC.npz","ch/VIC/p_oof_blend9.npy") if st=="VIC" else ((f"out/_ds_tune_{st}.npz",f"ch/{st}-tune/p_own.npy") if st in ("NSW","WA","TAS","SA","NT") else (f"out/_ds_pool_{st}.npz",f"ch/{st}-pool/p_own.npy"))
    D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]; date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, np.asarray(D["name"]).astype(str))]
    metro = np.isin(np.char.lower(np.asarray(D["track"]).astype(str))[ri], list(METRO)); hi = 30.0 if st in ("VIC","NSW") else 15.0; ed = 1.05 if st in ("QLD","WA") else 0.95
    qq0 = 1/np.where(np.isfinite(p)&(p>0),p,np.nan); inb = np.isfinite(qq0)&(qq0>=1.6)&(qq0<=hi); o2 = np.lexsort((np.where(inb,qq0,np.inf),ri)); pos = np.zeros(len(p),int); start = np.r_[0,np.cumsum(np.bincount(ri,minlength=D["n_races"]))[:-1]]; pos[o2] = np.arange(len(p))-start[ri[o2]]; top3 = inb&(pos<3)
    def bets(k):
        f = np.array([r.get(f"{k}_first", np.nan) for r in recs], float); cov = np.bincount(ri, weights=~np.isfinite(f), minlength=D["n_races"]) == 0
        DD = dict(D); DD["open"] = f; return L.bets(DD, np.where(cov[ri], p, np.nan), mult=ed, lo=1.6, hi=hi, cap=6.0)
    Bt = bets("tab"); Bt = Bt[top3[Bt[:,0].astype(int)]]; fill = set(Bt[:, 0].astype(int))
    for k in BIG:
        if k != "tab" and st in ("TAS","NT"): continue
        B = Bt if k == "tab" else bets(k); B = B[np.isin(B[:, 0].astype(int), list(fill))] if len(B) else B
        if not len(B): continue
        i = B[:, 0].astype(int); m = date[i].astype("U7"); s = np.minimum(B[:, 1], np.where(metro[i], 40., 20.) / (B[:, 2] - 1)); c = np.where(B[:, 3] > 0, s * (B[:, 2] - 1) * (1 - L.DED), -s)
        for mo in np.unique(m):
            j = m == mo; out[(st, k, mo)] = (int(j.sum()), B[j, 1].sum(), B[j, 3].sum(), s[j].sum(), c[j].sum())
    print(st, "done", flush=True)
pickle.dump(out, open(f"big3m_{'_'.join(sys.argv[1:])}.pkl", "wb"))