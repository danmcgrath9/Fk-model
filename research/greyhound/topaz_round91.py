"""Round 91 (Test 113): the open model on another state's own races (21 Dec 2026, founder: "Just got approved for
other states"; GRV approved our Topaz access for SA, Tasmania and WA that morning)

Test 112 found TAB's first price as soft in every state as in Victoria, with no model. This walks the open model
(Test 98, round 79) on one state's races, the way it was walked on Victoria's, with two changes the data forces:

  - ours with Isolynx is stood in by ours. Our Isolynx pull is Victoria's, so the state's walk of ours (no Isolynx)
    is named in both places (WALK_CACHE_USE and WALK_ISO_USE). Run on Victoria with Victoria's walk without Isolynx
    in both places, the same script says what losing Isolynx costs, so the states are read against a like-for-like
    Victoria.
  - TAB's prices come from the all-states Betwatch pull (gh topaz betwatch=australia: betwatch_AU_G files through
    BETWATCH_GLOB), joined to the state's runners by date and name as Victoria's are.

Everything else is Test 98's: the base walk's settings (the env input, as the 12 Dec rebuild: WALK_GRV_RATING,
WALK_RELIABLE, WALK_LEAD, WALK_SP_WEIGHT=0.5, WALK_TRACK, WALK_REFIT_EVERY=6, WALK_TO=2026-11-13), the label (BSP
corrected, fitted May 2023 to Jan 2025), TAB's first book as the offset, the inputs known on a live morning, the
refits, scored February 2025 on. The bets are the live rule's: the 2-point margin at TAB's first price after its
deduction, our fair price under $15, a quarter of Kelly capped at 5% of the bank, in units of 1.87% of the bank (Test
98's average bet, the live tracker's unit), and in dollars at $50 a unit.

Stated before the run: the walk, its distance to BSP and winners' log loss beside TAB's first book; the quarter-Kelly
bets by the corrected BSP and realised, Feb 2025 on and by half, and by three months; the 2-point margin flat. The
fit is saved in the walk cache as corr_r91_<STATE> (race, dog and our price only).

Several states at once (21 Dec 2026, founder: "did you try and do an individual SA model?", then "What about Victoria
greyhounds that go to SA"): with other states' pulls beside the state's (gh topaz env TOPAZ_ALSO=VIC, BSP_STATE=VIC,SA),
one model is walked on all their races together and scored for each state on its own, and section 8 splits each
state's runners by whether the dog had run in another state on an earlier day, beside the single-state run's fit
(corr_r91_<STATE> in the walk cache, WALK_ALSO naming that run's walk) on the same runners. A single-state model never
sees a travelling dog's form from the other state.

    ROUND91_STATE=SA                (the label for the saved fit, e.g. VIC+SA for a combined run)
    ROUND91_WALK=<signature>        (optional: a saved walk of ours to read by name; else walked and saved under its
                                     signature, which is printed)
    python research/greyhound/topaz_round91.py DIR LABEL

One day's bets (21 Dec 2026, founder: "What would we of bet today"): ROUND91_SHOW_DAY=YYYY-MM-DD lists the bets the
walk made on that day, at TAB's first price, by the live rule, SEALED (greyhound/sealed.py), because the names are
GRV's and the prices Betwatch's. Out of sample like every other bet here: the day's runners are priced by the refit
before them. Run with WALK_TO past the day and the Betwatch month that holds it pulled.

Counts, sums and rates only: no race, dog or price is printed.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_round50 as R50       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round64 as R64       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round70 as R70       # noqa: E402
import topaz_round73 as R73       # noqa: E402
import topaz_round79 as R79       # noqa: E402
import topaz_v1 as V1             # noqa: E402
import topaz_walk as W            # noqa: E402

UNIT_SHARE = 0.0187               # Test 98's average quarter-Kelly bet, the live tracker's unit
DOLLARS = 50.0                    # founder, 20 Dec 2026: backtests at $50 a unit
# How often the walk refits (founder, 21 Dec 2026: "6 months old is old as fuck... It should be weekly"; live refits
# both every Sunday). Ours every six months and the open model every two were the research defaults.
OURS_EVERY = int(os.environ.get("ROUND91_OURS_EVERY", "6") or 6)
OPEN_EVERY = int(os.environ.get("ROUND91_OPEN_EVERY", "0") or 0)    # 0: round 41's two months


def ours_walk(d: str, t0: float) -> str:
    """The name of the state's walk of ours (no Isolynx): ROUND91_WALK if given, else walked (or read) under its
    signature and saved in the walk cache. Empty when it could not be saved."""
    name = os.environ.get("ROUND91_WALK", "").strip()
    if name:
        print(f"Ours: the saved walk {name}, named\n")
        return name
    os.environ.pop("WALK_CACHE_USE", None)
    df, num, rel, note = R50.base(d)
    print(note)
    first = pd.Period(R50.FIRST, "M")
    sig = W.walk_signature(df, num, rel, first, OURS_EVERY)
    print(f"\nRunners: {len(df):,}; inputs: {len(num)}; {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    df, log = W.walk_cached(df, num, rel, first, t0, OURS_EVERY)
    for m, s in log:
        if "priced by" not in s:
            print(f"- {m}: {s}")
    if any("time guard" in s for _, s in log):
        print("\nOurs: NOT saved (the time guard stopped it)")
        return ""
    print(f"\nOurs walked and saved as {sig}: {int(df.p_a.notna().sum()):,} runners priced. "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    return sig


def dollars(units: float) -> str:
    return f"{'+' if units >= 0 else '-'}${abs(units) * DOLLARS:,.0f}"


def pull_states(d: str):
    """(the states in the folder, race_id -> state, each dog's first run date in each state), from the pull's files
    (runs_<STATE>_<YYYY-MM>.json.gz); the raw files are read only when the folder holds more than one state."""
    import gzip
    import json
    files = sorted(Path(d).glob("runs_*_*.json.gz"))
    states = sorted({f.name.split("_")[1] for f in files})
    if len(states) < 2:
        return states, {}, None
    where, rows = {}, []
    for f in files:
        st = f.name.split("_")[1]
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for row in json.load(fh):
                rid, dog, day = row.get("raceId"), row.get("dogId"), row.get("meetingDate")
                if rid is None:
                    continue
                where[int(rid)] = st
                if dog is not None and day and not row.get("scratched"):
                    rows.append((str(int(dog)), str(day)[:10], st))
    h = pd.DataFrame(rows, columns=["dog", "date", "state"])
    h["date"] = pd.to_datetime(h.date, errors="coerce")
    return states, where, h.groupby(["dog", "state"]).date.min().unstack()


def ran_elsewhere(t: pd.DataFrame, t_state: np.ndarray, first: pd.DataFrame) -> np.ndarray:
    """Runners whose dog ran in another state on an earlier day (from the pulls in this run)."""
    f = first.reindex(t.dog.astype(str).values)
    day = pd.to_datetime(t.date).values.astype("datetime64[ns]")
    out = np.zeros(len(t), bool)
    for col in f.columns:
        v = f[col].values.astype("datetime64[ns]")
        out |= (t_state != col) & ~np.isnat(v) & (v < day)
    return out


def single_state_model(t: pd.DataFrame, st: str):
    """The single-state run's chances (corr_r91_<STATE> in the walk cache) over t's runners, or None."""
    f = Path(os.environ.get("WALK_CACHE_DIR", "")) / f"corr_r91_{st}.csv.gz"
    if not f.exists():
        return None
    c = pd.read_csv(f, dtype={"race_id": "int64", "dog": str}).drop_duplicates(["race_id", "dog"])
    k = pd.DataFrame({"race_id": t.race_id.values.astype("int64"), "dog": t.dog.values.astype(str)})
    return k.merge(c, on=["race_id", "dog"], how="left").c_v.values


def travellers(st, t, tq, paid, sel, away, models) -> None:
    """Section 8: the state's runners split by whether the dog ran in another state before, each model's live bets."""
    since = R63.R36.in_period(t, R63.SINCE, None) & sel
    print("## 8. Dogs that ran in another state before, against dogs that have only run here, Feb 2025 on\n")
    print(f"Runners at TAB's first price: {int((since & away).sum()):,} had run in another state before, "
          f"{int((since & ~away).sum()):,} had not.\n")
    print("| runners | model | bets | units staked | corrected BSP per unit staked (SE) | corrected BSP units | "
          "realised units |\n|" + "---|" * 7)
    both = np.ones(len(t), bool)
    for v in models.values():
        both &= np.isfinite(v)
    for gname, g in (("ran in another state before", away), ("only ever ran here", ~away)):
        for mname, c in models.items():
            pm = c / pd.Series(t.p_book.values.astype(float)).groupby(t.race_id.values).transform("sum").values
            u = R73.raw_kelly(pm, paid) / UNIT_SHARE
            mm = R68.margin_bets(t, pm, 0.02) & (u > 0) & since & g & both
            s = R68.staked(tq, mm, paid, u)
            cells = (f"{s['n']:,} | {s['staked']:,.0f} | {s['per']:+.1%} ({s['se']:.1%}) | {s['units']:+,.1f} | "
                     f"{s['real']:+,.1f}") if s["n"] else "0 | | | |"
            print(f"| {gname} | {mname} | {cells} |")
    print()


def score(st, t, tq, paid, bets, m, u, sel, R, p, q, tab, okr, race, dates) -> None:
    """Sections 4 to 7 for one state's runners (sel over t, okr over R)."""
    ok = okr & (dates >= np.datetime64(R64.SPLIT)) & np.isfinite(p)
    print(f"# {st}\n")
    if ok.any():
        tab_d = R64.distance(tab[ok], q[ok], race[ok])
        dd = R64.distance(p[ok], q[ok], race[ok])
        print(f"## 4. Distance to BSP, Feb 2025 on, clean races ({int(ok.sum()):,} runners)\n\n| price | distance to "
              "BSP (thousandths) | of TAB's distance closed | winners' log loss |\n|---|---|---|---|")
        print(f"| TAB's first book | {tab_d:.2f} | | {V1.ll(tab[ok], R.won.values[ok]):.4f} |")
        print(f"| the open model | {dd:.2f} | {1 - dd / tab_d:+.1%} | {V1.ll(p[ok], R.won.values[ok]):.4f} |\n")
    periods = [("Feb 2025 on", R63.SINCE, None)] + R63.HALVES
    print("## 5. The live rule: the 2-point margin, fair under $15, a quarter of Kelly in units of 1.87% of the "
          "bank\n")
    print("| period | bets | units staked | corrected BSP per unit staked (SE) | corrected BSP units | realised units | "
          "luck in the realised units (SD) | deepest fall, realised | losing months |\n|" + "---|" * 9)
    for pname, lo, hi in periods:
        per = R63.R36.in_period(t, lo, hi) & sel
        print(f"| {pname} | " + R73.kelly_row(t, tq, m & per, paid, u) + " |")
    since = R63.R36.in_period(t, R63.SINCE, None) & sel
    s = R68.staked(tq, m & since, paid, u)
    if s["n"]:
        months = R67.months_in(t, since)
        print(f"\nFeb 2025 on, at ${DOLLARS:.0f} a unit: {s['n']:,} bets ({s['n'] / months:.0f} a month), "
              f"{s['staked']:,.0f} units staked (${s['staked'] * DOLLARS:,.0f}); by the corrected BSP "
              f"{s['units']:+,.1f} units ({dollars(s['units'])}, {s['units'] / months:+.1f} a month); realised "
              f"{s['real']:+,.1f} units ({dollars(s['real'])}), {s['real'] / s['staked']:+.1%} on turnover.\n")
    print("## 6. By three months: bets, corrected BSP units / realised units\n")
    print("| three months | bets | corrected BSP / realised |\n|---|---|---|")
    for bname, lo, hi in R68.blocks(R63.SINCE, None):
        per = R63.R36.in_period(t, lo, hi) & sel
        s = R68.staked(tq, m & per, paid, u)
        print(f"| {bname} | {s['n'] if s['n'] else 0:,} | "
              + (f"{s['units']:+,.1f} / {s['real']:+,.1f} |" if s["n"] else "no BSP yet |"))
    print("\n## 7. The same bets flat, one unit each\n")
    print("| period | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | "
          "corrected BSP units |\n|" + "---|" * 8)
    for pname, lo, hi in periods:
        per = R63.R36.in_period(t, lo, hi) & sel
        print(f"| {pname} | " + R67.cells(t, tq, bets & per, paid, R67.months_in(t, per)) + " |")
    print()


MARGINS = (0.02, 0.03, 0.04, 0.05, 0.06)


def margin_table(st, t, tq, paid, pm, u, sel) -> None:
    """Section 9: the same quarter-Kelly staking at margins of 2 to 6 points, fair under $15, Feb 2025 on, with each
    half's corrected BSP per unit staked, so a thinner state can be checked for needing a bigger edge."""
    print(f"## 9. {st}: the margin, Feb 2025 on, fair under $15, a quarter of Kelly\n")
    print("| margin | bets | a month | units staked | corrected BSP per unit staked (SE) | corrected BSP units | "
          "realised units | " + " | ".join(f"{h} per unit (SE)" for h, _, _ in R63.HALVES) + " |\n|" + "---|" * 9)
    since = R63.R36.in_period(t, R63.SINCE, None) & sel
    months = R67.months_in(t, since)
    for mg in MARGINS:
        mm = R68.margin_bets(t, pm, mg) & (u > 0)
        s = R68.staked(tq, mm & since, paid, u)
        if not s["n"]:
            print(f"| {mg * 100:.0f} points | 0 |" + " |" * 7)
            continue
        halves = []
        for _, lo, hi in R63.HALVES:
            h = R68.staked(tq, mm & R63.R36.in_period(t, lo, hi) & sel, paid, u)
            halves.append(f"{h['per']:+.1%} ({h['se']:.1%})" if h["n"] else "none")
        print(f"| {mg * 100:.0f} points | {s['n']:,} | {s['n'] / months:.0f} | {s['staked']:,.0f} | "
              f"{s['per']:+.1%} ({s['se']:.1%}) | {s['units']:+,.1f} | {s['real']:+,.1f} | " + " | ".join(halves) + " |")
    print()


def show_day(day: str, state: str, t: pd.DataFrame, pm: np.ndarray, paid: np.ndarray, u: np.ndarray,
             m: np.ndarray) -> str:
    """The bets on one day, sealed: venue, race, box, dog, TAB's first price, the price paid after TAB's deduction, our
    fair price, the quarter-Kelly units and whether the dog won. The log gets counts and ciphertext only."""
    import json
    from greyhound.sealed import seal
    on = (pd.to_datetime(t.date).dt.strftime("%Y-%m-%d") == day).values
    if not on.any():
        return f"{day}: no runners at TAB's first price on the day (is the Betwatch month pulled, and WALK_TO past it?)"

    def col(*names):
        for n in names:
            if n in t:
                return t[n].values
        return np.full(len(t), "", dtype=object)

    def txt(v):
        return "" if v is None or (isinstance(v, float) and not np.isfinite(v)) else str(v)

    venue, race_no, box, dog = col("track_name", "track"), col("race_number"), col("box"), col("dog_name", "dog")
    rows = []
    for i in np.flatnonzero(on & m):
        rows.append({"venue": txt(venue[i]), "race": txt(race_no[i]), "box": txt(box[i]), "dog": txt(dog[i]),
                     "race_id": int(t.race_id.values[i]), "tab_first": round(float(t.price.values[i]), 2),
                     "paid": round(float(paid[i]), 3), "fair": round(float(1 / pm[i]), 2),
                     "units": round(float(u[i]), 2), "won": int(t.won.values[i]) if np.isfinite(t.won.values[i]) else None})
    rows.sort(key=lambda r: (r["venue"], int(r["race"]) if r["race"].isdigit() else 99, r["box"]))
    payload = {"day": day, "state": state, "races": int(pd.Series(t.race_id.values[on]).nunique()),
               "runners": int(on.sum()), "bets": rows}
    lines, sha = seal(json.dumps(payload, separators=(",", ":")).encode())
    staked = sum(r["units"] for r in rows)
    back = sum(r["units"] * (r["paid"] - 1) if r["won"] == 1 else -r["units"] for r in rows if r["won"] is not None)
    return (f"{day}: {payload['races']} races and {payload['runners']} runners at TAB's first price; {len(rows)} bets, "
            f"{staked:.2f} units staked, {back:+.2f} units realised; sealed, sha256 {sha}\n" + "\n".join(lines))


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    state = os.environ.get("ROUND91_STATE", "").strip().upper() or "STATE"
    bdir = os.environ.get("BETWATCH_DIR", "")
    print(f"# {label}: round 91, the open model on {state}'s own races\n")
    if not bdir or not os.path.isdir(bdir):
        print("No Betwatch files (BETWATCH_DIR): nothing to test")
        return 1
    if not os.environ.get("WALK_CACHE_DIR", ""):
        print("No WALK_CACHE_DIR: the walk of ours could not be saved or named, so nothing is run")
        return 1
    print(f"Betwatch files read: {os.environ.get('BETWATCH_GLOB', 'betwatch_VIC_G_*.json.gz')}, "
          f"{len(list(Path(bdir).glob(os.environ.get('BETWATCH_GLOB', 'betwatch_VIC_G_*.json.gz'))))} months\n")

    iso = "with Isolynx" if os.environ.get("ISOLYNX_DIR", "") else "no Isolynx"
    plus = ", the tracking plus inputs" if os.environ.get("WALK_ISO_PLUS", "").lower() == "yes" else ""
    print(f"## 1. Ours, walked forward on this state's races ({iso}{plus})\n")
    name = ours_walk(d, t0)
    if not name:
        return 1
    os.environ["WALK_CACHE_USE"] = name
    os.environ["WALK_ISO_USE"] = name               # ours stands in for ours with Isolynx

    print("## 2. The open model's inputs, at TAB's first price\n")
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    keep, drop = R79.live_inputs(inputs)
    race, dates = R.race_id.values, R.date.values.astype("datetime64[ns]")
    ran = x.is_ran.astype(bool).values
    yr = pd.Series(pd.to_datetime(R.date.values).year)
    print(f"Runners that ran at TAB's first price: {len(R):,} in {R.race_id.nunique():,} races, "
          f"{pd.to_datetime(R.date).min():%b %Y} to {pd.to_datetime(R.date).max():%b %Y}; by year: "
          + ", ".join(f"{y} {n:,} races" for y, n in R.groupby(yr.values).race_id.nunique().items()) + "\n")
    print(f"Inputs: {len(inputs)}; known on the morning: {len(keep)}; dropped as BSP-based: {len(drop)}. "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in.\n")

    if OPEN_EVERY:
        import topaz_round41 as R41
        R41.EVERY = OPEN_EVERY
    print(f"## 3. The open model, walked (refitted every {OPEN_EVERY or 2} months; ours every {OURS_EVERY})\n")
    p, log, share = R70.walk_faster(R.assign(off=off_tab), XR[keep], q, use)
    print("; ".join(log) + "\n")
    print("Its inputs by share of gain: " + ", ".join(f"{k} {v:.1%}" for k, v in share.head(20).items()) + "\n")

    clean = (R.n_later.fillna(0).values == 0)
    if not (use & clean & (dates >= np.datetime64(R64.SPLIT)) & np.isfinite(p)).any():
        print("No clean races with a BSP from February 2025: nothing to score")
        return 1
    s_tab = pd.Series(R.p_book.values).groupby(race).transform("sum").values
    x["c_v"] = x.p_book
    x.loc[R["index"].values, "c_v"] = p * s_tab
    cdir = os.environ.get("WALK_CACHE_DIR", "")
    Path(cdir).mkdir(parents=True, exist_ok=True)
    x.loc[ran, ["race_id", "dog", "c_v"]].to_csv(Path(cdir) / f"corr_r91_{state}.csv.gz", index=False,
                                                 float_format="%.9g")
    t = x[ran].reset_index(drop=True)
    t["c_v"] = x.c_v.values[ran]
    t["q_bsp"], _ = R58.corrected_bsp(t)
    tq = t.assign(p_bsp=t.q_bsp)
    paid = R68.paid_price(t)
    pm = R67.model_chance(t, "c_v")
    bets = R68.margin_bets(t, pm, 0.02)
    u = R73.raw_kelly(pm, paid) / UNIT_SHARE
    m = bets & (u > 0)

    show = os.environ.get("ROUND91_SHOW_DAY", "").strip()
    if show:
        print("## The bets on " + show + ", sealed\n")
        try:
            print(show_day(show, state, t, pm, paid, u, m) + "\n")
        except Exception as e:                          # the type and the place only: the log is public
            import traceback
            tb = traceback.extract_tb(e.__traceback__)[-1]
            print(f"the day's bets failed ({type(e).__name__} at {Path(tb.filename).name}:{tb.lineno})\n")

    names, where, first = pull_states(d)
    if len(names) < 2:
        r_state = np.full(len(R), names[0] if names else state, dtype=object)
        t_state = np.full(len(t), names[0] if names else state, dtype=object)
    else:
        r_state = pd.Series(race).map(where).fillna("?").values
        t_state = t.race_id.map(where).fillna("?").values
        print("One model walked on " + ", ".join(names) + "'s races together; scored for each state on its own.\n")
    for st in names or [state]:
        sel = t_state == st
        score(st, t, tq, paid, bets, m, u, sel, R, p, q, tab, use & clean & (r_state == st), race, dates)
        margin_table(st, t, tq, paid, pm, u, sel)
        if first is not None:
            models = {"walked on " + " + ".join(names): t.c_v.values.astype(float)}
            single = single_state_model(t, st)
            if single is not None:
                models[f"walked on {st} alone"] = single
            travellers(st, t, tq, paid, sel, ran_elsewhere(t, t_state, first), models)
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 91"))
