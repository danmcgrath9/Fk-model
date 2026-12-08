"""Round 84: rules and models that beat the bookmakers once the minimum bet limit applies (8 Dec 2026, founder: "Is
there a way we win at Sportsbet etc"; "Surely you can get better and find rules etc and models that are better than
those markets when MBL laws hit")

Test 92 found the model's edge gone by midday at TAB's price (-0.2% a unit by the corrected BSP; +1.0% with the model
moved by TAB's move). Greyhound Racing Victoria's minimum bet limit makes an approved operator (TAB, Sportsbet,
Ladbrokes and the rest) lay a fixed-odds win bet up to a set amount, once per runner per customer per race, however
the account has done, for bets after midday at meetings whose first race starts at 2pm or later. Test 92 tried one
price (TAB's) at one moment (midday) with the morning's model. This round tries every bookmaker in the Betwatch files,
at eight moments from midday to a minute before the jump, with models refitted for the moment from what is known then.

Stated before the run, February 2025 on, meetings whose first race starts at 2pm or later, runners that ran, bets with
a corrected BSP:

  - the moments: midday (or TAB's open when TAB opens later), and 120, 60, 30, 15, 5, 2 and 1 minutes before the
    advertised start, each only when it is after midday. At each, every bookmaker's price standing then (the last
    change at or before it), and the deduction for the dogs scratched after it (TAB's deduction table, applied to
    every book's price)
  - each book's chance at the moment is its share of the field standing then (1 / price over the sum for every runner
    not yet scratched), only when the book prices that whole field; the market's chance is the mean of the books'
  - the models, conditional logits on log chances, each fitted on one half and judged on the other (fitted on Feb 2025
    to Jan 2026, judged Feb 2026 on, and the other way round), so every figure below is out of sample:
      * ours as it stood at TAB's open (the saved fit named by ROUND84_FIT, default r79:c_v, Test 98's model), no refit.
        ROUND84_FIT=none runs without ours (no saved walk needed): the market, TAB's open + the market, TAB's open +
        each book, and the boosted trees from the second
      * the market alone at the moment (its power fitted)
      * ours + the market at the moment
      * ours + TAB's open + the market at the moment (the market's move since the open)
      * ours + TAB's open + each book's own chance at the moment (only where every book prices the field)
      * boosted trees (LightGBM, a race softmax) on everything known at the moment, starting from the third logit's
        score: its inputs, each book's chance, the market's move, ours against the market, how far the books
        disagree, the best price against the market's fair price, the dog's rank and the field's size. Grown on
        the first three quarters of the half it is fitted on, with the number of trees kept chosen on the last quarter
    The model's chance is over the runners that ran; the decision uses it scaled back to the field standing at the
    moment (times the market's share of the runners that ran), so a dog scratched later is not known at the bet
  - the rules, flat stakes, the fair price under $15:
      * each model at the best price of the books at the moment, expected value 5% and 10% or more
      * the last model at each book's own price, 5% or more (one account each)
      * no model: a book's price at least 0%, 5% or 10% over the other books' fair price (their mean share)
      * no model: dogs the market has shortened 30% or more since TAB's open, and dogs it has eased 30% or more, at the
        best price
      * no model: every runner at the best price, in bands of that price (the bookmakers' price bias at the moment)
  - judged by the corrected BSP (round 58) per bet with its standard error in each half, realised flat return and units,
    losing months, and what the minimum bet would carry: each bet staked to win $500, or $1,000 at a metropolitan
    meeting (amounts not confirmed, as Test 92), expected dollars a month by the corrected BSP and realised
  - what counts as found, set before the run: positive by the corrected BSP in both halves and at least two standard
    errors above zero in each. Positive in both and two standard errors in one is "worth watching". About 200 rules
    and moments are tried, so a few will clear two standard errors in one half by chance alone; clearing it in both
    halves by chance is about one in two thousand for each

    python research/greyhound/topaz_round84.py DIR LABEL    (as round 74: BETWATCH_DIR, the saved walks named)

Counts, sums and rates only: no race, dog or price is printed (bookmakers are named).
"""
import gzip
import json
import os
import sys
import time
import warnings
from bisect import bisect_right
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gbm_v0                     # noqa: E402
import topaz_round32 as R32       # noqa: E402
import topaz_round74 as R74       # noqa: E402

SINCE = "2025-02-01"
HALVES = [("Feb 2025 to Jan 2026", "2025-02-01", "2026-02-01"), ("Feb 2026 on", "2026-02-01", None)]
MOMENTS = [("midday", None), ("2 hours before", 120), ("1 hour before", 60), ("30 minutes before", 30),
           ("15 minutes before", 15), ("5 minutes before", 5), ("2 minutes before", 2), ("1 minute before", 1)]
FIT_TAG, FIT_COL = (os.environ.get("ROUND84_FIT", "r79:c_v").split(":") + ["c_v"])[:2]
EVS = (0.05, 0.10)
BAND = 15.0
OUTLIER = (0.0, 0.05, 0.10)
STEAM = 1.3
PRICE_BANDS = [("under $2", 0.0, 2.0), ("$2 to $4", 2.0, 4.0), ("$4 to $8", 4.0, 8.0), ("$8 to $15", 8.0, 15.0),
               ("$15 and over", 15.0, np.inf)]
EXCHANGES = ("betfair",)
TAB = "Tab"
RIDGE = 5.0                       # a small penalty on the weights, so two books with near-identical prices share one
GBM = os.environ.get("ROUND84_GBM", "yes").strip().lower() != "no"
GBM_ROUNDS = int(os.environ.get("ROUND84_GBM_ROUNDS", "300") or 300)
GBM_PARAMS = dict(learning_rate=0.03, num_leaves=15, min_data_in_leaf=500, feature_fraction=0.8, bagging_fraction=0.8,
                  bagging_freq=1, lambda_l2=10.0, verbose=-1, seed=1)


# ---------------------------------------------------------------------------------------------------------- prices

def flucs_of(v: dict, start: float) -> list:
    """A book's price changes for one runner, in time order, up to the start: [(price, epoch seconds)]."""
    fl = []
    for p, tt in (v or {}).get("flucs") or []:
        try:
            p = float(p)
        except (TypeError, ValueError):
            continue
        s = R32.ts(tt)
        if p > 1 and np.isfinite(s) and (not np.isfinite(start) or s <= start):
            fl.append((p, s))
    fl.sort(key=lambda f: f[1])
    return fl


def price_at(fl: tuple, t: float) -> float:
    """The price standing at time t from (prices, times): the last change at or before t; NaN before the first."""
    i = bisect_right(fl[1], t)
    return fl[0][i - 1] if i else np.nan


def moment_time(mins, noon: float, tab_open: float, start: float) -> float:
    """The moment's epoch time when the limit applies then (after midday, after TAB's open, before the start); NaN
    otherwise."""
    tau = max(noon, tab_open) if mins is None else start - 60.0 * mins
    return tau if (tau >= noon and tau >= tab_open and tau < start) else np.nan


def race_rows(r: dict, first_start: float) -> list:
    """One row per runner that ran, at meetings whose first race starts at 2pm or later: for every moment, each book's
    price then (`<book>@<moment>`) and its share of the field standing then (`<book>_s@<moment>`, only when the book
    prices that whole field), the deduction for the dogs scratched after the moment, and whether any were."""
    start = R32.ts(r.get("start"))
    if not (np.isfinite(start) and np.isfinite(first_start)) or R74.clock(first_start) < R74.LATE_FIRST_RACE:
        return []
    noon = R74.noon_of(r.get("date"))
    if not np.isfinite(noon):
        return []
    runners = []
    for ru in r.get("runners", []):
        books = {}
        for b, v in (ru.get("books") or {}).items():
            if any(e in str(b).lower() for e in EXCHANGES):
                continue
            fl = flucs_of(v, start)
            if fl:
                books[str(b)] = ([f[0] for f in fl], [f[1] for f in fl])
        st = R32.ts(ru.get("scratched")) if ru.get("scratched") else np.inf
        runners.append((ru.get("name"), books, np.inf if np.isnan(st) else st))
    firsts = [bk[TAB][1][0] for _, bk, _ in runners if TAB in bk]
    if not firsts:
        return []
    tab_open = min(firsts)
    names = sorted({b for _, bk, _ in runners for b in bk})
    ran = [i for i, (_, _, st) in enumerate(runners) if not np.isfinite(st)]
    rows = {i: {"date": r.get("date"), "dog_raw": runners[i][0], "bw_start": start,
                "bw_metro": bool(R74.is_metro(r.get("track"), first_start))} for i in ran}
    for lab, mins in MOMENTS:
        tau = moment_time(mins, noon, tab_open, start)
        if not np.isfinite(tau):
            continue
        field = [i for i, (_, _, st) in enumerate(runners) if st > tau]
        later = [i for i in field if np.isfinite(runners[i][2])]
        cents = 0
        for i in later:
            fl = runners[i][1].get(TAB)
            if fl:
                ps = price_at(fl, runners[i][2])
                cents += R32.table_cents(price_at(fl, tau) if np.isnan(ps) else ps)
        for i in ran:
            rows[i][f"ded@{lab}"] = min(R32.MAX_CENTS, cents) / 100
            rows[i][f"scr@{lab}"] = bool(later)
        for b in names:
            pr = {i: price_at(runners[i][1][b], tau) if b in runners[i][1] else np.nan for i in field}
            full = all(np.isfinite(v) and v > 1 for v in pr.values())
            tot = sum(1 / v for v in pr.values()) if full else np.nan
            for i in ran:
                rows[i][f"{b}@{lab}"] = pr[i]
                rows[i][f"{b}_s@{lab}"] = (1 / pr[i]) / tot if full else np.nan
    return [rows[i] for i in ran]


def load_window(bdir: str) -> pd.DataFrame:
    """Every runner that ran at a meeting from 2pm, February 2025 on, with each book's price at every moment."""
    rows = []
    for f in sorted(Path(bdir).glob("betwatch_VIC_G_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            races = json.load(fh).get("races", [])
        races = [r for r in races if str(r.get("date") or "") >= SINCE]
        first = {}
        for r in races:
            s = R32.ts(r.get("start"))
            k = (r.get("date"), r.get("track"))
            if np.isfinite(s):
                first[k] = min(first.get(k, np.inf), s)
        for r in races:
            rows.extend(race_rows(r, first.get((r.get("date"), r.get("track")), np.nan)))
    bw = pd.DataFrame(rows)
    if bw.empty:
        return bw
    bw["date"] = pd.to_datetime(bw.date, errors="coerce")
    bw["_dn"] = gbm_v0.norm_name(bw.dog_raw.fillna(""))
    return bw.drop(columns="dog_raw").drop_duplicates(["date", "_dn"], keep=False)


def books_in(t: pd.DataFrame) -> list:
    """The books with a price column, TAB first."""
    names = sorted({c.split("@")[0] for c in t.columns if "@" in c and "_s@" not in c
                    and not c.startswith(("ded@", "scr@"))})
    return sorted(names, key=lambda b: (b != TAB, b))


# ---------------------------------------------------------------------------------------------------------- models

class Races:
    """Rows grouped by race for a softmax: the order that sorts them by race, and each race's start and size."""

    def __init__(self, race: np.ndarray):
        self.order = np.argsort(race, kind="stable")
        r = race[self.order]
        self.starts = np.flatnonzero(np.r_[True, r[1:] != r[:-1]]) if len(r) else np.array([], int)
        self.sizes = np.diff(np.r_[self.starts, len(r)])

    def softmax(self, s: np.ndarray) -> np.ndarray:
        """Each row's share of its race, in the caller's order."""
        ss = s[self.order]
        m = np.repeat(np.maximum.reduceat(ss, self.starts), self.sizes)
        e = np.exp(ss - m)
        z = np.repeat(np.add.reduceat(e, self.starts), self.sizes)
        out = np.empty_like(ss)
        out[self.order] = e / z
        return out


def clogit_fit(X: np.ndarray, won: np.ndarray, race: np.ndarray) -> np.ndarray:
    """A conditional logit's weights on the inputs (log chances), by maximum likelihood over races with one winner."""
    g = Races(race)
    k = X.shape[1]

    def f(w):
        p = g.softmax(X @ w)
        ll = -np.log(np.clip(p[won == 1], 1e-300, None)).sum() + RIDGE * (w @ w)
        return ll, -(X.T @ (won - p)) + 2 * RIDGE * w
    res = minimize(f, np.full(k, 1.0 / k), jac=True, method="L-BFGS-B")
    return res.x


def valid_races(race: np.ndarray, ok: np.ndarray) -> np.ndarray:
    """Rows whose whole race has every input."""
    return pd.Series(ok).groupby(race).transform("all").values


def one_winner(race: np.ndarray, won: np.ndarray) -> np.ndarray:
    return pd.Series(won).groupby(race).transform("sum").values == 1


def logs(t: pd.DataFrame, cols: list) -> np.ndarray:
    return np.log(np.clip(t[cols].values.astype(float), 1e-12, None))


def cross_fit(t: pd.DataFrame, cols: list, have: np.ndarray) -> tuple:
    """The model on cols fitted on each half and applied to the other: (chance over the runners that ran, NaN outside
    the halves or where an input is missing; {half fitted on: weights})."""
    race = t.race_id.values
    won = t.won.values.astype(float)
    ok = valid_races(race, have & np.isfinite(t[cols].values.astype(float)).all(axis=1)
                     & (t[cols].values.astype(float) > 0).all(axis=1))
    p = np.full(len(t), np.nan)
    weights = {}
    for (fname, flo, fhi), (_, alo, ahi) in ((HALVES[0], HALVES[1]), (HALVES[1], HALVES[0])):
        fit = ok & in_period(t, flo, fhi) & one_winner(race, won)
        app = ok & in_period(t, alo, ahi)
        if fit.sum() < 1000 or not app.any():
            continue
        w = clogit_fit(logs(t[fit], cols), won[fit], race[fit])
        weights[fname] = w
        p[app] = Races(race[app]).softmax(logs(t[app], cols) @ w)
    return p, weights


def gbm_inputs(t2: pd.DataFrame, nbooks: int) -> pd.DataFrame:
    """What is known at the moment, for the boosted trees: ours, TAB's open, the market and each book (log chances),
    the market's move since TAB's open, ours against the market, how far the books disagree, the best price against
    the market's fair price, the dog's rank in the market and the field's size."""
    race = t2.race_id.values
    lg = lambda c: np.log(np.clip(t2[c].values.astype(float), 1e-12, None))      # noqa: E731
    S = t2[[f"_b{j}" for j in range(nbooks)]].values.astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        disp = (np.nanmax(S, axis=1) - np.nanmin(S, axis=1)) / t2._mkt.values
        value = np.log(t2._best.values * t2._mkt.values)
    f = pd.DataFrame({"ours": lg("_ours"), "open": lg("_open"), "mkt": lg("_mkt"), "move": lg("_mkt") - lg("_open"),
                      "ours_vs_mkt": lg("_ours") - lg("_mkt"), "disp": disp, "value": value,
                      "rank": pd.Series(t2._mkt.values).groupby(race).rank(ascending=False).values,
                      "field": pd.Series(race).groupby(race).transform("size").values}, index=t2.index)
    for j in range(nbooks):
        f[f"book{j}"] = np.log(np.clip(S[:, j], 1e-12, None))
    return f


def gbm_cross_fit(t2: pd.DataFrame, base_cols: list, nbooks: int, have: np.ndarray) -> tuple:
    """Boosted trees on what is known at the moment, learning what the conditional logit on base_cols misses (its
    score is the starting point), fitted on each half and applied to the other. Within the half it is fitted on, the
    trees are grown on the first three quarters of the dates and the number kept is the one that does best on the last
    quarter (none, when no tree beats the logit there). Returns (the chance over the runners that ran, NaN outside the
    halves or where the logit's inputs are missing; {half fitted on: trees kept})."""
    import lightgbm as lgb
    import topaz_v1 as V1
    race = t2.race_id.values
    won = t2.won.values.astype(float)
    ok = valid_races(race, have & np.isfinite(t2[base_cols].values.astype(float)).all(axis=1)
                     & (t2[base_cols].values.astype(float) > 0).all(axis=1))
    X = gbm_inputs(t2, nbooks)
    p = np.full(len(t2), np.nan)
    kept = {}
    for (fname, flo, fhi), (_, alo, ahi) in ((HALVES[0], HALVES[1]), (HALVES[1], HALVES[0])):
        fit = ok & in_period(t2, flo, fhi) & one_winner(race, won)
        app = ok & in_period(t2, alo, ahi)
        if fit.sum() < 4000 or not app.any():
            continue
        w = clogit_fit(logs(t2[fit], base_cols), won[fit], race[fit])
        cut = t2.date[fit].quantile(0.75)
        tr = fit & (t2.date < cut).values
        va = fit & (t2.date >= cut).values
        fi = np.flatnonzero(tr)
        fi = fi[np.argsort(race[fi], kind="stable")]
        groups = pd.Series(race[fi]).groupby(race[fi], sort=False).size().values
        ds = lgb.Dataset(X.iloc[fi], won[fi], init_score=logs(t2.iloc[fi], base_cols) @ w, free_raw_data=False)
        bst = lgb.train(dict(GBM_PARAMS, objective=V1.softmax_obj(groups)), ds, num_boost_round=GBM_ROUNDS)
        vi = np.flatnonzero(va)
        off = logs(t2.iloc[vi], base_cols) @ w
        gv = Races(race[vi])
        wv = won[vi] == 1

        def vloss(k):
            s = off + (bst.predict(X.iloc[vi], num_iteration=k, raw_score=True) if k else 0.0)
            return -np.log(np.clip(gv.softmax(s)[wv], 1e-300, None)).mean()
        losses = {k: vloss(k) for k in range(0, GBM_ROUNDS + 1, 25)}
        best = min(losses, key=losses.get)
        kept[fname] = best
        ai = np.flatnonzero(app)
        s = logs(t2.iloc[ai], base_cols) @ w
        if best:
            s = s + bst.predict(X.iloc[ai], num_iteration=best, raw_score=True)
        p[ai] = Races(race[ai]).softmax(s)
    return p, kept


def in_period(t: pd.DataFrame, a, b) -> np.ndarray:
    m = np.ones(len(t), bool)
    if a:
        m &= (t.date >= a).values
    if b:
        m &= (t.date < b).values
    return m


# ---------------------------------------------------------------------------------------------------------- judging

def paid_at(price: np.ndarray, ded: np.ndarray) -> np.ndarray:
    return 1 + (price - 1) * (1 - np.nan_to_num(ded))


def judge(t: pd.DataFrame, m: np.ndarray, paid: np.ndarray) -> dict:
    """Flat bets in m that have a corrected BSP: per half the corrected BSP per bet and its standard error, realised
    flat return and units, losing months, and the minimum bet's expected and realised dollars a month."""
    y = m & np.isfinite(t.q_bsp.values.astype(float)) & np.isfinite(paid) & (paid > 1)
    out = {"n": int(y.sum())}
    if not out["n"]:
        return out
    q = t.q_bsp.values.astype(float)
    won = t.won.values.astype(float)
    v = paid * q - 1
    real = np.where(won == 1, paid - 1, -1.0)
    for hname, lo, hi in HALVES:
        k = y & in_period(t, lo, hi)
        n = int(k.sum())
        out[hname] = (float(v[k].mean()), float(v[k].std(ddof=1) / np.sqrt(n))) if n > 1 else (np.nan, np.nan)
    mon = t.date[y].dt.to_period("M")
    months = max(mon.nunique(), 1)
    out["a_month"] = out["n"] / months
    out["roi"] = float(real[y].mean())
    out["units"] = float(real[y].sum())
    by_m = pd.Series(real[y]).groupby(mon.values).sum()
    out["losing"] = f"{int((by_m < 0).sum())} of {len(by_m)}"
    amt = np.where(t.bw_metro.fillna(False).astype(bool).values, R74.TO_WIN["metro"], R74.TO_WIN["other"])
    with np.errstate(divide="ignore", invalid="ignore"):
        stake = np.where(paid > 1, amt / (paid - 1), 0.0)
    out["mbl_ev"] = float((stake * v)[y].sum() / months)
    out["mbl_real"] = float((stake * real)[y].sum() / months)
    return out


def found(j: dict) -> str:
    """Found: positive in both halves and two standard errors above zero in each; worth watching: positive in both
    and two standard errors in one."""
    try:
        (a, sa), (b, sb) = j[HALVES[0][0]], j[HALVES[1][0]]
    except KeyError:
        return ""
    if not all(np.isfinite([a, sa, b, sb])) or a <= 0 or b <= 0:
        return ""
    za, zb = a / sa if sa > 0 else 0, b / sb if sb > 0 else 0
    if za >= 2 and zb >= 2:
        return "found"
    return "worth watching" if max(za, zb) >= 2 else ""


def half_cell(j: dict, h: str) -> str:
    a, s = j.get(h, (np.nan, np.nan))
    return f"{a:+.1%} ({s:.1%})" if np.isfinite(a) else "none"


HEAD = ("| moment | rule | bets | a month | corrected BSP per bet (SE), Feb 2025 to Jan 2026 | same, Feb 2026 on | "
        "realised flat ROI | realised units | losing months | minimum bet, expected $ a month | minimum bet, realised "
        "$ a month | verdict |\n|" + "---|" * 12)


def row(moment: str, rule: str, j: dict) -> str:
    if not j.get("n"):
        return f"| {moment} | {rule} | 0 | | | | | | | | | |"
    return (f"| {moment} | {rule} | {j['n']:,} | {j['a_month']:.1f} | {half_cell(j, HALVES[0][0])} | "
            f"{half_cell(j, HALVES[1][0])} | {j['roi']:+.1%} | {j['units']:+,.1f} | {j['losing']} | "
            f"{j['mbl_ev']:+,.0f} | {j['mbl_real']:+,.0f} | {found(j)} |")


# ---------------------------------------------------------------------------------------------------------- the round

def market_columns(t: pd.DataFrame, lab: str, books: list) -> pd.DataFrame:
    """At one moment: the market's chance (the mean of the books' shares of the field standing then), the best price
    and its book, and the market's share of the runners that ran (to scale a ran-runner model back to the field)."""
    S = np.column_stack([t[f"{b}_s@{lab}"].values.astype(float) if f"{b}_s@{lab}" in t else np.full(len(t), np.nan)
                         for b in books])
    P = np.column_stack([t[f"{b}@{lab}"].values.astype(float) if f"{b}@{lab}" in t else np.full(len(t), np.nan)
                         for b in books])
    with np.errstate(invalid="ignore"):
        mkt = np.nanmean(S, axis=1)
    Pz = np.where(np.isfinite(P) & (P > 1), P, -np.inf)
    bi = np.argmax(Pz, axis=1)
    best = Pz[np.arange(len(t)), bi]
    best = np.where(np.isfinite(best), best, np.nan)
    race = t.race_id.values
    ran_mass = np.where(valid_races(race, np.isfinite(mkt)), pd.Series(mkt).groupby(race).transform("sum").values,
                        np.nan)
    return pd.DataFrame({"mkt": mkt, "best": best, "best_book": np.array(books, dtype=object)[bi],
                         "ran_mass": ran_mass}, index=t.index), S, P


def analyse(t: pd.DataFrame, books: list, t0: float, has_ours: bool = True) -> list:
    """Every rule at every moment; returns the rows that count as found or worth watching. Without ours (no saved
    walk), the models are the market's alone: the market, TAB's open + the market, TAB's open + each book, and the
    boosted trees from the second."""
    warnings.simplefilter("ignore", RuntimeWarning)
    race = t.race_id.values
    open_share = t.open_share.values.astype(float)
    ours = t.p_ours.values.astype(float)
    keep = []

    print("## 1. The moments: how much of the field each book has priced\n")
    print("| moment | runners | races | " + " | ".join(f"{b} prices the field" for b in books)
          + " | every book prices it | a dog scratched after the moment |\n|" + "---|" * (len(books) + 5))
    for lab, _ in MOMENTS:
        k = np.isfinite(t[f"ded@{lab}"].values.astype(float)) if f"ded@{lab}" in t else np.zeros(len(t), bool)
        if not k.any():
            print(f"| {lab} | 0 | 0 |" + " |" * (len(books) + 2))
            continue
        rk = pd.unique(race[k])
        cells = []
        allb = np.ones(k.sum(), bool)
        for b in books:
            c = f"{b}_s@{lab}"
            hb = np.isfinite(t[c].values.astype(float)[k]) if c in t else np.zeros(k.sum(), bool)
            allb &= hb
            cells.append(f"{hb.mean():.0%}")
        scr = t[f"scr@{lab}"].values[k].astype(bool)
        print(f"| {lab} | {int(k.sum()):,} | {len(rk):,} | " + " | ".join(cells)
              + f" | {allb.mean():.0%} | {pd.Series(scr).groupby(race[k]).any().mean():.0%} of races |")

    print("\n## 2. The models' weights, by moment (fitted on each half; inputs are log chances)\n")
    print("| moment | model | fitted on | weights |\n|---|---|---|---|")
    results = []
    for lab, _ in MOMENTS:
        if f"ded@{lab}" not in t:
            continue
        mc, S, P = market_columns(t, lab, books)
        ded = t[f"ded@{lab}"].values.astype(float)
        inw = np.isfinite(ded)
        t2 = t.assign(_mkt=mc.mkt.values, _open=open_share, _ours=ours, _best=mc.best.values)
        for j, b in enumerate(books):
            t2[f"_b{j}"] = S[:, j]
        each = [f"_b{j}" for j in range(len(books))]
        if has_ours:
            specs = {"the market at the moment": ["_mkt"], "ours + the market": ["_ours", "_mkt"],
                     "ours + TAB's open + the market": ["_ours", "_open", "_mkt"],
                     "ours + TAB's open + each book": ["_ours", "_open"] + each}
            models = {"ours at TAB's open (no refit)": np.where(
                valid_races(race, inw & np.isfinite(ours)), ours, np.nan)}
            gbm_base = specs["ours + TAB's open + the market"]
        else:
            specs = {"the market at the moment": ["_mkt"], "TAB's open + the market": ["_open", "_mkt"],
                     "TAB's open + each book": ["_open"] + each}
            models = {}
            gbm_base = specs["TAB's open + the market"]
        for nm, cols in specs.items():
            p, w = cross_fit(t2, cols, inw)
            models[nm] = p
            names = [{"_mkt": "market", "_ours": "ours", "_open": "TAB's open"}.get(c, books[int(c[2:])]
                                                                                       if c.startswith("_b") else c)
                     for c in cols]
            for fname, wv in w.items():
                print(f"| {lab} | {nm} | {fname} | " + ", ".join(f"{n} {v:.2f}" for n, v in zip(names, wv)) + " |")
        if GBM:
            pg, kept = gbm_cross_fit(t2, gbm_base, len(books), inw)
            models["boosted trees on everything known then"] = pg
            for fname, k in kept.items():
                print(f"| {lab} | boosted trees on everything known then | {fname} | {k} trees kept (of "
                      f"{GBM_ROUNDS}; 0 = the logit alone did best on the held-back quarter) |")
        best_paid = paid_at(mc.best.values, ded)
        scale = mc.ran_mass.values
        for nm, p in models.items():
            pd_ = p * scale                      # the chance scaled back to the field standing at the moment
            with np.errstate(divide="ignore", invalid="ignore"):
                fair = 1 / p
                ev = mc.best.values * pd_ - 1
            base = inw & np.isfinite(ev) & (fair < BAND)
            for e in EVS:
                m = base & (ev >= e)
                results.append(("model", lab, f"{nm}, best price, {e:.0%}+", judge(t, m, best_paid)))
            if nm.endswith("each book"):
                for j, b in enumerate(books):
                    pb = P[:, j]
                    with np.errstate(invalid="ignore"):
                        evb = pb * pd_ - 1
                    m = inw & np.isfinite(evb) & (fair < BAND) & (evb >= EVS[0])
                    results.append(("model", lab, f"{nm}, {b}'s price only, {EVS[0]:.0%}+",
                                    judge(t, m, paid_at(pb, ded))))
        # no model: a book's price over the other books' fair price
        for x in OUTLIER:
            val = np.full(len(t), -np.inf)
            pick = np.full(len(t), np.nan)
            for j in range(len(books)):
                others = np.delete(S, j, axis=1)
                with np.errstate(invalid="ignore"):
                    c_o = np.nanmean(others, axis=1)
                    v = P[:, j] * c_o
                better = np.isfinite(v) & (v > val) & (1 / np.where(c_o > 0, c_o, np.nan) < BAND)
                val = np.where(better, v, val)
                pick = np.where(better, P[:, j], pick)
            m = inw & np.isfinite(val) & (val >= 1 + x)
            results.append(("outlier", lab, f"a book {x:.0%}+ over the other books' fair price",
                            judge(t, m, paid_at(pick, ded))))
        # no model: the market's move since TAB's open
        with np.errstate(divide="ignore", invalid="ignore"):
            mv = mc.mkt.values / open_share
            mfair = 1 / mc.mkt.values
        for nm, mm in (("shortened 30%+ since TAB's open", mv >= STEAM), ("eased 30%+ since TAB's open", mv <= 1 / STEAM)):
            m = inw & np.isfinite(mv) & mm & (mfair < BAND)
            results.append(("move", lab, f"{nm}, best price", judge(t, m, best_paid)))
        # no model: every runner by the best price's band
        for nm, lo, hi in PRICE_BANDS:
            bp = mc.best.values
            m = inw & np.isfinite(bp) & (bp >= lo) & (bp < hi)
            results.append(("band", lab, f"every runner, best price {nm}", judge(t, m, best_paid)))
        print(f"| {lab} | (rules priced) | {(time.monotonic() - t0) / 60:.0f} minutes in | |")

    order = {lab: i for i, (lab, _) in enumerate(MOMENTS)}
    families = [("model", "3. The models at the best price, and at one book's price"),
                ("outlier", "4. No model: a book's price over the other books'"),
                ("move", "5. No model: the market's move since TAB's open"),
                ("band", "6. No model: every runner by the best price (the books' price bias)")]
    for fam, title in families:
        rs = [x[1:] for x in results if x[0] == fam]
        rs.sort(key=lambda x: (x[1], order[x[0]]))
        print(f"\n## {title}\n\n{HEAD}")
        for lab, rule, j in rs:
            print(row(lab, rule, j))
            if found(j):
                keep.append((lab, rule, j))
    return keep


def field_no_walk(d: str) -> pd.DataFrame:
    """The field at TAB's first price without a saved walk: round 50's runners (results, BSP, GRV's tip and the weight
    change) from May 2023, TAB's first book from Betwatch, the dogs scratched after it, and the terms the corrected
    BSP needs."""
    import topaz_round33 as R33
    import topaz_round50 as R50
    import topaz_round57 as R57
    df, _, _, note = R50.base(d)
    print(note)
    df = df[df.date >= R50.BW_FROM].reset_index(drop=True)
    df["p_x"] = np.nan
    fr = R33.load(os.environ["BETWATCH_DIR"], times=(0,))
    x = R33.at_time(df, fr, 0)
    ok = pd.Series((x.price > 1).values).groupby(x.race_id.values).transform("all").values
    return R57.term_columns(x[ok].reset_index(drop=True))


def main(d, label):
    t0 = time.monotonic()
    bdir = os.environ.get("BETWATCH_DIR", "")
    print(f"# {label}: round 84, rules and models that beat the bookmakers once the minimum bet limit applies\n")
    if not bdir or not os.path.isdir(bdir):
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    import topaz_round58 as R58
    import topaz_round67 as R67
    has_ours = FIT_TAG.lower() != "none"
    if has_ours:
        import topaz_round62 as R62
        x, _, _, _ = R62.field(d, t0)
        if not R67.read_saved(x, FIT_TAG, FIT_COL):
            print(f"The saved fit corr_{FIT_TAG} (column {FIT_COL}) is not in the walk cache: nothing to test")
            return 1
    else:
        x = field_no_walk(d)
        print("No model of ours (ROUND84_FIT=none): the market's models and the rules only.\n")
    x["open_share"] = x.p_book / x.groupby("race_id").p_book.transform("sum")
    t = x[x.is_ran.astype(bool).values].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    t["p_ours"] = R67.model_chance(t, FIT_COL) if has_ours else np.nan
    t = t[in_period(t, SINCE, None)].reset_index(drop=True)
    bw = load_window(bdir)
    if bw.empty:
        print("No runners at meetings from 2pm in the Betwatch files: nothing to test")
        return 1
    n0 = len(t)
    t = t.assign(_dn=gbm_v0.norm_name(t.dog_name.fillna(""))).merge(
        bw.drop(columns=[c for c in bw if c in t and c not in ("date", "_dn")]), on=["date", "_dn"],
        how="left").drop(columns="_dn")
    assert len(t) == n0, "the window prices duplicated runners"
    books = books_in(t)
    inw = t[[c for c in t if c.startswith("ded@")]].notna().any(axis=1).values
    print(f"Runners that ran, February 2025 on: {n0:,}; at a meeting from 2pm with a moment after midday: "
          f"{int(inw.sum()):,} in {t.race_id[inw].nunique():,} races, to {t.date[inw].max():%d %b %Y}. Books: "
          f"{', '.join(books)}. A corrected BSP for {np.isfinite(t.q_bsp.values[inw].astype(float)).mean():.0%} of "
          f"them. Our model: corr_{FIT_TAG} column {FIT_COL}. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    keep = analyse(t, books, t0, has_ours)
    print("\n## 7. What counts as found (positive in both halves, two standard errors above zero in each), and worth "
          f"watching (positive in both, two standard errors in one)\n\n{HEAD}")
    for lab, rule, j in sorted(keep, key=lambda r: (r[2].get("mbl_ev", 0)), reverse=True):
        print(row(lab, rule, j))
    if not keep:
        print("| none | | | | | | | | | | | |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 84")
