"""Round 96 (Test 123): where the open model's remaining distance to BSP sits (21 Dec 2026).

Founder: "It's crazy we can't get closer to bsp with all this data", then "Go". The open model closes about 39% of TAB's
first book's distance to the corrected BSP in Victoria (Test 115). This round does not try to close more; it splits
what is left, so the next test aims at the part that can be closed. Stated before the run:

  1. The distance is round 64's: the mean over races of sum q log(q / p), q the corrected BSP's chances, in
     thousandths. It adds up over races, so each group of races gets its share of the whole, for TAB's first book and
     for the open model, and how much of TAB's distance the model closes inside the group.
  2. Race groups: dogs scratched after TAB opened (0, 1, 2 or more; the headline figure uses only the races with none),
     field size, the hour of the jump in Melbourne (TAB opens about 7:25am in every state, Test 112, so the hour is
     the time the market had after our price), Betfair's money on the race (fifths; BSP in a thin market is a noisy
     answer, and that part of the distance is the answer's noise, not our error), and how strong BSP's favourite is.
  3. Runner groups: the distance split over each runner's BSP price band, and over how far BSP moved from our price
     (much shorter, near, much longer). A runner's part is q log(q / p) - q + p: never negative, and the parts of a
     race add up to its distance.
  4. The test of whether the late money knows something: runners grouped by BSP's price against ours. In each group,
     winners against our chances' count and against BSP's. If the dogs BSP backed hard win as BSP says and more than we
     say, the money carried information we did not have (and cannot have at 7:25am unless we find its source). If
     they win as we say, BSP was noise there and the distance overstates our error.

    ROUND96_FIT=r91_VIC  WALK_CACHE_USE / WALK_ISO_USE = the walk the fit was saved on

Section 4 (Test 124): the dog's weight on the day (Topaz fills it at kennelling, after TAB opens; the night-before card
has none) against the move from TAB's first price to BSP, and winners against TAB's first, ours, BSP and the corrected
BSP, by the change since the dog's last weighed start.
    python research/greyhound/topaz_round96.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import topaz_round12 as R12       # noqa: E402
import topaz_round50 as R50       # noqa: E402
import topaz_round64 as R64       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round79 as R79       # noqa: E402
import topaz_round93 as R93       # noqa: E402

MEL = "Australia/Melbourne"
HIST: dict = {}                    # section 5: every run's dog, date, finish, weight change and SP, from round 50's base
_BASE = R50.base


def _base_kept(d: str):
    out = _BASE(d)
    df = out[0]
    HIST["df"] = df[[c for c in ("dog", "date", "race_id", "finish", "weight_change_day", "weight_change", "p_sp")
                     if c in df]].copy()
    return out


R50.base = _base_kept


def race_norm(v: np.ndarray, race: np.ndarray) -> np.ndarray:
    s = pd.Series(v).groupby(race).transform("sum").values
    with np.errstate(divide="ignore", invalid="ignore"):
        return v / s


def table(title: str, key: np.ndarray, race: np.ndarray, kt: np.ndarray, kp: np.ndarray, order=None,
          min_races: int = 100) -> None:
    """Race groups: key is constant within a race; kt and kp are the races' distances (TAB, model), indexed by race."""
    df = pd.DataFrame({"race": race, "key": key}).drop_duplicates("race").set_index("race")
    df["kt"], df["kp"] = kt.reindex(df.index).values, kp.reindex(df.index).values
    n_all, tot_t, tot_p = len(df), df.kt.sum(), df.kp.sum()
    print(f"### {title}\n\n| group | races | share of races | TAB's distance | the model's | of TAB's closed | share of "
          f"the model's whole distance |\n|---|---|---|---|---|---|---|")
    keys = order if order is not None else sorted(df.key.dropna().unique(), key=str)
    for k in keys:
        g = df[df.key == k]
        if len(g) < min_races:
            continue
        print(f"| {k} | {len(g):,} | {len(g) / n_all:.0%} | {1000 * g.kt.mean():.1f} | {1000 * g.kp.mean():.1f} | "
              f"{1 - g.kp.sum() / g.kt.sum():+.0%} | {g.kp.sum() / tot_p:.0%} |")
    print(f"| all | {n_all:,} | 100% | {1000 * tot_t / n_all:.1f} | {1000 * tot_p / n_all:.1f} | "
          f"{1 - tot_p / tot_t:+.0%} | 100% |\n")


def runner_table(title: str, key: np.ndarray, ct: np.ndarray, cp: np.ndarray, n_races: int, order) -> None:
    """Runner groups: each runner's part (q log(q / p) - q + p, never negative) summed in its group, per race."""
    tot_p = cp.sum()
    print(f"### {title}\n\n| group | runners | TAB's part (per race) | the model's part | of TAB's closed | share of the "
          f"model's whole distance |\n|---|---|---|---|---|---|")
    for k in order:
        m = key == k
        if m.sum() < 200:
            continue
        a, b = ct[m].sum(), cp[m].sum()
        closed = f"{1 - b / a:+.0%}" if a > 0 else ""
        print(f"| {k} | {int(m.sum()):,} | {1000 * a / n_races:.1f} | {1000 * b / n_races:.1f} | {closed} | "
              f"{b / tot_p:.0%} |")
    print()


def band(x: np.ndarray, edges, labels) -> np.ndarray:
    out = np.full(len(x), None, dtype=object)
    for lo, hi, lab in zip(edges[:-1], edges[1:], labels):
        out[(x >= lo) & (x < hi)] = lab
    return out


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    tag = os.environ.get("ROUND96_FIT", "r91_VIC").strip()
    print(f"# {label}: round 96, where the open model's distance to BSP sits (fit {tag})\n")
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    if not R67.read_saved(x, tag, "c_v"):
        print(f"corr_{tag} is not in the walk cache: nothing to test")
        return 1
    race = R.race_id.values
    cv = x.c_v.values[R["index"].values].astype(float)
    p = race_norm(np.where(np.isfinite(cv) & (cv > 0), cv, np.nan), race)
    dates = R.date.values.astype("datetime64[ns]")
    ok_r = (np.isfinite(p) & use & (q > 0))
    ok = pd.Series(ok_r).groupby(race).transform("all").values & (dates >= np.datetime64(R64.SPLIT))
    XRo = XR[ok].reset_index(drop=True) if XR is not None else None
    R, q, p, tab, race = R[ok].reset_index(drop=True), q[ok], p[ok], np.asarray(tab)[ok], race[ok]
    won = R.won.values.astype(float)
    n_races = int(pd.Series(race).nunique())
    # each runner's part, q log(q / p) - q + p: never negative, and over a race the -q + p terms cancel (both sum to
    # one), so the parts add up to the race's distance exactly
    lq = np.log(np.clip(q, 1e-12, None))
    ct = q * (lq - np.log(np.clip(tab, 1e-12, None))) - q + tab
    cp = q * (lq - np.log(np.clip(p, 1e-12, None))) - q + p
    kt = pd.Series(ct).groupby(race).sum()
    kp = pd.Series(cp).groupby(race).sum()
    print(f"Races from {R64.SPLIT} with BSP on every runner that ran and the model's price on every one: {n_races:,} "
          f"({len(R):,} runners). Over all of them TAB's first book is {1000 * kt.mean():.2f} from BSP and the model "
          f"{1000 * kp.mean():.2f} ({1 - kp.sum() / kt.sum():+.1%} closed); over the races with no late scratching only "
          f"(the headline figure), see the first table. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")

    print("## 1. Race groups\n")
    nl = R.n_later.fillna(0).values if "n_later" in R else np.zeros(len(R))
    table("Dogs scratched after TAB opened", np.where(nl >= 2, "2 or more", np.where(nl == 1, "1", "0")), race, kt, kp,
          order=["0", "1", "2 or more"])
    field = pd.Series(np.ones(len(R))).groupby(race).transform("sum").values
    table("Runners that ran", np.where(field <= 5, "5 or fewer", field.astype(int).astype(str)), race, kt, kp,
          order=["5 or fewer", "6", "7", "8"])
    st = None
    for c in ("start_time", "start", "race_start"):
        if c in R:
            st = pd.to_datetime(R[c], errors="coerce")
            if not pd.api.types.is_datetime64_any_dtype(st):     # mixed offsets: read as instants, then Melbourne
                st = pd.to_datetime(R[c], errors="coerce", utc=True)
            break
    if st is not None and st.notna().mean() > 0.5:
        # Topaz's start time carries no zone and is the track's local clock (Test 123 read it as UTC, wrongly)
        hr = (st.dt.tz_convert(MEL) if st.dt.tz is not None else st).dt.hour.values.astype(float)
        table("Hour of the jump, the track's local time (TAB opened about 7:25am Melbourne)",
              band(hr, [0, 12, 15, 18, 21, 25], ["before noon", "noon to 3pm", "3pm to 6pm", "6pm to 9pm", "9pm on"]),
              race, kt, kp, order=["before noon", "noon to 3pm", "3pm to 6pm", "6pm to 9pm", "9pm on"])
    else:
        print("No start time on the field: the hour of the jump is left out.\n")
    fav = pd.Series(q).groupby(race).transform("max").values
    table("BSP's favourite's chance", band(fav, [0, 0.3, 0.4, 0.5, 0.6, 1.01],
                                           ["under 30%", "30-40%", "40-50%", "50-60%", "60% or more"]), race, kt, kp,
          order=["under 30%", "30-40%", "40-50%", "50-60%", "60% or more"])
    halves = np.where(dates[ok] >= np.datetime64("2026-02-01"), "Feb 2026 on", "Feb 2025 to Jan 2026")
    table("Period", halves, race, kt, kp, order=["Feb 2025 to Jan 2026", "Feb 2026 on"])

    # Betfair's money on the race: the free files' pre-play and BSP volumes, joined by date and name as add_bsp is
    t = x.loc[R["index"].values, [c for c in ("date", "dog_name", "race_id", "dog") if c in x]].reset_index(drop=True)
    R12.EXTRA[:] = [R93.VOL, R93.BVOL]
    n0 = len(t)
    t, have = R12.add_betfair_extra(t)
    if len(t) == n0 and len(have) == 2:
        vol = (t[R93.VOL].fillna(0) + t[R93.BVOL].fillna(0)).values
        rv = pd.Series(vol).groupby(race).transform("sum").values
        has = rv > 0
        cuts = np.quantile(pd.Series(rv[has]).groupby(race[has]).first().values, [0.2, 0.4, 0.6, 0.8])
        lab = ["thinnest fifth", "second fifth", "middle fifth", "fourth fifth", "deepest fifth"]
        vb = np.where(has, band(rv, [0, *cuts, np.inf], lab), "no volume in the file")
        print(f"Betfair's money per race (pre-play and BSP), fifths cut at {', '.join(f'{c:,.0f}' for c in cuts)}.\n")
        table("Betfair's money on the race", vb, race, kt, kp, order=lab + ["no volume in the file"])
    else:
        print("Betfair's volumes could not be joined one to one: the money table is left out.\n")

    print("## 2. Runner groups\n")
    bsp_price = 1 / np.clip(q, 1e-9, None)
    runner_table("The runner's price at the corrected BSP",
                 band(bsp_price, [1, 2, 3, 5, 10, 20, np.inf], ["$1-$2", "$2-$3", "$3-$5", "$5-$10", "$10-$20", "$20+"]),
                 ct, cp, n_races, ["$1-$2", "$2-$3", "$3-$5", "$5-$10", "$10-$20", "$20+"])
    ratio = p / np.clip(q, 1e-12, None)          # over 1: BSP's price is longer than ours
    rl = ["BSP under 0.6x our price", "0.6x-0.8x", "0.8x-1.25x", "1.25x-1.67x", "BSP over 1.67x our price"]
    rb = band(ratio, [0, 0.6, 0.8, 1.25, 1.67, np.inf], rl)
    runner_table("BSP's price against ours", rb, ct, cp, n_races, rl)

    print("## 3. Does the late money know something? Winners against our count and BSP's, Feb 2025 on\n")
    print("| BSP's price against ours | runners | winners | our count | BSP's count | A/E against ours | A/E against "
          "BSP |\n|---|---|---|---|---|---|---|")
    for k in rl:
        m = rb == k
        if m.sum() < 200:
            continue
        w, e_p, e_q = won[m].sum(), p[m].sum(), q[m].sum()
        print(f"| {k} | {int(m.sum()):,} | {int(w):,} | {e_p:,.0f} | {e_q:,.0f} | {w / e_p:.3f} | {w / e_q:.3f} |")
    print("\nThe same, only dogs we rate under $10 (where the bets are):\n")
    print("| BSP's price against ours | runners | winners | our count | BSP's count | A/E against ours | A/E against "
          "BSP |\n|---|---|---|---|---|---|---|")
    short = p > 0.1
    for k in rl:
        m = (rb == k) & short
        if m.sum() < 200:
            continue
        w, e_p, e_q = won[m].sum(), p[m].sum(), q[m].sum()
        print(f"| {k} | {int(m.sum()):,} | {int(w):,} | {e_p:,.0f} | {e_q:,.0f} | {w / e_p:.3f} | {w / e_q:.3f} |")
    weight_section(R, race, won, p, q, np.asarray(tab, dtype=float))
    last_start_section(R, race, won, p, q, np.asarray(tab, dtype=float))
    steam_section(R, XRo, R79.live_inputs(inputs)[0] if inputs is not None else [], race, won, p, q,
                  np.asarray(tab, dtype=float))
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


def weight_section(R: pd.DataFrame, race: np.ndarray, won: np.ndarray, p: np.ndarray, q: np.ndarray,
                   tab: np.ndarray) -> None:
    """Section 4 (Test 124, founder: "is form data relying on a strong hunch like it's going to less today"): the dog's
    weight on the day (Topaz fills it at kennelling, after TAB opens) against the move from TAB's first price to BSP,
    and the winners against each price."""
    print("\n## 4. The dog's weight on the day against the late money, Feb 2025 on\n")
    wcol = next((c for c in ("weight_change_day", "weight_change") if c in R), None)
    if wcol is None or "p_bsp" not in R:
        print("No race-day weight change or BSP on the field: left out.\n")
        return
    wc = pd.to_numeric(R[wcol], errors="coerce").values.astype(float)
    qb = race_norm(pd.to_numeric(R.p_bsp, errors="coerce").values.astype(float), race)   # BSP as it was
    wl = ["down 1kg or more", "down 0.5 to 0.9kg", "within 0.4kg", "up 0.5 to 0.9kg", "up 1kg or more"]
    wb = band(wc, [-np.inf, -0.95, -0.45, 0.45, 0.95, np.inf], wl)
    wb = np.where(np.isnan(wc), "no earlier weight", wb)
    ok = np.isfinite(qb) & (qb > 0) & np.isfinite(tab) & (tab > 0)
    move = np.log(np.where(ok, qb, 1.0) / np.where(ok, tab, 1.0))
    for title, sub in (("All runners", np.ones(len(R), bool)), ("Dogs we rate under $10 (where the bets are)", p > 0.1)):
        print(f"### {title}\n\n| change since the dog's last weighed start | runners | share | BSP's chance against TAB's "
              "first (geometric mean) | backed in 25%+ | eased 25%+ | winners | A/E against TAB's first | against ours "
              "| against BSP | against the corrected BSP |\n|---|---|---|---|---|---|---|---|---|---|---|")
        n_all = int((sub & ok).sum())
        for k in wl + ["no earlier weight"]:
            m = sub & ok & (wb == k)
            if m.sum() < 200:
                continue
            w = won[m].sum()
            print(f"| {k} | {int(m.sum()):,} | {m.sum() / n_all:.1%} | {np.exp(move[m].mean()) - 1:+.1%} | "
                  f"{(move[m] > np.log(1.25)).mean():.0%} | {(move[m] < -np.log(1.25)).mean():.0%} | {int(w):,} | "
                  f"{w / tab[m].sum():.3f} | {w / p[m].sum():.3f} | {w / qb[m].sum():.3f} | {w / q[m].sum():.3f} |")
        print()



def last_start_section(R: pd.DataFrame, race: np.ndarray, won: np.ndarray, p: np.ndarray, q: np.ndarray,
                       tab: np.ndarray) -> None:
    """Section 5 (founder, 21 Dec 2026: "maybe if it's heavy and runs a bad race it's more likely to be good next
    start?"): runners by their LAST start's weight change and whether that run was poor for its price, both known the
    night before, against TAB's first price, ours, BSP and the corrected BSP at this start."""
    print("\n## 5. Heavy at the last start and ran poorly: how they go next time, Feb 2025 on\n")
    h = HIST.get("df")
    if h is None or "finish" not in h or "p_sp" not in h or "p_bsp" not in R:
        print("No run history (round 50's base) or BSP on the field: left out.\n")
        return
    wcc = "weight_change_day" if "weight_change_day" in h else "weight_change"
    h = h.assign(dog=h.dog.astype(str), race_id=h.race_id.astype("int64"))
    h = h.sort_values(["dog", "date", "race_id"], kind="mergesort")
    g = h.groupby("dog", sort=False)
    sp_rank = h.groupby("race_id").p_sp.rank(ascending=False, method="min")
    h["prev_wc"] = g[wcc].shift()
    h["prev_fin"] = g.finish.shift()
    h["prev_p"] = g.p_sp.shift()
    h["prev_rank"] = sp_rank.groupby(h.dog.values).shift()
    h["prev_date"] = g.date.shift()
    k = pd.DataFrame({"race_id": R.race_id.values.astype("int64"), "dog": R.dog.astype(str).values})
    m = k.merge(h.drop_duplicates(["race_id", "dog"])[["race_id", "dog", "prev_wc", "prev_fin", "prev_p", "prev_rank",
                                                        "prev_date", wcc]],
                on=["race_id", "dog"], how="left")
    if len(m) != len(R):
        print("The history did not join one to one: left out.\n")
        return
    pwc, fin, pp = m.prev_wc.values.astype(float), m.prev_fin.values.astype(float), m.prev_p.values.astype(float)
    prk = m.prev_rank.values.astype(float)
    today_wc = pd.to_numeric(m[wcc], errors="coerce").values.astype(float)
    recent = (pd.to_datetime(R.date).values - pd.to_datetime(m.prev_date).values) <= np.timedelta64(42, "D")
    qb = race_norm(pd.to_numeric(R.p_bsp, errors="coerce").values.astype(float), race)
    ok = np.isfinite(qb) & (qb > 0) & np.isfinite(tab) & (tab > 0) & np.isfinite(fin) & np.isfinite(pp) & recent
    poor = (fin >= 4) & (pp >= 0.2)                     # a top chance (about $5 or shorter at GRV's SP) beaten out of the placings
    well = fin <= prk                                   # finished at or better than its SP rank
    run = np.where(poor, "ran poorly for its price", np.where(well, "ran to its price or better", "in between"))
    wl = ["down 0.5kg or more", "within 0.4kg", "up 0.5 to 0.9kg", "up 1kg or more"]
    wb = band(pwc, [-np.inf, -0.45, 0.45, 0.95, np.inf], wl)
    wb = np.where(np.isnan(pwc), "no weight change", wb)
    print(f"Runners whose last start was within 42 days and is in the history: {int(ok.sum()):,}. A poor run is a dog "
          "GRV's SP made a 20%+ chance (about $5 or shorter) finishing 4th or worse; ran to its price is finishing at or "
          "above its SP rank. Today's weight is not known at TAB's open; its change is shown only to see whether the "
          "heavy dogs come back lighter.\n")
    for title, sub in (("All runners", np.ones(len(R), bool)), ("Dogs we rate under $10 (where the bets are)", p > 0.1)):
        print(f"### {title}\n\n| last start: weight change | last start: the run | runners | winners | A/E against TAB's "
              "first | against ours | against BSP | against the corrected BSP | today's weight change (mean) |\n"
              "|---|---|---|---|---|---|---|---|---|")
        for wk in wl + ["no weight change"]:
            for rk in ("ran poorly for its price", "in between", "ran to its price or better"):
                mm = sub & ok & (wb == wk) & (run == rk)
                if mm.sum() < 150:
                    continue
                w = won[mm].sum()
                tw = today_wc[mm]
                print(f"| {wk} | {rk} | {int(mm.sum()):,} | {int(w):,} | {w / tab[mm].sum():.3f} | {w / p[mm].sum():.3f} | "
                      f"{w / qb[mm].sum():.3f} | {w / q[mm].sum():.3f} | "
                      f"{np.nanmean(tw) if np.isfinite(tw).any() else float('nan'):+.2f}kg |")
        print()


def auc(y: np.ndarray, s: np.ndarray) -> float:
    """Area under the ROC curve by ranks (ties averaged)."""
    r = pd.Series(s).rank().values
    n1 = int(y.sum())
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / max(n1 * n0, 1))


def steam_section(R: pd.DataFrame, XR, keep: list, race: np.ndarray, won: np.ndarray, p: np.ndarray, q: np.ndarray,
                  tab: np.ndarray) -> None:
    """Section 6 (founder, 21 Dec 2026: "The steamers, what do they weigh more than us"): who steams (BSP under 0.6x
    our price), and whether what we know at TAB's open can see it coming: a steam model fitted on Feb 2025 to Jan 2026
    from the open model's own morning inputs, scored on Feb 2026 on, its inputs by share of gain, and the winners
    against TAB's first, ours and BSP by its predicted chance of a steam."""
    print("\n## 6. The steamers: who they are, and can we see them coming\n")
    ratio = p / np.clip(q, 1e-12, None)
    steam = ratio < 0.6
    drift = ratio > 1.67
    qb = race_norm(pd.to_numeric(R.p_bsp, errors="coerce").values.astype(float), race) if "p_bsp" in R else q

    def col(name):
        return pd.to_numeric(R[name], errors="coerce").values.astype(float) if name in R else np.full(len(R), np.nan)

    runs, days, age = col("runs"), col("days_since"), col("age_days") / 365.25
    tr_runs, tr_rate, tip, box = col("trainer_runs"), col("trainer_rate"), col("tip_rank"), col("box")
    ours_price = 1 / np.clip(p, 1e-9, None)
    groups = [
        ("Our price", band(ours_price, [1, 3, 5, 10, 20, np.inf], ["$1-$3", "$3-$5", "$5-$10", "$10-$20", "$20+"])),
        ("Career starts before this one", np.where(np.isnan(runs), "unknown", band(runs, [0, 1, 4, 11, 31, np.inf],
                                                                                   ["debut", "1-3", "4-10", "11-30", "31+"]))),
        ("Days since its last start", np.where(np.isnan(days), "first start", band(days, [0, 15, 29, 61, np.inf],
                                                                                 ["14 or fewer", "15-28", "29-60", "61+ (back from a break)"]))),
        ("Age", band(age, [0, 2, 3, 4, np.inf], ["under 2", "2", "3", "4+"])),
        ("Trainer's earlier runs (stable size)", np.where(np.isnan(tr_runs), "unknown",
                                                          band(tr_runs, [0, 200, 1000, 3000, np.inf],
                                                               ["under 200", "200-999", "1,000-2,999", "3,000+"]))),
        ("Trainer's win rate", np.where(np.isnan(tr_rate), "under 20 runs",
                                        band(tr_rate, [0, 0.1, 0.15, 0.2, 1.01], ["under 10%", "10-15%", "15-20%", "20%+"]))),
        ("GRV's tip", np.where(np.isnan(tip), "no tips record", np.where(tip == 1, "first tip", np.where(
            (tip >= 2) & (tip <= 4), "second to fourth tip", "not tipped")))),
        ("Box", pd.Series(box).map(lambda v: "unknown" if np.isnan(v) else str(int(v))).values),
    ]
    orders = {"Our price": ["$1-$3", "$3-$5", "$5-$10", "$10-$20", "$20+"],
              "Career starts before this one": ["debut", "1-3", "4-10", "11-30", "31+", "unknown"],
              "Days since its last start": ["14 or fewer", "15-28", "29-60", "61+ (back from a break)", "first start"],
              "Age": ["under 2", "2", "3", "4+"],
              "Trainer's earlier runs (stable size)": ["under 200", "200-999", "1,000-2,999", "3,000+", "unknown"],
              "Trainer's win rate": ["under 10%", "10-15%", "15-20%", "20%+", "under 20 runs"],
              "GRV's tip": ["first tip", "second to fourth tip", "not tipped", "no tips record"],
              "Box": [str(i) for i in range(1, 11)] + ["unknown"]}
    base = steam.mean()
    print(f"Steamers: {int(steam.sum()):,} of {len(R):,} runners ({base:.1%}); big drifters (BSP over 1.67x ours) "
          f"{drift.mean():.1%}. A group's steam rate against {base:.1%} says where the late money knows more than we "
          "do; its steamers' A/E against ours says how much more.\n")
    for title, key in groups:
        print(f"### {title}\n\n| group | runners | steam rate | drift rate | steamers' winners | steamers' A/E against "
              "ours | against BSP | everyone's A/E against ours |\n|---|---|---|---|---|---|---|---|")
        for k in orders[title]:
            m = key == k
            if m.sum() < 300:
                continue
            ms = m & steam
            w = won[ms].sum()
            print(f"| {k} | {int(m.sum()):,} | {steam[m].mean():.1%} | {drift[m].mean():.1%} | {int(w):,} | "
                  f"{w / max(p[ms].sum(), 1e-9):.2f} | {w / max(qb[ms].sum(), 1e-9):.2f} | "
                  f"{won[m].sum() / p[m].sum():.3f} |")
        print()
    if XR is None or not keep:
        print("No morning inputs on the field: the steam model is left out.\n")
        return
    import lightgbm as lgb
    X = XR[[c for c in keep if c in XR]].copy()
    dates = pd.to_datetime(R.date).values
    tr = dates < np.datetime64("2026-02-01")
    te = ~tr
    if tr.sum() < 5000 or te.sum() < 5000:
        print("Too few runners either side of Feb 2026 for the steam model.\n")
        return
    params = dict(objective="binary", learning_rate=0.05, num_leaves=31, min_data_in_leaf=200, feature_fraction=0.8,
                  bagging_fraction=0.8, bagging_freq=1, verbose=-1, seed=7)
    y = steam.astype(float)
    price_only = [c for c in ("lp_ours", "lp_tab", "gap") if c in X]
    out = {}
    for name, cols in (("price only (ours, TAB's first, the gap)", price_only), ("every morning input", list(X.columns))):
        bst = lgb.train(params, lgb.Dataset(X.loc[tr, cols], y[tr]), num_boost_round=400)
        s_te = bst.predict(X.loc[te, cols])
        out[name] = (bst, s_te)
        print(f"- steam model on {name}: AUC {auc(steam[te].astype(int), s_te):.3f} on Feb 2026 on "
              f"({int(te.sum()):,} runners, {steam[te].mean():.1%} steamed)")
    bst, s_te = out["every morning input"]
    gain = pd.Series(bst.feature_importance("gain"), index=bst.feature_name())
    gain = gain / gain.sum()
    print("\nIts inputs by share of gain: " + ", ".join(f"{k} {v:.1%}" for k, v in gain.sort_values(ascending=False)
                                                       .head(20).items()) + "\n")
    cuts = np.quantile(s_te, [0.5, 0.8, 0.9, 0.95])
    lab = ["bottom half", "50-80%", "80-90%", "90-95%", "top 5%"]
    sb = band(s_te, [-np.inf, *cuts, np.inf], lab)
    pt, qt, tt, wt, st = p[te], qb[te], tab[te], won[te], steam[te]
    print("Feb 2026 on, by the steam model's chance (every morning input), the runners' winners against each price:\n")
    print("| predicted steam | runners | steamed | winners | A/E against TAB's first | against ours | against BSP |\n"
          "|---|---|---|---|---|---|---|")
    for k in lab:
        m = sb == k
        if m.sum() < 200:
            continue
        w = wt[m].sum()
        print(f"| {k} | {int(m.sum()):,} | {st[m].mean():.1%} | {int(w):,} | {w / tt[m].sum():.3f} | "
              f"{w / pt[m].sum():.3f} | {w / qt[m].sum():.3f} |")
    print()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "round 96"))
