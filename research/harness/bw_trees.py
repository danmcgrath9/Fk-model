"""Builds the live paper model from 8 seeds once and stores it (Test 42, 31 Dec 2026), so the morning runs load it instead of building 2 of their own.

    HARNESS_KEY=name python research/harness/bw_trees.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Learns only from races before 2026, as the live model does. Build it again when the inputs change (bw_paper.stored refuses a file whose inputs or scores no
longer match). Writes trees/trees.json.gz, which fk-harness-betwatch.yml keeps in the Actions cache and never commits. Counts and scores only.
"""
import gzip, json, os, sys
from datetime import date, timedelta
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_paper
from bw_data import load_betwatch
from bw_ratings import ll
from hx_data import load as load_bf

OUT = "trees/trees.json.gz"


def main(bf, bw_dir, label):
    td, rq = os.environ.get("TAS_DIR", "tas-data"), os.environ.get("RQ_DIR", "rq-cache"); valid, weigh = [], bw_paper.stage2; os.environ.pop("TREES", None)
    bw_paper.SEEDS = 8; bw_paper.stage2 = lambda v, t, by=False: (valid.append(v.copy()), weigh(v, t, by))[1]
    bw = load_betwatch(bw_dir).drop_duplicates(["bw_race", "number"], keep="last"); m = bw_paper.Paper(bw, pd.Timestamp(bw.bw_date.max()).date() + timedelta(days=1), td, rq, load_bf(bf))
    bw_paper.rescore(m, bw_dir); va, F = valid[-1], m.X + bw_paper.CATS; os.makedirs("trees", exist_ok=True)
    with gzip.open(OUT, "wt", compresslevel=6) as fh:
        json.dump({"made": str(date.today()), "F": F, "w": {k: [float(a), float(b)] for k, (a, b) in m.w.items()}, "loss": float(ll(m.chances(va), va)), "models": [t.model_to_string(num_iteration=-1) for t in m.models]}, fh)
    was = m.chances(m.te); m.models, m.w = bw_paper.stored(OUT, F, va); off = np.abs(m.chances(m.te) - was).max()
    print(f"{OUT}: {os.path.getsize(OUT) / 1e6:.0f} MB, {len(m.models)} builds, weights {m.w}; read back, the largest change in any chance {off:.1e}")
    if off > 1e-9:
        os.remove(OUT); sys.exit("the stored trees do not price as the built ones do")


if __name__ == "__main__":
    main(*sys.argv[1:4])
