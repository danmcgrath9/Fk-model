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


def test_a_harness_name_may_carry_a_country_of_birth():
    # 24 Dec 2026: Gloucester Park R4 No. 7 is 'MUNROES MATE NZ' on BetMatic, 'MUNROES MATE' on Betwatch
    n = S.name_norm("Harness")
    assert n("MUNROES MATE NZ") == n("Munroes Mate") == "munroesmate"
    assert n("Tact Jane (NZ)") == n("TACT JANE") and n("Cambest USA") == n("Cambest")
    assert n("Munroes Mate") != n("Munroes Pride NZ")
    assert n("Kiwinz") == "kiwinz" and n("NZ") == "nz"          # only a separate last word goes


def test_a_harness_name_is_compared_as_far_as_betwatch_writes_it():
    # 3 Jan 2027: Maryborough R2 No. 8 is 'BENNIE AND THE JETS NZ' on BetMatic, cut at 18 characters on Betwatch
    n = S.name_norm("Harness")
    assert n("BENNIE AND THE JETS NZ") == n("BENNIE AND THE JET") == n("Bennie and the Jets")
    assert n("Abcdefgh Ijklmno NZ") == n("ABCDEFGH IJKLMNO N")       # the country itself cut in half
    assert n("KEAYANG REVOLUTION") == "keayangrevolution" and n("IDEAL AN ACE") != n("IDEAL AN ACES")
    assert n("JILLIBY ILLUMINATE") != n("JILLIBY ILLUMINATI")


def test_gallops_and_greyhound_names_are_compared_exactly_as_before():
    for code in ("Galloping", "Greyhounds", ""):
        n = S.name_norm(code)
        assert n("O'Mara's Lad") == "omaraslad" and n("MUNROES MATE NZ") != n("Munroes Mate")
