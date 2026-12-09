"""Does a STEP-UP-IN-TRIP input make the model better? (9 Dec 2026, founder: "Test everything like this", then "So when'd you
finish testing to make our model sharper"). The factor tests (docs/TESTING_STANDARD.md) found one thing the market and our
own model both under-rate: a horse stepping up 300m+ from its last RACE (trials ignored) won 1.09x and 1.13x what our
out-of-fold price said in the two halves, and the model's own dist_change input does not carry it (correlation -0.1).
Same harness as t_trackbias_ab.py: stage-1 trees (3 seeds, 4000 rounds), trained on races before 3 Jun 2026, scored on
3 Jun - 9 Nov, with and without the step-up inputs. CAVEAT: the factor was picked knowing Mar-Oct results, so the holdout
is not blind to the choice of input; the trees' use of it is fitted on pre-June races only.
    python3.13 t_stepup_ab.py DATASET.npz"""
import collections, math, re, sys, time
import numpy as np
import lab, bench as b, price_day as pdm, stage2, stake_rule

D = b.load(sys.argv[1]); ri = D["race_idx"]; nR = D["n_races"]
F, nm = pdm.inputs()
TR = stage2.trials(D["P"], D["past_fields"], ri); SEC = stage2.sections(D["S"], D["sec_fields"], D["P"], D["past_fields"], ri, nR)
F = np.hstack([F, TR, SEC]).astype(np.float32); F[~np.isfinite(F)] = np.nan
nm = list(nm) + [f"tr_{i}" for i in range(TR.shape[1])] + [f"sec_{i}" for i in range(SEC.shape[1])]
print(f"{len(ri)} runners, {nR} races, {F.shape[1]} inputs", flush=True)

# ---- step-up inputs: today's trip against the horse's past RACE runs (trials ignored) -----------------------------
rdate = D["date"].astype(str); rdist = D["distance"].astype(float)
Pp = D["P"].astype(float); pf = list(D["past_fields"]); g = lambda n: Pp[:, :, pf.index(n)]
trial = g("trial") == 1
Dp = np.where(trial | ~(g("distance") > 0), np.nan, g("distance")); Rt = np.where(trial, np.nan, g("rating"))
okd = np.isfinite(Dp); has = okd.any(1); first = okd.argmax(1); rows = np.arange(len(ri))
lastd = np.where(has, Dp[rows, first], np.nan); today = rdist[ri]
with np.errstate(all="ignore"):
    maxd = np.nanmax(Dp, 1); meand = np.nanmean(np.where(np.cumsum(okd, 1) <= 3, Dp, np.nan), 1)
    bi = np.nanargmax(np.where(np.isfinite(Rt) & okd, Rt, -np.inf), 1); hasr = (np.isfinite(Rt) & okd).any(1)
bestd = np.where(hasr, Dp[rows, bi], np.nan)
ch = today - lastd
SU = np.column_stack([ch, np.log(today / lastd), (ch >= 300).astype(float) * np.where(has, 1, np.nan), today - maxd,
                      today - meand, today - bestd]).astype(np.float32)
sun = ["su_change_m", "su_change_log", "su_300plus", "su_vs_longest", "su_vs_last3", "su_vs_best_run"]
for k, n in enumerate(sun):
    v = SU[:, k]; print(f"  {n:16} finite {np.isfinite(v).mean():.2f}  mean {np.nanmean(v):+.3f}  sd {np.nanstd(v):.3f}")
col = lambda n: D["X"][:, list(D["cols"]).index(n)].astype(float)
field = np.bincount(ri, minlength=nR)[ri]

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
F1 = np.hstack([F, SU]); P1, bst1 = fit(F1, nm + sun, "+step-up")
np.savez("stepup_ab_preds.npz", p0=P0, p1=P1)
imp = bst1.feature_importance("gain"); tot = imp.sum()
print("step-up share of the model's gain:", ", ".join(f"{n} {100*imp[len(nm)+k]/tot:.2f}%" for k, n in enumerate(sun)))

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
    for k, p in (("current inputs", P0), ("+ step-up", P1)):
        n, w, st, pl = run(p, hm)
        print(f"| {pname} | {k} | {kl(p, hm):.4f} | {ll(p, hm):.4f} | {n} | {int(w)} | {st:.1f}u | {pl:+.1f}u | {pl/max(st,1e-9):+.1%} |")

print("\nStep-ups of 300m+ in the holdout: winners against each arm's own expectation (1.00 = priced right)")
print("| period | inputs | runners | won | model expected | won / expected |\n|---|---|---|---|---|---|")
for pname, hm in (("3 Jun - 8 Oct", (date >= "2026-06-03") & (date < "2026-10-09")), ("9 Oct - 9 Nov (live weeks)", date >= "2026-10-09"),
                  ("all 3 Jun - 9 Nov", date >= "2026-06-03")):
    m = hm & (ch >= 300) & np.isfinite(bs)
    for k, p in (("current inputs", P0), ("+ step-up", P1)):
        print(f"| {pname} | {k} | {m.sum()} | {int(won[m].sum())} | {p[m].sum():.1f} | {won[m].sum()/p[m].sum():.2f} |")
