import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "betmatic"))
import gh_timing as G   # noqa: E402


def order(dog, fired, first=None, last=None, bet=False):
    return {"dog": dog, "fired": fired, "bet": bet, "steps": [] if first is None else [(first, "a"), (last, "b")]}


def test_race_times_from_the_first_fire_whatever_the_bots_clock():
    # the bot's clock is 11 hours ahead (Melbourne) with no zone on it: 11 h = 39,600 s comes off
    t0, h = 1_000_000.0, 39_600
    r = G.race_times([order("1", t0, t0 + h + 5, t0 + h + 9, True), order("1", t0 + 2, t0 + h + 8, t0 + h + 30, True),
                      order("2", t0 + 3, t0 + h + 12, t0 + h + 14), order("3", t0 + 4)])
    assert r["n"] == 4 and r["fire_span"] == 4 and r["unseen"] == 1
    assert r["got"] == [5, 8, 12] and r["done"] == [9, 14, 30]
    assert (r["bets"], r["dogs_bet"], r["doubled"]) == (2, 1, 1)


def test_a_race_that_never_fired_and_the_label():
    assert G.race_times([order("1", None)]) is None
    assert G.race_key("gh-2026-12-19-sandown-r4-n3-s2") == "gh-2026-12-19-sandown-r4"
    assert G.sample(list("abcdefghi"), 3) == ["a", "e", "i"]


def test_steps_print_no_name_or_number():
    s = G.steps([{"logs": [{"log": "[2026/12/19 08:01:05] TAB, Some Person : Skipped BIG DARRYL price 4.2 is lower than 4.5"}]}])
    assert len(s) == 1 and "DARRYL" not in s[0][1] and not any(c.isdigit() for c in s[0][1]) and "erson" not in s[0][1]
