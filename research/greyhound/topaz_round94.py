"""Round 94 (Test 119): everything known at the jump, fitted, and what round 93 left out (21 Dec 2026, founder: "did
you test everything").

Round 93 (Test 118) tried six families of hand rules, one condition at a time, on Victoria's win market. Before it,
Tests 7, 25, 29, 30, 34, 39, 40, 42, 45, 46, 47 and 48 tried angles, drift, the place market, blends and rule searches
at BSP with the older models, and found nothing after 8% commission but the rare under-round place book (Test 30,
parked). What no test had done is hand ONE fitted model everything known at the jump at once and let it find the rule
itself. If a mix of our price, TAB's first and last price, Betfair's traded range, its average matched price and its
money beats BSP by more than the commission, that model finds it; if it cannot, no hand rule built from the same
numbers is likely to be more than luck.

Every rule is stated here before the run.

  1. The fitted blend (a conditional logit, Benter's second stage): the chance is a race softmax of weighted logs.
     "At the jump" uses BSP, our price, TAB's first and last price, Betfair's average matched price and the highest
     and lowest price matched before the off. "Before the jump" leaves BSP out and uses the average matched price as
     the going price. Weights fitted on one half, scored and bet on the other, both ways round, so every bet is out of
     sample.
  2. The boosted version (LightGBM, the same softmax): starts from BSP (or the going price) and learns what is left
     from the price ratios, the money matched, the field size, the box, the distance, the track and the two ranks.
     Fitted on the first four fifths of one half, the number of rounds chosen on the last fifth (0 rounds, the price
     alone, is allowed), scored and bet on the other half.
  3. Bets from the fitted chances, at BSP: back when chance x (price - 1) x 0.92 - (1 - chance) is at least m, lay
     when (1 - chance) x 0.92 - chance x (price - 1) is at least m, for m = 0, 3%, 6%, 10%. "At the jump" decides on
     BSP itself; "before the jump" decides on the average matched price and is paid at BSP, as a bet sent at BSP is.
  4. Two conditions at once, by hand, at BSP: G the founder's lay (BSP at least 1.6x our price) with a TAB drift,
     with a Betfair drift into the off, and with both; H a price we like (BSP at least 1.2x ours) that TAB or Betfair
     has firmed; I our top pick against the BSP favourite; J the founder's lay and the 1.2x back by how much money
     the race matched (thin, middle, thick thirds).
  5. Laying off the open model's TAB bets at BSP: the profit locked in (8% commission on the lay's winnings) against
     letting the bet run, for every bet and for bets whose price has firmed or drifted by a set amount.

A back wins (price - 1) less 8% commission, or loses 1. A lay (the backer's stake is 1) wins 1 less 8%, or loses
(price - 1). A rule passes when it is positive after commission in BOTH halves on at least 200 bets a half; with this
many cells a pass needs a t well over 3. "Before the jump" is the most a live version could get: the files give the
average, highest and lowest matched price over the whole time before the off, not as they stood a minute out.

    ROUND94_FIT=r91_VIC  WALK_CACHE_USE / WALK_ISO_USE = the walk the fit was saved on
    python research/greyhound/topaz_round94.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

import os
import sys
import time

import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gbm_v0                     # noqa: E402
import topaz_round12 as R12       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round65 as R65       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round73 as R73       # noqa: E402
import topaz_round93 as R93       # noqa: E402
import topaz_v1 as V1             # noqa: E402

COMM = R93.COMM
MIN, MAX, WAP, VOL, BVOL = R93.MIN, R93.MAX, R93.WAP, R93.VOL, R93.BVOL
MARGINS = (0.0, 0.03, 0.06, 0.10)
ROUNDS = (0, 25, 50, 100, 150, 200, 300, 400)
UNIT_SHARE = 0.0187
PARAMS = dict(learning_rate=0.03, num_leaves=15, min_data_in_leaf=400, feature_fraction=0.8, bagging_fraction=0.8,
              bagging_freq=1, lambda_l2=20, verbose=-1, seed=1)


def groups_of(race: np.ndarray):
    """(starts, counts) of race, which must be sorted so each race's rows are together."""
    change = np.r_[True, race[1:] != race[:-1]]
    starts = np.flatnonzero(change)
    return starts, np.diff(np.r_[starts, len(race)])


def softmax(s: np.ndarray, starts: np.ndarray, counts: np.ndarray) -> np.ndarray:
    e = np.exp(s - np.repeat(np.maximum.reduceat(s, starts), counts))
    return e / np.repeat(np.add.reduceat(e, starts), counts)


def clogit_fit(L: np.ndarray, race: np.ndarray, won: np.ndarray) -> np.ndarray:
    """Weights of a conditional logit over the columns of L (log chances), rows sorted by race, one winner a race."""
    starts, counts = groups_of(race)
    n, w1 = len(starts), won == 1
    top = L[w1].sum(0)

    def f(w):
        p = softmax(L @ w, starts, counts)
        nll = -np.log(np.clip(p[w1], 1e-300, None)).sum() / n + 1e-4 * (w ** 2).sum()
        return nll, -(top - (p[:, None] * L).sum(0)) / n + 2e-4 * w

    w0 = np.zeros(L.shape[1])
    w0[0] = 1.0
    return minimize(f, w0, jac=True, method="L-BFGS-B").x


def gbm_fit(F: pd.DataFrame, init: np.ndarray, race: np.ndarray, won: np.ndarray, dates: np.ndarray, cat: list):
    """(booster, rounds): fitted on the first four fifths of the races by date, rounds chosen on the last fifth. The
    rows are sorted by race. 0 rounds is the starting price alone."""
    starts, counts = groups_of(race)
    rdate = dates[starts]
    cut = np.sort(rdate)[int(0.8 * len(rdate))]
    early = np.repeat(rdate < cut, counts)
    sa, ca = groups_of(race[early])
    ds = lgb.Dataset(F[early], won[early], init_score=init[early], categorical_feature=cat, free_raw_data=False)
    bst = lgb.train(dict(PARAMS, objective=V1.softmax_obj(ca)), ds, num_boost_round=max(ROUNDS))
    sv, cv = groups_of(race[~early])
    best, best_ll = 0, np.inf
    for k in ROUNDS:
        s = init[~early] + (bst.predict(F[~early], raw_score=True, num_iteration=k) if k else 0.0)
        v = V1.ll(softmax(s, sv, cv), won[~early])
        if v < best_ll - 1e-6:
            best, best_ll = k, v
    return bst, best


def lay_off(u, paid, B, won, q, m):
    """The bets in m, run and laid off at BSP: (n, run realised, run says, run luck, off realised = says)."""
    run = u[m] * np.where(won[m] == 1, paid[m] - 1, -1.0)
    says = u[m] * (paid[m] * q[m] - 1)
    luck = u[m] ** 2 * paid[m] ** 2 * q[m] * (1 - q[m])
    off = u[m] * (paid[m] * (1 - COMM) / (B[m] - COMM) - 1)
    return int(m.sum()), run.sum(), says.sum(), luck.sum(), off.sum()


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    tag = os.environ.get("ROUND94_FIT", "r91_VIC").strip()
    print(f"# {label}: round 94, everything known at the jump, fitted (fit {tag}, {COMM:.0%} commission)\n")
    bdir = os.environ.get("BETWATCH_DIR", "")
    if not bdir:
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    x, R, XR, q_lab, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, tag, "c_v"):
        print(f"corr_{tag} is not in the walk cache: nothing to test")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    t["pm"] = R67.model_chance(t, "c_v")
    t = t.drop(columns=[c for c in R93.EXTRA + ["_dn"] if c in t])
    n0 = len(t)
    R12.EXTRA[:] = R93.EXTRA
    t, have = R12.add_betfair_extra(t)
    assert len(t) == n0, "Betfair's file duplicated runners"
    for c in R93.EXTRA:
        if c not in t:
            t[c] = np.nan
    t["_dn"] = gbm_v0.norm_name(t.dog_name.fillna(""))
    t["_date"] = pd.to_datetime(t.date.values)
    bw = R65.tab_and_books(bdir)
    if len(bw):
        t = t.merge(bw[["date", "_dn", "tab_last"]].rename(columns={"date": "_date"}), on=["_date", "_dn"], how="left")
    else:
        t["tab_last"] = np.nan
    assert len(t) == n0, "Betwatch duplicated runners"
    t = t.sort_values(["race_id"], kind="stable").reset_index(drop=True)

    since = R63.R36.in_period(t, R63.SINCE, None)
    halves = [R63.R36.in_period(t, lo, hi) for _, lo, hi in R63.HALVES]
    hname = [h[0] for h in R63.HALVES]
    won = t.won.values.astype(float)
    race = t.race_id.values
    dates = t._date.values.astype("datetime64[ns]")
    q, q_raw = t.q_bsp.values.astype(float), t.p_bsp.values.astype(float)
    pm = t.pm.values.astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        ours = np.where(pm > 0, 1 / pm, np.nan)
    B = t.WIN_BSP.where(t.WIN_BSP > 1).values.astype(float)
    hi, lo = t[MAX].where(t[MAX] > 1).values.astype(float), t[MIN].where(t[MIN] > 1).values.astype(float)
    wap = t[WAP].where(t[WAP] > 1).values.astype(float)
    t0p = t.price.where(t.price > 1).values.astype(float)
    t1p = t.tab_last.where(t.tab_last > 1).values.astype(float)
    vol, bvol = t[VOL].values.astype(float), t[BVOL].values.astype(float)
    base = since & np.isfinite(q) & np.isfinite(q_raw) & np.isfinite(ours) & np.isfinite(B)
    g = pd.Series(race)
    one = pd.Series(won).groupby(race).transform("sum").values == 1
    print(f"Runners that ran at TAB's first price from {R63.SINCE}: {int(since.sum()):,}; with BSP, the corrected BSP and "
          f"our price: {int(base.sum()):,} in {t.race_id[base].nunique():,} races. Betfair columns read: "
          f"{', '.join(have)}. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")

    # --- the columns each fitted model reads -------------------------------------------------------------------
    with np.errstate(divide="ignore", invalid="ignore"):
        logs = {"BSP": -np.log(B), "our price": -np.log(ours), "TAB's first price": -np.log(t0p),
                "TAB's last price": -np.log(t1p), "average matched price": -np.log(wap),
                "highest matched price": -np.log(hi), "lowest matched price": -np.log(lo)}
        rvol = pd.Series(np.nan_to_num(vol)).groupby(race).transform("sum").values
        rbvol = pd.Series(np.nan_to_num(bvol)).groupby(race).transform("sum").values
        common = {"TAB's last over its first": np.log(t1p / t0p), "highest over lowest matched": np.log(hi / lo),
                  "money matched before the off": np.log1p(vol), "the race's money before the off": np.log1p(rvol),
                  "share of the race's money": vol / np.where(rvol > 0, rvol, np.nan),
                  "field size": g.groupby(race).transform("size").values.astype(float),
                  "rank by our price": pd.Series(ours).groupby(race).rank(method="min").values}
        for c, nm in (("box", "box"), ("distance", "distance")):
            if c in t:
                common[nm] = pd.to_numeric(t[c], errors="coerce").values.astype(float)
        if "track" in t:
            common["track"] = pd.Categorical(t.track.astype(str)).codes.astype(float)
        feats = {
            "at the jump": dict(common, **{
                "BSP": np.log(B), "BSP over our price": np.log(B / ours), "BSP over TAB's first": np.log(B / t0p),
                "BSP over TAB's last": np.log(B / t1p), "BSP over the average matched": np.log(B / wap),
                "highest matched over BSP": np.log(hi / B), "BSP over lowest matched": np.log(B / lo),
                "money matched at BSP": np.log1p(bvol), "the race's money at BSP": np.log1p(rbvol),
                "rank by BSP": pd.Series(B).groupby(race).rank(method="min").values}),
            "before the jump": dict(common, **{
                "average matched price": np.log(wap), "average matched over our price": np.log(wap / ours),
                "average matched over TAB's first": np.log(wap / t0p),
                "average matched over TAB's last": np.log(wap / t1p),
                "highest over average matched": np.log(hi / wap), "average over lowest matched": np.log(wap / lo),
                "rank by the average matched price": pd.Series(wap).groupby(race).rank(method="min").values}),
        }
    cols = {"at the jump": ["BSP", "our price", "TAB's first price", "TAB's last price", "average matched price",
                            "highest matched price", "lowest matched price"],
            "before the jump": ["average matched price", "our price", "TAB's first price", "TAB's last price",
                                "highest matched price", "lowest matched price"]}
    decide = {"at the jump": B, "before the jump": wap}
    start = {"at the jump": np.log(np.clip(q_raw, 1e-12, None)), "before the jump": -np.log(wap)}

    fitted = {}
    print("## 1 and 2. The fitted models, each fitted on one half and scored on the other\n")
    for when in ("at the jump", "before the jump"):
        L = np.column_stack([logs[c] for c in cols[when]])
        okr = base & one & np.isfinite(L).all(1) & np.isfinite(start[when])
        full = okr & (pd.Series(okr).groupby(race).transform("all").values)
        F = pd.DataFrame({k: v for k, v in feats[when].items()})
        cat = ["track"] if "track" in F else []
        if cat:
            F["track"] = F.track.astype(int)
        p_cl, p_gb = np.full(len(t), np.nan), np.full(len(t), np.nan)
        print(f"### {when.capitalize()}: races with every column on every runner {t.race_id[full].nunique():,} "
              f"({int(full.sum()):,} runners)\n")
        for (a, b) in ((0, 1), (1, 0)):
            fa, fb = full & halves[a], full & halves[b]
            if fa.sum() < 5000 or fb.sum() < 5000:
                print(f"Too few runners to fit on {hname[a]} and score on {hname[b]}: skipped\n")
                continue
            w = clogit_fit(L[fa], race[fa], won[fa])
            sb, cb = groups_of(race[fb])
            p_cl[fb] = softmax(L[fb] @ w, sb, cb)
            bst, k = gbm_fit(F[fa].reset_index(drop=True), start[when][fa], race[fa], won[fa], dates[fa], cat)
            s = start[when][fb] + (bst.predict(F[fb], raw_score=True, num_iteration=k) if k else 0.0)
            p_gb[fb] = softmax(s, sb, cb)
            p_start = softmax(start[when][fb], sb, cb)
            wb = won[fb]
            print(f"Fitted on {hname[a]}, scored on {hname[b]} ({int(wb.sum()):,} races): winner log loss BSP "
                  f"{V1.ll(softmax(np.log(np.clip(q_raw[fb], 1e-12, None)), sb, cb), wb):.4f}, corrected BSP "
                  f"{V1.ll(softmax(np.log(np.clip(q[fb], 1e-12, None)), sb, cb), wb):.4f}"
                  + (f", the average matched price {V1.ll(p_start, wb):.4f}" if when == "before the jump" else "")
                  + f", the fitted blend {V1.ll(p_cl[fb], wb):.4f}, the boosted model {V1.ll(p_gb[fb], wb):.4f} "
                  f"({k} rounds chosen).")
            print("  Blend weights: " + ", ".join(f"{c} {v:+.3f}" for c, v in zip(cols[when], w)) + ".")
            if k:
                gain = pd.Series(bst.feature_importance("gain", iteration=k), index=F.columns)
                gain = (gain / gain.sum()).sort_values(ascending=False).head(8)
                print("  The boosted model's inputs by share of gain: "
                      + ", ".join(f"{c} {v:.0%}" for c, v in gain.items()) + ".")
        fitted[(when, "blend")], fitted[(when, "boosted")] = p_cl, p_gb
        print()

    print(f"## 3. Bets from the fitted chances, paid at BSP, every bet out of sample\n\n{R93.HEAD}")
    with np.errstate(invalid="ignore"):
        for (when, kind), ph in fitted.items():
            P = decide[when]
            ok = np.isfinite(ph) & np.isfinite(P) & np.isfinite(B)
            ev_b = ph * (P - 1) * (1 - COMM) - (1 - ph)
            ev_l = (1 - ph) * (1 - COMM) - ph * (P - 1)
            for m in MARGINS:
                R93.banded(f"{kind} {when}, back at {m:.0%} or more", ok & (ev_b >= m), B, B, won, q, halves,
                           sides=("back",))
                R93.banded(f"{kind} {when}, lay at {m:.0%} or more", ok & (ev_l >= m), B, B, won, q, halves,
                           sides=("lay",))

    print(f"\n## 4. Two conditions at once, at BSP\n\n{R93.HEAD}")
    with np.errstate(invalid="ignore"):
        drift_us = base & (B >= 1.6 * ours)
        R93.banded("G. BSP at least 1.6x our price and TAB's last at least 1.2x its first", drift_us & (t1p >= 1.2 * t0p),
                   B, B, won, q, halves)
        R93.banded("G. BSP at least 1.6x our price and BSP at least 1.2x the average matched", drift_us & (B >= 1.2 * wap),
                   B, B, won, q, halves)
        R93.banded("G. BSP at least 1.6x our price, TAB's last 1.2x its first and BSP 1.2x the average matched",
                   drift_us & (t1p >= 1.2 * t0p) & (B >= 1.2 * wap), B, B, won, q, halves)
        like = base & (B >= 1.2 * ours)
        R93.banded("H. BSP at least 1.2x our price and TAB's last at most its first / 1.2", like & (t1p <= t0p / 1.2),
                   B, B, won, q, halves)
        R93.banded("H. BSP at least 1.2x our price and BSP at most the average matched / 1.1", like & (B <= wap / 1.1),
                   B, B, won, q, halves)
        r_us = pd.Series(np.where(base, ours, np.nan)).groupby(race).rank(method="min").values
        r_bsp = pd.Series(np.where(base, B, np.nan)).groupby(race).rank(method="min").values
        R93.banded("I. our top pick, not the BSP favourite", base & (r_us == 1) & (r_bsp > 1), B, B, won, q, halves)
        R93.banded("I. the BSP favourite, our third pick or worse", base & (r_bsp == 1) & (r_us >= 3), B, B, won, q,
                   halves)
        R93.banded("I. the BSP favourite and our top pick", base & (r_bsp == 1) & (r_us == 1), B, B, won, q, halves)
        rv = np.where(base, rvol, np.nan)
        per_race = pd.Series(rv).groupby(race).first().dropna()
        if len(per_race) > 30:
            c1, c2 = per_race.quantile([1 / 3, 2 / 3]).values
            for nm, mm in (("thin third", rv < c1), ("middle third", (rv >= c1) & (rv < c2)), ("thick third", rv >= c2)):
                R93.banded(f"J. BSP at least 1.6x our price, the race's money in the {nm}", drift_us & mm, B, B, won, q,
                           halves, sides=("lay",))
                R93.banded(f"J. BSP at least 1.2x our price, the race's money in the {nm}", like & mm, B, B, won, q,
                           halves, sides=("back",))

    print("\n## 5. The open model's TAB bets laid off at BSP\n")
    paid = R68.paid_price(t)
    u = R73.raw_kelly(pm, paid) / UNIT_SHARE
    bets = since & R68.margin_bets(t, pm, 0.02) & (u > 0) & np.isfinite(B) & np.isfinite(q) & (B > 1 + COMM)
    print("| which bets are laid off | bets | laid off | all run: realised units / corrected BSP says / luck SD | "
          "with the lay-off: realised / says / luck SD | says, 1st / 2nd half |\n|---|---|---|---|---|---|")
    with np.errstate(invalid="ignore"):
        ratio = paid / B
        which = [("none", np.zeros(len(t), bool)), ("all of them", np.ones(len(t), bool))]
        which += [(f"price paid at least {k:g}x BSP (firmed)", ratio >= k) for k in (1.1, 1.2, 1.3, 1.5)]
        which += [(f"BSP at least {k:g}x the price paid (drifted)", ratio <= 1 / k) for k in (1.1, 1.3)]
        n_all, run_all, says_all, luck_all, _ = lay_off(u, paid, B, won, q, bets)
        for nm, w in which:
            n_off, _, _, _, off = lay_off(u, paid, B, won, q, bets & w)
            n_run, run, says, luck, _ = lay_off(u, paid, B, won, q, bets & ~w)
            hs = []
            for h in halves:
                _, _, s1, _, o1 = lay_off(u, paid, B, won, q, bets & h & ~w)
                _, _, _, _, o2 = lay_off(u, paid, B, won, q, bets & h & w)
                hs.append(f"{s1 + o2:+.1f}")
            print(f"| {nm} | {n_all:,} | {n_off:,} | {run_all:+.1f} / {says_all:+.1f} / {np.sqrt(luck_all):.1f} | "
                  f"{run + off:+.1f} / {says + off:+.1f} / {np.sqrt(luck):.1f} | {' / '.join(hs)} |")
    print("\nA laid-off bet has no luck left in it: its profit is the same whether the dog wins or loses.")

    print(f"\n## 6. What passed\n\n{R93.TRIED[0]} cells tried. Positive after commission in both halves, on at least "
          f"{R93.MIN_BETS} bets a half: {len(R93.PASSED)}.\n")
    if R93.PASSED:
        print("| rule | side | bets | return per unit, mean of the halves | t |\n|---|---|---|---|---|")
        for name, side, n, roi, tv in sorted(R93.PASSED, key=lambda v: -v[4] if np.isfinite(v[4]) else 0):
            print(f"| {name} | {side} | {n:,} | {roi:+.1%} | {tv:+.1f} |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 94"))
