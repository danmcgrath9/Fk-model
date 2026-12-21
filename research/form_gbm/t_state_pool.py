"""Can a small state's model borrow from the big ones? (founder, 21 Dec 2026: "keep doing SA and TAS and finding how
to better the model just for there".) Walk-forward, scored on STATE's races only, the inputs built over every state
(wide, as merge_states.py). Each variant is still one model for the one state; what changes is what it learns from:

  own          the state's races only (the control)
  pool:W       every state's races before the cut, the other states' races weighted W (1 = one national model)
  nb:VIC:W     the state's races plus the named states' races weighted W (neighbours whose horses travel in)
  tune:W       a pool:W model first, then more trees fitted on the state's own races on top of it

    python3.13 t_state_pool.py all STATE own,pool:0.3,tune:1,nb:VIC:0.3 [seeds] [rounds]
"profit BSP expects" is what the same bets would make if every horse won as often as its Betfair SP says: the edge
with the luck taken out, so the steadier number to compare variants on. Prints totals only. Saves the chances in out/pool_<STATE>_<variant>.npy."""
import sys, time, numpy as np, lightgbm as lgb
import bench as b, gbm
tag, state = sys.argv[1], sys.argv[2].upper()
variants = sys.argv[3].split(",") if len(sys.argv) > 3 else ["own", "pool:0.3"]
seeds = int(sys.argv[4]) if len(sys.argv) > 4 else 2
rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 3000
TUNE_ROUNDS, TUNE_LR = 1000, 0.03

DA = b.load(f"ds/{tag}.npz")
riA = np.asarray(DA["race_idx"]); nRA = DA["n_races"]; qA = np.asarray(DA["q"], float)
dateA = np.asarray(DA["date"]).astype(str); stA = np.asarray(DA["state"]).astype(str)
del DA
import statelab as L, lab
D, F, nm, _ = L.build(f"ds/{tag}.npz", tag, state, wide=True)          # the state's own races, wide inputs
FA = np.load(f"out/F_{tag}_wide.npy", mmap_mode="r")                    # every state's rows, the same inputs
own_rows = (stA == state)[riA]; assert own_rows.sum() == len(D["race_idx"])
ri = np.asarray(D["race_idx"]); nR = D["n_races"]; rd = np.asarray(D["date"]).astype(str); date = rd[ri]
cuts = [c for c in L.CUTS4 if (rd < c).sum() >= 300]
if not cuts: sys.exit(f"{state}: under 300 of its own races before every cut")
print(f"{state}: {nR} races {min(rd)} to {max(rd)}; pool {nRA} races; cuts {cuts}; {seeds} seeds, {rounds} rounds", flush=True)


def softmax(s):
    mx = np.full(nR, -np.inf); np.maximum.at(mx, ri, s); e = np.exp(s - mx[ri])
    return e / np.bincount(ri, weights=e, minlength=nR)[ri]


def fit(races, w_race, seed, n_rounds, init=None, lr=None):
    """Trees on the given races (plus the blanked copy lab.train uses), each race weighted w_race[race]."""
    m = np.isin(riA, races); Fs = np.asarray(FA[m]); _, rr = np.unique(riA[m], return_inverse=True); n = rr.max() + 1
    Fall = np.vstack([Fs, lab.augmented(Fs, nm, seed=seed + 1)]); del Fs
    rr2 = np.concatenate([rr, rr + n]); t = np.concatenate([qA[m], qA[m]]); w = np.tile(w_race[riA[m]], 2)
    base = gbm.make_obj(rr2, 2 * n, t)
    def obj(preds, ds):
        g, h = base(preds, ds); return g * w, h * w
    P = dict(learning_rate=0.06, num_leaves=15, min_data_in_leaf=100, feature_fraction=0.5, bagging_fraction=0.8,
             bagging_freq=1, lambda_l2=10.0, verbose=-1, objective="none", num_threads=4, seed=seed); P.update(L.BASE)
    if lr: P["learning_rate"] = lr
    ds = lgb.Dataset(Fall, init_score=np.tile(init[m], 2)) if init is not None else lgb.Dataset(Fall)
    bst = lgb.Booster(params=P, train_set=ds)
    for _ in range(n_rounds): bst.update(fobj=obj)
    return bst


def weights(spec):
    kind, *rest = spec.split(":")
    w = np.zeros(nRA); w[stA == state] = 1.0
    if kind in ("pool", "tune"): w[stA != state] = float(rest[0])
    elif kind == "nb":
        for s in rest[0].split("+"): w[stA == s.upper()] = float(rest[1])
    return kind, w


res = {}
for spec in variants:
    kind, w = weights(spec); out = np.full(len(ri), np.nan)
    for k, cut in enumerate(cuts):
        hi = cuts[k + 1] if k + 1 < len(cuts) else "2099"; win = (date >= cut) & (date < hi)
        if not win.any(): continue
        before = dateA < cut; train = np.where(before & (w > 0))[0]; own_train = np.where(before & (stA == state))[0]
        acc = []
        for s in range(seeds):
            t1 = time.time(); bst = fit(train, w, s, rounds)
            raw = bst.predict(F)
            if kind == "tune":                      # more trees on the state's own races, starting from the pooled model
                initA = np.zeros(len(riA)); mo = np.isin(riA, own_train); initA[mo] = bst.predict(np.asarray(FA[mo]))
                t2 = fit(own_train, np.ones(nRA), s + 100, TUNE_ROUNDS, init=initA, lr=TUNE_LR); raw = raw + t2.predict(F)
            acc.append(np.log(softmax(raw)))
            print(f"{state} {spec} cut {cut} ({len(train)} races) seed {s} {time.time()-t1:.0f}s", flush=True)
        out[win] = softmax(np.mean(acc, 0))[win]
    np.save(f"out/pool_{state}_{spec.replace(':', '_')}.npy", out); res[spec] = out

h1 = (date >= cuts[0]) & (date < "2026-06-03"); h2 = date >= "2026-06-03"; al = date >= cuts[0]
print(f"\n## {state}: what the model learns from (walk-forward from {cuts[0]}, 6x ceiling)\n")
print("| learns from | KL to BSP first part | second part | all | bets | staked | profit | ROI | first part | second part | profit BSP expects |\n|---|---|---|---|---|---|---|---|---|---|---|")
qs = np.asarray(D["q"], float)
for spec, p in res.items():
    B = L.bets(D, p, cap=6.0); d = date[B[:, 0].astype(int)]
    p1 = B[d < "2026-06-03", 3].sum(); p2 = B[d >= "2026-06-03", 3].sum()
    k1 = L.kl(D, p, h1) if h1.any() else float("nan")
    print(f"| {spec} | {k1:.4f} | {L.kl(D, p, h2):.4f} | {L.kl(D, p, al):.4f} | {len(B)} | {B[:,1].sum():.0f}u | {p1+p2:+.0f}u | "
          f"{(p1+p2)/max(B[:,1].sum(),1e-9):+.1%} | {p1:+.0f}u | {p2:+.0f}u | "
          f"{(B[:,1] * ((B[:,2] - 1) * (1 - L.DED) * qs[B[:,0].astype(int)] - (1 - qs[B[:,0].astype(int)]))).sum():+.0f}u |", flush=True)
for spec, p in res.items():
    L.month_table(D, p, B=L.bets(D, p, cap=6.0), title=f"## {state}: {spec}, by month")
