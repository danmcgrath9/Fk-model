"""Today's harness picks at TAB's first price, from Betwatch alone (19 Nov 2026, founder: "so who would we have been
on today?").

    python research/harness/bw_live.py BETWATCH_DIR --pub PUBKEY_B64 [--day YYYY-MM-DD]

Betfair's free files stop at the end of last month, so the live price is built from Betwatch only: the pure form
inputs of Test 9 (no input built from any price) re-made from Betwatch's own results (each horse's record, driver,
trainer, 60-day form, draw at the track, class, handicap, each against the field), then stage 2 with TAB's first
price, exactly as Test 9. Fitted on races to 30 Jun 2025; stage 2 fitted on Jul-Dec 2025; scored on 2026 to yesterday
(log loss against TAB's first price, paper bets at TAB's first price, closing-line value) before today is priced.

Today's races (and any day after the cached months) are fetched from Betwatch with BETWATCH_API_KEY. The picks name
horses and carry Betwatch prices, so they are SEALED to the given public key (greyhound/sealed.py): the public log
carries counts, scores and ciphertext only. Paper picks: nothing is bet.
"""
import argparse, base64, json, math, os, sys, tempfile
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, winner_ll, renorm
from bw_data import (load_betwatch, runner_rows, add_bw_history, prior_totals, windowed_form)

SYD = ZoneInfo("Australia/Sydney")
TRAIN_END, VALID_END, TEST_START = "2025-07-01", "2026-01-01", "2026-01-01"
EDGE = 0.10
MAX_DRIFT = 1.25    # BetMatic max odds = just under 1.25 x TAB first (15 Dec 2026, Test 14)
CATS = ["TRACK", "class_cat", "cond", "state"]
REL = ["driver_win_rate", "trainer_win_rate", "driver60_rate", "trainer60_rate", "bwh_pos_ewm", "bwh_win_rate",
       "bwh_place_rate", "horse_track_rate", "draw_win_rate"]
BASE = ["DISTANCE", "trot", "TAB_NUMBER", "tab_rel", "field", "handicap", "handicap_vs_min", "class_num",
        "bwh_class_change", "bwh_hcp_change", "bwh_runs", "bwh_days", "bwh_last_pos", "bwh_last_pos_rel", "bwh_pos_ewm",
        "bwh_win_rate", "bwh_place_rate", "driver_runs", "driver_win_rate", "trainer_runs", "trainer_win_rate",
        "combo_runs", "combo_win_rate", "dr_track_runs", "dr_track_win_rate", "driver60_runs", "driver60_rate",
        "trainer60_runs", "trainer60_rate", "draw_runs", "draw_win_rate", "horse_track_runs", "horse_track_rate",
        "driver_change", "emergency"]
FEATS = BASE + [f"{c}_vs_race" for c in REL] + [f"{c}_rank" for c in REL]


def fetch_recent(cache_bw, day):
    """Races on the days after the cached months, up to and including `day`, from the API."""
    from greyhound import betwatch as B
    last = pd.Timestamp(cache_bw.bw_date.max()).date()
    rows, d = [], last + timedelta(days=1)
    s = B._session() if d <= day else None
    while d <= day:
        races = B.fetch_day(s, d.isoformat(), ("Harness",), B.AU_STATES)
        for r in races:
            rows += runner_rows(B.compact(r))
        print(f"fetched {d}: {len(races)} races")
        d += timedelta(days=1)
    return pd.DataFrame(rows)


def class_top(bw):
    """The 60 commonest race classes, which get their own category (the rest are "other")."""
    return bw[~bw.scratched & bw.bw_start.notna()]["class"].astype("string").value_counts().head(60).index


def frame(bw, today, top=None, horse_rows=None):
    """Betwatch runner rows -> one row per starter with pure-form inputs, earlier races only.
    For the fast loop (bw_fast.py), which passes only the rows today's runners need: `top` = the class list from the
    full history, `horse_rows` = which rows to build each horse's own record from (whole races)."""
    if horse_rows is None:
        bw = add_bw_history(bw)
    else:
        h = add_bw_history(bw[horse_rows])
        bw = bw.join(h[[c for c in h.columns if c not in bw.columns]])
    df = bw[~bw.scratched & bw.bw_start.notna()].copy()
    df["race"] = df.bw_race
    df["start"] = df.bw_start.dt.tz_convert(None)          # naive UTC: the window sums need plain datetimes
    df["date"] = df.bw_start.dt.tz_convert(SYD).dt.tz_localize(None).dt.normalize()
    # Betwatch's own race day too: a Perth night meeting runs past midnight in Sydney, so last night's late races carry
    # today's date. They are finished races (history), not today's card (22 Dec 2026)
    df["today"] = (df.date.dt.date == today) & (pd.to_datetime(df.bw_date).dt.date == today)
    df["won"] = (df.bw_pos == 1).astype(int)
    df["field"] = df.groupby("race").race.transform("size")
    df["TRACK"], df["DISTANCE"], df["TAB_NUMBER"] = df.bw_track, df.bw_distance, df.number
    df["state"] = df.bw_state.fillna("none")
    df["trot"] = df.race_name.astype("string").str.upper().str.contains("TROT").fillna(False).astype(int)
    df["tab_rel"] = df.TAB_NUMBER / df.field
    df["emergency"] = df.emergency.astype(float)
    df["hkey"] = df.horse_bw.map(lambda x: f"id{int(x)}" if pd.notna(x) else None).fillna(
        df.horse_name.map(lambda n: f"nm{n}" if n else None))
    df["combo"] = (df.driver + " | " + df.trainer).where(df.driver.notna() & df.trainer.notna())
    df["dr_track"] = (df.driver + " | " + df.TRACK).where(df.driver.notna())
    df["h_track"] = (df.hkey + " | " + df.TRACK).where(df.hkey.notna())
    df["draw_key"] = df.TRACK + "|" + df.trot.astype(str) + "|" + df.TAB_NUMBER.astype("string")
    df["res"] = df.bw_has_results.astype(bool)
    # Records come from races with results only. Today's rows still need their records computed, so they join the
    # input with ONE shared start after every past race: totals count strictly earlier starts, so today's races
    # (no results yet) never count as runs for anyone, each other included.
    hist = df.copy()
    hist.loc[hist.today, "start"] = hist.loc[~hist.today, "start"].max() + pd.Timedelta(minutes=1)
    hist.loc[~hist.res, "won"] = 0
    for key, name in (("driver", "driver"), ("trainer", "trainer"), ("combo", "combo"), ("dr_track", "dr_track"),
                      ("h_track", "horse_track"), ("draw_key", "draw")):
        t = prior_totals(hist[hist.res | hist.today], key, ["won"])
        df.loc[t.index, f"{name}_runs"] = t.runs
        df.loc[t.index, f"{name}_win_rate" if name not in ("horse_track",) else "horse_track_rate"] = \
            (t.won + 1) / (t.runs + 10)
    for key, name in (("trainer", "trainer60"), ("driver", "driver60")):
        h2 = hist[hist.res | hist.today]
        n, r = windowed_form(h2, key, 60)
        df.loc[n.index, f"{name}_runs"], df.loc[r.index, f"{name}_rate"] = n, r
    o = df.sort_values(["hkey", "start"])
    prev = o.groupby("hkey", sort=False).driver.shift(1)
    df.loc[o.index, "driver_change"] = (o.driver != prev).astype(float).where(o.driver.notna() & prev.notna())
    cls = df["class"].astype("string")
    df["class_num"] = pd.to_numeric(cls.str.extract(r"(\d+)", expand=False), errors="coerce")
    top = cls.value_counts().head(60).index if top is None else top
    df["class_cat"] = cls.where(cls.isin(top), "other").fillna("none")
    df["cond"] = df.track_condition.astype("string").str.split().str[0].str.upper().fillna("none")
    for c in REL:
        x = df[c].astype(float)
        df[f"{c}_vs_race"] = x - x.groupby(df.race).transform("mean")
        df[f"{c}_rank"] = x.groupby(df.race).rank(ascending=(c == "bwh_pos_ewm"), method="min")
    inv = (1 / df.tab_open).where(df.tab_open > 1)
    full = inv.notna().groupby(df.race).transform("all")
    df["p_tab_open"] = (inv / inv.groupby(df.race).transform("sum")).where(full)
    for c in CATS:
        df[c] = df[c].astype("category")
    return df


def stage2_fit(v):
    grid = np.arange(0, 1.51, 0.05)
    return min(((a, b) for a in grid for b in grid if a + b > 0), key=lambda ab: winner_ll(
        renorm(np.exp(ab[0] * np.log(v.p_model) + ab[1] * np.log(v.p_tab_open)), v.race), v.won, v.race))


def apply2(d, a, b):
    return renorm(np.exp(a * np.log(d.p_model) + b * np.log(d.p_tab_open)), d.race)


def at_open(d, late):
    """Edge and TAB's first book as they stood WHEN TAB opened (22 Dec 2026, Test 20). `late`: race -> the sum of 1 / first
    price over runners TAB had priced that were scratched later. TAB's first prices were set with them in the race, so our
    chances are scaled down to leave them TAB's own share; without this a scratching makes every horse left look like value."""
    late = d.race.map(late).fillna(0.0).astype(float)
    d["book_first"] = (1 / d.tab_open).groupby(d.race).transform("sum") + late
    d["edge"] = d.p_s2 * (1 - late / d.book_first) * d.tab_open - 1
    return d


def late_share(rows):
    """race -> that sum, from Betwatch runner rows (bw_data.runner_rows)."""
    p = pd.to_numeric(rows.scr_first, errors="coerce")
    return (1 / p.where(p > 1)).groupby(rows.bw_race).sum()


ORDER_COLS = ["date", "venue", "race", "number", "horse", "min_odds", "max_odds", "stake_units", "bet"]


def order_row(today, r):
    """One pick as a BetMatic order (14 Dec 2026). Minimum odds: the price that still gives a 10% edge (1.1 x fair, rounded
    UP to the cent), so BetMatic refuses the bet once TAB has cut the horse past it. Maximum odds (15 Dec 2026, founder:
    "Yep add the 1.25x cap"): a pick TAB has drifted 25% or more past its first price is skipped (Test 14: on real-book
    races those drifters won 0 of 7 to 10 at 15, 30 and 60 minutes); just under 1.25 x, so exactly 25% is skipped too."""
    return [str(today), r.TRACK, int(r.race_number), int(r.number), r.horse_name,
            f"{math.ceil((1 + EDGE) / r.p_s2 * 100) / 100:.2f}",
            f"{math.floor(MAX_DRIFT * r.tab_open * 100 - 1e-6) / 100:.2f}", 1, "WIN"]


def pick_row(r):
    """One pick as it is sealed for the reader."""
    return {"start_sydney": r.start.tz_localize("UTC").tz_convert(SYD).strftime("%H:%M"), "track": r.TRACK,
            "race": r.race_number, "no": int(r.number), "horse": r.horse_name, "driver": r.driver, "trainer": r.trainer,
            "tab_first": r.tab_open, "tab_first_hours_before": round(r.tab_open_hours, 1), "tab_latest": r.tab_last,
            "form_chance": round(r.p_model, 4), "stage2_chance": round(r.p_s2, 4), "fair_price": round(1 / r.p_s2, 2),
            "edge": round(r.edge, 3), "sectionals": bool(r.qld),
            "max_price": math.floor(MAX_DRIFT * r.tab_open * 100 - 1e-6) / 100}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cache"); ap.add_argument("--pub", required=True); ap.add_argument("--day", default="")
    ap.add_argument("--rq", default="", help="Racing Queensland sectional files (rq_sectionals.py pull); blank = none")
    ap.add_argument("--tas", default="", help="Tasracing's sectionals: a checkout of danmcgrath9/harness-data (tas_join.py; "
                    "Tasracing's permission, personal modelling only); blank = none. Test 15")
    ap.add_argument("--orders", default="", help="also write today's picks as a BetMatic order file (betmatic/betmatic_send.py "
                    "send): one Fixed Win row per pick, minimum odds = a 10% edge. Never printed; blank = none")
    a = ap.parse_args()
    today = date.fromisoformat(a.day) if a.day else datetime.now(SYD).date()
    bw = load_betwatch(a.cache)
    recent = fetch_recent(bw, today)
    bw = pd.concat([bw, recent], ignore_index=True).drop_duplicates(["bw_race", "number"], keep="last")
    t0 = bw[pd.to_datetime(bw.bw_date).dt.date == today]
    t0 = t0[~t0.scratched]
    print(f"today's runners not scratched: {len(t0)}; with a TAB price change logged {t0.tab_open.notna().sum()}; "
          f"with a current TAB price {pd.to_numeric(t0.tab_now, errors='coerce').gt(1).sum()}")
    # Today only: where Betwatch has logged no TAB price change yet, TAB's current price is the first price seen.
    now_px = pd.to_numeric(bw.tab_now, errors="coerce").where(lambda x: x > 1)
    is_today = pd.to_datetime(bw.bw_date).dt.date == today
    bw.loc[is_today, "tab_open"] = bw.loc[is_today, "tab_open"].fillna(now_px[is_today])
    bw.loc[is_today, "tab_last"] = bw.loc[is_today, "tab_last"].fillna(now_px[is_today])
    df = frame(bw, today)
    feats = FEATS
    if a.rq or a.tas:
        from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL
        parts = [load_dir(a.rq)] if a.rq else []
        if a.tas:
            from tas_join import load_tas
            parts.append(load_tas(a.tas))
        runs = run_features(pd.concat(parts, ignore_index=True))
        df = add_vs(attach(df, runs, today))
        feats = FEATS + SECT_ALL
        # a race is priced "with sectionals" when it is at one of RQ's tracks (today) or RQ timed it (raced)
        df["qld"] = df.rq_track & (df.today | df.groupby("race").sec_runs.transform(lambda s: s.notna().any()))
        print(f"sectionals: to {runs.date.max():%Y-%m-%d}; today's runners at timed tracks (QLD, TAS) "
              f"{int((df.today & df.qld).sum())}, of them with an earlier sectional run "
              f"{int((df.today & df.qld & (df.sec_runs > 0)).sum())}")
    else:
        df["qld"] = False
    past = df[~df.today & df.res]
    g = past.groupby("race")
    past = past[(g.won.transform("sum") == 1) & (past.field >= 4) & g.p_tab_open.transform(lambda s: s.notna().all())
                & (past.date >= "2023-01-01")]
    tr, va = past[past.date < TRAIN_END], past[(past.date >= TRAIN_END) & (past.date < VALID_END)]
    te = past[past.date >= TEST_START]
    td = df[df.today & df.groupby("race").p_tab_open.transform(lambda s: s.notna().all()) & (df.field >= 4)].copy()
    print(f"# Harness picks for {today}: Betwatch-only pure form + TAB's first price\n")
    print(f"races: train {tr.race.nunique():,}, validation {va.race.nunique():,}, scored 2026 {te.race.nunique():,} "
          f"(to {te.date.max():%Y-%m-%d}); today {df[df.today].race.nunique()} races, {td.race.nunique()} with a TAB "
          f"first price on every runner; trot races {past.groupby('race').trot.first().mean():.1%}\n")
    va_, te_, m, _ = fit(tr, va, te, feats, CATS)
    # stage 2 weights separately for races priced with sectionals and the rest (the form means more with them)
    w = {}
    for grp in (True, False):
        v = va_[va_.qld == grp]
        w[grp] = stage2_fit(v) if v.race.nunique() >= 200 else stage2_fit(va_)
        print(f"stage 2, {'with' if grp else 'without'} sectionals ({v.race.nunique():,} validation races): "
              f"log p = {w[grp][0]:.2f} log(form) + {w[grp][1]:.2f} log(TAB first)")
    def s2(d):
        out = pd.Series(np.nan, index=d.index)
        for grp in (True, False):
            k = d.qld == grp
            if k.any():
                out[k] = apply2(d[k], *w[grp])
        return out.to_numpy()
    te_["p_s2"] = s2(te_)
    te_["p_equal"] = 1 / te_.field
    print("\n## 2026 so far (never seen in fitting)\n\n| races | price | winner log loss | beats TAB first? |\n"
          "|---|---|---|---|")
    for gname, part in (("all", te_), ("with sectionals (QLD)", te_[te_.qld]), ("without", te_[~te_.qld])):
        if not len(part):
            continue
        lt = winner_ll(part.p_tab_open, part.won, part.race)
        for n, c in (("equal", "p_equal"), ("form", "p_model"), ("TAB first", "p_tab_open"), ("stage 2", "p_s2")):
            l = winner_ll(part[c], part.won, part.race)
            print(f"| {gname} ({part.race.nunique():,}) | {n} | {l:.4f} | {'' if c == 'p_tab_open' else 'yes' if l < lt else 'no'} |")
    for gname, part in (("all", te_), ("with sectionals (QLD)", te_[te_.qld]), ("without", te_[~te_.qld])):
        bb = part[(part.p_s2 * part.tab_open >= 1 + EDGE) & (part.tab_last > 1)]
        if not len(bb):
            continue
        print(f"\npaper bets at TAB's first price, edge {EDGE:.0%}, {gname}: {len(bb):,} bets, {int(bb.won.sum())} "
              f"winners, ROI {np.where(bb.won == 1, bb.tab_open - 1, -1.0).mean():+.1%}; TAB price shortened after "
              f"{(bb.tab_last < bb.tab_open).mean():.0%}; ROI at TAB's last price "
              f"{np.where(bb.won == 1, bb.tab_last - 1, -1.0).mean():+.1%}")
    # TAB's first book (sum of 1 / first price over the race): under 100% means every runner was priced too big at
    # once, which reads as a placeholder or error market rather than a price anyone could take in size
    te_["book_first"] = (1 / te_.tab_open).groupby(te_.race).transform("sum")
    print("\n## 2026 paper bets at 10% edge by TAB's first book\n\n| TAB first book | bets | winners | ROI at TAB first "
          "| ROI at TAB last |\n|---|---|---|---|---|")
    bb = te_[(te_.p_s2 * te_.tab_open >= 1 + EDGE) & (te_.tab_last > 1)]
    for lo, hi in ((0, 0.9), (0.9, 1.0), (1.0, 1.1), (1.1, 1.2), (1.2, 1.3), (1.3, 9)):
        x = bb[(bb.book_first >= lo) & (bb.book_first < hi)]
        if len(x):
            print(f"| {lo:.0%} to {hi:.0%} | {len(x)} | {int(x.won.sum())} | "
                  f"{np.where(x.won == 1, x.tab_open - 1, -1.0).mean():+.1%} | "
                  f"{np.where(x.won == 1, x.tab_last - 1, -1.0).mean():+.1%} |")
    races_book = te_.groupby("race").book_first.first()
    print(f"\n2026 races with a TAB first book under 100%: {(races_book < 1).sum()} of {len(races_book)}")
    b = te_[(te_.p_s2 * te_.tab_open >= 1 + EDGE) & (te_.tab_last > 1)]
    ret = np.where(b.won == 1, b.tab_open - 1, -1.0)
    by_m = b.assign(r=ret, mo=b.date.dt.strftime("%Y-%m")).groupby("mo").agg(bets=("r", "size"), roi=("r", "mean"))
    print("\n| month | bets | ROI at TAB first |\n|---|---|---|")
    for mo, r in by_m.iterrows():
        print(f"| {mo} | {int(r.bets)} | {r.roi:+.1%} |")

    if len(td):
        td["p_model"] = renorm(m.predict_proba(td[feats + CATS], num_iteration=m.best_iteration_)[:, 1], td.race)
        td["p_s2"] = s2(td)
        td = at_open(td, late_share(bw[is_today]))
        suspect = td[(td.edge >= EDGE) & (td.book_first < 1)]
        td = td[td.book_first >= 1]                         # a first book under 100% is not a price to bet into
        print(f"races left out because TAB's first book was under 100%: {suspect.race.nunique()} "
              f"({len(suspect)} runners that would have been picks)")
        picks = td[td.edge >= EDGE].sort_values("start")
        near = td[td.edge < EDGE].sort_values("edge", ascending=False).head(10)   # closest, NOT bets
        print(f"\ntoday: {len(picks)} paper picks at an edge of {EDGE:.0%} or more, in {picks.race.nunique()} races "
              f"(sealed below)")
        rows = [pick_row(r) for r in picks.itertuples()]
        near_rows = [{"start_sydney": r.start.tz_localize("UTC").tz_convert(SYD).strftime("%H:%M"), "track": r.TRACK,
                      "race": r.race_number, "no": int(r.number), "horse": r.horse_name, "tab_first": r.tab_open,
                      "tab_latest": r.tab_last, "fair_price": round(1 / r.p_s2, 2), "edge": round(r.edge, 3),
                      "sectionals": bool(r.qld)}
                     for r in near.itertuples()]
        from greyhound import sealed
        with tempfile.NamedTemporaryFile("wb", suffix=".pem", delete=False) as fh:
            fh.write(base64.b64decode(a.pub)); pk = fh.name
        if a.orders:
            # BetMatic order file (14 Dec 2026, founder: "Set up Betmatic"): one row per pick (order_row). Written to the
            # runner only: the Actions log is public, so nothing here is printed.
            import csv
            with open(a.orders, "w", newline="") as fh:
                wr = csv.writer(fh); wr.writerow(ORDER_COLS)
                wr.writerows(order_row(today, r) for r in picks.itertuples())
        lines, sha = sealed.seal(json.dumps({"day": str(today), "picks": rows, "closest_not_bets": near_rows}).encode(), Path(pk))
        print(f"sha256 {sha}")
        print("\n".join(lines))
    else:
        print("\ntoday: no race with a TAB first price on every runner yet")


if __name__ == "__main__":
    main()
