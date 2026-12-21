"""clv.py: for each state's full-recipe bets, the low-noise read of the edge: how the price taken compares with Betfair SP,
and the profit BSP's own chances would expect from those bets (no luck in it)."""
import sys, numpy as np, statelab as L, bench as b
print("| state | where | bets | beat BSP | open / BSP | actual profit | profit BSP expects | first half | second half |\n|---|---|---|---|---|---|---|---|---|")
for st, path, metro in (("VIC","out/_ds_oof_VIC.npz",()),("NSW","ds/nsw.npz",()),("QLD","out/_ds_oof_QLD.npz",()),("WA","out/_ds_oof_WA.npz",()),("NT","out/_ds_oof_NT.npz",()),
                        ("SA","out/_ds_oof_SA.npz",("morphettville","morphettville parks")),("TAS","out/_ds_oof_TAS.npz",())):
    D = b.load(path); p = np.load(f"ch/{st}/p_oof_blend9.npy").astype(float); ri = D["race_idx"]
    date = np.asarray(D["date"]).astype(str)[ri]; trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]; bs = np.asarray(D["bsp"], float); q = np.asarray(D["q"], float)
    B = L.bets(D, p, cap=6.0); i = B[:, 0].astype(int); k = date[i] >= "2026-01-01"; B = B[k]; i = i[k]
    exp = B[:, 1] * ((B[:, 2] - 1) * (1 - L.DED) * q[i] - (1 - q[i]))
    groups = [("all", np.ones(len(i), bool))]
    if metro: groups += [("Morphettville", np.isin(trk[i], metro)), ("other tracks", ~np.isin(trk[i], metro))]
    if st == "TAS": groups += [(t.title(), trk[i] == t) for t in sorted(set(trk[i]))]
    for nm, m in groups:
        if m.sum() < 10: continue
        h1 = date[i][m] < "2026-06-03"
        print(f"| {st} | {nm} | {m.sum()} | {np.mean(B[m,2] > bs[i][m]):.0%} | {np.exp(np.mean(np.log(B[m,2]/bs[i][m]))):.2f}x | {B[m,3].sum():+.0f}u | {exp[m].sum():+.0f}u | {exp[m][h1].sum():+.0f}u | {exp[m][~h1].sum():+.0f}u |", flush=True)
