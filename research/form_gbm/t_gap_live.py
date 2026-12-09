"""The five multipliers against our LIVE prices (10 Dec 2026). Every settled meeting with a live price file (v6.json, the
last run before the race), its inputs (model/<TAG>-scr.npz) and Form King results. The multipliers were fitted on races
before 3 Jun 2026 and the five groups chosen on data to 14 Oct, so everything from 15 Oct is blind, and 10 Nov on was in
no test at all. Does our live price (stage 2 and shading included) already allow for the five things?
    python3.13 t_gap_live.py"""
import glob, json, os, re, sys, numpy as np
sys.argv = sys.argv[:1]
import t_gap_adjust_lib as tl
L = "/home/user/fk-model/data/live_bets"; norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
bta = np.load("gap_adjust_preds.npz")["beta"]
rows = []
for res in sorted(glob.glob(f"{L}/*-results.txt")):
    P = os.path.basename(res)[:-len("-results.txt")]; TAG = P.replace("-", "")
    v6 = sorted(glob.glob(f"{L}/{P}-r*-v6.json")); npz = f"{TAG}-scr.npz"
    if not v6 or not os.path.exists(npz): continue
    R = {}
    for l in open(res):
        m = re.match(r"R(\d+) (.+?)\s+finish (\d+)\s+SP (\S+)\s+BSP (\S+)", l)
        if m:
            try: bsp = float(m.group(5))
            except ValueError: bsp = np.nan
            R[(int(m.group(1)), norm(m.group(2)))] = (int(m.group(3)), bsp)
    if not R: continue
    pl = {(int(x["race"]), norm(x["horse"])): float(x["p"]) for x in json.load(open(v6[-1])) if x.get("p")}
    z = dict(np.load(npz, allow_pickle=True)); G = tl.groups(z); ri = z["race_idx"]; rn = np.asarray(z["race_number"])[ri]
    for i in range(len(ri)):
        k = (int(rn[i]), norm(z["name"][i]))
        if k in R and k in pl and R[k][0] >= 1:
            rows.append((P[:10], P, k[0], pl[k], R[k][0] == 1, R[k][1]) + tuple(G[i]))
A = np.array([r[3:] for r in rows], float); date = np.array([r[0] for r in rows]); key = np.array([f"{r[1]}|{r[2]}" for r in rows])
u, ri = np.unique(key, return_inverse=True); nR = len(u)
p = A[:, 0] / np.bincount(ri, A[:, 0], nR)[ri]; won = A[:, 1] == 1; bsp = A[:, 2]; G = A[:, 3:]
okr = np.bincount(ri, won, nR)[ri] == 1
inv = np.where(bsp > 1, 1 / bsp, np.nan); pb = inv / np.bincount(ri, np.nan_to_num(inv), nR)[ri]
p1 = tl.apply(p, G, ri, bta)
print(f"{len(rows)} runners, {nR} races, {len(set(r[1] for r in rows))} meetings, {min(r[0] for r in rows)} to {max(r[0] for r in rows)}")
PER = (("15 Oct - 9 Nov", (date >= "2026-10-15") & (date < "2026-11-10")), ("10 Nov - 9 Dec (never tested)", date >= "2026-11-10"), ("all from 15 Oct", date >= "2026-10-15"))
rng = np.random.default_rng(0)
print("\n| group | period | runners | won | our live price expected | won / ours | BSP expected | won / BSP |\n|---|---|---|---|---|---|---|---|")
for k, n in enumerate(tl.NAMES):
    for pname, hm in PER:
        m = hm & okr & (G[:, k] == 1); mb = m & np.isfinite(pb)
        print(f"| {n} | {pname} | {m.sum()} | {int(won[m].sum())} | {p[m].sum():.1f} | {won[m].sum()/max(p[m].sum(),1e-9):.2f} | {pb[mb].sum():.1f} | {won[mb].sum()/max(pb[mb].sum(),1e-9):.2f} |")
print("\nGain on winners from the five multipliers on the live price (log chance of the winner), 90% range")
for pname, hm in PER:
    d = (np.log(p1) - np.log(p))[hm & okr & won]; bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
    print(f"  {pname}: {len(d)} winners, {d.mean():+.4f} ({np.percentile(bs,5):+.4f} to {np.percentile(bs,95):+.4f}), above zero in {np.mean(np.array(bs)>0):.0%}")
print("\nEach multiplier on its own, all from 15 Oct, then 10 Nov on")
for k, n in enumerate(tl.NAMES):
    b1 = np.zeros(5); b1[k] = bta[k]; pk = tl.apply(p, G, ri, b1); r = []
    for pname, hm in (PER[2], PER[1]):
        d = (np.log(pk) - np.log(p))[hm & okr & won]; bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(3000)]
        r.append(f"{d.mean():+.4f} ({np.mean(np.array(bs)>0):.0%} above zero)")
    print(f"  {n} (x{np.exp(bta[k]):.2f}): {r[0]}; {r[1]}")
