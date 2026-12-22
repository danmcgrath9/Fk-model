"""Test 20: how much of the opening-price profit is scratchings? (22 Dec 2026)

    python research/harness/bw_scr.py BETFAIR_DIR BETWATCH_DIR LABEL        (RQ_DIR; TAS_DIR = the harness-data checkout)

Every test so far takes the FINAL field and TAB's FIRST prices. A horse scratched after TAB opened was in those prices: with it
gone the rest add up to less than TAB ever offered, so they look generous, and a real bet on them is paid less a deduction
(form-price modellers' known "golden cash cow"). Here each 2026 race is split by whether a runner TAB had priced was scratched
later, and the picks are remade as they could have been made AT THE OPEN: every runner TAB had priced in the field, the
scratched ones included (their form is not in our rows, so they take TAB's own share: neutral). Deductions: a winner's
return is cut by the scratched runners' share, 1 / their TAB price when they came out, a stand-in for TAB's published table.
Counts and scores only.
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
from bw_books import secs, series, at
from tas_join import load_tas
from vic_join import load_vic

F = FEATS + SECT_ALL


def read(d, since):
    """Per race: TAB's open (first moment every eventual starter is priced), and the runners priced by TAB that were scratched after it."""
    rows = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json.gz") or name.rsplit("_", 1)[-1][:7] < since:
            continue
        for r in json.load(gzip.open(os.path.join(d, name), "rt", encoding="utf-8")).get("races") or []:
            ru = r.get("runners") or []; live = [x for x in ru if not x.get("scratched")]; st = secs(r.get("start"))
            tab = [series(x, "Tab") for x in live]
            if not live or st is None or any(not t[0] for t in tab):
                continue
            t0 = max(t[0][0] for t in tab)
            if t0 >= st:
                continue
            first, out, n, unk = 0.0, 0.0, 0, 0
            for x in ru:
                if not x.get("scratched"):
                    continue
                s, when = series(x, "Tab"), secs(x.get("scratched"))
                if not s[0]:
                    continue                                    # TAB never priced it: out before the open
                unk += when is None
                if when is None or when > s[0][0]:
                    p = at(s, when) if when else s[1][-1]
                    n += 1; first += 1 / s[1][0]; out += 1 / (p if p == p else s[1][-1])
            row = {"race": r["id"], "late_n": n, "late_first": first, "late_out": min(out, .95), "late_unk": unk}
            for i, x in enumerate(live):
                rows.append(dict(row, number=pd.to_numeric(x.get("number"), errors="coerce"), t1=at(tab[i], t0 + 60)))
    return pd.DataFrame(rows).drop_duplicates(["race", "number"], keep="last")


def line(n, b, px="tab_open", ded=None):
    if not len(b):
        print(f"| {n} | 0 | | | | |"); return
    k = 0 if ded is None else b[ded].fillna(0)
    r = np.where(b.won == 1, (b[px] - 1) * (1 - k), -1.0); l = np.where(b.won == 1, b.tab_last - 1, -1.0)
    print(f"| {n} | {len(b)}, {int(b.won.sum())} | {r.mean():+.1%} (+/-{1.96 * r.std() / len(r) ** .5:.0%}) | {100 * r.sum():+,.0f} | {l.mean():+.1%} | {(b.tab_last < b[px]).mean():.0%} |")


def main(_bf, bw_dir, label):
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last")
    base = frame(bw, date(2100, 1, 1)).reset_index(drop=True); td = os.environ.get("TAS_DIR", "tas-data")
    runs = run_features(pd.concat([load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(td), load_vic(td, bw)], ignore_index=True))
    d = add_vs(attach(base, runs)); d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any()); d = usable(d)
    va, te = d[(d.date >= TRAIN_END) & (d.date < VALID_END)], d[d.date >= TEST_START]
    va, te, _, _ = fit(d[d.date < TRAIN_END], va, te, F, CATS)
    te["now"], _ = stage2(va, te, True)
    te = te.merge(read(bw_dir, TEST_START[:7]), on=["race", "number"], how="left"); te = te[te.late_n.notna()]
    te["book0"] = (1 / te.tab_open).groupby(te.race).transform("sum")       # as tested: eventual starters only
    te["book_true"] = te.book0 + te.late_first                               # what TAB had up
    te["p_open"] = te.now * (1 - te.late_first / te.book_true)               # our chances with the later scratchings still in
    cut = np.sort(te.date.unique())[te.date.nunique() // 2]; q = te.drop_duplicates("race")
    H = "| bets, winners | ROI (95% range) | $ at $100 | ROI at TAB last | beat TAB last |\n|---|---|---|---|---|---|"
    print(f"# {label}: Test 20, scratchings after TAB opens\n\n2026: {len(q):,} races; a runner TAB had priced came out later in {(q.late_n > 0).mean():.1%} "
          f"({(q.late_unk > 0).mean():.1%} with no time recorded)\n\n| TAB first book, eventual starters | races | with a later scratching |\n|---|---|---|")
    for lo, hi in ((0, .9), (.9, 1), (1, 1.1), (1.1, 1.2), (1.2, 1.3), (1.3, 9)):
        s = q[(q.book0 >= lo) & (q.book0 < hi)]
        if len(s):
            print(f"| {lo:.0%} to {hi:.0%} | {len(s):,} | {(s.late_n > 0).mean():.0%} |")
    print(f"\nmedian book: as tested {q.book0.median():.0%}, with the later scratchings back in {q.book_true.median():.0%}")
    old = te[(te.now * te.tab_open >= 1.10) & (te.book0 >= 1) & (te.tab_last > 1)]
    new = te[(te.p_open * te.tab_open >= 1.10) & (te.book_true >= 1) & (te.tab_last > 1)]
    print("\n## Picks as tested so far (final field, first prices)\n\n" + H.replace("| bets", "| | bets", 1))
    line("all", old); line("no later scratching", old[old.late_n == 0]); line("a later scratching", old[old.late_n > 0])
    line("a later scratching, after deductions", old[old.late_n > 0], ded="late_out"); line("all, after deductions", old, ded="late_out")
    print("\n## Picks as they could have been made at the open\n\n" + H.replace("| bets", "| | bets", 1))
    line("all, first price, after deductions", new, ded="late_out"); line("- first half", new[new.date < cut], ded="late_out"); line("- second half", new[new.date >= cut], ded="late_out")
    for s in STATES:
        line(f"- {s}", new[new.state.astype(str) == s], ded="late_out")
    lo, hi = np.ceil(110 / new.p_open) / 100, np.floor(125 * new.tab_open - 1e-6) / 100
    one = new[(new.t1 >= lo - 1e-9) & (new.t1 <= hi)]
    line("all, one minute later, still at our price", one, "t1", "late_out"); line("- first half", one[one.date < cut], "t1", "late_out"); line("- second half", one[one.date >= cut], "t1", "late_out")
    for e in (.05, .15, .20):
        line(f"edge {e:.0%}, first price", te[(te.p_open * te.tab_open >= 1 + e) & (te.book_true >= 1) & (te.tab_last > 1)], ded="late_out")
    c = te[te.late_n == 0]
    print("\nlog loss in races with no later scratching: TAB first {:.4f}, ours {:.4f} ({:,} races)".format(winner_ll(c.p_tab_open, c.won, c.race), winner_ll(c.now, c.won, c.race), c.race.nunique()))


if __name__ == "__main__":
    main(*sys.argv[1:4])
