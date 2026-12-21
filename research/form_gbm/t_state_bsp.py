"""The ten Betfair SP rules under watch (track_rules.py), on one state's own walk-forward prices.

    python3.13 t_state_bsp.py DATASET.npz CHANCES.npy [STATE]

CHANCES.npy is what t_state_walk.py saves (out/wf_<tag>_<name>_<rounds>.npy): each race priced by a model trained only
on that state's races before it. Scored the way the live tracker scores them: 1u per bet at BSP, 8% commission, a lay
is 1u of the backer's stake, first starters never count, a race with no BSP winner is skipped. Split at 3 Jun so a
rule that only worked in one half is plain to see. Totals only. Needs numpy alone.
"""
import os, sys, numpy as np

path, pf = sys.argv[1], sys.argv[2]; state = sys.argv[3].upper() if len(sys.argv) > 3 else None
z = dict(np.load(path, allow_pickle=True))
if state:
    keep_r = np.asarray(z["state"]).astype(str) == state; keep_u = keep_r[z["race_idx"]]; new = np.cumsum(keep_r) - 1
    nRun, nRace = len(z["race_idx"]), len(z["race_id"])
    z = {k: (new[v[keep_u]] if k == "race_idx" else v[keep_u] if getattr(v, "ndim", 0) and v.shape[0] == nRun
             else v[keep_r] if getattr(v, "ndim", 0) and v.shape[0] == nRace else v) for k, v in z.items()}
p = np.load(pf); ri = z["race_idx"]; nR = len(z["race_id"]); assert len(p) == len(ri), (len(p), len(ri))
date = np.asarray(z["date"]).astype(str)[ri]
if os.environ.get("FK_FROM"): p = np.where(date >= os.environ["FK_FROM"], p, np.nan)   # e.g. 2026-01-01: only since Form King's open changed
bsp = np.asarray(z["bsp"], float); op = np.asarray(z["open"], float)
won = np.asarray(z["finish"], float) == 1
fs = np.asarray(z["X"][:, list(z["cols"]).index("firstStarter")], float) == 1
okb = np.isfinite(bsp) & (bsp > 1)
has_w = np.bincount(ri, weights=won & okb, minlength=nR) > 0
favb = np.full(nR, np.inf); np.minimum.at(favb, ri[okb], bsp[okb]); fav = okb & (np.abs(bsp - favb[ri]) < 1e-9)
ours = 1 / np.maximum(np.where(np.isfinite(p), p, np.nan), 1e-9)
base = okb & np.isfinite(p) & has_w[ri] & ~fs
ho = np.isfinite(op) & (op > 1)

RULES = [  # the same ten, same order, as track_rules.py
    ("L812x16", "LAY", "Lay $8-$12, BSP >= 1.6x ours (current)", (bsp >= 8) & (bsp < 12) & (bsp >= 1.6 * ours)),
    ("L2540drift2", "LAY", "Lay $25-$40, drifted 2x from open", (bsp >= 25) & (bsp < 40) & ho & (bsp >= 2 * op)),
    ("L2540worse", "LAY", "Lay $25-$40, BSP <= ours/1.6", (bsp >= 25) & (bsp < 40) & (bsp * 1.6 <= ours)),
    ("L812firm", "LAY", "Lay $8-$12, firmed 1.5x from open", (bsp >= 8) & (bsp < 12) & ho & (bsp * 1.5 <= op)),
    ("L1215drift", "LAY", "Lay $12-$15, drifted 1.25x from open", (bsp >= 12) & (bsp < 15) & ho & (bsp >= 1.25 * op)),
    ("B35firm", "BACK", "Back $3-$5, firmed 1.5x from open", (bsp >= 3) & (bsp < 5) & ho & (bsp * 1.5 <= op)),
    ("L1540x15", "LAY", "Lay $15-$40, BSP >= 1.5x ours", (bsp >= 15) & (bsp <= 40) & (bsp >= 1.5 * ours)),
    ("BfavX16", "BACK", "Back BSP fav $4-$7, ours >= 1.6x BSP (current)", fav & (bsp >= 4) & (bsp < 7) & (ours >= 1.6 * bsp)),
    ("B47firm", "BACK", "Back $4-$7, firmed 1.5x from open", (bsp >= 4) & (bsp < 7) & ho & (bsp * 1.5 <= op)),
    ("B47x16", "BACK", "Back $4-$7, ours >= 1.6x BSP (any runner)", (bsp >= 4) & (bsp < 7) & (ours >= 1.6 * bsp)),
]
first = min(date[np.isfinite(p)]); HALF = "2026-06-03" if first < "2026-04-01" else "2026-10-09"
months = sorted(set(x[:7] for x in date[np.isfinite(p)]))
print(f"## {state or path}: Betfair SP rules on its own walk-forward prices ({first} on, {int(np.isfinite(p).sum())} runners priced; split at {HALF})\n")
print("| rule | bets | won (expected) | first part | second part | all | per bet | months up | at $50 |\n|---|---|---|---|---|---|---|---|---|")
tot = {}
for key, side, desc, test in RULES:
    m = base & test; n = int(m.sum())
    pl = np.where(won, -(bsp - 1), 0.92) if side == "LAY" else np.where(won, (bsp - 1) * 0.92, -1.0)
    pl = np.where(m, pl, 0.0); h1 = pl[date < HALF].sum(); h2 = pl[date >= HALF].sum(); a = pl.sum()
    up = sum(pl[np.char.startswith(date, mo)].sum() > 0 for mo in months)
    n1 = int((m & (date < HALF)).sum()); n2 = n - n1
    print(f"| {desc} | {n} | {int((m & won).sum())} ({(1 / bsp[m]).sum():.1f}) | {h1:+.1f}u ({n1}) | {h2:+.1f}u ({n2}) | {a:+.1f}u | {a / max(n, 1):+.3f}u | {up}/{len(months)} | ${a * 50:+,.0f} |")
    tot[key] = (h1, h2, a, n)
both = [k for k, v in tot.items() if v[0] > 0 and v[1] > 0]
print(f"\nUp in both parts: {', '.join(both) if both else 'none'}")
