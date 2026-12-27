"""Test 132: what the blank race prize on the live card costs the open model (23 Dec 2026).

Building the new blend's card (Test 131) showed that GRV's runs carry no prize money the night before a race, so
`race_prize_log` is filled in every race the live models are trained on and blank in every race they price. The race
record has the first prize from the start (prizeMoney1), so the blank can be filled; this measures what that is worth.

One set of models, fitted as the live ones are (the prize filled), prices every race twice:

  filled   the race's first prize known, as the backtests have always had it
  blank    the prize missing at every step that reads it when a race is priced: the early-leader model, ours, and the
           open model, whose inputs also carry the first two's answers

Both are scored by the open brief's scorer on its search months (February 2025 to August 2026) at the live rule.

    BSP_STATE=VIC WALK_WEIGHT=lagged ... WALK_TO=2026-09-01 python research/greyhound/topaz_prize.py DIR LABEL

BLANK=preview asks the same of GRV's race preview (Test 134, 23 Dec 2026): GRV publishes its tips, its comment on each dog
and its best bet a day or so before the race, and TAB can open a Saturday city meeting before that. "blank" is then every
input built from them at 0, as the card has them before they are out. NEVER=yes takes them away from the first fit on, so
both columns are a model that has never had them.

BLANK=grv takes GRV's rating away as well (28 Dec 2026): Ballarat's 14 races that day had no live orders because GRV had
put nothing out for them by 7am, and TAB opened them at 7:24am.

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import open_brief as OB            # noqa: E402
import open_brief_build as OBB     # noqa: E402
import topaz_round41 as R41        # noqa: E402
import topaz_round50 as R50        # noqa: E402
import topaz_round70 as R70        # noqa: E402
import topaz_theories as T         # noqa: E402
import topaz_v1 as V1              # noqa: E402
import topaz_walk as W             # noqa: E402

PRIZE = "race_prize_log"
LEAD = ("p_lead", "lead_rank")
TIPS = ("tip_rank", "race_tips", "analyst_len", "has_suggested", "tip_top")
WHAT = os.environ.get("BLANK", "").strip().lower() or "prize"          # what is taken away: prize, preview or grv
NEVER = os.environ.get("NEVER", "").strip().lower() == "yes"


def without(df: pd.DataFrame, what: str = "") -> pd.DataFrame:
    """The same rows as the card has them before GRV publishes `what`: the prize missing; or, for the preview, no tips
    in the race, no comment (so no word of one and no length) and no best bet, which the build reads as 0; for grv, that and no rating either."""
    what = what or WHAT
    if what == "prize":
        return df.assign(**{PRIZE: np.nan})
    if what == "grv":
        if "grv_rating" not in df:
            raise ValueError("the build has no rating to take away (WALK_GRV_RATING=yes?)")
        return without(df, "preview").assign(grv_rating=np.nan)
    if what != "preview":
        raise ValueError(f"BLANK is prize, preview or grv, not {what}")
    cols = [c for c in df.columns if c.startswith("pv_") or c in TIPS]
    if not {"pv_len", "pv_bestbet", *TIPS} <= set(cols):
        raise ValueError("the build has no preview inputs to take away (RACES_DIR?)")
    return df.assign(**{c: 0.0 for c in cols})


class Twice:
    """A fitted model that, when a block of rows is priced, also prices the same rows from the blanked inputs."""

    def __init__(self, bst, blank: pd.DataFrame, out: np.ndarray):
        self.bst, self.blank, self.out = bst, blank, out

    def predict(self, X, **kw):
        self.out[X.index.values] = self.bst.predict(self.blank.loc[X.index, X.columns], **kw)
        return self.bst.predict(X, **kw)


class Nothing:
    def predict(self, X, **kw):
        return np.zeros(len(X))


def share(raw: np.ndarray, race: np.ndarray) -> np.ndarray:
    out = np.full(len(raw), np.nan)
    ok = np.isfinite(raw)
    out[ok] = V1.race_softmax(raw[ok], race[ok])
    return out


def base_twice(d: str) -> tuple:
    """The backtest's base build, and the same rows as the live card has them: the prize blank, and the lead chance the
    same lead model gives without it."""
    real = W.lead_forward

    def lead(df, num, rel):
        df = df.reset_index(drop=True)
        df = without(df) if NEVER else df
        blank = T.features(without(df), num, rel)
        raw = np.full(len(df), np.nan)
        out, fits = real(df, num, rel, fit=lambda *a: Twice(W.fit_fixed(*a), blank, raw))
        out["_lead_blank"] = share(raw, out.race_id.values)
        return out, fits
    W.lead_forward = lead
    try:
        df, num, rel, note = R50.base(d)
    finally:
        W.lead_forward = real
    df = df.reset_index(drop=True)
    b = without(df).assign(p_lead=df._lead_blank)
    b["lead_rank"] = b.p_lead.groupby(b.race_id.values).rank(ascending=False, method="min")
    return df.drop(columns="_lead_blank"), b.drop(columns="_lead_blank"), num, rel, note


def ours_twice(df: pd.DataFrame, b: pd.DataFrame, num: list, rel: list, t0: float) -> tuple:
    """Ours walked once, every race priced from both sets of inputs. Its winners twin is not read by the open model."""
    blank, raw = T.features(b, num, rel), np.full(len(df), np.nan)

    def fit(X, y, race, weight, rounds):
        return Nothing() if rounds == W.ROUNDS_B else Twice(W.fit_fixed(X, y, race, weight, rounds), blank, raw)
    if W.ROUNDS_A == W.ROUNDS_B:
        raise ValueError("the two fits cannot be told apart by their rounds")
    out, log = W.walk(df.copy(), num, rel, pd.Period(R50.FIRST, "M"), t0, 6, fit=fit)
    return out.p_a.values, share(raw, df.race_id.values), log


def save_walk(name: str, df: pd.DataFrame, p: np.ndarray) -> None:
    d = Path(os.environ["WALK_CACHE_DIR"])
    d.mkdir(parents=True, exist_ok=True)
    ok = np.isfinite(p)
    pd.DataFrame({"race_id": df.race_id.values[ok], "dog": df.dog.values[ok], "p_a": p[ok], "p_b": p[ok]}).to_csv(
        d / f"walk_{name}.csv.gz", index=False, float_format="%.9g")
    (d / f"walk_{name}.json").write_text("[]")


def table(d: str, t0: float, df: pd.DataFrame, num: list, rel: list, name: str) -> tuple:
    """The races at TAB's first price, read from these rows and this walk of ours."""
    os.environ["WALK_CACHE_USE"] = os.environ["WALK_ISO_USE"] = name
    real = R50.base
    R50.base = lambda folder: (df.copy(), list(num), list(rel), "")
    try:
        return OBB.race_table(d, t0)
    finally:
        R50.base = real


def apart(a: np.ndarray, b: np.ndarray) -> str:
    x = np.abs(a - b)[np.isfinite(a) & np.isfinite(b)] * 100
    return f"{x.mean():.3f} of a point apart on average, {np.quantile(x, .99):.2f} at the 99th percentile, {x.max():.2f} at most"


def priced_twice(d: str, label: str, t0: float) -> tuple:
    """Everything fitted once with the prize filled, and every race priced filled and blank by the open model:
    (the table, R, its inputs filled, its inputs blank, the open model's refits, the filled chances, the blank ones)."""
    os.environ.pop("WALK_LEAD_MODEL", None)
    os.environ["WALK_CACHE_DIR"] = tempfile.mkdtemp()      # these walks answer one question: they are not kept
    print(f"# {label}: GRV's {WHAT} filled and blank" + (", by a model that never had it" if NEVER else "") + "\n")
    df, b, num, rel, note = base_twice(d)
    print(note)
    on = df[PRIZE].notna() if WHAT == "prize" else df.pv_len > 0
    print(f"\n{len(df):,} runners; the {WHAT} filled on {on.mean():.1%} of them; "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in")
    print(f"- the lead chance: {apart(df.p_lead.values, b.p_lead.values)}")
    pf, pb, log = ours_twice(df, b, num, rel, t0)
    print(f"- ours: {apart(pf, pb)}\n- refits: " + "; ".join(f"{m}: {s}" for m, s in log if "priced by" not in s))
    save_walk("filled", df, pf)
    save_walk("blank", b, pb)

    t, nums, cats, (R, XR, q, use) = table(d, t0, df, num, rel, "filled")
    tb, _, _, (Rb, XRb, _, _) = table(d, t0, b, num, rel, "blank")
    if not ((t.race_id.values == tb.race_id.values).all() and (t.dog.values == tb.dog.values).all()):
        raise ValueError("the two tables do not hold the same runners in the same order")
    changed = [c for c in XR if not XR[c].equals(XRb[c])]
    print(f"\n{len(changed)} of the open model's {XR.shape[1]} inputs differ: {', '.join(changed)}\n")
    models: list = []
    filled, log, _ = R70.walk_faster(R, XR, q, use, models=models)
    blank, when = np.full(len(R), np.nan), R.date.values
    for i, (M, bst) in enumerate(models):
        hi = models[i + 1][0].start_time.to_datetime64() if i + 1 < len(models) else np.datetime64("2100-01-01")
        at = (when >= M.start_time.to_datetime64()) & (when < hi)
        blank[at] = R41.score(bst, XRb[at], R.off.values[at], R.race_id.values[at])
    print(f"- the open model: {apart(filled, blank)}; {(time.monotonic() - t0) / 60:.0f} minutes in\n")
    return t, R, XR, XRb, models, filled, blank


def main(d: str, label: str) -> int:
    t0 = time.monotonic()
    t, _, _, _, _, filled, blank = priced_twice(d, label, t0)
    t = t.assign(state=os.environ.get("BSP_STATE", "VIC").split(",")[0], p_open=blank, _f=filled)
    t = t.sort_values(["date", "race_id"], kind="mergesort").reset_index(drop=True)
    print("Here \"the open model\" is the live one, priced with the prize blank; beside it, the same model with the prize "
          "filled.\n")
    OB.report({"the open model": t.p_open.values, "the prize filled": t._f.values}, OB.Brief(t, None, {}))
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "the race's prize"))
