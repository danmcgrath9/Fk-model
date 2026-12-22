"""Test 24: pricing Betfair's starting price as the jump gets nearer (22 Dec 2026, founder: "Keep going").

    python research/harness/bw_late.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Test 23's model at 2 hours, 30, 10, 5 and 2 minutes before the scheduled start. It then also sees what TAB, Sportsbet and Ladbrokes show
at that moment, how each has moved, and where they differ. Nothing after the moment is an input. Learnt from BSP on past races; the
market rating now learns from BSP too (TAB's last where Betfair has no full book). A runner scratched after the moment was still in the
prices: its share is left out of our chances and a bet carries the deduction (as Test 20).

Bets: TAB's price, or the best of the three, shown ONE MINUTE after the moment, where our chance x the price AT the moment clears the edge.
WORTH = BSP's chance x the price taken, less deductions. Betwatch's times: a book it was slow to read looks late, so a gap between books
that lasts under a minute is not a bet anyone could make. Counts and scores only.
"""
import gzip, json, os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_data import load as load_bf
from bw_live import FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import SECT_ALL
from bw_vic import STATES
from bw_ratings import ll
from bw_better import build, by_race
from bw_books import secs, series, at
from bw_bsp import add_bsp, near, open_inputs
from hx_ratings import price, last_chance

SEEDS, MOMENTS = 2, [120, 30, 10, 5, 2]
BK = {"tb": "Tab", "sb": "Sportsbet", "lb": "Ladbrokes"}


def snaps(d, minutes):
    """Every book's price on every starter at each moment (rows: race, number, m), TAB's last hour, and later scratchings."""
    rows = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json.gz") or name.rsplit("_", 1)[-1][:7] < "2023-01":
            continue
        for r in json.load(gzip.open(os.path.join(d, name), "rt", encoding="utf-8")).get("races") or []:
            st = secs(r.get("start")); ru = r.get("runners") or []; live = [x for x in ru if not x.get("scratched")]
            if st is None or not live:
                continue
            S = [{k: series(x, b) for k, b in BK.items()} for x in live]; gone = [(series(x, "Tab"), secs(x.get("scratched"))) for x in ru if x.get("scratched")]
            for m in minutes:
                t = st - 60 * m
                late = [at(s, t) for s, w in gone if (w is None or w > t)]; late = sum(1 / p for p in late if p == p)
                for x, s in zip(live, S):
                    y = {"race": r["id"], "number": pd.to_numeric(x.get("number"), errors="coerce"), "m": m, "late": late, "tb_h": at(s["tb"], t - 3600), "tb_n": sum(a <= t for a in s["tb"][0])}
                    for k in BK:
                        y[k] = at(s[k], t); y[k + "0"] = s[k][1][0] if s[k][0] and s[k][0][0] <= t else np.nan; y[k + "1"] = at(s[k], t + 60)
                    rows.append(y)
    return pd.DataFrame(rows).drop_duplicates(["race", "number", "m"], keep="last")


def inputs(x):
    """Snapshot inputs for one moment; x has the field's rows only. Returns their names."""
    def share(p):
        i = (1 / p).where(p > 1); ok = i.notna().groupby(x.race).transform("all"); return (i / i.groupby(x.race).transform("sum")).where(ok), (i.groupby(x.race).transform("sum")).where(ok)
    new = []
    for k in BK:
        p, b = share(x[k]); q, _ = share(x[k + "0"]); x[f"q_{k}"] = p; x[f"s_{k}"], x[f"s_{k}_book"], x[f"s_{k}_move"] = np.log(p), b, np.log(p / q); new += [f"s_{k}", f"s_{k}_book", f"s_{k}_move"]
    h, _ = share(x.tb_h); x["s_tb_hour"] = np.log(x.q_tb / h); L = x[[f"s_{k}" for k in BK]]
    x["s_mean"] = L.mean(axis=1); x["s_apart"] = L.max(axis=1) - L.min(axis=1); x["s_tb_vs"] = x.s_tb - x.s_mean; x["s_rank"] = x.s_mean.groupby(x.race).rank(ascending=False, method="min")
    x["s_top"] = x.s_mean - x.s_mean.groupby(x.race).transform("max"); x["s_n"] = x.tb_n
    x["p_all"] = np.exp(x.s_mean); x["p_all"] = x.p_all / x.p_all.groupby(x.race).transform("sum")
    return new + ["s_tb_hour", "s_mean", "s_apart", "s_tb_vs", "s_rank", "s_top", "s_n"]


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 24, pricing BSP nearer the jump\n"); bf = load_bf(bf_dir)
    def closing(base):
        z = add_bsp(base[["race", "race_bw_bf", "horse_bw", "tab_last", "won"]].copy(), bf); return z.p_bsp.clip(lower=1e-4).fillna(z.p_last)      # two endless BSPs in a race were 0 / 0: the first run's market rating went blank
    d, ok, new, mkt, tim = build(bw_dir, label, clock, closing); d = add_bsp(d, bf); u = d.loc[ok]; A = FEATS + SECT_ALL + new + mkt + tim
    s = snaps(bw_dir, MOMENTS); print(f"{len(s):,} runner moments read {clock()}", flush=True)
    sm = lambda v, x: pd.Series(price(v, x.race, 1.0), x.index); R, B = [], []

    def learn(u, f, n):
        tr, va, te = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date >= TEST_START]; X = f + CATS; pv = pt = 0; rounds = []
        for k in range(SEEDS):
            m = by_race(tr, X, 3000, va, k, "target"); rounds.append(m.best_iteration); pv = pv + m.predict(va[X]) / SEEDS; pt = pt + m.predict(te[X]) / SEEDS
        i = pd.Series(m.feature_importance("gain"), index=X); i = i / i.sum()
        print(f"{n}: {tr.race.nunique():,} / {va.race.nunique():,} / {te.race.nunique():,} races, rounds {rounds}, prices {i[[c for c in X if c.startswith('s_')]].sum():.0%} of what it uses {clock()}", flush=True)
        return va, te, sm(pv, va), sm(pt, te)

    def score(n, va, te, pv, pt):
        a, b = va.p_bsp.notna(), te.p_bsp.notna(); cut = np.sort(te.date.unique())[te.date.nunique() // 2]; h = te.date < cut
        k = near(pt[b], te[b]); R.append(f"| {n} | {te[b].race.nunique():,} | {near(pv[a], va[a])[1]:.1%} | {ll(pt[b], te[b]):.4f} | {k[1]:.1%} | {near(pt[b & h], te[b & h])[1]:.1%} | {near(pt[b & ~h], te[b & ~h])[1]:.1%} | {k[2]:.0%} | {k[3]:.0%} |")
    va, te, pv, pt = learn(u, A, "before any price"); score("ours, before any price", va, te, pv, pt)
    op = u.copy(); O = open_inputs(op); va, te, pv, pt = learn(op, A + O, "TAB's open"); score("TAB's open: **model**", va, te, pv, pt); score("TAB's open: TAB", va, te, va.p_tab_open, te.p_tab_open)
    for m in MOMENTS:
        x = u.merge(s[s.m == m], on=["race", "number"], how="inner"); x = x[x.tb.notna().groupby(x.race).transform("all") & (x.groupby("race").race.transform("size") == x.field)].reset_index(drop=True)
        new_s = inputs(x); bad = {"bsp", "p_bsp", "p_last", "target", "won", "tb1", "sb1", "lb1", "tab_last"} & set(A + new_s); assert not bad, bad
        va, te, pv, pt = learn(x, A + new_s, f"{m} minutes"); score(f"{m} min: **model**", va, te, pv, pt)
        for n, c in (("TAB", "q_tb"), ("three books averaged", "p_all")):
            i, j = va[c].notna().groupby(va.race).transform("all"), te[c].notna().groupby(te.race).transform("all"); score(f"{m} min: {n}", va[i], te[j], va[c][i], te[c][j])
        cut = np.sort(te.date.unique())[te.date.nunique() // 2]; te = te.assign(p=pt); bt = (1 / te.tb).groupby(te.race).transform("sum") + te.late; te["q"] = te.p * (1 - te.late / bt)
        cap = te.tb <= 15
        for who, now, then in (("TAB", ["tb"], ["tb1"]), ("TAB $15 or less", ["tb"], ["tb1"]), ("best of three", ["tb", "sb", "lb"], ["tb1", "sb1", "lb1"]), ("best of three $15 or less", ["tb", "sb", "lb"], ["tb1", "sb1", "lb1"])):
            a = te[now].max(axis=1); w = te[now].fillna(0).to_numpy().argmax(1); take = te[then].to_numpy()[np.arange(len(te)), w]            # the SAME book a minute later
            for e in (.05, .10):
                k = (te.q * a >= 1 + e) & (te.q * take >= 1.0) & (bt >= 1) & (cap if "$15" in who else True); y = te[k & te.p_bsp.notna()]; got = pd.Series(take, te.index)[y.index]
                if len(y) < 5:
                    B.append(f"| {m} min, {who}, {e:.0%} | {len(y)} | | | | | |"); continue
                back = 1 + (got - 1) * (1 - y.late.clip(upper=.95)); worth = y.p_bsp * back - 1; r = np.where(y.won == 1, back - 1, -1.0)
                B.append(f"| {m} min, {who}, {e:.0%} | {len(y):,}, {int(y.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {worth.mean():+.1%} (+/-{1.96 * worth.std() / len(y) ** .5:.1%}) | {worth[y.date < cut].mean():+.1%} | {worth[y.date >= cut].mean():+.1%} | {(y.bsp < got).mean():.0%} |")
    print("\n## How close to BSP? 2026 races with a full BSP book\n\n| price | races | Jul to Dec 2025: closed | 2026 log loss | gap to BSP closed | first half | second half | typical miss, BSP to $20 | within 20% of BSP |\n|---|---|---|---|---|---|---|---|---|\n" + "\n".join(R))
    print("\n## Bets, 2026: the price one minute after the moment, deductions counted\n\n| | bets, winners | returned (95% range) | WORTH at BSP (95% range) | first half | second half | shorter at BSP |\n|---|---|---|---|---|---|---|\n" + "\n".join(B)); print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
