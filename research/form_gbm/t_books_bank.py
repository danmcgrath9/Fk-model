"""Money each bookie account needs: simulate the balance through 2026 (stake leaves at that bookie's first price, the
return lands at the jump). Realistic set: 14 bookies in VIC, NSW, QLD (MBL at the open), TAB only in SA, WA, TAS, NT.
Jump approximated as noon + 35 min a race on race day. $50 a unit. Local only."""
import sys, re, pickle, datetime as dt, numpy as np, collections
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
from t_books_mbl_check14 import capB, METRO, BOOKS, idx, norm
U = 50; flows = collections.defaultdict(list); stake_tot = collections.Counter(); nb = collections.Counter()
for st in ("VIC", "NSW", "QLD", "SA", "WA", "TAS", "NT"):
    ds, pf = (f"out/_ds_oof_{st}.npz", f"ch/{st}/p_oof_blend9.npy") if st == "VIC" else (f"out/_ds_pool_{st}.npz", f"ch/{st}-pool/p_own.npy")
    D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]
    date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    names = np.asarray(D["name"]).astype(str); rn = np.asarray(D["race_number"], float)[ri]
    trk = np.char.lower(np.asarray(D["track"]).astype(str))[ri]; metro = np.isin(trk, list(METRO))
    recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, names)]; hi = 30.0 if st in ("VIC", "NSW") else 15.0
    for k in (BOOKS if st in ("VIC", "NSW", "QLD") else ["tab"]):
        f = np.array([r.get(f"{k}_first", np.nan) for r in recs], float); mn = np.array([r.get(f"{k}_min", np.nan) for r in recs], float)
        cov = np.bincount(ri, weights=~np.isfinite(f), minlength=D["n_races"]) == 0
        DD = dict(D); DD["open"] = f; B = capB(L.bets(DD, np.where(cov[ri], p, np.nan), lo=1.6, hi=hi, cap=6.0), metro)
        for i, s, o, pr in B:
            i = int(i); jump = dt.datetime.fromisoformat(date[i]) + dt.timedelta(hours=12, minutes=35 * (rn[i] - 1 if np.isfinite(rn[i]) else 0))
            place = jump + dt.timedelta(minutes=mn[i] if np.isfinite(mn[i]) else -1440)
            flows[k].append((place, -s * U)); flows[k].append((jump, (s + pr) * U if pr > 0 else 0.0))
            stake_tot[k] += s * U; nb[k] += 1
print("| bookie | bets | turnover | most out at once (bets waiting) | money needed to never run dry | profit |\n|---|---|---|---|---|---|")
T = [0, 0, 0, 0]
for k in BOOKS:
    ev = sorted(flows[k], key=lambda x: (x[0], x[1] > 0))   # same minute: stakes before returns (cautious)
    bal = 0.0; low = 0.0; out = 0.0; mo = 0.0
    for t, v in ev:
        bal += v; low = min(low, bal)
        out += -v if v < 0 else 0
    # bets waiting: stake placed and not yet settled
    w = sorted([(t, -v) for t, v in flows[k] if v < 0] + [], key=lambda x: x[0])
    pend = []; cur = 0.0
    pairs = list(zip(flows[k][0::2], flows[k][1::2]))
    evs = sorted([(pl[0], 1, -pl[1]) for pl, rt in pairs] + [(rt[0], -1, -pl[1]) for pl, rt in pairs], key=lambda x: (x[0], -x[1]))
    for t, sgn, s in evs: cur += sgn * s; mo = max(mo, cur)
    prof = sum(v for _, v in flows[k])
    print(f"| {k} | {nb[k]} | ${stake_tot[k]:,.0f} | ${mo:,.0f} | ${-low:,.0f} | ${prof:,.0f} |")
    T[0] += nb[k]; T[1] += stake_tot[k]; T[2] += -low; T[3] += prof
print(f"| **all** | {T[0]} | ${T[1]:,.0f} | | **${T[2]:,.0f}** | ${T[3]:,.0f} |")
