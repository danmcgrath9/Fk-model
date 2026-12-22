"""Test 21: prices from one rating per horse, Pfundt's way, for harness (22 Dec 2026).

    python research/harness/bw_ratings.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

hx_ratings.py's ratings, their settings chosen on Jan to Jun 2025 and the price curve (strength and skew) fitted on Jul to Dec
2025; 2026 is scored once. Then the ratings are added to the form model as inputs. No price of any kind goes into either. Last,
stage 2 with TAB, and the bets as they could have been made at the open, after deductions (Test 20's method). Counts and scores only.
"""
import os, sys, time
from datetime import date
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, winner_ll
from bw_data import load_betwatch
from bw_live import frame, FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL, norm_track
from bw_vic import usable, stage2, STATES
import bw_scr
from tas_join import load_tas
from vic_join import load_vic
from hx_ratings import prepare, ratings, price, OUT, BASE

F = FEATS + SECT_ALL


def margins(td, base):
    """Metres beaten, Victoria and Tasmania, onto Betwatch's race and number."""
    num = lambda s: pd.to_numeric(s, errors="coerce")
    v = pd.read_csv(os.path.join(td, "vic", "data", "pj_runners.csv"), usecols=["date", "track", "race_no", "tab", "margin_m"], low_memory=False)
    t = pd.read_csv(os.path.join(td, "data", "runners.csv"), usecols=["meetDate", "venue", "raceNumber", "tabNumber", "h_margin", "h_finishPosition", "h_raceTime"], low_memory=False)
    t = t[num(t.h_finishPosition).gt(0) & num(t.h_raceTime).gt(0)]
    a = pd.concat([pd.DataFrame({"d": pd.to_datetime(v.date), "k": v.track.map(norm_track), "rn": num(v.race_no), "number": num(v.tab), "margin": num(v.margin_m)}),
                   pd.DataFrame({"d": pd.to_datetime(t.meetDate), "k": t.venue.map(norm_track), "rn": num(t.raceNumber), "number": num(t.tabNumber), "margin": num(t.h_margin)})])
    b = pd.DataFrame({"race": base.race, "d": base.date, "k": base.TRACK.astype(str).map(norm_track), "rn": num(base.race_number), "number": num(base.number)})
    m = b.merge(a.drop_duplicates(["d", "k", "rn", "number"]), on=["d", "k", "rn", "number"], how="inner")
    return m[m.margin.notna()][["race", "number", "margin"]]


def ll(p, d):
    return winner_ll(pd.Series(np.asarray(p), d.index), d.won, d.race)


def main(_bf, bw_dir, label):
    t0 = time.time()
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last")
    base = frame(bw, date(2100, 1, 1)).reset_index(drop=True); td = os.environ.get("TAS_DIR", "tas-data")
    mg = margins(td, base); P = prepare(base, mg)
    print(f"# {label}: Test 21, one rating per horse\n\n{base.race.nunique():,} races rated; metres beaten known in {mg.race.nunique():,}", flush=True)
    runs = run_features(pd.concat([load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(td), load_vic(td, bw)], ignore_index=True))
    d = add_vs(attach(base, runs)); assert len(d) == len(base)
    d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any())
    ok = usable(d).index; meta = d.loc[ok, ["race", "won", "date"]]
    pick = (meta.date >= "2025-01-01") & (meta.date < TRAIN_END); a = meta[pick]

    def best(o):
        s = o[a.index, 0]; return min((ll(price(s, a.race, l), a), l) for l in (.8, 1.0, 1.25, 1.5, 1.8, 2.2, 2.7))
    cur, tried = dict(BASE), 1; score = best(ratings(P, **cur))
    for _ in range(2):                                       # one setting at a time, twice round
        for k in ("kh", "kh2", "tau", "kd", "kt", "kb", "kz", "gap"):
            for m in (.5, 1.8):
                c = {**cur, k: cur[k] * m}; s = best(ratings(P, **c)); tried += 1
                if s < score:
                    cur, score = c, s
    print(f"settings after {tried} tries on Jan to Jun 2025: " + ", ".join(f"{k} {v:.3g}" for k, v in cur.items()) + f"; log loss {score[0]:.4f} [{(time.time() - t0) / 60:.1f} min]", flush=True)
    o = ratings(P, **cur)
    for i, c in enumerate(OUT):
        d[c] = o[:, i]
    g = d.groupby("race"); new = list(OUT)
    for c in ("rt_score", "rt_horse", "rt_driver"):
        d[f"{c}_vs"] = d[c] - g[c].transform("mean"); d[f"{c}_rank"] = g[c].rank(ascending=False, method="min"); new += [f"{c}_vs", f"{c}_rank"]
    d["rt_field"] = g.rt_horse.transform("mean"); d["rt_top_gap"] = d.rt_score - g.rt_score.transform("max"); new += ["rt_field", "rt_top_gap"]
    u = d.loc[ok]
    tr, va, te = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date >= TEST_START]
    lam, sk = min(((l, s) for l in np.arange(.6, 3.01, .1) for s in np.arange(-.3, .61, .1)), key=lambda x: ll(price(va.rt_score, va.race, *x), va))
    V, T = {}, {}
    for n, f in (("form model", F), ("form model + ratings", F + new)):
        v_, t_, m, _ = fit(tr, va, te, f, CATS); V[n], T[n] = v_, t_
        if n.endswith("ratings"):
            imp = pd.Series(m.booster_.feature_importance("gain"), index=f + CATS).sort_values(ascending=False) / 1.0
            print("ratings' share of the trees' gain {:.1%}; top inputs: ".format(imp[new].sum() / imp.sum()) + ", ".join(f"{k} {x / imp.sum():.0%}" for k, x in imp.head(6).items()))
    te = T["form model"]; te["p_rate"] = price(te.rt_score, te.race, lam, sk); te["p_both"] = T["form model + ratings"].p_model
    te["s_old"], _ = stage2(V["form model"], te, True)
    x = te.assign(p_model=te.p_both); te["s_new"], w = stage2(V["form model + ratings"], x, True)
    print(f"price curve fitted on Jul to Dec 2025: strength {lam:.1f}, skew {sk:+.1f}; stage 2 with ratings " + ", ".join(f"{k} {a:.2f}/{b:.2f}" for k, (a, b) in w.items()))
    cut = np.sort(te.date.unique())[te.date.nunique() // 2]
    print("\n## 2026 log loss (lower is better)\n\n| races | equal | ratings alone | form model | form + ratings | TAB first | with TAB: now | with TAB: + ratings |\n|---|---|---|---|---|---|---|---|")
    te["p_eq"] = 1 / te.field
    for n, i in [("all", te.race.notna()), ("- first half", te.date < cut), ("- second half", te.date >= cut)] + [(s, te.state.astype(str) == s) for s in STATES]:
        s = te[i]
        if len(s):
            print(f"| {n} ({s.race.nunique():,}) | " + " | ".join(f"{ll(s[c], s):.4f}" for c in ("p_eq", "p_rate", "p_model", "p_both", "p_tab_open", "s_old", "s_new")) + " |")
    print("\n## Are the prices honest? (2026: the price's own chance against how often they won)\n\n| our chance | ratings: runners, said, won | form + ratings: runners, said, won |\n|---|---|---|")
    e = [0, .03, .06, .1, .15, .2, .3, .4, .5, 1]
    for lo, hi in zip(e, e[1:]):
        c = []
        for p in ("p_rate", "p_both"):
            s = te[(te[p] >= lo) & (te[p] < hi)]; c.append(f"{len(s):,}, {s[p].mean():.1%}, {s.won.mean():.1%}" if len(s) else "0")
        print(f"| {lo:.0%} to {hi:.0%} | " + " | ".join(c) + " |")
    te = te.merge(bw_scr.read(bw_dir, TEST_START[:7]), on=["race", "number"], how="left"); te = te[te.late_n.notna()]
    te["bt"] = (1 / te.tab_open).groupby(te.race).transform("sum") + te.late_first
    print("\n## Bets as they could have been made at the open, after deductions\n\n| | bets, winners | ROI (95% range) | $ at $100 | ROI at TAB last | beat TAB last |\n|---|---|---|---|---|---|")
    for n, c in (("now", "s_old"), ("+ ratings", "s_new"), ("form + ratings, no TAB in it", "p_both")):
        q = te[c] * (1 - te.late_first / te.bt)
        for z in (.05, .10):
            b = te[(q * te.tab_open >= 1 + z) & (te.bt >= 1) & (te.tab_last > 1)]
            bw_scr.line(f"{n}, {z:.0%}", b, ded="late_out")
            if n == "+ ratings":
                bw_scr.line("- first half", b[b.date < cut], ded="late_out"); bw_scr.line("- second half", b[b.date >= cut], ded="late_out")
    print(f"\n[{(time.time() - t0) / 60:.1f} min]")


if __name__ == "__main__":
    main(*sys.argv[1:4])
