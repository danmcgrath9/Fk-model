"""2026 profit of the bet rule at each bookie's first price, at the best of them, spread across all of them (one bet
per bookie) with the minimum-bet-limit cap, and at 9am. Current models (VIC full recipe, others borrowed-races).
Local only, own use."""
import sys, re, pickle, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(\d+e\)\s*$", "", s).lower())
BK = pickle.load(open("../bwnat/books.pkl", "rb")); idx = {}
for (d, st, t, r, n), v in BK.items(): idx[(d, n)] = v
METRO = {"flemington", "caulfield", "moonee valley", "sandown", "randwick", "rosehill", "rosehill gardens", "warwick farm",
         "canterbury", "eagle farm", "doomben", "morphettville", "morphettville parks", "ascot", "belmont"}
FOUR = ["tab", "sportsbet", "ladbrokes", "neds"]
def run(D, p, hi):
    B = L.bets(D, p, lo=1.6, hi=hi, cap=6.0); return B
def capB(B, metro):
    if not len(B): return B
    i = B[:, 0].astype(int); lim = np.where(metro[i], 40.0, 20.0); s = np.minimum(B[:, 1], lim / (B[:, 2] - 1))
    B = B.copy(); B[:, 3] = np.where(B[:, 3] > 0, s * (B[:, 2] - 1) * (1 - L.DED), -s); B[:, 1] = s; return B
def line(lab, Bs, q):
    Bs = [x for x in Bs if len(x)]
    if not Bs: return f"| {lab} | 0 | | | |"
    B = np.vstack(Bs); i = B[:, 0].astype(int); s = B[:, 1]; exp = (s * ((B[:, 2] - 1) * (1 - L.DED) * q[i] - (1 - q[i]))).sum()
    return f"| {lab} | {len(B)} | {s.sum():.0f}u | {B[:,3].sum():+.0f}u ({100*B[:,3].sum()/s.sum():+.0f}%) | {exp:+.0f}u |"
for st in sys.argv[1:]:
    ds, pf = (f"out/_ds_oof_{st}.npz", f"ch/{st}/p_oof_blend9.npy") if st == "VIC" else (f"out/_ds_pool_{st}.npz", f"ch/{st}-pool/p_own.npy")
    D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]
    date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    names = np.asarray(D["name"]).astype(str); q = np.asarray(D["q"], float)
    trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]; metro = np.isin(trk, list(METRO))
    recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, names)]
    col = lambda k: np.array([r.get(k, np.nan) for r in recs], float)
    first = {bk: col(f"{bk}_first") for bk in FOUR}; nine = {bk: col(f"{bk}_0900") for bk in FOUR}; mins = {bk: col(f"{bk}_min") for bk in FOUR}
    allp = np.vstack([first[k] for k in FOUR]); cov = np.bincount(ri, weights=~np.all(np.isfinite(allp), axis=0), minlength=D["n_races"]) == 0
    pc = np.where(cov[ri], p, np.nan); hi = 30.0 if st in ("VIC", "NSW") else 15.0
    n26 = len(set(ri[date >= "2026-01-01"])); nc = len(set(ri[(date >= "2026-01-01") & cov[ri]]))
    print(f"\n### {st}: {nc} of {n26} 2026 races have all four first prices; rated $1.60-${hi:.0f}")
    hrs = " ".join(f"{k} {np.nanmedian(-mins[k][cov[ri] & (date >= '2026-01-01')])/60:.0f}h" for k in FOUR)
    print(f"median first price before the jump: {hrs}\n")
    print("| price used | bets | staked | profit | expected at BSP |\n|---|---|---|---|---|")
    print(line("Form King open", [run(D, pc, hi)], q))
    per = {}
    for k in FOUR:
        DD = dict(D); DD["open"] = first[k]; per[k] = run(DD, pc, hi); print(line(f"{k} first", [per[k]], q))
    DD = dict(D); DD["open"] = np.nanmax(allp, axis=0); print(line("best of the four, one bet", [run(DD, pc, hi)], q))
    print(line("all four, one bet each", list(per.values()), q))
    print(line("all four, MBL cap", [capB(per[k], metro) for k in FOUR], q))
    nall = np.vstack([nine[k] for k in FOUR]); cov9 = np.bincount(ri, weights=~np.all(np.isfinite(nall), axis=0), minlength=D["n_races"]) == 0
    p9 = np.where(cov9[ri] & cov[ri], p, np.nan); per9 = []
    for k in FOUR:
        DD = dict(D); DD["open"] = nine[k]; per9.append(capB(run(DD, p9, hi), metro))
    print(line("9am, all four, MBL cap", per9, q))
