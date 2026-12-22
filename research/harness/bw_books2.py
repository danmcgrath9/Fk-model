"""Test 19: what a delay costs, and whether TAB prices Sportsbet and Ladbrokes better than they price themselves (22 Dec 2026).

    python research/harness/bw_books2.py BETFAIR_DIR BETWATCH_DIR LABEL        (RQ_DIR; TAS_DIR = the harness-data checkout)

1. The LIVE rule after a delay: picks are chosen at TAB's first price (10% edge, real book) and bet at TAB's price some minutes
   later only if it is still between our minimum (1.1 x fair) and maximum (under 1.25 x first). Test 18 instead re-chose
   horses at the later price, which lets in the ones TAB had since pushed out.
2. The other way round: TAB opens about two hours before Sportsbet and Ladbrokes (Test 18). OPEN2 = the moment the book has
   its whole field up, at least 10 minutes after TAB and 10 before the start. The chance = form^a x (TAB's price at OPEN2)^b,
   fitted on Jul to Dec 2025; bet the BOOK's price showing 1 minute after OPEN2 where it clears the edge. "Beat its last" =
   against that book's own last price before the start. Nothing after OPEN2 goes into the chance.
Real TAB books only. Betwatch's times. Counts and scores only.
"""
import gzip, json, os, sys
from datetime import date
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, winner_ll
from bw_data import load_betwatch
from bw_live import frame, FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL
from bw_vic import usable, stage2, STATES
from bw_books import BOOKS, secs, series, at, share, clogit, apply
from tas_join import load_tas
from vic_join import load_vic

F = FEATS + SECT_ALL
MIN_V = 150
DELAY = [0, .5, 1, 2, 3, 5, 10, 15, 30]


def read(d, since):
    rows = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json.gz") or name.rsplit("_", 1)[-1][:7] < since:
            continue
        for r in json.load(gzip.open(os.path.join(d, name), "rt", encoding="utf-8")).get("races") or []:
            live = [x for x in r.get("runners") or [] if not x.get("scratched")]
            tab = [series(x, "Tab") for x in live]; st = secs(r.get("start"))
            if not live or st is None or any(not t[0] for t in tab):
                continue
            t0 = max(t[0][0] for t in tab)
            if t0 >= st:
                continue
            x = {"race": r["id"]}; oth = {}
            for k, b in BOOKS.items():
                v = [series(ru, b) for ru in live]; o = max(s[0][0] for s in v) if all(s[0] for s in v) else np.inf
                oth[k] = (v, o if t0 + 600 <= o <= st - 600 else None)
            for i, ru in enumerate(live):
                y = dict(x, number=pd.to_numeric(ru.get("number"), errors="coerce"), **{f"d{m}": at(tab[i], t0 + 60 * m) for m in DELAY})
                for k, (v, o) in oth.items():
                    if o:
                        y.update({f"{k}_tab": at(tab[i], o), f"{k}_0": at(v[i], o), f"{k}_1": at(v[i], o + 60), f"{k}_last": at(v[i], st),
                                  f"{k}_tab1": at(tab[i], o + 60), f"{k}_wait": (st - o) / 3600})
                rows.append(y)
    return pd.DataFrame(rows).drop_duplicates(["race", "number"], keep="last")


def line(n, b, px, last):
    if not len(b):
        print(f"| {n} | 0 | | | | |"); return
    r = np.where(b.won == 1, b[px] - 1, -1.0); l = np.where(b.won == 1, b[last] - 1, -1.0)
    print(f"| {n} | {len(b)}, {int(b.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {100 * r.sum():+,.0f} | {np.nanmean(l):+.1%} | {(b[last] < b[px]).mean():.0%} |")


def main(_bf, bw_dir, label):
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last")
    base = frame(bw, date(2100, 1, 1)).reset_index(drop=True); td = os.environ.get("TAS_DIR", "tas-data")
    runs = run_features(pd.concat([load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(td), load_vic(td, bw)], ignore_index=True))
    d = add_vs(attach(base, runs)); d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any()); d = usable(d)
    va, te = d[(d.date >= TRAIN_END) & (d.date < VALID_END)], d[d.date >= TEST_START]
    va, te, _, _ = fit(d[d.date < TRAIN_END], va, te, F, CATS)
    te["now"], _ = stage2(va, te, True); bk = read(bw_dir, TRAIN_END[:7])
    va, te = (x.merge(bk, on=["race", "number"], how="left") for x in (va, te))
    for x in (va, te):
        x["book0"] = (1 / x.tab_open).groupby(x.race).transform("sum")
    cut = np.sort(te.date.unique())[te.date.nunique() // 2]; H = "| bets, winners | ROI (95% range) | $ at $100 | ROI at last price | beat last |\n|---|---|---|---|---|---|"
    print(f"# {label}: Test 19\n\n## The live rule after a delay (2026, 10% edge at TAB's first price)\n\n| minutes after open " + H)
    p = te[(te.book0 >= 1) & (te.tab_last > 1) & (te.now * te.tab_open >= 1.10) & te.d0.notna()].copy()
    lo, hi = np.ceil(110 / p.now) / 100, np.floor(125 * p.tab_open - 1e-6) / 100
    for m in DELAY:
        c = f"d{m}"; line(f"{m:g}", p[(p[c] >= lo - 1e-9) & (p[c] <= hi)], c, "tab_last")
    b = p[(p.d1 >= lo - 1e-9) & (p.d1 <= hi)]
    for s in STATES:
        line(f"1, {s}", b[b.state.astype(str) == s], "d1", "tab_last")
    line("1, first half", b[b.date < cut], "d1", "tab_last"); line("1, second half", b[b.date >= cut], "d1", "tab_last")
    print("\nof the picks at TAB's first price: " + ", ".join(f"after {m:g} min {(p[f'd{m}'] < p.tab_open).mean():.0%} shorter, {(p[f'd{m}'] > p.tab_open).mean():.0%} longer" for m in (1, 5, 15)))
    for k, nm in BOOKS.items():
        print(f"\n## {nm}'s open, priced by TAB two hours in\n")
        z = []
        for x in (va, te):
            y = x[x.book0 >= 1].copy(); y["pt"], y["pb"] = share(y[f"{k}_tab"], y.race), share(y[f"{k}_0"], y.race)
            y["plast"] = share(y.tab_last, y.race); z.append(y[y.pt.notna() & y.pb.notna()])
        v, t = z
        if v.race.nunique() < MIN_V or not len(t):
            print("too few races"); continue
        w = clogit(v, ["p_model", "pt"]); t["p"] = np.asarray(apply(t, ["p_model", "pt"], w))
        w3 = clogit(v, ["p_model", "pt", "pb"]); t["p3"] = np.asarray(apply(t, ["p_model", "pt", "pb"], w3))
        g = lambda c: f"{winner_ll(t[c], t.won, t.race):.4f}"
        print(f"{t.race.nunique():,} races in 2026 ({t.race.nunique() / te.race.nunique():.0%}); opens {t.drop_duplicates('race')[f'{k}_wait'].median():.1f} hours before the start (median); its opening book "
              f"{(1 / t[f'{k}_0']).groupby(t.race).sum().median():.0%}, TAB's then {(1 / t[f'{k}_tab']).groupby(t.race).sum().median():.0%}")
        print(f"log loss: {nm} at its open {g('pb')}, TAB at that moment {g('pt')}, form + TAB {g('p')} (weights {w[0]:.2f}/{w[1]:.2f}), all three {g('p3')} "
              f"({w3[0]:.2f}/{w3[1]:.2f}/{w3[2]:.2f}), TAB last {g('plast')}\n\n| edge, bet at " + nm + " 1 minute after its open " + H)
        px, la = f"{k}_1", f"{k}_last"; t = t[t[la] > 1]
        for e in (.02, .05, .10, .15, .20):
            line(f"form + TAB, {e:.0%}", t[t.p * t[px] >= 1 + e], px, la)
        b = t[t.p * t[px] >= 1.05]
        line("- 5%, first half", b[b.date < cut], px, la); line("- 5%, second half", b[b.date >= cut], px, la)
        for s in STATES:
            line(f"- 5%, {s}", b[b.state.astype(str) == s], px, la)
        for e in (.05, .10):
            line(f"all three, {e:.0%}", t[t.p3 * t[px] >= 1 + e], px, la)
        line("every runner", t, px, la)
        u = t[(t.p * t[px] >= 1.05)]
        print(f"\nof those 5% bets, {nm} was paying more than TAB on {(u[px] > u[f'{k}_tab1']).mean():.0%}; median price {u[px].median():.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
