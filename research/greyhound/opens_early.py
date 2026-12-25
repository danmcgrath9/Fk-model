"""Would a sheet sent at 3am on race day be in before TAB opens? (26 Dec 2026, founder: "do all states starting tomorrow
morning at 3am if that covers the prices"). No model and no bets: Betwatch's history (gh betwatch, mode=pull,
locations=Australia) says when each race first had a TAB price.

Per state (VIC, SA, WA, TAS): the races with a TAB price, the share first priced before 3am Melbourne on race day, and
the clock at the 1st, 10th and 50th race in a hundred of the rest; then each track and weekday where more than one race in twenty
was priced before 3am, with how long before. Counts and times only.

    python research/greyhound/opens_early.py BETWATCH_DIR [--from 2026-08] [--at 3]
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

import pandas as pd

MEL = "Australia/Melbourne"
STATES = ["VIC", "SA", "WA", "TAS"]


def races(d: str, a: str) -> pd.DataFrame:
    """One row a race: state, track, date, start and TAB's first price time (its earliest dog's), Melbourne clock."""
    rows = []
    for f in sorted(Path(d).glob("betwatch_AU_G_*.json.gz")):
        if f.name[-15:-8] < a:
            continue
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh).get("races", []):
                t = [fl[0][1] for ru in r.get("runners") or []
                     if (fl := [x for x in ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or [] if x[0]])]
                rows.append({"state": str(r.get("location") or "").upper(), "track": str(r.get("track") or "?"), "date": r.get("date"),
                             "start": r.get("start"), "tab": min(t) if t else None})
    x = pd.DataFrame(rows, columns=["state", "track", "date", "start", "tab"])
    for c in ("start", "tab"):
        x[c] = pd.to_datetime(x[c], utc=True, errors="coerce").dt.tz_convert(MEL)
    return x[x.state.isin(STATES)].dropna(subset=["start"])


def early(x: pd.DataFrame, at: float = 3) -> pd.DataFrame:
    """The races with a TAB price, with `hours`: from `at` o'clock on race day (Melbourne) to TAB's first price; under 0 is missed."""
    x = x.dropna(subset=["tab"]).copy()
    # the meeting's own day: a late race in WA starts after midnight in Melbourne
    x["hours"] = (x.tab - pd.to_datetime(x.date).dt.tz_localize(MEL)).dt.total_seconds() / 3600 - at
    x["missed"] = x.hours <= 0
    x["weekday"] = pd.to_datetime(x.date).dt.day_name().str[:3]
    return x


def clashes(x: pd.DataFrame, busy: float = 4) -> tuple:
    """(races, races that find the bot still on another, median and longest wait in seconds) when it works one race at a time,
    `busy` seconds each, in the order TAB prices them (26 Dec 2026: a race's 8 orders took it 4 seconds)."""
    free, waits = None, []
    for t in x.tab.dropna().sort_values():
        w = max(0.0, (free - t).total_seconds()) if free is not None else 0.0
        waits.append(w)
        free = t + pd.Timedelta(seconds=w + busy)
    late = pd.Series([w for w in waits if w > 0], dtype=float)
    return len(waits), len(late), float(late.median()) if len(late) else 0.0, float(late.max()) if len(late) else 0.0


def clock(h: float, at: float) -> str:
    m = round((h + at) * 60)
    return f"{m // 60}:{m % 60:02d}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--from", dest="a", default="2026-08"); ap.add_argument("--at", type=float, default=3)
    a = ap.parse_args()
    raw = races(a.dir, a.a)
    if raw.empty:
        print("no races read"); return 1
    x = early(raw, a.at)
    print(f"# TAB's first price against orders sent at {clock(0, a.at)} on race day, {x.start.min():%d %b %Y} to {x.start.max():%d %b %Y}\n")
    print("| state | races with a TAB price | priced before the send | 1st, 10th, 50th in a hundred of the rest | last 30 days: races, before the send |\n|---|---|---|---|---|")
    last = x.start >= x.start.max() - pd.Timedelta(days=30)
    for s in STATES:
        g = x[x.state == s]
        if g.empty:
            continue
        q = g[~g.missed].hours.quantile([.01, .1, .5])
        n = g[last.loc[g.index]]
        print(f"| {s} | {len(g):,} | {g.missed.sum():,} ({g.missed.mean():.1%}) | {', '.join(clock(v, a.at) for v in q)} | {len(n):,}, {n.missed.sum():,} |")
    print("\n| state | track | day | races | before the send | hours before the send, middle race |\n|---|---|---|---|---|---|")
    for (s, t, w), g in x.groupby(["state", "track", "weekday"]):
        if g.missed.sum() > max(2, .05 * len(g)):
            print(f"| {s} | {t} | {w} | {len(g):,} | {g.missed.sum():,} | {-g[g.missed].hours.median():.0f} |")
    print("\n| priced together | races | find the bot on another race | their wait, middle and longest, seconds |\n|---|---|---|---|")
    for name, g in (("Victoria alone", x[x.state == "VIC"]), ("all four states", x)):
        n, late, mid, top = clashes(g)
        print(f"| {name} | {n:,} | {late:,} ({late / max(n, 1):.1%}) | {mid:.0f}, {top:.0f} |")
    m = x[x.missed]
    print("\nBefore the send, by month: " + ", ".join(f"{k} {v}" for k, v in m.groupby(m.start.dt.strftime("%b %Y"), sort=False).size().items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
