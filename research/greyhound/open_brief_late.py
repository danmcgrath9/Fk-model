"""Pricing Betfair's starting price as the jump gets nearer, on greyhounds (22 Dec 2026): the harness side's Test 24.

    python research/greyhound/open_brief_late.py MINUTES        (120, 60, 30 or 10)

At the moment the model sees everything the open brief's table holds (form, our own forecast, TAB's first book), and what
TAB, Sportsbet and Ladbrokes show then, how each has moved from its first price, TAB's move in the last hour, and where
the three differ. Taught on BSP; walked forward by open_brief.py, the locked months out of reach. Two models: the
harness side's learner with their two ratings (hx), and the open model's own way, starting from TAB's book at that
moment (gbm). A bet is struck at the price ONE MINUTE after the moment, less the deduction for dogs scratched after it.

What is read, on the same races as the open model:
  - how close each is to BSP and to the winner, beside TAB's book then, the three books averaged, and the open model
  - the live rule's bets at TAB's price a minute later, and at the best of the three (the same book a minute later)
  - what a later look ADDS: its bets on dogs the open model had not backed at TAB's open. That is the question that
    pays, because the open bets are already on

Counts, sums and rates only: no race, dog or price is printed.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import open_brief as OB            # noqa: E402

BK = ("tb", "sb", "lb")
AFTER = ("tb1", "sb1", "lb1")      # a minute after the moment: what a bet is paid, never an input


def share_whole(p: pd.Series, race) -> tuple:
    """(chances, book) over the race where every runner has a price, else nan."""
    i = (1 / p).where(p > 1)
    ok = i.notna().groupby(race).transform("all")
    b = i.groupby(race).transform("sum")
    return (i / b).where(ok), b.where(ok)


def snapshot_inputs(x: pd.DataFrame) -> list:
    """bw_late.inputs: the moment's prices as inputs (x_s_...). x holds whole races. Returns their names."""
    race = x.race_id.values
    for k in BK:
        p, b = share_whole(x[k], race)
        q, _ = share_whole(x[k + "0"], race)
        x[f"x_s_{k}"], x[f"x_s_{k}_book"], x[f"x_s_{k}_move"] = np.log(p), b, np.log(p / q)
    h, _ = share_whole(x.tb_h, race)
    x["x_s_tb_hour"] = x.x_s_tb - np.log(h)
    L = x[[f"x_s_{k}" for k in BK]]
    x["x_s_mean"], x["x_s_apart"] = L.mean(axis=1), L.max(axis=1) - L.min(axis=1)
    x["x_s_tb_vs"] = x.x_s_tb - x.x_s_mean
    g = x.x_s_mean.groupby(race)
    x["x_s_rank"], x["x_s_top"] = g.rank(ascending=False, method="min"), x.x_s_mean - g.transform("max")
    x["x_s_changes"] = x.tb_n
    return [c for c in x if c.startswith("x_s_")]


def table(b: OB.Brief, late: pd.DataFrame, m: int) -> tuple:
    """The open brief's rows with the moment's prices, whole races at TAB then: (rows, the inputs' names). `tab`, `price`,
    `ded` and `n_later` become the moment's; the open's are kept as open_*."""
    z = late[late.m == m].drop(columns=["m", "date"]).drop_duplicates(["race_id", "dog"])
    x = b.t.merge(z, on=["race_id", "dog"], how="left")
    ok = (x.tb > 1) & (x.tb1 > 1)
    x = x[ok.groupby(x.race_id.values).transform("all").values].reset_index(drop=True)
    names = snapshot_inputs(x)
    for c in ("tab", "price", "ded", "n_later"):
        x["open_" + c] = x[c]
    x["tab"], x["price"] = np.exp(x.x_s_tb.astype(float)), x.tb1.astype(float)
    x["ded"], x["n_later"] = x.late_ded.astype(float), x.late_n
    if set(names) & set(AFTER):
        raise RuntimeError("a price from after the moment is an input")
    return x, names


def best_of_three(x: pd.DataFrame) -> pd.DataFrame:
    """The rows priced at the book with the best price at the moment, at that same book's price a minute later."""
    now = x[list(BK)].fillna(0).values
    then = x[list(AFTER)].values[np.arange(len(x)), now.argmax(axis=1)]
    return x.assign(price=np.where(np.isfinite(then), then, x.price))


def added(x: pd.DataFrame, p: np.ndarray, base: np.ndarray, lo: str, hi: str) -> dict:
    """The live rule's bets with p at the moment's price, on dogs the open model did not back at TAB's open."""
    was = x.assign(price=x.open_price, ded=x.open_ded)
    had, _, _ = OB.bets(was, base)
    b, paid, u = OB.bets(x, p)
    d = x.date.values
    y = b & ~had & x.full.values.astype(bool) & (d >= np.datetime64(lo)) & (d < np.datetime64(hi))
    if not y.any():
        return dict(n=0)
    q, won = x.q.values.astype(float)[y], x.won.values[y]
    v = u[y] * (paid[y] * q - 1)
    day = pd.Series(v).groupby(d[y]).sum()
    return dict(n=int(y.sum()), staked=float(u[y].sum()), units=float(v.sum()), se=float(np.sqrt((day ** 2).sum())),
                per=float(v.sum() / u[y].sum()), real=float((u[y] * np.where(won == 1, paid[y] - 1, -1.0)).sum()))


def main(argv: list) -> int:
    import open_brief_harness as HX
    import open_brief_methods as OM
    m = int(argv[0])
    t0 = time.monotonic()
    b = OB.load(OB.OUT / "search", runs=True)
    late = pd.read_pickle(Path(OB.OUT) / "late_search" / "late.pkl.gz")
    if (late.date >= np.datetime64(OB.HOLDOUT)).any():
        raise RuntimeError(f"the late prices hold races from {OB.HOLDOUT} on: stopped")
    x, names = table(b, late, m)
    print(f"# {m} minutes before the jump\n\n{x.race_id.nunique():,} of {b.t.race_id.nunique():,} races had every runner priced "
          f"at TAB then; {len(names)} inputs from the moment's prices.\n", flush=True)
    c = OB.Brief(x, b.runs, dict(b.meta, inputs=b.meta["inputs"] + names))
    three = np.exp(x.x_s_mean.values.astype(float))
    models = {"the open model": x.p_open.values.astype(float), "TAB then": x.tab.values.astype(float),
              "three books averaged": OB.share(three, x.race_id.values)}
    for name, fn in (("hx: the harness way", lambda *a: HX.hx(*a, tab=True)),
                     ("gbm: the open model's way, from TAB then", lambda *a: OM.gbm(*a))):
        print(f"## {name}\n", flush=True)
        models[name] = OB.walk(fn, c, say=lambda s: print(s, flush=True))
        print(f"({(time.monotonic() - t0) / 60:.0f} minutes in)\n", flush=True)
        OB.save(f"late{m}_{name.split(':')[0]}", c, models[name])
    names2 = [n for n in models if n.startswith(("hx", "gbm"))]
    models["both averaged"] = OB.mix([models[n] for n in names2], x.race_id.values)
    print("## At TAB's price a minute later\n")
    OB.report(models, c)
    y = best_of_three(x)
    print("## At the best of the three books, the same book a minute later\n")
    OB.report(models, OB.Brief(y, None, c.meta), [("the search months", OB.SCORE_FROM, OB.HOLDOUT)])
    print("## What it adds: bets on dogs the open model did not back at TAB's open\n")
    print("| price | model | period | new bets | units staked | corrected BSP per unit | corrected BSP units (SE) | realised units |"
          "\n|" + "---|" * 8)
    for pn, rows in (("TAB", x), ("best of three", y)):
        for n in names2 + ["both averaged", "the open model"]:
            for per, lo, hi in (("all", OB.SCORE_FROM, OB.HOLDOUT), ("to Jan 2026", OB.SCORE_FROM, OB.HALF),
                                ("Feb to Aug 2026", OB.HALF, OB.HOLDOUT)):
                a = added(rows, models[n], x.p_open.values.astype(float), lo, hi)
                print(f"| {pn} | {n} | {per} | " + (f"{a['n']:,} | {a['staked']:,.0f} | {a['per']:+.1%} | {a['units']:+,.1f} ({a['se']:.1f}) | "
                                                   f"{a['real']:+,.1f} |" if a["n"] else "0 | | | | |"))
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
    sys.exit(main(sys.argv[1:]))
