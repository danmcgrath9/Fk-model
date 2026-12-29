"""Download the nflverse files this model reads into nfl/data/ (git-ignored).

Source: github.com/nflverse/nflverse-data releases (open data, published for direct download;
the same files nflreadpy / nflreadr read). One file per season per table. A file already on
disk is kept unless --refresh names its season, so re-running only fetches what is new.

    python nfl/fetch_data.py                 # everything, FIRST_SEASON..current
    python nfl/fetch_data.py --refresh 2026  # re-download the 2026 files (they change weekly)
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://github.com/nflverse/nflverse-data/releases/download"
DATA = Path(__file__).resolve().parent / "data"
FIRST_SEASON = 2013          # the 2012 snap-count file is published empty (checked 29 Dec 2026)

# table -> (release tag, file pattern, first season that exists)
SEASON_TABLES = {
    "stats_player_week": ("stats_player", "stats_player_week_{s}.parquet", 1999),
    "stats_team_week": ("stats_team", "stats_team_week_{s}.parquet", 1999),
    "snap_counts": ("snap_counts", "snap_counts_{s}.parquet", 2013),
    "injuries": ("injuries", "injuries_{s}.parquet", 2009),
    "depth_charts": ("depth_charts", "depth_charts_{s}.parquet", 2001),
    "roster_weekly": ("weekly_rosters", "roster_weekly_{s}.parquet", 2002),
    "pfr_rec": ("pfr_advstats", "advstats_week_rec_{s}.parquet", 2018),
    "pfr_rush": ("pfr_advstats", "advstats_week_rush_{s}.parquet", 2018),
    "pfr_pass": ("pfr_advstats", "advstats_week_pass_{s}.parquet", 2018),
}
SINGLE_FILES = {
    "games": ("schedules", "games.csv"),
    "players": ("players", "players.parquet"),
    "ngs_passing": ("nextgen_stats", "ngs_passing.parquet"),
    "ngs_receiving": ("nextgen_stats", "ngs_receiving.parquet"),
    "ngs_rushing": ("nextgen_stats", "ngs_rushing.parquet"),
}
# Play-by-play is ~19 MB a season; only fetched with --pbp (used by the data check).
PBP = ("pbp", "play_by_play_{s}.parquet", 1999)


def current_season(today: dt.date | None = None) -> int:
    """The NFL season a date belongs to: it starts in September and ends in February."""
    today = today or dt.date.today()
    return today.year if today.month >= 8 else today.year - 1


def download(url: str, dest: Path, tries: int = 4) -> bool:
    """Fetch url to dest. Returns False on a 404 (file not published); raises on anything else."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                body = r.read()
            if len(body) < 100:
                raise RuntimeError(f"{url}: only {len(body)} bytes")
            tmp = dest.with_suffix(dest.suffix + ".part")
            tmp.write_bytes(body)
            tmp.replace(dest)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
            err = e
        except Exception as e:  # network blips: retry
            err = e
        time.sleep(2 ** attempt)
    raise RuntimeError(f"could not download {url}: {err}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=int, default=FIRST_SEASON)
    ap.add_argument("--last", type=int, default=current_season())
    ap.add_argument("--refresh", type=int, nargs="*", default=[], help="seasons to re-download")
    ap.add_argument("--pbp", type=int, nargs="*", default=[], help="seasons of play-by-play to fetch")
    a = ap.parse_args(argv)

    got = kept = missing = 0
    for name, (tag, fname) in SINGLE_FILES.items():
        dest = DATA / fname
        if dest.exists() and not a.refresh:
            kept += 1
            continue
        ok = download(f"{BASE}/{tag}/{fname}", dest)
        got += ok
        missing += not ok
        print(("got  " if ok else "MISSING ") + fname)
    tables = dict(SEASON_TABLES)
    for name, (tag, pat, first) in tables.items():
        for s in range(max(a.first, first), a.last + 1):
            dest = DATA / pat.format(s=s)
            if dest.exists() and s not in a.refresh:
                kept += 1
                continue
            ok = download(f"{BASE}/{tag}/{pat.format(s=s)}", dest)
            got += ok
            missing += not ok
            print(("got  " if ok else "MISSING ") + dest.name)
    tag, pat, first = PBP
    for s in a.pbp:
        dest = DATA / pat.format(s=s)
        if dest.exists() and s not in a.refresh:
            kept += 1
            continue
        ok = download(f"{BASE}/{tag}/{pat.format(s=s)}", dest)
        got += ok
        missing += not ok
        print(("got  " if ok else "MISSING ") + dest.name)
    print(f"downloaded {got}, already had {kept}, not published {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
