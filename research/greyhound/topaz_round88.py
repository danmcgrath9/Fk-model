"""Round 88: TAB's fixed place price at the open, against the open model's place chance (12 Dec 2026, founder: "check
each way").

Test 29 found our place chance (Harville from our win chance) adds nothing to Betfair's place BSP, and Harville's known
lean: our shortest dogs placed 13% less often than it said, dogs over $10 placed 36% more often. That was the exchange
at the off. The open model wins on TAB's FIRST win price (Test 98), because TAB's first book is a bookmaker's opening
guess. TAB opens a fixed place price beside it, and nobody has tested whether that is a guess too. Betwatch holds it
(BookmakerMarket.fixedPlace, read from its schema on 12 Dec 2026; pulled into betwatch_VIC_GP_ files).

Stated before the run:
  - our place chance: the open model's win chance (Test 98's fit, corr_r79) through Harville with a discount for the
    later places (the dog in 2nd drawn in proportion to its win chance to the power l2, 3rd to the power l3; Harville
    is l2 = l3 = 1). l2 and l3 are fitted by the placed log loss on every race BEFORE February 2025, so nothing after
    is used to fit them
  - places paid by TAB's rule: 3 with 8 or more starters, 2 with 5 to 7, no place betting with 4 or fewer; checked
    against Betfair's own place result where both exist
  - TAB's place price at the open: its first place price Betwatch recorded; races with a late scratching are left
    out, so no place deduction applies
  - scored February 2025 to 13 November 2026 (Test 98's period), in Test 98's two halves; placed settles on the
    finishing order
  - a bet: our place chance times TAB's open place price at least 1 + the margin, our fair place price under the cap;
    flat 1 unit; judged on realised units and on place BSP's chance (1 / place BSP, rescaled so the race adds to its
    places), as the win tests are judged on the corrected BSP
  - each way: the open model's win bets (the 2-point margin) with a place leg at TAB's open place price

    python research/greyhound/topaz_round88.py DIR LABEL   (BETWATCH_PLACE_DIR, BETFAIR_DIR, WALK_CACHE_DIR with corr_r79)

Counts, sums and rates only: no race, dog or price is printed.
"""
import gzip
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import gbm_v0                     # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402

TAG = "r79"
END = "2026-11-14"                # Test 98's period ends 13 November 2026
GRID = np.round(np.arange(0.40, 1.151, 0.05), 2)
MARGINS = (0.0, 0.05, 0.10, 0.20, 0.30)
CAPS = [("our fair place price under $2", 2.0), ("under $5", 5.0), ("under $10", 10.0)]
BANDS = [("$1 to $1.50", 1.0, 1.5), ("$1.50 to $2", 1.5, 2.0), ("$2 to $3", 2.0, 3.0), ("$3 to $5", 3.0, 5.0),
         ("$5 to $10", 5.0, 10.0), ("$10 and over", 10.0, np.inf)]


def places_paid(n: np.ndarray) -> np.ndarray:
    """TAB's rule for greyhounds: 3 places with 8 or more starters, 2 with 5 to 7, none with 4 or fewer."""
    n = np.asarray(n)
    return np.where(n >= 8, 3, np.where(n >= 5, 2, 0))


def _epoch(s) -> float:
    if not s:
        return np.nan
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return np.nan


def load_place(bdir: str) -> pd.DataFrame:
    """Per runner that ran in Betwatch's win-and-place files: TAB's first place price and when, Betwatch's opening place
    price, TAB's first win price and when. Keyed (date, normalised name); a name twice on a day is dropped."""
    rows = []
    for f in sorted(Path(bdir).glob("betwatch_VIC_GP_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh).get("races", []):
                for ru in r.get("runners", []):
                    if ru.get("scratched"):
                        continue
                    tb = (ru.get("books") or {}).get("Tab") or {}
                    pl, wn = tb.get("place") or {}, tb.get("win") or {}
                    pf, wf = pl.get("flucs") or [], wn.get("flucs") or []
                    rows.append({"date": r.get("date"), "dog_raw": ru.get("name"),
                                 "tp_first": pf[0][0] if pf else np.nan, "tp_at": _epoch(pf[0][1]) if pf else np.nan,
                                 "tp_open": pl.get("open") or np.nan,
                                 "tw_first": wf[0][0] if wf else np.nan, "tw_at": _epoch(wf[0][1]) if wf else np.nan})
    bw = pd.DataFrame(rows)
    if bw.empty:
        return bw
    bw["date"] = pd.to_datetime(bw.date, errors="coerce").dt.normalize()
    bw["_dn"] = gbm_v0.norm_name(bw.dog_raw.fillna(""))
    for c in ("tp_first", "tp_open", "tw_first"):
        bw[c] = pd.to_numeric(bw[c], errors="coerce")
    return bw.drop(columns="dog_raw").drop_duplicates(["date", "_dn"], keep=False)


def place_chance(race: np.ndarray, p: np.ndarray, k: np.ndarray, l2: float, l3: float) -> np.ndarray:
    """Each runner's chance of finishing in the first k (k constant in a race, 2 or 3; 0 gives nan), from win chances p
    summing to 1 in the race: 1st in proportion to p, 2nd to p ** l2 among those left, 3rd to p ** l3 among those left
    (Harville at l2 = l3 = 1). Races of each size are done together."""
    out = np.full(len(p), np.nan)
    order = np.argsort(race, kind="stable")
    rs, p_s, k_s = race[order], p[order], k[order]
    starts = np.flatnonzero(np.r_[True, rs[1:] != rs[:-1]])
    sizes = np.diff(np.r_[starts, len(rs)])
    for n in np.unique(sizes):
        st = starts[sizes == n]
        if n < 2:
            continue
        idx = st[:, None] + np.arange(n)[None, :]
        P, K = p_s[idx], k_s[st]
        P = P / P.sum(axis=1, keepdims=True)
        p2 = P ** l2
        p2 /= p2.sum(axis=1, keepdims=True)
        p3 = P ** l3
        p3 /= p3.sum(axis=1, keepdims=True)
        eye = np.eye(n, dtype=bool)
        with np.errstate(divide="ignore", invalid="ignore"):
            B = P[:, :, None] * p2[:, None, :] / (1 - p2[:, :, None])      # j 1st, l 2nd
        B[:, eye] = 0.0
        second = B.sum(axis=1)
        res = P + second
        if (K == 3).any() and n >= 3:
            with np.errstate(divide="ignore", invalid="ignore"):
                C = B[:, :, :, None] * p3[:, None, None, :] / (1 - p3[:, :, None, None] - p3[:, None, :, None])
            jl = np.arange(n)
            C[:, jl, :, jl] = 0.0        # i == j
            C[:, :, jl, jl] = 0.0        # i == l
            C[:, jl, jl, :] = 0.0        # j == l (already 0 in B)
            third = np.nan_to_num(C).sum(axis=(1, 2))
            res = np.where((K == 3)[:, None], res + third, res)
        res = np.where((K >= 2)[:, None], res, np.nan)
        out[order[idx.ravel()]] = res.ravel()
    return out


def bll(p: np.ndarray, y: np.ndarray) -> float:
    p = np.clip(np.asarray(p, float), 1e-9, 1 - 1e-9)
    y = np.asarray(y, float)
    return float(-(y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


def rescaled(price: np.ndarray, race: np.ndarray, k: np.ndarray) -> np.ndarray:
    """A price's place chance: 1 / price rescaled so the race adds to its places."""
    inv = 1 / np.asarray(price, float)
    s = pd.Series(inv).groupby(race).transform("sum").values
    return inv / s * k


def judge(m: np.ndarray, placed: np.ndarray, price: np.ndarray, q: np.ndarray, p: np.ndarray) -> str:
    """bets | placed | A/E vs ours | realised flat ROI | realised units | place BSP's return a bet (SE) | place BSP units"""
    n = int(m.sum())
    if not n:
        return "0 | | | | | | "
    y, pr, qq = placed[m], price[m], q[m]
    real = np.where(y == 1, pr - 1, -1.0)
    ev = qq * pr - 1
    hq = np.isfinite(ev)
    evs = f"{np.nanmean(ev):+.1%} ({np.nanstd(ev) / np.sqrt(max(hq.sum(), 1)):.1%})" if hq.any() else ""
    evu = f"{np.nansum(ev):+,.1f}" if hq.any() else ""
    return (f"{n:,} | {int(y.sum()):,} | {y.sum() / p[m].sum():.3f} | {real.mean():+.1%} | {real.sum():+,.1f} | "
            f"{evs} | {evu}")


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    pdir = os.environ.get("BETWATCH_PLACE_DIR", "")
    print(f"# {label}: round 88, TAB's fixed place price at the open, against the open model's place chance\n")
    if not pdir or not os.path.isdir(pdir) or not list(Path(pdir).glob("betwatch_VIC_GP_*.json.gz")):
        print("Betwatch's place prices (BETWATCH_PLACE_DIR; gh betwatch pull with place=yes) are needed: nothing to test")
        return 1
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, TAG, "c_v"):
        print(f"Test 98's fit (corr_{TAG}) is not in the walk cache: run round 86 first in the same job")
        return 1
    ran = x.is_ran.astype(bool).values
    in_r = np.zeros(len(x), bool)
    in_r[R["index"].values] = True        # runners the walk priced; the rest of corr_ carries TAB's book, not ours
    t = x[ran].reset_index(drop=True)
    race = t.race_id.values
    priced = pd.Series(in_r[ran]).groupby(race).transform("all").values
    pv = np.where(priced, R67.model_chance(t, "c_v"), np.nan)
    n_ran = pd.Series(np.ones(len(t))).groupby(race).transform("sum").values
    k = places_paid(n_ran)
    dates = np.asarray(pd.to_datetime(t.date.values).normalize())

    # Betfair's place BSP and place result, matched as add_bsp matches BSP
    bdir = os.environ.get("BETFAIR_DIR", "")
    t["_dn"] = gbm_v0.norm_name(t.dog_name.fillna("")).values
    t["date_n"] = dates
    if bdir and os.path.isdir(bdir):
        bf = gbm_v0.load(bdir)
        bf["PLACE_BSP"] = pd.to_numeric(bf.get("PLACE_BSP"), errors="coerce")
        bf = bf[(bf.STATE_CODE == "VIC") & (pd.to_numeric(bf.WIN_BSP, errors="coerce") > 1)]
        bf = bf.assign(date_n=pd.to_datetime(bf.date).dt.normalize())[["date_n", "dog", "PLACE_BSP", "placed"]]
        bf = bf.drop_duplicates(["date_n", "dog"], keep=False).rename(columns={"dog": "_dn", "placed": "bf_placed"})
        j = t[["date_n", "_dn"]].merge(bf, on=["date_n", "_dn"], how="left")
        assert len(j) == len(t), "Betfair duplicated runners"
        t["PLACE_BSP"], t["bf_placed"] = j.PLACE_BSP.values, j.bf_placed.values
    else:
        t["PLACE_BSP"], t["bf_placed"] = np.nan, np.nan
    fin = pd.to_numeric(t["finish"], errors="coerce").values if "finish" in t else np.full(len(t), np.nan)
    placed = np.where(np.isfinite(fin), (fin <= np.maximum(k, 1)).astype(float),
                      pd.to_numeric(t.bf_placed, errors="coerce").values)
    print(f"Runners that ran: {len(t):,} in {pd.Series(race).nunique():,} races; with the open model's chance "
          f"{np.mean(np.isfinite(pv)):.0%}; with a finishing place {np.mean(np.isfinite(fin)):.0%}, placed known for "
          f"{np.mean(np.isfinite(placed)):.0%}. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    bw = load_place(pdir)
    j = t[["date_n", "_dn"]].merge(bw.rename(columns={"date": "date_n"}), on=["date_n", "_dn"], how="left")
    assert len(j) == len(t), "Betwatch duplicated runners"
    for c in ("tp_first", "tp_at", "tp_open", "tw_first", "tw_at"):
        t[c] = j[c].values

    # 1. places paid, checked against Betfair's place result
    bk = pd.Series(t.bf_placed.values).groupby(race).transform(lambda s: s.sum() if s.notna().all() else np.nan).values
    both = np.isfinite(bk) & (k >= 2)
    first = ~pd.Series(race).duplicated().values
    print("## 1. The data\n")
    nb = int((both & first).sum())
    print(f"- places paid by TAB's rule: 3 in {np.mean(k[first] == 3):.0%} of races, 2 in {np.mean(k[first] == 2):.0%}, "
          f"none in {np.mean(k[first] == 0):.0%}; Betfair's place result agrees in "
          + (f"{np.mean((bk == k)[both & first]):.1%} of {nb:,} races with both" if nb else "no race (no Betfair file)"))
    agree = np.isfinite(fin) & np.isfinite(t.bf_placed.values.astype(float)) & both
    if agree.any():
        fp = (fin[agree] <= k[agree]).astype(float)
        print(f"- placed from the finishing order agrees with Betfair's place result for "
              f"{np.mean(fp == t.bf_placed.values[agree]):.1%} of {int(agree.sum()):,} runners")

    # 2. the discount, fitted before February 2025
    pre = (dates < np.datetime64(R63.SINCE))
    since = (dates >= np.datetime64(R63.SINCE)) & (dates < np.datetime64(END))
    okr = pd.Series(np.isfinite(pv) & np.isfinite(placed)).groupby(race).transform("all").values & (k >= 2)
    fit = pre & okr
    print(f"- the discount is fitted on {pd.Series(race[fit]).nunique():,} races before February 2025 "
          f"({int(fit.sum()):,} runners)\n")
    if pd.Series(race[fit]).nunique() < 2000:
        print("Fewer than 2,000 races before February 2025: the discount is fitted on the first half instead.\n")
        fit = okr & since & (dates < np.datetime64(R63.HALVES[1][1]))
    best, ll0 = None, None
    for l2 in GRID:
        for l3 in GRID:
            if l3 > l2 + 1e-9:
                continue
            ll = bll(place_chance(race[fit], pv[fit], k[fit], l2, l3), placed[fit])
            if l2 == 1.0 and l3 == 1.0:
                ll0 = ll
            if best is None or ll < best[0]:
                best = (ll, l2, l3)
    _, L2, L3 = best
    print("## 2. Our place chance\n")
    print(f"Fitted discount: 2nd place to the power {L2:.2f}, 3rd to the power {L3:.2f} (Harville is 1.00 and 1.00). "
          f"Placed log loss on the fitting races: Harville {ll0:.4f}, discounted {best[0]:.4f}.\n")
    t["pp_h"] = place_chance(race, np.nan_to_num(pv, nan=0.0), k, 1.0, 1.0)
    t["pp"] = place_chance(race, np.nan_to_num(pv, nan=0.0), k, L2, L3)
    pp, pph = t.pp.values, t.pp_h.values

    clean = (t.ded.fillna(0).values == 0)
    tp = t.tp_first.values.astype(float)
    full_tp = pd.Series(np.isfinite(tp) & (tp > 1)).groupby(race).transform("all").values
    full_bsp = pd.Series(t.PLACE_BSP.values > 1).groupby(race).transform("all").values
    tq_tab = np.where(full_tp, rescaled(np.where(tp > 1, tp, np.nan), race, k), np.nan)
    qb = np.where(full_bsp & (k >= 2), rescaled(np.where(t.PLACE_BSP.values > 1, t.PLACE_BSP.values, np.nan), race, k),
                  np.nan)
    sc = since & okr & clean & full_tp & np.isfinite(pv)
    book = (pd.Series(np.where(full_tp, 1 / tp, np.nan)).groupby(race).transform("sum").values / np.maximum(k, 1))
    wbook = pd.Series(1 / t.tw_first.values.astype(float)).groupby(race).transform("sum").values
    lag = (t.tp_at.values - t.tw_at.values) / 60
    print(f"Scored, February 2025 to 13 November 2026: {pd.Series(race[sc]).nunique():,} races with TAB's place price "
          f"on every runner at the open and no late scratching ({int(sc.sum()):,} runners); "
          f"{np.mean(np.isfinite(qb[sc])):.0%} of them with a place BSP.\n")
    print(f"- TAB's place book at its first prices, (sum of 1 / place price) / places: median "
          f"{np.nanmedian(book[sc & first]):.3f}, tenth {np.nanquantile(book[sc & first], 0.1):.3f}, ninetieth "
          f"{np.nanquantile(book[sc & first], 0.9):.3f}; its win book at its first prices: median "
          f"{np.nanmedian(wbook[sc & first]):.3f}")
    lg = lag[sc & np.isfinite(lag)]
    print(f"- TAB's first place price came within 5 minutes of its first win price for {np.mean(np.abs(lg) <= 5):.0%} "
          f"of runners; Betwatch's opening place price equals the first place price for "
          f"{np.mean((t.tp_open.values == tp)[sc & np.isfinite(t.tp_open.values)]):.0%}")
    lw, lp = np.log(t.tw_first.values.astype(float) - 1), np.log(tp - 1)
    for kk in (2, 3):
        mm = sc & (k == kk) & np.isfinite(lw) & np.isfinite(lp)
        if mm.sum() > 100:
            c = np.polyfit(lw[mm], lp[mm], 2)
            r2 = 1 - np.var(lp[mm] - np.polyval(c, lw[mm])) / np.var(lp[mm])
            print(f"- {kk} places: TAB's first place price is a curve of its first win price for {r2:.1%} of its "
                  f"variation (log odds, a quadratic)")
    print()

    print("| place chance | runners | binary log loss | Feb 2025 to Jan 2026 | Feb 2026 on | A/E |\n|---|---|---|---|---|---|")
    h1 = since & (dates < np.datetime64(R63.HALVES[1][1]))
    ev_m = sc & np.isfinite(qb) if np.isfinite(qb[sc]).any() else sc     # every row scored on the same runners
    for name, pc in (("ours, Harville", pph), (f"ours, discounted {L2:.2f} / {L3:.2f}", pp),
                     ("TAB's first place prices, rescaled", tq_tab), ("place BSP, rescaled", qb)):
        m = ev_m & np.isfinite(pc)
        print(f"| {name} | {int(m.sum()):,} | {bll(pc[m], placed[m]):.4f} | {bll(pc[m & h1], placed[m & h1]):.4f} | "
              f"{bll(pc[m & ~h1], placed[m & ~h1]):.4f} | {placed[m].sum() / pc[m].sum():.3f} |")

    print("\n## 3. By TAB's first place price\n")
    print("| TAB's first place price | runners | placed | A/E vs ours | A/E vs TAB's place book | A/E vs place BSP | "
          "flat ROI backing every runner at it |\n|---|---|---|---|---|---|---|")
    for name, lo, hi in BANDS:
        m = sc & (tp >= lo) & (tp < hi)
        if m.sum() < 200:
            continue
        mb = m & np.isfinite(qb)
        roi = np.where(placed[m] == 1, tp[m] - 1, -1.0).mean()
        print(f"| {name} | {int(m.sum()):,} | {int(placed[m].sum()):,} | {placed[m].sum() / pp[m].sum():.3f} | "
              f"{placed[m].sum() / tq_tab[m].sum():.3f} | {placed[mb].sum() / qb[mb].sum():.3f} | {roi:+.1%} |")

    print("\n## 4. Place bets at TAB's first place price: our place chance x the price at least 1 + the margin, flat\n")
    print("| our fair place price | margin | period | bets | placed | A/E vs ours | realised flat ROI | realised units | "
          "place BSP's return a bet (SE) | place BSP units |\n|---|---|---|---|---|---|---|---|---|---|")
    with np.errstate(divide="ignore", invalid="ignore"):
        fair = 1 / pp
        edge = pp * tp - 1
    for cname, cap in CAPS:
        for mg in MARGINS:
            b = sc & (edge >= mg) & (fair < cap)
            for pname, pm in (("all", np.ones(len(t), bool)), (R63.HALVES[0][0], h1), (R63.HALVES[1][0], ~h1)):
                print(f"| {cname} | {mg:.0%} | {pname} | {judge(b & pm, placed, tp, qb, pp)} |")

    print("\n## 5. Each way: the open model's win bets (the 2-point margin) with a place leg at TAB's first place price\n")
    paid = R68.paid_price(t)
    wb = R68.margin_bets(t, pv, 0.02) & sc
    won = t.won.values.astype(float)
    wreal = np.where(won[wb] == 1, paid[wb] - 1, -1.0)
    print(f"The win legs: {int(wb.sum()):,} bets, realised {wreal.sum():+,.1f} units ({wreal.mean():+.1%}).\n")
    print("| place leg | bets | placed | A/E vs ours | realised flat ROI | realised units | place BSP's return a bet (SE) | "
          "place BSP units |\n|---|---|---|---|---|---|---|---|")
    print(f"| every win bet | {judge(wb, placed, tp, qb, pp)} |")
    print(f"| only where the place leg is value too | {judge(wb & (edge >= 0), placed, tp, qb, pp)} |")
    print(f"| only where it is not | {judge(wb & (edge < 0), placed, tp, qb, pp)} |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "round 88"))
