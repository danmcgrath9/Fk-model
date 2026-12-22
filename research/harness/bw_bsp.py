"""Test 23: pricing Betfair's starting price (22 Dec 2026, founder: "Keep building till we have [a robust] harness model and we can
pretty much price Betfair starting price").

    python research/harness/bw_bsp.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Until now the model learnt from winners: one horse a race, mostly luck. Here it learns from the starting price: every runner's chance
in the race's BSP market, normalised (TAB's last price where Betfair has no full book). BSP is a TARGET on past races and never an
input. Two models: OURS (no price from the race) and OPEN (the same with TAB's first prices as inputs), each learnt both ways.

Scored on 2026 by winner log loss, by KL from BSP, and by how near the price lands to BSP. Bets are judged by what they won AND by
what they were WORTH: BSP's own chance x the price taken, less deductions. That takes the luck of single results out, so far fewer
bets show whether an edge is there. Counts and scores only.
"""
import os, sys, time
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_scr
from hx_data import load as load_bf
from bw_live import FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import SECT_ALL
from bw_vic import stage2, STATES
from bw_ratings import ll
from bw_better import build, by_race
from hx_ratings import price, last_chance

SEEDS = 2


def add_bsp(d, bf):
    """p_bsp: BSP chances where every starter has one; target: those, else TAB's last chances, else the winner."""
    b = bf[bf.WIN_BSP > 1][["race", "horse", "WIN_BSP"]].rename(columns={"race": "race_bw_bf", "horse": "horse_bw", "WIN_BSP": "bsp"})
    k = d[["race_bw_bf", "horse_bw"]].astype("float64").merge(b.astype("float64").drop_duplicates(["race_bw_bf", "horse_bw"]), on=["race_bw_bf", "horse_bw"], how="left")
    assert len(k) == len(d); d["bsp"] = k.bsp.to_numpy(); inv = 1 / d.bsp; g = inv.groupby(d.race); book = g.transform("sum")
    d["p_bsp"] = (inv / book).where(inv.notna().groupby(d.race).transform("all") & book.between(.9, 1.15))       # a sound BSP book is near 100%
    d["p_last"] = last_chance(d); d["target"] = d.p_bsp.fillna(d.p_last).fillna(d.won.astype(float))
    return d


def open_inputs(d):
    """TAB's first prices as inputs. Returns their names."""
    g = d.groupby("race"); d["o_log"] = np.log(d.p_tab_open); d["o_rank"] = g.tab_open.rank(method="min"); d["o_gap"] = d.o_log - d.o_log.groupby(d.race).transform("max")
    d["o_book"] = (1 / d.tab_open).groupby(d.race).transform("sum"); d["o_hours"] = d.tab_open_hours; return ["o_log", "o_rank", "o_gap", "o_book", "o_hours"]


def near(p, d):
    """KL from BSP, share of the distance from equal chances closed, and how close our price is on horses BSP had at $20 or less."""
    p = np.asarray(p); q = d.p_bsp.to_numpy(); n = d.race.nunique(); i = q > 0                # a runner nobody backed has an endless BSP: chance 0, adds 0
    kl = (q[i] * np.log(q[i] / p[i])).sum() / n; eq = (q[i] * np.log(q[i] * d.field.to_numpy()[i])).sum() / n
    s = d.bsp.to_numpy() <= 20; e = np.abs(q[s] / p[s] - 1); return kl, 1 - kl / eq, np.median(e), (e <= .2).mean()


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 23, pricing Betfair's starting price\n")
    d, ok, new, mkt, tim = build(bw_dir, label, clock); d = add_bsp(d, load_bf(bf_dir))
    OP = open_inputs(d)
    u = d.loc[ok]; tr, va, te = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date >= TEST_START]
    for n, x in (("training", tr), ("Jul to Dec 2025", va), ("2026", te)):
        z = x.drop_duplicates("race"); print(f"{n}: {len(z):,} races, full BSP book on {z.p_bsp.notna().mean():.0%}")
    A = FEATS + SECT_ALL + new + mkt + tim
    bad = {"bsp", "p_bsp", "p_last", "target", "tab_last", "won", "bw_pos", "tab_open", "p_tab_open"} & set(A + OP + CATS)
    assert not bad, bad                                                     # nothing from this race's market or result is an input
    V, T = {}, {}; sm = lambda s, x: pd.Series(price(s, x.race, 1.0), x.index); full = u[u.date < VALID_END]
    for n, f, y in (("ours, from winners", A, "won"), ("ours, from BSP", A, "target"), ("ours, from BSP, no past prices", FEATS + SECT_ALL + new + tim, "target"),
                    ("open, from winners", A + OP, "won"), ("open, from BSP", A + OP, "target")):
        X = f + CATS; pv = pt = pl = 0; rounds = []
        for s in range(SEEDS):
            m = by_race(tr, X, 3000, va, s, y); rounds.append(m.best_iteration); pv = pv + m.predict(va[X]) / SEEDS; pt = pt + m.predict(te[X]) / SEEDS
        V[n], T[n] = sm(pv, va), sm(pt, te)
        if n == "open, from BSP":
            for s in range(SEEDS):
                pl = pl + by_race(full, X, int(np.mean(rounds) * 1.1), None, s, y).predict(te[X]) / SEEDS
            V[n + ", to Dec"], T[n + ", to Dec"] = V[n], sm(pl, te)
            i = pd.Series(m.feature_importance("gain"), index=X); i = i / i.sum(); print("what the open model uses: " + ", ".join(f"{k} {i[c].sum():.0%}" for k, c in (("TAB first", OP), ("ratings", new), ("past market", mkt), ("times", tim), ("form", FEATS + CATS), ("sectionals", SECT_ALL))))
        print(f"{n}: rounds {rounds} {clock()}", flush=True)
    for n in ("ours, from winners", "ours, from BSP", "ours, from BSP, no past prices"):
        v = va.assign(p_model=V[n]); V[n + " + TAB"], w = stage2(v, v, True); T[n + " + TAB"], _ = stage2(v, te.assign(p_model=T[n]), True)
    V["TAB first"], T["TAB first"], V["TAB last"], T["TAB last"] = va.p_tab_open, te.p_tab_open, va.p_last, te.p_last
    cut = np.sort(te.date.unique())[te.date.nunique() // 2]; h = te.date < cut
    has = lambda x: x.p_bsp.notna() & x.p_last.notna().groupby(x.race).transform("all"); i, iv = has(te), has(va)
    print(f"\n## How close to BSP? 2026, {te[i].race.nunique():,} races with a full BSP book (BSP's own log loss {ll(te.p_bsp[i], te[i]):.4f}, equal chances {ll(1 / te.field[i], te[i]):.4f})\n\n"
          "| price | Jul to Dec 2025: closed | 2026 log loss | KL from BSP | gap closed | first half | second half | typical miss, BSP to $20 | within 20% of BSP |\n|---|---|---|---|---|---|---|---|---|")
    order = sorted(T, key=lambda n: near(T[n][i], te[i])[0])
    for n in order:
        k = near(T[n][i], te[i]); print(f"| {n} | {near(V[n][iv], va[iv])[1]:.1%} | {ll(T[n][i], te[i]):.4f} | {k[0]:.4f} | {k[1]:.1%} | {near(T[n][i & h], te[i & h])[1]:.1%} | {near(T[n][i & ~h], te[i & ~h])[1]:.1%} | {k[2]:.0%} | {k[3]:.0%} |")
    print("\n| gap to BSP closed, by state | " + " | ".join(STATES) + " |\n|" + "---|" * (len(STATES) + 1))
    for n in order:
        print(f"| {n} | " + " | ".join(f"{near(T[n][j], te[j])[1]:.1%}" if j.any() else "" for j in (i & (te.state.astype(str) == s) for s in STATES)) + " |")
    x = te.merge(bw_scr.read(bw_dir, TEST_START[:7]), on=["race", "number"], how="left").set_index(te.index); x["bt"] = (1 / x.tab_open).groupby(x.race).transform("sum") + x.late_first
    x["worth"] = x.p_bsp * (1 + (x.tab_open - 1) * (1 - x.late_out)) - 1; x["worth1"] = x.p_bsp * (1 + (x.t1 - 1) * (1 - x.late_out)) - 1
    print("\n## Bets as they could have been made at TAB's open, 2026. WORTH = by BSP's chance, after deductions\n\n| | bets, winners | what they returned | worth (95% range) | first half | second half | worth 1 min later | shorter at BSP |\n|---|---|---|---|---|---|---|---|")
    al = x.late_n.notna() & (x.bt >= 1) & (x.tab_last > 1)
    y = x[al & x.worth.notna()]; print(f"| every runner | {len(y):,}, {int(y.won.sum()):,} | {np.where(y.won == 1, (y.tab_open - 1) * (1 - y.late_out), -1).mean():+.1%} | {y.worth.mean():+.1%} | | | {y.worth1.mean():+.1%} | {(y.bsp < y.tab_open).mean():.0%} |")
    for n in [k for k in order if k.startswith("open") or k.endswith("+ TAB")]:
        q = T[n] * (1 - x.late_first / x.bt)
        for e in (0, .05, .10, .15):
            b = x[al & (q * x.tab_open >= 1 + e)]; w = b[b.worth.notna()]
            if len(w) < 5:
                continue
            r = np.where(b.won == 1, (b.tab_open - 1) * (1 - b.late_out), -1.0); se = 1.96 * w.worth.std() / len(w) ** .5
            print(f"| {n}, {e:.0%} | {len(b):,}, {int(b.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {w.worth.mean():+.1%} (+/-{se:.1%}) | {w.worth[w.date < cut].mean():+.1%} | {w.worth[w.date >= cut].mean():+.1%} | {w.worth1.mean():+.1%} | {(w.bsp < w.tab_open).mean():.0%} |")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
