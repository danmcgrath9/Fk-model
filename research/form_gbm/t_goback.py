"""Went back last start, normally runs top 6 (10 Dec 2026, founder: "What about horses that go back start previous but
normally run in the top 6"). Two readings, both tested: SETTLED back last start (8th or worse in the run) though it usually
settles in the first 6; and FINISHED back last start (7th or worse) though it usually finishes in the first 6. "Usually" =
the median of its 3 to 5 race runs before the last one. History: Jul 2025 - Oct 2026 by halves, against BSP and our
out-of-fold price. Live month: 13 Nov - 9 Dec against our live price.
    python3.13 t_goback.py"""
import glob, json, os, re, numpy as np
def groups(D):
    ri = np.asarray(D["race_idx"]); N = len(ri)
    P = np.asarray(D["P"], float); pf = list(D["past_fields"]); g = lambda n: P[:, :, pf.index(n)]
    israce = (g("trial") != 1) & np.isfinite(g("days_before")) & np.isfinite(g("finish")) & (g("finish") > 0)
    rk = np.cumsum(israce, 1); rows = np.arange(N); has = israce.any(1); j0 = israce.argmax(1)
    last = lambda n: np.where(has, g(n)[rows, j0], np.nan)
    prior = israce & (rk >= 2) & (rk <= 6); npri = prior.sum(1)
    with np.errstate(all="ignore"):
        usual_set = np.nanmedian(np.where(prior, g("settle"), np.nan), 1); usual_fin = np.nanmedian(np.where(prior, g("finish"), np.nan), 1)
    ls, lf, lm, lr = last("settle"), last("finish"), last("margin"), last("runners")
    enough = npri >= 3
    G = {
     "Settled 8th+ last start, usually settles top 6": enough & (ls >= 8) & (usual_set <= 6),
     "  ... and finished 7th+ last start too": enough & (ls >= 8) & (usual_set <= 6) & (lf >= 7),
     "  ... but still finished top 6": enough & (ls >= 8) & (usual_set <= 6) & (lf <= 6),
     "Finished 7th+ last start, usually finishes top 6": enough & (lf >= 7) & (usual_fin <= 6),
     "  ... beaten 5+ lengths": enough & (lf >= 7) & (usual_fin <= 6) & (lm >= 5),
     "  ... usually finishes top 3": enough & (lf >= 7) & (usual_fin <= 3),
     "Finished 7th+ last start, usually finishes 7th+ (control)": enough & (lf >= 7) & (usual_fin > 6),
     "Settled 8th+ last start, usually settles 8th+ (control)": enough & (ls >= 8) & (usual_set >= 8),
    }
    return {k: np.asarray(v, bool) for k, v in G.items()}
rng = np.random.default_rng(0)
def ae(m, won, p, ri, nr, B=500):
    races = np.unique(ri[m])
    if len(races) < 20: return None
    w = np.bincount(ri[m], won[m], nr)[races]; e = np.bincount(ri[m], p[m], nr)[races]
    I = rng.integers(0, len(races), (B, len(races))); bs = w[I].sum(1) / e[I].sum(1)
    return int(m.sum()), int(w.sum()), w.sum() / e.sum(), np.percentile(bs, 5), np.percentile(bs, 95)
fm = lambda a: "n/a" if a is None else f"{a[2]:.2f} ({a[3]:.2f}-{a[4]:.2f})"
# ---- history
z = dict(np.load("ds/model_ds.npz", allow_pickle=False)); ri = z["race_idx"]; nr = ri.max() + 1; date = z["date"][ri]
bsp = z["bsp"]; fin = z["finish"]; won = (fin == 1).astype(float); inv = np.where(bsp > 1, 1 / bsp, np.nan)
pb = inv / np.bincount(ri, np.nan_to_num(inv), nr)[ri]; pm = np.load("p_oof_blend9.npy")
ok = np.isfinite(pb) & np.isfinite(pm) & (fin > 0); H = [ok & (date < "2026-03-01"), ok & (date >= "2026-03-01")]
G = groups(z)
print("HISTORY, Jul 2025 - Oct 2026 (1.00 = priced right; ranges are 90%)")
print("| Group | Runners | Won | vs BSP 1st half | vs BSP 2nd half | vs our price 1st | vs our price 2nd |\n|---|---|---|---|---|---|---|")
for k, m0 in G.items():
    a = [ae(m0 & h, won, pb, ri, nr) for h in H] + [ae(m0 & h, won, pm, ri, nr) for h in H]
    print(f"| {k} | {(m0&ok).sum()} | {int(won[m0&ok].sum())} | " + " | ".join(fm(x) for x in a) + " |")
print("\nBack at BSP, 8% commission, both halves pooled")
print("| Group | Half | under $5 | $5-$13 | $13+ | all |\n|---|---|---|---|---|---|")
for k in list(G)[:6]:
    for hn, h in (("1st", H[0]), ("2nd", H[1])):
        cells = []
        for lo, hi in ((1, 5), (5, 13), (13, 1e9), (1, 1e9)):
            m = G[k] & h & (bsp >= lo) & (bsp < hi); pl = np.where(won[m] == 1, (bsp[m] - 1) * 0.92, -1.0)
            cells.append(f"{100*pl.mean():+.1f}% ({m.sum()})" if m.sum() else "-")
        print(f"| {k.strip()} | {hn} | " + " | ".join(cells) + " |")
# ---- live month
L = "/home/user/fk-model/data/live_bets"; norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
rows = []
for res in sorted(glob.glob(f"{L}/*-results.txt")):
    Pfx = os.path.basename(res)[:-len("-results.txt")]; TAG = Pfx.replace("-", "")
    v6 = sorted(glob.glob(f"{L}/{Pfx}-r*-v6.json")); npz = f"{TAG}-scr.npz"
    if not v6 or not os.path.exists(npz): continue
    R = {}
    for l in open(res):
        mm = re.match(r"R(\d+) (.+?)\s+finish (\d+)\s+SP (\S+)\s+BSP (\S+)", l)
        if mm:
            try: b_ = float(mm.group(5))
            except ValueError: b_ = np.nan
            R[(int(mm.group(1)), norm(mm.group(2)))] = (int(mm.group(3)), b_)
    pl_ = {(int(x["race"]), norm(x["horse"])): float(x["p"]) for x in json.load(open(v6[-1])) if x.get("p")}
    zz = dict(np.load(npz, allow_pickle=True)); Gz = groups(zz); rz = zz["race_idx"]; rn = np.asarray(zz["race_number"])[rz]
    for i in range(len(rz)):
        kk = (int(rn[i]), norm(zz["name"][i]))
        if kk in R and kk in pl_ and R[kk][0] >= 1:
            rows.append((f"{Pfx}|{kk[0]}", pl_[kk], R[kk][0] == 1, R[kk][1]) + tuple(Gz[g_][i] for g_ in G))
key = np.array([r[0] for r in rows]); u, lri = np.unique(key, return_inverse=True); lnr = len(u)
lp = np.array([r[1] for r in rows]); lp = lp / np.bincount(lri, lp, lnr)[lri]; lw = np.array([r[2] for r in rows], float); lb = np.array([r[3] for r in rows])
okr = np.bincount(lri, lw, lnr)[lri] == 1; li = np.where(lb > 1, 1 / lb, np.nan); lpb = li / np.bincount(lri, np.nan_to_num(li), lnr)[lri]
print(f"\nLIVE MONTH, 13 Nov - 9 Dec: {len(rows)} runners, {lnr} races, against our live price")
print("| Group | Runners | Won | Our price expected | Won / ours | Won / BSP |\n|---|---|---|---|---|---|")
for j, k in enumerate(G):
    m = okr & np.array([r[4 + j] for r in rows], bool); mb = m & np.isfinite(lpb)
    print(f"| {k} | {m.sum()} | {int(lw[m].sum())} | {lp[m].sum():.1f} | {lw[m].sum()/max(lp[m].sum(),1e-9):.2f} | {lw[mb].sum()/max(lpb[mb].sum(),1e-9):.2f} |")
