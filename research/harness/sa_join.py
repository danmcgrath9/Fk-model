"""Harness Racing SA's sectionals in the same shape as Racing Queensland's (30 Dec 2026).

Source: the private repository danmcgrath9/harness-data, sa/data (typed from HRSA's published PDFs, 2026 so far; personal modelling
only). Read on GitHub's runner only: nothing from it is committed here, and logs print counts, never a horse or a time.

load_sa(dir, bw) -> (runs, margins). runs: the columns rq_join.run_features expects. Per runner: last 400m, last 800m (its third quarter
plus its fourth) and its whole time, which hx_times reads as lead + first half + last half. Metres behind at the 400m, ranked, is used
only in races that pass every check in the tables: most of those that fail do so on the 800m and 400m positions. Junk times are left out.
Betwatch's own name is used wherever it lists a runner at that date, track, race and number, as for Victoria.
"""
import os
import numpy as np, pandas as pd

from rq_join import SECTIONS, norm_track, norm_name

KEY = ["date", "track", "race_number", "tab"]


def load_sa(d, bw):
    num = lambda s: pd.to_numeric(s, errors="coerce")
    r = pd.read_csv(os.path.join(d, "sa", "data", "runners.csv"), low_memory=False); n0 = len(r)
    r = r[num(r.time_s).between(60, 300) & num(r.q3_s).between(20, 60) & num(r.q4_s).between(20, 60)]
    b = bw[bw.bw_state.astype(str).str.upper().isin(("SA", "SOUTH AUSTRALIA")) & (pd.to_datetime(bw.bw_date) >= pd.to_datetime(r.date).min())]
    seen = set(b.bw_track.map(norm_track))
    one = lambda t: t if t in seen else next((s for s in sorted(seen) if s.startswith(t) or t.startswith(s)), t)       # Globe Derby (Park)
    out = pd.DataFrame({"date": pd.to_datetime(r.date), "track": r.track.map(norm_track).map(one), "race_number": num(r.race).astype(float), "rank": num(r.place),
                        "tab": num(r.tab).astype(float), "name": r.horse.map(norm_name), "top_speed": np.nan, "dist_travelled": np.nan, "q1_rank": np.nan,
                        "q3_rank": num(r.pos400_behind_m).where(r.race_check_status == "pass"), "margin": num(r.margin_m)})
    k = pd.DataFrame({"date": pd.to_datetime(b.bw_date), "track": b.bw_track.map(norm_track), "race_number": num(b.race_number).astype(float), "tab": num(b.number).astype(float),
                      "bw_name": b.horse_name.map(norm_name), "bw_pos": num(b.bw_pos)}).drop_duplicates(KEY)
    out = out.drop_duplicates(KEY).merge(k, on=KEY, how="left"); hit = out.bw_name.notna()
    print(f"SA runners read: {len(out):,} of {n0:,} in {out.groupby(KEY[:3]).ngroups:,} races ({out.date.min():%Y-%m-%d} to {out.date.max():%Y-%m-%d}); {hit.mean():.1%} found in Betwatch; "
          f"same name on {(out.name == out.bw_name)[hit].mean():.1%}; same winner on {((out['rank'] == 1) == (out.bw_pos == 1))[hit & out.bw_pos.notna()].mean():.1%}; "
          f"tracks not in Betwatch: {sorted(set(out.track) - seen)}")
    out["name"] = out.bw_name.where(hit, out.name); out["q3_rank"] = out.groupby(KEY[:3]).q3_rank.rank(method="min")
    r = r.assign(date=pd.to_datetime(r.date), track=r.track.map(norm_track).map(one), race_number=num(r.race).astype(float), tab=num(r.tab).astype(float)).drop_duplicates(KEY)
    q3, q4, whole = num(r.q3_s).to_numpy(), num(r.q4_s).to_numpy(), num(r.time_s).to_numpy()
    for s in SECTIONS:
        out[f"t_{s}"], out[f"d_{s}"] = np.nan, np.nan
    out["t_q4"], out["d_q4"], out["t_last_half"], out["d_last_half"] = q4, 400.0, q3 + q4, 800.0
    out["t_lead"], out["t_first_half"] = whole - q3 - q4, 0.0          # no distance with them, so they make a whole time and no speed of their own
    mg = out[["date", "track", "race_number", "tab", "margin"]].copy(); out = out[out.name.notna()].drop(columns=["bw_name", "bw_pos", "margin"]).reset_index(drop=True)
    return out, mg[mg.margin.notna()]
