"""Rebuild ours, walked forward, after GitHub dropped the saved walks (12 Dec 2026).

GitHub evicts an Actions cache nobody has read for seven days. The walk cache was last read on 19 November, so the two
saved walks every later round names (ours without Isolynx, 47fecb2b5fac8c3c, and ours with Isolynx and the checks,
3175ebcbfe9eb070) are gone, and with them Test 98's fit (the open model, corr_r79). Tests 105 on (the founder, 12 Dec:
"I feel like we miss those dogs that stay wide or hammer rails") need Test 98's fit on two years of races, so the walks
are rebuilt first, exactly as they were made:

  - isolynx=no: round 50's base without ISOLYNX_DIR, which is round 40's base (the walk 47fecb2b5fac8c3c was)
  - isolynx=yes: round 50's base with the Isolynx ratings and the four check inputs (as round 50's walk 3175ebcbfe9eb070)

Both refit every six months from November 2022, with the settings in the env input (as Test 102's run: WALK_GRV_RATING,
WALK_RELIABLE, WALK_LEAD, WALK_SP_WEIGHT=0.5, WALK_TRACK, WALK_REFIT_EVERY=6, WALK_TO=2026-11-13). Each is saved in the
walk cache under its signature, printed at the end, so later rounds name it in WALK_CACHE_USE and WALK_ISO_USE. A late
correction to one day of the data changes the signature, so the new names may differ from the old ones.

    python research/greyhound/topaz_walks_rebuild.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
import os
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_round50 as R50       # noqa: E402
import topaz_walk as W            # noqa: E402


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    os.environ.pop("WALK_CACHE_USE", None)          # walked from scratch and saved under its signature
    t0 = time.monotonic()
    iso = os.path.isdir(os.environ.get("ISOLYNX_DIR", ""))
    which = "ours with Isolynx and the checks" if iso else "ours without Isolynx"
    print(f"# {label}: the walk rebuilt, {which}\n")
    if not os.environ.get("WALK_CACHE_DIR", ""):
        print("No WALK_CACHE_DIR: the walk would not be saved, so nothing is run")
        return 1
    df, num, rel, note = R50.base(d)
    print(note)
    print(f"\nRunners: {len(df):,}; inputs: {len(num)}; {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    df, log = W.walk_cached(df, num, rel, pd.Period(R50.FIRST, "M"), t0, 6)
    for m, s in log:
        if "priced by" not in s:
            print(f"- {m}: {s}")
    saved = [s for m, s in log if m == "cache"]
    print(f"\n{which}: " + ("; ".join(saved) if saved else "NOT saved (the time guard stopped it)"))
    print(f"Priced: {int(df.p_a.notna().sum()):,} runners. {(time.monotonic() - t0) / 60:.0f} minutes")
    return 0 if saved else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz walks rebuilt"))
