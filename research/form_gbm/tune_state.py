"""More trees on one state's own races, starting from a pooled model's scores (the "tune" step, 21-22 Dec 2026).

A pooled training set (scripts/pool_state.py) holds every race of one state plus a share of the other states' races.
The softmax trees learn from all of it; then 1000 more trees at a 0.03 rate fit only that state's races, starting from
the pooled model's raw scores. On the walk-forward test models this was the closest to BSP in all seven states.
Off unless TUNE_STATE names a state. The tuned booster holds only the extra trees: its prediction is ADDED to the pooled
booster's raw score (LightGBM does not store init_score in a model), in oof_trees.py, train_all_f9.py and the pricer.
"""
import os, numpy as np, lightgbm as lgb, lab, gbm

TUNE = os.environ.get("TUNE_STATE", "").upper()


def own_races(D):
    """Race indices of TUNE's races in dataset D."""
    return np.where(np.asarray(D["state"]).astype(str) == TUNE)[0]


def tune(D, F, names, races, init, seed, prm, rounds=1000, lr=0.03):
    """Booster of extra trees fitted on `races` from raw scores `init` (one per runner of D)."""
    m, rr, n = lab._part(races, D["race_idx"]); Fm = F[m]
    Fall = np.vstack([Fm, lab.augmented(Fm, names, seed=seed + 101)]); rr2 = np.concatenate([rr, rr + n])
    P = dict(learning_rate=lr, num_leaves=15, min_data_in_leaf=100, feature_fraction=0.5, bagging_fraction=0.8,
             bagging_freq=1, lambda_l2=10.0, verbose=-1, objective="none", num_threads=4, seed=seed + 100); P.update(prm)
    bst = lgb.Booster(params=P, train_set=lgb.Dataset(Fall, init_score=np.tile(init[m], 2)))
    fobj = gbm.make_obj(rr2, 2 * n, np.tile(D["q"][m], 2))
    for _ in range(rounds): bst.update(fobj=fobj)
    print(f"  tuned on {n} {TUNE} races", flush=True)
    return bst


def raw_sm(F, s):
    """Raw score of live softmax trees seed s, plus the tuned trees when the folder has them (all9_tn<s>.txt)."""
    x = lgb.Booster(model_file=f"all9_sm{s}.txt").predict(F)
    if os.path.exists(f"all9_tn{s}.txt"): x = x + lgb.Booster(model_file=f"all9_tn{s}.txt").predict(F)
    return x
