"""Does a state's pull carry in-running positions? (21 Dec 2026, founder on Tasmania: "Surely they do")

The weekly train's lead model needs who led at the first point: topaz_round14.lead_label reads GRV's `pir` text.
Tasmania's walk made 0 lead fits, so either `pir` is empty there or it is in a shape the parser misses. By year:
the share of runs with `pir`, with `split_pos` (the first-split position) and with a first-split time, and the share
of races with exactly one leader read each way. Counts and rates only; the few most common `pir` SHAPES (digits
replaced by 9) are printed, never a value.

    python research/greyhound/topaz_pir_probe.py DIR LABEL
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def filled(s):
    if s.dtype == object:
        return s.fillna("").astype(str).str.strip().ne("")
    return s.notna()


def one_leader(first, race):
    led = (first == 1).astype(float).where(first.notna())
    n = led.groupby(race).transform("sum")
    known = led.notna().groupby(race).transform("all")
    return ((n == 1) & known).groupby(race).first()


def main(d, label):
    from greyhound.ratings import load_topaz
    import topaz_v2 as V2
    runs = load_topaz(d)
    runs["date"] = pd.to_datetime(runs.date, errors="coerce")
    if "is_trial" in runs:
        runs = runs[~runs.is_trial.fillna(False).astype(bool)]
    print(f"# {label}\n\nRuns {len(runs):,} in {runs.race_id.nunique():,} races (trials out). Columns about running "
          "or splits: " + ", ".join(c for c in runs.columns if any(k in c.lower() for k in ("pir", "split", "run", "pos", "lead", "sect"))) + "\n")
    pir = runs.get("pir", pd.Series(np.nan, index=runs.index))
    sp = pd.to_numeric(runs.get("split_pos", pd.Series(np.nan, index=runs.index)), errors="coerce")
    st = runs.get("split", pd.Series(np.nan, index=runs.index))
    first, _ = V2.pir_positions(pir)
    shapes = pir.fillna("").astype(str).str.strip().str.replace(r"\d", "9", regex=True).str.replace(r"[A-Za-z]", "a", regex=True)
    print("Most common pir shapes (digits as 9, letters as a): " + ", ".join(f"'{s}' {n:,}" for s, n in shapes.value_counts().head(8).items()) + "\n")
    print("| year | races | runs with pir | pir read as a position | runs with split_pos | runs with a split time | "
          "one-leader races by pir | by split_pos |\n|---|---|---|---|---|---|---|---|")
    yr = runs.date.dt.year
    for y in sorted(yr.dropna().unique()):
        m = (yr == y).values
        r = runs.race_id[m]
        print(f"| {int(y)} | {r.nunique():,} | {filled(pir[m]).mean():.0%} | {first[m].notna().mean():.0%} | "
              f"{sp[m].notna().mean():.0%} | {filled(st[m]).mean():.0%} | {one_leader(first[m], r.values).sum():,} | "
              f"{one_leader(sp[m], r.values).sum():,} |")
    # what a one-number pir is: agreement with the finish and with the first-split position, on runs carrying both
    one = pir.fillna("").astype(str).str.strip().str.fullmatch(r"\d")
    fin = pd.to_numeric(runs.get("finish", pd.Series(np.nan, index=runs.index)), errors="coerce")
    a, b = one & fin.notna(), one & sp.notna()
    print(f"\nOne-number pir on {one.mean():.0%} of runs: equals the finish on {(first[a] == fin[a]).mean():.0%} of "
          f"{a.sum():,}, equals the first-split position on {(first[b] == sp[b]).mean():.0%} of {b.sum():,}")
    k = (first == 1).groupby(runs.race_id).sum()
    print("Races by how many runners carry pir 1: " + ", ".join(f"{int(n)}: {c:,}" for n, c in k.value_counts().sort_index().head(6).items()))
    fullp = filled(pir).groupby(runs.race_id).all()
    print(f"Races where every runner carries a pir: {fullp.mean():.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "pir probe"))
