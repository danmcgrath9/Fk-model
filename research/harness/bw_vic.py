"""Test 17: Victoria's sectionals in the model, and where a horse's sectionals should count (22 Dec 2026).

    python research/harness/bw_vic.py BETFAIR_DIR BETWATCH_DIR LABEL       (RQ_DIR; TAS_DIR = the harness-data checkout)

  A  live now: Queensland + Tasmania, a raced row carries sectionals only if that race was itself timed
  A* the same model, priced the way the live picks really price a race: any horse with timed runs behind it carries them
  B  Queensland + Tasmania, sectionals follow the horse everywhere, in training and in pricing alike (attach_asof)
  C  Queensland + Tasmania + Victoria, A's way
  D  Queensland + Tasmania + Victoria, B's way
  E  C, with stage 2 fitted separately for Victoria (added after C cost Queensland 0.003: the shared weights moved)
MODELS=A,C,E runs only those (A is always the reference).
Stage 2 is fitted separately on races with and without sectional cover, on Jul to Dec 2025. The choice between them is made on
THAT half-year's log loss; 2026 is the check. Bets: 10% edge, TAB's first price, real books only (first book 100% or
more; Test 12). Prices as the live code: the trees alone. Counts and scores only.
"""
import os, sys
from datetime import date
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, winner_ll, renorm
from bw_data import load_betwatch
from bw_live import frame, stage2_fit, apply2, FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import load_dir, run_features, attach, attach_asof, add_vs, SECT_ALL
from tas_join import load_tas
from vic_join import load_vic

F = FEATS + SECT_ALL
STATES = ["VIC", "NSW", "QLD", "WA", "SA", "TAS"]


def usable(df):
    p = df[df.res]; g = p.groupby("race")
    return p[(g.won.transform("sum") == 1) & (p.field >= 4) & g.p_tab_open.transform(lambda s: s.notna().all()) & (p.date >= "2023-01-01")]


def stage2(va, te, by_state=False):
    """by_state (model E): Victoria's covered races weigh form against TAB on their own, apart from Queensland's and Tasmania's."""
    grp = lambda d: np.where(~d["covered"].astype(bool), "none", np.where(by_state & d.state.astype(str).eq("VIC"), "VIC", "covered"))
    gv, gt = grp(va), grp(te); out = pd.Series(np.nan, te.index); w = {}
    for k in sorted(set(gv) | set(gt)):
        v = va[gv == k]; w[k] = stage2_fit(v if v.race.nunique() >= 200 else va)
        i = pd.Series(gt == k, te.index)
        if i.any():
            out[i] = np.asarray(apply2(te[i], *w[k]))
    return out, w


def roi(b):
    if not len(b):
        return "0 |  | "
    r = np.where(b.won == 1, b.tab_open - 1, -1.0); l = np.where(b.won == 1, b.tab_last - 1, -1.0)
    return f"{len(b)}, {int(b.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {l.mean():+.1%}"


def main(_bf, bw_dir, label):
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last")
    base = frame(bw, date(2100, 1, 1)).reset_index(drop=True)      # one row numbering, kept by attach and attach_asof alike
    tas_dir = os.environ.get("TAS_DIR", "tas-data")
    two = [load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(tas_dir)]; vic = load_vic(tas_dir, bw)
    r2, r3 = run_features(pd.concat(two, ignore_index=True)), run_features(pd.concat(two + [vic], ignore_index=True))
    print(f"# {label}: Test 17, Victoria's sectionals\n")

    def built(runs, asof):
        d = add_vs((attach_asof if asof else attach)(base, runs))
        d["covered"] = d.sec_cover >= 0.5 if asof else (d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any()))
        return usable(d)
    vicn = base[base.state.eq("VIC") & (base.date >= "2023-01-01")]
    k = vicn.assign(k_track=vicn.TRACK.astype(str).map(lambda t: "".join(c for c in t.upper() if c.isalpha())))
    j = k.merge(vic[["date", "track", "race_number", "tab", "rank", "name"]].rename(columns={"track": "k_track", "tab": "number"}),
                on=["date", "k_track", "race_number", "number"], how="left", suffixes=("", "_v"))
    hit = j.name.notna()
    print(f"\nVictoria in Betwatch since 2023: {len(j):,} runners, {hit.mean():.1%} matched to a sectional row; same name on "
          f"{(j.name[hit] == j.horse_name[hit].map(lambda n: ''.join(c for c in str(n).upper() if c.isalnum()))).mean():.1%}; "
          f"same winner on {((j['rank'] == 1) == (j.won == 1))[hit & j.res].mean():.1%}")
    raw = pd.read_csv(os.path.join(tas_dir, "vic", "data", "pj_runners.csv"), usecols=["horse"]).horse.astype(str)
    print(f"names in the PJ file ending in a country code: {raw.str.contains(r'(?: |[(])(?:NZ|USA|AUS)[)]?$').mean():.1%}")
    lost = j[~hit].groupby("k_track").size().sort_values(ascending=False).head(6)
    print("unmatched by track: " + ", ".join(f"{t} {n:,}" for t, n in lost.items()) + "\n")

    res, scores = {}, []
    want = os.environ.get("MODELS", "A,A*,B,C,D,E").split(",")
    sets = {k: v for k, v in {"A": (r2, False), "B": (r2, True), "C": (r3, False), "D": (r3, True)}.items() if k in want or k == "A"}
    for n, (runs, asof) in sets.items():
        d = built(runs, asof)
        tr, va = d[d.date < TRAIN_END], d[(d.date >= TRAIN_END) & (d.date < VALID_END)]
        te = d[d.date >= TEST_START]
        if n == "A" and "A*" in want:
            star = built(r2, True)
        v_, t_, m, _ = fit(tr, va, te, F, CATS)
        # stage 2 is fitted on the blend, today is priced on the trees (as the live code)
        t_["p_model"] = t_.p_tree
        t_["p"], w = stage2(v_, t_)
        vv = v_.assign(p_model=v_.p_tree); vv["p"], _ = stage2(v_, vv)
        print(f"{n}: covered races train {tr[tr['covered']].race.nunique():,}, 2026 {te[te['covered']].race.nunique():,}; stage 2 " + ", ".join(f"{g} {x[0]:.2f}/{x[1]:.2f}" for g, x in w.items()) + f"; validation log loss {winner_ll(vv.p, vv.won, vv.race):.4f}")
        assert not res or ((t_.race.to_numpy() == res["A"].race.to_numpy()).all() and (t_.number.to_numpy() == res["A"].number.to_numpy()).all())
        res[n] = t_
        if n == "C" and "E" in want:
            e = t_.copy(); e["p"], w = stage2(v_, e, True); vv["p"], _ = stage2(v_, vv, True); res["E"] = e
            print("E: stage 2 " + ", ".join(f"{g} {x[0]:.2f}/{x[1]:.2f}" for g, x in w.items()) + f"; validation log loss {winner_ll(vv.p, vv.won, vv.race):.4f}")
        if n == "A" and "A*" in want:
            s_ = star[star.date >= TEST_START].copy()
            assert s_.index.equals(t_.index) and (s_.race == t_.race).all() and (s_.number == t_.number).all()
            s_["covered"] = t_["covered"]
            for c in CATS:
                s_[c] = t_[c]
            s_["p_model"] = renorm(m.predict_proba(s_[F + CATS], num_iteration=m.best_iteration_)[:, 1], s_.race)
            s_["p"], _ = stage2(v_, s_); res["A*"] = s_
        imp = pd.Series(m.booster_.feature_importance("gain"), index=F + CATS)
        print(f"   sectional inputs' share of the trees' gain {imp[[i for i in imp.index if i.startswith('sec_')]].sum() / imp.sum():.1%}")
    names = [k for k in ("A", "A*", "B", "C", "D", "E") if k in res]
    ref = res["A"]; cut = np.sort(ref.date.unique())[ref.date.nunique() // 2]
    print("\n## 2026 log loss, stage 2 (lower is better)\n\n| races | TAB first | " + " | ".join(names) + " |\n|---|---|" + "---|" * len(names))
    rows = [("all", ref.race.notna()), ("- first half", ref.date < cut), ("- second half", ref.date >= cut)] + [(s, ref.state.astype(str) == s) for s in STATES]
    for g, i in rows:
        i = i.to_numpy()
        if i.any():
            print(f"| {g} ({ref.race[i].nunique():,}) | {winner_ll(ref.p_tab_open[i], ref.won[i], ref.race[i]):.4f} | "
                  + " | ".join(f"{winner_ll(res[n].p[i], ref.won[i], ref.race[i]):.4f}" for n in names) + " |")
    print("\n## 2026 log loss, form alone\n\n| races | " + " | ".join(names) + " |\n|---|" + "---|" * len(names))
    for g, i in rows:
        i = i.to_numpy()
        if i.any():
            print(f"| {g} | " + " | ".join(f"{winner_ll(res[n].p_model[i], ref.won[i], ref.race[i]):.4f}" for n in names) + " |")
    print("\n## Bets, 10% edge, real books only\n\n| model | races | bets, winners | ROI at TAB first (95% range) | ROI at TAB last |\n|---|---|---|---|---|")
    for n in names:
        t = res[n]; bk = (1 / t.tab_open).groupby(t.race).transform("sum")
        b = t[(t.p * t.tab_open >= 1.10) & (bk >= 1) & (t.tab_last > 1)]
        for g, x in [("all", b), ("first half", b[b.date < cut]), ("second half", b[b.date >= cut])] + [(s, b[b.state.astype(str) == s]) for s in STATES]:
            print(f"| {n} | {g} | {roi(x)} |")


if __name__ == "__main__":
    main(*sys.argv[1:4])
