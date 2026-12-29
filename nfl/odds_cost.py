"""What a historical prop-line pull from The Odds API would cost, in credits. Buys nothing.

The per-call price and the plan sizes below are The Odds API's published figures as read on
29 Dec 2026 (their site is not reachable from the build box, so they were read through a web
search of the-odds-api.com pages and MUST be re-read on the site before paying):
  - historical event odds: 10 credits per region, per market, per game, per snapshot
  - player props on file from 3 May 2023, a snapshot every 5 minutes; NFL props for US and AU books
  - plans per month: 20K credits US$30, 100K US$59, 5M US$119, 15M US$249
The game counts come from the schedule on disk.

    python nfl/odds_cost.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nfl import load  # noqa: E402

CREDITS = 10                        # per region x market x game x snapshot
MARKETS = 4                         # passing yards, rushing yards, receiving yards, receptions
PLANS = ((20_000, 30), (100_000, 59), (5_000_000, 119), (15_000_000, 249))
FIRST_SEASON_WITH_PROPS = 2023


def plan_for(credits: int) -> str:
    for size, usd in PLANS:
        if credits <= size:
            return f"US${usd} ({size:,} credits)"
    return "more than the largest plan"


def main() -> int:
    g = load.games()
    g = g[(g.season >= FIRST_SEASON_WITH_PROPS) & g.played]
    n = len(g)
    print(f"Games played with props on file, {FIRST_SEASON_WITH_PROPS} to {int(g.season.max())} week "
          f"{int(g[g.season == g.season.max()].week.max())}: {n:,} "
          f"({', '.join(f'{int(s)}: {c}' for s, c in g.groupby('season').size().items())})")
    print("\n| Pull | Snapshots a game | Regions | Credits | Smallest plan that covers it in one month |\n|---|---|---|---|---|")
    for label, snaps, regions in (
        ("US books: after the final injury report, and the close", 2, 1),
        ("US books: open, after the final injury report, after inactives, close", 4, 1),
        ("US and AU books: after the final injury report, and the close", 2, 2),
        ("US and AU books: open, after the final injury report, after inactives, close", 4, 2),
    ):
        c = n * snaps * regions * MARKETS * CREDITS + n      # + about 1 credit a game to look up its event id
        print(f"| {label} | {snaps} | {regions} | {c:,} | {plan_for(c)} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
