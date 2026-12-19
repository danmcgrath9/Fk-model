"""Price-only Betfair SP rules, Saturdays vs other days, across the backtest periods (method of night/bsp_rules_oos.py:
1u at BSP, 8% commission, first starters out, races with one winner and a BSP on every runner)."""
import numpy as np, datetime
z = np.load("ds/model_ds.npz", allow_pickle=True)
ri = z["race_idx"]; nR = int(ri.max()) + 1; rdate = z["date"].astype(str); date = rdate[ri]
won = np.asarray(z["finish"], float) == 1; o = np.asarray(z["open"], float); bs = np.asarray(z["bsp"], float)
fsr = z["X"][:, list(z["cols"]).index("firstStarter")] == 1
okb = np.isfinite(bs) & (bs > 1)
rok = (np.bincount(ri, weights=~okb, minlength=nR) == 0) & (np.bincount(ri, weights=won, minlength=nR) == 1)
ok = rok[ri] & ~fsr; op = np.where(np.isfinite(o) & (o > 1), o, np.nan)
rsat = np.array([datetime.date.fromisoformat(d).weekday() == 5 for d in rdate]); sat = rsat[ri]
print("dates", min(rdate), "to", max(rdate))
with np.errstate(invalid="ignore"):
    RULES = [("Lay $25-$40, drifted 2x", "LAY", (bs >= 25) & (bs < 40) & (bs >= 2 * op)),
             ("Lay $8-$12, firmed 1.5x", "LAY", (bs >= 8) & (bs < 12) & (bs * 1.5 <= op)),
             ("Lay $12-$15, drifted 1.25x", "LAY", (bs >= 12) & (bs < 15) & (bs >= 1.25 * op)),
             ("Back $4-$7, firmed 1.5x", "BACK", (bs >= 4) & (bs < 7) & (bs * 1.5 <= op)),
             ("Back $3-$5, firmed 1.5x (held)", "BACK", (bs >= 3) & (bs < 5) & (bs * 1.5 <= op))]
PER = (("Jul-Sep25", "2025-07-01", "2025-10-01"), ("Oct-Dec25", "2025-10-01", "2026-01-01"), ("Jan-Mar26", "2026-01-01", "2026-04-01"),
       ("Apr-2Jun26", "2026-04-01", "2026-06-03"), ("3Jun-8Oct", "2026-06-03", "2026-10-09"))
for name, side, m in RULES:
    m = np.nan_to_num(m.astype(float), nan=0) > 0; m &= ok
    u = np.where(won, -(bs - 1), 0.92) if side == "LAY" else np.where(won, (bs - 1) * 0.92, -1.0)
    for lab, sel in (("all days", np.ones_like(sat)), ("no Sat", ~sat), ("Sat only", sat)):
        cells = []; pos = 0
        for k, (_, lo, hi) in enumerate(PER):
            g = m & sel & (date >= lo) & (date < hi); x = float(u[g].sum()); cells.append(f"{x:+.1f}u ({int(g.sum())})")
            pos += (k < 4) and x > 0
        g4 = m & sel & (date >= "2025-07-01") & (date < "2026-06-03")
        print(f"{name:32} {lab:9} | " + " | ".join(cells) + f" | untouched 4: {u[g4].sum():+.1f}u, {pos} of 4 positive")
    print()
