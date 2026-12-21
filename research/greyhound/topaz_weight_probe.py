"""Is a dog's weight known before TAB opens? (21 Dec 2026, founder: the late money, "like it's going to [run] less today",
then "Yes" to testing the dog's weight on the day)

The open model's inputs include `weight` and `weight_change` (topaz_v1.NUM). In the walks they are the bulk feed's
weightInKg, the weight taken at kennelling about an hour before the race. If tomorrow's card, priced the night before,
does not carry that weight, the backtest leans on a number live bets never see. This reads tomorrow's runners exactly
as the nightly price run does (fetch_day) and counts:

  - how many carry a weightInKg at all, the night before;
  - of those, how many equal the dog's weight at its last start in the pulled history (a carried-over figure) and how
    many differ (a new weight, which would have to come from somewhere before the race).

    PROBE_DAY=YYYY-MM-DD (default tomorrow, Melbourne)  PRICE_STATE=VIC|SA|WA|TAS
    python research/greyhound/topaz_weight_probe.py DIR LABEL

Counts only: no dog, race or weight is printed.
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import topaz_price_upcoming as P  # noqa: E402
from greyhound.topaz import TopazClient  # noqa: E402


def main(d, label):
    day = os.environ.get("PROBE_DAY", "").strip() or (pd.Timestamp.now(tz="Australia/Melbourne")
                                                      + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    st = P.price_state()
    print(f"# {label}: is the weight known the night before? ({st}, {day})\n")
    client = TopazClient(max_per_minute=60)
    rows, races, names = P.fetch_day(client, day)
    print(f"{len(races)} races, {len(rows)} runners (scratchings and reserves out). Run fields seen: "
          f"{', '.join(k for k in names['run'] if 'eight' in k.lower()) or 'no weight field'}\n")
    if not rows:
        return 0
    w = pd.to_numeric(pd.Series([r.get("weightInKg") for r in rows]), errors="coerce")
    dogs = pd.Series([str(r.get("dogId")) for r in rows])
    print(f"weightInKg filled on {int(w.notna().sum())} of {len(rows)} runners ({w.notna().mean():.0%}); "
          f"zero or below on {int((w <= 0).sum())}\n")
    from greyhound.ratings import load_topaz
    try:
        hist = load_topaz(d)
    except FileNotFoundError:
        print("No pulled history: the carried-over check is skipped")
        return 0
    hist = hist[pd.to_numeric(hist.get("weight"), errors="coerce").notna()].copy()
    hist["date"] = pd.to_datetime(hist.date, errors="coerce")
    hist = hist[hist.date < pd.Timestamp(day)]
    last = hist.sort_values("date").groupby(hist.dog.astype(str)).weight.last()
    prev = pd.to_numeric(dogs.map(last), errors="coerce")
    both = w.notna() & prev.notna() & (w > 0)
    same = both & (np.abs(w - prev) < 0.05)
    print(f"Of the {int(both.sum())} runners with a weight tonight and an earlier start in the history: "
          f"{int(same.sum())} equal the last start's weight ({same.sum() / max(both.sum(), 1):.0%}), "
          f"{int((both & ~same).sum())} differ; median absolute difference "
          f"{float(np.abs(w - prev)[both].median()) if both.any() else float('nan'):.2f} kg")
    in_hist = dogs.isin(last.index)
    print(f"Runners whose dog has no earlier weighed start in the history: {int((~in_hist).sum())}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "weight probe"))
