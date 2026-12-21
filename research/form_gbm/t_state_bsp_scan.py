"""A state's own Betfair SP rules: the search that found Victoria's, run on one state's own walk-forward prices.

    python3.13 t_state_bsp_scan.py DATASET.npz CHANCES.npy [STATE]

Candidates: back or lay, a BSP band, and one condition (none, the BSP favourite, the model for it, the model against
it, firmed from the open, drifted from the open). 1u at BSP, 8% commission, a lay is 1u of the backer's stake, first
starters out. With a few hundred candidates some pass by luck, so the search is checked honestly: the rules that looked
good on the first part alone are scored together on the second part, and the other way round. Totals only.
"""
import os, sys, numpy as np

path, pf = sys.argv[1], sys.argv[2]; state = sys.argv[3].upper() if len(sys.argv) > 3 else None
z = dict(np.load(path, allow_pickle=True))
if state:
    keep_r = np.asarray(z["state"]).astype(str) == state; keep_u = keep_r[z["race_idx"]]; new = np.cumsum(keep_r) - 1
    nRun, nRace = len(z["race_idx"]), len(z["race_id"])
    z = {k: (new[v[keep_u]] if k == "race_idx" else v[keep_u] if getattr(v, "ndim", 0) and v.shape[0] == nRun
             else v[keep_r] if getattr(v, "ndim", 0) and v.shape[0] == nRace else v) for k, v in z.items()}
p = np.load(pf); ri = z["race_idx"]; nR = len(z["race_id"]); assert len(p) == len(ri)
date = np.asarray(z["date"]).astype(str)[ri]
if os.environ.get("FK_FROM"): p = np.where(date >= os.environ["FK_FROM"], p, np.nan)   # e.g. 2026-01-01: only since Form King's open changed
bsp = np.asarray(z["bsp"], float); op = np.asarray(z["open"], float)
won = np.asarray(z["finish"], float) == 1
fs = np.asarray(z["X"][:, list(z["cols"]).index("firstStarter")], float) == 1
okb = np.isfinite(bsp) & (bsp > 1); has_w = np.bincount(ri, weights=won & okb, minlength=nR) > 0
favb = np.full(nR, np.inf); np.minimum.at(favb, ri[okb], bsp[okb]); fav = okb & (np.abs(bsp - favb[ri]) < 1e-9)
ours = 1 / np.maximum(np.where(np.isfinite(p), p, np.nan), 1e-9)
base = okb & np.isfinite(p) & has_w[ri] & ~fs; ho = np.isfinite(op) & (op > 1)
first = min(date[np.isfinite(p)]); HALF = "2026-06-03" if first < "2026-04-01" else "2026-10-09"
A = date < HALF; MIN = 40 if first < "2026-04-01" else 15
months = sorted(set(x[:7] for x in date[np.isfinite(p)]))

BANDS = [(1.5, 3), (3, 5), (4, 7), (5, 8), (8, 12), (12, 15), (15, 25), (25, 40)]
CONDS = [("any runner", np.ones(len(ri), bool)), ("the BSP favourite", fav)]
CONDS += [(f"BSP {x}x our price or more", bsp >= x * ours) for x in (1.25, 1.5, 1.6, 2.0)]
CONDS += [(f"our price {x}x BSP or more", ours >= x * bsp) for x in (1.25, 1.5, 1.6, 2.0)]
CONDS += [(f"firmed {x}x from the open", ho & (bsp * x <= op)) for x in (1.25, 1.5, 2.0)]
CONDS += [(f"drifted {x}x from the open", ho & (bsp >= x * op)) for x in (1.25, 1.5, 2.0)]
PL = {"Lay": np.where(won, -(bsp - 1), 0.92), "Back": np.where(won, (bsp - 1) * 0.92, -1.0)}

def z_of(x): return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else 0.0
C = []
for side in ("Back", "Lay"):
    for lo, hi in BANDS:
        for cn, cm in CONDS:
            m = base & (bsp >= lo) & (bsp < hi) & cm; n1 = int((m & A).sum()); n2 = int((m & ~A).sum())
            if n1 < MIN or n2 < MIN: continue
            pl = PL[side]; a = pl[m & A]; b = pl[m & ~A]; al = pl[m]
            up = sum(pl[m & np.char.startswith(date, mo)].sum() > 0 for mo in months)
            C.append(dict(name=f"{side} ${lo:g}-${hi:g}, {cn}", m=m, side=side, n1=n1, n2=n2, h1=a.sum(), h2=b.sum(), z1=z_of(a), z2=z_of(b), z=z_of(al), up=up))
print(f"## {state or path}: its own Betfair SP rule search ({first} on; split at {HALF}; {len(C)} candidates with {MIN}+ bets in each part)\n")
both = [c for c in C if c["h1"] > 0 and c["h2"] > 0]
print(f"Up in both parts: {len(both)} of {len(C)} ({len(both)/max(len(C),1):.0%}). With no edge at all, about one in five would be.\n")
print("### Honest check of the search")
for lab, key, other, part in (("first", "z1", "h2", ~A), ("second", "z2", "h1", A)):
    for thr in (1.0, 1.5, 2.0):
        pick = [c for c in C if c[key] >= thr]
        if not pick: print(f"- rules with a clear result on the {lab} part alone (score {thr}+): none"); continue
        tot = sum(c[other] for c in pick); n = sum(int((c["m"] & part).sum()) for c in pick); pos = sum(c[other] > 0 for c in pick)
        print(f"- the {len(pick)} rules that looked good on the {lab} part alone (score {thr}+) made {tot:+.0f}u on the other part ({n} bets, {tot/max(n,1):+.3f}u a bet); {pos} of {len(pick)} were up there")
print("\n### Best candidates that were up in both parts (ranked by how unlikely luck is)\n")
print("| rule | bets | first part | second part | all | per bet | months up | score |\n|---|---|---|---|---|---|---|---|")
for c in sorted(both, key=lambda c: -min(c["z1"], c["z2"]))[:15]:
    a = c["h1"] + c["h2"]; n = c["n1"] + c["n2"]
    print(f"| {c['name']} | {n} | {c['h1']:+.1f}u ({c['n1']}) | {c['h2']:+.1f}u ({c['n2']}) | {a:+.1f}u | {a/n:+.3f}u | {c['up']}/{len(months)} | {c['z']:.1f} |")
