"""Past VIC runs from model_ds, deduped, with the fields the wind test needs -> wind_runs.npz"""
import numpy as np, sys
z = np.load(sys.argv[1], allow_pickle=False)
vic = {r.split('_')[0] for r in z['race_id']}
P = z['P']; f = list(z['past_fields']); ids = z['past_race_ids']; hid = z['horse_id']
keep = ['last600', 'to600', 'settle', 'pos800', 'pos400', 'distance', 'going_band', 'runners', 'finish', 'finishingSpeed',
        'speedRating', 'rating', 'trial', 'margin', 'bsp']
seen = {}; rows = []
for i in range(P.shape[0]):
    for j in range(P.shape[1]):
        rid = ids[i, j]
        if not rid or rid.count('_') < 2: continue
        c, ds, rn = rid.rsplit('_', 2)
        if c not in vic: continue
        k = (rid, hid[i])
        if k in seen: continue
        seen[k] = 1
        rows.append((c, '20' + ds[4:] + ds[2:4] + ds[:2], int(rn), rid) + tuple(P[i, j, f.index(n)] for n in keep))
A = list(zip(*rows))
np.savez(sys.argv[2], code=np.array(A[0]), date=np.array(A[1]), rn=np.array(A[2]), rid=np.array(A[3]),
         **{n: np.array(A[4 + k], dtype=float) for k, n in enumerate(keep)})
print(len(rows), 'runs,', len(set(A[3])), 'races')
