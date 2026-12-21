"""2026 profit of the bet rule at each of 14 bookies' first prices, one bet per bookie, MBL cap. Each bookie is counted on
the races where it priced every runner. Local only, own use."""
import sys, re, pickle, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(\d+e\)\s*$", "", s).lower())
BK = pickle.load(open("../bwnat/books.pkl", "rb")); idx = {}
for (d, st, t, r, n), v in BK.items(): idx[(d, n)] = v
METRO = {"flemington", "caulfield", "moonee valley", "sandown", "randwick", "rosehill", "rosehill gardens", "warwick farm",
         "canterbury", "eagle farm", "doomben", "morphettville", "morphettville parks", "ascot", "belmont"}
BOOKS = ["tab", "sportsbet", "ladbrokes", "neds", "pointsbet", "unibet", "betr", "tabtouch", "dabble", "palmerbet", "swiftbet", "betright", "picnicbet", "betdeluxe"]
def capB(B, metro):
    if not len(B): return B
    i = B[:, 0].astype(int); lim = np.where(metro[i], 40.0, 20.0); s = np.minimum(B[:, 1], lim / (B[:, 2] - 1))
    B = B.copy(); B[:, 3] = np.where(B[:, 3] > 0, s * (B[:, 2] - 1) * (1 - L.DED), -s); B[:, 1] = s; return B
if __name__ == '__main__':
    tot = {}
    for st in sys.argv[1:]:
        ds, pf = (f"out/_ds_oof_{st}.npz", f"ch/{st}/p_oof_blend9.npy") if st == "VIC" else (f"out/_ds_pool_{st}.npz", f"ch/{st}-pool/p_own.npy")
        D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]
        date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
        names = np.asarray(D["name"]).astype(str); q = np.asarray(D["q"], float)
        trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]; metro = np.isin(trk, list(METRO))
        recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, names)]; hi = 30.0 if st in ("VIC", "NSW") else 15.0
        n26 = len(set(ri[date >= "2026-01-01"])); row = []
        for k in BOOKS:
            f = np.array([r.get(f"{k}_first", np.nan) for r in recs], float)
            cov = np.bincount(ri, weights=~np.isfinite(f), minlength=D["n_races"]) == 0
            DD = dict(D); DD["open"] = f; B = capB(L.bets(DD, np.where(cov[ri], p, np.nan), lo=1.6, hi=hi, cap=6.0), metro)
            nc = len(set(ri[(date >= "2026-01-01") & cov[ri]])); pr = B[:, 3].sum() if len(B) else 0.0; s = B[:, 1].sum() if len(B) else 0.0
            row.append((k, pr, s, nc)); tot[k] = tot.get(k, 0) + pr
        print(f"\n### {st} ({n26} races in 2026), one bet per bookie at its first price, MBL cap")
        print("| bookie | races priced | staked | profit | ROI |\n|---|---|---|---|---|")
        for k, pr, s, nc in row: print(f"| {k} | {nc} | {s:.0f}u | {pr:+.0f}u | {100*pr/max(s,1):+.0f}% |")
        print(f"| **all 14** | | {sum(r[2] for r in row):.0f}u | **{sum(r[1] for r in row):+.0f}u** | |")
    print("\n### Totals by bookie, all states\n| bookie | profit |\n|---|---|")
    for k in BOOKS: print(f"| {k} | {tot[k]:+.0f}u |")
    print(f"| all 14 | {sum(tot.values()):+.0f}u |")
