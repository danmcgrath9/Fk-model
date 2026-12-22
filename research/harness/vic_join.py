"""Harness Racing Victoria's sectionals in the same shape as Racing Queensland's (22 Dec 2026).

Source: the private repository danmcgrath9/harness-data, vic/data (HRV's Sectionals Hub, 1 Jan 2023 on; personal
modelling only). Read on GitHub's runner only: nothing from it is committed here, and logs print counts, never a horse.

load_vic(dir, bw) -> one row per runner with the columns rq_join.run_features expects. Two sources, the first preferred:
  sss_runners (Triple S, positional tracking, mostly the bigger tracks): lead, halves, last quarter and last mile times with
    the metres travelled in each, top speed, total metres travelled, position at the first and third quarter: everything
    Racing Queensland gives.
  pj_runners (PJ Data, nearly every meeting): the runner's third and fourth quarter times (last half = both, 800m) and its
    metres behind the leader at the 400, ranked. The rest stays blank.
PJ files of 2023 cut long names short and some names are written differently, so wherever Betwatch lists a runner at the same
date, track, race and number, Betwatch's name is used (Test 17: the winner agrees on 100% of those).
"""
import os
import numpy as np, pandas as pd

from rq_join import SECTIONS, norm_track, norm_name

KEY = ["date", "track", "race_number", "tab"]


def _base(d):
    out = pd.DataFrame({"date": pd.to_datetime(d.date), "track": d.track.map(norm_track),
                        "race_number": pd.to_numeric(d.race_no, errors="coerce").astype(float),
                        "tab": pd.to_numeric(d.tab, errors="coerce"), "name": d.horse.map(norm_name)})
    for c in ("rank", "top_speed", "dist_travelled", "q1_rank", "q3_rank"):
        out[c] = np.nan
    for k in SECTIONS:
        out[f"t_{k}"], out[f"d_{k}"] = np.nan, np.nan
    return out


def load_vic(d, bw=None):
    num = lambda s: pd.to_numeric(s, errors="coerce")
    s = pd.read_csv(os.path.join(d, "vic", "data", "sss_runners.csv"), low_memory=False)
    a = _base(s)
    a["rank"], a["top_speed"], a["q1_rank"], a["q3_rank"] = num(s["rank"]), num(s.top_speed_kmh), num(s.q1_rank), num(s.q3_rank)
    parts = [num(s[c]) for c in ("dist_lead_m", "dist_q1_m", "dist_q2_m", "dist_q3_m", "dist_q4_m")]
    total = parts[0].fillna(0) + sum(parts[1:])                      # the newer layout prints no total (a mile race has no lead)
    a["dist_travelled"] = num(s.dist_total_m).fillna(total)
    for k, t, m in (("lead", "lead_time", "dist_lead_m"), ("first_half", "first_half", "dist_first_half_m"),
                    ("mid_half", "middle_half", "dist_middle_half_m"), ("last_half", "last_half", "dist_last_half_m"),
                    ("q4", "q4_split", "dist_q4_m")):
        tt, dd = num(s[t]), num(s[m])
        ok = (dd / tt.where(tt > 0)) > 9                              # about 1% print half the metres: not a pace
        a[f"t_{k}"], a[f"d_{k}"] = tt.where(ok), dd.where(ok)
    p = pd.read_csv(os.path.join(d, "vic", "data", "pj_runners.csv"), low_memory=False)
    b = _base(p)
    q3, q4 = num(p.q3), num(p.q4); q3, q4 = q3.where(q3 > 0), q4.where(q4 > 0)
    b["rank"] = num(p.place)
    b["t_q4"], b["d_q4"] = q4, np.where(q4.notna(), 400.0, np.nan)
    b["t_last_half"], b["d_last_half"] = q3 + q4, np.where((q3 + q4).notna(), 800.0, np.nan)
    b["q3_rank"] = num(p.pos400_m).where(q4.notna()).groupby([b.date, b.track, b.race_number]).rank(method="min")
    a["src"], b["src"] = "sss", "pj"
    out = pd.concat([a, b], ignore_index=True)
    out = out[out.name.notna()].drop_duplicates(KEY, keep="first").reset_index(drop=True)      # Triple S first
    fixed = 0
    if bw is not None:
        w = bw[bw.bw_state.eq("VIC") & bw.horse_name.notna()]
        w = pd.DataFrame({"date": pd.to_datetime(w.bw_date), "track": w.bw_track.map(norm_track),
                          "race_number": num(w.race_number).astype(float), "tab": num(w.number), "full": w.horse_name.map(norm_name)})
        full = out[KEY].merge(w.drop_duplicates(KEY), on=KEY, how="left").full
        use = full.notna() & full.ne(out.name)
        out.loc[use, "name"] = full[use]; fixed = int(use.sum())
    print(f"Victorian runners read: {len(out):,} in {out.groupby(KEY[:3]).ngroups:,} races ({out.date.min():%Y-%m-%d} to "
          f"{out.date.max():%Y-%m-%d}); full tracking on {(out.src == 'sss').mean():.0%}, last half timed on "
          f"{out.t_last_half.notna().mean():.0%}; {fixed:,} names taken from Betwatch")
    return out.drop(columns="src")
