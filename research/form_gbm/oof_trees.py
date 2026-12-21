"""Trees OOF on F7 + trial form + section splits (stage2.trials / stage2.sections), same 5 date blocks and settings as oof.py."""
import numpy as np, bench as b, lab, lightgbm as lgb, time, stage2
D = lab.D; ri = lab.ri0; nR = D["n_races"]
F = np.load("F9.npy"); names = open("F9_names.txt").read().split("\n")
order = np.argsort(D["date"], kind="stable"); blocks = np.array_split(order, 5)
lq = np.log(D["q"]); mean = np.bincount(ri, weights=lq, minlength=nR) / np.bincount(ri, minlength=nR); y = lq - mean[ri]
oof = np.zeros(len(ri)); prm = dict(feature_fraction=0.2, extra_trees=True)

# TUNE (21 Dec 2026 overnight, a TEST): on a pooled training set (scripts/pool_state.py), the softmax trees learn from
# every state's races and then fit 1000 more trees at a 0.03 rate on the one state's own races, starting from the pooled
# model's scores. On the walk-forward test models (t_state_pool.py tune:) this was the closest to BSP of every version in
# all seven states. Unset, nothing here runs and the recipe is unchanged.
import os, gbm
TUNE = os.environ.get("TUNE_STATE", "").upper()
rstate = np.asarray(D["state"]).astype(str)
def tune(own_races, init, seed, rounds=1000, lr=0.03):
    m, rr, n = lab._part(own_races, ri); Fm = F[m]
    Fall = np.vstack([Fm, lab.augmented(Fm, names, seed=seed + 101)]); rr2 = np.concatenate([rr, rr + n])
    P = dict(learning_rate=lr, num_leaves=15, min_data_in_leaf=100, feature_fraction=0.5, bagging_fraction=0.8,
             bagging_freq=1, lambda_l2=10.0, verbose=-1, objective="none", num_threads=4, seed=seed + 100); P.update(prm)
    bst = lgb.Booster(params=P, train_set=lgb.Dataset(Fall, init_score=np.tile(init[m], 2)))
    fobj = gbm.make_obj(rr2, 2 * n, np.tile(D["q"][m], 2))
    for _ in range(rounds): bst.update(fobj=fobj)
    print(f"  tuned on {n} {TUNE} races", flush=True)
    return bst.predict(F)
for k, blk in enumerate(blocks):
    t0 = time.time(); train = np.sort(np.concatenate([bb for j, bb in enumerate(blocks) if j != k]))
    sm, _ = lab.train(F, names, train, D["q"], params=prm, seed=k, fixed_rounds=4000)
    smp = sm.predict(F)
    if TUNE:   # more trees on TUNE's own races, starting from the pooled model (off unless TUNE_STATE is set)
        smp = smp + tune(np.intersect1d(train, np.where(rstate == TUNE)[0]), smp, k)
    Fa = lab.augmented(F, names, seed=k + 20); mt = np.isin(ri, train)
    rp = dict(objective="l2", learning_rate=0.05, num_leaves=31, min_data_in_leaf=100, feature_fraction=0.2, extra_trees=True,
              bagging_fraction=0.8, bagging_freq=1, lambda_l2=10, verbose=-1, num_threads=4, seed=k)
    rg = lgb.train(rp, lgb.Dataset(np.vstack([F[mt], Fa[mt]]), np.concatenate([y[mt], y[mt]])), 3000)
    mb = np.isin(ri, blk)
    oof[mb] = (0.7 * np.log(b.softmax_races(smp)) + 0.3 * np.log(b.softmax_races(rg.predict(F))))[mb]
    print(f"block {k} {time.time()-t0:.0f}s", flush=True)
p = b.softmax_races(oof); np.save("p_oof_f9.npy", p)
print(b.fmt("trees F9 OOF", b.score(p, np.arange(nR))))
