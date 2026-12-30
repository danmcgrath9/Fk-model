"""Test 41, the proper test: South Australia's sectionals learnt by the live model (31 Dec 2026).

    HARNESS_KEY=name python research/harness/bw_sa2.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

The live paper model (bw_paper.Paper) built twice on the same races: as it is, and with SA's sectionals (2015, then Aug 2018 on) among its inputs from the
start, so the trees learn from them on races before 2026 and the weight against TAB's price is fitted on Jul to Dec 2025. 2026 is scored once.
Rule set before running: SA goes into the live model only if, on SA's 2026 races, our price with TAB's is better in both halves of the year and the 95% range of
the whole year's gain leaves out nil, and the other states are not worse beyond their own range. SA is weighed with Queensland and Tasmania, as they are;
weights of its own are used instead only if they win on Jul to Dec 2025, each half scored with weights from the other. Counts and scores only.
"""
import os, sys, time
from datetime import timedelta
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_paper, bw_scr
from bw_data import load_betwatch
from bw_live import stage2_fit, apply2, TEST_START
from bw_ratings import ll
from bw_sa import gap
from hx_data import load as load_bf
from rq_join import norm_track
from sa_join import load_sa

KEY = ["race", "number"]


def with_sa(sa, mg):
    """The live model's own loaders, SA's rows added behind them."""
    tas, marg = bw_paper.load_tas, bw_paper.margins

    def margins(td, base):
        b = pd.DataFrame({"race": base.race, "tab": pd.to_numeric(base.number, errors="coerce").astype(float), "date": base.date, "track": base.TRACK.astype(str).map(norm_track),
                          "race_number": pd.to_numeric(base.race_number, errors="coerce").astype(float), "number": base.number})
        x = b.merge(mg, on=["date", "track", "race_number", "tab"]); return pd.concat([marg(td, base), x[["race", "number", "margin"]]], ignore_index=True)
    bw_paper.load_tas, bw_paper.margins = (lambda td: pd.concat([tas(td), sa], ignore_index=True)), margins


def main(bf, bw_dir, label):
    t0 = time.time(); td, rq = os.environ.get("TAS_DIR", "tas-data"), os.environ.get("RQ_DIR", "rq-cache"); seen = []
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last"); today = pd.Timestamp(bw.bw_date.max()).date() + timedelta(days=1)
    real = bw_paper.stage2; bw_paper.stage2 = lambda v, t, by=False: (seen.append(v.copy()), real(v, t, by))[1]             # keep the validation half-year's prices
    M = {}
    for n in ("now", "with SA"):
        if n == "with SA":
            sa, mg = load_sa(td, bw); with_sa(sa, mg)
        M[n] = m = bw_paper.Paper(bw, today, td, rq, load_bf(bf)); print(f"## {n}: {len(m.X)} inputs"); bw_paper.rescore(m, bw_dir); print(f"[{(time.time() - t0) / 60:.1f} min]\n", flush=True)
    P = {n: m.price(m.te.assign(p_model=m.chances(m.te))).set_index(KEY).sort_index() for n, m in M.items()}; a, b = P["now"], P["with SA"]; assert a.index.equals(b.index)
    # SA's own weights against the shared ones, on Jul to Dec 2025: each half scored with weights from the other
    v = seen[-1]; s = v[v.state.astype(str).eq("SA") & v.covered.astype(bool)]; mid = np.sort(s.date.unique())[s.date.nunique() // 2]; own, pool = [], []
    for x, y in ((s.date < mid, s.date >= mid), (s.date >= mid, s.date < mid)):
        fit, score = s[x], s[y]; rest = v[v.covered.astype(bool) & ~v.state.astype(str).isin(("SA", "VIC"))]
        own.append(score.assign(q=np.asarray(apply2(score, *stage2_fit(fit))))); pool.append(score.assign(q=np.asarray(apply2(score, *stage2_fit(pd.concat([rest, fit]))))))
    own, pool = pd.concat(own), pd.concat(pool); lo, lp = ll(own.q, own), ll(pool.q, pool); w = stage2_fit(s); pick = lo < lp
    print(f"Jul to Dec 2025, {s.race.nunique()} SA races: shared weights {lp:.4f}, SA's own {lo:.4f} ({w[0]:.2f}/{w[1]:.2f} on them all); TAB first {ll(s.p_tab_open, s):.4f}. Used: {'own' if pick else 'shared'}")
    c = b.reset_index(); i = c.state.astype(str).eq("SA") & c.covered.astype(bool); c.loc[i, "p_s2"] = np.asarray(apply2(c[i], *w)); T = {"now": a.reset_index(), "with SA, shared weights": b.reset_index(), "with SA, own weights": c}
    te, names, col = T["now"], list(T), te_state(T["now"]); days = te.groupby("race").date.first(); timed = b.reset_index(); timed = set(timed[timed.state.astype(str).eq("SA") & timed.covered.astype(bool)].race)
    sa_all = set(te[col.eq("SA")].race); ds = np.sort(days[days.index.isin(timed)].unique()); cut = ds[len(ds) // 2]; f = lambda A, B, k: "{:+.4f} ({:+.4f} to {:+.4f})".format(*gap(A.assign(p=A[k]), B.assign(p=B[k]), days))
    print(f"\n# {label}: Test 41, SA's sectionals learnt\n\nSA races of 2026: {len(sa_all):,}, timed {len(timed):,}\n\n## 2026 log loss (lower is better)\n\n| races | TAB first | ours alone: now | with SA | difference (95% range) | with TAB: now | shared weights | difference (95% range) | own weights | difference (95% range) |\n|---|" + "---|" * 9)
    sets = [("SA, timed", timed), ("- first half", {r for r in timed if days[r] < cut}), ("- second half", {r for r in timed if days[r] >= cut}), ("SA, not timed", sa_all - timed)] + [(k, set(te[col.eq(k)].race)) for k in ("VIC", "NSW", "QLD", "WA", "TAS")] + [("all but SA", set(te[~col.eq("SA")].race)), ("all", set(te.race))]
    for n, R in sets:
        if len(R) < 20:
            continue
        A, B, C = (T[k][T[k].race.isin(R)] for k in names)
        print(f"| {n} ({len(R):,}) | {ll(A.p_tab_open, A):.4f} | {ll(A.p_model, A):.4f} | {ll(B.p_model, B):.4f} | {f(A, B, 'p_model')} | {ll(A.p_s2, A):.4f} | {ll(B.p_s2, B):.4f} | {f(A, B, 'p_s2')} | {ll(C.p_s2, C):.4f} | {f(A, C, 'p_s2')} |")
    late = bw_scr.read(bw_dir, TEST_START[:7]); print("\n## Bets at TAB's first price, 2026, after deductions\n\n| | races | edge | bets, winners | units | ROI (95% range) | worth at TAB's last | same bets as now |\n|---|---|---|---|---|---|---|---|"); was = {}
    for n in names:
        x = T[n].merge(late, on=KEY, how="left"); inv = (1 / x.tab_last).where(x.tab_last > 1); x["fair"] = inv / inv.groupby(x.race).transform("sum")
        bt = x.groupby("race").tab_open.transform(lambda z: (1 / z).sum()) + x.late_first; q = x.p_s2 * (1 - x.late_first / bt); ok = x.late_n.notna() & (bt >= 1) & (x.tab_last > 1)
        for g, R in (("SA, timed", timed), ("- first half", {r for r in timed if days[r] < cut}), ("- second half", {r for r in timed if days[r] >= cut}), ("all but SA", set(te.race) - sa_all)):
            for e in (.05, .10):
                z = x[ok & x.race.isin(R) & (q * x.tab_open >= 1 + e)]; r = np.where(z.won == 1, (z.tab_open - 1) * (1 - z.late_out), -1.0); ids = set(zip(z.race, z.number)); was.setdefault((g, e), ids)
                print(f"| {n} | {g} | {e:.0%} | {len(z):,}, {int(z.won.sum())} | {r.sum():+.1f} | {r.mean():+.1%} (+/-{1.96 * r.std() / max(len(r), 1) ** .5:.0%}) | {(z.tab_open * z.fair).mean() - 1:+.1%} | {len(ids & was[(g, e)])} |")
    print(f"\n[{(time.time() - t0) / 60:.1f} min]")


def te_state(d):
    return d.state.astype(str)


if __name__ == "__main__":
    main(*sys.argv[1:4])
