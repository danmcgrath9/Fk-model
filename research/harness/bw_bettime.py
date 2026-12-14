"""When can the harness picks actually be bet? (14 Dec 2026, founder: "you can check open? Then run the model and
then bet?")

The live record is scored at TAB's first price, but the picks have gone out at 10:38am Sydney, one to two and a half
hours after TAB's first price lands, by which time most of the edge is gone (17 live picks: +33% at TAB first,
-0.5% at the price showing when they were sent). This replays the 2026 paper bets (the same model, stage 2 and 10%
edge as bw_live.py) at the price TAB was actually showing at a given moment, from Betwatch's timestamped TAB price
changes, so we know whether the edge survives to a time a bet can go in.

Scenarios, each at "the last TAB price change at or before that moment" (no price yet = no bet):
  - minutes after TAB's first price: 0, 5, 15, 30, 60, 120
  - a fixed Sydney clock time on race day: 9:00, 10:00, 10:40 (when the picks go out now), 12:00
  - a fixed time before the start: 60 and 10 minutes
Three betting rules at each moment:
  follow     every pick made at TAB's first price, taken at whatever TAB shows then
  min price  the same picks, only where the price then still gives a 10% edge (a minimum price on the bet)
  re-check   every runner with a 10% edge at the price then (stage 2 still uses TAB's first price as an input,
             which is known by then)
Also: when TAB's first price lands (Sydney clock hour, hours before the start), as counts.

Counts and scores only: no runner, price or time is printed (Betwatch's terms; the Actions log is public).

    python research/harness/bw_bettime.py <betfair dir, unused> <betwatch cache> <label> [--rq rq-cache]
"""
import argparse, gzip, json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_live as L
from bw_data import load_betwatch, runner_rows, as_int, _ts
from hx_model import fit

EDGE = L.EDGE
MINS_AFTER = [0, 5, 15, 30, 60, 120]
CLOCK = [(9, 0), (10, 0), (10, 40), (12, 0)]
BEFORE_START = [60, 10]


def tab_flucs(race):
    """(bw_race, runner number) -> [(time, price), ...] in time order, TAB only."""
    out = {}
    for ru in race.get("runners") or []:
        f = ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or []
        pts = sorted((t, float(p)) for p, s in f if (t := _ts(s)) is not pd.NaT and p and float(p) > 1)
        if pts:
            out[(race.get("id"), as_int(ru.get("number")))] = pts
    return out


def load_flucs(cache, since):
    flucs = {}
    for name in sorted(os.listdir(cache)):
        if not (name.startswith("betwatch_") and name.endswith(".json.gz")) or name[-15:-8] < since:
            continue
        m = json.load(gzip.open(os.path.join(cache, name), "rt", encoding="utf-8"))
        for r in m.get("races") or []:
            flucs.update(tab_flucs(r))
    return flucs


def fetch_recent(cache_bw, day):
    """bw_live.fetch_recent, keeping TAB's price changes too."""
    from greyhound import betwatch as B
    last = pd.Timestamp(cache_bw.bw_date.max()).date()
    rows, flucs, d = [], {}, last + timedelta(days=1)
    s = B._session() if d <= day else None
    while d <= day:
        for r in B.fetch_day(s, d.isoformat(), ("Harness",), B.AU_STATES):
            c = B.compact(r)
            rows += runner_rows(c)
            flucs.update(tab_flucs(c))
        d += timedelta(days=1)
    return pd.DataFrame(rows), flucs


def price_at(pts, t):
    """The last TAB price at or before t, or NaN when TAB had shown nothing yet."""
    p = np.nan
    for ts, px in pts:
        if ts > t:
            break
        p = px
    return p


def roi(won, px):
    won, px = np.asarray(won), np.asarray(px, float)
    return np.where(won == 1, px - 1, -1.0).mean() if len(px) else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bf"); ap.add_argument("cache"); ap.add_argument("label", nargs="?")
    ap.add_argument("--rq", default="rq-cache")
    a = ap.parse_args()
    today = datetime.now(L.SYD).date()
    bw = load_betwatch(a.cache)
    recent, rflucs = fetch_recent(bw, today)
    bw = pd.concat([bw, recent], ignore_index=True).drop_duplicates(["bw_race", "number"], keep="last")
    flucs = load_flucs(a.cache, L.TEST_START[:7])
    flucs.update(rflucs)
    df = L.frame(bw, today)
    feats = L.FEATS
    if a.rq and os.path.isdir(a.rq):
        from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL
        df = add_vs(attach(df, run_features(load_dir(a.rq)), today))
        feats = L.FEATS + SECT_ALL
        df["qld"] = df.rq_track & (df.today | df.groupby("race").sec_runs.transform(lambda s: s.notna().any()))
    else:
        df["qld"] = False
    past = df[~df.today & df.res]
    g = past.groupby("race")
    past = past[(g.won.transform("sum") == 1) & (past.field >= 4) & g.p_tab_open.transform(lambda s: s.notna().all())
                & (past.date >= "2023-01-01")]
    tr, va = past[past.date < L.TRAIN_END], past[(past.date >= L.TRAIN_END) & (past.date < L.VALID_END)]
    te = past[past.date >= L.TEST_START]
    va_, te_, m, _ = fit(tr, va, te, feats, L.CATS)
    w = {grp: L.stage2_fit(va_[va_.qld == grp]) if va_[va_.qld == grp].race.nunique() >= 200 else L.stage2_fit(va_)
         for grp in (True, False)}
    te_["p_s2"] = np.nan
    for grp in (True, False):
        k = te_.qld == grp
        if k.any():
            te_.loc[k, "p_s2"] = L.apply2(te_[k], *w[grp])
    te_ = te_[te_.tab_last > 1].copy()
    keys = list(zip(te_.race, te_.number.astype(int)))
    te_["pts"] = [flucs.get(k) for k in keys]
    have = te_.pts.notna()
    print(f"# When can the picks be bet? 2026 replay to {te_.date.max():%Y-%m-%d}\n")
    print(f"2026 runners scored {len(te_):,} in {te_.race.nunique():,} races; with TAB's timed price changes "
          f"{int(have.sum()):,}")
    te_ = te_[have].copy()
    te_["t_first"] = te_.pts.map(lambda p: p[0][0])
    te_["start_utc"] = te_.start.dt.tz_localize("UTC")
    picks0 = te_.p_s2 * te_.tab_open >= 1 + EDGE
    pk = te_[picks0]
    print(f"paper bets at TAB's first price, edge {EDGE:.0%}: {len(pk):,} bets, {int(pk.won.sum())} winners, "
          f"ROI {roi(pk.won, pk.tab_open):+.1%} (the backtest figure, on the runners with timed price changes)\n")

    hrs = (pk.start_utc - pk.t_first).dt.total_seconds() / 3600
    clk = pk.t_first.dt.tz_convert(L.SYD)
    same_day = clk.dt.date == pk.start_utc.dt.tz_convert(L.SYD).dt.date
    print("## When TAB's first price lands, for the paper bets\n")
    print(f"hours before the start: median {hrs.median():.1f}, middle half {hrs.quantile(.25):.1f} to "
          f"{hrs.quantile(.75):.1f}; on race day itself {same_day.mean():.0%}")
    print("\n| Sydney hour (race-day first prices) | bets |\n|---|---|")
    for h, n in clk[same_day].dt.hour.value_counts().sort_index().items():
        print(f"| {h:02d}:00 | {n} |")

    def moment(label, tfun, only=None):
        t = tfun(te_)
        px = pd.Series([price_at(p, x) for p, x in zip(te_.pts, t)], index=te_.index)
        ok = px.notna() & (t < te_.start_utc) & (True if only is None else only)
        f = picks0 & ok
        mn = f & (te_.p_s2 * px >= 1 + EDGE)
        rc = ok & (te_.p_s2 * px >= 1 + EDGE)
        missed = int((picks0 & ~ok).sum())
        cells = []
        for s in (f, mn, rc):
            x = te_[s]
            cells.append(f"{len(x):,} | {roi(x.won, px[s]):+.1%}")
        print(f"| {label} | {' | '.join(cells)} | {missed} |")

    te_["book_first"] = (1 / te_.tab_open).groupby(te_.race).transform("sum")
    real = te_.book_first >= 1
    print(f"\nof those, in races with a real TAB first book (100% and over, what the live picks bet): "
          f"{int((picks0 & real).sum()):,} bets, {int(te_[picks0 & real].won.sum())} winners, "
          f"ROI {roi(te_[picks0 & real].won, te_[picks0 & real].tab_open):+.1%}")
    print("\n## Paper bets at the price TAB showed at each moment\n")
    print("follow = every first-price pick at the price then; min price = only those still at a 10% edge then; "
          "re-check = every runner at a 10% edge then. No price yet, or the race already run = no bet (last column, "
          "first-price picks lost that way).\n")
    print("| moment | follow bets | follow ROI | min price bets | min price ROI | re-check bets | re-check ROI | "
          "picks with no price yet |\n|---|---|---|---|---|---|---|---|")
    def table(only):
        for mins in MINS_AFTER:
            moment(f"{mins} min after TAB's first price", lambda d, mins=mins: d.t_first + pd.Timedelta(minutes=mins), only)
        for h, mi in CLOCK:
            def at(d, h=h, mi=mi):
                day = d.start_utc.dt.tz_convert(L.SYD).dt.normalize()
                return (day + pd.Timedelta(hours=h, minutes=mi)).dt.tz_convert("UTC")
            moment(f"{h}:{mi:02d} Sydney on race day", at, only)
        for mins in BEFORE_START:
            moment(f"{mins} min before the start", lambda d, mins=mins: d.start_utc - pd.Timedelta(minutes=mins), only)
    table(None)
    print("\n### The same, races with a real TAB first book only (100% and over; the live picks leave the rest out)\n")
    print("| moment | follow bets | follow ROI | min price bets | min price ROI | re-check bets | re-check ROI | "
          "picks with no price yet or left out |\n|---|---|---|---|---|---|---|---|")
    table(real)


    # --- Drift split (15 Dec 2026, founder: "Its drifted massively? is that not a problem"): the first-price picks,
    # grouped by how TAB's price moved from its first price to the moment of the bet, each scored at the price then.
    # If drifters lose, each bet gets a maximum price (BetMatic's check_max_odds) so a horse that has drifted too far
    # is skipped.
    groups = [("shortened 10%+", 0, 0.90), ("shortened under 10%", 0.90, 0.995), ("held", 0.995, 1.005),
              ("drifted under 10%", 1.005, 1.10), ("drifted 10-25%", 1.10, 1.25), ("drifted 25%+", 1.25, 99)]
    for scope, only in (("all races", None), ("races with a real TAB first book", real)):
        print(f"\n## Drift split, {scope}: first-price picks by TAB's move from its first price, at the price then\n")
        print("| moment | move | bets | winners | ROI at the price then | ROI at TAB first | min price bets | min price ROI |"
              "\n|---|---|---|---|---|---|---|---|")
        for mins in (15, 30, 60):
            t = te_.t_first + pd.Timedelta(minutes=mins)
            px = pd.Series([price_at(p, x) for p, x in zip(te_.pts, t)], index=te_.index)
            base = picks0 & px.notna() & (t < te_.start_utc) & (True if only is None else only)
            ratio = px / te_.tab_open
            for name, lo, hi in groups:
                k = base & (ratio >= lo) & (ratio < hi)
                x = te_[k]
                mn = k & (te_.p_s2 * px >= 1 + EDGE)
                print(f"| {mins} min | {name} | {len(x):,} | {int(x.won.sum())} | {roi(x.won, px[k]):+.1%} | "
                      f"{roi(x.won, x.tab_open):+.1%} | {int(mn.sum()):,} | {roi(te_[mn].won, px[mn]):+.1%} |")

if __name__ == "__main__":
    main()
