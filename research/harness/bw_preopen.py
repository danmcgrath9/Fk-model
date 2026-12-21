"""Test 16: can the bets sit at TAB BEFORE it opens? (22 Dec 2026, founder: "ideally the order sits there before the odds
come out?")

    python research/harness/bw_preopen.py BETFAIR_DIR BETWATCH_DIR LABEL     (SECT_SOURCES=rq,tas; RQ_DIR, TAS_DIR)

BetMatic holds a Market Open order (minimum and maximum odds) and fires it when TAB opens. Our price is a blend, p_i in
proportion to form_i^a x TAB_i^b over the race, so before the open the horse's own price AND the rest of the field's are
unknown. Here the rest of the field is guessed: TAB's opening share is expected in proportion to form^c, with c and TAB's
usual book fitted on the validation half-year only. For each runner that gives the edge at every possible opening price,
and the RANGE of opening prices where it clears the line. b is above 1, so the edge does not keep rising as the price
gets longer: the order needs a maximum as well as a minimum.

Scored on 2026 (never seen in fitting): bet when TAB's actual first price lands in the range, against the live rule
(the blend with every runner's actual first price). Limits: history holds the FINAL field and drivers, which the night
before does not, so late scratchings make the real thing worse than this; and it assumes TAB's first price is filled.
Counts and scores only: no horse, time or price is printed.
"""
import os, sys
from datetime import date
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit
from bw_data import load_betwatch
from bw_live import frame, stage2_fit, apply2, FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL

GRID = np.round(np.concatenate([np.arange(1.2, 5, .05), np.arange(5, 10, .1), np.arange(10, 31, .5)]), 2)


def edges(form, qhat, book, a, b, grid=GRID):
    """edge[i, k]: runner i's edge if TAB opens it at grid[k] and shares the rest of the book by qhat."""
    f, qh = np.asarray(form, float), np.asarray(qhat, float)
    out = np.empty((len(f), len(grid)))
    for i in range(len(f)):
        own = np.clip(1 / (grid * book), 1e-4, 0.97)
        rest = np.arange(len(f)) != i
        qo = (1 - own)[:, None] * (qh[rest] / qh[rest].sum())[None, :]
        s = f[i] ** a * own ** b
        out[i] = s / (s + (f[rest] ** a * qo ** b).sum(1)) * grid - 1
    return out


def ranges(te, w, c, book, need):
    lo, hi = pd.Series(np.nan, te.index), pd.Series(np.nan, te.index)
    for _, g in te.groupby("race"):
        a, b = w[bool(g.qld.iloc[0])]
        f = g.p_model.clip(1e-4).to_numpy()
        ok = edges(f, f ** c, book, a, b) >= need
        for i, ix in enumerate(g.index):
            if ok[i].any():
                k = np.flatnonzero(ok[i]); lo[ix], hi[ix] = GRID[k[0]], GRID[k[-1]]
    return lo, hi


def line(name, s):
    if not len(s):
        print(f"| {name} | 0 | | | | |"); return
    r = np.where(s.won == 1, s.tab_open - 1, -1.0); l = np.where(s.won == 1, s.tab_last - 1, -1.0)
    print(f"| {name} | {len(s):,} | {int(s.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / np.sqrt(len(r)):.0%}) | "
          f"{(s.tab_last < s.tab_open).mean():.0%} | {l.mean():+.1%} |")


def main(_bf, bw_dir, label):
    df = frame(load_betwatch(bw_dir), date(2100, 1, 1))
    src = os.environ.get("SECT_SOURCES", "rq").split(","); parts = []
    if "rq" in src:
        parts.append(load_dir(os.environ.get("RQ_DIR", "rq-cache")))
    if "tas" in src:
        from tas_join import load_tas
        parts.append(load_tas(os.environ.get("TAS_DIR", "tas-data")))
    df = add_vs(attach(df, run_features(pd.concat(parts, ignore_index=True))))
    df["qld"] = df.rq_track & df.groupby("race").sec_runs.transform(lambda s: s.notna().any())
    past = df[df.res]; g = past.groupby("race")
    past = past[(g.won.transform("sum") == 1) & (past.field >= 4) & g.p_tab_open.transform(lambda s: s.notna().all())
                & (past.date >= "2023-01-01")]
    tr, va = past[past.date < TRAIN_END], past[(past.date >= TRAIN_END) & (past.date < VALID_END)]
    va, te, _, _ = fit(tr, va, past[past.date >= TEST_START], FEATS + SECT_ALL, CATS)
    va, te = va.reset_index(drop=True), te.reset_index(drop=True)
    w = {}
    for k in (True, False):
        v = va[va.qld == k]; w[k] = stage2_fit(v if v.race.nunique() >= 200 else va)
    te["p_s2"] = np.nan
    for k in (True, False):
        m = te.qld == k
        if m.any():
            te.loc[m, "p_s2"] = np.asarray(apply2(te[m], *w[k]))
    for d in (va, te):
        d["book"] = (1 / d.tab_open).groupby(d.race).transform("sum")
    # c: how TAB's opening shares follow our form (within race, validation only); and TAB's usual opening book
    x, y = np.log(va.p_model.clip(1e-4)), np.log(va.p_tab_open)
    x, y = x - x.groupby(va.race).transform("mean"), y - y.groupby(va.race).transform("mean")
    c, r2 = float((x * y).sum() / (x * x).sum()), float(np.corrcoef(x, y)[0, 1] ** 2)
    real = va[va.book >= 1]; book = float(real.groupby("race").book.first().median())
    print(f"# {label}: Test 16, orders waiting before TAB opens ({'+'.join(src)})\n")
    print(f"2026: {te.race.nunique():,} races. Fitted on validation: TAB opening share ~ form^{c:.2f} (within-race R2 {r2:.2f}); "
          f"usual opening book {book:.0%}; stage 2 with sectionals {w[True][0]:.2f}/{w[True][1]:.2f}, "
          f"without {w[False][0]:.2f}/{w[False][1]:.2f}\n")
    full = te[te.book >= 1]                                  # same filter as the live picks: no placeholder markets
    t = full[full.tab_last > 1].copy()
    cut = np.sort(t.date.unique())[t.date.nunique() // 2]
    live = t.p_s2 * t.tab_open >= 1.10
    print("| rule | bets | winners | ROI at TAB first (95% range) | shortened after | ROI at TAB last |\n|---|---|---|---|---|---|")
    line("live rule: actual prices, 10% edge", t[live])
    line("- first half", t[live & (t.date < cut)]); line("- second half", t[live & (t.date >= cut)])
    line("every runner at TAB first", t)
    for need in (0.10, 0.15, 0.20, 0.30):
        lo, hi = (x.reindex(t.index) for x in ranges(full, w, c, book, need))
        has = lo.notna(); hit = has & (t.tab_open >= lo - 1e-9) & (t.tab_open <= hi + 1e-9)
        line(f"waiting order, range at {need:.0%}", t[hit])
        line("- first half", t[hit & (t.date < cut)]); line("- second half", t[hit & (t.date >= cut)])
        line("- of them, also a live pick", t[hit & live]); line("- of them, NOT a live pick", t[hit & ~live])
        n = t.race.nunique()
        print(f"| - orders to place: {int(has.sum()):,} ({has.sum() / n:.2f} a race), {hit.sum() / max(has.sum(), 1):.0%} fire; "
              f"catches {(hit & live).sum() / max(live.sum(), 1):.0%} of live picks; median range "
              f"{lo.median():.2f} to {hi.median():.2f} | | | | | |")
    for nm, k in (("with sectionals", True), ("without sectionals", False)):
        s = t[t.qld == k]
        if len(s):
            line(f"live rule, {nm}", s[live[s.index]])
            lo, hi = (x.reindex(s.index) for x in ranges(full, w, c, book, 0.10))
            line(f"waiting order 10%, {nm}", s[(s.tab_open >= lo) & (s.tab_open <= hi)])


if __name__ == "__main__":
    main(*sys.argv[1:4])
