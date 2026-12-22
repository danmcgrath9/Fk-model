"""Round 97 (Test 126): does a smaller edge mean more profit? (22 Dec 2026, founder: "just want to see our edge if we
make it smaller does it mean more profit")

Test 90 answered it for Victoria's own model: betting every dog with any edge at all made 5,767 bets against 2,580 at
the 2-point margin and +390.4 corrected-BSP units against +388.8. This asks it of Test 121's four-state model, state by
state, on its saved fit: the same quarter of Kelly, capped, in units of 1.87% of the bank, fair price under $15, at
TAB's first price after its deduction, February 2025 on, at margins from any edge at all to 3 points; and what the bets
between one margin and the next make on their own, which is the question itself.

    ROUND97_FIT=r91_ALL4-ISO  WALK_CACHE_USE / WALK_ISO_USE = the walk the fit was saved on (WALK_ALSO its run)
    python research/greyhound/topaz_round97.py DIR LABEL

Counts, sums and rates only: no race, dog or price is printed.
"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_round58 as R58       # noqa: E402
import topaz_round63 as R63       # noqa: E402
import topaz_round67 as R67       # noqa: E402
import topaz_round68 as R68       # noqa: E402
import topaz_round73 as R73       # noqa: E402
import topaz_round91 as R91       # noqa: E402

MARGINS = (0.0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03)


def rows(t, tq, pm, paid, u, sel) -> list:
    """(margin, its bets' sums, the sums of the bets between it and the next margin up) over the runners in sel."""
    at = [R68.margin_bets(t, pm, mg) & (u > 0) & sel for mg in MARGINS]
    out = []
    for i, mg in enumerate(MARGINS):
        only = at[i] & ~at[i + 1] if i + 1 < len(MARGINS) else None
        out.append((mg, R68.staked(tq, at[i], paid, u), R68.staked(tq, only, paid, u) if only is not None else dict(n=0)))
    return out


def table(name, got, months) -> None:
    print(f"## {name}\n")
    print("| edge needed | bets | a month | units staked | corrected BSP per unit (SE) | corrected BSP units | realised "
          "units | the bets this adds over the next: bets | their corrected BSP per unit (SE) | their corrected BSP units | "
          "their realised units |\n|" + "---|" * 11)
    for mg, s, o in got:
        lab = "any" if mg == 0 else f"{mg * 100:g} points"
        if not s["n"]:
            print(f"| {lab} | 0 |" + " |" * 9)
            continue
        extra = (f"{o['n']:,} | {o['per']:+.1%} ({o['se']:.1%}) | {o['units']:+,.1f} | {o['real']:+,.1f}" if o["n"]
                 else " | | | ")
        print(f"| {lab} | {s['n']:,} | {s['n'] / months:.0f} | {s['staked']:,.0f} | {s['per']:+.1%} ({s['se']:.1%}) | "
              f"{s['units']:+,.1f} | {s['real']:+,.1f} | {extra} |")
    print(flush=True)


def main(d, label):
    os.environ.pop("WALK_LEAD_MODEL", None)
    t0 = time.monotonic()
    tag = os.environ.get("ROUND97_FIT", "r91_ALL4-ISO").strip()
    print(f"# {label}: round 97, a smaller edge (fit {tag})\n")
    x = R67.build(d, t0)[0]
    if not R67.read_saved(x, tag, "c_v"):
        print(f"corr_{tag} is not in the walk cache: nothing to test")
        return 1
    ran = x.is_ran.astype(bool).values
    t = x[ran].reset_index(drop=True)
    t["q_bsp"], _ = R58.corrected_bsp(t)
    tq = t.assign(p_bsp=t.q_bsp)
    paid = R68.paid_price(t)
    pm = R67.model_chance(t, "c_v")
    u = R73.raw_kelly(pm, paid) / R91.UNIT_SHARE
    since = R63.R36.in_period(t, R63.SINCE, None)
    names, where, _ = R91.pull_states(d)
    st = t.race_id.map(where).fillna("?").values if len(names) > 1 else np.full(len(t), names[0] if names else "?", dtype=object)
    months = R67.months_in(t, since)
    print(f"{int(np.isfinite(pm[since]).sum()):,} runners priced since February 2025. "
          f"{(time.monotonic() - t0) / 60:.0f} minutes in.\n")
    table("All states", rows(t, tq, pm, paid, u, since), months)
    for s in names if len(names) > 1 else []:
        table(s, rows(t, tq, pm, paid, u, since & (st == s)), months)
    print(f"{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz round 97"))
