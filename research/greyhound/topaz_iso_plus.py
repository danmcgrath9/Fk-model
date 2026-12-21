"""The tracking data used properly (21 Dec 2026, founder: "Criminal we don't use the tracking data better").

What ours took from Isolynx until now (topaz_round6.isolynx_features, topaz_round18.check_features): each dog's earlier
tracked runs as seven par-relative measures (the jump, 50 m and 100 m times, the last 100 m, the average distance off
the rail, the speed at 100 m, top speed), each as the last run and the mean of three, and four check flags. Three
things a form analyst does with sectionals were missing, and are added here behind WALK_ISO_PLUS=yes (a WALK_ setting,
so a walk with them is a different saved walk):

1. The clean time. A dog checked mid-race ran slower than it can, and the time ratings take its time as it ran. From
   every 50 m section between the first 100 m and the last 100 m, the time lost to a dip (a section run SLOWER_BY m/s
   or more below the mean of the two either side, counted as the extra time that section took) is added back:
   clean time = result time - time lost. It is par-relative by track and distance like the others, as the last run,
   the mean of three and the best of five. Beside it, how much trouble a dog runs into: the mean time lost and places
   lost over its last five tracked runs.
2. Early position. Where the dog sat at 100 m (its position in running) over its last three tracked runs, and the
   share of its last five it was first at the first track mark.
3. The race itself. Every tracked input so far describes the dog alone; a dog's early speed matters against the dogs
   it meets today. For the early-speed measures (100 m time, jump time, clean time, early position): the dog's rank in
   today's race among the tracked dogs, and its gap to the best OTHER tracked dog (so the clear leader on paper reads
   positive and everyone else negative). And the dogs drawn inside it with more early speed, which is the crowding a
   dog meets on the way to the first turn. With fewer than two tracked dogs in a race, the race inputs are blank.

Everything is as at the end of the day BEFORE the race (greyhound.ratings._asof), as the inputs it sits beside.
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

SLOWER_BY = 0.5        # m/s below the mean of the neighbouring sections before a section counts as time lost
MAX_LOST = 1.5         # seconds: a run's time lost is capped (a fall or a near-stop is not a clean-time adjustment)
EARLY = {               # (column, higher is better)
    "iso_t100_m3": True, "iso_jump_time_m3": True, "iso_clean_m3": True, "iso_pos100_m3": False,
}


def run_extras(run: dict) -> dict:
    """From one tracked run's 50 m splits: time lost to dips (s), places lost in those sections, and positions."""
    start = sorted((x for x in run.get("runnerSplitsFromStart50") or []
                    if isinstance(x, dict) and x.get("splitDistance") is not None), key=lambda x: x["splitDistance"])
    distance = run.get("raceDistance") or 1e9
    dist = [float(x["splitDistance"]) for x in start]
    v = [x.get("splitSpeed") for x in start]
    pos = [x.get("positionInRunning") for x in start]
    lost, pl = 0.0, 0
    measured = False
    for i in range(1, len(start) - 1):
        if not (100 < dist[i] <= distance - 100) or None in (v[i - 1], v[i], v[i + 1]):
            continue
        measured = True
        exp = (float(v[i - 1]) + float(v[i + 1])) / 2
        vi = float(v[i])
        seg = dist[i] - dist[i - 1]
        if vi > 0 and exp - vi >= SLOWER_BY and seg > 0:
            lost += seg / vi - seg / exp
            if pos[i] is not None and pos[i - 1] is not None and pos[i] > pos[i - 1]:
                pl += int(pos[i] - pos[i - 1])
    marks = run.get("runnerSplitsTrackMarks") or []
    m1 = marks[0].get("positionInRunning") if marks and isinstance(marks[0], dict) else None
    p100 = next((x.get("positionInRunning") for x in start if x["splitDistance"] == 100), None)
    t = run.get("resultTime")
    return {"race_id": run.get("raceId"), "dog": run.get("dogId"), "date": str(run.get("raceDate") or "")[:10],
            "venue": run.get("venueCode"), "distance": run.get("raceDistance"), "time": t,
            "lost": min(lost, MAX_LOST) if measured else None, "lost_pl": pl if measured else None,
            "pos100": p100, "mark1_pos": m1}


def extras_table(iso_dir: str) -> pd.DataFrame:
    rows = []
    for f in sorted(Path(iso_dir).glob("isolynx_dogs_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for d in json.load(fh):
                for run in d.get("runs") or []:
                    if isinstance(run, dict):
                        rows.append(run_extras(run))
    t = pd.DataFrame(rows)
    if not len(t):
        return t
    t["date"] = pd.to_datetime(t.date, errors="coerce")
    t = t.dropna(subset=["date"]).drop_duplicates(["race_id", "dog"])
    t["dog"] = t.dog.astype("Int64").astype(str)
    for c in ("time", "lost", "lost_pl", "pos100", "mark1_pos", "distance"):
        t[c] = pd.to_numeric(t[c], errors="coerce")
    return t.sort_values(["dog", "date"]).reset_index(drop=True)


def dog_history(t: pd.DataFrame) -> pd.DataFrame:
    """One row per (dog, day): the clean-time rating's last, mean of three and best of five; trouble and early
    position over the last runs. Ratings are par-relative by venue and distance, the par from earlier runs only."""
    t = t.copy()
    t["clean"] = t.time - t.lost.fillna(0.0)
    ok = t.clean.notna() & t.time.notna() & (t.time > 0)
    t = t.sort_values("date")
    par = t[ok].groupby(["venue", "distance"]).clean.transform(lambda s: s.expanding().median().shift())
    t.loc[ok, "_r_clean"] = -(t.loc[ok, "clean"] - par)               # seconds faster than par: higher is better
    t["_led1"] = (t.mark1_pos == 1).astype(float).where(t.mark1_pos.notna())
    t = t.sort_values(["dog", "date"])
    g = t.groupby("dog")

    def roll(col, n, how):
        r = g[col].rolling(n, min_periods=1)
        return getattr(r, how)().reset_index(level=0, drop=True)

    t["iso_clean_last"] = t._r_clean
    t["iso_clean_m3"] = roll("_r_clean", 3, "mean")
    t["iso_clean_best5"] = roll("_r_clean", 5, "max")
    t["iso_lost_m5"] = roll("lost", 5, "mean")
    t["iso_lostpl_m5"] = roll("lost_pl", 5, "mean")
    t["iso_pos100_m3"] = roll("pos100", 3, "mean")
    t["iso_led1_rate5"] = roll("_led1", 5, "mean")
    cols = ["iso_clean_last", "iso_clean_m3", "iso_clean_best5", "iso_lost_m5", "iso_lostpl_m5", "iso_pos100_m3",
            "iso_led1_rate5"]
    return t.groupby(["dog", "date"])[cols].last().reset_index(), cols


def race_inputs(df: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """Each early-speed measure against today's other tracked dogs: rank, gap to the best other, and the dogs drawn
    inside with more early speed. Blank with fewer than two tracked dogs in the race."""
    feats = []
    race = df.race_id.values
    for col, higher in EARLY.items():
        if col not in df:
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        v = s if higher else -s                                        # higher is better from here
        g = v.groupby(race)
        n = g.transform("count")
        top1 = g.transform("max")
        first = g.rank(ascending=False, method="first")                # ties broken by order: a shared best is
        top2 = v.where(first >= 2).groupby(race).transform("max")      # also the second best
        gap = np.where(v >= top1, v - top2, v - top1)
        df[f"{col}_gap"] = np.where((n >= 2) & v.notna(), gap, np.nan)
        df[f"{col}_rank"] = g.rank(ascending=False, method="min").where((n >= 2) & v.notna())
        feats += [f"{col}_gap", f"{col}_rank"]
    if "iso_t100_m3" in df and "box" in df:
        k = pd.DataFrame({"r": race, "box": pd.to_numeric(df.box, errors="coerce").values,
                          "e": pd.to_numeric(df.iso_t100_m3, errors="coerce").values, "i": np.arange(len(df))})
        k = k[k.e.notna() & k.box.notna()]
        m = k.merge(k, on="r", suffixes=("", "_o"))
        m = m[(m.i != m.i_o) & (m.box_o < m.box) & (m.e_o > m.e)]
        cnt = m.groupby("i").size()
        out = np.full(len(df), np.nan)
        n_tr = pd.Series(df.iso_t100_m3.notna().values).groupby(race).transform("sum").values
        out[k.i.values] = 0.0
        out[cnt.index.values] = cnt.values
        df["iso_faster_inside"] = np.where(n_tr >= 2, out, np.nan)
        feats.append("iso_faster_inside")
    df["iso_race_tracked"] = pd.Series(df.get("iso_runs", pd.Series(0, index=df.index)).fillna(0).values > 0) \
        .groupby(race).transform("sum").values.astype(float)
    feats.append("iso_race_tracked")
    return df, feats


def iso_plus(df: pd.DataFrame, iso_dir: str) -> tuple[pd.DataFrame, list, list, str]:
    """(df, inputs, inputs to relativise in the race, note). The race-level inputs are already relative."""
    from greyhound.ratings import _asof
    t = extras_table(iso_dir)
    if not len(t):
        return df, [], [], "tracking plus: no tracked runs found"
    day, cols = dog_history(t)
    for c in cols:
        df[c] = _asof(df[["dog", "date"]], day, ["dog"], c).astype(float)
    df, rf = race_inputs(df)
    measured = t.lost.notna()
    note = (f"tracking plus IN: {len(t):,} tracked runs, time lost measured on {measured.mean():.0%}, lost on "
            f"{(t.lost[measured] > 0).mean():.0%} of those (mean {t.lost[measured & (t.lost > 0)].mean():.2f} s when "
            f"lost); {len(cols) + len(rf)} inputs; a clean-time rating before the race for "
            f"{df.iso_clean_m3.notna().mean():.0%} of runners")
    return df, cols + rf, ["iso_clean_m3", "iso_pos100_m3"], note
