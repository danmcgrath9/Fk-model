"""Test 139: the price TAB gives at the open against the price it shows (27 Dec 2026).

The bot's own log on 26 and 27 December: it looked at a dog, saw $3.60, placed the bet in the same second, and TAB answered
"odds changed to 3". The price every test and paper bet has used is Betwatch's first TAB price, which is what TAB SHOWS. On
those two mornings the price TAB GAVE was the one the feed showed 30 to 40 seconds later. So:

  1. how often TAB's shown price has changed by then, month by month (prices only, no results), to see whether this is new
  2. the live small sheet and the open model on Test 135's kept ladder, when an order is let in on the price shown and paid
     the price the feed shows LAG seconds later, refused if that is under its minimum
  3. the first two minutes of TAB's prices for the paper bets' days, sealed, to mark those bets at the price TAB gave

    ROUND99_LAGS=0,20,30,40,60 python research/greyhound/topaz_round99.py DIR LABEL     (BETWATCH_DIR, WALK_CACHE_DIR)

Counts, sums and rates only: no race, dog or price is printed outside the sealed lines.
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

LAGS = tuple(int(v) for v in os.environ.get("ROUND99_LAGS", "0,20,30,40,60").split(","))
SEAL_FROM = os.environ.get("ROUND99_SEAL_FROM", "")                      # YYYY-MM-DD: seal the opening paths from this day


def moved(first: np.ndarray, later: np.ndarray) -> dict:
    """Of runners priced at both: the share the same, shorter and longer, and the average price then over the first."""
    ok = np.isfinite(first) & np.isfinite(later) & (first > 1)
    a, b = first[ok], later[ok]
    if not len(a):
        return dict(n=0, same=np.nan, shorter=np.nan, longer=np.nan, ratio=np.nan)
    return dict(n=int(len(a)), same=float(np.mean(np.isclose(a, b))), shorter=float(np.mean(b < a - 1e-6)),
                longer=float(np.mean(b > a + 1e-6)), ratio=float(np.mean(b / a)))


def as_given(o: pd.DataFrame, path: np.ndarray, first_s: float, each_s: float, lag: int, looks: int = 8) -> tuple:
    """(orders that bet, the price each is given): an order goes in on the price shown when its turn comes, and TAB gives it
    the price the feed shows `lag` seconds later. Under its minimum is the end of the order; over its ceiling it is put back
    and tried again a second later, `looks` times in all, as BetMatic does (Test 138)."""
    n = path.shape[1] - 1
    start = np.rint(first_s + each_s * o.place.values).astype(int)
    row, lo, hi = o.row.values, o.lo.values, o.hi.values
    hit, at, done = np.zeros(len(o), bool), np.full(len(o), np.nan), np.zeros(len(o), bool)
    for k in range(looks):
        s = np.minimum(start + k, n)
        shown, given = path[row, s], path[row, np.minimum(s + lag, n)]
        with np.errstate(invalid="ignore"):
            under = (shown < lo - 1e-6) | (given < lo - 1e-6)
            inside = (shown >= lo - 1e-6) & (shown <= hi + 1e-6) & (given >= lo - 1e-6) & (given <= hi + 1e-6)
        new = ~done & inside
        hit |= new
        at[new] = given[new]
        done |= inside | under
    return hit, at


def opening(races: list) -> list:
    """[(date, track, race, number, dog, [[seconds after the race's first TAB price, price], ...])] to two minutes."""
    import topaz_round32 as R32
    out = []
    for r in races:
        rs = []
        for ru in r.get("runners", []):
            fl = sorted(((R32.ts(t), float(p)) for p, t in ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or []
                         if p and float(p) > 1 and not np.isnan(R32.ts(t))))
            if fl:
                rs.append((ru, fl))
        if not rs:
            continue
        t0 = min(fl[0][0] for _, fl in rs)
        for ru, fl in rs:
            out.append((r.get("date"), r.get("track"), r.get("number"), ru.get("number"), ru.get("name"),
                        [[round(t - t0, 1), p] for t, p in fl if t - t0 <= 120]))
    return out


def by_month(bdir: str, t0: float) -> list:
    import topaz_round98 as R98
    print("\n## How far TAB's shown price has moved, every runner under $15 at the first price\n")
    print("| month | races | runners | the same 30 s on | shorter | longer | 40 s on: the same | shorter | longer | average price against the first | 60 s on: shorter |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|")
    keep = []
    for f in sorted(Path(bdir).glob(os.environ.get("BETWATCH_GLOB", "betwatch_VIC_G_*.json.gz"))):
        month = f.name[-15:-8]
        if month < os.environ.get("ROUND99_FROM", "2024-01"):
            continue
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            races = json.load(fh).get("races", [])
        vs = [v for r in races for _, _, v in R98.seconds_of(r)]
        if SEAL_FROM and month >= SEAL_FROM[:7]:
            keep += [x for x in opening(races) if str(x[0]) >= SEAL_FROM]
        if not vs:
            continue
        V = np.stack(vs)
        V = V[(V[:, 0] < 15) & (V[:, 0] > 1)]
        a, b, c = (moved(V[:, 0], V[:, s]) for s in (30, 40, 60))
        print(f"| {month} | {len(races):,} | {b['n']:,} | {a['same']:.0%} | {a['shorter']:.0%} | {a['longer']:.0%} | {b['same']:.0%} | "
              f"{b['shorter']:.0%} | {b['longer']:.0%} | {b['ratio']:.3f} | {c['shorter']:.0%} |", flush=True)
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes in")
    return keep


def on_the_sheet(z: dict) -> None:
    import open_brief as OB
    import topaz_round98 as R98
    day, allm = z["date"], np.ones(len(z["date"]), bool)
    halves = [day < np.datetime64(OB.HALF), day >= np.datetime64(OB.HALF)]
    print("\n## The live small sheet when TAB gives the price its feed shows later (Test 135's 19 months, first look 1 second "
          "after the price, 0.55 for each order after it)\n")
    print("| sheet | seconds the feed is behind | dogs bet | units staked | corrected BSP units | per unit | against none (SE) | each half | realised units |\n"
          + "|---|---|---|---|---|---|---|---|---|")
    every, moved_dogs = R98.sheets(z), None
    for nm, name in (("small", "the live small sheet, as built"), ("band", "today: every band, as sent")):
        o, base = every[name], None
        for lag in LAGS:
            bet = as_given(o, z["path"], 1, 0.55, lag)
            a = R98.score(o, bet, z, allm)
            base = a["day"] if base is None else base
            d = a["day"].sub(base, fill_value=0.0)
            print(f"| {nm} | {lag} | {a['dogs']:,} | {a['staked']:,.0f} | {a['units']:+,.1f} | {a['units'] / max(a['staked'], 1e-9):+.1%} | "
                  f"{d.sum():+,.1f} ({d.std() * np.sqrt(len(d)):.1f}) | "
                  + ", ".join(f"{R98.score(o, bet, z, h)['units']:+,.1f}" for h in halves) + f" | {a['real']:+,.1f} |", flush=True)
    # November and December 2026 move far more often than these 19 months: the same, on only the dogs whose price moved
    p0, p40 = z["path"][:, 0], z["path"][:, 40]
    with np.errstate(invalid="ignore"):
        moved_dogs = np.isfinite(p0) & np.isfinite(p40) & ~np.isclose(p0, p40)
    print(f"\n### Only the {int(moved_dogs.sum()):,} dogs whose price had changed 40 seconds on\n\n| sheet | seconds | dogs bet | units staked | "
          "corrected BSP units | per unit | realised units |\n|---|---|---|---|---|---|---|")
    for nm, name in (("small", "the live small sheet, as built"), ("band", "today: every band, as sent")):
        for lag in (0, 40):
            a = R98.score(every[name], as_given(every[name], z["path"], 1, 0.55, lag), z, moved_dogs)
            print(f"| {nm} | {lag} | {a['dogs']:,} | {a['staked']:,.0f} | {a['units']:+,.1f} | {a['units'] / max(a['staked'], 1e-9):+.1%} | {a['real']:+,.1f} |")
    tt = pd.DataFrame({c: z[c] for c in R98.COLS})
    b, _, u = OB.bets(tt, z["open"])
    y = b & tt.full.values.astype(bool)
    print("\n### The open model's paper bets, paid the price shown later whatever it is\n\n| seconds | bets with a price then | units staked | "
          "corrected BSP units | per unit | realised units | shorter | longer |\n|---|---|---|---|---|---|---|---|")
    for lag in LAGS:
        p = z["path"][:, lag].astype(float)
        m = y & np.isfinite(p) & (p > 1)
        paid = 1 + (p - 1) * (1 - tt.ded.values)
        w = moved(z["path"][m, 0].astype(float), p[m])
        v, r = (u * (paid * tt.q.values - 1))[m].sum(), (u * np.where(tt.won.values == 1, paid - 1, -1.0))[m].sum()
        print(f"| {lag} | {int(m.sum()):,} | {u[m].sum():,.0f} | {v:+,.1f} | {v / u[m].sum():+.1%} | {r:+,.1f} | {w['shorter']:.0%} | {w['longer']:.0%} |")


def main(d: str, label: str) -> int:
    t0 = time.monotonic()
    print(f"# {label}")
    keep = by_month(os.environ["BETWATCH_DIR"], t0)
    import topaz_round98 as R98
    f = Path(os.environ.get("WALK_CACHE_DIR", ".")) / R98.KEPT
    if f.exists():
        on_the_sheet(dict(np.load(f, allow_pickle=False)))
    else:
        print(f"\n{R98.KEPT} is not in the walk cache: the sheet is not scored")
    if keep:
        from greyhound import sealed
        lines, sha = sealed.seal(json.dumps({"day": SEAL_FROM, "rows": keep}).encode())
        print(f"\n{len(keep):,} runners' opening prices from {SEAL_FROM}, sealed, sha256 {sha}")
        print("\n".join(lines))
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Test 139: the price TAB gives"))
