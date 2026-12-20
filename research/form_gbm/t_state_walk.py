"""Walk-forward for one state: each window priced by that state's own model trained on every race before it, so the
table is what the model would have done had it been retrained at each cut and run live. Saves the prices in out/.

    python3.13 t_state_walk.py TAG [STATE] [monthly] [wide]     (dataset ds/TAG.npz; STATE when the file holds several)
wide = the inputs are built over every state in the file (merge_states.py), the model still on STATE alone.
monthly = the model is retrained on the first of every month of 2026 and prices that month only (founder, 21 Dec 2026:
"4 months is a long time, month by month"), with one row per month."""
import sys, numpy as np, statelab as L
args = [a for a in sys.argv[2:] if a not in ("monthly", "wide")]; monthly = "monthly" in sys.argv[2:]; wide = "wide" in sys.argv[2:]
tag = sys.argv[1]; state = args[0].upper() if args else None
D, F, nm, tag = L.build(f"ds/{sys.argv[1]}.npz", tag, state, wide=wide)
rd = np.asarray(D["date"]).astype(str)
print(f"{tag}: {D['n_races']} races {min(rd)} to {max(rd)}, {len(D['race_idx'])} runners, {F.shape[1]} inputs", flush=True)
allc = L.month_cuts() if monthly else L.CUTS4; name = "monthly" if monthly else "base"
cuts = [c for c in allc if (rd < c).sum() >= 300]
if not cuts: sys.exit(f"{tag}: under 300 races before every cut, too few for a model of its own")
out = L.walk(D, F, nm, cuts, seeds=3, rounds=4000, evals=(2000, 4000) if monthly else (1000, 2000, 3000, 4000), label=tag)
for r, p in out.items():
    np.save(f"out/wf_{tag}_{name}_{r}.npy", p)
    if monthly: L.month_table(D, p, title=f"## {tag}: retrained every month, {r} rounds")
    elif r == 4000: L.month_table(D, p, title=f"## {tag}: by month ({name} walk-forward, {r} rounds)")
    L.table(D, p, title=f"## {tag} walk-forward ({name}), {r} rounds")
