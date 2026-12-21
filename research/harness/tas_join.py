"""Tasracing's harness sectionals in the same shape as Racing Queensland's (22 Dec 2026).

Source: the private repository danmcgrath9/harness-data (data/runners.csv, data/races.csv), downloaded from Tasracing's
form site with Tasracing's written permission of 21 Dec 2026 for personal modelling only: not to be published, shared
or resold. Like the RQ files, the data is read on GitHub's runner only; nothing from it is committed here, and the logs
print counts, never a horse or a time.

load_tas(dir) -> one row per Tasmanian runner with the columns rq_join.run_features expects, so the two states' runs
can be concatenated and fed to the same horse_history / attach. What Tasracing gives per runner, and how it maps:

    last 800m time  (h_h800T)   -> t_last_half over 800m   (RQ: LastHalf)
    last 400m time  (h_h400T)   -> t_q4 over 400m          (RQ: 4thQuarter)
    metres behind the leader at the 400m (h_h400Mar), ranked in the race -> q3_rank (RQ: 3rd quarter rank)

Tasracing has no per-runner first half, lead time, top speed, ground covered or first-quarter position (the lead time
and quarters it publishes are the leader's only), so those stay blank, exactly as they are on an RQ row the timing
missed. A time of 0 or blank means the track had no timing for that race: blank, never zero.
"""
import os
import numpy as np, pandas as pd

from rq_join import SECTIONS, norm_track, norm_name


def load_tas(d):
    runners = pd.read_csv(os.path.join(d, "data", "runners.csv"), low_memory=False)
    races = pd.read_csv(os.path.join(d, "data", "races.csv"), low_memory=False)
    trial = races.set_index("raceCode").isTrial.astype(str).str.lower().isin(("true", "1", "yes"))
    r = runners[~runners.scratched.astype(str).str.lower().isin(("true", "1", "yes"))]
    r = r[~r.raceCode.map(trial).fillna(False).astype(bool)]
    num = lambda c: pd.to_numeric(r[c], errors="coerce") if c in r else pd.Series(np.nan, r.index)
    t800, t400, mar400 = num("h_h800T"), num("h_h400T"), num("h_h400Mar")
    t800, t400 = t800.where(t800 > 0), t400.where(t400 > 0)
    out = pd.DataFrame({"date": pd.to_datetime(r.meetDate), "track": r.venue.map(norm_track),
                        "race_number": num("raceNumber").astype(float), "rank": num("h_finishPosition"),
                        "tab": num("tabNumber"), "name": r.horseName.map(norm_name),
                        "top_speed": np.nan, "dist_travelled": np.nan, "q1_rank": np.nan,
                        "q3_rank": mar400.where(t400.notna())})
    out["q3_rank"] = out.groupby(["date", "track", "race_number"]).q3_rank.rank(method="min")
    for k in SECTIONS:
        out[f"t_{k}"], out[f"d_{k}"] = np.nan, np.nan
    out["t_last_half"], out["d_last_half"] = t800, np.where(t800.notna(), 800.0, np.nan)
    out["t_q4"], out["d_q4"] = t400, np.where(t400.notna(), 400.0, np.nan)
    out = out[out.name.notna()].reset_index(drop=True)
    print(f"Tasracing runners read: {len(out):,} in {out.groupby(['date', 'track', 'race_number']).ngroups:,} races "
          f"({out.date.min():%Y-%m-%d} to {out.date.max():%Y-%m-%d}); last 800m timed on {out.t_last_half.notna().mean():.0%}")
    return out
