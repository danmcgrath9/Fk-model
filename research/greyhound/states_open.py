"""How soft TAB's opening price is in each state (20 Dec 2026, founder: "What would our theoretical edge be with
other states", then "Yep do it")

The open model's edge in Victoria lives in TAB's first price: the same model earns about a third as much at the other
books' first prices, which open later (Test 90). Before asking GRV for the other states' form, this measures, with no
model at all, whether TAB's first price in NSW, QLD, SA, WA, TAS and NT is as far from the final price as it is in
Victoria. If it is not, no model will find Victoria's edge there.

Data, both read only in this run:
  - Betwatch (gh betwatch, mode=pull, locations=Australia): TAB's price changes per runner, files betwatch_AU_G_*.
    The first is the first price Betwatch saw that day, usually close to TAB's open.
  - Betfair's free ANZ greyhound files (terms read 25 Oct 2026): BSP and the result per runner.
Joined per state by date and the dog's normalised name, as every Victorian test joins them (gbm_v0's reader and
name rule, copied here so the run needs only pandas).

Per state, on races where every runner that ran has a TAB first price and a BSP, 4+ runners and one winner:
  1. when TAB's first price lands: the share the day before, the median Melbourne clock time on race day, and the
     median hours before the jump
  2. TAB's opening margin (the book's sum of chances) and BSP's
  3. the winner's log loss of TAB's first book and of BSP, both normalised to 100% a race; the gap is how much less
     TAB's open knows than the final price
  4. THE CEILING: back every runner under $15 whose TAB first price is at least 1.1x or 1.3x its fair BSP (BSP's chance
     normalised to 100% a race), 1 unit flat. Judged two ways: by BSP (price x BSP's chance - 1, the value TAB's open
     handed over, measured against the sharpest price there is) and realised (the winners at TAB's first price). This
     is a ceiling, not a strategy: it knows the BSP at the open. The open model captures part of it in Victoria; the
     ratio of a state's ceiling to Victoria's is the scale for what a model could do there.

Prints counts, rates and sums only; no race, dog, time or single price. GRV's data is not used.

    python research/greyhound/states_open.py BETWATCH_DIR BETFAIR_DIR [--from 2025-12] [--to 2026-11]
"""
from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

MEL = "Australia/Melbourne"
STATES = ["VIC", "NSW", "QLD", "SA", "WA", "TAS", "NT"]
UNDER, RATIOS = 15.0, (1.1, 1.3)


def read_all(d: str, pattern: str) -> pd.DataFrame:
    """Every Betfair file in d whose name matches (zips and CSVs), as gbm_v0.read_all reads them."""
    fs = []
    for name in sorted(os.listdir(d)):
        if not re.search(pattern, name):
            continue
        p = os.path.join(d, name)
        if name.endswith(".zip"):
            with zipfile.ZipFile(p) as z:
                fs += [pd.read_csv(io.BytesIO(z.read(m)), low_memory=False) for m in z.namelist() if m.endswith(".csv")]
        elif name.endswith(".csv"):
            fs.append(pd.read_csv(p, low_memory=False))
    return pd.concat(fs, ignore_index=True) if fs else pd.DataFrame()


def norm_name(s: pd.Series) -> pd.Series:
    """The dog's name as every test joins it (gbm_v0.norm_name): no rug prefix, upper case, letters and digits."""
    return s.astype(str).str.replace(r"^\d+\.\s*", "", regex=True).str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)


def load_betwatch(d: str, a: str, b: str) -> pd.DataFrame:
    """One row per runner that ran: state, date, Betwatch race id, start, normalised name, TAB's first price before
    the jump and when."""
    rows = []
    files = sorted(Path(d).glob("betwatch_AU_G_*.json.gz"))
    for f in files:
        mo = f.name[-15:-8]
        if not (a <= mo <= b):
            continue
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            races = json.load(fh).get("races", [])
        for r in races:
            start = pd.to_datetime(r.get("start"), utc=True, errors="coerce")
            if pd.isna(start):
                continue
            for ru in r.get("runners") or []:
                if ru.get("scratched"):
                    continue
                fl = [x for x in ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or []
                      if x[0] and pd.to_datetime(x[1], utc=True, errors="coerce") <= start]
                rows.append({"state": (r.get("location") or "").upper(), "date": r.get("date"), "rid": r.get("id"),
                             "start": start, "name": ru.get("name"),
                             "tab": float(fl[0][0]) if fl else np.nan, "tab_t": fl[0][1] if fl else None})
    bw = pd.DataFrame(rows)
    if bw.empty:
        return bw
    bw["date"] = pd.to_datetime(bw.date, errors="coerce")
    bw["n_ran"] = bw.groupby("rid").rid.transform("size")
    bw["_dn"] = norm_name(bw.name)
    bw["tab_t"] = pd.to_datetime(bw.tab_t, utc=True, errors="coerce")
    return bw.drop(columns="name").drop_duplicates(["date", "_dn"], keep=False)


def load_betfair(d: str, a: str, b: str) -> pd.DataFrame:
    df = read_all(d, r"^ANZ_Greyhounds")
    if df.empty:
        return df
    raw = df.LOCAL_MEETING_DATE.astype(str).str.strip()
    df["date"] = pd.to_datetime(raw, errors="coerce", format="%d/%m/%Y").fillna(
        pd.to_datetime(raw.str[:10], errors="coerce", format="%Y-%m-%d"))
    mo = df.date.dt.strftime("%Y-%m")
    df = df[(mo >= a) & (mo <= b) & (df.STATE_CODE != "NZ")].drop_duplicates(["WIN_MARKET_ID", "SELECTION_ID"])
    out = pd.DataFrame({"date": df.date, "bf_state": df.STATE_CODE.astype(str).str.upper(),
                        "_dn": norm_name(df.SELECTION_NAME),
                        "bsp": pd.to_numeric(df.WIN_BSP, errors="coerce"),
                        "won": (df.WIN_RESULT == "WINNER").astype(int)})
    return out.drop_duplicates(["date", "_dn"], keep=False)


def ll(p: pd.Series, won: pd.Series) -> float:
    w = p[won == 1]
    return float(-np.log(w.clip(1e-9)).mean())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("betwatch_dir")
    ap.add_argument("betfair_dir")
    ap.add_argument("--from", dest="a", default="2025-12")
    ap.add_argument("--to", dest="b", default="2026-11")
    x = ap.parse_args()

    bw = load_betwatch(x.betwatch_dir, x.a, x.b)
    bf = load_betfair(x.betfair_dir, x.a, x.b)
    print(f"# TAB's first price against BSP, by state, {x.a} to {x.b}\n")
    print(f"Betwatch runners that ran: {len(bw):,}; Betfair runners: {len(bf):,}\n")
    if bw.empty or bf.empty:
        print("Nothing to compare: a source is empty.")
        return 1

    t = bw.merge(bf, on=["date", "_dn"], how="inner")
    print(f"Joined by date and name: {len(t):,} runners; Betfair's state differs from Betwatch's on "
          f"{int((t.state != t.bf_state).sum()):,} (dropped)\n")
    t = t[t.state == t.bf_state]

    # Races where every runner that ran (in Betwatch) joined, with a TAB first price and a BSP; 4+ runners; one winner.
    g = t.groupby("rid")
    full = pd.DataFrame({"n": g.size(), "n_ran": g.n_ran.first(), "tab_ok": g.tab.apply(lambda s: bool((s > 1).all())),
                         "bsp_ok": g.bsp.apply(lambda s: bool((s > 1).all())), "wins": g.won.sum()})
    keep = full[(full.n == full.n_ran) & full.tab_ok & full.bsp_ok & (full.n >= 4) & (full.wins == 1)].index
    t = t[t.rid.isin(keep)].copy()
    t["q_tab"] = (1 / t.tab) / (1 / t.tab).groupby(t.rid).transform("sum")
    t["q_bsp"] = (1 / t.bsp) / (1 / t.bsp).groupby(t.rid).transform("sum")
    t["month"] = t.date.dt.strftime("%Y-%m")

    races = t.groupby("rid").agg(state=("state", "first"), date=("date", "first"), start=("start", "first"),
                                 first=("tab_t", "min"), book_tab=("tab", lambda s: float((1 / s).sum())),
                                 book_bsp=("bsp", lambda s: float((1 / s).sum())))
    fm = races["first"].dt.tz_convert(MEL)
    races["day_before"] = fm.dt.normalize().dt.tz_localize(None) < races.date
    races["clock"] = fm.dt.hour * 60 + fm.dt.minute
    races["lead_h"] = (races.start - races["first"]).dt.total_seconds() / 3600

    print("## 1. When TAB's first price lands, and its margin\n")
    print("| state | months | races | runners | first price the day before | median clock time on race day "
          "(Melbourne) | median hours before the jump | TAB's opening book | BSP's book |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s in STATES:
        r = races[races.state == s]
        if r.empty:
            print(f"| {s} | 0 | 0 | 0 | | | | | |")
            continue
        sameday = r[~r.day_before].clock
        hhmm = f"{int(sameday.median()) // 60:d}:{int(sameday.median()) % 60:02d}" if len(sameday) else "none"
        print(f"| {s} | {t[t.state == s].month.nunique()} | {len(r):,} | {int((t.state == s).sum()):,} | "
              f"{r.day_before.mean():.0%} | {hhmm} | {r.lead_h.median():.1f} | {r.book_tab.median():.3f} | "
              f"{r.book_bsp.median():.3f} |")

    print("\n## 2. How much less TAB's first price knows than BSP (winner's log loss, both normalised)\n")
    print("| state | TAB's first book | BSP | gap | mean of log(TAB first / BSP), runners under $15 |")
    print("|---|---|---|---|---|")
    for s in STATES:
        u = t[t.state == s]
        if u.empty:
            continue
        a, b = ll(u.q_tab, u.won), ll(u.q_bsp, u.won)
        v = u[u.tab < UNDER]
        print(f"| {s} | {a:.4f} | {b:.4f} | {a - b:+.4f} | {np.log(v.tab / v.bsp).mean():+.3f} |")

    print(f"\n## 3. The ceiling: TAB's first price at least k x the fair BSP, under ${UNDER:.0f}, 1 unit flat\n")
    print("Fair BSP = 1 / BSP's chance normalised to 100% a race. 'By BSP' is price x that chance - 1 per bet (what TAB's"
          " open handed over, judged by the final price); 'realised' is the winners at TAB's first price. "
          "Deductions for later scratchings are ignored.\n")
    print("| state | k | bets | bets a month | by BSP: per bet | by BSP: units a month | realised: per bet (SE) | "
          "realised: units a month |")
    print("|---|---|---|---|---|---|---|---|")
    for s in STATES:
        u = t[t.state == s]
        if u.empty:
            continue
        months = u.month.nunique()
        for k in RATIOS:
            m = (u.tab < UNDER) & (u.tab * u.q_bsp >= k)
            v = u[m]
            if v.empty:
                print(f"| {s} | {k} | 0 | | | | | |")
                continue
            ev = v.tab * v.q_bsp - 1
            pr = v.won * v.tab - 1
            print(f"| {s} | {k} | {len(v):,} | {len(v) / months:,.0f} | {ev.mean():+.1%} | {ev.sum() / months:+.1f} "
                  f"| {pr.mean():+.1%} ({pr.std() / np.sqrt(len(v)):.1%}) | {pr.sum() / months:+.1f} |")

    print("\n## 4. The ceiling by month, k = 1.3, units by BSP\n")
    ms = sorted(t.month.unique())
    print("| month | " + " | ".join(STATES) + " |\n|---|" + "---|" * len(STATES))
    for mo in ms:
        cells = []
        for s in STATES:
            v = t[(t.state == s) & (t.month == mo) & (t.tab < UNDER) & (t.tab * t.q_bsp >= 1.3)]
            cells.append(f"{(v.tab * v.q_bsp - 1).sum():+.1f}" if len(v) else "")
        print(f"| {mo} | " + " | ".join(cells) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
