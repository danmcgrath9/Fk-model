"""Test 42: the live model averaged over 8 builds instead of 2 (31 Dec 2026).

    HARNESS_KEY=name python research/harness/bw_seeds.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Test 41's repeats showed the live model comes out a little different each time it is built, which moves bets in and out. Here it is built from 8 seeds, then
priced as four separate pairs (what runs live today, four times over), as two fours and as all eight. Each group's weights against TAB's price are fitted on Jul to
Dec 2025 from its own builds; 2026 is scored once.
Rule set before running: 8 builds go live only if, on 2026's races, the price with TAB's beats the four pairs' average in both halves of the year and the 95%
range of the year's gain leaves out nil. Bets are reported, not used to decide. Counts and scores only.
"""
import os, sys, time
from datetime import timedelta
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_paper, bw_scr
from bw_data import load_betwatch
from bw_live import TEST_START
from hx_data import load as load_bf
from hx_ratings import price

KEY, N = ["race", "number"], 8


def main(bf, bw_dir, label):
    t0 = time.time(); td, rq = os.environ.get("TAS_DIR", "tas-data"), os.environ.get("RQ_DIR", "rq-cache"); grown, valid = [], []
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last"); today = pd.Timestamp(bw.bw_date.max()).date() + timedelta(days=1)
    grow, weigh = bw_paper.by_race, bw_paper.stage2
    bw_paper.by_race = lambda *a: (grown.append(grow(*a)), grown[-1])[1]; bw_paper.stage2 = lambda v, t, by=False: (valid.append(v.copy()), weigh(v, t, by))[1]; bw_paper.SEEDS = N
    m = bw_paper.Paper(bw, today, td, rq, load_bf(bf)); va, te, F = valid[-1], m.te, m.X + bw_paper.CATS; assert len(grown) == 2 * N
    pv, pt = [g.predict(va[F]) for g in grown[0::2]], [g.predict(te[F]) for g in grown[1::2]]; late = bw_scr.read(bw_dir, TEST_START[:7])
    groups = [(k, tuple(range(i, i + k))) for k in (2, 4, 8) for i in range(0, N, k)]; loss, bets, rows = {}, {}, {}
    for k, g in groups:
        v = va.assign(p_model=price(np.mean([pv[i] for i in g], 0), va.race, 1.0)); _, m.w = weigh(v, v, True)
        d = m.price(te.assign(p_model=price(np.mean([pt[i] for i in g], 0), te.race, 1.0))).reset_index(drop=True); win = d[d.won == 1].drop_duplicates("race").set_index("race")
        loss[k, g] = pd.DataFrame({"tab": -np.log(win.p_s2.clip(1e-9)), "own": -np.log(win.p_model.clip(1e-9)), "date": win.date, "state": win.state.astype(str)})
        x = d.merge(late, on=KEY, how="left"); inv = (1 / x.tab_last).where(x.tab_last > 1); x["fair"] = inv / inv.groupby(x.race).transform("sum")
        bt = x.groupby("race").tab_open.transform(lambda z: (1 / z).sum()) + x.late_first; q = x.p_s2 * (1 - x.late_first / bt); ok = x.late_n.notna() & (bt >= 1) & (x.tab_last > 1)
        z = x[ok & (q * x.tab_open >= 1.10)]; r = np.where(z.won == 1, (z.tab_open - 1) * (1 - z.late_out), -1.0); bets[k, g] = set(zip(z.race, z.number))
        rows[k, g] = (len(z), int(z.won.sum()), r.sum(), r.mean(), (z.tab_open * z.fair).mean() - 1)
    print(f"\n# {label}: Test 42, more builds averaged [{(time.time() - t0) / 60:.1f} min]\n\n| builds | seeds | log loss with TAB | ours alone | 10% bets, winners | units | ROI | worth at TAB's last |\n|---|---|---|---|---|---|---|---|")
    for (k, g), x in loss.items():
        a = rows[k, g]; print(f"| {k} | {g[0]} to {g[-1]} | {x.tab.mean():.5f} | {x.own.mean():.5f} | {a[0]:,}, {a[1]:,} | {a[2]:+.1f} | {a[3]:+.2%} | {a[4]:+.1%} |")
    base = loss[2, (0, 1)]; avg = lambda k, c: sum(x[c] for (n, _), x in loss.items() if n == k) / sum(n == k for n, _ in loss); half = np.sort(base.date.unique())[base.date.nunique() // 2]
    assert all(x.index.equals(base.index) for x in loss.values())

    def gap(d, on):
        g = d[on].groupby(base.date[on]).agg(["sum", "count"]).to_numpy(); i = np.random.default_rng(0).integers(0, len(g), (4000, len(g))); s = g[i].sum(1)
        return "{:+.5f} ({:+.5f} to {:+.5f})".format(d[on].mean(), *np.percentile(s[:, 0] / s[:, 1], [2.5, 97.5]))
    print("\n| 2026 log loss against the pairs' average (95% range) | races | 4 builds, with TAB | 8 builds, with TAB | 8 builds, ours alone |\n|---|---|---|---|---|")
    for n, on in [("all", base.date.notna()), ("- first half", base.date < half), ("- second half", base.date >= half)] + [(s, base.state.eq(s)) for s in sorted(base.state.unique())]:
        print(f"| {n} | {int(on.sum()):,} | {gap(avg(4, 'tab') - avg(2, 'tab'), on)} | {gap(avg(8, 'tab') - avg(2, 'tab'), on)} | {gap(avg(8, 'own') - avg(2, 'own'), on)} |")
    for k in (2, 4):
        B = [b for (n, _), b in bets.items() if n == k]; same = [len(a & b) / len(a | b) for i, a in enumerate(B) for b in B[i + 1:]]; print(f"\nTwo models of {k} builds share {np.mean(same):.0%} of the bets either makes.")


if __name__ == "__main__":
    main(*sys.argv[1:4])
