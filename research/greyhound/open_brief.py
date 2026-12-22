"""The open brief (22 Dec 2026): beat the open model on races it has never seen, by any method.

Every try is walked forward the same way: from November 2024, refitted every two months, each refit shown only the
races before it, and the races it prices with their results, BSP and later scratchings blanked. A try returns a chance
for each runner of each race and nothing else; the bets, the stakes and the scoring are this file's, the same for
every try and for the open model:

  - the live rule: our chance 2 points over what TAB's first price after its deduction needs, our fair price under $15,
    a quarter of Kelly capped at 5% of the bank, in units of 1.87% of the bank (round 91's)
  - the two numbers a try is judged on: the winners' log loss, and the corrected-BSP units of its bets. Beside them the
    distance to BSP, which moves less by luck, and each try's difference from the open model with a standard error
    (races for the distance and log loss, days for the units)

THE LOCK. Races from HOLDOUT (1 September 2026) on are in a separate vault that the search never restores, and load()
stops if it finds one. The search is read on February 2025 to August 2026. One method, written down in
open_brief_final.json before it is run, is scored on the vault, once (mode final): the workflow stops if
open_brief_opened.json is already in the repository.

The final method PASSES if on the vault its log loss is lower than the open model's AND it makes more corrected-BSP units
at the open model's own number of bets and total staked (matched()). The units' lead over its standard error says how
sure that is; under two, it is a lead, not proof. Passing puts it on paper beside the open model, not live.
CHANGED on 22 Dec 2026, before the vault was opened: the rule first written compared units by the live rule, which
favours whichever model claims the bigger edges (a quarter of Kelly stakes the edge claimed). On the search months the
blends make FEWER units by the live rule and more at the same bets and money, so the change matters and was made after
seeing the search months, not the vault. The live rule's units are printed beside it. Two things the vault cannot give: the open model's own
settings were chosen on months that include September to mid November, so the comparison leans the open model's way; and
Betfair publishes December's BSP in January, so December is judged on log loss alone.

    python research/greyhound/open_brief.py try METHOD[,METHOD]     (OPEN_BRIEF_DIR; open_brief_methods.py)
    python research/greyhound/open_brief.py mix NAME=TRY+TRY ...    (averages of saved tries, in the log)
    python research/greyhound/open_brief.py final                   (the method in open_brief_final.json, on the vault)

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
HOLDOUT = "2026-09-01"
SCORE_FROM = "2025-02-01"
WALK_FROM = "2024-11"
EVERY = 2                                     # months between refits, the open model's own
HALF = "2026-02-01"
MARGIN, FAIR_MAX, KELLY, CAP, UNIT = 0.02, 15.0, 0.25, 0.05, 0.0187       # the live rule, round 91's
RESULTS = ["won", "q", "full", "n_later"]     # blanked on the rows a method prices
OUT = Path(os.environ.get("OPEN_BRIEF_DIR", "greyhound/cache/open_brief"))
PREDS = Path(os.environ.get("OPEN_BRIEF_PREDS", "greyhound/cache/open_brief_preds"))


@dataclass
class Brief:
    """t: runners at TAB's first price, races together; runs: every run ours is built from; meta: the inputs."""
    t: pd.DataFrame
    runs: pd.DataFrame | None
    meta: dict
    final: bool = False
    start: np.ndarray = field(default=None)

    def __post_init__(self):
        r = self.t.race_id.values
        self.start = np.flatnonzero(np.r_[True, r[1:] != r[:-1]])
        if len(self.start) != self.t.race_id.nunique():
            raise ValueError("a race's rows are not together")


def load(d: Path, runs: bool = False, final: bool = False) -> Brief:
    """The search table; with final, the vault's rows after it. Without final, a row from HOLDOUT on stops the run."""
    d = Path(d)
    parts = [d] + ([d.parent / "vault"] if final else [])
    t = pd.concat([pd.read_pickle(p / "races.pkl.gz") for p in parts], ignore_index=True)
    h = pd.concat([pd.read_pickle(p / "runs.pkl.gz") for p in parts], ignore_index=True) if runs else None
    for x in (t, h):
        if x is not None and not final and (x.date >= np.datetime64(HOLDOUT)).any():
            raise RuntimeError(f"the search table holds races from {HOLDOUT} on: stopped")
    # races together, in date order
    t = t.sort_values(["date", "race_id"], kind="mergesort").reset_index(drop=True)
    return Brief(t, h, json.loads((d / "meta.json").read_text()), final)


# ---- races as groups ------------------------------------------------------------------------------------------------

def softmax(score: np.ndarray, race: np.ndarray) -> np.ndarray:
    s = pd.Series(np.asarray(score, float))
    e = np.exp(s - s.groupby(race).transform("max").values)
    return (e / e.groupby(race).transform("sum").values).values


def share(p: np.ndarray, race: np.ndarray) -> np.ndarray:
    s = pd.Series(np.asarray(p, float))
    return (s / s.groupby(race).transform("sum").values).values


# ---- the walk -------------------------------------------------------------------------------------------------------

def refits(t: pd.DataFrame, frm: str = WALK_FROM, every: int = EVERY) -> list:
    """(first month priced, rows before it, rows it prices) for each refit."""
    d = t.date.values
    months = pd.period_range(frm, pd.Timestamp(d.max()).to_period("M"), freq="M")[::every]
    out = []
    for M in months:
        lo, hi = M.start_time.to_datetime64(), (M + every).start_time.to_datetime64()
        tr, pr = d < lo, (d >= lo) & (d < hi)
        if pr.any():
            out.append((M, tr, pr))
    return out


def walk(method, b: Brief, say=print, minutes: float = 330.0, frm: str | None = None) -> np.ndarray:
    """The method's chances over every race from WALK_FROM on (with frm, only the refits from that date on). method(train, price, b, month) -> scores or chances for
    `price`'s rows, any positive scale: they are made to sum to one over each race's runners here."""
    t0 = time.monotonic()
    p = np.full(len(b.t), np.nan)
    for M, tr, pr in refits(b.t):
        if frm and M.start_time < pd.Timestamp(frm):
            continue
        if (time.monotonic() - t0) / 60 > minutes:
            say(f"- {M}: stopped by the time limit, nothing priced from here")
            break
        price = b.t[pr].copy()
        for c in RESULTS:
            price[c] = np.nan
        known = (b.runs[b.runs.date < np.datetime64(M.start_time)] if b.runs is not None else None)
        got = np.asarray(method(b.t[tr], price, Brief_view(b, known), M), float)
        if got.shape != (int(pr.sum()),) or not np.isfinite(got).all() or (got <= 0).any():
            raise ValueError(f"{M}: the method did not price every runner")
        p[pr] = share(got, b.t.race_id.values[pr])
        say(f"- {M}: fit on {b.t.race_id[tr].nunique():,} races, priced {b.t.race_id[pr].nunique():,}, "
            f"{(time.monotonic() - t0) / 60:.0f} min in")
    return p


@dataclass
class Brief_view:
    """What a method may read beyond its rows: the runs before the refit month, with their results, and the inputs."""
    b: Brief
    runs: pd.DataFrame | None

    @property
    def inputs(self) -> list:
        return self.b.meta["inputs"]

    @property
    def cats(self) -> list:
        return self.b.meta["cats"]

    @property
    def all_runs(self) -> pd.DataFrame:
        """Every run up to the rows being priced, for a dog's EARLIER days only: open_brief_methods.sequences asserts
        that no run it reads is on or after the day it is read for."""
        return self.b.runs


# ---- the score ------------------------------------------------------------------------------------------------------

def bets(t: pd.DataFrame, p: np.ndarray) -> tuple:
    """(the live rule's bets, the price paid after TAB's deduction, the stake in units)."""
    price = t.price.values.astype(float)
    paid = 1 + (price - 1) * (1 - t.ded.fillna(0).values.astype(float))
    with np.errstate(divide="ignore", invalid="ignore"):
        k = KELLY * (paid * p - 1) / (paid - 1)
        m = np.isfinite(p) & (price > 1) & (p - 1 / paid >= MARGIN - 1e-12) & (1 / p < FAIR_MAX)
    u = np.where(np.isfinite(k), np.clip(k, 0, CAP), 0.0) / UNIT
    return m & (u > 0), paid, u


def per_race(t: pd.DataFrame, p: np.ndarray, m: np.ndarray) -> pd.DataFrame:
    """Each race's distance to BSP (thousandths) and winner's log loss over the rows in m."""
    q, pp = t.q.values[m].astype(float), np.clip(p[m], 1e-12, None)
    d = np.where(q > 0, q * (np.log(np.clip(q, 1e-12, None)) - np.log(pp)), 0.0) * 1000
    w = np.where(t.won.values[m] == 1, -np.log(pp), 0.0)
    return pd.DataFrame({"d": d, "w": w}).groupby(t.race_id.values[m]).sum()


def day_units(t: pd.DataFrame, p: np.ndarray, m: np.ndarray) -> tuple:
    """(corrected-BSP units by day, realised units by day, bets, units staked) for the live rule's bets in m with a
    BSP."""
    b, paid, u = bets(t, p)
    y = b & m & t.full.values.astype(bool)
    q, won = t.q.values.astype(float), t.won.values
    v = np.where(y, u * (paid * q - 1), 0.0)
    r = np.where(y, u * np.where(won == 1, paid - 1, -1.0), 0.0)
    g = pd.DataFrame({"v": v, "r": r})[m].groupby(t.date.values[m]).sum()
    return g.v, g.r, int(y.sum()), float(u[y].sum())


def matched(t: pd.DataFrame, p: np.ndarray, base: np.ndarray, m: np.ndarray) -> dict:
    """The model's bets at the open model's own number and money (22 Dec 2026). A quarter of Kelly stakes the edge a
    model CLAIMS, so of two models as good as each other the surer one bets more dogs for more money and makes more
    units: the first networks forecast as well as the open model and bet a quarter as often. Here each takes its best
    bets by the same margin until it has as many as the open model, fair price under $15, staked by its own Kelly
    scaled to the same total under the same cap. Also what each says its bets are worth, against what BSP says."""
    b0, paid, u0 = bets(t, base)
    y = m & t.full.values.astype(bool)
    n0, s0 = int((b0 & y).sum()), float(u0[b0 & y].sum())
    with np.errstate(divide="ignore", invalid="ignore"):
        edge = p - 1 / paid
        k = (paid * p - 1) / (paid - 1)
        can = np.flatnonzero(y & np.isfinite(edge) & (edge > 0) & (1 / p < FAIR_MAX) & (t.price.values > 1))
    if not n0 or not len(can):
        return {}
    take = can[np.argsort(-edge[can], kind="stable")[:n0]]
    u = np.zeros(len(t))
    raw, scale = k[take], 1.0
    for _ in range(60):                                       # the cap holds some stakes back, so the rest are raised
        u[take] = np.minimum(raw * scale, CAP / UNIT)
        if abs(u[take].sum() - s0) < 1e-6 * s0:
            break
        scale *= s0 / max(u[take].sum(), 1e-12)
    q, won = t.q.values.astype(float), t.won.values
    day = t.date.values

    def by_day(uu, mm):
        return pd.Series(np.where(mm, uu * (paid * q - 1), 0.0)[m]).groupby(day[m]).sum()
    mine = np.zeros(len(t), bool)
    mine[take] = True
    d = by_day(u, mine) - by_day(u0, b0 & y)
    got = float((u * (paid * q - 1))[mine].sum())
    said = float((u * (paid * p - 1))[mine].sum())
    real = float((u * np.where(won == 1, paid - 1, -1.0))[mine].sum())
    return dict(n=len(take), staked=float(u.sum()), units=got, gain=float(d.sum()), se=float(d.std() * np.sqrt(len(d))),
                per=got / u.sum(), said=said / u.sum(), real=real, margin=float(edge[take].min()))


def score(t: pd.DataFrame, p: np.ndarray, base: np.ndarray, lo: str, hi: str | None) -> dict:
    """One model against the open model (base) on the races of [lo, hi) both price."""
    d = t.date.values
    m = (d >= np.datetime64(lo)) & ((d < np.datetime64(hi)) if hi else True)
    both = pd.Series(np.isfinite(p) & np.isfinite(base)).groupby(t.race_id.values).transform("all").values
    m = m & both
    clean = m & t.full.values.astype(bool) & (t.n_later.fillna(0).values == 0)
    out = dict(races=int(pd.Series(t.race_id.values[m]).nunique()))
    # log loss on every race (it needs no BSP); the distance on races with a BSP on every runner, none scratched late
    a, z = per_race(t, p, m).w, per_race(t, base, m).w
    out.update(ll=a.mean(), ll_gain=(z - a).mean(), ll_se=(z - a).std() / np.sqrt(len(a)))
    if clean.any():
        tab = per_race(t, t.tab.values.astype(float), clean).d
        a, z = per_race(t, p, clean).d, per_race(t, base, clean).d
        out.update(dist=a.mean(), closed=1 - a.mean() / tab.mean(), d_gain=(z - a).mean(),
                   d_se=(z - a).std() / np.sqrt(len(a)))
    v, r, n, staked = day_units(t, p, m)
    v0, r0, _, _ = day_units(t, base, m)
    diff = v - v0
    out["same"] = matched(t, p, base, m)
    out.update(bets=n, staked=staked, units=v.sum(), real=r.sum(), per=v.sum() / staked if staked else np.nan,
               u_gain=diff.sum(), u_se=float(diff.std() * np.sqrt(len(diff))) if len(diff) > 1 else np.nan,
               r_gain=(r - r0).sum())
    return out


def report(models: dict, b: Brief, periods: list | None = None) -> dict:
    """Every model's line for each period, beside its difference from the open model. Returns the first period's."""
    base = b.t.p_open.values.astype(float)
    periods = periods or [("the search months", SCORE_FROM, HOLDOUT), ("Feb 2025 to Jan 2026", SCORE_FROM, HALF),
                          ("Feb to Aug 2026", HALF, HOLDOUT)]
    first = {}
    print("| period | model | races | log loss | better than the open model (SE) | of TAB's distance to BSP closed | "
          "distance better by (SE) | bets | corrected BSP per unit | corrected BSP units | units more than the open "
          "model (SE) | realised units |\n|" + "---|" * 12)
    for pname, lo, hi in periods:
        for name, p in models.items():
            s = score(b.t, np.asarray(p, float), base, lo, hi)
            if pname == periods[0][0]:
                first[name] = s
            same = name == "the open model"
            print(f"| {pname} | {name} | {s['races']:,} | {s['ll']:.4f} | "
                  + ("" if same else f"{s['ll_gain']:+.4f} ({s['ll_se']:.4f})") + " | "
                  + (f"{s['closed']:+.1%}" if "closed" in s else "no BSP") + " | "
                  + ("" if same or "d_gain" not in s else f"{s['d_gain']:+.2f} ({s['d_se']:.2f})")
                  + f" | {s['bets']:,} | {s['per']:+.1%} | {s['units']:+,.1f} | "
                  + ("" if same else f"{s['u_gain']:+,.1f} ({s['u_se']:.1f})") + f" | {s['real']:+,.1f} |")
    print()
    print("The same number of bets and the same money as the open model:\n\n| period | model | bets | smallest edge taken | "
          "units staked | it says a unit is worth | corrected BSP per unit | corrected BSP units | more than the open model "
          "(SE) | realised units |\n|" + "---|" * 10)
    for pname, lo, hi in periods:
        for name, p in models.items():
            s = score(b.t, np.asarray(p, float), base, lo, hi)["same"]
            if not s:
                continue
            print(f"| {pname} | {name} | {s['n']:,} | {s['margin'] * 100:.1f} points | {s['staked']:,.0f} | {s['said']:+.1%} | "
                  f"{s['per']:+.1%} | {s['units']:+,.1f} | "
                  + ("" if name == "the open model" else f"{s['gain']:+,.1f} ({s['se']:.1f})") + f" | {s['real']:+,.1f} |")
    print()
    states = sorted(set(b.t.state)) if "state" in b.t else []
    if len(states) > 1:
        by_state(models, b, states, *periods[0][1:])
    return first


def verdict(s: dict) -> str:
    """The vault's one line. s: the final method's score. Passes on a lower log loss and more units at the same bets
    and money; with no bet to compare it cannot pass."""
    k = s.get("same") or {}
    ok = bool(k) and s["ll_gain"] > 0 and k["gain"] > 0
    lead = f"{k['gain']:+.1f} ({k['gain'] / k['se'] if k['se'] else float('nan'):+.1f} standard errors)" if k else "no bets"
    return (f"{'PASSED' if ok else 'NOT PASSED'}: log loss better by {s['ll_gain']:+.4f} "
            f"({s['ll_gain'] / s['ll_se'] if s['ll_se'] else float('nan'):+.1f} standard errors); corrected BSP units at the "
            f"same bets and money {lead}; by the live rule {s['u_gain']:+.1f}")


def by_state(models: dict, b: Brief, states: list, lo: str = SCORE_FROM, hi: str | None = HOLDOUT) -> None:
    """The first period split by state: how close, and the bets at the open model's own number and money in that state."""
    base = b.t.p_open.values.astype(float)
    print(f"By state, {lo} to {hi or 'the end'}, each at the open model's own number of bets and money there:\n\n| state | model | "
          "races | log loss better by (SE) | of TAB's distance closed | bets | corrected BSP per unit | corrected BSP units | "
          "more than the open model (SE) | realised units |\n|" + "---|" * 10)
    for st in states:
        m = (b.t.state == st).values
        t = b.t[m].reset_index(drop=True)
        for name, p in models.items():
            s = score(t, np.asarray(p, float)[m], base[m], lo, hi)
            k, same = s["same"], name == "the open model"
            if not k:
                continue
            print(f"| {st} | {name} | {s['races']:,} | " + ("" if same else f"{s['ll_gain']:+.4f} ({s['ll_se']:.4f})")
                  + " | " + (f"{s['closed']:+.1%}" if "closed" in s else "no BSP") + f" | {k['n']:,} | {k['per']:+.1%} | "
                  f"{k['units']:+,.1f} | " + ("" if same else f"{k['gain']:+,.1f} ({k['se']:.1f})") + f" | {k['real']:+,.1f} |")
    print()


# ---- the runs of the program ----------------------------------------------------------------------------------------

def save(name: str, b: Brief, p: np.ndarray) -> None:
    PREDS.mkdir(parents=True, exist_ok=True)
    k = b.t[["race_id", "dog"]].assign(p=np.asarray(p, "float32"))
    k[k.p.notna()].to_pickle(PREDS / f"{name}.pkl.gz", compression="gzip")


def read(name: str, b: Brief) -> np.ndarray:
    if name == "open":
        return b.t.p_open.values.astype(float)
    if name == "tab":                                     # TAB's first book as it is
        return b.t.tab.values.astype(float)
    if name == "ours":                                    # our own model with no bookmaker's price
        return share(np.exp(b.t.x_lp_ours.values.astype(float)), b.t.race_id.values)
    k = pd.read_pickle(PREDS / f"{name}.pkl.gz")
    return b.t[["race_id", "dog"]].merge(k, on=["race_id", "dog"], how="left").p.values.astype(float)


def mix(ps: list, race: np.ndarray, w: list | None = None) -> np.ndarray:
    """The tries averaged in the log, made to sum to one over the race."""
    w = w or [1.0 / len(ps)] * len(ps)
    return softmax(sum(a * np.log(np.clip(p, 1e-12, None)) for a, p in zip(w, ps)), race)


def learnt(ps: list, t: pd.DataFrame, history: int = 2) -> tuple:
    """The tries and TAB's first book combined in the log at weights learnt on the walk's EARLIER months, refitted every
    two months: the weights that bring the combination closest to BSP on the races before. Weights that add to more
    than one stretch it away from TAB, which a plain average, unsurer than its parts, cannot. NaN until `history`
    refit periods of the tries exist. (chances, the last weights)."""
    from scipy.optimize import minimize
    race, d = t.race_id.values, t.date.values
    L = np.column_stack([np.log(np.clip(t.tab.values.astype(float), 1e-12, None))]
                        + [np.log(np.clip(p, 1e-12, None)) for p in ps])
    ok = np.isfinite(L).all(axis=1)
    use = pd.Series(ok & t.full.values.astype(bool)).groupby(race).transform("all").values
    q = t.q.values.astype(float)
    out, w = np.full(len(t), np.nan), None
    for i, (M, tr, pr) in enumerate(refits(t)):
        if i < history:
            continue
        a = tr & use
        start = np.flatnonzero(np.r_[True, race[a][1:] != race[a][:-1]])
        size = np.diff(np.r_[start, a.sum()])
        X, y = L[a], q[a]

        def loss(v):
            z = X @ v
            z = z - np.repeat(np.maximum.reduceat(z, start), size)
            p = np.exp(z)
            tot = np.add.reduceat(p, start)
            g = X.T @ (p / np.repeat(tot, size) - y) / len(start)
            return float((np.log(tot).sum() - (y * z).sum()) / len(start)), g
        w0 = np.r_[0.0, np.full(len(ps), 1.0 / len(ps))] if w is None else w
        w = minimize(loss, w0, jac=True, method="L-BFGS-B").x
        pr = pr & ok
        out[pr] = softmax(L[pr] @ w, race[pr])
    return out, w


def main(argv: list) -> int:
    what = argv[0] if argv else ""
    if what == "try":
        import open_brief_methods as OM
        names = [n for a in argv[1:] for n in a.split(",") if n]
        b = load(OUT / "search", runs=any(OM.needs_runs(n) for n in names))
        got = {"the open model": b.t.p_open.values}
        for n in names:
            print(f"## {n}: {OM.about(n)}\n", flush=True)
            p = walk(OM.method(n), b, say=lambda s: print(s, flush=True))
            save(n, b, p)
            got[n] = p
            print(flush=True)
            report({"the open model": got["the open model"], n: p}, b)
            half = mix([b.t.p_open.values.astype(float), p], b.t.race_id.values)
            report({f"half {n}, half the open model": half}, b, [("the search months", SCORE_FROM, HOLDOUT)])
        return 0
    if what == "mix":
        b = load(OUT / "search")
        out = {"the open model": b.t.p_open.values}
        for a in argv[1:]:
            name, parts = a.split("=", 1)
            ps = [read(n, b) for n in parts.split("+")]
            out[f"{name} ({parts})"] = mix(ps, b.t.race_id.values)
            if parts not in ("open", "tab"):              # alone, a try is combined with TAB's first book
                p, w = learnt(ps, b.t)
                out[f"{name}, weights learnt"] = p
                print(f"{name}: last weights TAB {w[0]:+.2f}, " + ", ".join(f"{n} {v:+.2f}" for n, v in
                                                                            zip(parts.split("+"), w[1:])))
        report(out, b)
        return 0
    if what == "final":
        spec = json.loads((HERE / "open_brief_final.json").read_text())
        if (HERE / "open_brief_opened.json").exists():
            print("The vault has been opened once already (open_brief_opened.json): stopped")
            return 1
        import open_brief_methods as OM
        names = spec["tries"]
        b = load(OUT / "search", runs=any(OM.needs_runs(n) for n in names if n != "open"), final=True)
        states = sorted(set(b.t.state)) if "state" in b.t else ["VIC"]
        if states != sorted(spec["states"]):
            print(f"The table holds {', '.join(states)}, not the states written down: stopped, nothing read")
            return 1
        ps = [b.t.p_open.values.astype(float) if n == "open" else walk(OM.method(n), b, frm=HOLDOUT) for n in names]
        p = mix(ps, b.t.race_id.values, spec.get("weights"))
        print(f"\n# The vault, opened once: {spec['name']}\n")
        s = report({"the open model": b.t.p_open.values, spec["name"]: p}, b,
                   [("the locked months", HOLDOUT, None), ("September", "2026-09-01", "2026-10-01"),
                    ("October", "2026-10-01", "2026-11-01"), ("November", "2026-11-01", "2026-12-01"),
                    ("December (no BSP yet)", "2026-12-01", None)])
        a, z = s[spec["name"]], s["the open model"]
        print(verdict(a))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent.parent))
    sys.exit(main(sys.argv[1:]))
