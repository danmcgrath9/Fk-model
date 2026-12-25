"""Test 35: the sheet made days ahead from BetMatic's race schedule (26 Dec 2026, founder: "Send all to betmatic when fields come out").

    python research/harness/bw_thin.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

Betwatch lists a harness race only once TAB has opened it or it is race morning. BetMatic's schedule has the fields about three days ahead, but only track,
race, start, number and name. thin() fills in the rest from the horses' own last runs. Is a sheet made that way good enough to bet?

RULES, WRITTEN BEFORE ANY RESULT WAS SEEN
1. 18 race days of 2026 (12 Saturdays, 6 others, evenly spread), each priced three ways: as every test does (full card, form to the day before); full card
   with form stopping three days before; and the thin card with the same old form. Same models, same races.
2. Bets are the sheet's own: our four states, 10% edge, at TAB's first price. The thin sheet is worth sending if its bets are worth at least two thirds of
   the usual sheet's at BSP, and at least +10%, and its units at BSP are at least half. Units won and lost on so few days are mostly luck and decide nothing.
Counts and scores only.

TEST 36 (written before its results): the same days with the missing details put back a group at a time (KEEP). A card with a group back is worth sending on
rule 2's own terms; the smallest such group says what has to be found ahead of time.
"""
import multiprocessing as mp, os, sys, time
from datetime import timedelta
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bw_live import class_top, SYD

AHEAD, CUT, LIVE = 3, .10, ("VIC", "NSW", "QLD", "TAS")
THIN_OK = False          # may bw_ahead.py send a sheet made this way? NO: Test 35 failed (26 Dec 2026, run 51858168457: -0.9% at BSP against +16.9% as tested)
WHO, RACE = ("driver", "trainer"), ("race_name", "class", "bw_distance")
KEEP = {"thin card": (), "thin + driver, trainer": WHO, "thin + race details": RACE, "thin + both": WHO + RACE, "thin + both + handicap": WHO + RACE + ("barrier",)}      # Test 36: which missing details matter


def thin(rows, hist, real=()):
    """The card as BetMatic's schedule gives it (track, state, race, start, number, name), the rest guessed from past runs: driver and trainer as the horse
    last raced, trot or pace and class as most of the field last raced, the track's usual distance and condition, no handicap."""
    keep = ["bw_race", "horse_name", "bw_date", "bw_start", "bw_track", "race_number", "bw_state", "number", "scratched"]
    out = rows[keep].reindex(columns=rows.columns).copy(); out["emergency"] = False; out["bw_has_results"] = False
    h = hist[~hist.scratched & hist.horse_name.notna() & hist.bw_start.notna()].sort_values("bw_start", kind="stable"); last = h.drop_duplicates("horse_name", keep="last").set_index("horse_name")
    for c in ("driver", "trainer"):
        out[c] = out.horse_name.map(last[c])
    trot = lambda s: s.astype("string").str.upper().str.contains("TROT").fillna(False).astype(bool); most = lambda s: s.mode().iloc[0] if s.notna().any() else None
    was = pd.DataFrame({"race": out.bw_race, "trot": out.horse_name.map(trot(last.race_name)), "class": out.horse_name.map(last["class"])}); g = was[~out.scratched].groupby("race")
    is_trot = g.trot.apply(lambda s: s.dropna().astype(float).mean() > .5); cls = g["class"].agg(most); out["race_name"] = np.where(out.bw_race.map(is_trot).fillna(False).astype(bool), "TROT", "PACE"); out["class"] = out.bw_race.map(cls)
    r = h[h.bw_start >= h.bw_start.max() - pd.Timedelta(days=365)].drop_duplicates("bw_race", keep="last"); r = r.assign(t=trot(r.race_name)); dist = r.groupby(["bw_track", "t"]).bw_distance.agg(most).to_dict(); track = r.groupby("bw_track").bw_distance.agg(most).to_dict()
    out["bw_distance"] = [dist.get((a, b == "TROT")) or track.get(a) for a, b in zip(out.bw_track, out.race_name)]; out["track_condition"] = out.bw_track.map(r.groupby("bw_track").track_condition.last())
    out["barrier"] = 0
    for c in real:                                    # Test 36: these as they really were
        out[c] = rows[c]
    for c in ("bw_distance", "barrier", "tab_open", "tab_last", "tab_now", "horse_bw", "scr_first"):
        if c in out:
            out[c] = pd.to_numeric(out[c], errors="coerce")
    return out


def days(all_days):
    """12 Saturdays and 6 other days, evenly spread, never the last week (its form may not be complete)."""
    d = sorted(x for x in all_days if x <= max(all_days) - timedelta(days=7)); sat, rest = [x for x in d if x.weekday() == 5], [x for x in d if x.weekday() != 5]
    pick = lambda v, n: [v[int(i)] for i in np.linspace(1, len(v) - 1, n)] if len(v) > n else v; return sorted(pick(sat, 12) + pick(rest, 6))


def one(day):
    """One day's inputs from form that stops AHEAD days before: full card and thin card. Runs in its own process, before any model is trained."""
    from bw_paper import Paper, same_day_blind
    from bw_fast import fill_today
    BW, td, rq = G; dt = pd.to_datetime(BW.bw_date).dt.date; m = Paper(BW[dt < day - timedelta(days=AHEAD - 1)], day, td, rq, None, train=False)
    rows = same_day_blind(fill_today(BW[dt == day])).assign(horse_bw=np.nan); out = {"old form": m.inputs(rows), **{k: m.inputs(thin(rows, m.hist, r)) for k, r in KEEP.items()}}
    print(f"{day}: {rows.bw_race.nunique()} races", flush=True); return day, out


def main(bf_dir, bw_dir, label):
    global G
    from bw_data import load_betwatch
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"; print(f"# {label}: Test 35, the sheet from BetMatic's schedule\n")
    td, rq = os.environ.get("TAS_DIR", "tas-data"), os.environ.get("RQ_DIR", "rq-cache"); BW = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last"); dt = pd.to_datetime(BW.bw_date).dt.date; G = (BW, td, rq)
    D = days({x for x in dt[BW.bw_has_results.astype(bool)] if x.year == 2026}); print(f"{len(D)} days: {sum(x.weekday() == 5 for x in D)} Saturdays {clock()}", flush=True)
    with mp.get_context("fork").Pool(3, maxtasksperchild=1) as p:                # before LightGBM starts its own threads
        got = dict(p.imap_unordered(one, D, chunksize=1))
    print(f"inputs ready {clock()}", flush=True)
    from bw_paper import Paper, FOLLOW, BOOK, load_bf
    from bw_drift import bw_scr, TEST_START
    from bw_sheet import usable, ranges
    from bw_units import returns
    from bw_ratings import ll
    m = Paper(BW, max(dt) + timedelta(days=1), td, rq, load_bf(bf_dir)); te = m.te.assign(p_model=m.chances(m.te)); te = te[pd.to_datetime(te.date).dt.date.isin(D)]
    base = te.merge(bw_scr.read(bw_dir, TEST_START[:7]), on=["race", "number"], how="left"); base["bt"] = (1 / base.tab_open).groupby(base.race).transform("sum") + base.late_first; V = {"as tested": base}
    for k in ("old form", *KEEP):
        a = pd.concat([o[k].assign(p_model=m.chances(o[k]))[["race", "number", "p_model"]] for o in got.values()]); b = base.drop(columns="p_model").merge(a, on=["race", "number"], how="left"); V[k] = b
    ok = ~pd.concat([b.set_index(["race", "number"]).p_model.isna() for b in V.values()], axis=1).any(axis=1).groupby(level=0).any(); keep = set(ok.index[ok]); print(f"{len(keep):,} races priced every way {clock()}\n")
    f = V["as tested"].set_index(["race", "number"]).p_model; B = {}
    print("| card | log loss, no TAB price | correlation with as tested | bets, winners | units | return | worth at BSP | units at BSP | bets shared with as tested |\n|---|---|---|---|---|---|---|---|---|")
    yes = {}
    for sat in (None, True, False):
        for k, b in V.items():
            b = b[b.race.isin(keep)]; w = pd.to_datetime(b.date).dt.weekday == 5; b = b if sat is None else b[w == sat]; x = usable(b); lo, hi = ranges(x, m.w, FOLLOW, BOOK)[CUT].T
            z = x[(x.tab_open >= lo - 1e-9) & (x.tab_open <= hi + 1e-9) & x.state.astype(str).isin(LIVE)]; r, v = returns(z); B[(sat, k)] = set(zip(z.race, z.number)); i = b.set_index(["race", "number"]).p_model
            print(f"| {'all days' if sat is None else 'Saturdays' if sat else 'other days'}: {k} | {ll(b.p_model, b):.4f} | {np.corrcoef(np.log(i), np.log(f.reindex(i.index)))[0, 1]:.3f} | {len(z)}, {int(z.won.sum())} | {r.sum():+.1f} | {r.mean():+.1%} | {np.nanmean(v):+.1%} | {np.nansum(v):+.1f} | {len(B[(sat, k)] & B[(sat, 'as tested')])} |")
            if sat is None and k == "as tested":
                need = np.nanmean(v), np.nansum(v)
            if sat is None and k != "as tested":
                yes[k] = bool(np.nanmean(v) >= max(.10, need[0] * 2 / 3) and np.nansum(v) >= need[1] / 2)
    print(f"\nRule 2, good enough to send: {yes} {clock()}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
