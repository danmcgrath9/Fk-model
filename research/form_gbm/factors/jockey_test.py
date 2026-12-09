"""Jockey test (9 Dec 2026, founder: "Test everything like this"). Does a Victorian jockey win more (or less) than BSP says,
and does it persist? Jockeys ranked on the first half (Jul 2025 - Feb 2026), measured on the second (Mar - Oct 2026).
A/E = winners / BSP-implied winners (BSP normalised per race). Control: 1,000 random re-labellings of which jockeys are
'top'. Also the pasted top-20 list (a national ranking), and the riders on it who ride in Victoria."""
import numpy as np, sys, re, collections
S = sys.argv[1]
z = np.load(f"{S}/model/ds/model_ds.npz", allow_pickle=False)
ri = z["race_idx"]; date = z["date"][ri]; jk = np.array([re.sub(r"\s*\(a\d*\)|\s*\(.*?\)", "", j).strip().lower() for j in z["jockey"]])
bsp = z["bsp"]; fin = z["finish"]; inv = np.where(bsp > 1, 1 / bsp, np.nan)
tot = np.bincount(ri, weights=np.nan_to_num(inv), minlength=ri.max() + 1); p = inv / tot[ri]
ok = np.isfinite(p) & (fin > 0) & (jk != "")
first = ok & (date < "2026-03-01"); second = ok & (date >= "2026-03-01")
print(f"rides: first half {first.sum()}, second half {second.sum()}; jockeys {len(set(jk[ok]))}")
def tab(m):
    w = collections.Counter(); e = collections.Counter(); n = collections.Counter()
    for j, won, pp in zip(jk[m], fin[m] == 1, p[m]): w[j] += won; e[j] += pp; n[j] += 1
    return w, e, n
w1, e1, n1 = tab(first); w2, e2, n2 = tab(second)
both = [j for j in n1 if n1[j] >= 60 and n2[j] >= 60]
# shrunk A/E: (wins + k) / (expected + k) with k = 10 expected winners of prior at 1.00
sh = lambda w, e, j: (w[j] + 10) / (e[j] + 10)
a1 = np.array([sh(w1, e1, j) for j in both]); a2 = np.array([sh(w2, e2, j) for j in both])
r = np.corrcoef(a1, a2)[0, 1]
rng = np.random.default_rng(0)
null = np.array([np.corrcoef(rng.permutation(a1), a2)[0, 1] for _ in range(2000)])
print(f"\n{len(both)} jockeys with 60+ rides in both halves. Does a jockey's first-half A/E carry into the second half?")
print(f"  correlation {r:.2f}; shuffled control 95th pct {np.percentile(null,95):.2f}; p = {(null >= r).mean():.3f}")
def grp(js, w, e):
    W = sum(w[j] for j in js); E = sum(e[j] for j in js); return W, E, (W / E if E else np.nan)
order = [j for _, j in sorted(zip(a1, both), reverse=True)]
for k in (10, 20):
    top, bot = order[:k], order[-k:]
    W, E, A = grp(top, w2, e2); Wb, Eb, Ab = grp(bot, w2, e2)
    nulld = []
    for _ in range(1000):
        pr = list(rng.permutation(both)); nulld.append(grp(pr[:k], w2, e2)[2] - grp(pr[-k:], w2, e2)[2])
    nulld = np.array(nulld)
    print(f"  top {k} of the first half, in the second: {W} won vs {E:.1f} expected, A/E {A:.2f}; bottom {k}: A/E {Ab:.2f}; "
          f"gap {A-Ab:+.2f}, shuffled 95th pct {np.percentile(nulld,95):+.2f}, p = {(nulld >= A-Ab).mean():.3f}")
print("\nThe top-20 list's riders who ride in Victoria (whole period, A/E against BSP):")
lst = ["james mcdonald", "william pike", "blake shinn", "nash rawiller", "mark zahra", "jamie melham", "craig williams",
       "ryan maloney", "zac lloyd", "damian lane", "adam hyeronimus", "tommy berry", "ben melham", "jason collett",
       "chris parnham", "tim clark", "ethan brown", "brad parnham", "joshua parr", "a bullock"]
wa, ea, na = tab(ok)
key = lambda s: re.sub(r"[^a-z]", "", s)
idx = {key(j): j for j in na}
rows = []
for name in lst:
    j = idx.get(key(name)) or next((v for k_, v in idx.items() if k_.endswith(key(name.split()[-1])) and k_[:1] == key(name)[:1]), None)
    if j and na[j] >= 20: rows.append((name, na[j], wa[j], ea[j]))
for name, n_, w_, e_ in rows: print(f"  {name}: {n_} rides, {w_} won vs {e_:.1f} expected, A/E {w_/e_:.2f}")
W = sum(r_[2] for r_ in rows); E = sum(r_[3] for r_ in rows)
races = np.unique(ri[ok])
print(f"  together: {W} won vs {E:.1f} expected, A/E {W/E:.2f}")
