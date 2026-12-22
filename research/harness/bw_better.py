"""Test 22: making the prices better (22 Dec 2026, founder: "Surely we can make them better").

    python research/harness/bw_better.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

On top of Test 21's form + ratings, one at a time: past MARKET strength (how TAB finally rated a horse against each rival in its
earlier races; never a price from the race being priced), TIME figures (hx_times.py), learning by RACE (one winner a race, as a
race is decided, instead of each horse on its own), and training up to DATE (to Dec 2025, not Jun). Chosen on Jul to Dec 2025; 2026 is
shown for all, and has been looked at in earlier tests, so only new races can prove any of it. Counts and scores only.
"""
import os, sys, time
from datetime import date
import numpy as np, pandas as pd, lightgbm as lgb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, renorm
from bw_data import load_betwatch
from bw_live import frame, FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL
from bw_vic import usable, stage2, STATES
from bw_ratings import margins, ll
import bw_scr
from tas_join import load_tas
from vic_join import load_vic
from hx_ratings import prepare, ratings, price, add_inputs, last_chance, TUNED, MARKET
from hx_times import times, figures, add_figures

PAST = ["bwh_last_tab_mr", "bwh_tab_mr_ewm", "bwh_tab_mr_best5", "bwh_tabperf_ewm", "bwh_last_move", "bwh_move_ewm"]
SEEDS = 3


def by_race(tr, X, rounds, va=None, seed=0, y="won"):
    """LightGBM learning each race as one contest (softmax over its runners): the winner (y="won"), or a whole market's chances
    (y = a column that adds to 1 over each race; Test 23). va: stop when it no longer improves there."""
    def prep(d):
        d = d.sort_values("race", kind="stable"); r = pd.factorize(d.race)[0]; return d, np.flatnonzero(np.r_[True, r[1:] != r[:-1]]), r
    a, cut, r = prep(tr); t = a[y].to_numpy(float)

    def soft(s, cut, r):
        e = np.exp(s - np.maximum.reduceat(s, cut)[r]); return e / np.add.reduceat(e, cut)[r]

    def obj(s, _):
        p = soft(s, cut, r); return p - t, np.maximum(p * (1 - p), 1e-6)
    P = dict(objective=obj, learning_rate=.04, num_leaves=47, min_data_in_leaf=200, feature_fraction=.5, bagging_fraction=.8, bagging_freq=1,
             lambda_l2=5.0, verbose=-1, seed=seed, min_sum_hessian_in_leaf=5.0)
    kw = {}
    if va is not None:
        b, c2, r2 = prep(va); w = b[y].to_numpy(float); k = len(c2)
        kw = dict(valid_sets=[lgb.Dataset(b[X], b[y], free_raw_data=False)], feval=lambda s, _: ("ll", -(w * np.log(np.clip(soft(s, c2, r2), 1e-9, 1))).sum() / k, False),
                  callbacks=[lgb.early_stopping(80, verbose=False)])
    return lgb.train(P, lgb.Dataset(a[X], a[y]), num_boost_round=rounds, **kw)


def build(bw_dir, label, clock, closing=None):
    """Every starter with all inputs. Returns (rows, index of usable races, base inputs, market inputs, time inputs).
    closing: a function giving each PAST race's closing chances for the market rating (Test 24: BSP), instead of TAB's last price."""
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last")
    base = frame(bw, date(2100, 1, 1)).reset_index(drop=True); td = os.environ.get("TAS_DIR", "tas-data")
    P = prepare(base, margins(td, base)); o = ratings(P, **TUNED); pm = last_chance(base) if closing is None else closing(base)
    raw = pd.concat([load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(td), load_vic(td, bw)], ignore_index=True)
    d = add_vs(attach(base, run_features(raw))); assert len(d) == len(base)
    d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any())
    ok = usable(d).index; meta = d.loc[ok, ["race", "won", "date"]]; a = meta[(meta.date >= "2025-01-01") & (meta.date < TRAIN_END)]
    print(f"rows ready {clock()}", flush=True)
    best = lambda s: min((ll(price(s[a.index, 0], a.race, l), a), l) for l in (.7, .85, 1.0, 1.2, 1.5))
    cur = dict(MARKET); mk = ratings(P, market=pm, **cur); score = best(mk); tried = 1
    for k in ("kh2", "kh", "kd", "kt", "kb", "kh2"):
        for m in (.5, 1.8):
            c = {**cur, k: cur[k] * m}; z = ratings(P, market=pm, **c); s = best(z); tried += 1
            if s < score:
                cur, score, mk = c, s, z
    print(f"market rating after {tried} tries: " + ", ".join(f"{k} {v:.3g}" for k, v in cur.items()) + f"; Jan to Jun 2025 log loss {score[0]:.4f} (the finishing one: {best(o)[0]:.4f}) {clock()}", flush=True)
    new = add_inputs(d, o); mkt = add_inputs(d, mk, "rm"); g = d.groupby("race")
    for c in ("bwh_tab_mr_ewm", "bwh_tabperf_ewm"):
        d[f"{c}_vs"] = d[c] - g[c].transform("mean"); mkt.append(f"{c}_vs")
    mkt += PAST; tim = add_figures(d, figures(base, times(td, raw, base), o[:, 1], TRAIN_END)); d = d.copy()
    print(f"inputs: {len(FEATS + SECT_ALL)} form, {len(new)} ratings, {len(mkt)} market, {len(tim)} times {clock()}", flush=True)
    return d, ok, new, mkt, tim


def main(_bf, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 22, better prices\n")
    d, ok, new, mkt, tim = build(bw_dir, label, clock)
    B = FEATS + SECT_ALL + new; u = d.loc[ok]
    tr, va, te = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date >= TEST_START]
    V, T = {}, {}
    for n, f in (("form + ratings", B), ("+ market", B + mkt), ("+ times", B + tim), ("+ market + times", B + mkt + tim)):
        v_, t_, m, _ = fit(tr, va, te, f, CATS); V[n], T[n] = v_.p_model, t_.p_model
        if n == "+ market + times":
            i = pd.Series(m.booster_.feature_importance("gain"), index=f + CATS); i = i / i.sum(); print(f"share of gain: ratings {i[new].sum():.0%}, market {i[mkt].sum():.0%}, times {i[tim].sum():.0%}")
        print(f"{n} fitted {clock()}", flush=True)
    for n, f in (("ratings", B), ("ratings + times", B + tim), ("ratings + market + times", B + mkt + tim)):
        X = f + CATS; pv, pt, pl, rounds = 0, 0, 0, []
        for s in range(SEEDS):
            m = by_race(tr, X, 3000, va, s); rounds.append(m.best_iteration); pv = pv + m.predict(va[X]) / SEEDS; pt = pt + m.predict(te[X]) / SEEDS
        full = u[u.date < VALID_END]
        for s in range(SEEDS):
            pl = pl + by_race(full, X, int(np.mean(rounds) * 1.1), None, s).predict(te[X]) / SEEDS
        sm = lambda s, x: pd.Series(price(s, x.race, 1.0), x.index)
        V["by race: " + n], T["by race: " + n] = sm(pv, va), sm(pt, te); V["to Dec: " + n], T["to Dec: " + n] = sm(pv, va), sm(pl, te)
        print(f"by race, {n}: rounds {rounds} {clock()}", flush=True)
    top = [n for n in V if n.startswith("+ market + times") or n.startswith("by race: ratings + market")]                     # two learners, equal say
    V["both learners"], T["both learners"] = (pd.Series(np.asarray(renorm(np.exp(sum(np.log(z[n]) for n in top) / 2), x.race)), x.index) for z, x in ((V, va), (T, te)))
    cut = np.sort(te.date.unique())[te.date.nunique() // 2]
    print("\n| log loss | Jul to Dec 2025: ours | with TAB | 2026: ours | first half | second half | with TAB | first half | second half |\n|---|---|---|---|---|---|---|---|---|")
    S = {}; h = te.date < cut
    for n in V:
        v = va.assign(p_model=V[n]); t = te.assign(p_model=T[n]); sv, _ = stage2(v, v, True); S[n], _ = stage2(v, t, True); L = lambda s, i: f"{ll(s[i], te[i]):.4f}"
        al = h | True
        print(f"| {n} | {ll(V[n], va):.4f} | {ll(sv, va):.4f} | {L(T[n], al)} | {L(T[n], h)} | {L(T[n], ~h)} | {L(S[n], al)} | {L(S[n], h)} | {L(S[n], ~h)} |")
    print(f"| TAB first | {ll(va.p_tab_open, va):.4f} | | {ll(te.p_tab_open, te):.4f} | {ll(te.p_tab_open[h], te[h]):.4f} | {ll(te.p_tab_open[~h], te[~h]):.4f} | | | |")
    print("\n| 2026 by state, ours / with TAB | " + " | ".join(STATES) + " |\n|" + "---|" * (len(STATES) + 1))
    for n in V:
        print(f"| {n} | " + " | ".join(f"{ll(T[n][i], te[i]):.4f} / {ll(S[n][i], te[i]):.4f}" if i.any() else "" for i in (te.state.astype(str) == s for s in STATES)) + " |")
    x = te.merge(bw_scr.read(bw_dir, TEST_START[:7]), on=["race", "number"], how="left").set_index(te.index); x["bt"] = (1 / x.tab_open).groupby(x.race).transform("sum") + x.late_first
    print("\n## Bets as they could have been made at the open, after deductions, 2026\n\n| | bets, winners | ROI (95% range) | $ at $100 | ROI at TAB last | beat TAB last |\n|---|---|---|---|---|---|")
    for n in V:
        q = S[n] * (1 - x.late_first / x.bt)
        for z in (.05, .10):
            b = x[x.late_n.notna() & (q * x.tab_open >= 1 + z) & (x.bt >= 1) & (x.tab_last > 1)]; bw_scr.line(f"{n}, {z:.0%}", b, ded="late_out")
            if z == .05:
                bw_scr.line("- first half", b[b.date < cut], ded="late_out"); bw_scr.line("- second half", b[b.date >= cut], ded="late_out")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
