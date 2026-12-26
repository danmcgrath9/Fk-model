"""Test 135: the band sheet in fewer orders, with BetMatic's queue in it (25 Dec 2026).

The founder passed on what the thoroughbred side learned at TAB's open: BetMatic hands a race's Market Open orders to the
bot one at a time, so few orders a race, the biggest first, get on and full sheets do not. The dogs' sheet carries about
ten price bands a dog and 25 orders a race. This asks what a smaller sheet would cost on paper, and what each sheet keeps
once every order has to wait its turn.

One set of models, fitted as the live ones are (Test 133's walk, the prize filled), prices every runner at all 28 ladder
prices. From those stakes (`sheet_orders.py`):
  - today's sheet, one order a band, as sent; the same with the likeliest band first
  - one, or up to two, nested orders a dog, for every dog and with a race held to 4, 6, 8, 10, 12 or 16 orders, the most
    valuable first
  - the thoroughbred rule: only the three shortest dogs in our own prices, two orders each
Each is scored twice. At TAB's first price, as every earlier test; and in the queue: the kth order of a race is looked at
QUEUE's first + (k - 1) x each seconds after TAB opened the race, bets if the price then is inside it, keeps looking every
second for a minute while the price is above it, and stops when it is below. TAB's prices by the second are Betwatch's.

    BSP_STATE=VIC WALK_WEIGHT=lagged ... WALK_TO=2026-09-01 python research/greyhound/topaz_round98.py DIR LABEL
    ROUND98_REUSE=yes ROUND98_QUEUE=8:1.1,12:1.5 ...           score again from the kept ladder (ladder_r98.npz, which
                                                                  stays in the Actions cache)

    ROUND98_REUSE=yes ROUND98_TRIES=60,20,10,5,2,0 ...         only how long an order over its ceiling keeps looking (27 Dec 2026)
    ROUND98_REUSE=yes ROUND98_CAPS=2.6738,4,5,99 ...            only the most on one dog, in units (26 Dec 2026)

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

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

import gbm_v0                      # noqa: E402
import open_brief as OB            # noqa: E402
import sheet_orders as O           # noqa: E402
import topaz_round32 as R32        # noqa: E402
import topaz_round80 as R80        # noqa: E402
import topaz_round81 as R81        # noqa: E402

GRID = R81.GRID
SECONDS = 180                      # TAB's price kept for every second to here
LOOKS = 60                         # an order over its ceiling is tried this many times, a second apart
KEPT = "ladder_r98.npz"
# (first look, seconds more for each order after it). The dogs' own arrivals on 19 and 20 Dec: the first order with the bot
# 7 seconds after BetMatic fired the race, the last at 14 to 18 with 23 to 29 orders; the horses' first price is read at 7 to
# 11 and 17 orders are worked by 20 to 26. An env input cannot hold a space, so the queues are split on a comma
QUEUES = os.environ.get("ROUND98_QUEUE", "8:0.4,9:0.85,12:1.6")
COLS = ("price", "ded", "q", "won", "full", "n_later")


def ladder(R, X, inv, later, models, lo=OB.SCORE_FROM, hi=OB.HOLDOUT, grid=GRID) -> np.ndarray:
    """Each runner's open-model chance at every ladder price, as topaz_prize_sheet.band_chances has it at two."""
    d, race, lp = R.date.values, R.race_id.values, X.lp_ours.values.astype(float)
    out = np.full((len(R), len(grid)), np.nan)
    for i, (M, bst) in enumerate(models):
        end = models[i + 1][0].start_time.to_datetime64() if i + 1 < len(models) else np.datetime64("2100-01-01")
        at = (d >= max(M.start_time.to_datetime64(), np.datetime64(lo))) & (d < min(end, np.datetime64(hi)))
        bad = pd.unique(race[at & ~(np.isfinite(inv) & np.isfinite(later) & np.isfinite(lp))])
        rows = np.flatnonzero(at & ~np.isin(race, bad))
        if bst is None or not len(rows):
            continue
        sh = R80.Sheet(X.iloc[rows], lp[rows], inv[rows], later[rows], race[rows],
                       lambda Z, b=bst: b.predict(Z, raw_score=True), hold_book=False)
        for j, g in enumerate(grid):
            out[rows, j] = sh.chance(np.full(len(rows), g))
    return out


def stakes(P: np.ndarray, ded: np.ndarray, grid=GRID, cap: float = OB.CAP) -> np.ndarray:
    """The live sheet's stake in units at each band (runners x bands), 0 where it has no order: the rule at both ends,
    each at the price paid there after TAB's deduction, the smaller quarter-Kelly stake (topaz_prize_sheet.sheet_bets).
    cap: the most of the bank on one dog."""
    got = 1 + (np.asarray(grid)[None, :] - 1) * (1 - ded[:, None])
    with np.errstate(divide="ignore", invalid="ignore"):
        ok = np.isfinite(P) & (P - 1 / got >= OB.MARGIN - 1e-12) & (1 / P < OB.FAIR_MAX)
        k = np.where(ok, np.nan_to_num(np.clip(OB.KELLY * (got * P - 1) / (got - 1), 0, cap)) / OB.UNIT, 0.0)
    return np.where(ok[:, :-1] & ok[:, 1:], np.minimum(k[:, :-1], k[:, 1:]), 0.0)


def seconds_of(r: dict, n: int = SECONDS) -> list:
    """[(date, dog, TAB's price at each second from the race's first TAB price)], nan before the dog's first price; none
    for a dog scratched."""
    runners = []
    for ru in r.get("runners", []):
        fl = sorted(((float(p), R32.ts(t)) for p, t in ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or []
                     if p and float(p) > 1 and not np.isnan(R32.ts(t))), key=lambda f: f[1])
        if fl:
            runners.append((ru, fl))
    if not runners:
        return []
    t0 = min(fl[0][1] for _, fl in runners)
    out = []
    for ru, fl in runners:
        if ru.get("scratched"):
            continue
        v = np.full(n + 1, np.nan, dtype=np.float32)
        for p, t in fl:
            if t - t0 > n:
                break
            v[int(np.ceil(max(t - t0, 0))):] = p
        out.append((r.get("date"), ru.get("name"), v))
    return out


def paths(t: pd.DataFrame, bdir: str) -> np.ndarray:
    """TAB's price by the second for each runner of t (runners x seconds), nan where it is not found once that day."""
    rows, vs = [], []
    lo, hi = f"{t.date.min():%Y-%m}", f"{t.date.max():%Y-%m}"
    for f in sorted(Path(bdir).glob(os.environ.get("BETWATCH_GLOB", "betwatch_VIC_G_*.json.gz"))):
        if not lo <= f.name[-15:-8] <= hi:
            continue
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh).get("races", []):
                for day, dog, v in seconds_of(r):
                    rows.append((day, dog))
                    vs.append(v)
    b = pd.DataFrame(rows, columns=["date", "dog"])
    b = b.assign(date=pd.to_datetime(b.date, errors="coerce"), _dn=gbm_v0.norm_name(b.dog.fillna("")), i=np.arange(len(b)))
    b = b.drop_duplicates(["date", "_dn"], keep=False)
    m = t[["date"]].assign(_dn=gbm_v0.norm_name(t.dog_name.fillna(""))).merge(b[["date", "_dn", "i"]], on=["date", "_dn"], how="left")
    out = np.full((len(t), SECONDS + 1), np.nan, dtype=np.float32)
    ok = m.i.notna().values
    if ok.any():
        out[ok] = np.stack(vs)[m.i[ok].astype(int).values]
    return out


# ---- the sheets: every order as (race's place in the queue, row, low, high, stake) ------------------------------------

def orders(send: list, race: np.ndarray, grid=GRID) -> pd.DataFrame:
    """send: [(row, first band, last band, stake)] in each race's own order."""
    lo, hi = O.cents(grid)
    o = pd.DataFrame(send, columns=["row", "a", "b", "u"])
    o["race"] = race[o.row.values] if len(o) else []
    o["place"] = o.groupby("race").cumcount()
    return o.assign(lo=lo[o.a.values.astype(int)], hi=hi[o.b.values.astype(int)])


def bands_as_sent(s: np.ndarray) -> list:
    r, j = np.nonzero(s > 0)
    return [(int(i), int(k), int(k), float(s[i, k])) for i, k in zip(r, j)]


def likeliest_first(s: np.ndarray, w: np.ndarray, race: np.ndarray, least: float = 0.0) -> list:
    r, j = np.nonzero((s > 0) & (w >= least))
    o = np.lexsort((-w[r, j], race[r]))
    return [(int(r[x]), int(j[x]), int(j[x]), float(s[r[x], j[x]])) for x in o]


def at_first(o: pd.DataFrame, first: np.ndarray) -> tuple:
    """(orders that bet, the price each bets at) at TAB's first price."""
    p = first[o.row.values]
    return (p >= o.lo.values - 1e-9) & (p <= o.hi.values + 1e-9), p


def in_queue(o: pd.DataFrame, path: np.ndarray, first_s: float, each_s: float, chunk: int = 100_000, looks: int = LOOKS) -> tuple:
    """(orders that bet, the price each bets at) when the kth order of a race is looked at first_s + (k - 1) each_s seconds
    after the open, and an order over its ceiling is looked at again for `looks` seconds more."""
    hit, at = np.zeros(len(o), bool), np.full(len(o), np.nan)
    start = np.rint(first_s + each_s * o.place.values).astype(int)
    row, lo, hi = o.row.values, o.lo.values, o.hi.values
    for i in range(0, len(o), chunk):
        x = slice(i, i + chunk)
        when = np.minimum(start[x, None] + np.arange(looks + 1)[None, :], path.shape[1] - 1)
        P = path[row[x, None], when]
        with np.errstate(invalid="ignore"):
            under, inside = P < lo[x, None] - 1e-6, (P >= lo[x, None] - 1e-6) & (P <= hi[x, None] + 1e-6)
        end = np.where(under.any(axis=1), under.argmax(axis=1), looks + 1)
        f = np.where(inside.any(axis=1), inside.argmax(axis=1), looks + 1)
        hit[x] = f < end
        at[x] = P[np.arange(len(P)), np.minimum(f, looks)]
    return hit, at


def score(o: pd.DataFrame, bet: tuple, t: dict, m: np.ndarray) -> dict:
    """The bets on the rows in m with a BSP."""
    hit, price = bet
    row, u = o.row.values, o.u.values
    y = hit & m[row] & t["full"][row].astype(bool)
    paid = 1 + (np.where(y, price, 1.0) - 1) * (1 - t["ded"][row])
    v = np.where(y, u * (paid * np.nan_to_num(t["q"][row]) - 1), 0.0)
    r = np.where(y, u * np.where(t["won"][row] == 1, paid - 1, -1.0), 0.0)
    k = pd.Series(row[y]).value_counts()
    return dict(dogs=int(len(k)), staked=float(u[y].sum()), units=float(v.sum()), real=float(r.sum()),
                day=pd.Series(v).groupby(t["date"][row]).sum())


def twice(o: pd.DataFrame, bet: tuple, first: tuple, m: np.ndarray) -> int:
    """Dogs with more on, by a tenth or more, than the sheet asks for at TAB's first price."""
    n = int(o.row.max()) + 1 if len(o) else 0
    a = np.bincount(o.row.values, weights=np.where(bet[0], o.u.values, 0.0), minlength=n)
    b = np.bincount(o.row.values, weights=np.where(first[0], o.u.values, 0.0), minlength=n)
    return int(((a > 1.1 * b) & (b > 0) & m[:n]).sum())


def sheets(z: dict) -> dict:
    """{name: orders} of every sheet tested, from the kept ladder."""
    race, day = z["race"], z["date"]
    s = stakes(z["P"], z["ded"])
    s[~np.isfinite(z["pred"])] = 0.0
    w = np.zeros_like(s)                                       # each half's misses are read off the other half
    early = day < np.datetime64(OB.HALF)
    for here, there in ((early, ~early), (~early, early)):
        w[here] = O.landing(z["pred"][here], O.misses(z["pred"][there], z["price"][there]), GRID)
    fits = O.fit(s, w, GRID, 2)
    ones = [f[:1] for f in fits]
    order = np.lexsort((-z["ours"], race))
    rank = np.empty(len(race), int)
    rank[order] = pd.Series(np.ones(len(race))).groupby(race[order]).cumcount().values
    top3 = [f if rank[i] < 3 else [] for i, f in enumerate(fits)]
    four = lambda got: [x[:4] for x in got]                    # noqa: E731
    out = {"today: every band, as sent": bands_as_sent(s),
           "every band, likeliest first": likeliest_first(s, w, race),
           "bands with 2% or more chance, likeliest first": likeliest_first(s, w, race, 0.02),
           "one order a dog, every dog": four(O.allot(ones, race, 99)),
           "up to two a dog, every dog": four(O.allot(fits, race, 99))}
    for cap in (4, 6, 8):
        out[f"up to two a dog, {cap} a race"] = four(O.allot(fits, race, cap))
    for cap in (6, 8):                                     # as they would be sent at $50 a unit: $5 steps, none under $5
        out[f"up to two a dog, {cap} a race, in $5 steps"] = [(r, a, b, round(u * 10) / 10) for r, a, b, u in four(O.allot(fits, race, cap))
                                                              if round(u * 10) >= 1]
    more = O.deeper(fits, s, w, GRID, 4)
    for most in (3, 4):
        f = [x[:most] for x in more]
        for cap in (8, 12, 99):
            name = f"up to {('three', 'four')[most - 3]} a dog, " + (f"{cap} a race" if cap < 99 else "every dog")
            out[name] = four(O.allot(f, race, cap))
            out[name + ", in $5 steps"] = [(r, a, b, round(u * 10) / 10) for r, a, b, u in out[name] if round(u * 10) >= 1]
    out["the live small sheet, as built"] = O.small(s, z["pred"], race, GRID)        # topaz_sheet.small_sheet, its own miss table
    out["one a dog, 6 a race"] = four(O.allot(ones, race, 6))
    out["our three shortest dogs, up to two each"] = four(O.allot(top3, race, 99))
    return {k: orders(v, race) for k, v in out.items()}


def report(z: dict, queues: list) -> None:
    sh, day = sheets(z), z["date"]
    whole = np.isfinite(z["path"]).any(axis=1)
    print(f"\n{int(np.isfinite(z['P']).any(axis=1).sum()):,} runners priced on the ladder in "
          f"{pd.unique(z['race'][np.isfinite(z['P']).any(axis=1)]).size:,} races; TAB's prices by the second for {whole.mean():.1%}")
    k, clean = np.isfinite(z["pred"]) & (z["price"] > 1), z["n_later"] == 0
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = np.log(z["price"] / z["pred"])
    print("TAB's first price against the TAB-open model's, 10th, 50th and 90th in a hundred, by the predicted price: " + "; ".join(
        f"{n} " + " ".join(f"{np.exp(v):.2f}" for v in np.quantile(gap[k & (O.bucket(z['pred']) == b)], (.1, .5, .9)))
        for b, n in enumerate(("under $3", "$3 to $6", "$6 to $12", "over $12")) if (k & (O.bucket(z['pred']) == b)).any()))
    print("the same misses for the live sheet, every 20th of the way from the least to the most (log):")
    for b, v in enumerate(O.misses(z["pred"][k], z["price"][k], 21)):
        print(f"  bucket {b}: " + ", ".join(f"{x:.3f}" for x in v))
    allm = np.ones(len(day), bool)
    parts = [("all", allm), ("Feb 2025 to Jan 2026", day < np.datetime64(OB.HALF)), ("Feb to Aug 2026", day >= np.datetime64(OB.HALF)),
             ("nothing scratched after the open", clean)]
    first = {n: at_first(o, z["price"]) for n, o in sh.items()}
    base = sh["today: every band, as sent"]
    for title, how in [("at TAB's first price", None)] + [(f"in the queue, first order at {a:g} seconds, {b:g} more each", (a, b))
                                                          for a, b in queues]:
        print(f"\n### {title}\n")
        print("| sheet | orders a race, median (9 in 10 under) | dogs a race | dogs bet | units staked | corrected BSP units | per unit | "
              "against today's (SE) | realised units | " + " | ".join(n for n, _ in parts[1:]) + (" | more on than asked" if how else "") + " |")
        print("|" + "---|" * (12 + bool(how)))
        got = {n: (first[n] if how is None else in_queue(o, z["path"], *how)) for n, o in sh.items()}
        ref = score(base, got["today: every band, as sent"], z, allm)["day"]
        for n, o in sh.items():
            per = o.groupby("race").size()
            a = [score(o, got[n], z, m) for _, m in parts]
            d = a[0]["day"].sub(ref, fill_value=0.0)
            print(f"| {n} | {per.median():.0f} ({per.quantile(.9):.0f}) | {o.groupby('race').row.nunique().median():.0f} | {a[0]['dogs']:,} | "
                  f"{a[0]['staked']:,.0f} | {a[0]['units']:+,.1f} | {a[0]['units'] / max(a[0]['staked'], 1e-9):+.1%} | {d.sum():+,.1f} "
                  f"({d.std() * np.sqrt(len(d)):.1f}) | {a[0]['real']:+,.1f} | " + " | ".join(f"{x['units']:+,.1f}" for x in a[1:])
                  + (f" | {twice(o, got[n], first[n], allm):,}" if how else "") + " |")


def fall(day: pd.Series) -> float:
    """The deepest fall of a running total, from the start or its best day."""
    c = np.concatenate([[0.0], day.sort_index().cumsum().values])
    return float((np.maximum.accumulate(c) - c).max())


def caps(z: dict, tops: list) -> None:
    """The live sheet with the most on one dog at each of `tops` units (26 Dec 2026, founder: "5u should be max"), at TAB's
    first price: the whole sheet, then only the dogs the first cap holds back. A quarter of Kelly either way."""
    race, day = z["race"], z["date"]
    allm, base, held = np.ones(len(day), bool), None, None
    halves = [day < np.datetime64(OB.HALF), day >= np.datetime64(OB.HALF)]
    print("\n### The most on one dog, at TAB's first price\n")
    print("| sheet | most on one dog | dogs bet | units staked | corrected BSP units | per unit | against the first cap (SE) | each half | "
          "realised units | deepest fall, realised | most staked in a day | dogs over the first cap | their units staked | "
          "their corrected BSP units (per unit) | their realised units | their winners |")
    print("|" + "---|" * 16)
    for name in ("every band", "small, as built"):
        base = None
        for top in tops:
            s = stakes(z["P"], z["ded"], cap=top * OB.UNIT)
            s[~np.isfinite(z["pred"])] = 0.0
            o = orders(bands_as_sent(s) if name == "every band" else O.small(s, z["pred"], race, GRID), race)
            bet = at_first(o, z["price"])
            a, h = score(o, bet, z, allm), [score(o, bet, z, m)["units"] for m in halves]
            row, y = o.row.values, bet[0] & z["full"][o.row.values].astype(bool)
            on = np.bincount(row[y], weights=o.u.values[y], minlength=len(day))
            pay = np.where(on > 0, 1 + (z["price"] - 1) * (1 - z["ded"]), 1.0)
            real = np.where(on > 0, on * np.where(z["won"] == 1, pay - 1, -1.0), 0.0)
            if base is None:
                base, held = a["day"], on >= top - 0.051        # an order's step is a tenth of a unit
            d = a["day"].sub(base, fill_value=0.0)
            b = held & (on > 0)
            v = (on * (pay * np.nan_to_num(z["q"]) - 1))[b].sum()
            print(f"| {name} | {on.max():.2f}u | {a['dogs']:,} | {a['staked']:,.0f} | {a['units']:+,.1f} | {a['units'] / a['staked']:+.1%} | "
                  f"{d.sum():+,.1f} ({d.std() * np.sqrt(len(d)):.1f}) | {h[0]:+,.1f}, {h[1]:+,.1f} | {a['real']:+,.1f} | "
                  f"{fall(pd.Series(real).groupby(day).sum()):,.1f} | {pd.Series(on).groupby(day).sum().max():,.1f} | {int(b.sum())} | "
                  f"{on[b].sum():,.0f} | {v:+,.1f} ({v / max(on[b].sum(), 1e-9):+.1%}) | {real[b].sum():+,.1f} | {int(z['won'][b].sum())} |")


def build(d: str, label: str, t0: float) -> dict:
    import topaz_prize as P
    import topaz_prize_sheet as S
    t, R, XR, _, models, filled, _ = P.priced_twice(d, label, t0)
    if not ((t.race_id.values == R.race_id.values).all() and len(t) == len(XR) and (XR.index == np.arange(len(XR))).all()):
        raise ValueError("the table and the inputs are not row for row")
    pred, _ = R80.walk_tab_open(R, XR)
    inv, later = S.field_prices(R, pred, R80.usual_book(R))
    print(f"- the TAB-open model walked: {(time.monotonic() - t0) / 60:.0f} minutes in", flush=True)
    m = (R.date.values >= np.datetime64(OB.SCORE_FROM)) & (R.date.values < np.datetime64(OB.HOLDOUT))
    P28 = ladder(R, XR, inv, later, models)
    print(f"- the ladder priced: {(time.monotonic() - t0) / 60:.0f} minutes in", flush=True)
    with np.errstate(divide="ignore"):
        z = {"P": P28[m].astype(np.float32), "pred": (1 / inv)[m], "ours": XR.lp_ours.values.astype(float)[m],
             "race": pd.factorize(t.race_id.values[m])[0], "date": t.date.values[m].astype("datetime64[D]"),
             **{c: np.nan_to_num(t[c].values[m].astype(float)) if c != "q" else t[c].values[m].astype(float) for c in COLS},
             "path": paths(R.loc[m, ["date", "dog_name"]].reset_index(drop=True), os.environ["BETWATCH_DIR"])}
    # the open model at TAB's actual first price, as the check that this is the walk the other tests score
    z["open"] = np.asarray(filled, float)[m]
    return z


def tries(z: dict, seconds: list, queues: list) -> None:
    """The live small sheet with an order over its ceiling looked at again for each of `seconds` (27 Dec 2026: one such order
    held the shared session for 95 seconds while the next races' orders waited). The first is the one the others are measured
    against. The hold itself is not in here: each order is timed as if no other were repeating."""
    o, day, allm = sheets(z)["the live small sheet, as built"], z["date"], np.ones(len(z["date"]), bool)
    halves = [day < np.datetime64(OB.HALF), day >= np.datetime64(OB.HALF)]
    print("\n### How long an order over its ceiling keeps looking, the live small sheet\n")
    print("| first order, each after it | seconds | dogs bet | units staked | corrected BSP units | per unit | against the first (SE) | "
          "each half | realised units | orders that bet after their first look | orders over their ceiling at the first look |")
    print("|" + "---|" * 11)
    for q in queues:
        base, once = None, in_queue(o, z["path"], *q, looks=0)
        start = np.minimum(np.rint(q[0] + q[1] * o.place.values).astype(int), z["path"].shape[1] - 1)
        with np.errstate(invalid="ignore"):
            over = z["path"][o.row.values, start] > o.hi.values + 1e-6
        for n in seconds:
            bet = in_queue(o, z["path"], *q, looks=int(n))
            a = score(o, bet, z, allm)
            base = a["day"] if base is None else base
            d = a["day"].sub(base, fill_value=0.0)
            print(f"| {q[0]:g} s, {q[1]:g} s | {int(n)} | {a['dogs']:,} | {a['staked']:,.0f} | {a['units']:+,.1f} | "
                  f"{a['units'] / max(a['staked'], 1e-9):+.1%} | {d.sum():+,.1f} ({d.std() * np.sqrt(len(d)):.1f}) | "
                  + ", ".join(f"{score(o, bet, z, h)['units']:+,.1f}" for h in halves)
                  + f" | {a['real']:+,.1f} | {int((bet[0] & ~once[0]).sum()):,} | {int(over.sum()):,} of {len(o):,} |")


def main(d: str, label: str) -> int:
    t0 = time.monotonic()
    keep = Path(os.environ.get("WALK_CACHE_DIR", ".")) / KEPT
    if os.environ.get("ROUND98_REUSE") == "yes":
        z = dict(np.load(keep, allow_pickle=False))
        print(f"# {label}\n\nScored from the kept ladder.")
    else:
        z = build(d, label, t0)
        keep.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(keep, **z)
    tt = pd.DataFrame({c: z[c] for c in COLS})
    b, paid, u = OB.bets(tt, z["open"])
    y = b & tt.full.values.astype(bool)
    print(f"\nThe open model at TAB's first price, for scale: {int(y.sum()):,} bets, {u[y].sum():,.0f} units staked, "
          f"{(u * (paid * tt.q.values - 1))[y].sum():+,.1f} corrected BSP units")
    if os.environ.get("ROUND98_TRIES"):                     # seconds an order over its ceiling keeps looking
        tries(z, [int(v) for v in os.environ["ROUND98_TRIES"].split(",")], [tuple(float(v) for v in q.split(":")) for q in QUEUES.split(",")])
        print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
        return 0
    if os.environ.get("ROUND98_CAPS"):                      # the first is the one the others are measured against
        caps(z, [float(v) for v in os.environ["ROUND98_CAPS"].split(",")])
        print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
        return 0
    report(z, [tuple(float(v) for v in q.split(":")) for q in QUEUES.split(",")])
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Test 135: the band sheet in fewer orders"))
