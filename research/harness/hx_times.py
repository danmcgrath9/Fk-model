"""Time figures: how fast a run was for its track, trip and meeting (22 Dec 2026, Test 22).

The sectional inputs are raw speeds, or speeds against the same race. A figure compares runs from different days: metres a
second better than PAR (the winners' speed at that track, trip, gait and start over the year BEFORE), less the MEETING's own
speed that day after allowing for how good its fields were (Pfundt's track speed). Three figures a run: the whole trip, the last
800, the last 400. The meeting's speed is known only afterwards; a horse's figures are read only by its later runs.
"""
import os
import numpy as np, pandas as pd

from rq_join import norm_track, norm_name

FIG = ["fig_all", "fig_800", "fig_400"]


def times(td, runs, base):
    """Whole-trip, last 800 and last 400 speeds (m/s) on base's rows: Victoria and Tasmania by number, Queensland by name."""
    num = lambda s: pd.to_numeric(s, errors="coerce")
    v = pd.read_csv(os.path.join(td, "vic", "data", "pj_runners.csv"), usecols=["date", "track", "race_no", "tab", "time"], low_memory=False)
    t = pd.read_csv(os.path.join(td, "data", "runners.csv"), usecols=["meetDate", "venue", "raceNumber", "tabNumber", "h_raceTime"], low_memory=False)
    a = pd.concat([pd.DataFrame({"d": pd.to_datetime(v.date), "k": v.track.map(norm_track), "rn": num(v.race_no), "number": num(v.tab), "sec": num(v.time)}),
                   pd.DataFrame({"d": pd.to_datetime(t.meetDate), "k": t.venue.map(norm_track), "rn": num(t.raceNumber), "number": num(t.tabNumber), "sec": num(t.h_raceTime)})])
    b = pd.DataFrame({"d": base.date, "k": base.TRACK.astype(str).map(norm_track), "rn": num(base.race_number).astype(float), "number": num(base.number), "name": base.horse_name.map(norm_name)})
    K = ["d", "k", "rn"]
    sec = b.merge(a[a.sec > 0].drop_duplicates(K + ["number"]), on=K + ["number"], how="left").sec.to_numpy()
    r = runs.rename(columns={"date": "d", "track": "k", "race_number": "rn"}).drop_duplicates(K + ["name"])
    m = b.merge(r[K + ["name", "t_lead", "t_first_half", "t_last_half", "t_q4"]], on=K + ["name"], how="left"); assert len(m) == len(base)
    whole = (m.t_lead + m.t_first_half + m.t_last_half).to_numpy(); d = base.DISTANCE.astype(float).to_numpy()
    out = pd.DataFrame(index=base.index)
    for c, metres, s in (("fig_all", d, np.where(np.isfinite(sec), sec, whole)), ("fig_800", 800.0, m.t_last_half.to_numpy()), ("fig_400", 400.0, m.t_q4.to_numpy())):
        x = np.divide(metres, s, out=np.full(len(base), np.nan), where=np.nan_to_num(s) > 0); out[c] = np.where((x > 10) & (x < 17), x, np.nan)
    return out


def figures(base, sp, strength, fit_to):
    """sp: times(). strength: each runner's rating before the race. fit_to: the effect of field strength is learnt on earlier races."""
    race = base.race; g = base.groupby("race")
    stand = (pd.to_numeric(base.handicap, errors="coerce").fillna(0) > 0).groupby(race).transform("any")
    kind = base.TRACK.astype(str) + "|" + base.DISTANCE.astype(str) + "|" + base.trot.astype(str) + "|" + stand.astype(str)
    s = pd.Series(np.asarray(strength), base.index)
    R = pd.DataFrame({"date": g.date.first(), "kind": kind.groupby(race).first(), "meet": (base.TRACK.astype(str) + base.date.astype(str)).groupby(race).first(),
                      "good": s.groupby(race).mean()})
    out = pd.DataFrame(index=base.index)
    for c in FIG:
        R["y"] = sp[c].groupby(race).max()
        day = R[R.y.notna()].groupby(["kind", "date"]).y.agg(["sum", "count"]).reset_index().sort_values("date")
        w = day.set_index("date").groupby("kind")[["sum", "count"]].rolling("365D", closed="left").sum()        # strictly earlier days
        day = day.sort_values(["kind", "date"], kind="stable"); day["par"] = (w["sum"] / w["count"]).to_numpy(); day["n"] = w["count"].to_numpy()
        day.loc[~(day.n >= 5), "par"] = np.nan
        q = R.reset_index().merge(day[["kind", "date", "par"]], on=["kind", "date"], how="left").set_index("race")
        e = q.y - q.par; k = e.notna() & (q.date < fit_to)
        beta = np.polyfit(q.good[k], e[k], 1)[0] if k.sum() > 200 else 0.0
        left = e - beta * (q.good - q.good[k].mean()); mt = left.groupby(q.meet).agg(["sum", "count"])
        q["var"] = q.meet.map(mt["sum"] / (mt["count"] + 2))                                  # few races timed: pulled to nil
        out[c] = sp[c] - race.map(q.par) - race.map(q["var"])
        print(f"{c}: {out[c].notna().mean():.0%} of runners; a stronger field (+1 rating) runs {beta:+.3f} m/s; meetings vary {q['var'].groupby(q.meet).first().std():.3f} m/s")
    return out


def add_figures(d, fig):
    """Each horse's figures from its EARLIER runs, as inputs. Returns the new column names."""
    x = pd.concat([d[["hkey", "start", "race"]], fig], axis=1); x = x[x.hkey.notna()].sort_values(["hkey", "start"], kind="stable"); g = x.groupby("hkey", sort=False); new = []
    prev = g[FIG].shift(1); n = prev.fig_800.notna().groupby(x.hkey, sort=False).cumsum(); d["tf_runs"] = n.reindex(d.index); new.append("tf_runs")
    for c in FIG:
        k = "tf" + c[3:]; p = prev[c].groupby(x.hkey, sort=False)
        d[f"{k}_last"] = p.ffill().reindex(d.index)
        d[f"{k}_ewm"] = p.transform(lambda s: s.ewm(alpha=.35, ignore_na=True).mean()).reindex(d.index)
        d[f"{k}_best"] = p.transform(lambda s: s.rolling(6, min_periods=1).max()).reindex(d.index); new += [f"{k}_last", f"{k}_ewm", f"{k}_best"]
        for z in ("ewm", "best"):
            q = d[f"{k}_{z}"].groupby(d.race); d[f"{k}_{z}_vs"] = d[f"{k}_{z}"] - q.transform("mean"); d[f"{k}_{z}_rank"] = q.rank(ascending=False, method="min"); new += [f"{k}_{z}_vs", f"{k}_{z}_rank"]
    return new
