"""Round 85: the last two minutes, where Ladbrokes leads (8 Dec 2026, founder: "Surely you can get better and find
rules etc and models that are better than those markets when MBL laws hit")

Test 103 (round 84, market information only, because the saved walks of our model had expired) found nothing that beats
the bookmakers from midday to five minutes before the start. In the last two minutes it found one thing. A
conditional logit on TAB's open and each book's chance at the moment puts nearly all its weight on Ladbrokes (1.0 to
1.2) and almost none on TAB (-0.2 to 0.0). Backed at the best price when that model's chance is 5% or more over it, at
one minute before the start, it made +16.3% and +22.8% a bet by the corrected BSP in the two halves (119 bets, about
six a month). So Ladbrokes moves first and TAB and Sportsbet follow. Before anything goes on paper: is that a gap a
bettor can take, or only the order in which Betwatch records the books? Stated before the run:

  - the same model (TAB's open + each book, fitted on each half and judged on the other, as round 84) at 5 minutes, 2
    minutes, 1 minute and 30 seconds before the advertised start, meetings from 2pm, February 2025 on
  - the bet decided at the moment with the prices standing then, and struck at the bet book's price 0, 5, 10, 20 and 30
    seconds later. Two ways: "takes the new price" (whatever the book shows then) and "re-checks the price" (only if
    the price then is still 5% or more over the model's chance). A bet that would be struck at or after the advertised
    start is dropped
  - a price more than double the model's fair price (an expected value of 100% or more) is set aside as a likely price
    error and counted, not bet
  - the bets at the moment split by the book that was best, by whether Ladbrokes' price changed in the 30 seconds
    before the moment, by how long the bet book's price had stood, by the fair price, and by what the bet book did
    before the start (shortened, held, eased). The last is known only afterwards, so it describes the bets and is not a
    rule
  - how finely Betwatch records each book in the last five minutes: the gaps between a book's successive price changes
  - judged as round 84: the corrected BSP per bet and its standard error in each half, realised flat return, losing
    months, and staked to win $500, or $1,000 at a metropolitan meeting (amounts not confirmed)

What would make it real: the edge holding when struck 5 to 10 seconds late, and not coming only from bets where
Ladbrokes had just moved and the bet book followed before the start.

    python research/greyhound/topaz_round85.py DIR LABEL    (as round 84 with ROUND84_FIT=none: BETWATCH_DIR)

Counts, sums and rates only: no race, dog or price is printed (bookmakers are named).
"""
import os
import sys
import time
import warnings
from bisect import bisect_right

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ["ROUND84_FIT"] = "none"
import topaz_round32 as R32       # noqa: E402
import topaz_round74 as R74       # noqa: E402
import topaz_round84 as R84       # noqa: E402

MOMENTS = [("5 minutes before", 5), ("2 minutes before", 2), ("1 minute before", 1), ("30 seconds before", 0.5)]
DELAYS = (0, 5, 10, 20, 30)
LEAD = "Ladbrokes"
FRESH = 30.0                      # Ladbrokes "just moved": a change in the 30 seconds before the moment
EV_MIN = 0.05
EV_ERROR = 1.0                    # an expected value of 100% or more is set aside as a likely price error
RES_WINDOW = 300.0                # the last five minutes, for how finely each book is recorded
GAPS = {}                         # book -> the gaps between its successive changes in the last five minutes
CHANGED_LATE = {}                 # book -> [races priced, races with a change in the last two minutes]

R84.MOMENTS = MOMENTS


def race_rows(r: dict, first_start: float) -> list:
    """Round 84's rows (each book's price and share at every moment, the deduction for later scratchings) plus, for
    every book at every moment: its price 5 to 30 seconds after the moment (`<book>@<moment>+<s>`, NaN at or after the
    start), how long its price had stood (`<book>_age@<moment>`), and its last price before the start
    (`<book>_fin@<moment>`). Also gathers how finely each book is recorded in the last five minutes."""
    start = R32.ts(r.get("start"))
    if not (np.isfinite(start) and np.isfinite(first_start)) or R74.clock(first_start) < R74.LATE_FIRST_RACE:
        return []
    noon = R74.noon_of(r.get("date"))
    if not np.isfinite(noon):
        return []
    runners = []
    for ru in r.get("runners", []):
        books = {}
        for b, v in (ru.get("books") or {}).items():
            if any(e in str(b).lower() for e in R84.EXCHANGES):
                continue
            fl = R84.flucs_of(v, start)
            if fl:
                books[str(b)] = ([f[0] for f in fl], [f[1] for f in fl])
        st = R32.ts(ru.get("scratched")) if ru.get("scratched") else np.inf
        runners.append((ru.get("name"), books, np.inf if np.isnan(st) else st))
    firsts = [bk[R84.TAB][1][0] for _, bk, _ in runners if R84.TAB in bk]
    if not firsts:
        return []
    tab_open = min(firsts)
    names = sorted({b for _, bk, _ in runners for b in bk})
    ran = [i for i, (_, _, st) in enumerate(runners) if not np.isfinite(st)]
    if str(r.get("date") or "") >= R84.SINCE:
        for b in names:
            times = sorted(tt for i in ran if b in runners[i][1] for tt in runners[i][1][b][1])
            late = [tt for tt in times if tt >= start - RES_WINDOW]
            for i in ran:
                if b in runners[i][1]:
                    ts_ = [tt for tt in runners[i][1][b][1] if tt >= start - RES_WINDOW]
                    GAPS.setdefault(b, []).extend(np.diff(ts_).tolist())
            c = CHANGED_LATE.setdefault(b, [0, 0])
            c[0] += 1
            c[1] += int(any(tt >= start - 120.0 for tt in late))
    rows = {i: {"date": r.get("date"), "dog_raw": runners[i][0], "bw_start": start,
                "bw_metro": bool(R74.is_metro(r.get("track"), first_start))} for i in ran}
    for lab, mins in MOMENTS:
        tau = R84.moment_time(mins, noon, tab_open, start)
        if not np.isfinite(tau):
            continue
        field = [i for i, (_, _, st) in enumerate(runners) if st > tau]
        later = [i for i in field if np.isfinite(runners[i][2])]
        cents = 0
        for i in later:
            fl = runners[i][1].get(R84.TAB)
            if fl:
                ps = R84.price_at(fl, runners[i][2])
                cents += R32.table_cents(R84.price_at(fl, tau) if np.isnan(ps) else ps)
        for i in ran:
            rows[i][f"ded@{lab}"] = min(R32.MAX_CENTS, cents) / 100
            rows[i][f"scr@{lab}"] = bool(later)
        for b in names:
            pr = {i: R84.price_at(runners[i][1][b], tau) if b in runners[i][1] else np.nan for i in field}
            full = all(np.isfinite(v) and v > 1 for v in pr.values())
            tot = sum(1 / v for v in pr.values()) if full else np.nan
            for i in ran:
                rows[i][f"{b}@{lab}"] = pr[i]
                rows[i][f"{b}_s@{lab}"] = (1 / pr[i]) / tot if full else np.nan
                fl = runners[i][1].get(b)
                for d in DELAYS[1:]:
                    rows[i][f"{b}@{lab}+{d}"] = (R84.price_at(fl, tau + d) if fl and tau + d < start else np.nan)
                if fl:
                    k = bisect_right(fl[1], tau)
                    rows[i][f"{b}_age@{lab}"] = tau - fl[1][k - 1] if k else np.nan
                    rows[i][f"{b}_fin@{lab}"] = fl[0][-1]
                else:
                    rows[i][f"{b}_age@{lab}"] = rows[i][f"{b}_fin@{lab}"] = np.nan
    return [rows[i] for i in ran]


R84.race_rows = race_rows         # round 84's loader reads the rows through this name


def resolution(books: list) -> None:
    print("## 1. How finely Betwatch records each book in the last five minutes before the start\n")
    print("| book | gaps between successive changes of one dog's price | median gap, seconds | under 5 seconds | "
          "under 15 seconds | races where the book changed a price in the last two minutes |\n|---|---|---|---|---|---|")
    for b in books:
        g = np.asarray(GAPS.get(b, []), float)
        c = CHANGED_LATE.get(b, [0, 0])
        if not len(g):
            print(f"| {b} | 0 | | | | {c[1] / max(c[0], 1):.0%} of {c[0]:,} |")
            continue
        print(f"| {b} | {len(g):,} | {np.median(g):.0f} | {(g < 5).mean():.0%} | {(g < 15).mean():.0%} | "
              f"{c[1] / max(c[0], 1):.0%} of {c[0]:,} |")
    print()


def analyse(t: pd.DataFrame, books: list, t0: float) -> None:
    warnings.simplefilter("ignore", RuntimeWarning)
    open_share = t.open_share.values.astype(float)
    HEAD = R84.HEAD
    delays, splits, books_only = [], [], []
    print("## 2. The model's weights, by moment (TAB's open + each book, fitted on each half; inputs are log "
          "chances)\n\n| moment | fitted on | weights |\n|---|---|---|")
    lead_j = books.index(LEAD) if LEAD in books else None
    for lab, _ in MOMENTS:
        if f"ded@{lab}" not in t:
            continue
        mc, S, P = R84.market_columns(t, lab, books)
        ded = t[f"ded@{lab}"].values.astype(float)
        inw = np.isfinite(ded)
        t2 = t.assign(_open=open_share)
        for j in range(len(books)):
            t2[f"_b{j}"] = S[:, j]
        cols = ["_open"] + [f"_b{j}" for j in range(len(books))]
        p, w = R84.cross_fit(t2, cols, inw)
        for fname, wv in w.items():
            print(f"| {lab} | {fname} | " + ", ".join(f"{n} {v:.2f}" for n, v in
                                                      zip(["TAB's open"] + books, wv)) + " |")
        pd_ = p * mc.ran_mass.values
        with np.errstate(divide="ignore", invalid="ignore"):
            fair = 1 / p
        Pz = np.where(np.isfinite(P) & (P > 1), P, -np.inf)
        bi = np.argmax(Pz, axis=1)
        best = np.where(np.isfinite(Pz[np.arange(len(t)), bi]), Pz[np.arange(len(t)), bi], np.nan)
        with np.errstate(invalid="ignore"):
            ev0 = best * pd_ - 1
        base = inw & np.isfinite(ev0) & (fair < R84.BAND)
        err = base & (ev0 >= EV_ERROR)
        m0 = base & (ev0 >= EV_MIN) & ~err
        rows_ = np.arange(len(t))
        # struck late, at the bet book's price then
        for d in DELAYS:
            if d == 0:
                pay = best
            else:
                Pd = np.column_stack([t[f"{b}@{lab}+{d}"].values.astype(float) if f"{b}@{lab}+{d}" in t
                                      else np.full(len(t), np.nan) for b in books])
                pay = Pd[rows_, bi]
            ok = np.isfinite(pay) & (pay > 1)
            with np.errstate(invalid="ignore"):
                evd = pay * pd_ - 1
            delays.append((lab, f"best price, struck {d} seconds later, takes the new price",
                           R84.judge(t, m0 & ok, R84.paid_at(pay, ded))))
            if d:
                delays.append((lab, f"best price, struck {d} seconds later, re-checks the price",
                               R84.judge(t, m0 & ok & (evd >= EV_MIN) & (evd < EV_ERROR), R84.paid_at(pay, ded))))
        # each book on its own (one account each), at the moment
        for j, b in enumerate(books):
            pb = P[:, j]
            with np.errstate(invalid="ignore"):
                evb = pb * pd_ - 1
            mb = inw & np.isfinite(evb) & (fair < R84.BAND) & (evb >= EV_MIN) & (evb < EV_ERROR)
            books_only.append((lab, f"{b}'s price only, 5%+", R84.judge(t, mb, R84.paid_at(pb, ded))))
            for d in (5, 10):
                c = f"{b}@{lab}+{d}"
                if c not in t:
                    continue
                pbd = t[c].values.astype(float)
                with np.errstate(invalid="ignore"):
                    evbd = pbd * pd_ - 1
                okd = np.isfinite(pbd) & (pbd > 1) & (evbd >= EV_MIN) & (evbd < EV_ERROR)
                books_only.append((lab, f"{b}'s price only, 5%+, struck {d} seconds later, re-checks the price",
                                   R84.judge(t, mb & okd, R84.paid_at(pbd, ded))))
        # the bets at the moment, split
        paid0 = R84.paid_at(best, ded)
        splits.append((lab, f"all (likely price errors set aside: {int(err.sum())})", R84.judge(t, m0, paid0)))
        for j, b in enumerate(books):
            splits.append((lab, f"best price was {b}'s", R84.judge(t, m0 & (bi == j), paid0)))
        if lead_j is not None:
            la = t[f"{LEAD}_age@{lab}"].values.astype(float) if f"{LEAD}_age@{lab}" in t else np.full(len(t), np.nan)
            splits.append((lab, f"{LEAD} changed in the 30 seconds before", R84.judge(t, m0 & (la <= FRESH), paid0)))
            splits.append((lab, f"{LEAD} had not changed for 30 seconds", R84.judge(t, m0 & (la > FRESH), paid0)))
        A = np.column_stack([t[f"{b}_age@{lab}"].values.astype(float) if f"{b}_age@{lab}" in t
                             else np.full(len(t), np.nan) for b in books])
        F = np.column_stack([t[f"{b}_fin@{lab}"].values.astype(float) if f"{b}_fin@{lab}" in t
                             else np.full(len(t), np.nan) for b in books])
        age = A[rows_, bi]
        fin = F[rows_, bi]
        for nm, lo, hi in (("under 30 seconds", 0, 30), ("30 seconds to 2 minutes", 30, 120),
                           ("2 to 10 minutes", 120, 600), ("10 minutes or more", 600, np.inf)):
            splits.append((lab, f"the bet book's price had stood {nm}",
                           R84.judge(t, m0 & (age >= lo) & (age < hi), paid0)))
        for nm, lo, hi in (("fair price under $4", 0, 4), ("fair price $4 to $8", 4, 8),
                           ("fair price $8 to $15", 8, 15)):
            splits.append((lab, nm, R84.judge(t, m0 & (fair >= lo) & (fair < hi), paid0)))
        with np.errstate(invalid="ignore"):
            rel = fin / best
        for nm, mm in (("then shortened before the start (afterwards)", rel < 0.995),
                       ("then held to the start (afterwards)", (rel >= 0.995) & (rel <= 1.005)),
                       ("then eased before the start (afterwards)", rel > 1.005)):
            splits.append((lab, f"the bet book {nm}", R84.judge(t, m0 & mm, paid0)))
        print(f"| {lab} | (rules priced, {(time.monotonic() - t0) / 60:.0f} minutes in) | |")

    for title, rs in (("3. Struck late: the best price, decided at the moment, struck seconds later", delays),
                      ("4. One book on its own, at the moment and struck late", books_only),
                      ("5. The bets at the moment, split", splits)):
        print(f"\n## {title}\n\n{HEAD}")
        for lab, rule, j in rs:
            print(R84.row(lab, rule, j))


def main(d, label):
    t0 = time.monotonic()
    bdir = os.environ.get("BETWATCH_DIR", "")
    print(f"# {label}: round 85, the last two minutes, where Ladbrokes leads\n")
    if not bdir or not os.path.isdir(bdir):
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    import gbm_v0
    import topaz_round58 as R58
    x = R84.field_no_walk(d)
    x["open_share"] = x.p_book / x.groupby("race_id").p_book.transform("sum")
    t = x[x.is_ran.astype(bool).values].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    t = t[R84.in_period(t, R84.SINCE, None)].reset_index(drop=True)
    bw = R84.load_window(bdir)
    if bw.empty:
        print("No runners at meetings from 2pm in the Betwatch files: nothing to test")
        return 1
    n0 = len(t)
    t = t.assign(_dn=gbm_v0.norm_name(t.dog_name.fillna(""))).merge(
        bw.drop(columns=[c for c in bw if c in t and c not in ("date", "_dn")]), on=["date", "_dn"],
        how="left").drop(columns="_dn")
    assert len(t) == n0, "the window prices duplicated runners"
    books = [b for b in R84.books_in(t) if "_age" not in b and "_fin" not in b]
    inw = t[[c for c in t if c.startswith("ded@")]].notna().any(axis=1).values
    print(f"Runners that ran, February 2025 on: {n0:,}; at a meeting from 2pm with a moment in the last five "
          f"minutes: {int(inw.sum()):,} in {t.race_id[inw].nunique():,} races, to {t.date[inw].max():%d %b %Y}. "
          f"Books: {', '.join(books)}. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    resolution(books)
    analyse(t, books, t0)
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 85")
