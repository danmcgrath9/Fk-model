"""Test 139's pricing of an order: let in on the price shown, paid the price the feed shows later."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
R99 = pytest.importorskip("topaz_round99")


def order(lo, hi, place=0):
    return pd.DataFrame([dict(row=0, lo=lo, hi=hi, u=1.0, race=0, place=place)])


def path(*steps, n=60):
    v = np.full(n + 1, np.nan)
    for s, p in steps:
        v[s:] = p
    return v[None, :]


def test_paid_what_tab_gives_not_what_it_shows():
    # 27 Dec, Gawler R1: shown $3.60, given $3.00, the minimum under both
    hit, at = R99.as_given(order(2.9, 3.9), path((0, 3.6), (35, 3.0)), 1, 0.55, 40)
    assert hit[0] and at[0] == pytest.approx(3.0)


def test_refused_when_the_given_price_is_under_the_minimum():
    # 27 Dec, Gawler R5: shown $3.50, given $2.90
    hit, _ = R99.as_given(order(3.1, 3.9), path((0, 3.5), (35, 2.9)), 1, 0.55, 40)
    assert not hit[0]


def test_no_lag_is_the_price_shown():
    hit, at = R99.as_given(order(3.1, 3.9), path((0, 3.5), (35, 2.9)), 1, 0.55, 0)
    assert hit[0] and at[0] == pytest.approx(3.5)


def test_over_the_ceiling_is_put_back():
    # shown $10, given $11 with a ceiling of $10.50: tried again, and taken once TAB gives $10
    p = path((0, 10.0), (3, 11.0), (7, 10.0))
    hit, at = R99.as_given(order(9.0, 10.5), p, 1, 0.55, 3, looks=8)
    assert hit[0] and at[0] == pytest.approx(10.0)
    assert not R99.as_given(order(9.0, 10.5), p, 1, 0.55, 3, looks=2)[0][0]


def test_moved():
    m = R99.moved(np.array([4.0, 4.0, 5.0, np.nan]), np.array([4.0, 2.0, 6.0, 3.0]))
    assert m["n"] == 3 and m["same"] == pytest.approx(1 / 3) and m["shorter"] == pytest.approx(1 / 3)
    assert m["ratio"] == pytest.approx((1 + 0.5 + 1.2) / 3)
