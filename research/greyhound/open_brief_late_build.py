"""The three bookmakers' prices at 2 hours, 1 hour, 30 and 10 minutes before each race (22 Dec 2026), for
open_brief_late.py: the harness side's Test 24 on greyhounds.

For every runner in the open brief's table and each moment before the SCHEDULED start: what TAB, Sportsbet and Ladbrokes
showed then, at their own first price, and one minute later (the price a bet could have been struck at); TAB's an hour
earlier and how often it had moved; and for dogs still in the market then and scratched afterwards, their share of TAB's
book and the deduction they take off a bet struck then (round 32's table at the price they were scratched at).

    ROUND... as open_brief_build.py, with WALK_CACHE_USE / WALK_ISO_USE = the walk its table was built on
    python research/greyhound/open_brief_late_build.py DIR LABEL

Rows before open_brief.HOLDOUT go to OUT/late_search, the rest to OUT/late_vault. Counts only.
"""
import gzip
import json
import os
import sys
import time
from bisect import bisect_right
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import open_brief as OB           # noqa: E402

OUT = Path(os.environ.get("OPEN_BRIEF_DIR", "greyhound/cache/open_brief"))
MOMENTS = (120, 60, 30, 10)
BOOKS = {"tb": "Tab", "sb": "Sportsbet", "lb": "Ladbrokes"}


def series(ru: dict, book: str, ts) -> tuple:
    x = sorted((ts(t), float(p)) for p, t in (((ru.get("books") or {}).get(book) or {}).get("flucs") or [])
               if p and float(p) > 1 and not np.isnan(ts(t)))
    return [a for a, _ in x], [b for _, b in x]


def at(s: tuple, t: float) -> float:
    """The price standing at t: the last change at or before it; nan before the first."""
    i = bisect_right(s[0], t)
    return s[1][i - 1] if i else np.nan


def race_rows(r: dict, ts, table_cents, max_cents, moments=MOMENTS) -> list:
    """One row a runner that was not scratched and a moment."""
    st = ts(r.get("start"))
    if np.isnan(st):
        return []
    ru = r.get("runners") or []
    S = [{k: series(x, b, ts) for k, b in BOOKS.items()} for x in ru]
    gone = [ts(x.get("scratched")) if x.get("scratched") else np.inf for x in ru]
    out = []
    for m in moments:
        t = st - 60 * m
        cents, share_late, n_late = 0, 0.0, 0
        for s, w in zip(S, gone):
            if np.isfinite(w) and w > t and not np.isnan(at(s["tb"], t)):       # in the market then, scratched after
                p = at(s["tb"], w)
                cents += table_cents(p if not np.isnan(p) else at(s["tb"], t))
                share_late += 1 / at(s["tb"], t)
                n_late += 1
        for x, s, w in zip(ru, S, gone):
            if np.isfinite(w):
                continue
            y = {"bw_race": r.get("id"), "dog_raw": x.get("name"), "m": m, "late": share_late, "late_n": n_late,
                 "late_ded": min(max_cents, cents) / 100, "tb_h": at(s["tb"], t - 3600),
                 "tb_n": sum(a <= t for a in s["tb"][0])}
            for k in BOOKS:
                y[k] = at(s[k], t)
                y[k + "0"] = s[k][1][0] if s[k][0] and s[k][0][0] <= t else np.nan
                y[k + "1"] = at(s[k], min(t + 60, st))
            out.append(y)
    return out


def main(d, label):
    import gbm_v0
    import topaz_round32 as R32
    import topaz_round62 as R62
    t0 = time.monotonic()
    print(f"# {label}: the prices before each race\n")
    x, R, XR, num = R62.field(d, t0)
    del x, XR
    print(f"\n{len(R):,} runners in {R.race_id.nunique():,} races. {(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    rows = []
    for f in sorted(Path(os.environ["BETWATCH_DIR"]).glob("betwatch_VIC_G_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh).get("races", []):
                rows.extend(race_rows(r, R32.ts, R32.table_cents, R32.MAX_CENTS))
    s = pd.DataFrame(rows)
    s["_dn"] = gbm_v0.norm_name(s.pop("dog_raw"))
    s = s.drop_duplicates(["bw_race", "_dn", "m"], keep=False)
    k = R[["race_id", "dog", "date", "bw_race", "_dn"]].copy()
    k["dog"] = k.dog.astype(str)
    out = k.merge(s, on=["bw_race", "_dn"], how="inner").drop(columns=["bw_race", "_dn"])
    f32 = [c for c in out if c not in ("race_id", "dog", "date", "m")]
    out[f32] = out[f32].astype("float32")
    late = (out.date >= np.datetime64(OB.HOLDOUT)).values
    for where, m in (("late_search", ~late), ("late_vault", late)):
        p = OUT / where
        p.mkdir(parents=True, exist_ok=True)
        out[m].reset_index(drop=True).to_pickle(p / "late.pkl.gz", compression={"method": "gzip", "compresslevel": 3})
        print(f"- {where}: {int(m.sum()):,} rows, {out[m].race_id.nunique():,} races")
    q = out[~late]
    print("\n| minutes before | runners | TAB priced | Sportsbet priced | Ladbrokes priced | races with a dog scratched after |\n"
          "|---|---|---|---|---|---|")
    for m in MOMENTS:
        z = q[q.m == m]
        print(f"| {m} | {len(z):,} | {z.tb.notna().mean():.0%} | {z.sb.notna().mean():.0%} | {z.lb.notna().mean():.0%} | "
              f"{(z.groupby('race_id').late_n.first() > 0).mean():.0%} |")
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "open brief late build"))
