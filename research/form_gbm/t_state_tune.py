"""Model settings for one state: each setting changed on its own, two cuts (1 Jan, 3 Jun), 2 seeds. Judged on closeness
to BSP first (thousands of races, low noise) and profit second (a few big winners move it).

    python3.13 t_state_tune.py TAG [setting,setting...] [STATE]"""
import sys, numpy as np, statelab as qlab
tag = sys.argv[1]; which = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "all" else None
state = sys.argv[3].upper() if len(sys.argv) > 3 else None
D, F, nm, tag = qlab.build(f"ds/{tag}.npz", tag, state)
date = np.asarray(D["date"]).astype(str)[D["race_idx"]]
CFG = {"base": {}, "ff10": dict(feature_fraction=0.1), "ff35": dict(feature_fraction=0.35), "leaves7": dict(num_leaves=7),
       "leaves31": dict(num_leaves=31), "leaf50": dict(min_data_in_leaf=50), "leaf200": dict(min_data_in_leaf=200),
       "lr03": dict(learning_rate=0.03), "noextra": dict(extra_trees=False), "l2_30": dict(lambda_l2=30.0), "bag6": dict(bagging_fraction=0.6),
       # a small state (a few hundred races to learn from): simpler trees, smaller leaves, slower learning, fewer inputs a tree
       "leaves4": dict(num_leaves=4), "leaf30": dict(min_data_in_leaf=30), "leaves4leaf30": dict(num_leaves=4, min_data_in_leaf=30),
       "lr02": dict(learning_rate=0.02), "l2_100": dict(lambda_l2=100.0), "ff05": dict(feature_fraction=0.05),
       "small": dict(num_leaves=4, min_data_in_leaf=30, learning_rate=0.02, lambda_l2=30.0)}
EV = (250, 500, 1000, 2000, 3000, 4000)
print("| settings | rounds | KL H1 | KL H2 | KL all | profit H1 | profit H2 | ROI all | bets |\n|---|---|---|---|---|---|---|---|---|", flush=True)
for c, extra in CFG.items():
    if which and c not in which: continue
    out = qlab.walk(D, F, nm, ["2026-01-01", "2026-06-03"], params={**qlab.BASE, **extra}, seeds=2, rounds=4000, evals=EV, label=c)
    for r in EV:
        p = out[r]; np.save(f"out/tune_{tag}_{c}_{r}.npy", p); h1 = (date >= "2026-01-01") & (date < "2026-06-03"); h2 = date >= "2026-06-03"
        B = qlab.bets(D, p); d = date[B[:, 0].astype(int)]; p1 = B[d < "2026-06-03", 3].sum(); p2 = B[d >= "2026-06-03", 3].sum()
        print(f"| {c} | {r} | {qlab.kl(D,p,h1):.4f} | {qlab.kl(D,p,h2):.4f} | {qlab.kl(D,p,h1|h2):.4f} | {p1:+.0f}u | {p2:+.0f}u | {(p1+p2)/B[:,1].sum():+.1%} | {len(B)} |", flush=True)
