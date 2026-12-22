"""The harness model's approach, on greyhounds (22 Dec 2026; the founder, from the harness side: "try the same approach the
Harness Model session used today on the greyhound model, and see if it beats your current model").

What the harness side did (research/harness: hx_ratings.py, bw_better.py, bw_bsp.py, Tests 21 to 23), against ours:

  - one rating per runner from who it raced and beat, moved rival by rival: ours has Elo and margin Elo, not this
  - the same rating taught by how the MARKET priced the runners against each other in past races, so a price is read
    against the rivals it was given: ours averages a dog's past prices whoever it met. This is the new part
  - time figures against par and the meeting; learning by whole race; training on BSP; weekly refits: ours has them
  - two models, one with no bookmaker's price and one with TAB's first price AS INPUTS (ours starts from TAB's book)

So four tries, on open_brief.py's walk (the results of the races priced blanked, September 2026 on locked):

  hx_ours     their learner on our inputs and the two ratings, no bookmaker's price, taught on BSP
  hx_open     the same with TAB's first prices as inputs: their model as they built it
  gbm_rate    the open model's own fit with the two ratings added to its inputs
  net_rate    net_pre with the two ratings added

The ratings' settings are found as theirs were, by trying each up and down, on January to October 2024 only, before the
first month any try prices. A day's races are all read before any of them is learnt from.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TUNE = ("2024-01-01", "2024-11-01")
FORM = dict(kh=.14, kh2=.08, tau=3.6, kb=.005, gap=2.7)             # hx_ratings.TUNED, for dogs a gap in lengths
MARKET = dict(kh=.5, kh2=.8, tau=2.0, kb=.018, gap=1.0)             # hx_ratings.TUNED_MARKET
LAMBDAS = (.7, .85, 1.0, 1.2, 1.5)
KEEP: dict = {}                                                      # the ratings, worked out once a run


def prepare(runs: pd.DataFrame) -> dict:
    """Every run in day order, races together, as arrays."""
    r = runs.sort_values(["date", "race_id"], kind="mergesort")
    race = r.race_id.values
    cut = np.flatnonzero(np.r_[True, race[1:] != race[:-1]])
    draw = r.track.astype(str) + "|" + r.get("distance", pd.Series(0, index=r.index)).astype(str) + "|" + r.get(
        "box", pd.Series(0, index=r.index)).astype(str)
    fin = r.h_finish.values.astype(float)
    mk = r.h_p_mkt.astype(float)
    sp = (r.h_p_sp if "h_p_sp" in r else r.h_p_mkt).astype(float)
    return dict(ps=(sp / sp.groupby(race).transform("sum")).values,
                row=r.index.values, cut=cut, end=np.r_[cut[1:], len(r)], day=r.date.values[cut], h=pd.factorize(r.dog)[0],
                b=pd.factorize(draw)[0], pos=np.where(np.isfinite(fin), fin, 99.0), mg=r.h_margin.values.astype(float),
                pm=(mk / mk.groupby(race).transform("sum")).values, res=np.maximum.reduceat(np.nan_to_num(r.h_won.values.astype(float)), cut) > 0,
                race=race, won=r.h_won.values.astype(float), date=r.date.values, n=len(r))


def ratings(P: dict, market: bool, kh, kh2, tau, kb, gap, frm: int = 0, to: int | None = None, state: tuple | None = None,
            prob: str = "pm"):
    """hx_ratings.ratings for dogs: (score, the dog's part, the draw's part, races it stands on) before each race. After a
    race each dog's part moves by how it did against each rival, by finish and margin or by the market's chances, less
    how its rating said it should. With state, the races frm to `to` only, from that state: (the numbers, the state after
    them), the market read from P[prob]."""
    whole = state is None
    H, N, B = ((np.zeros(P["h"].max() + 1), np.zeros(P["h"].max() + 1), np.zeros(P["b"].max() + 1)) if whole
               else tuple(a.copy() for a in state))
    out, wait, last = np.zeros((P["n"], 4)), [], None
    h_, b_, pos, mg, pm = P["h"], P["b"], P["pos"], P["mg"], P[prob]

    def settle():
        for i, j in wait:
            if market:
                q = pm[i:j]
                if not np.isfinite(q).all():
                    continue
                act = q[:, None] / (q[:, None] + q[None, :])
            else:
                po, m = pos[i:j], mg[i:j]
                act = np.where(po[:, None] < po[None, :], 1.0, np.where(po[:, None] > po[None, :], 0.0, .5))
                if np.isfinite(m).all():
                    m = np.clip(m, 0, 30)
                    act = .5 * act + .5 / (1 + np.exp(np.clip((m[:, None] - m[None, :]) / gap, -30, 30)))
            s = out[i:j, 0]
            exp = 1 / (1 + np.exp(np.clip(s[None, :] - s[:, None], -30, 30)))
            g = (act - exp).sum(1) / max(j - i - 1, 1)
            h = h_[i:j]
            H[h] += (kh / (1 + N[h] / tau) + kh2) * g
            N[h] += 1
            np.add.at(B, b_[i:j], kb * g)
        wait.clear()
    for r in range(frm, len(P["cut"]) if to is None else to):
        i, j = P["cut"][r], P["end"][r]
        if P["day"][r] != last:
            settle()
            last = P["day"][r]
        h, b = h_[i:j], b_[i:j]
        out[i:j, 1], out[i:j, 2], out[i:j, 3] = H[h], B[b], N[h]
        out[i:j, 0] = out[i:j, 1] + out[i:j, 2]
        if P["res"][r]:
            wait.append((i, j))
    if whole:
        return out
    settle()
    return out, (H, N, B)


def ratings_as_published(P: dict, cur: dict) -> np.ndarray:
    """The market rating as a live morning could have worked it out: each race's rating from the runs whose BSP Betfair
    had published by then (open_brief_methods.published) at BSP, and the runs since at their starting price."""
    import open_brief_methods as OM
    day = P["day"].astype("datetime64[D]")
    month = day.astype("datetime64[M]")
    dom = (day - month.astype("datetime64[D]")).astype(int) + 1
    out = np.zeros((P["n"], 4))
    zero = (np.zeros(P["h"].max() + 1), np.zeros(P["h"].max() + 1), np.zeros(P["b"].max() + 1))
    before, before_at, full, at = zero, 0, zero, 0       # every race at BSP to the end of the month before last, and of last
    for M in np.unique(month):
        a, e = np.searchsorted(month, M, "left"), np.searchsorted(month, M, "right")
        c = a + int((dom[a:e] < OM.PUBLISHED_ON).sum())
        for lo, hi, state, since in ((a, c, before, before_at), (c, e, full, at)):
            if hi > lo:
                _, s = ratings(P, True, **cur, frm=since, to=a, state=state, prob="ps") if since < a else (None, state)
                # the month's own races from its first, so the second part has the first's runs at their starting price
                o, _ = ratings(P, True, **cur, frm=a, to=hi, state=s, prob="ps")
                i, j = P["cut"][lo], P["end"][hi - 1]
                out[i:j] = o[i:j]
        before, before_at = full, a
        _, full = ratings(P, True, **cur, frm=a, to=e, state=full)
        at = e
    return out


def fits(P: dict, o: np.ndarray) -> float:
    """The winners' log loss of the ratings alone on TUNE, at the best of LAMBDAS."""
    m = (P["date"] >= np.datetime64(TUNE[0])) & (P["date"] < np.datetime64(TUNE[1]))
    s, race, won = o[m, 0], P["race"][m], P["won"][m]
    cut = np.flatnonzero(np.r_[True, race[1:] != race[:-1]])
    size = np.diff(np.r_[cut, len(race)])
    best = np.inf
    for lam in LAMBDAS:
        z = lam * s
        z = z - np.repeat(np.maximum.reduceat(z, cut), size)
        p = np.exp(z) / np.repeat(np.add.reduceat(np.exp(z), cut), size)
        best = min(best, -np.log(np.clip(p[won == 1], 1e-12, None)).mean())
    return best


def tuned(P: dict, market: bool, start: dict) -> tuple:
    """Each setting tried at half and 1.8 times, kept when it is better (hx: bw_better.build)."""
    cur = dict(start)
    o = ratings(P, market, **cur)
    score = fits(P, o)
    for k in ("kh2", "kh", "kb", "tau") + (() if market else ("gap",)):
        for f in (.5, 1.8):
            c = {**cur, k: cur[k] * f}
            z = ratings(P, market, **c)
            s = fits(P, z)
            if s < score:
                cur, score, o = c, s, z
    return o, cur, score


def rating_inputs(runs: pd.DataFrame, settings: dict | None = None) -> tuple:
    """(race_id, dog and the ratings as inputs, their names): each rating, its dog's part, the races it stands on, and
    set against the race: less the mean, less the best, its rank, and the field's mean. settings: the tuned settings of
    an earlier run (KEEP["settings"]), so a nightly card works the ratings out as its train did."""
    import open_brief_methods as OM
    how = OM.MARKET_AS                                 # how an earlier run's market is read (open_brief_methods)
    if KEEP.get("as") == how:
        return KEEP["table"], KEEP["names"]
    P = prepare(runs.reset_index(drop=True))
    if how == "sp":
        P["pm"] = P["ps"]
    out = {"race_id": P["race"], "dog": runs.reset_index(drop=True).dog.astype(str).values[P["row"]]}
    race, used = P["race"], {}
    for pre, market, start in (("rt", False, FORM), ("rm", True, MARKET)):
        if settings:
            cur = settings[pre]
            o = ratings(P, market, **cur) if not (market and how == "pub") else None
        else:
            o, cur, s = tuned(P, market, start)
            print(f"  {'market' if market else 'form-line'} rating alone, Jan to Oct 2024: log loss {s:.4f} at "
                  + ", ".join(f"{k} {v:.3g}" for k, v in cur.items() if not (market and k == "gap")), flush=True)
        used[pre] = cur
        if market and how == "pub":
            o = ratings_as_published(P, cur)
        for i, c in enumerate(("score", "dog", "draw", "runs")):
            out[f"x_{pre}_{c}"] = o[:, i].astype("float32")
        for c in ("score", "dog"):
            v = pd.Series(o[:, 0 if c == "score" else 1])
            g = v.groupby(race)
            out[f"x_{pre}_{c}_vs"] = (v - g.transform("mean")).astype("float32").values
            out[f"x_{pre}_{c}_rank"] = g.rank(ascending=False, method="min").astype("float32").values
        v = pd.Series(o[:, 0])
        out[f"x_{pre}_top"] = (v - v.groupby(race).transform("max")).astype("float32").values
        out[f"x_{pre}_field"] = pd.Series(o[:, 1]).groupby(race).transform("mean").astype("float32").values
    t = pd.DataFrame(out)
    KEEP.update({"table": t, "names": [c for c in t if c.startswith("x_")], "as": how, "settings": used})
    return KEEP["table"], KEEP["names"]


def with_ratings(t: pd.DataFrame, view) -> tuple:
    tab, names = rating_inputs(view.all_runs)
    return t.merge(tab, on=["race_id", "dog"], how="left"), names


PRICES = ("x_lp_tab", "x_tab_book", "x_n_bet", "x_gap")              # what TAB's first book gives, straight or by difference


def hx(train, price, view, month, tab: bool, seeds: int = 2):
    """bw_better.by_race and bw_bsp: LightGBM over whole races, taught BSP's chances (the starting price's where Betfair has
    no full book), rounds stopped on the three months before, refitted to the month at 1.1 times them."""
    import lightgbm as lgb
    import open_brief_methods as OM
    train, names = with_ratings(train, view)
    price, _ = with_ratings(price, view)
    X = [c for c in view.inputs if tab or c not in PRICES] + names
    cats = {c: sorted(set(train[c]) | set(price[c])) for c in view.cats}

    def frame(t):
        x = t[X].copy()
        for c in view.cats:
            x[c] = pd.Categorical(t[c], categories=cats[c])
        if tab:
            lt = np.log(np.clip(t.tab, 1e-12, None))
            x["o_rank"] = t.tab.groupby(t.race_id.values).rank(ascending=False, method="min")
            x["o_top"] = lt - lt.groupby(t.race_id.values).transform("max")
        return x
    sp = view.runs[["race_id", "dog", "h_p_mkt"]].drop_duplicates(["race_id", "dog"])
    y = train[["race_id", "dog"]].merge(sp, on=["race_id", "dog"], how="left").h_p_mkt
    y = (y / y.groupby(train.race_id.values).transform("sum")).values
    y = np.where(train.full.values.astype(bool), train.q.values.astype(float), y)
    whole = pd.Series(np.isfinite(y)).groupby(train.race_id.values).transform("all").values
    y = np.where(whole, y, train.won.values.astype(float))
    P = dict(learning_rate=.04, num_leaves=47, min_data_in_leaf=200, feature_fraction=.5, bagging_fraction=.8, bagging_freq=1,
             lambda_l2=5.0, verbose=-1, min_sum_hessian_in_leaf=5.0)

    def cuts(race):
        c = np.flatnonzero(np.r_[True, race[1:] != race[:-1]])
        return c, np.diff(np.r_[c, len(race)])

    def soft(s, c, k):
        e = np.exp(s - np.repeat(np.maximum.reduceat(s, c), k))
        return e / np.repeat(np.add.reduceat(e, c), k)

    def fit(m, rounds, seed, va=None):
        c, k = cuts(train.race_id.values[m])
        t = y[m]

        def obj(s, _):
            p = soft(s, c, k)
            return p - t, np.maximum(p * (1 - p), 1e-6)
        kw = {}
        if va is not None:
            c2, k2 = cuts(train.race_id.values[va])
            w = y[va]
            kw = dict(valid_sets=[lgb.Dataset(F[va], w, free_raw_data=False)], callbacks=[lgb.early_stopping(80, verbose=False)],
                      feval=lambda s, _: ("ll", -(w * np.log(np.clip(soft(s, c2, k2), 1e-9, 1))).sum() / len(c2), False))
        return lgb.train(dict(P, objective=obj, seed=seed), lgb.Dataset(F[m], t, free_raw_data=False), num_boost_round=rounds, **kw)
    F, G = frame(train), frame(price)
    a, v = OM.split_val(train, month)
    s = np.zeros(len(price))
    used = []
    for i in range(seeds):
        n = max(20, int(fit(a, 3000, i, v).best_iteration * 1.1))
        used.append(n)
        s += fit(np.ones(len(train), bool), n, i).predict(G) / seeds
    print(f"  {month}: {F.shape[1]} inputs, rounds {used}", flush=True)
    return np.exp(s - pd.Series(s).groupby(price.race_id.values).transform("max").values).clip(1e-9)


class Wider:
    """The view with the ratings among its inputs, for the methods that were there before."""

    def __init__(self, view, names):
        self.v, self.names = view, names
        self.runs = view.runs.merge(KEEP["table"].rename(columns=lambda c: c[2:] if c.startswith("x_") else c),
                                    on=["race_id", "dog"], how="left")

    inputs = property(lambda s: s.v.inputs + s.names)
    cats = property(lambda s: s.v.cats)
    all_runs = property(lambda s: s.v.all_runs)


def rated(fn, train, price, view, month, **kw):
    """One of open_brief_methods' own methods with the two ratings added to its inputs."""
    train, names = with_ratings(train, view)
    price, _ = with_ratings(price, view)
    return fn(train, price, Wider(view, names), month, **kw)
