"""Test 34: races TAB opens before race morning (26 Dec 2026).

    python research/harness/bw_early.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

On the first real day 8 of the 41 races in our states had opened on the Tuesday night for a Saturday, before any order was in: the sheet is made on race
morning and is in by about 5:45am Sydney. Every backtest so far counts those races as if we could have had the opening price.

WRITTEN BEFORE ANY RESULT WAS SEEN
1. How many races open before 5:45am on race day, by state and month, and how long before.
2. The sheet's own bets (VIC, NSW, QLD, TAS, 10% edge, Tests 30 and 32), split by when the race opened: what orders made on race morning can get is the
   "race morning" row, and that is the figure to quote from now on if it differs from the total.
3. Ordering early uses what was known then. A horse that ran between the open and race day had newer form in the test than we would have had: those bets are
   counted, and the early row is also given without them.
Counts and scores only.
"""
import gzip, json, os, sys, time
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bw_books import secs
from bw_drift import trained
from bw_sheet import usable, follow, ranges
from bw_units import LIVE, returns, down

SYD = ZoneInfo("Australia/Sydney"); READY = (5, 45); WHEN = ("race morning", "the night before", "1 to 2 days before", "more than 2 days before")


def when(opened, day):
    """Which part of the run-up a race opened in: opened is a timestamp, day the race date YYYY-MM-DD (Sydney)."""
    y, m, d = map(int, str(day)[:10].split("-")); early = (datetime(y, m, d, *READY, tzinfo=SYD).timestamp() - opened) / 3600
    return WHEN[0] if early <= 0 else WHEN[1] if early <= 14 else WHEN[2] if early <= 48 else WHEN[3]


def read(d, since="2025-07"):
    """One row a race: when TAB had half the field priced (at least two), and the horses that had run between then and race day."""
    rows, ran = [], defaultdict(set)
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json.gz") or name.rsplit("_", 1)[-1][:7] < since:
            continue
        for r in json.load(gzip.open(os.path.join(d, name), "rt", encoding="utf-8")).get("races") or []:
            live = [ru for ru in r.get("runners") or [] if not ru.get("scratched")]; day = str(r.get("date"))[:10]
            t = sorted(x for ru in live for x in [min((secs(z[1]) for z in ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or [] if z[0] and secs(z[1])), default=None)] if x)
            for ru in live:
                ran[str(ru.get("name")).upper().strip()].add(day)
            if live and len(t) >= max(2, len(live) / 2):
                o = t[int(max(2, np.ceil(len(live) / 2))) - 1]
                if o < (secs(r.get("start")) or 0):
                    rows.append({"race": r["id"], "day": day, "state": r.get("location"), "opened": o, "when": when(o, day), "names": {ru.get("number"): str(ru.get("name")).upper().strip() for ru in live}})
    return pd.DataFrame(rows).drop_duplicates("race", keep="last"), ran


def newer(row, number, ran):
    """Did the horse run after the race opened and before race day?"""
    o = datetime.fromtimestamp(row.opened, SYD).strftime("%Y-%m-%d"); return any(o <= z < row.day for z in ran.get(row.names.get(number) or row.names.get(str(int(number))), ()))


def line(n, b, total):
    if not len(b):
        print(f"| {n} | 0 | | | | |"); return
    r, w = returns(b); k = 1.96 * r.std() / len(r) ** .5; print(f"| {n} | {len(b):,}, {int(b.won.sum())} | {r.sum():+,.0f} | {r.mean():+.1%} (+/-{k:.0%}) | {np.nanmean(w):+.1%} | {down(pd.Series(r).groupby(b.date.to_numpy()).sum().to_numpy()):.0f} | {len(b) / total:.0%} |")


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"; print(f"# {label}: Test 34, races TAB opens early\n"); R, ran = read(bw_dir); L = R[R.state.isin(LIVE)]
    print(f"{len(R):,} races with TAB prices since July 2025, {len(L):,} in our four states {clock()}\n\n| | races | " + " | ".join(WHEN) + " |\n|---|---|" + "---|" * len(WHEN))
    mix = lambda n, g: print(f"| {n} | {len(g):,} | " + " | ".join(f"{(g['when'] == k).mean():.0%}" for k in WHEN) + " |")
    mix("our four states", L); [mix(s, g) for s, g in R.groupby("state")]; [mix(m, g) for m, g in L.groupby(L.day.str[:7])]; dow = pd.to_datetime(L.day).dt.day_name(); [mix(k, L[dow == k]) for k in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")]
    e = L[L["when"] != WHEN[0]].opened.map(lambda o: datetime.fromtimestamp(o, SYD)); print("\nEarly ones opened on (Sydney):", ", ".join(f"{k} {n}" for k, n in e.map(lambda z: z.strftime("%a %H:00")).value_counts().head(10).items()))
    a = L[L["when"] == WHEN[0]].opened.map(lambda o: datetime.fromtimestamp(o, SYD).hour); print("Race-morning ones by hour:", ", ".join(f"{h}: {n / len(a):.0%}" for h, n in a.value_counts().sort_index().items()), flush=True)
    P, _, w = trained(bf_dir, bw_dir, label, clock); v, t = (usable(x) for x, _ in P.values()); c, _, book = follow(v); info = {r.race: r for r in R.itertuples()}
    for name, x in (("Jul to Dec 2025", v), ("2026", t)):
        lo, hi = ranges(x, w, c, book)[.10].T; b = x[(x.tab_open >= lo - 1e-9) & (x.tab_open <= hi + 1e-9) & x.state.astype(str).isin(LIVE)].sort_values(["date", "race", "number"])
        b = b[b.race.isin(info)]; z = b.race.map(lambda r: info[r].when).to_numpy(); new = np.array([newer(info[r], n, ran) for r, n in zip(b.race, b.number)])
        print(f"\n## {name} {clock()}\n\n| race opened | bets, winners | units | return | worth at BSP | deepest fall | share of bets |\n|---|---|---|---|---|---|---|"); line("any time", b, len(b)); [line(k, b[z == k], len(b)) for k in WHEN]; early = z != WHEN[0]; line("all early", b[early], len(b)); line("all early, no run since the open", b[early & ~new], len(b))
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
