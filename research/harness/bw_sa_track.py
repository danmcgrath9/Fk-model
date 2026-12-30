"""The SA version of the paper model tracked on races it has never seen (Test 41's follow-up, 31 Dec 2026). PAPER ONLY: nothing here can send an order.

    HARNESS_KEY=name python research/harness/bw_sa_track.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Test 41 left SA's sectionals out of the live model, and the idea of using them for SA's races only came after 2026 was seen, so it is judged on SA races from
31 December 2026 on. Everything is frozen as Test 41 had it: trees on races before 2026, SA's own weights 0.50/0.65. Both versions price the same races at TAB's
first price. The line for 2026 up to 30 December is a check: it has to come out as Test 41 did. A race is priced from the SA meetings in the tables before its
date, even one typed in later, so a slow table makes this kinder than live. Counts and scores only.
"""
import hashlib, os, sys
from datetime import timedelta
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_paper, bw_scr
from bw_data import load_betwatch
from bw_live import apply2, stage2_fit, TEST_START
from bw_ratings import ll
from bw_sa2 import with_sa, KEY
from hx_data import load as load_bf
from sa_join import load_sa

W, START = (0.50, 0.65), pd.Timestamp("2026-12-31")


def finger(a):
    """Eight letters that change if any number does (to 9 places): two runs on the same data have to print the same ones."""
    return hashlib.md5(np.round(pd.DataFrame(a).to_numpy(dtype=float, na_value=np.nan), 9).tobytes()).hexdigest()[:8]


def main(bf, bw_dir, label):
    td, rq = os.environ.get("TAS_DIR", "tas-data"), os.environ.get("RQ_DIR", "rq-cache")
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last"); last = pd.Timestamp(bw.bw_date.max()); T, seen = {}, []; real = bw_paper.stage2
    bw_paper.stage2 = lambda v, t, by=False: (seen.append(v.copy()), real(v, t, by))[1]
    for n in ("now", "with SA"):
        if n == "with SA":
            sa, mg = load_sa(td, bw); with_sa(sa, mg)
        m = bw_paper.Paper(bw, last.date() + timedelta(days=1), td, rq, load_bf(bf)); x = m.price(m.te.assign(p_model=m.chances(m.te))); T[n] = x[x.state.astype(str).eq("SA")].copy()
        z, q = m.te.sort_values(KEY), T[n][T[n].covered.astype(bool)]; v = seen[-1]; v = v[v.state.astype(str).eq("SA") & v.covered.astype(bool)]
        print(f"{n}: inputs {finger(z[m.X].apply(pd.to_numeric, errors='coerce'))}, our chances {finger(m.chances(z))}" + ("" if q.empty or v.empty else f"; SA timed: ours alone {ll(q.p_model, q):.4f}, with TAB at the shared weights {ll(q.p_s2, q):.4f}, "
              f"at {W} {ll(apply2(q, *W), q):.4f}; own weights fitted again {stage2_fit(v)}"), flush=True)
    c = T["with SA"]; i = c.covered.astype(bool); c.loc[i, "p_s2"] = np.asarray(apply2(c[i], *W)); timed = set(c[i].race); late = bw_scr.read(bw_dir, TEST_START[:7])
    print(f"\n# {label}: SA's sectionals on SA's races only, paper\n\nBetwatch to {last:%Y-%m-%d}; SA's tables to {sa.date.max():%Y-%m-%d}\n\n| races | version | races, timed | log loss (TAB first) | edge | bets, winners | units | ROI | worth at TAB's last |\n|---|---|---|---|---|---|---|---|---|")
    for g, f in (("2026 to 30 Dec (check)", lambda d: d.date < START), ("from 31 Dec 2026 (new)", lambda d: d.date >= START)):
        for n, d in T.items():
            d = d[f(d) & d.race.isin(timed)]
            if d.empty:
                print(f"| {g} | {n} | 0 | | | | | | |"); continue
            x = d.merge(late, on=KEY, how="left"); inv = (1 / x.tab_last).where(x.tab_last > 1); x["fair"] = inv / inv.groupby(x.race).transform("sum")
            bt = x.groupby("race").tab_open.transform(lambda z: (1 / z).sum()) + x.late_first; q = x.p_s2 * (1 - x.late_first / bt); ok = x.late_n.notna() & (bt >= 1) & (x.tab_last > 1)
            for e in (.10, .05):
                z = x[ok & (q * x.tab_open >= 1 + e)]; r = np.where(z.won == 1, (z.tab_open - 1) * (1 - z.late_out), -1.0)
                print(f"| {g} | {n} | {d.race.nunique():,} | {ll(d.p_s2, d):.4f} ({ll(d.p_tab_open, d):.4f}) | {e:.0%} | {len(z)}, {int(z.won.sum())} | {r.sum():+.1f} | " + (f"{r.mean():+.1%} | {(z.tab_open * z.fair).mean() - 1:+.1%} |" if len(z) else "| |"))


if __name__ == "__main__":
    main(*sys.argv[1:4])
