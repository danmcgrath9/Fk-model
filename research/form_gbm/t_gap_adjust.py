"""A direct fix for the factor scan's model gaps (10 Dec 2026): five multipliers on our price, fitted ONLY on races before
3 Jun 2026 (the out-of-fold price there), applied to the stage-1 price on 3 Jun - 9 Nov, each race renormalised.
p' ~ p x exp(sum of b_g for the groups a runner is in). 15 Oct - 9 Nov is blind to the choice of the five groups.
    python3.13 t_gap_adjust.py"""
import collections, re, sys, numpy as np
import bench as b, stake_rule
def groups(D):
    ri = D["race_idx"]; nR = len(D["race_id"]); N = len(ri); col = lambda n: D["X"][:, list(D["cols"]).index(n)].astype(float)
    Pp = D["P"].astype(float); pf = list(D["past_fields"]); g = lambda n: Pp[:, :, pf.index(n)]
    israce = (g("trial") != 1) & np.isfinite(g("days_before")); rows = np.arange(N); has1 = israce.any(1); j0 = israce.argmax(1)
    lf = np.where(has1, g("finish")[rows, j0], np.nan)
    nj = lambda s: re.sub(r"\(.*?\)", "", str(s)).strip().lower()
    jk = np.array([nj(x) for x in D["jockey"]]); pj = D["past_jockeys"]; ljk = np.array([nj(pj[i, j0[i]]) if has1[i] else "" for i in range(N)])
    jsame = has1 & (ljk != "") & (ljk == jk)
    tloc = np.array([re.sub(r"[^a-z]", "", str(t).lower()) for t in D["training_location"]])
    strip = lambda t: re.sub(r"[^a-z]", "", str(t).lower().replace(" park", "").replace(" synthetic", "").replace(" hillside", "").replace(" lakeside", "").replace(" heath", ""))
    trk = np.array([strip(t) for t in D["track"]])[ri]; going = np.asarray(D["going"], float)[ri]
    wetw = np.nan_to_num(col("f_goingForm_slow_w")) + np.nan_to_num(col("f_goingForm_heavy_w"))
    habit = col("raw_settle_share"); lead = np.nan_to_num((habit <= 0.15).astype(float)); nlead = np.bincount(ri, weights=lead, minlength=nR)[ri]
    dsw = col("daysSinceLastWin")
    G = np.column_stack([(lf == 1) & jsame, (tloc == trk) & (tloc != ""), np.isin(going, [2, 3]) & (wetw >= 1), (dsw > 0) & (dsw <= 30),
                         (lead == 1) & (nlead >= 3)]).astype(float)
    return G
NAMES = ["last-start winner, same jockey", "trained at today's course", "wet track, wet winner before", "won within 30 days", "habitual leader, 3+ leaders"]
def fit(p, G, ri, won, l2=20.0, iters=400, lr=0.5):
    """conditional logit offsets: maximise sum over races of log p'(winner), L2 penalty l2 * |b|^2"""
    bta = np.zeros(G.shape[1]); nR = ri.max() + 1; lp = np.log(np.maximum(p, 1e-12))
    for _ in range(iters):
        u = lp + G @ bta; u -= u.max(); e = np.exp(u); s = np.bincount(ri, e, nR)[ri]; pp = e / s
        grad = (G * (won - pp)[:, None]).sum(0) - 2 * l2 * bta
        hess = (G * G * (pp * (1 - pp))[:, None]).sum(0) + 2 * l2
        bta += lr * grad / hess
    return bta
def apply(p, G, ri, bta):
    u = np.log(np.maximum(p, 1e-12)) + G @ bta; e = np.exp(u - u.max()); return e / np.bincount(ri, e, ri.max() + 1)[ri]
# 1. fit on the pre-June out-of-fold price
D1 = b.load("ds/model_ds.npz"); r1 = D1["race_idx"]; d1 = D1["date"].astype(str)[r1]; p1 = np.load("p_oof_blend9.npy"); w1 = (np.asarray(D1["finish"]) == 1).astype(float)
tr = (d1 < "2026-06-03") & np.isfinite(p1) & (np.asarray(D1["finish"]) > 0)
races = np.unique(r1[tr]); remap = -np.ones(r1.max() + 1, int); remap[races] = np.arange(len(races))
haswin = np.bincount(remap[r1[tr]], w1[tr], len(races)) == 1; tr2 = tr.copy(); tr2[tr] = haswin[remap[r1[tr]]]
G1 = groups(D1); rr = np.unique(r1[tr2], return_inverse=True)[1]
pn = p1[tr2] / np.bincount(rr, p1[tr2])[rr]
bta = fit(pn, G1[tr2], rr, w1[tr2])
print(f"fitted on {tr2.sum()} runners, {rr.max()+1} races before 3 Jun 2026")
for n, v, k in zip(NAMES, bta, range(5)): print(f"  {n}: x{np.exp(v):.3f}  ({int(G1[tr2][:,k].sum())} runners)")
# 2. apply to the holdout stage-1 price (the A/B base arm)
D = b.load("../ds_nov_model_ds.npz"); ri = D["race_idx"]; nR = D["n_races"]; date = D["date"].astype(str)[ri]; q = D["q"]
P0 = np.load("scan_ab_preds.npz")["p0"]; G = groups(D); P1 = apply(P0, G, ri, bta)
field = np.bincount(ri, minlength=nR)[ri]
o = np.asarray(D["open"], float); bs = np.asarray(D["bsp"], float); won = np.asarray(D["finish"], float) == 1
okp = np.isfinite(o) & (o > 1); race_ok = np.bincount(ri, weights=~okp, minlength=nR) == 0
meet = np.char.add(D["track"][ri].astype(str), np.char.add("|", date)); jk = D["jockey"].astype(str)
cnt = collections.Counter(zip(meet, jk)); only = np.array([cnt[(m, x)] == 1 for m, x in zip(meet, jk)])
DED = 0.16; TIERS = (1.0, 1.25, 1.5)
def run(pm, hm):
    base = hm & race_ok[ri] & np.isfinite(bs) & (pm > 0); qq = 1 / np.maximum(pm, 1e-9)
    mo = 0.95 * (1.2 / np.maximum(pm, 1e-9) ** 0.82) ** (1 / 0.78); n = st = pl = w = 0
    for i in np.where(base & (qq >= 1.6) & (qq <= 15) & (o >= mo) & (o < 3 * qq))[0]:
        ch = lambda t: pm[i] ** 0.82 * t ** -0.22
        ts = [mo[i] * s for s in TIERS if mo[i] * s < 3 * qq[i]]; tot = prev = 0.0
        for k, t in enumerate(ts):
            tp = ts[k + 1] if k + 1 < len(ts) else t
            s_ = stake_rule.stake(ch(tp), tp, only[i], field[i]); add = max(0.0, s_ - prev); prev = max(prev, s_)
            if o[i] >= t: tot += add
        if tot > 0:
            n += 1; st += tot; w += won[i]; pl += tot * (o[i] - 1) * (1 - DED) if won[i] else -tot
    return n, w, st, pl
ll = lambda p, hm: -np.mean(np.log(np.maximum(p[hm & won], 1e-12)))
PER = (("3 Jun - 14 Oct", (date >= "2026-06-03") & (date < "2026-10-15")), ("15 Oct - 9 Nov (blind)", date >= "2026-10-15"), ("all 3 Jun - 9 Nov", date >= "2026-06-03"))
print("\n| period | price | log loss (winners) | bets | winners | staked | profit | ROI |\n|---|---|---|---|---|---|---|---|")
for pname, hm in PER:
    for k, p in (("current", P0), ("+ five multipliers", P1)):
        n, w, st, pl = run(p, hm); print(f"| {pname} | {k} | {ll(p, hm):.4f} | {n} | {int(w)} | {st:.1f}u | {pl:+.1f}u | {pl/max(st,1e-9):+.1%} |")
rng = np.random.default_rng(0)
print("\nGain on winners (log chance of the winner, adjusted minus current), 90% range by resampling RACES")
for pname, hm in PER:
    d = (np.log(P1) - np.log(P0))[hm & won]; bsd = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
    print(f"  {pname}: {len(d)} winners, {d.mean():+.4f} ({np.percentile(bsd,5):+.4f} to {np.percentile(bsd,95):+.4f}), above zero in {np.mean(np.array(bsd)>0):.0%} of resamples")
print("\nEach multiplier on its own (gain on winners, all 3 Jun - 9 Nov; and the blind month)")
for k, n in enumerate(NAMES):
    b1 = np.zeros(5); b1[k] = bta[k]; Pk = apply(P0, G, ri, b1)
    r = []
    for pname, hm in (PER[2], PER[1]):
        d = (np.log(Pk) - np.log(P0))[hm & won]; bsd = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        r.append(f"{d.mean():+.4f} ({np.mean(np.array(bsd)>0):.0%} above zero)")
    print(f"  {n}: all {r[0]}; blind month {r[1]}")
np.savez("gap_adjust_preds.npz", p0=P0, p1=P1, beta=bta)
