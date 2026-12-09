"""Drew wide and went back, now drawn inside (10 Dec 2026, founder: "settles in the back half of the field, my thinking is
draws wide, is a horse that can settle midfield, but has to go back to last or close to from barrier. Then draws 6 next
start and can settle 3 pairs closer", then "we are testing this at open as well, and bsp").
THE GROUP: usually settles midfield or closer (median settle share of its 3-5 race runs before the last one <= 0.6),
LAST start drawn wide (outer 40% of the field, 8+ runners) and settled in the back 30%, TODAY drawn barrier 6 or inside.
Tested three ways: (1) today's races Jul 2025 - Oct 2026 by halves: winners against Form King's open, BSP and our price,
and the return backing at the open (fixed odds, no commission) and at BSP (8% commission); (2) every pair of past runs in
the form (bigger sample, BSP only): does the horse really settle closer, and does it beat its BSP; (3) the live month
against our live price, the open and BSP.
    python3.13 t_wide_back.py"""
import glob, json, os, re, sys, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm"); from opens import parse_opens, book_open
def share(s, n): return (s - 1) / np.maximum(n - 1, 1)
def masks(usual, l_bsh, l_n, l_ssh, now_bar, now_bsh, now_n):
    mid = usual <= 0.6; lw = (l_bsh >= 0.6) & (l_n >= 8); lb = l_ssh >= 0.7; inn = (now_bar >= 1) & (now_bar <= 6)
    return {"THE GROUP: midfield type, wide and back last start, barrier 1-6 today": mid & lw & lb & inn,
            "  usually handy (settle share 0.4 or less)": (usual <= 0.4) & lw & lb & inn,
            "  field of 12+ today": mid & lw & lb & inn & (now_n >= 12),
            "Control: same last start, still wide today (outer 40%)": mid & lw & lb & (now_bsh >= 0.6),
            "Control: went back from an inside draw last start, barrier 1-6 today": mid & (l_bsh <= 0.4) & (l_n >= 8) & lb & inn,
            "Control: usually settles back anyway, wide and back last start, barrier 1-6 today": (usual >= 0.7) & lw & lb & inn}
def runs_from(P, pf):
    g = lambda n: P[:, :, pf.index(n)]
    ok = (g("trial") != 1) & np.isfinite(g("finish")) & (g("finish") > 0) & np.isfinite(g("settle")) & (g("runners") >= 2)
    return g, ok
# ---------------- (1) today's races
z = dict(np.load("ds/model_ds.npz", allow_pickle=False)); ri = z["race_idx"]; nr = ri.max() + 1; N = len(ri); date = z["date"][ri]
col = lambda n: z["X"][:, list(z["cols"]).index(n)].astype(float)
P = z["P"].astype(float); pf = list(z["past_fields"]); g, okr = runs_from(P, pf); rk = np.cumsum(okr, 1); rows = np.arange(N)
has = okr.any(1); j0 = okr.argmax(1); L = lambda n: np.where(has, g(n)[rows, j0], np.nan)
prior = okr & (rk >= 2) & (rk <= 6)
with np.errstate(all="ignore"): usual = np.nanmedian(np.where(prior, share(g("settle"), g("runners")), np.nan), 1)
usual = np.where(prior.sum(1) >= 3, usual, np.nan)
lb_ = L("barrier"); l_n = L("runners"); l_bsh = np.where(lb_ >= 1, share(lb_, l_n), np.nan); l_ssh = share(L("settle"), l_n)
now_n = np.bincount(ri, minlength=nr)[ri].astype(float); now_bar = col("barrier"); now_bsh = share(now_bar, now_n)
M = masks(usual, l_bsh, l_n, l_ssh, now_bar, now_bsh, now_n)
bsp = z["bsp"]; op = z["open"]; fin = z["finish"]; won = (fin == 1).astype(float); pm = np.load("p_oof_blend9.npy")
nz = lambda x: np.where(np.isfinite(x) & (x > 1), 1 / x, np.nan)
def normp(x, r, n):
    i = nz(x); full = np.bincount(r, ~np.isfinite(i), n) == 0; t = np.bincount(r, np.nan_to_num(i), n); return np.where(full[r], i / t[r], np.nan)
pb, po = normp(bsp, ri, nr), normp(op, ri, nr)
base = (fin > 0) & np.isfinite(pb) & np.isfinite(po) & np.isfinite(pm)
H = [("1st half", base & (date < "2026-03-01")), ("2nd half", base & (date >= "2026-03-01"))]
rng = np.random.default_rng(0)
def ae(m, p, r, n, w):
    races = np.unique(r[m])
    if len(races) < 15: return "n/a"
    a = np.bincount(r[m], w[m], n)[races]; e = np.bincount(r[m], p[m], n)[races]
    I = rng.integers(0, len(races), (500, len(races))); bs = a[I].sum(1) / e[I].sum(1)
    return f"{a.sum()/e.sum():.2f} ({np.percentile(bs,5):.2f}-{np.percentile(bs,95):.2f})"
def ret(m, price, comm, w, r, n):
    if m.sum() < 15: return "n/a"
    pl = np.where(w[m] == 1, (price[m] - 1) * (1 - comm), -1.0); races = np.unique(r[m], return_inverse=True)[1]
    s = np.bincount(races, pl); c = np.bincount(races); I = rng.integers(0, len(s), (500, len(s))); bs = s[I].sum(1) / c[I].sum(1)
    return f"{100*pl.mean():+.1f}% ({100*np.percentile(bs,5):+.0f} to {100*np.percentile(bs,95):+.0f})"
print("(1) TODAY'S RACES, Jul 2025 - Oct 2026. Winners / expected (1.00 = priced right), and the return a bet. 90% ranges.")
print("| Group | Half | Runners | Won | vs the open | vs BSP | vs our price | Back at the open | Back at BSP |\n|---|---|---|---|---|---|---|---|---|")
for k, m0 in M.items():
    for hn, h in H:
        m = m0 & h
        print(f"| {k.strip()} | {hn} | {m.sum()} | {int(won[m].sum())} | {ae(m, po, ri, nr, won)} | {ae(m, pb, ri, nr, won)} | {ae(m, pm, ri, nr, won)} | "
              f"{ret(m, op, 0.0, won, ri, nr)} | {ret(m, bsp, 0.08, won, ri, nr)} |", flush=True)
# ---------------- (2) every pair of past runs
pid = z["past_race_ids"]; hid = z["horse_id"]; seen = set(); rec = []
for i in range(N):
    ks = np.where(okr[i])[0]
    for a_ in range(len(ks) - 4):
        k, l, pri = ks[a_], ks[a_ + 1], ks[a_ + 2:a_ + 7]
        key = (pid[i, k], hid[i])
        if not pid[i, k] or key in seen: continue
        seen.add(key)
        rec.append((pid[i, k], P[i, k, pf.index("barrier")], P[i, k, pf.index("runners")], P[i, k, pf.index("settle")], P[i, k, pf.index("finish")],
                    P[i, k, pf.index("bsp")], P[i, l, pf.index("barrier")], P[i, l, pf.index("runners")], P[i, l, pf.index("settle")],
                    np.median(share(P[i, pri, pf.index("settle")], P[i, pri, pf.index("runners")]))))
A = np.array([r[1:] for r in rec], float); rid = np.array([r[0] for r in rec])
yy = np.array(["20" + x.rsplit("_", 2)[1][4:] if x.count("_") >= 2 else "" for x in rid])
nb, nn, ns, nf, nbsp, lbb, ln, ls, us = A.T
Mp = masks(us, np.where(lbb >= 1, share(lbb, ln), np.nan), ln, share(ls, ln), np.where(nb >= 1, nb, np.nan), np.where(nb >= 1, share(nb, nn), np.nan), nn)
okp = np.isfinite(nbsp) & (nbsp > 1); w2 = (nf == 1).astype(float); pr2 = np.where(okp, 1 / nbsp, np.nan)
r2 = np.unique(rid, return_inverse=True)[1]; n2 = r2.max() + 1
print(f"\n(2) EVERY PAIR OF PAST RUNS IN THE FORM ({len(rec)} runs, deduped; BSP as Betfair printed it, book about 1.00)")
print("| Group | Years | Runs | Settled: last start -> this run (share of field, 0 = led, 1 = last) | Positions closer, 12-runner field | Won | vs BSP | Back at BSP |\n|---|---|---|---|---|---|---|---|")
for k, m0 in Mp.items():
    for yn, ym in (("to 2024", yy <= "2024"), ("2025-26", yy >= "2025")):
        m = m0 & ym & okp
        if m.sum() < 15: print(f"| {k.strip()} | {yn} | {m.sum()} | n/a | | | | |"); continue
        a_, b_ = np.mean(share(ls[m], ln[m])), np.mean(share(ns[m], nn[m]))
        print(f"| {k.strip()} | {yn} | {m.sum()} | {a_:.2f} -> {b_:.2f} | {11*(a_-b_):.1f} | {int(w2[m].sum())} | {ae(m, pr2, r2, n2, w2)} | {ret(m, nbsp, 0.08, w2, r2, n2)} |", flush=True)
# ---------------- (3) the live month
Ld = "/home/user/fk-model/data/live_bets"; norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower()); rows3 = []
for res in sorted(glob.glob(f"{Ld}/*-results.txt")):
    Pfx = os.path.basename(res)[:-len("-results.txt")]; TAG = Pfx.replace("-", "")
    v6 = sorted(glob.glob(f"{Ld}/{Pfx}-r*-v6.json")); npz = f"{TAG}-scr.npz"; pfile = f"{Ld}/{Pfx}-prices.txt"
    if not v6 or not os.path.exists(npz) or not os.path.exists(pfile): continue
    R = {}
    for l in open(res):
        mm = re.match(r"R(\d+) (.+?)\s+finish (\d+)\s+SP (\S+)\s+BSP (\S+)", l)
        if mm:
            try: b_ = float(mm.group(5))
            except ValueError: b_ = np.nan
            R[(int(mm.group(1)), norm(mm.group(2)))] = (int(mm.group(3)), b_)
    O = {}
    for l in open(pfile):
        if l.startswith("#"): continue
        p_ = [x.strip() for x in l.split(",")]
        if len(p_) >= 3 and p_[0].isdigit() and p_[2] != "SCR":
            fk, tb = parse_opens(", ".join(p_[3:])); O[(int(p_[0]), norm(p_[1]))] = book_open(fk, tb)
    pl_ = {(int(x["race"]), norm(x["horse"])): float(x["p"]) for x in json.load(open(v6[-1])) if x.get("p")}
    zz = dict(np.load(npz, allow_pickle=True)); rz = zz["race_idx"]; nz_ = rz.max() + 1; Nz = len(rz)
    Pz = zz["P"].astype(float); gz, okz = runs_from(Pz, list(zz["past_fields"])); rkz = np.cumsum(okz, 1); rwz = np.arange(Nz)
    hz = okz.any(1); jz = okz.argmax(1); Lz = lambda n: np.where(hz, gz(n)[rwz, jz], np.nan); prz = okz & (rkz >= 2) & (rkz <= 6)
    with np.errstate(all="ignore"): uz = np.nanmedian(np.where(prz, share(gz("settle"), gz("runners")), np.nan), 1)
    uz = np.where(prz.sum(1) >= 3, uz, np.nan); lbz = Lz("barrier"); lnz = Lz("runners")
    rn = np.asarray(zz["race_number"])[rz]; keys = [(int(rn[i]), norm(zz["name"][i])) for i in range(Nz)]
    live = np.array([k in R and k in pl_ and R[k][0] >= 1 for k in keys]); nowz = np.bincount(rz, weights=live, minlength=nz_)[rz]
    barz = zz["X"][:, list(zz["cols"]).index("barrier")].astype(float)
    Mz = masks(uz, np.where(lbz >= 1, share(lbz, lnz), np.nan), lnz, share(Lz("settle"), lnz), barz, share(barz, nowz), nowz)
    for i in range(Nz):
        if live[i]: rows3.append((f"{Pfx}|{keys[i][0]}", pl_[keys[i]], R[keys[i]][0] == 1, R[keys[i]][1], O.get(keys[i]) or np.nan) + tuple(Mz[k][i] for k in M))
key = np.array([r[0] for r in rows3]); u3, r3 = np.unique(key, return_inverse=True); n3 = len(u3)
lp = np.array([r[1] for r in rows3]); lp = lp / np.bincount(r3, lp, n3)[r3]; lw = np.array([r[2] for r in rows3], float)
lbsp = np.array([r[3] for r in rows3], float); lop = np.array([r[4] for r in rows3], float)
okw = np.bincount(r3, lw, n3)[r3] == 1; lpb, lpo = normp(lbsp, r3, n3), normp(lop, r3, n3)
print(f"\n(3) THE LIVE MONTH, 13 Nov - 9 Dec: {okw.sum()} runners, {n3} races")
print("| Group | Runners | Won | Expected by our price / the open / BSP | Back at the open | Back at BSP |\n|---|---|---|---|---|---|")
for j, k in enumerate(M):
    m = okw & np.array([r[5 + j] for r in rows3], bool); mo = m & np.isfinite(lpo); mb = m & np.isfinite(lpb)
    ro = (np.where(lw[mo] == 1, lop[mo] - 1, -1.0)).mean() if mo.sum() else np.nan; rb = (np.where(lw[mb] == 1, (lbsp[mb] - 1) * 0.92, -1.0)).mean() if mb.sum() else np.nan
    print(f"| {k.strip()} | {m.sum()} | {int(lw[m].sum())} | {lp[m].sum():.1f} / {np.nansum(lpo[mo]):.1f} / {np.nansum(lpb[mb]):.1f} | {100*ro:+.1f}% | {100*rb:+.1f}% |")
