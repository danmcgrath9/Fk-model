"""Test 32's arithmetic, against figures worked by hand."""
import sys; from pathlib import Path
import numpy as np, pandas as pd, pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "harness"))
pytest.importorskip("lightgbm")
import bw_units as U


def test_plans_stake_the_same_and_pay_by_hand():
    b = pd.DataFrame({"date": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-02-01"]), "tab_open": [3.0, 11.0, 6.0], "won": [1, 0, 1], "late_out": [0, 0, .1], "p_bsp": [.4, .1, .2], "q": [.4, .12, .2], "p0": [.4, .1, .2]})
    r, v = U.returns(b); assert np.allclose(r, [2, -1, 4.5]) and np.allclose(v, [.2, .1, .1])                         # 1 + 5 x .9 = 5.5 back on the third
    z = U.score(b, U.PLANS["to win a set amount"](b)); k = 3 / (.5 + .1 + .2)                                       # stakes .5, .1, .2 stretched to 3 units
    assert np.allclose(z["s"], [.5 * k, .1 * k, .2 * k]) and np.isclose(z["u"], k * (1 - .1 + .9)) and all(np.isclose(U.score(b, f(b))["s"].sum(), 3) for f in U.PLANS.values())
    assert U.down([1, -2, -1, 5]) == 3 and U.down([-4]) == 4 and U.streak([1, 1, 0, 1]) == 2


def test_the_bank_covers_a_day_before_its_results():
    win = pd.DataFrame({"date": pd.to_datetime(["2026-01-01"] * 2), "tab_open": [2.0, 2.0], "won": [1, 1], "late_out": 0.0, "p_bsp": .5}); need, fall, year = U.bank(win, [1, 1], 1)
    assert (need == 2).all() and (fall == 0).all() and (year == 2 * U.DAYS).all()                                      # two winners a day: it only ever needs day one's two units
    many = pd.concat([win.assign(date=d) for d in pd.date_range("2026-01-01", periods=400)], ignore_index=True)
    per = lambda share: U.bank(many, np.ones(800), share)[2].mean() / (2 * U.DAYS); assert abs(per(0)) < .02 and abs(per(.5) - .5) < .02   # winners thinned to nothing and to half
