"""Test 18: do Sportsbet's and Ladbrokes' prices tell us when TAB opens wrong? (22 Dec 2026, founder: "we seriously can't
get any better?")

    python research/harness/bw_books.py BETFAIR_DIR BETWATCH_DIR LABEL        (RQ_DIR; TAS_DIR = the harness-data checkout)

Betwatch keeps every price change at TAB, Sportsbet and Ladbrokes with its time. OPEN = the moment TAB first has a price on
every runner: the first moment our picks can exist. At that moment each other book's latest price is read (its whole field
must be up), and the winner's chance is fitted as form^a x TAB^b x Sportsbet^c x Ladbrokes^d over the race, on Jul to Dec 2025
only, separately for each set of books that is up. Scored on 2026. Nothing later than OPEN is used in the price.

Bets are settled at the TAB price showing 1 minute AFTER open, and skipped if by then it no longer clears the edge: what a fast
run could get, not the first price. Real books only (TAB's first book 100% or more). Times are Betwatch's, so a book it was
slow to read looks late. Counts and scores only.
"""
import gzip, json, os, sys
from bisect import bisect_right
from datetime import date, datetime
import numpy as np, pandas as pd
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, winner_ll, renorm
from bw_data import load_betwatch
from bw_live import frame, FEATS, CATS, TRAIN_END, VALID_END, TEST_START
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL
from bw_vic import usable, stage2, STATES
from tas_join import load_tas
from vic_join import load_vic

BOOKS = {"sb": "Sportsbet", "lb": "Ladbrokes"}
F = FEATS + SECT_ALL
MIN_V, MIN_T = 150, 50      # fewest races to fit the weights on, and to score


def secs(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def series(ru, book):
    fl = (((ru.get("books") or {}).get(book) or {}).get("flucs")) or []
    x = [(secs(t), float(p)) for p, t in fl if p and float(p) > 1]
    x = sorted(y for y in x if y[0] is not None)
    return [a for a, _ in x], [b for _, b in x]


def at(s, t):
    i = bisect_right(s[0], t)
    return s[1][i - 1] if i else np.nan


def read_books(d, since):
    rows = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json.gz") or name.rsplit("_", 1)[-1][:7] < since:
            continue
        for r in json.load(gzip.open(os.path.join(d, name), "rt", encoding="utf-8")).get("races") or []:
            live = [ru for ru in r.get("runners") or [] if not ru.get("scratched")]
            tab = [series(ru, "Tab") for ru in live]
            st = secs(r.get("start"))
            if not live or st is None or any(not t[0] for t in tab):
                continue
            t0 = max(t[0][0] for t in tab)
            if t0 >= st:
                continue
            oth = {k: [series(ru, b) for ru in live] for k, b in BOOKS.items()}
            first = {k: max(s[0][0] for s in v) if all(s[0] for s in v) else np.nan for k, v in oth.items()}
            for i, ru in enumerate(live):
                rows.append({"race": r["id"], "number": pd.to_numeric(ru.get("number"), errors="coerce"), "open_h": (st - t0) / 3600,
                             "t1": at(tab[i], t0 + 60), "t5": at(tab[i], t0 + 300), "t15": at(tab[i], t0 + 900), "t0": at(tab[i], t0),
                             **{k: at(oth[k][i], t0) for k in BOOKS}, **{f"{k}1": at(oth[k][i], t0 + 60) for k in BOOKS},
                             **{f"{k}_lead": (t0 - first[k]) / 60 for k in BOOKS}})
    return pd.DataFrame(rows).drop_duplicates(["race", "number"], keep="last")


def share(px, race):
    """A book's prices as chances; blank unless it has the whole field up."""
    inv = (1 / px).where(px > 1)
    return (inv / inv.groupby(race).transform("sum")).where(inv.notna().groupby(race).transform("all"))


def clogit(d, cols):
    """Weights on log chances that make the winners likeliest (one race = one choice)."""
    X = np.log(d[cols].clip(1e-5).to_numpy()); r = pd.factorize(d.race)[0]; w = d.won.to_numpy() == 1; n = r.max() + 1

    def f(b):
        s = X @ b; m = np.full(n, -np.inf); np.maximum.at(m, r, s); e = np.exp(s - m[r]); z = np.bincount(r, e, n); p = e / z[r]
        g = X[w].sum(0) - (p[:, None] * X).sum(0)
        return -(np.log(p[w]).sum()) / n + 1e-3 * (b ** 2).sum(), -g / n + 2e-3 * b
    return minimize(f, np.full(len(cols), 1 / len(cols)), jac=True, method="BFGS").x


def apply(d, cols, b):
    return renorm(np.exp(np.log(d[cols].clip(1e-5).to_numpy()) @ b), d.race)


def bets_line(n, b, px):
    if not len(b):
        print(f"| {n} | 0 | | | |"); return
    r = np.where(b.won == 1, b[px] - 1, -1.0); l = np.where(b.won == 1, b.tab_last - 1, -1.0)
    print(f"| {n} | {len(b)}, {int(b.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {l.mean():+.1%} | {(b.tab_last < b[px]).mean():.0%} |")


def main(_bf, bw_dir, label):
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last")
    base = frame(bw, date(2100, 1, 1)).reset_index(drop=True); td = os.environ.get("TAS_DIR", "tas-data")
    runs = run_features(pd.concat([load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(td), load_vic(td, bw)], ignore_index=True))
    d = add_vs(attach(base, runs)); d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any()); d = usable(d)
    va, te = d[(d.date >= TRAIN_END) & (d.date < VALID_END)], d[d.date >= TEST_START]
    va, te, _, _ = fit(d[d.date < TRAIN_END], va, te, F, CATS)
    va["now"], _ = stage2(va, va, True); te["now"], _ = stage2(va, te, True)          # the Victoria model (Test 17, E)
    bk = read_books(bw_dir, TRAIN_END[:7])
    print(f"# {label}: Test 18, the other bookmakers at TAB's open\n")
    out = []
    for x in (va, te):
        n = len(x); x = x.merge(bk, on=["race", "number"], how="left"); assert len(x) == n
        x["book0"] = (1 / x.tab_open).groupby(x.race).transform("sum")
        for k in ("sb", "lb"):
            x[f"p_{k}"] = share(x[k], x.race)
        x["p_last"], x["p_t0"] = share(x.tab_last, x.race), share(x.t0, x.race)
        x["pat"] = np.select([x.p_sb.notna() & x.p_lb.notna(), x.p_sb.notna(), x.p_lb.notna()], ["both up", "Sportsbet only", "Ladbrokes only"], "TAB first")
        out.append(x[x.t0.notna().groupby(x.race).transform("all")])
    va, te = out
    q = te.drop_duplicates("race")
    print("## Who is up when TAB opens? (2026)\n\n| races | " + " | ".join(["n", "both up", "Sportsbet only", "Ladbrokes only", "TAB first"]) + " |\n|---|---|---|---|---|---|")
    for g, s in [("all", q)] + [(z, q[q.state.astype(str) == z]) for z in STATES] + [("real books", q[q.book0 >= 1]), ("placeholder books", q[q.book0 < 1])]:
        if len(s):
            print(f"| {g} | {len(s):,} | " + " | ".join(f"{(s.pat == p).mean():.0%}" for p in ("both up", "Sportsbet only", "Ladbrokes only", "TAB first")) + " |")
    for k, b in BOOKS.items():
        l = q[f"{k}_lead"].dropna(); l5 = l.quantile([.1, .25, .5, .75, .9]).round(0).astype(int).tolist() if len(l) else []
        print(f"\n{b}: whole field priced in {len(l) / len(q):.0%} of races; minutes ahead of TAB (minus = behind), 10th to 90th percentile {l5}")
    print("\n## 2026 log loss (lower is better) and the fitted weights\n\n| at TAB's open | races | TAB first | our price now | Sportsbet | Ladbrokes | everything | without form | TAB last | weights form/TAB/others |\n" + "|---|" * 1 + "---|" * 9)
    te["p_all"] = te.now; keep = {}
    for p, oth in (("both up", ["p_sb", "p_lb"]), ("Sportsbet only", ["p_sb"]), ("Ladbrokes only", ["p_lb"]), ("TAB first", [])):
        v, t = va[va.pat == p], te[te.pat == p]
        if v.race.nunique() < MIN_V or t.race.nunique() < MIN_T or not oth:
            if t.race.nunique():
                print(f"| {p} | {t.race.nunique():,} | {winner_ll(t.p_tab_open, t.won, t.race):.4f} | {winner_ll(t.now, t.won, t.race):.4f} | | | (our price now) | | {winner_ll(t.p_last, t.won, t.race):.4f} | |")
            continue
        cols = ["p_model", "p_t0"] + oth; b = clogit(v, cols); te.loc[t.index, "p_all"] = np.asarray(apply(t, cols, b))
        b2 = clogit(v, cols[1:]); nof = pd.Series(np.asarray(apply(t, cols[1:], b2)), t.index)
        z = lambda s: f"{winner_ll(s, t.won, t.race):.4f}"
        print(f"| {p} | {t.race.nunique():,} | {z(t.p_tab_open)} | {z(t.now)} | {z(t.p_sb) if 'p_sb' in oth else ''} | {z(t.p_lb) if 'p_lb' in oth else ''} | "
              f"{z(te.p_all[t.index])} | {z(nof)} | {z(t.p_last)} | " + "/".join(f"{i:.2f}" for i in b) + " |")
    t = te[(te.tab_last > 1) & (te.book0 >= 1)]
    cut = np.sort(te.date.unique())[te.date.nunique() // 2]
    for px, nm in (("t1", "1 minute"), ("t5", "5 minutes"), ("t15", "15 minutes")):
        print(f"\n## Bets at TAB's price {nm} after open, real books\n\n| price, edge | bets, winners | ROI (95% range) | ROI at TAB last | beat TAB last |\n|---|---|---|---|---|")
        for n, c in (("our price now", "now"), ("with the other books", "p_all")):
            for e in ((.05, .10, .15, .20) if px == "t1" else (.10,)):
                b = t[t[c] * t[px] >= 1 + e]
                bets_line(f"{n}, {e:.0%}", b, px)
                if e == .10:
                    bets_line("- first half", b[b.date < cut], px); bets_line("- second half", b[b.date >= cut], px)
    b = t[t.p_all * t.t1 >= 1.10]
    print("\n## With the other books, 10%, 1 minute, by state and by who was up\n\n| | bets, winners | ROI (95% range) | ROI at TAB last | beat TAB last |\n|---|---|---|---|---|")
    for s in STATES:
        bets_line(s, b[b.state.astype(str) == s], "t1")
    for p in ("both up", "Sportsbet only", "Ladbrokes only", "TAB first"):
        bets_line(p, b[b.pat == p], "t1")
    t = t.assign(best=t[["t1", "sb1", "lb1"]].max(axis=1)); print()
    print("## If the best of the three prices could be taken, 1 minute after TAB opens\n\n| edge | bets, winners | ROI (95% range) | ROI at TAB last | beat TAB last |\n|---|---|---|---|---|")
    for e in (.05, .10, .15):
        bets_line(f"{e:.0%}", t[t.p_all * t.best >= 1 + e], "best")


if __name__ == "__main__":
    main(*sys.argv[1:4])
