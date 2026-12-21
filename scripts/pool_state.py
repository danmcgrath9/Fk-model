"""One state's training set with a share of the other states' races added (a TEST of borrowing, 21 Dec 2026).

    python scripts/pool_state.py OUT.npz STATE SHARE IN1.npz [IN2.npz ...]

Keeps every STATE race and SHARE (0 to 1) of each other state's races, picked by a hash of the race id so the same
races are picked every time. On the test model (t_state_pool.py) other states' races at 0.3 weight took SA from +103u
to +451u and brought SA's and Tasmania's prices 13% and 16% closer to Betfair SP. This is how the full recipe gets the
same thing without a weight in every trainer: a 0.3 share of the races stands in for a 0.3 weight on all of them.
The model is still STATE's (priced and judged on STATE's races only), and it is saved apart as challenger-STATE-pool.
Prints totals only.
"""
import collections, sys, zlib
import numpy as np

out, st, share, ins = sys.argv[1], sys.argv[2].upper(), float(sys.argv[3]), sys.argv[4:]
parts, first = [], None
for src in ins:
    z = dict(np.load(src, allow_pickle=True))
    if first is None:
        first = {k: z[k] for k in ("cols", "past_fields", "sec_fields")}
    for k in first:
        assert list(z[k]) == list(first[k]), f"{k} differ in {src}: export the files on the same day with the same code"
    nRun, nRace = len(z["race_idx"]), len(z["race_id"])
    state = np.asarray(z["state"]).astype(str)
    pick = np.array([zlib.crc32(str(r).encode()) % 10000 < share * 10000 for r in z["race_id"]])
    keep_r = (state == st) | pick
    keep_u = keep_r[z["race_idx"]]; new_idx = np.cumsum(keep_r) - 1
    sub = {}
    for k, v in z.items():
        v = np.asarray(v)
        if k in first: continue
        if k == "race_idx": sub[k] = new_idx[v[keep_u]].astype(np.int32)
        elif v.ndim and v.shape[0] == nRun: sub[k] = v[keep_u]
        elif v.ndim and v.shape[0] == nRace: sub[k] = v[keep_r]
        else: sub[k] = v
    parts.append(sub); del z
M = dict(first); off = 0; idx = []
for s in parts:
    idx.append(s["race_idx"] + off); off += len(s["race_id"])
for k in parts[0]:
    M[k] = np.concatenate(idx).astype(np.int32) if k == "race_idx" else np.concatenate([s[k] for s in parts])
assert len(set(M["race_id"].astype(str))) == len(M["race_id"]), "a race is in two of the files"
assert (M["state"].astype(str) == st).any(), f"no {st} races in the files"
np.savez_compressed(out, **M)
c = collections.Counter(M["state"].astype(str).tolist())
print(f"{st} pooled at {share}: {len(M['race_id'])} races, {len(M['race_idx'])} runners, {min(M['date'])} to {max(M['date'])}; "
      + ", ".join(f"{s} {n}" for s, n in c.most_common()))
