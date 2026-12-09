"""ALL of the day's candidate inputs in the model at once (10 Dec 2026, founder: "If it makes our model slightly better,
wouldn't we incorporate all of these?"). Base trees against base + every candidate: the step-up inputs (t_stepup_ab.py),
the five scan gaps (t_scan_ab.py), went-back-last-start (t_goback.py), wide-draw-then-inside (t_wide_back.py) and each
stable's inside-against-wide record against BSP, counted only from races BEFORE each race's date. Stage-1 trees, 3 seeds,
trained before 3 Jun 2026, scored 3 Jun - 9 Nov; 15 Oct - 9 Nov is the month no choice was made on.
    python3.13 t_all_ab.py DATASET.npz"""

import collections, math, re, sys, time
import numpy as np
import lab, bench as b, price_day as pdm, stage2, stake_rule

D = b.load(sys.argv[1]); ri = D["race_idx"]; nR = D["n_races"]
F, nm = pdm.inputs()
TR = stage2.trials(D["P"], D["past_fields"], ri); SEC = stage2.sections(D["S"], D["sec_fields"], D["P"], D["past_fields"], ri, nR)
F = np.hstack([F, TR, SEC]).astype(np.float32); F[~np.isfinite(F)] = np.nan
nm = list(nm) + [f"tr_{i}" for i in range(TR.shape[1])] + [f"sec_{i}" for i in range(SEC.shape[1])]
print(f"{len(ri)} runners, {nR} races, {F.shape[1]} inputs", flush=True)

# ---- the scan's inputs ---------------------------------------------------------------------------------------------
import re
rdate = D["date"].astype(str); rdist = D["distance"].astype(float); N = len(ri)
Pp = D["P"].astype(float); pf = list(D["past_fields"]); g = lambda n: Pp[:, :, pf.index(n)]
israce = (g("trial") != 1) & np.isfinite(g("days_before")); rows = np.arange(N); has1 = israce.any(1); j0 = israce.argmax(1)
lf = np.where(has1, g("finish")[rows, j0], np.nan)
nj = lambda s: re.sub(r"\(.*?\)", "", str(s)).strip().lower()
jk = np.array([nj(x) for x in D["jockey"]]); pj = D["past_jockeys"]; ljk = np.array([nj(pj[i, j0[i]]) if has1[i] else "" for i in range(N)])
known = has1 & (ljk != "") & (jk != ""); jsame = np.where(known, (ljk == jk).astype(float), np.nan)
col = lambda n: D["X"][:, list(D["cols"]).index(n)].astype(float)
field = np.bincount(ri, minlength=nR)[ri]
tloc = np.array([re.sub(r"[^a-z]", "", str(t).lower()) for t in D["training_location"]])
strip = lambda t: re.sub(r"[^a-z]", "", str(t).lower().replace(" park", "").replace(" synthetic", "").replace(" hillside", "").replace(" lakeside", "").replace(" heath", ""))
trk = np.array([strip(t) for t in D["track"]])[ri]
home = np.where(tloc != "", (tloc == trk).astype(float), np.nan)
nhome = np.bincount(ri, weights=np.nan_to_num(home), minlength=nR)[ri]
going = np.asarray(D["going"], float)[ri]; wet = np.isin(going, [2, 3]).astype(float)
wetw = np.nan_to_num(col("f_goingForm_slow_w")) + np.nan_to_num(col("f_goingForm_heavy_w"))
wets = np.nan_to_num(col("f_goingForm_slow_s")) + np.nan_to_num(col("f_goingForm_heavy_s"))
habit = col("raw_settle_share"); lead = np.where(np.isfinite(habit), (habit <= 0.15).astype(float), np.nan)
nlead = np.bincount(ri, weights=np.nan_to_num(lead), minlength=nR)[ri]
dsw = col("daysSinceLastWin"); lsw = np.where(has1, (lf == 1).astype(float), np.nan)
SU = np.column_stack([home, nhome / np.maximum(field, 1), lsw, jsame, lsw * jsame, np.where(dsw > 0, np.minimum(dsw, 400), np.nan),
                      wet * wetw, wet * np.where(wets > 0, wetw / np.maximum(wets, 1), np.nan), nlead, lead * nlead,
                      np.where(np.isfinite(habit), habit * nlead, np.nan)]).astype(np.float32)
sun = ["sc_home_track", "sc_home_share", "sc_last_won", "sc_same_jockey", "sc_won_same_jockey", "sc_days_since_win", "sc_wet_wins_today",
       "sc_wet_strike_today", "sc_n_leaders", "sc_leader_x_n", "sc_habit_x_n"]
for k, n in enumerate(sun):
    v = SU[:, k]; print(f"  {n:20} finite {np.isfinite(v).mean():.2f}  mean {np.nanmean(v):+.3f}  sd {np.nanstd(v):.3f}")


# ---- step-up inputs (t_stepup_ab.py) --------------------------------------------------------------------------------
trial_ = g("trial") == 1
Dp = np.where(trial_ | ~(g("distance") > 0), np.nan, g("distance")); Rt = np.where(trial_, np.nan, g("rating"))
okd = np.isfinite(Dp); hasd = okd.any(1); firstd = okd.argmax(1)
lastd = np.where(hasd, Dp[rows, firstd], np.nan); today = rdist[ri]
with np.errstate(all="ignore"):
    maxd = np.nanmax(Dp, 1); meand = np.nanmean(np.where(np.cumsum(okd, 1) <= 3, Dp, np.nan), 1)
    bi = np.nanargmax(np.where(np.isfinite(Rt) & okd, Rt, -np.inf), 1); hasr = (np.isfinite(Rt) & okd).any(1)
bestd = np.where(hasr, Dp[rows, bi], np.nan); chd = today - lastd
SUa = np.column_stack([chd, np.log(today / lastd), today - maxd, today - meand, today - bestd]).astype(np.float32)
suna = ["su_change_m", "su_change_log", "su_vs_longest", "su_vs_last3", "su_vs_best_run"]
# ---- went back / wide then inside (t_goback.py, t_wide_back.py) -----------------------------------------------------
shr = lambda s_, n_: (s_ - 1) / np.maximum(n_ - 1, 1)
okr2 = (g("trial") != 1) & np.isfinite(g("finish")) & (g("finish") > 0) & np.isfinite(g("settle")) & (g("runners") >= 2)
rk2 = np.cumsum(okr2, 1); has2 = okr2.any(1); j2 = okr2.argmax(1); L2 = lambda n: np.where(has2, g(n)[rows, j2], np.nan)
pri2 = okr2 & (rk2 >= 2) & (rk2 <= 6)
with np.errstate(all="ignore"):
    us_set = np.nanmedian(np.where(pri2, shr(g("settle"), g("runners")), np.nan), 1); us_fin = np.nanmedian(np.where(pri2, shr(g("finish"), g("runners")), np.nan), 1)
enough2 = pri2.sum(1) >= 3; us_set = np.where(enough2, us_set, np.nan); us_fin = np.where(enough2, us_fin, np.nan)
l_n = L2("runners"); l_ss = shr(L2("settle"), l_n); l_fs = shr(L2("finish"), l_n); lbr = L2("barrier"); l_bs = np.where(lbr >= 1, shr(lbr, l_n), np.nan)
barr = col("barrier"); now_bs = shr(barr, field.astype(float))
GB = np.column_stack([l_ss - us_set, l_fs - us_fin, l_bs, l_ss, now_bs - l_bs, (l_ss - us_set) * (l_bs - now_bs)]).astype(np.float32)
gbn = ["gb_settle_vs_usual", "gb_finish_vs_usual", "gb_last_barrier_share", "gb_last_settle_share", "gb_draw_change", "gb_back_x_draw_gain"]
# ---- each stable's inside-against-wide record, from earlier races only ----------------------------------------------
bsp_ = np.asarray(D["bsp"], float); won_ = np.asarray(D["finish"]) == 1
inv_ = np.where(bsp_ > 1, 1 / bsp_, np.nan); tot_ = np.bincount(ri, weights=np.nan_to_num(inv_), minlength=nR); pbs = inv_ / np.maximum(tot_[ri], 1e-9)
dgp = np.where(barr <= 4, 0, np.where(barr <= 8, 1, 2)); trn = np.asarray(D["trainer"]).astype(str)
acc = collections.defaultdict(lambda: np.zeros(4)); TE = np.full(len(ri), np.nan)
order_r = np.argsort(rdate, kind="stable"); byrace = collections.defaultdict(list)
for i_ in range(len(ri)): byrace[ri[i_]].append(i_)
k_ = 0; rdts = rdate[order_r]
while k_ < len(order_r):
    d0 = rdts[k_]; grp = []
    while k_ < len(order_r) and rdts[k_] == d0: grp.append(order_r[k_]); k_ += 1
    for r_ in grp:
        for i_ in byrace[r_]:
            a_ = acc[trn[i_]]; TE[i_] = np.log((a_[0] + 3) / (a_[1] + 3)) - np.log((a_[2] + 3) / (a_[3] + 3))
    for r_ in grp:
        for i_ in byrace[r_]:
            if not np.isfinite(pbs[i_]) or dgp[i_] == 1: continue
            a_ = acc[trn[i_]]; o_ = 0 if dgp[i_] == 0 else 2; a_[o_] += won_[i_]; a_[o_ + 1] += pbs[i_]
TB2 = np.column_stack([TE, TE * np.where(dgp == 0, 1.0, np.where(dgp == 2, -1.0, 0.0))]).astype(np.float32)
tbn2 = ["tr_inside_edge", "tr_inside_edge_x_draw"]
SU = np.hstack([SU, SUa, GB, TB2]); sun = sun + suna + gbn + tbn2
print(f"  all candidate inputs: {len(sun)}")
for k__, n__ in enumerate(suna + gbn + tbn2):
    v = (np.hstack([SUa, GB, TB2]))[:, k__]; print(f"  {n__:24} finite {np.isfinite(v).mean():.2f}  mean {np.nanmean(v):+.3f}  sd {np.nanstd(v):.3f}")

# ---- train both arms, score the holdout ----------------------------------------------------------------------------
lab.D = D; lab.ri0 = ri
races = np.arange(nR); train = races[rdate < "2026-06-03"]; q = D["q"]
hold = ri_in = None
date = rdate[ri]


def fit(FF, NN, label, seeds=3):
    preds = []
    for s in range(seeds):
        t1 = time.time(); bst, _ = lab.train(FF, NN, train, q, params=dict(feature_fraction=0.2, extra_trees=True), seed=s, fixed_rounds=4000)
        preds.append(np.log(b.softmax_races(bst.predict(FF)))); print(f"{label} seed {s} {time.time()-t1:.0f}s", flush=True)
    return b.softmax_races(np.mean(preds, 0)), bst


P0, _ = fit(F, nm, "base")
F1 = np.hstack([F, SU]); P1, bst1 = fit(F1, nm + sun, "+all candidates")
np.savez("all_ab_preds.npz", p0=P0, p1=P1)
imp = bst1.feature_importance("gain"); tot = imp.sum()
print("candidates' share of the model's gain:", ", ".join(f"{n} {100*imp[len(nm)+k]/tot:.2f}%" for k, n in enumerate(sun)))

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


def kl(p, hm):
    hri = np.unique(ri[hm], return_inverse=True)[1]; nh = hri.max() + 1; qh = q[hm]; ph = p[hm]
    ok = np.bincount(hri, weights=(qh > 0), minlength=nh) == np.bincount(hri, minlength=nh); m = ok[hri]
    return np.sum(np.where(qh[m] > 0, qh[m] * np.log(np.maximum(qh[m], 1e-300) / np.maximum(ph[m], 1e-12)), 0)) / ok.sum()


def ll(p, hm):
    m = hm & won; return -np.mean(np.log(np.maximum(p[m], 1e-12)))


print("\n| period | inputs | KL to BSP | log loss (winners) | bets | winners | staked | profit | ROI |\n|---|---|---|---|---|---|---|---|---|")
for pname, hm in (("3 Jun - 8 Oct", (date >= "2026-06-03") & (date < "2026-10-09")), ("9 Oct - 9 Nov (live weeks)", date >= "2026-10-09"),
                  ("all 3 Jun - 9 Nov", date >= "2026-06-03")):
    for k, p in (("current inputs", P0), ("+ all candidates", P1)):
        n, w, st, pl = run(p, hm)
        print(f"| {pname} | {k} | {kl(p, hm):.4f} | {ll(p, hm):.4f} | {n} | {int(w)} | {st:.1f}u | {pl:+.1f}u | {pl/max(st,1e-9):+.1%} |")


print("\nThe five gaps in the holdout: winners against each arm's own expectation (1.00 = priced right)")
print("| gap | period | runners | won | current inputs | + scan inputs |\n|---|---|---|---|---|---|")
GAPS = (("last-start winner, same jockey", (lsw == 1) & (jsame == 1)), ("trained at today's course", home == 1),
        ("wet track, wet winner before", (wet == 1) & (wetw >= 1)), ("won within 30 days", (dsw > 0) & (dsw <= 30)),
        ("habitual leader, 3+ leaders", (lead == 1) & (nlead >= 3)))
for gname, gm in GAPS:
    for pname, hm in (("3 Jun - 14 Oct", (date >= "2026-06-03") & (date < "2026-10-15")), ("15 Oct - 9 Nov (blind)", date >= "2026-10-15")):
        m = hm & gm & np.isfinite(bs)
        print(f"| {gname} | {pname} | {m.sum()} | {int(won[m].sum())} | {won[m].sum()/P0[m].sum():.2f} | {won[m].sum()/P1[m].sum():.2f} |")
rng = np.random.default_rng(0)
print("\nGain on winners (log of our chance for the winner, + scan inputs minus current), 90% range by resampling winners")
for pname, hm in (("3 Jun - 14 Oct", (date >= "2026-06-03") & (date < "2026-10-15")), ("15 Oct - 9 Nov (blind)", date >= "2026-10-15"), ("all", date >= "2026-06-03")):
    d = (np.log(P1) - np.log(P0))[hm & won]; bsd = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)]
    print(f"  {pname}: {len(d)} winners, {d.mean():+.4f} ({np.percentile(bsd,5):+.4f} to {np.percentile(bsd,95):+.4f}), above zero in {np.mean(np.array(bsd)>0):.0%} of resamples")
