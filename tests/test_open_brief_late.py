"""The prices before each race: only what stood at the moment, the bet a minute later, scratchings counted."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import open_brief as OB                   # noqa: E402
import open_brief_late as L               # noqa: E402
import open_brief_late_build as B         # noqa: E402
import topaz_round32 as R32               # noqa: E402


def ru(name, tab, gone=None, **books):
    b = {"Tab": {"flucs": tab}, **{k: {"flucs": v} for k, v in books.items()}}
    return {"name": name, "scratched": gone, "books": b}


RACE = {"id": "r", "start": "2025-03-01T10:00:00Z", "runners": [
    ru("A", [[3.0, "2025-02-28T20:00:00Z"], [2.8, "2025-03-01T08:30:00Z"], [2.5, "2025-03-01T09:00:30Z"], [2.0, "2025-03-01T09:30:00Z"]],
       Sportsbet=[[2.9, "2025-03-01T00:00:00Z"]]),
    ru("B", [[4.0, "2025-02-28T20:00:00Z"]]),
    ru("C", [[10.0, "2025-02-28T20:00:00Z"], [8.0, "2025-03-01T09:10:00Z"]], gone="2025-03-01T09:20:00Z"),
    ru("D", [[5.0, "2025-02-28T20:00:00Z"]], gone="2025-03-01T08:00:00Z")]}


def rows(m):
    return {r["dog_raw"]: r for r in B.race_rows(RACE, R32.ts, R32.table_cents, R32.MAX_CENTS, (m,))}


def test_the_moment_the_minute_after_and_the_dog_scratched_later():
    a = rows(60)["A"]                        # 9:00: TAB $2.80; a minute later $2.50; first $3.00; an hour before $3.00
    assert (a["tb"], a["tb1"], a["tb0"], a["tb_h"], a["tb_n"]) == (2.8, 2.5, 3.0, 3.0, 2)
    assert a["sb"] == 2.9 and np.isnan(a["lb"])
    # C is in the market at 9:00 at $10 and scratched at 9:20 when it was $8: 100 // 8 = 12c; D went before the moment
    assert a["late_n"] == 1 and a["late"] == pytest.approx(0.1) and a["late_ded"] == pytest.approx(0.12)
    assert set(rows(60)) == {"A", "B"}
    assert rows(30)["A"]["late_n"] == 0 and rows(30)["A"]["tb"] == 2.0


def brief():
    rng = np.random.default_rng(0)
    n = 60
    t = pd.DataFrame({"race_id": np.repeat(range(n), 4), "dog": [str(i) for i in range(4 * n)],
                      "date": np.repeat(pd.date_range("2025-02-03", periods=n).values, 4), "won": np.tile([1, 0, 0, 0], n),
                      "p_book": 0.25, "price": 5.0, "ded": 0.0, "n_later": 0, "q": 0.25, "full": True, "tab": 0.25, "p_open": 0.25,
                      "x_a": rng.normal(size=4 * n)})
    late = t[["race_id", "dog", "date"]].assign(m=60, late=0.0, late_n=0, late_ded=0.1, tb=4.0, tb0=5.0, tb1=3.9, sb=4.2, sb0=4.0, sb1=4.1,
                                                lb=np.nan, lb0=np.nan, lb1=np.nan, tb_h=4.5, tb_n=2)
    late.loc[0, "tb"] = np.nan                               # race 0 is not whole at TAB then
    return OB.Brief(t, None, {"inputs": ["x_a"], "cats": []}), late


def test_the_table_takes_the_moments_prices_and_leaves_out_races_not_whole():
    b, late = brief()
    x, names = L.table(b, late, 60)
    assert x.race_id.nunique() == 59 and (x.price == 3.9).all() and np.allclose(x.ded, 0.1) and (x.open_price == 5.0).all()
    assert not {c for c in names if c.endswith("1")} and "x_s_tb_move" in names
    assert (L.best_of_three(x).price == 4.1).all()           # Sportsbet had the best at the moment: its price a minute later


def test_only_dogs_the_open_did_not_back_are_new():
    b, late = brief()
    x, _ = L.table(b, late, 60)
    sure = np.where(np.arange(len(x)) % 4 == 0, 0.40, 0.20)   # at $3.90 less 10%: 3.61, needs 27.7%
    open_ = np.where(np.arange(len(x)) % 4 == 1, 0.40, 0.20)  # backed another dog at the open's $5.00
    a = L.added(x, sure, open_, "2025-02-01", OB.HOLDOUT)
    k = min(0.25 * (3.61 * 0.4 - 1) / 2.61, 0.05) / 0.0187
    assert a["n"] == 59 and a["staked"] == pytest.approx(59 * k) and a["per"] == pytest.approx(3.61 * 0.25 - 1)
    assert L.added(x, sure, sure, "2025-02-01", OB.HOLDOUT)["n"] == 0
