"""Wind test, part 1 (vectorised). Do Victorian leaders close slower (Form King's last600 figure, higher = faster) into a
headwind? Each course's straight direction is fitted: last600 = course x distance x going cell mean + per-course wind
slopes (u, v). Out of sample by meeting day (5 folds), against shuffles of the wind across that course's meeting days."""
import numpy as np, csv, io, sys, math, collections
S = sys.argv[1]; NP = int(sys.argv[2])
t = open(f"{S}/wind_raw.md").read(); a = t.find("CSV-BEGIN") + 9; b = t.find("CSV-END")
W = {}
for r in csv.DictReader(io.StringIO(t[a:b].strip())):
    s, d = float(r["speed_ms"]), float(r["from_deg"])
    W[(r["code"], r["date"], int(r["hour"]))] = (-s * math.sin(math.radians(d)), -s * math.cos(math.radians(d)), s)
def wind(code, date, rn):
    h = 12.25 + 0.6 * (rn - 1); h0 = int(h); fr = h - h0
    a0, a1 = W.get((code, date, h0)), W.get((code, date, h0 + 1))
    if not a0 or not a1: return (np.nan,) * 3
    return tuple(a0[k] * (1 - fr) + a1[k] * fr for k in range(3))
R = np.load(f"{S}/wind_runs.npz"); n = len(R["code"])
uv = np.array([wind(R["code"][i], R["date"][i], int(R["rn"][i])) for i in range(n)])
print(f"runs {n}, with wind {np.isfinite(uv[:,0]).sum()}; wind speed at race time: median {np.nanmedian(uv[:,2]):.1f} m/s, 90th pct {np.nanpercentile(uv[:,2],90):.1f}", flush=True)
code_s = R["code"]; codes, cid = np.unique(code_s, return_inverse=True)
day_s = np.char.add(np.char.add(code_s, "|"), R["date"]); days, did = np.unique(day_s, return_inverse=True)
gb = np.where(np.isfinite(R["going_band"]), R["going_band"], 0).astype(int)
db = np.digitize(R["distance"], [1150, 1350, 1550, 1800, 2100])
cell_s = np.char.add(np.char.add(code_s, (db * 10 + gb).astype(str)), "")
cells, cel = np.unique(cell_s, return_inverse=True)
y = R["last600"]; rn = R["rn"].astype(int)
day_code = np.zeros(len(days), int); day_code[did] = cid
def fit(tr, U):
    """cell means, then per-course 2x2 least squares of the residual on (u, v)"""
    nc = len(cells); s = np.bincount(cel[tr], y[tr], nc); c = np.bincount(cel[tr], minlength=nc)
    mu = np.where(c > 0, s / np.maximum(c, 1), y[tr].mean())
    res = y[tr] - mu[cel[tr]]; u, v = U[tr, 0], U[tr, 1]; k = cid[tr]; m = len(codes)
    A11, A12, A22 = (np.bincount(k, u * u, m), np.bincount(k, u * v, m), np.bincount(k, v * v, m))
    b1, b2 = np.bincount(k, u * res, m), np.bincount(k, v * res, m); cnt = np.bincount(k, minlength=m)
    det = A11 * A22 - A12 ** 2; okc = (cnt >= 30) & (det > 1e-9)
    s1 = np.where(okc, (A22 * b1 - A12 * b2) / np.where(okc, det, 1), 0); s2 = np.where(okc, (A11 * b2 - A12 * b1) / np.where(okc, det, 1), 0)
    return mu, np.c_[s1, s2]
def cv_gain(idx, U, fold):
    e0 = e1 = 0.0
    for k in range(5):
        tr, te = idx[fold[did[idx]] != k], idx[fold[did[idx]] == k]
        mu, sl = fit(tr, U); p0 = mu[cel[te]]; p1 = p0 + (U[te, :2] * sl[cid[te]]).sum(1)
        e0 += ((y[te] - p0) ** 2).sum(); e1 += ((y[te] - p1) ** 2).sum()
    return 1 - e1 / e0
# wind lookup by (meeting day, race number) for the shuffles
key = did * 20 + np.minimum(rn, 19); lut = np.full((len(days) * 20, 2), np.nan); lut[key] = uv[:, :2]
daymean = np.full((len(days), 2), np.nan)
for j in range(2): daymean[:, j] = np.bincount(did, np.nan_to_num(uv[:, j]), len(days)) / np.maximum(np.bincount(did, np.isfinite(uv[:, j]).astype(float), len(days)), 1)
def shuffled(rng):
    perm = np.arange(len(days))
    for c in range(len(codes)):
        dd = np.where(day_code == c)[0]; perm[dd] = rng.permutation(dd)
    nd = perm[did]; w = lut[nd * 20 + np.minimum(rn, 19)]; bad = ~np.isfinite(w[:, 0]); w[bad] = daymean[nd[bad]]
    return w
rng = np.random.default_rng(1); fold = rng.integers(0, 5, len(days))
base = np.isfinite(uv[:, 0]) & np.isfinite(y) & (R["trial"] != 1) & (R["distance"] >= 1000) & (R["distance"] <= 2400)
groups = {"leaders (settled 1st, led at the 400)": (R["settle"] == 1) & (R["pos400"] == 1),
          "on pace (settled 1st to 3rd)": R["settle"] <= 3,
          "back half (settled in the back half)": (R["settle"] - 1) / np.maximum(R["runners"] - 1, 1) >= 0.5}
out = {}
for name, mask in groups.items():
    idx = np.where(base & mask)[0]; g = cv_gain(idx, uv, fold)
    null = np.array([cv_gain(idx, shuffled(rng), fold) for _ in range(NP)])
    _, sl = fit(idx, uv); out[name] = {codes[c]: sl[c] for c in range(len(codes)) if np.any(sl[c])}
    print(f"\n{name}: {len(idx)} runs, {len(np.unique(did[idx]))} meeting days", flush=True)
    print(f"  out-of-sample error explained by the wind: {100*g:.2f}%  (shuffled wind: mean {100*null.mean():.2f}%, 95th pct {100*np.percentile(null,95):.2f}%); p = {(null >= g).mean():.3f}", flush=True)
    tot = np.bincount(cid[idx], minlength=len(codes))
    big = sorted(((np.hypot(*sl[c]), codes[c], math.degrees(math.atan2(-sl[c][0], -sl[c][1])) % 360, tot[c]) for c in range(len(codes)) if tot[c] >= 150), reverse=True)
    print("  slope per m/s (last600 points), courses with 150+ runs: " + "; ".join(f"{c} {m:.2f} (worst from {d:.0f} deg, {nn})" for m, c, d, nn in big[:8]), flush=True)
np.save(f"{S}/wind_slopes.npy", out, allow_pickle=True)
