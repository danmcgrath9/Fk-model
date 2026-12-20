"""Cut one state's races out of a multi-state dataset file, as a dataset of its own.

    python scripts/cut_state.py IN.npz STATE OUT.npz

Same cut as research/form_gbm/statelab.cut_state (one model per state, never mixed). A file that holds only that
state passes through unchanged. Prints totals only.
"""
import sys
import numpy as np

src, st, out = sys.argv[1], sys.argv[2].upper(), sys.argv[3]
RAW = dict(np.load(src, allow_pickle=True))
nRun, nRace = len(RAW["race_idx"]), len(RAW["race_id"])
if "state" not in RAW:
    sys.exit(f"{src} has no state column: cannot cut {st}")
keep_r = np.asarray(RAW["state"]).astype(str) == st
if not keep_r.any():
    sys.exit(f"{src} holds no {st} races")
keep_u = keep_r[RAW["race_idx"]]
new_idx = np.cumsum(keep_r) - 1
sub = {}
for k, v in RAW.items():
    v = np.asarray(v)
    if k == "race_idx":
        sub[k] = new_idx[v[keep_u]].astype(np.int32)
    elif v.ndim and v.shape[0] == nRun:
        sub[k] = v[keep_u]
    elif v.ndim and v.shape[0] == nRace:
        sub[k] = v[keep_r]
    else:
        sub[k] = v
np.savez_compressed(out, **sub)
print(f"{st}: {int(keep_r.sum())} races, {int(keep_u.sum())} runners, {min(sub['date'])} to {max(sub['date'])}")
