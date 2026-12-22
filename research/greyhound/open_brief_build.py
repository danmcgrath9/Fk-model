"""The open brief, build: one table every try reads, and the locked races put where no try can read them (22 Dec 2026,
founder: "Sure" to locking September to December away and starting an open-brief run on Victoria).

Tests 1 to 125 each checked one idea we picked. The open brief turns that round: beat the open model on races it has
never seen, by any method. open_brief.py runs the tries; this builds what they read, once, because the build is the
slow part (ours walked, about 100 minutes, the field and its inputs, about 40) and a fit on the finished table is not.

  - the walk of ours with Isolynx and the weights as the live card has them (WALK_WEIGHT=lagged, Test 124): an open
    search would find the race-day weight, which nobody has when TAB opens
  - the field at TAB's first price, the inputs known on a live morning (round 79) and the label (BSP corrected, its
    factors fitted on May 2023 to January 2025), exactly round 91's
  - the open model walked over it with its own code (round 70), kept as p_open: the bar every try is read against
  - every run ours is built from, with its inputs and what happened in it, for methods that read a dog's runs in order

Rows before HOLDOUT go to OUT/search; rows from HOLDOUT on go to OUT/vault, saved under a cache key the search
workflow never restores. This prints the open model's score on the search months only: for the vault it prints counts.

    BSP_STATE=VIC WALK_WEIGHT=lagged ... python research/greyhound/open_brief_build.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import open_brief as OB           # noqa: E402

OUT = Path(os.environ.get("OPEN_BRIEF_DIR", "greyhound/cache/open_brief"))
META = ["race_id", "dog", "date", "won", "p_book", "price", "ded", "n_later"]
# what happened in a run: read by a method only for a dog's earlier runs (open_brief.earlier_runs)
HAPPENED = ["finish", "margin", "won", "time", "win_time", "split", "split_pos", "p_sp", "p_mkt", "p_bsp", "_early", "_late", "_led",
            "_gain", "time_rating", "split_rating", "led"]
CATS = ["track", "grade", "sex"]
SKIP = ("weight_day", "weight_change_day")         # race-day facts nobody has at TAB's open


def f32(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    return pd.DataFrame({c: pd.to_numeric(df[c], errors="coerce").astype("float32").values for c in cols}, index=df.index)


def runs_table(df: pd.DataFrame, num: list) -> pd.DataFrame:
    """Every run in ours, dated, with its inputs and what happened in it (names of the latter prefixed h_)."""
    out = pd.concat([df[["race_id", "date"]].reset_index(drop=True),
                     df[["dog"]].astype(str).reset_index(drop=True),
                     f32(df, [c for c in num if c in df and c not in SKIP]).reset_index(drop=True),
                     f32(df, [c for c in HAPPENED if c in df]).rename(columns=lambda c: "h_" + c).reset_index(drop=True),
                     df[[c for c in CATS if c in df]].astype(str).reset_index(drop=True)], axis=1)
    return out.loc[:, ~out.columns.duplicated()]


def split_save(name: str, df: pd.DataFrame) -> None:
    """The rows before HOLDOUT to search, the rest to the vault; counts to the log."""
    late = (df.date >= np.datetime64(OB.HOLDOUT)).values
    for where, m in (("search", ~late), ("vault", late)):
        d = OUT / where
        d.mkdir(parents=True, exist_ok=True)
        part = df[m].reset_index(drop=True)
        part.to_pickle(d / f"{name}.pkl.gz", compression={"method": "gzip", "compresslevel": 3})
        print(f"- {where}/{name}: {len(part):,} rows, {part.race_id.nunique():,} races, "
              f"{(d / f'{name}.pkl.gz').stat().st_size / 1e6:.0f}MB")


def race_table(d, t0: float) -> tuple:
    """The races at TAB's first price as a try reads them: (the table, its number inputs, its categories, what round 70's
    walk takes: (R with its offset, the inputs, BSP corrected, the races with one))."""
    import topaz_round67 as R67
    import topaz_round79 as R79
    x, R, XR, q, use, off_tab, tab, inputs = R67.build(d, t0)
    keep, drop = R79.live_inputs(inputs)
    keep = [c for c in dict.fromkeys(keep) if c not in SKIP and c != "s_later"]
    print(f"Runners that ran at TAB's first price: {len(R):,} in {R.race_id.nunique():,} races, inputs {len(keep)} "
          f"({len(drop)} left out as BSP-based). {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    cats = [c for c in CATS if c in keep]
    nums = [c for c in keep if c not in cats]
    t = pd.concat([R[META].reset_index(drop=True).assign(dog=R.dog.astype(str).values),
                   pd.DataFrame({"q": q, "full": np.asarray(use, bool), "tab": tab}),
                   f32(XR, nums).reset_index(drop=True).add_prefix("x_"),
                   XR[cats].astype(str).reset_index(drop=True).add_prefix("x_")], axis=1)
    return t, nums, cats, (R.assign(off=off_tab), XR[keep], q, use)


def main(d, label):
    import topaz_round50 as R50
    import topaz_round70 as R70
    import topaz_round91 as R91

    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    print(f"# {label}: the open brief's table\n")
    if os.environ.get("WALK_WEIGHT", "").strip().lower() != "lagged":
        print("WALK_WEIGHT is not lagged: a search would find the race-day weight. Nothing is built")
        return 1
    real, kept = R50.base, []

    def base(folder):                          # the runs table is saved from ours' own base, the first time it is built
        out = real(folder)
        if not kept:
            split_save("runs", runs_table(out[0], out[1]))
            kept.append(True)
        return out
    R50.base = base
    print("## 1. Ours, walked forward\n")
    name = R91.ours_walk(d, t0)
    if not name:
        return 1
    os.environ["WALK_CACHE_USE"] = os.environ["WALK_ISO_USE"] = name

    print("## 2. The field at TAB's first price\n")
    t, nums, cats, fitted = race_table(d, t0)
    print("## 3. The open model, walked (every two months)\n")
    p, log, share = R70.walk_faster(*fitted)
    print("; ".join(log[:-2]) + f"; and {min(2, len(log))} later refits\n")      # the last refits price the vault
    names, where, _ = R91.pull_states(d)                    # one state: its name; several: each race's own
    t["state"] = t.race_id.map(where).fillna("?").values if len(names) > 1 else (names or ["VIC"])[0]
    t["p_open"] = p
    print("## 4. Saved\n")
    split_save("races", t)
    meta = {"inputs": ["x_" + c for c in nums], "cats": ["x_" + c for c in cats], "holdout": OB.HOLDOUT,
            "walk": name, "to": f"{pd.to_datetime(t.date).max():%Y-%m-%d}"}
    for where in ("search", "vault"):
        (OUT / where / "meta.json").write_text(json.dumps(meta))
    s = OB.load(OUT / "search")
    print(f"\n## 5. The open model on the search months, {OB.SCORE_FROM} to {OB.HOLDOUT}\n")
    OB.report({"the open model": s.t.p_open.values.astype(float)}, s)
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "open brief build"))
