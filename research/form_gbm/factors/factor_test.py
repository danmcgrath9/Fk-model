"""Factor tests against BSP (9 Dec 2026, founder: "Test everything like this"). For each pre-race factor group: winners vs
BSP-implied winners (A/E) in the first half (Jul 2025 - Feb 2026) and, separately, the second (Mar - Oct 2026), with 90%
ranges by resampling races. A group only counts if BOTH halves sit outside 1.00 on the same side."""
import numpy as np, sys, re, collections
S = sys.argv[1]
z = np.load(f"{S}/model/ds/model_ds.npz", allow_pickle=False); c = list(z["cols"]); X = z["X"]
col = lambda n: X[:, c.index(n)]
ri = z["race_idx"]; date = z["date"][ri]
bsp = z["bsp"]; fin = z["finish"]; inv = np.where(bsp > 1, 1 / bsp, np.nan)
tot = np.bincount(ri, weights=np.nan_to_num(inv), minlength=ri.max() + 1); p = inv / tot[ri]
ok = np.isfinite(p) & (fin > 0); H = [ok & (date < "2026-03-01"), ok & (date >= "2026-03-01")]
rng = np.random.default_rng(0)
def ae(m, B=400):
    races = np.unique(ri[m]); nr = ri.max() + 1
    w = np.bincount(ri[m], weights=(fin[m] == 1).astype(float), minlength=nr)[races]; e = np.bincount(ri[m], weights=p[m], minlength=nr)[races]
    bs = [w[i].sum() / e[i].sum() for i in (rng.integers(0, len(races), len(races)) for _ in range(B))]
    return int(w.sum()), e.sum(), w.sum() / e.sum(), np.percentile(bs, [5, 95])
days = col("daysSinceLastRace"); appr = col("raw_apprentice_claim"); bar = col("barrier"); fld = z["field"][ri].astype(float)
bshare = (bar - 1) / np.maximum(fld - 1, 1)
P = z["P"]; pf = list(z["past_fields"]); Dp = np.where(P[:, :, pf.index("trial")] == 1, np.nan, P[:, :, pf.index("distance")]); okd = np.isfinite(Dp) & (Dp > 0); lastd = np.where(okd.any(1), Dp[np.arange(len(Dp)), okd.argmax(1)], np.nan); dch = np.where(lastd > 0, z["distance"][ri] - lastd, np.nan)
lastgap = P[:, 1, pf.index("days_before")] - P[:, 0, pf.index("days_before")]
F = {
 "First starter": days < 0, "First-up (60+ days off)": days >= 60,
 "Second-up (last run was first-up)": (days >= 0) & (days < 60) & (lastgap >= 60),
 "Back within 14 days": (days >= 0) & (days <= 14), "Off 15-35 days": (days > 14) & (days <= 35),
 "Blinkers on first time": col("gd_blinkers_on1") == 1, "Blinkers off": col("gd_blinkers_off") == 1, "Any gear change": col("gear_changes") >= 1,
 "Apprentice claiming 3-4kg": appr >= 3, "Apprentice claiming 1.5-2kg": (appr > 0) & (appr < 3),
 "Inside barrier (inner fifth of field)": (bshare <= 0.2) & (fld >= 8), "Wide barrier (outer fifth of field)": (bshare >= 0.8) & (fld >= 8),
 "Step up 300m+ (from last race, trials ignored)": dch >= 300, "Step up 100-299m": (dch >= 100) & (dch < 300), "Same trip (within 99m)": np.abs(dch) < 100, "Drop back 100-299m": (dch <= -100) & (dch > -300), "Drop back 300m+": dch <= -300,
}
print("| Factor | Runners | 1st half A/E (90%) | 2nd half A/E (90%) | Holds? |\n|---|---|---|---|---|")
for name, m0 in F.items():
    m0 = m0 & np.isfinite(p)
    r = [ae(m0 & h) for h in H]
    holds = "YES" if (r[0][3][0] > 1 and r[1][3][0] > 1) or (r[0][3][1] < 1 and r[1][3][1] < 1) else "no"
    print(f"| {name} | {(m0&ok).sum()} | {r[0][2]:.2f} ({r[0][3][0]:.2f}-{r[0][3][1]:.2f}) | {r[1][2]:.2f} ({r[1][3][0]:.2f}-{r[1][3][1]:.2f}) | {holds} |")
# trainers, the jockey way: does a trainer's first-half A/E carry into the second?
tr = np.array([t.strip().lower() for t in z["trainer"]])
def tab(m):
    w, e, n = collections.Counter(), collections.Counter(), collections.Counter()
    for t, won, pp in zip(tr[m], fin[m] == 1, p[m]): w[t] += won; e[t] += pp; n[t] += 1
    return w, e, n
(w1, e1, n1), (w2, e2, n2) = tab(H[0]), tab(H[1])
both = [t for t in n1 if n1[t] >= 60 and n2[t] >= 60]
a1 = np.array([(w1[t] + 10) / (e1[t] + 10) for t in both]); a2 = np.array([(w2[t] + 10) / (e2[t] + 10) for t in both])
rr = np.corrcoef(a1, a2)[0, 1]; null = np.array([np.corrcoef(rng.permutation(a1), a2)[0, 1] for _ in range(2000)])
order = [t for _, t in sorted(zip(a1, both), reverse=True)]
gap = lambda top, bot: sum(w2[t] for t in top) / sum(e2[t] for t in top) - sum(w2[t] for t in bot) / sum(e2[t] for t in bot)
g = gap(order[:15], order[-15:]); nd = []
for _ in range(1000):
    pr = list(rng.permutation(both)); nd.append(gap(pr[:15], pr[-15:]))
print(f"\nTrainers ({len(both)} with 60+ runners in both halves): first-half A/E vs second-half correlation {rr:.2f} "
      f"(shuffled 95th pct {np.percentile(null,95):.2f}, p = {(null >= rr).mean():.3f}); top 15 minus bottom 15 in the second half {g:+.2f} "
      f"(shuffled 95th pct {np.percentile(nd,95):+.2f}, p = {(np.array(nd) >= g).mean():.3f})")
