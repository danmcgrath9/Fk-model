"""Round 89: after a late scratching, TAB's field priced again, against the open model (12 Dec 2026, founder: "think
of more ways we can do").

A dog scratched after TAB opens leaves a bet struck at the open paid less by a deduction (100 / the scratched dog's
price, in cents a dollar, rounded down). A bet struck AFTER the scratching carries no deduction, at whatever price TAB
then shows for the dogs left. The open model's chance over the dogs that ran is its chance with the scratched dog taken
out, so it re-prices a field by itself. Nobody has asked whether TAB re-prices it as well.

Stated before the run. Test 98's fit (corr_r79), February 2025 to 13 November 2026, every race where Betwatch
records at least one dog scratched after TAB's first price and before the start:
  - the moment: 2 minutes, and 10 minutes, after the LAST such scratching, if still a minute before the start, so no
    deduction applies to a bet then
  - TAB's price at that moment for every dog that ran (its last change at or before the moment)
  - wins against the open model, TAB's book at the moment, TAB's first book and the corrected BSP (A/E)
  - the bets: the open model's 2-point margin rule (its chance at least 2 points over 1 / TAB's price, fair price under
    $15), at TAB's price at the moment, flat, judged on realised units and the corrected BSP, in Test 98's halves;
    split by whether TAB changed any dog's price between the scratching and the moment (a price Betwatch saw no change
    to may be one TAB had not re-priced, or one Betwatch missed)
  - for reference, the open model's own bets in the same races, at TAB's first price after the deduction

    python research/greyhound/topaz_round89.py DIR LABEL   (BETWATCH_DIR, WALK_CACHE_DIR with corr_r79)

Counts, sums and rates only: no race, dog or price is printed.
"""
import gzip
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gbm_v0                     # noqa: E402
import topaz_round32 as R32       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round64 as R64       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402

TAG = "r79"
TAB = "Tab"
END = "2026-11-14"
DELAYS = tuple(int(v) for v in os.environ.get("ROUND89_DELAYS", "2,10").split(","))  # minutes after the last late
#                                 scratching (12 Dec follow-up: ROUND89_DELAYS=10,20,30,60)
MARGIN, BAND = 0.02, (0.0, 15.0)


def flucs(v: dict, start: float) -> tuple:
    """TAB's price changes for one runner up to the start: (prices, epoch seconds), in time order."""
    fl = []
    for p, tt in (v or {}).get("flucs") or []:
        try:
            p = float(p)
        except (TypeError, ValueError):
            continue
        s = R32.ts(tt)
        if p > 1 and np.isfinite(s) and (not np.isfinite(start) or s <= start):
            fl.append((p, s))
    fl.sort(key=lambda f: f[1])
    return [f[0] for f in fl], [f[1] for f in fl]


def at(fl: tuple, t: float) -> float:
    i = int(np.searchsorted(fl[1], t, side="right"))
    return fl[0][i - 1] if i else np.nan


def race_rows(r: dict) -> list:
    """One row per runner that ran in a race with a dog scratched after TAB's first price and before the start."""
    start = R32.ts(r.get("start"))
    if not np.isfinite(start):
        return []
    runners = []
    for ru in r.get("runners", []):
        fl = flucs((ru.get("books") or {}).get(TAB), start)
        st = R32.ts(ru.get("scratched")) if ru.get("scratched") else np.inf
        runners.append((ru.get("name"), fl, np.inf if np.isnan(st) else st))
    firsts = [fl[1][0] for _, fl, _ in runners if fl[1]]
    if not firsts:
        return []
    tab_open = min(firsts)
    late = [st for _, _, st in runners if np.isfinite(st) and tab_open < st < start]
    if not late:
        return []
    last = max(late)
    cents = 0
    for _, fl, st in runners:
        if np.isfinite(st) and tab_open < st < start and fl[1]:
            p = at(fl, st)
            cents += R32.table_cents(p if np.isfinite(p) else fl[0][-1])
    ran = [i for i, (_, _, st) in enumerate(runners) if not np.isfinite(st)]
    rows = {i: {"date": r.get("date"), "dog_raw": runners[i][0], "n_late": len(late),
                "mins_left": (start - last) / 60, "ded_bw": min(R32.MAX_CENTS, cents) / 100} for i in ran}
    for d in DELAYS:
        tau = last + 60 * d
        ok = tau < start - 60
        changed = ok and any(any(last < s <= tau for s in runners[i][1][1]) for i in ran)
        for i in ran:
            rows[i][f"p@{d}"] = at(runners[i][1], tau) if ok and runners[i][1][1] else np.nan
            rows[i][f"chg@{d}"] = bool(changed)
    return list(rows.values())


def load_late(bdir: str) -> pd.DataFrame:
    rows = []
    for f in sorted(Path(bdir).glob("betwatch_VIC_G_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh).get("races", []):
                if str(r.get("date") or "") >= R63.SINCE:
                    rows.extend(race_rows(r))
    bw = pd.DataFrame(rows)
    if bw.empty:
        return bw
    bw["date"] = pd.to_datetime(bw.date, errors="coerce").dt.normalize()
    bw["_dn"] = gbm_v0.norm_name(bw.dog_raw.fillna(""))
    return bw.drop(columns="dog_raw").drop_duplicates(["date", "_dn"], keep=False)


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    bdir = os.environ.get("BETWATCH_DIR", "")
    print(f"# {label}: round 89, after a late scratching, TAB's field priced again\n")
    if not bdir or not os.path.isdir(bdir):
        print("Betwatch (BETWATCH_DIR) is needed: nothing to test")
        return 1
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, TAG, "c_v"):
        print(f"Test 98's fit (corr_{TAG}) is not in the walk cache: run round 86 first in the same job")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    race = t.race_id.values
    pv = R67.model_chance(t, "c_v")
    t["q_bsp"], _ = R58.corrected_bsp(t)
    tq = t.assign(p_bsp=t.q_bsp)
    dates = np.asarray(pd.to_datetime(t.date.values).normalize())
    period = (dates >= np.datetime64(R63.SINCE)) & (dates < np.datetime64(END))
    h1 = dates < np.datetime64(R63.HALVES[1][1])

    bw = load_late(bdir)
    print(f"Betwatch: {len(bw):,} runners that ran in races with a dog scratched after TAB's first price, February "
          f"2025 on. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    if bw.empty:
        return 1
    k = pd.DataFrame({"date": dates, "_dn": gbm_v0.norm_name(t.dog_name.fillna("")).values})
    j = k.merge(bw, on=["date", "_dn"], how="left")
    assert len(j) == len(t), "Betwatch duplicated runners"
    late = pd.Series(j.n_late.notna().values).groupby(race).transform("any").values & period
    ded = t.ded.fillna(0).values
    first = ~pd.Series(race).duplicated().values
    print("## 1. The races\n")
    print(f"- {int((late & first).sum()):,} races with a dog scratched after TAB's first price ("
          f"{(late & first).sum() / max((period & first).sum(), 1):.1%} of the period's races); "
          f"{np.mean(ded[late & first] > 0):.0%} of them carry a deduction in our own data, and "
          f"{np.mean(ded[~late & first & period] > 0):.1%} of the other races do")
    ml = j.mins_left.values
    print(f"- minutes from the last late scratching to the start: median {np.nanmedian(ml[late & first]):.0f}, tenth "
          f"{np.nanquantile(ml[late & first], 0.1):.0f}, ninetieth {np.nanquantile(ml[late & first], 0.9):.0f}")
    print(f"- one late scratching in {np.mean(j.n_late.values[late & first] == 1):.0%} of them\n")

    won = t.won.values.astype(float)
    ptab0 = R64.ran_share(t.p_book.values.astype(float), race)
    pb = t.q_bsp.values.astype(float)
    paid0 = R68.paid_price(t)
    open_bets = R68.margin_bets(t, pv, MARGIN, BAND) & late
    for dl in DELAYS:
        p = j[f"p@{dl}"].values.astype(float)
        chg = j[f"chg@{dl}"].fillna(False).values.astype(bool)
        full = pd.Series(np.isfinite(p) & (p > 1)).groupby(race).transform("all").values & late
        inv = np.where(full, 1 / p, np.nan)
        s = pd.Series(inv).groupby(race).transform("sum").values
        ptau = inv / s
        sc = full & np.isfinite(pv) & np.isfinite(pb)
        print(f"## 2. {dl} minutes after the last late scratching\n")
        print(f"{int((sc & first).sum()):,} races still a minute or more from the start with a TAB price on every dog "
              f"that ran and a corrected BSP; TAB changed a price after the scratching in "
              f"{np.mean(chg[sc & first]):.0%} of them. TAB's book then: median {np.nanmedian(s[sc & first]):.3f} "
              f"(its first book over the same dogs: {np.nanmedian(pd.Series(t.p_book.values).groupby(race).transform('sum').values[sc & first]):.3f}).\n")
        print("| chance | runners | wins | A/E |\n|---|---|---|---|")
        for name, pc in (("the open model", pv), (f"TAB's book {dl} minutes after", ptau), ("TAB's first book", ptab0),
                         ("the corrected BSP", pb)):
            m = sc & np.isfinite(pc)
            print(f"| {name} | {int(m.sum()):,} | {int(won[m].sum()):,} | {won[m].sum() / pc[m].sum():.3f} |")
        print("\n| bets | TAB changed a price | period | bets | a month | A/E | realised flat ROI | realised units | "
              "corrected BSP per bet (SE) | corrected BSP units |\n|---|---|---|---|---|---|---|---|---|---|")
        with np.errstate(divide="ignore", invalid="ignore"):
            fair = 1 / pv
            bets = sc & (pv - 1 / p >= MARGIN) & (fair > BAND[0]) & (fair < BAND[1])
        for cname, cm in (("either", np.ones(len(t), bool)), ("yes", chg), ("no", ~chg)):
            for pname, pm in (("all", period), (R63.HALVES[0][0], period & h1), (R63.HALVES[1][0], period & ~h1)):
                print(f"| the 2-point rule at TAB's price then | {cname} | {pname} | "
                      f"{R67.cells(t, tq, bets & cm & pm, p, R67.months_in(t, pm))} |")
        print(f"| the open model's own bets in these races, at TAB's first price less the deduction | either | all | "
              f"{R67.cells(t, tq, open_bets & sc, paid0, R67.months_in(t, period))} |")
        both = bets & open_bets
        print(f"\nOf the {int(bets.sum()):,} bets after the scratching, {int(both.sum()):,} are dogs the open model had "
              f"already backed at the open.\n")
        # 12 Dec follow-up: only where TAB has priced the field again, split by whether the open model had already
        # backed the dog at the open, and the new bets by TAB's price then
        print(f"Where TAB has changed a price since the scratching, {dl} minutes after:\n")
        print("| bets | period | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | "
              "corrected BSP units |\n|---|---|---|---|---|---|---|---|---|")
        with np.errstate(invalid="ignore"):
            bands = (("new, TAB's price then under $3", p < 3), ("new, $3 to $6", (p >= 3) & (p < 6)),
                     ("new, $6 and over", p >= 6))
        for bname, bm in (("already backed at the open", open_bets), ("new", ~open_bets)) + bands:
            sel = bets & chg & bm if bname.startswith("already") else bets & chg & ~open_bets & bm
            pers = (("all", period),) if "$" in bname else \
                (("all", period), (R63.HALVES[0][0], period & h1), (R63.HALVES[1][0], period & ~h1))
            for pname, pm in pers:
                print(f"| {bname} | {pname} | {R67.cells(t, tq, sel & pm, p, R67.months_in(t, pm))} |")
        print()
    print(f"{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "round 89"))
