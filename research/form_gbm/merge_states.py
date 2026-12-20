"""Put several states' datasets (fk export, one file each) into one file, so a state's inputs can be built over every
state's races: a horse, jockey, trainer and sire keep their record when they cross a border (founder, 21 Dec 2026, on
South Australia: "horses travel across from victoria so we have so much data"). The model itself still trains and is
scored on its own state's races only; this file is never trained on as a whole.

    python3.13 merge_states.py OUT.npz IN1.npz IN2.npz ..."""
import sys, numpy as np
out, ins = sys.argv[1], sys.argv[2:]
Z = [dict(np.load(f)) for f in ins]
for z in Z[1:]:
    for k in ("cols", "past_fields", "sec_fields"):
        assert list(z[k]) == list(Z[0][k]), f"{k} differ between the files: export them on the same day with the same code"
M = {}; off = 0
for k in Z[0]:
    v0 = Z[0][k]; nRun, nRace = len(Z[0]["race_idx"]), len(Z[0]["race_id"])
    if k in ("cols", "past_fields", "sec_fields"): M[k] = v0
    elif k == "race_idx":
        parts = []; off = 0
        for z in Z: parts.append(z[k] + off); off += len(z["race_id"])
        M[k] = np.concatenate(parts).astype(np.int32)
    else: M[k] = np.concatenate([z[k] for z in Z])
assert len(set(M["race_id"].astype(str))) == len(M["race_id"]), "a race is in two of the files"
np.savez(out, **M)
import collections
print(f"wrote {out}: {len(M['race_id'])} races, {len(M['race_idx'])} runners; " + ", ".join(f"{s} {n}" for s, n in collections.Counter(M["state"].astype(str).tolist()).most_common()))
