"""The stake rounding on the BetMatic send (20 Dec 2026): whole dollars by default, the nearest multiple of a step when
one is given, never a zero stake from a real order on the greyhound band sheet (its smallest stake is $11 at $37.50 a
unit)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "betmatic"))
import betmatic_send as S  # noqa: E402


def test_whole_dollars_by_default():
    assert S.whole_stake(56.6) == 57
    assert S.whole_stake(33.9, 0) == 34


def test_rounds_to_the_step():
    # hand-worked: 57 / 5 = 11.4 -> 11 -> $55; 34 / 5 = 6.8 -> 7 -> $35; 47 / 5 = 9.4 -> 9 -> $45; 24 -> $25; 21 -> $20
    assert [S.whole_stake(x, 5) for x in (57, 34, 47, 24, 21, 28)] == [55, 35, 45, 25, 20, 30]


def test_half_way_goes_to_the_even_multiple():
    # 12.5 / 5 = 2.5 -> 2 (Python's round) -> $10; 17.5 / 5 = 3.5 -> 4 -> $20
    assert S.whole_stake(12.5, 5) == 10
    assert S.whole_stake(17.5, 5) == 20


def test_returns_int():
    assert isinstance(S.whole_stake(56.6, 5), int)


def test_a_meeting_is_found_under_betmatics_own_name():
    # 23 Dec 2026: BetMatic calls Sandown Park's dogs SANDOWN; Form King's Sandown is SANDOWN PARK on its gallops
    a = S.VENUE_ALIASES
    assert a[S.vnorm("Sandown Park")] == S.vnorm("SANDOWN") and a[S.vnorm("Sandown (SAP)")] == S.vnorm("SANDOWN PARK")
    assert a[S.vnorm("Yarra Glen")] == S.vnorm("YARRA VALLEY")
