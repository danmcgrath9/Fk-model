"""Round 86: wide runners and rail-huggers against the open model (12 Dec 2026, founder: "I want to check this distance
and speed maps. I feel like we miss those dogs that stay wide or hammer rails etc")

Test 96 found that TAB's first book misses the draw (a wide runner drawn inside, a slow beginner with a clash, quicker
dogs after its lane) while ours had them about right. That was ours with Isolynx, never the open model (Test 98's fit),
which the paper bets and the band sheet are priced by, and it was never cut by track, race distance or the track's
condition on the day.

Stated before the run. Test 98's fit, walked again from the rebuilt walks (corr_r79, column c_v), February 2025 to 12
November 2026. Nothing is added to the model and nothing is refitted for the groups. First the rebuild is checked
against Test 98's own figures (the 2-point margin, flat: 2,621 bets, +298.0 corrected BSP units, +302.2 realised; 51.82
thousandths from BSP). Then, for each group of runners:

  - wins against the open model's chance, TAB's first book and the corrected BSP (A/E), and the open model's standard
    error
  - the open model's bets in the group (the 2-point margin, a quarter of Kelly at one scale): bets, corrected BSP units
    and realised units

The groups:
  - the running line: each dog's distance off the rail against dogs drawn in its box at that track and distance, from
    its last five tracked runs (from its run-line codes in metres when it has fewer than two), cut at the tenths
  - the line by box, by early speed in the field, by track and by race distance
  - the track's condition on the day (Betwatch), alone and by the line
  - Test 96's speed map: quicker dogs after its lane, quicker dogs drawn inside that run wider, the squeeze, a slow
    beginner's clash, the fastest beginner drawn in 1 or out wide, the slowest beginner drawn in 1

A group whose A/E against the open model is two standard errors or more above 1 is one it under-rates: the dogs it
misses. Below 1 by as much, it over-rates them and its bets on them should lose.

    python research/greyhound/topaz_round86.py DIR LABEL   (BETWATCH_DIR, ISOLYNX_DIR, WALK_CACHE_USE, WALK_ISO_USE)

Counts, sums and rates only: no race, dog or price is printed. Track names and the condition's words are printed.
"""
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
import gbm_v0                     # noqa: E402
import topaz_lines as L           # noqa: E402
import topaz_round50 as R50       # noqa: E402
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round64 as R64       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round70 as R70       # noqa: E402
import topaz_round73 as R73       # noqa: E402
import topaz_round79 as R79       # noqa: E402
import topaz_round32 as R32       # noqa: E402
import topaz_round89 as R89       # noqa: E402
import topaz_v1 as V1             # noqa: E402

TAG = "r79"                       # Test 98's fit, saved as corr_r79 (c_v) as round 79 saved it
LINE = ["line_any", "iso_line_avg_rail_m5", "iso_line_runs"]
MAP = ["lm_speed_rank", "lm_box_rank", "lm_contention", "lm_crossers_in", "lm_squeeze", "lm_slow_clash", "lm_clash"]
COLS = LINE + MAP                 # read for the groups only: never inputs to the fit
TEST98_INPUTS = 244               # Test 102's run: 250 inputs less its 6 crossing inputs
MIN_GROUP = 300                   # runners: a group smaller than this is not printed
LATER = (30, 5, 1)                # minutes before the start: the same bet struck later (founder's task list, 12 Dec)


def later_prices(bdir: str) -> pd.DataFrame:
    """TAB's price 30, 5 and 1 minute before the start for every dog that ran in a race with no dog scratched after
    TAB's first price, February 2025 on (NaN before TAB's first price)."""
    rows = []
    for f in sorted(Path(bdir).glob("betwatch_VIC_G_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            races = json.load(fh).get("races", [])
        for r in races:
            if str(r.get("date") or "") < R63.SINCE:
                continue
            start = R32.ts(r.get("start"))
            if not np.isfinite(start):
                continue
            rr = []
            for ru in r.get("runners", []):
                fl = R89.flucs((ru.get("books") or {}).get("Tab"), start)
                st = R32.ts(ru.get("scratched")) if ru.get("scratched") else np.inf
                rr.append((ru.get("name"), fl, np.inf if np.isnan(st) else st))
            firsts = [fl[1][0] for _, fl, _ in rr if fl[1]]
            if not firsts:
                continue
            opened = min(firsts)
            if any(np.isfinite(st) and st > opened for _, _, st in rr):
                continue
            for name, fl, st in rr:
                if np.isfinite(st):
                    continue
                row = {"date": r.get("date"), "dog_raw": name}
                for m in LATER:
                    tau = start - 60 * m
                    row[f"tab@{m}"] = R89.at(fl, tau) if fl[1] and tau >= opened else np.nan
                rows.append(row)
    bw = pd.DataFrame(rows)
    if bw.empty:
        return pd.DataFrame(columns=["date", "_dn"] + [f"tab@{m}" for m in LATER])
    bw["date"] = pd.to_datetime(bw.date, errors="coerce").dt.normalize()
    bw["_dn"] = gbm_v0.norm_name(bw.dog_raw.fillna(""))
    return bw.drop(columns="dog_raw").drop_duplicates(["date", "_dn"], keep=False)


def conditions(bdir: str) -> pd.DataFrame:
    """The track's condition on the day for every Betwatch runner: (date, normalised name, condition)."""
    rows = []
    for f in sorted(Path(bdir).glob("betwatch_VIC_G_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh).get("races", []):
                c = str(r.get("track_condition") or "").strip().title() or "Not given"
                for ru in r.get("runners", []):
                    rows.append({"date": r.get("date"), "dog_raw": ru.get("name"), "cond": c})
    bw = pd.DataFrame(rows)
    if bw.empty:
        return pd.DataFrame(columns=["date", "_dn", "cond"])
    bw["date"] = pd.to_datetime(bw.date, errors="coerce")
    bw["_dn"] = gbm_v0.norm_name(bw.dog_raw.fillna(""))
    return bw.drop(columns="dog_raw").drop_duplicates(["date", "_dn"], keep=False)


def row(won, chances, se_of, m, bets, staked) -> str:
    """runners | wins | A/E vs each chance | SE vs the open model | bets | corrected BSP units | realised units"""
    n = int(m.sum())
    w = won[m].sum()
    cells = [f"{w / np.nansum(p[m]):.3f}" for p in chances]
    p = se_of[m]
    se = np.sqrt(np.nansum(p * (1 - p))) / np.nansum(p)
    s = staked(bets & m)
    b = f"{s['n']:,} | {s['units']:+,.1f} | {s['real']:+,.1f}" if s["n"] else "0 | | "
    return f"{n:,} | {int(w):,} | " + " | ".join(cells) + f" | {se:.3f} | {b}"


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    bdir, iso_dir = os.environ.get("BETWATCH_DIR", ""), os.environ.get("ISOLYNX_DIR", "")
    print(f"# {label}: round 86, wide runners and rail-huggers against the open model\n")
    if not bdir or not os.path.isdir(bdir) or not iso_dir or not os.path.isdir(iso_dir):
        print("Betwatch (BETWATCH_DIR) and Isolynx (ISOLYNX_DIR) are both needed: nothing to test")
        return 1
    from greyhound.isolynx import table
    orig, memo = R50.base, {}

    def base_lines(dd):
        """Round 50's base with the running line and the speed map added (named so XR carries them; the fit drops
        them again below)."""
        if "v" not in memo:
            df, num, rel, note = orig(dd)
            df, _, lnote = L.add_lines(df, table(iso_dir))
            missing = [c for c in COLS if c not in df]
            for c in missing:
                df[c] = np.nan
            memo["v"] = (df, list(dict.fromkeys(list(num) + COLS)), rel, note, lnote, missing)
        df, num, rel, note = memo["v"][:4]
        return df.copy(), list(num), list(rel), note

    R50.base = base_lines
    try:
        x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    finally:
        R50.base = orig
    print(memo["v"][4] + "\n")
    if memo["v"][5]:
        print(f"Not built, so blank: {', '.join(memo['v'][5])}\n")
    keep, drop = R79.live_inputs(inputs)
    keep98 = [c for c in keep if c not in COLS]
    print(f"Test 98's inputs: {len(keep98)} (Test 98 had {TEST98_INPUTS}); dropped as BSP-based: {len(drop)}. "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in.\n")

    race, dates = R.race_id.values, R.date.values.astype("datetime64[ns]")
    ran = x.is_ran.astype(bool).values
    if R67.read_saved(x, TAG, "c_v"):
        print(f"## 1. Test 98's fit: read from the walk cache (corr_{TAG})\n")
    else:
        print(f"## 1. Test 98's fit, walked again at a learning rate of {R70.LEARNING_RATE}, up to {R70.WALK_ROUNDS:,} "
              f"rounds a refit ({(time.monotonic() - t0) / 60:.0f} minutes in)\n")
        p, log, share = R70.walk_faster(R.assign(off=off_tab), XR[keep98], q, use)
        print("; ".join(log) + "\n")
        print("Its inputs by share of gain: " + ", ".join(f"{k} {v:.1%}" for k, v in share.head(20).items()) + "\n")
        s_tab = pd.Series(R.p_book.values).groupby(race).transform("sum").values
        x["c_v"] = x.p_book
        x.loc[R["index"].values, "c_v"] = p * s_tab
        cdir = os.environ.get("WALK_CACHE_DIR", "")
        if cdir:
            Path(cdir).mkdir(parents=True, exist_ok=True)
            x.loc[ran, ["race_id", "dog", "c_v"]].to_csv(Path(cdir) / f"corr_{TAG}.csv.gz", index=False,
                                                         float_format="%.9g")
            print(f"Saved as corr_{TAG}.\n")

    t = x[ran].reset_index(drop=True)
    pv_r = R70.on_runners(R, t, "c_v")
    clean = (R.n_later.fillna(0).values == 0)
    ok = use & clean & (dates >= np.datetime64(R64.SPLIT)) & np.isfinite(pv_r)
    dd = R64.distance(pv_r[ok], q[ok], race[ok])
    print(f"Distance to BSP, Feb 2025 on, clean races ({int(ok.sum()):,} runners): {dd:.2f} thousandths (Test 98: "
          f"51.82); winners' log loss {V1.ll(pv_r[ok], R.won.values[ok]):.4f} (Test 98: 1.5568)\n")

    to_t = np.full(len(x), -1)
    to_t[np.flatnonzero(ran)] = np.arange(int(ran.sum()))
    tpos = to_t[R["index"].values]
    G = pd.DataFrame(np.nan, index=np.arange(len(t)), columns=COLS)
    G.iloc[tpos] = XR[COLS].reset_index(drop=True).values
    t["q_bsp"], _ = R58.corrected_bsp(t)
    tq = t.assign(p_bsp=t.q_bsp)
    paid = R68.paid_price(t)
    since = R63.R36.in_period(t, R63.SINCE, None)
    pv = R67.model_chance(t, "c_v")
    ptab = R64.ran_share(t.p_book.values.astype(float), t.race_id.values)
    pbsp = t.q_bsp.values.astype(float)
    won = t.won.values.astype(float)
    have = since & np.isfinite(pbsp) & np.isfinite(pv)

    print("## 2. The rebuild against Test 98, the 2-point margin, fair price under $15, flat, Feb 2025 on\n")
    print("| bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |"
          "\n|---|---|---|---|---|---|---|")
    print("| " + R67.cells(t, tq, R68.margin_bets(t, pv, 0.02) & since, paid, R67.months_in(t, since)) + " |")
    print("\nTest 98: 2,621 bets, A/E 0.982, +302.2 realised, +298.0 corrected BSP units.\n")

    raw = R73.raw_kelly(pv, paid)
    fb = R68.margin_bets(t, pv, 0.02)
    scale = raw[fb & since].mean()
    u = raw / scale
    bets = fb & (u > 0) & since
    staked = lambda m: R68.staked(tq, m, paid, u)     # noqa: E731
    tot = staked(bets)
    print(f"A quarter of Kelly at one scale ({scale:.4f}, the open model's own mean stake): {tot['n']:,} bets with a "
          f"BSP, {tot['units']:+,.1f} corrected BSP units, {tot['real']:+,.1f} realised.\n")

    la = G.line_any.values.astype(float)
    tracked = np.nan_to_num(G.iso_line_runs.values.astype(float)) >= 2
    has_line = np.isfinite(la)
    q10, q30, q70, q90 = np.nanquantile(la[have & has_line], [0.1, 0.3, 0.7, 0.9])
    box = pd.to_numeric(t.box, errors="coerce").values
    sr = G.lm_speed_rank.values.astype(float)
    dist = pd.to_numeric(t.distance, errors="coerce").values
    trk = t.track.astype(str).values
    cm = conditions(bdir)
    k = pd.DataFrame({"date": pd.to_datetime(t.date.values).normalize(),
                      "_dn": gbm_v0.norm_name(t.dog_name.fillna("")).values})
    cj = k.merge(cm, on=["date", "_dn"], how="left") if len(cm) else k.assign(cond=np.nan)
    assert len(cj) == len(t), "Betwatch duplicated runners"
    cond = cj.cond.fillna("No Betwatch race").values

    print("## 3. What the groups are built from, February 2025 on\n")
    print(f"- a running line for {np.mean(has_line[have]):.0%} of runners, from at least two tracked runs for "
          f"{np.mean(tracked[have]):.0%}")
    print(f"- the line's cuts, in metres off the rail against the dog's box at that track and distance (+ = wider): "
          f"tenth {q10:+.2f}, three tenths {q30:+.2f}, seven tenths {q70:+.2f}, nine tenths {q90:+.2f}")
    print(f"- an early-speed rank in the field for {np.mean(np.isfinite(sr[have])):.0%}")
    vc = pd.Series(cond[have]).value_counts()
    print("- the track's condition: " + ", ".join(f"{c} {n / vc.sum():.1%}" for c, n in vc.items()) + "\n")

    hard, rail = la <= q10, la <= q30
    wide, widest = la >= q70, la >= q90
    mid = (la > q30) & (la < q70)
    lines = [("hugs the rail hardest (the tenth closest)", hard), ("runs the rail (closest three tenths)", rail),
             ("the middle four tenths", mid), ("runs wide (widest three tenths)", wide),
             ("widest of all (the widest tenth)", widest)]
    inside, middle, outside = (box <= 2), (box >= 3) & (box <= 6), (box >= 7)
    fast, next2, slow = sr == 1, (sr > 1) & (sr <= 3), sr > 3
    groups = [("The running line", [(nm, m) for nm, m in lines] + [("no running line", ~has_line)])]
    sub = []
    for lname, lm in (("runs the rail", rail), ("runs wide", wide)):
        for bname, bm in (("drawn 1 or 2", inside), ("drawn 3 to 6", middle), ("drawn 7 or 8", outside)):
            sub.append((f"{lname}, {bname}", lm & bm))
    groups.append(("The line by box", sub))
    sub = []
    for lname, lm in (("runs the rail", rail), ("runs wide", wide)):
        for sname, sm in (("the fastest beginner in the field", fast), ("2nd or 3rd fastest beginner", next2),
                          ("4th fastest beginner or slower", slow)):
            sub.append((f"{lname}, {sname}", lm & sm))
    groups.append(("The line by early speed", sub))
    sub = []
    for tname in sorted(set(trk[have])):
        tm = trk == tname
        sub += [(f"{tname}: runs the rail", tm & rail), (f"{tname}: middle", tm & mid), (f"{tname}: runs wide", tm & wide)]
    groups.append(("The line by track", sub))
    sub = []
    for dname, dm in (("up to 400 m", dist <= 400), ("401 to 525 m", (dist > 400) & (dist <= 525)),
                      ("over 525 m", dist > 525)):
        sub += [(f"{dname}: runs the rail", dm & rail), (f"{dname}: middle", dm & mid), (f"{dname}: runs wide", dm & wide)]
    groups.append(("The line by race distance", sub))
    sub = []
    for c in vc.index:
        cmk = cond == c
        sub += [(f"{c}: every runner", cmk), (f"{c}: runs the rail", cmk & rail), (f"{c}: runs wide", cmk & wide)]
    groups.append(("The track's condition", sub))
    sq, sc = G.lm_squeeze.values.astype(float), G.lm_slow_clash.values.astype(float)
    sq_top = np.nanquantile(sq[have & (sq > 0)], 0.9) if np.any(have & (sq > 0)) else np.inf
    sc_top = np.nanquantile(sc[have & (sc > 0)], 0.9) if np.any(have & (sc > 0)) else np.inf
    ct, ci = G.lm_contention.values.astype(float), G.lm_crossers_in.values.astype(float)
    groups.append(("Test 96's speed map", [
        ("two or more quicker dogs want its lane", np.nan_to_num(ct) >= 2),
        ("a quicker dog drawn inside runs wider", np.nan_to_num(ci) >= 1),
        ("squeezed: the top tenth", sq >= sq_top),
        ("a slow beginner with a clash: the top tenth", sc >= sc_top),
        ("the fastest beginner, drawn 1", fast & (box == 1)),
        ("the fastest beginner, drawn 7 or 8", fast & outside),
        ("the fastest beginner, runs the rail, drawn 1 or 2", fast & rail & inside),
        ("the slowest beginner in the field, drawn 1",
         (sr >= pd.Series(sr).groupby(t.race_id.values).transform("max").values) & (box == 1)),
    ]))

    head = ("| group | runners | wins | A/E vs the open model | A/E vs TAB's first book | A/E vs the corrected BSP | "
            "SE (open model) | the open model's bets | corrected BSP units | realised units |\n|" + "---|" * 10)
    flagged = []
    for i, (title, gs) in enumerate(groups, start=4):
        print(f"## {i}. {title}, February 2025 on, runners with a corrected BSP\n\n{head}")
        for nm, m in gs:
            m = m & have
            if m.sum() < MIN_GROUP:
                continue
            print(f"| {nm} | " + row(won, [pv, ptab, pbsp], pv, m, bets, staked) + " |")
            p = pv[m]
            ae = won[m].sum() / p.sum()
            se = np.sqrt((p * (1 - p)).sum()) / p.sum()
            if abs(ae - 1) >= 2 * se:
                flagged.append((title, nm, ae, se, m))
        print()
    print(f"## {len(groups) + 4}. Groups two standard errors or more from the open model, and in each half\n")
    print(f"About {sum(len(g) for _, g in groups)} groups are tested, so a few cross two standard errors by chance; a "
          "real lean shows on the same side in both halves.\n")
    if not flagged:
        print("None.")
    else:
        print("| group | runners | A/E vs the open model (SE) | Feb 2025 to Jan 2026 | Feb 2026 on | its bets: corrected BSP "
              "units / realised |\n|---|---|---|---|---|---|")
    for title, nm, ae, se, m in flagged:
        halves = []
        for _, lo, hi in R63.HALVES:
            mh = m & R63.R36.in_period(t, lo, hi)
            halves.append(f"{won[mh].sum() / pv[mh].sum():.3f} ({int(mh.sum()):,})" if mh.any() else "")
        s = staked(bets & m)
        b = f"{s['units']:+,.1f} / {s['real']:+,.1f}" if s["n"] else "no bets"
        print(f"| {title}: {nm} | {int(m.sum()):,} | {ae:.3f} ({se:.3f}) | " + " | ".join(halves) + f" | {b} |")

    # Struck later: the open model's bets, the same dogs at TAB's price nearer the start (Test 102: crossed dogs drift
    # from TAB's first price more often than the rest, so a bet on one may be worth more struck later)
    lp = later_prices(bdir)
    lj = k.merge(lp, on=["date", "_dn"], how="left")
    assert len(lj) == len(t), "Betwatch duplicated runners"
    prices = [("TAB's first price", t.price.values.astype(float))] + \
             [(f"{m} minute{'s' if m > 1 else ''} before", lj[f"tab@{m}"].values.astype(float)) for m in LATER]
    allp = np.all([np.isfinite(pr) & (pr > 1) for _, pr in prices], axis=0)
    clean_t = t.ded.fillna(0).values == 0
    sb = fb & since & clean_t & allp & np.isfinite(pbsp)
    print(f"## {len(groups) + 5}. Struck later: the open model's bets (the 2-point margin, flat), the same dogs at TAB's "
          f"price nearer the start\n")
    print(f"Races with no dog scratched after TAB's first price, February 2025 on; {int(sb.sum()):,} of the open model's "
          f"{int((fb & since & clean_t).sum()):,} bets in them have a TAB price at every moment. Each cell: realised flat "
          f"ROI / the corrected BSP's return a bet.\n")
    print("| bets on | bets | lengthened by 1 minute before | " + " | ".join(n for n, _ in prices) + " |\n|"
          + "---|" * (3 + len(prices)))
    late_groups = [("every bet", np.ones(len(t), bool)), ("a quicker dog drawn inside runs wider", np.nan_to_num(ci) >= 1),
                   ("two or more quicker dogs want its lane", np.nan_to_num(ct) >= 2),
                   ("squeezed: the top tenth", sq >= sq_top), ("a slow beginner with a clash: the top tenth", sc >= sc_top),
                   ("runs the rail (closest three tenths)", rail), ("runs wide (widest three tenths)", wide),
                   ("no running line", ~has_line)]
    first_p, last_p = prices[0][1], prices[-1][1]
    for nm, gm in late_groups:
        m = sb & gm
        if m.sum() < 30:
            continue
        cells = []
        for _, pr in prices:
            real = np.where(won[m] == 1, pr[m] - 1, -1.0).mean()
            evb = (pbsp[m] * pr[m] - 1).mean()
            cells.append(f"{real:+.1%} / {evb:+.1%}")
        print(f"| {nm} | {int(m.sum()):,} | {np.mean(last_p[m] > first_p[m]):.0%} | " + " | ".join(cells) + " |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 86")
