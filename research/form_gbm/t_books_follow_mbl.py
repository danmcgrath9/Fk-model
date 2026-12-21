"""The TAB-led spread with every account restricted to the minimum bet limit: only VIC, NSW, QLD (where the limit covers
the open); stake cut so a winner wins at most $1,000 country / $2,000 metro ($1,000 metro for the small operators)."""
import sys, re, pickle, collections, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
from t_books_mbl_check14 import idx, norm, METRO
cell = pickle.load(open(sys.argv[1] if len(sys.argv) > 1 else "follow_cells.pkl", "rb"))
bk = collections.defaultdict(lambda: [0.0, 0.0])
for (st, k), (p, s) in cell.items():
    if st in ("VIC", "NSW", "QLD", "SA", "WA"): bk[k][0] += p; bk[k][1] += s
KEEP = [k for k, (p, s) in bk.items() if k != "tab" and s > 0 and p / s >= 0.05]
BIG = {"tab", "sportsbet", "tabtouch", "neds", "ladbrokes", "pointsbet", "unibet", "betr", "palmerbet", "betdeluxe"}
U = 50; out = {}
for st in ("VIC", "NSW", "QLD"):
    ds, pf = (f"out/_ds_oof_{st}.npz", f"ch/{st}/p_oof_blend9.npy") if st == "VIC" else (f"out/_ds_pool_{st}.npz", f"ch/{st}-pool/p_own.npy")
    D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]
    date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    names = np.asarray(D["name"]).astype(str); recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, names)]
    trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]; metro = np.isin(trk, list(METRO)); hi = 30.0 if st in ("VIC", "NSW") else 15.0
    def bets(k):
        f = np.array([r.get(f"{k}_first", np.nan) for r in recs], float)
        cov = np.bincount(ri, weights=~np.isfinite(f), minlength=D["n_races"]) == 0
        DD = dict(D); DD["open"] = f; B = L.bets(DD, np.where(cov[ri], p, np.nan), lo=1.6, hi=hi, cap=6.0)
        if not len(B): return B
        i = B[:, 0].astype(int); lim = np.where(metro[i] & (k in BIG), 40.0, 20.0); s = np.minimum(B[:, 1], lim / (B[:, 2] - 1))
        B = B.copy(); B[:, 3] = np.where(B[:, 3] > 0, s * (B[:, 2] - 1) * (1 - L.DED), -s); B[:, 1] = s; return B
    Bt = bets("tab"); filled = set(Bt[:, 0].astype(int)); tp = Bt[:, 3].sum(); ts = Bt[:, 1].sum(); op = os_ = 0.0
    for k in KEEP:
        B = bets(k); B = B[np.isin(B[:, 0].astype(int), list(filled))] if len(B) else B
        if len(B): op += B[:, 3].sum(); os_ += B[:, 1].sum()
    out[st] = (tp, op, ts + os_)
    print(f"| {st} | ${tp*U:,.0f} | ${op*U:,.0f} | ${(tp+op)*U:,.0f} | ${(ts+os_)*U:,.0f} |", flush=True)
T = sum(v[0] for v in out.values()); O = sum(v[1] for v in out.values())
print(f"| total | ${T*U:,.0f} | ${O*U:,.0f} | ${(T+O)*U:,.0f} | ${sum(v[2] for v in out.values())*U:,.0f} |")
