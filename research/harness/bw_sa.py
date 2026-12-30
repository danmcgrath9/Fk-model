"""Test 40, a rough check: South Australia's 2026 sectionals given to the live model as it stands (30 Dec 2026).

    HARNESS_KEY=name python research/harness/bw_sa.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

The live paper model (bw_paper.Paper), taught on races before 2026 with no SA sectionals, scores SA's 2026 races twice: as now, and with each
horse's earlier SA runs filled in. The trees never saw an SA sectional, so they weigh it as they learnt to in Queensland, Tasmania and Victoria.
Nothing is fitted or chosen on SA. Two ways to weigh our price against TAB's: as now, or as at the timed tracks. First the rows are rebuilt without
SA and must equal the live model's own. Counts and scores only.
"""
import os, sys, time
from datetime import timedelta
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_paper, bw_scr
from bw_paper import Paper, rated, CATS, TEST_START, TUNED, TUNED_MARKET, TRAIN_END
from bw_data import load_betwatch
from bw_live import frame
from bw_ratings import margins, ll
from bw_vic import usable
from hx_data import load as load_bf
from hx_ratings import prepare, ratings, last_chance
from hx_times import times, figures, add_figures
from rq_join import run_features, attach, add_vs, norm_track
from sa_join import load_sa


def rows(m, raw, extra=None):
    """Every raced row with its inputs, the live model's own steps (Paper.__init__), from these sectionals. extra: more metres beaten."""
    base = frame(m.hist, m.today, top=m.top).reset_index(drop=True); mg = margins(m.td, base)
    if extra is not None:
        b = pd.DataFrame({"race": base.race, "number": pd.to_numeric(base.number, errors="coerce").astype(float), "date": base.date, "track": base.TRACK.astype(str).map(norm_track),
                          "race_number": pd.to_numeric(base.race_number, errors="coerce").astype(float)})
        x = b.merge(extra.rename(columns={"tab": "number"}), on=["date", "track", "race_number", "number"]); mg = pd.concat([mg, x[["race", "number", "margin"]]], ignore_index=True)
    P = prepare(base, mg); o, mk = ratings(P, **TUNED), ratings(P, market=last_chance(base), **TUNED_MARKET)
    d = add_vs(attach(base, run_features(raw))); assert len(d) == len(base)
    d["qld"] = d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any())
    rated(d, o, mk); add_figures(d, figures(base, times(m.td, raw, base), o[:, 1], TRAIN_END)); d = d.copy()
    u = d.loc[usable(d).index]; return u[u.date >= TEST_START]


def gap(a, b, days):
    """Log loss b less a per race, and its 95% range from 2,000 resamplings of whole race days."""
    f = lambda t, c: -np.log(t.loc[t.won == 1].set_index("race")[c].clip(1e-9)); x = f(b, "p") - f(a, "p"); g = x.groupby(days.reindex(x.index)).agg(["sum", "count"]).to_numpy()
    i = np.random.default_rng(0).integers(0, len(g), (2000, len(g))); s = g[i].sum(1); lo, hi = np.percentile(s[:, 0] / s[:, 1], [2.5, 97.5]); return x.mean(), lo, hi


def main(bf, bw_dir, label):
    t0 = time.time(); td, rq = os.environ.get("TAS_DIR", "tas-data"), os.environ.get("RQ_DIR", "rq-cache")
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last"); today = pd.Timestamp(bw.bw_date.max()).date() + timedelta(days=1)
    m = Paper(bw, today, td, rq, load_bf(bf)); bw_paper.rescore(m, bw_dir); print(f"[{(time.time() - t0) / 60:.1f} min]", flush=True)
    same = rows(m, m.raw); key = ["race", "number"]; a, b = (z.set_index(key).sort_index() for z in (m.te, same)); assert a.index.equals(b.index)
    bad = [c for c in m.X if not np.allclose(a[c].astype(float), b[c].astype(float), rtol=1e-9, atol=1e-9, equal_nan=True)]
    print(f"rebuilt without SA: {'the same as the live model on every input' if not bad else 'DIFFERENT on ' + ', '.join(bad[:8])}", flush=True)
    if bad:
        sys.exit(1)
    sa, mg = load_sa(td, bw); new = rows(m, pd.concat([m.raw, sa], ignore_index=True), mg); assert len(new) == len(same)
    for c in CATS:
        new[c] = same.set_index(key)[c].reindex(pd.MultiIndex.from_frame(new[key])).to_numpy(); new[c] = new[c].astype(same[c].dtype)
    te, nw = same.assign(p_model=m.chances(same)), new.assign(p_model=m.chances(new)); s = nw.state.astype(str).eq("SA")
    T = {"now": m.price(te.copy()), "with SA's, weighed as now": m.price(nw.assign(qld=nw.qld.where(~s, False)).copy()), "with SA's, weighed as timed tracks": m.price(nw.copy())}
    timed = nw[s].groupby("race").agg(share=("sec_runs", lambda x: (x > 0).mean()), date=("date", "first")); some, half = set(timed.index[timed.share > 0]), set(timed.index[timed.share >= .5])
    ds = np.sort(timed.date[timed.index.isin(some)].unique()); cut = ds[len(ds) // 2]
    first, last = set(timed.index[timed.index.isin(some) & (timed.date < cut)]), set(timed.index[timed.index.isin(some) & (timed.date >= cut)])
    print(f"\n# {label}: Test 40, SA's 2026 sectionals\n\nSA races of 2026: {len(timed):,}; in the tables with any horse timed before (SA, Victoria, Queensland or Tasmania) {len(some):,}, half the field or more {len(half):,}\n")
    days = nw.groupby("race").date.first(); names = list(T); off = set(nw[~s].race)
    print("## Log loss (lower is better)\n\n| races | TAB first | ours alone: now | ours alone: with SA's | difference (95% range) | with TAB: now | with SA's, weighed as now | difference (95% range) | with SA's, as timed tracks | difference (95% range) |\n|---|" + "---|" * 9)
    for n, w in ((f"SA, any horse timed ({len(some)})", some), (f"- first half ({len(first)})", first), (f"- second half ({len(last)})", last), (f"SA, half the field timed ({len(half)})", half), (f"other states ({len(off):,})", off)):
        t = [T[k][T[k].race.isin(w)] for k in names]; f = lambda a, b, c: "{:+.4f} ({:+.4f} to {:+.4f})".format(*gap(a.assign(p=a[c]), b.assign(p=b[c]), days))
        print(f"| {n} | {ll(t[0].p_tab_open, t[0]):.4f} | {ll(t[0].p_model, t[0]):.4f} | {ll(t[1].p_model, t[1]):.4f} | {f(t[0], t[1], 'p_model')} | {ll(t[0].p_s2, t[0]):.4f} | {ll(t[1].p_s2, t[1]):.4f} | {f(t[0], t[1], 'p_s2')} | "
              f"{ll(t[2].p_s2, t[2]):.4f} | {f(t[0], t[2], 'p_s2')} |")
    late = bw_scr.read(bw_dir, TEST_START[:7]); print("\n## Bets at TAB's first price in SA's timed races, after deductions\n\n| | edge | bets, winners | units | ROI | same bets as now |\n|---|---|---|---|---|---|"); was = {}
    for k in names:
        x = T[k][T[k].race.isin(some)].merge(late, on=key, how="left"); bt = x.groupby("race").tab_open.transform(lambda z: (1 / z).sum()) + x.late_first; q = x.p_s2 * (1 - x.late_first / bt)
        for e in (.05, .10):
            g = x[x.late_n.notna() & (bt >= 1) & (x.tab_last > 1) & (q * x.tab_open >= 1 + e)]; r = np.where(g.won == 1, (g.tab_open - 1) * (1 - g.late_out), -1.0); ids = set(zip(g.race, g.number)); was.setdefault(e, ids)
            print(f"| {k} | {e:.0%} | {len(g)}, {int(g.won.sum())} | {r.sum():+.1f} | {r.mean() if len(g) else 0:+.1%} | {len(ids & was[e])} |")
    print(f"\n[{(time.time() - t0) / 60:.1f} min]")


if __name__ == "__main__":
    main(*sys.argv[1:4])
