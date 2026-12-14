"""Out-of-sample test of the threes-under lead (rules fixed 21 Oct 2026 in angles2.py, BEFORE these lines
were bought).

The lead, from 12 players' lines: after a night when a player made 2.5+ more threes than his usual rate
for his minutes predicted, the threes UNDER won in both seasons (+8.3% / +16.3%, about 105 lines). Two
looser companions from the same work: every threes under, and threes unders on low lines (0.5, 1.5).

This scores the same three rules, unchanged, on the 44 shooters pulled on 14 Dec 2026 (nba/requests/
dunkapi_threes.json), who were never in the original test. Price: the under odds DunkAPI recorded for
the line (American odds, converted to decimal). A push returns the stake. The 95% range is a bootstrap
over game days, because players on one night share a slate.

    python nba/threes_test.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import line_test as lt
from features import DATA

HERE = Path(__file__).resolve().parent
NEW = {p["personId"] for p in json.loads((HERE / "requests/dunkapi_threes.json").read_text())["players"]}


def hot_threes(df: pd.DataFrame) -> pd.DataFrame:
    """Exactly angles2.build's definition (same filter, same order, same shift): last game's threes
    minus his long-run threes per minute times last game's minutes, at 2.5 or more."""
    df = df.sort_values(["personId", "date", "gameId"]).copy()
    df["excess3"] = df.fg3m - df.fg3m_pm_l * df["min"]
    df["hot_threes_last"] = df.groupby("personId").excess3.shift(1) >= 2.5
    return df


def roi(h: pd.DataFrame, rng, n=2000) -> tuple[float, float, float, float]:
    dec = lt.american_to_decimal(h.under_odds)
    pnl = np.where(h.result == "push", 0.0, np.where(h.result == "under", dec - 1, -1.0))
    win = (h.result == "under").sum() / max((h.result != "push").sum(), 1)
    by = pd.DataFrame({"d": h.date.to_numpy(), "p": pnl}).groupby("d").p.agg(["sum", "size"])
    a, c = by["sum"].to_numpy(), by["size"].to_numpy()
    idx = rng.integers(0, len(by), (n, len(by)))
    boot = a[idx].sum(1) / c[idx].sum(1)
    return pnl.mean(), win, np.percentile(boot, 2.5), np.percentile(boot, 97.5)


def main() -> None:
    L = lt.load_lines()
    L = L[(L.st == "fg3m") & L.actual.notna() & L.under_odds.notna()].copy()
    L["group"] = np.where(L.personId.isin(NEW), "new 44 (out of sample)", "original 12")

    df = pd.read_parquet(DATA / "features.parquet")
    df = hot_threes(df[df.game_ok & df.min_ewm5.notna()])
    d = df.assign(date=df.date.dt.strftime("%Y-%m-%d"))[["personId", "date", "hot_threes_last"]]
    j = L.merge(d, on=["personId", "date"], how="left")
    missing = j.hot_threes_last.isna().mean()
    j["hot_threes_last"] = j.hot_threes_last.fillna(False).astype(bool)
    j["season"] = np.where(j.date < "2025-07-01", "2024/25", "2025/26")
    j["breakeven"] = 1 / lt.american_to_decimal(j.under_odds)

    rules = {"hot night -> under": j.hot_threes_last,
             "every under": pd.Series(True, index=j.index),
             "low line (0.5/1.5) -> under": j.line <= 1.5}
    rng = np.random.default_rng(0)
    print(f"threes lines: {len(j)} ({j.personId.nunique()} players); "
          f"{missing:.1%} could not be matched to our box scores (counted as not hot)\n")
    rows = []
    for name, mask in rules.items():
        for (grp, season), h in j[mask].groupby(["group", "season"]):
            r, w, lo, hi = roi(h, rng)
            rows.append({"rule": name, "players": grp, "season": season, "bets": len(h), "won": f"{w:.1%}",
                         "needed": f"{h.breakeven.mean():.1%}", "ROI": f"{r:+.1%}", "95% range": f"{lo:+.1%} to {hi:+.1%}"})
        for grp, h in j[mask].groupby("group"):
            r, w, lo, hi = roi(h, rng)
            rows.append({"rule": name, "players": grp, "season": "both", "bets": len(h), "won": f"{w:.1%}",
                         "needed": f"{h.breakeven.mean():.1%}", "ROI": f"{r:+.1%}", "95% range": f"{lo:+.1%} to {hi:+.1%}"})
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
