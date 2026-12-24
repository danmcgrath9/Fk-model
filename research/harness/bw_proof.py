"""Test 25: trying to break Test 23's edge (22 Dec 2026).

    python research/harness/bw_proof.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Test 23: our price learnt from BSP, joined with TAB's first price, 10% edge: 1,053 bets in 2026, returned +14.2% (+/-13%), worth +10.4%
(+/-4.4%) at BSP. What could make that false, each checked here on the same bets:
  the edge size was seen on 2026 -> chosen on Jul to Dec 2025 only;           deductions are my estimate -> races with no later scratching alone;
  a few TAB mistakes that would be voided -> without the best 1% and 5% of bets, and with no bet above $15;
  the price was gone -> the live rule after each delay;                       BSP is missing for a quarter -> worth at TAB's last price too;
  HINDSIGHT: Betwatch lists the driver who finally drove -> a model that is never told today's driver, nor the track condition.
WORTH = BSP's chance x the price taken, less deductions. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_scr
from bw_books2 import read as delays, DELAY
from hx_data import load as load_bf
from bw_live import FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import SECT_ALL
from bw_vic import stage2, STATES
from bw_ratings import ll
from bw_better import build, by_race
from bw_bsp import add_bsp, near
from hx_ratings import price

SEEDS = 2


def no_driver(d, cols):
    """The inputs without today's driver (or the condition), ratings re-added up without the driver's part."""
    keep = [c for c in cols if not any(k in c for k in ("driver", "combo", "dr_track")) and not c.startswith(("rt_score", "rm_score", "rt_top", "rm_top"))]
    for k in ("rt", "rm"):
        c = f"{k}n_score"; d[c] = d[f"{k}_score"] - d[f"{k}_driver"]; g = d.groupby("race")[c]
        d[f"{c}_vs"] = d[c] - g.transform("mean"); d[f"{c}_rank"] = g.rank(ascending=False, method="min"); keep += [c, f"{c}_vs", f"{c}_rank"]
    return keep


def bets(x, p, e):
    q = p * (1 - x.late_first / x.bt); return x[(q * x.tab_open >= 1 + e) & x.late_n.notna() & (x.bt >= 1) & (x.tab_last > 1)].assign(q=q, fair=1 / p)


def line(n, b, px="tab_open", cut=None):
    if len(b) < 5:
        print(f"| {n} | {len(b)} | | | | | | |"); return
    back = 1 + (b[px] - 1) * (1 - b.late_out); r = np.where(b.won == 1, back - 1, -1.0); w = (b.p_bsp * back - 1).dropna(); l = (b.p_last * back - 1).dropna()
    h = "" if cut is None else f"{w[b.date[w.index] < cut].mean():+.1%} / {w[b.date[w.index] >= cut].mean():+.1%}"
    print(f"| {n} | {len(b):,}, {int(b.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {100 * r.sum():+,.0f} | {w.mean():+.1%} (+/-{1.96 * w.std() / max(len(w), 1) ** .5:.1%}) | {w.median():+.1%} | {l.mean():+.1%} | {h} |")


def twice(d):
    """Races holding a horse that also ran less than 20 hours earlier under the same key. A race listed twice would hand its own result to its
    second listing as 'last start': the leak a key that joins MORE runs together could open (Test 29). Rows need no price here."""
    o = d[d.hkey.notna()].sort_values(["hkey", "start"], kind="stable"); gap = o.groupby("hkey", sort=False).start.diff().dt.total_seconds() / 3600
    near_, same = gap < 20, gap <= 2; new = o.date >= TEST_START
    print(f"key {os.environ.get('HARNESS_KEY') or 'id'}: 2026 runners whose last run was under 2 hours before {int((same & new).sum())}, under 20 hours {int((near_ & new).sum())}, of {int(new.sum()):,}; "
          f"horses twice in one race {int(o.duplicated(['race', 'hkey']).sum())}; days since last run, 2026: middle {gap[new].median() / 24:.0f}, one in twenty under {gap[new].quantile(.05) / 24:.1f}", flush=True)
    return set(o.race[near_])


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 25, trying to break the edge\n")
    d, ok, new, mkt, tim = build(bw_dir, label, clock); d = add_bsp(d, load_bf(bf_dir)); A = FEATS + SECT_ALL + new + mkt + tim; N = no_driver(d, A); d = d.copy(); u = d.loc[ok]
    dup = twice(d); lates = bw_scr.read(bw_dir, TRAIN_END[:7]).merge(delays(bw_dir, TRAIN_END[:7])[["race", "number"] + [f"d{m}" for m in DELAY]], on=["race", "number"], how="left")
    tr, va, te = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date >= TEST_START]
    def ready(z):
        x = z.merge(lates, on=["race", "number"], how="left").set_index(z.index); x["bt"] = (1 / x.tab_open).groupby(x.race).transform("sum") + x.late_first; return x
    xv, xt = ready(va), ready(te); sm = lambda s, x: pd.Series(price(s, x.race, 1.0), x.index); full = u[u.date < VALID_END]; P = {}
    print("| price with TAB first | 2025 log loss | 2026 log loss | 2026 gap to BSP closed |\n|---|---|---|---|")
    i = te.p_bsp.notna(); print(f"| TAB first | {ll(va.p_tab_open, va):.4f} | {ll(te.p_tab_open, te):.4f} | {near(te.p_tab_open[i], te[i])[1]:.1%} |")
    for n, f, cats in (("full", A, CATS), ("no driver, no condition", N, [c for c in CATS if c != "cond"])):
        X = f + cats; pv = pt = pl = 0; rounds = []
        for s in range(SEEDS):
            m = by_race(tr, X, 3000, va, s, "target"); rounds.append(m.best_iteration); pv = pv + m.predict(va[X]) / SEEDS; pt = pt + m.predict(te[X]) / SEEDS
            pl = pl + by_race(full, X, int(m.best_iteration * 1.1), None, s, "target").predict(te[X]) / SEEDS
        v = va.assign(p_model=sm(pv, va)); sv, w = stage2(v, v, True)
        for k, z in ((n, pt), (n + ", to Dec", pl)):
            st, _ = stage2(v, te.assign(p_model=sm(z, te)), True); P[k] = (sv, st); print(f"| {k} | {ll(sv, va):.4f} | {ll(st, te):.4f} | {near(st[i], te[i])[1]:.1%} |", flush=True)
        print(f"<!-- {n}: rounds {rounds}, weights {w} {clock()} -->", flush=True)
    H = "| bets, winners | returned (95% range) | $ at $100 | WORTH at BSP (95% range) | middle bet's worth | worth at TAB's last | worth, halves |\n|---|---|---|---|---|---|---|---|"
    E = (.05, .075, .10, .125, .15, .20); sv, st = P["full"]; cut = np.sort(te.date.unique())[te.date.nunique() // 2]
    print("\n## Jul to Dec 2025: which edge? (chosen on worth in total)\n\n| edge " + H); tot = {}
    for e in E:
        b = bets(xv, sv, e); line(f"{e:.1%}", b); w = b.p_bsp * (1 + (b.tab_open - 1) * (1 - b.late_out)) - 1; tot[e] = w.sum()
    e = max(tot, key=tot.get); print(f"\nchosen: {e:.1%}\n\n## 2026\n\n| " + H)
    for n in P:
        for z in sorted({e, .10}):
            line(f"{n}, {z:.1%}", bets(xt, P[n][1], z), cut=cut)
    b = bets(xt, P["full, to Dec"][1], .10); w = (b.p_bsp * (1 + (b.tab_open - 1) * (1 - b.late_out)) - 1); print("\n## Trying to break it: full, to Dec, 10%\n\n| " + H)
    line("all", b, cut=cut); line("no race with a horse that ran under 20 hours before", b[~b.race.isin(dup)], cut=cut); line("no later scratching", b[b.late_n == 0], cut=cut); line("a later scratching", b[b.late_n > 0], cut=cut)
    line("without the best 1% by worth", b[~(w >= w.quantile(.99))], cut=cut); line("without the best 5% by worth", b[~(w >= w.quantile(.95))], cut=cut)
    for lo, hi in ((1, 2), (2, 3), (3, 5), (5, 8), (8, 15), (15, 999)):
        line(f"TAB first ${lo} to ${hi}", b[(b.tab_open >= lo) & (b.tab_open < hi)], cut=cut)
    for s in STATES:
        line(s, b[b.state.astype(str) == s], cut=cut)
    for lo, hi in ((0, 3), (3, 8), (8, 99)):
        line(f"TAB opened {lo} to {hi} hours before", b[(b.tab_open_hours >= lo) & (b.tab_open_hours < hi)], cut=cut)
    allr = xt[xt.late_n.notna() & (xt.bt >= 1) & (xt.tab_last > 1)]
    for lo, hi in ((1, 3), (3, 8), (8, 999)):
        line(f"(every runner, ${lo} to ${hi})", allr[(allr.tab_open >= lo) & (allr.tab_open < hi)])
    print("\n## The live rule after a delay: at least 1.1 x our price, under 1.25 x TAB's first\n\n| minutes " + H); lo, hi = np.ceil(110 / (b.q)) / 100, np.floor(125 * b.tab_open - 1e-6) / 100
    for m in DELAY:
        c = f"d{m}"; line(f"{m:g}", b[(b[c] >= lo - 1e-9) & (b[c] <= hi)], c, cut)
    b = b.assign(mo=b.date.dt.strftime("%Y-%m")); print("\n| month " + H)
    for k, g in b.groupby("mo"):
        line(k, g)
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
