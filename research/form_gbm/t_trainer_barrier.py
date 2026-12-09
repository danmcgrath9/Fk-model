"""Trainers and barriers (10 Dec 2026, founder: "What about different trainers with different barriers. I know C Maher likes
to use the barrier when drawn well"). (1) Ciaron Maher by draw: winners against the open, BSP and our price, and the return
backing at the open and at BSP, Jul 2025 - Oct 2026 by halves, plus the live month. (2) Does he use the draw: his horses'
past runs (from the form; the trainer is today's, so a few older runs are another stable's), how far forward they settled
from each draw against every other stable's. (3) Every trainer: is a stable's inside-draw edge in the first half still there
in the second? Correlation and top-vs-bottom gap against 2,000 shuffles.
    python3.13 t_trainer_barrier.py"""
import glob, json, os, re, sys, collections, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm"); from opens import parse_opens, book_open
share = lambda s, n: (s - 1) / np.maximum(n - 1, 1)
z = dict(np.load("ds/model_ds.npz", allow_pickle=False)); ri = z["race_idx"]; nr = ri.max() + 1; N = len(ri); date = z["date"][ri]
col = lambda n: z["X"][:, list(z["cols"]).index(n)].astype(float)
bar = col("barrier"); fld = np.bincount(ri, minlength=nr)[ri].astype(float)
dg = np.where(bar <= 4, 0, np.where(bar <= 8, 1, 2)); DG = ["barrier 1-4", "barrier 5-8", "barrier 9+"]
tr = z["trainer"]; maher = tr == "Ciaron Maher"
bsp = z["bsp"]; op = z["open"]; fin = z["finish"]; won = (fin == 1).astype(float); pm = np.load("p_oof_blend9.npy")
def normp(x, r, n):
    i = np.where(np.isfinite(x) & (x > 1), 1 / x, np.nan); full = np.bincount(r, ~np.isfinite(i), n) == 0
    t = np.bincount(r, np.nan_to_num(i), n); return np.where(full[r], i / t[r], np.nan)
pb, po = normp(bsp, ri, nr), normp(op, ri, nr)
base = (fin > 0) & np.isfinite(pb) & np.isfinite(po) & np.isfinite(pm) & np.isfinite(bar)
H = [("1st half", base & (date < "2026-03-01")), ("2nd half", base & (date >= "2026-03-01")), ("both", base)]
rng = np.random.default_rng(0)
def ae(m, p, r=ri, n=nr, w=won):
    races = np.unique(r[m])
    if len(races) < 15: return "n/a"
    a = np.bincount(r[m], w[m], n)[races]; e = np.bincount(r[m], p[m], n)[races]
    I = rng.integers(0, len(races), (500, len(races))); bs = a[I].sum(1) / e[I].sum(1)
    return f"{a.sum()/e.sum():.2f} ({np.percentile(bs,5):.2f}-{np.percentile(bs,95):.2f})"
def ret(m, price, comm, r=ri, w=won):
    if m.sum() < 15: return "n/a"
    pl = np.where(w[m] == 1, (price[m] - 1) * (1 - comm), -1.0); rr = np.unique(r[m], return_inverse=True)[1]
    s = np.bincount(rr, pl); c = np.bincount(rr); I = rng.integers(0, len(s), (500, len(s))); bs = s[I].sum(1) / c[I].sum(1)
    return f"{100*pl.mean():+.1f}% ({100*np.percentile(bs,5):+.0f} to {100*np.percentile(bs,95):+.0f})"
print("(1) CIARON MAHER BY DRAW, Jul 2025 - Oct 2026 (1.00 = priced right; 90% ranges)")
print("| Draw | Half | Runners | Won | vs the open | vs BSP | vs our price | Back at the open | Back at BSP |\n|---|---|---|---|---|---|---|---|---|")
for d in range(3):
    for hn, h in H:
        m = maher & (dg == d) & h
        print(f"| {DG[d]} | {hn} | {m.sum()} | {int(won[m].sum())} | {ae(m, po)} | {ae(m, pb)} | {ae(m, pm)} | {ret(m, op, 0)} | {ret(m, bsp, 0.08)} |", flush=True)
for hn, h in H[2:]:
    m = ~maher & h
    print(f"| every other stable, all draws | {hn} | {m.sum()} | {int(won[m].sum())} | {ae(m, po)} | {ae(m, pb)} | {ae(m, pm)} | {ret(m, op, 0)} | {ret(m, bsp, 0.08)} |")
# (2) does he use the draw: past runs in the form
P = z["P"].astype(float); pf = list(z["past_fields"]); g = lambda n: P[:, :, pf.index(n)]
okp = (g("trial") != 1) & np.isfinite(g("settle")) & (g("runners") >= 8) & (g("barrier") >= 1) & np.isfinite(g("finish")) & (g("finish") > 0)
pid = z["past_race_ids"]; hid = z["horse_id"]; seen = set(); rec = []
for i, j in zip(*np.where(okp)):
    k = (pid[i, j], hid[i])
    if k in seen: continue
    seen.add(k); rec.append((tr[i] == "Ciaron Maher", hid[i], P[i, j, pf.index("barrier")], P[i, j, pf.index("runners")], P[i, j, pf.index("settle")],
                             P[i, j, pf.index("finish")], P[i, j, pf.index("bsp")]))
mh = np.array([r[0] for r in rec]); horse = np.array([r[1] for r in rec]); b_, n_, s_, f_, bp_ = (np.array([r[k] for r in rec], float) for k in range(2, 7))
ssh = share(s_, n_); hmean = collections.defaultdict(list)
for h_, v in zip(horse, ssh): hmean[h_].append(v)
usual = np.array([np.mean(hmean[h_]) for h_ in horse]); nruns = np.array([len(hmean[h_]) for h_ in horse])
pdg = np.where(b_ <= 4, 0, np.where(b_ <= 8, 1, 2)); okk = nruns >= 4
print(f"\n(2) DOES HE USE THE DRAW? {len(rec)} past runs in the form (fields of 8+). Settled position as a share of the field "
      f"(0 = led, 1 = last), against the same horse's average")
print("| Draw | Maher runs | Maher: settled | vs its own average | Other runs | Others: settled | vs their own average |\n|---|---|---|---|---|---|---|")
for d in range(3):
    a = okk & mh & (pdg == d); b2 = okk & ~mh & (pdg == d)
    print(f"| {DG[d]} | {a.sum()} | {ssh[a].mean():.2f} | {np.mean(ssh[a]-usual[a]):+.3f} | {b2.sum()} | {ssh[b2].mean():.2f} | {np.mean(ssh[b2]-usual[b2]):+.3f} |")
okb = okk & np.isfinite(bp_) & (bp_ > 1); w2 = (f_ == 1).astype(float)
print("Past runs against Betfair SP as printed (book about 1.00): Maher " + "; ".join(
    f"{DG[d]} {int(w2[okb & mh & (pdg == d)].sum())} won vs {np.sum(1/bp_[okb & mh & (pdg == d)]):.1f}" for d in range(3)))
# (3) every trainer
def tab(m):
    w, e, n = collections.Counter(), collections.Counter(), collections.Counter()
    for t, ww, pp in zip(tr[m], won[m], pb[m]): w[t] += ww; e[t] += pp; n[t] += 1
    return w, e, n
inn, wid = dg == 0, dg == 2
res = {}
for hn, h in H[:2]:
    wi, ei, ni = tab(h & inn); ww_, ew, nw = tab(h & wid); res[hn] = (wi, ei, ni, ww_, ew, nw)
T = [t for t in set(tr) if all(res[h][2][t] >= 25 and res[h][5][t] >= 25 for h in ("1st half", "2nd half"))]
def edge(hn, t):
    wi, ei, ni, ww_, ew, nw = res[hn]; return np.log((wi[t] + 3) / (ei[t] + 3)) - np.log((ww_[t] + 3) / (ew[t] + 3))
a1 = np.array([edge("1st half", t) for t in T]); a2 = np.array([edge("2nd half", t) for t in T])
r_ = np.corrcoef(a1, a2)[0, 1]; null = np.array([np.corrcoef(rng.permutation(a1), a2)[0, 1] for _ in range(2000)])
print(f"\n(3) EVERY TRAINER: {len(T)} stables with 25+ runners from barrier 1-4 AND from 9+ in both halves. Edge = inside-draw "
      f"winners/BSP over wide-draw winners/BSP. Does a stable's first-half edge carry into the second?")
print(f"  correlation {r_:+.2f}; shuffled 95th pct {np.percentile(null,95):+.2f}; p = {(null >= r_).mean():.3f}")
o = np.argsort(-a1); top = [T[i] for i in o[:8]]
print("  the 8 biggest inside-draw edges in the first half, and the same stables in the second:")
for t in top: print(f"    {t}: {np.exp(edge('1st half', t)):.2f}x -> {np.exp(edge('2nd half', t)):.2f}x")
mi = T.index("Ciaron Maher") if "Ciaron Maher" in T else None
if mi is not None: print(f"  Ciaron Maher: {np.exp(a1[mi]):.2f}x -> {np.exp(a2[mi]):.2f}x (rank {int((a1 > a1[mi]).sum())+1} of {len(T)} in the first half)")
# live month, Maher only
Ld = "/home/user/fk-model/data/live_bets"; norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower()); rows3 = []
for res_ in sorted(glob.glob(f"{Ld}/*-results.txt")):
    Pfx = os.path.basename(res_)[:-len("-results.txt")]; TAG = Pfx.replace("-", "")
    v6 = sorted(glob.glob(f"{Ld}/{Pfx}-r*-v6.json")); npz = f"{TAG}-scr.npz"; pfile = f"{Ld}/{Pfx}-prices.txt"
    if not v6 or not os.path.exists(npz) or not os.path.exists(pfile): continue
    R = {}
    for l in open(res_):
        mm = re.match(r"R(\d+) (.+?)\s+finish (\d+)\s+SP (\S+)\s+BSP (\S+)", l)
        if mm:
            try: bb = float(mm.group(5))
            except ValueError: bb = np.nan
            R[(int(mm.group(1)), norm(mm.group(2)))] = (int(mm.group(3)), bb)
    O = {}
    for l in open(pfile):
        if l.startswith("#"): continue
        p_ = [x.strip() for x in l.split(",")]
        if len(p_) >= 3 and p_[0].isdigit() and p_[2] != "SCR": fk, tb = parse_opens(", ".join(p_[3:])); O[(int(p_[0]), norm(p_[1]))] = book_open(fk, tb)
    pl_ = {(int(x["race"]), norm(x["horse"])): float(x["p"]) for x in json.load(open(v6[-1])) if x.get("p")}
    zz = dict(np.load(npz, allow_pickle=True)); rz = zz["race_idx"]; rn = np.asarray(zz["race_number"])[rz]
    bz = zz["X"][:, list(zz["cols"]).index("barrier")].astype(float)
    for i in range(len(rz)):
        k = (int(rn[i]), norm(zz["name"][i]))
        if k in R and k in pl_ and R[k][0] >= 1:
            rows3.append((f"{Pfx}|{k[0]}", pl_[k], R[k][0] == 1, R[k][1], O.get(k) or np.nan, zz["trainer"][i] == "Ciaron Maher", bz[i], str(zz["trainer"][i])))
key = np.array([r[0] for r in rows3]); u3, r3 = np.unique(key, return_inverse=True); n3 = len(u3)
lp = np.array([r[1] for r in rows3]); lp = lp / np.bincount(r3, lp, n3)[r3]; lw = np.array([r[2] for r in rows3], float)
lb = np.array([r[3] for r in rows3], float); lo = np.array([r[4] for r in rows3], float); lm = np.array([r[5] for r in rows3]); lbar = np.array([r[6] for r in rows3])
okw = np.bincount(r3, lw, n3)[r3] == 1; lpb, lpo = normp(lb, r3, n3), normp(lo, r3, n3)
print(f"\nLIVE MONTH (13 Nov - 9 Dec), Ciaron Maher:")
for d, dm in enumerate((lbar <= 4, (lbar > 4) & (lbar <= 8), lbar > 8)):
    m = okw & lm & dm; mo = m & np.isfinite(lpo); mb = m & np.isfinite(lpb)
    ro = np.where(lw[mo] == 1, lo[mo] - 1, -1.0).mean() if mo.sum() else np.nan; rb = np.where(lw[mb] == 1, (lb[mb] - 1) * 0.92, -1.0).mean() if mb.sum() else np.nan
    print(f"  {DG[d]}: {m.sum()} runners, {int(lw[m].sum())} won; expected {lp[m].sum():.1f} by our price, {np.nansum(lpo[mo]):.1f} by the open, {np.nansum(lpb[mb]):.1f} by BSP; back at the open {100*ro:+.1f}%, at BSP {100*rb:+.1f}%")
# (4) is the stable-level pattern a bet? stables chosen on the FIRST half only, their inside draws backed in the SECOND half
ltrn = np.array([r[7] for r in rows3])
print("\n(4) Stables chosen on the first half by inside-draw edge; their barrier 1-4 runners in the SECOND half and the live month")
print("| Stables | 2nd half runners | Won | vs the open | vs BSP | vs our price | Back at the open | Back at BSP | Live month: runners, won / expected at the open, back at the open |\n|---|---|---|---|---|---|---|---|---|")
for lab_, sel in (("top 10", [T[i] for i in o[:10]]), ("top 20", [T[i] for i in o[:20]]), ("bottom 20", [T[i] for i in o[-20:]])):
    m = np.isin(tr, sel) & inn & H[1][1]
    ml = okw & np.isin(ltrn, sel) & (lbar <= 4) & np.isfinite(lpo)
    rl = np.where(lw[ml] == 1, lo[ml] - 1, -1.0).mean() if ml.sum() else np.nan
    print(f"| {lab_} | {m.sum()} | {int(won[m].sum())} | {ae(m, po)} | {ae(m, pb)} | {ae(m, pm)} | {ret(m, op, 0)} | {ret(m, bsp, 0.08)} | {ml.sum()}, {int(lw[ml].sum())} / {lpo[ml].sum():.1f}, {100*rl:+.1f}% |")
