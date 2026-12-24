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
    assert [w for _, w in s] == ["skipped price is lower than"]


def test_only_the_dogs_orders_that_were_not_cancelled_and_nothing_asked_of_an_unfired_race():
    lab = "gh-2026-12-19-sandownpark-r4-n{}-s{}"
    held = [{"id": 1, "label": lab.format(3, 1), "triggered_at": "2026-12-18T21:00:00Z"},
            {"id": 2, "label": lab.format(3, 2), "triggered_at": "2026-12-18T21:00:01Z"},
            {"id": 3, "label": lab.format(4, 1), "triggered_at": None}, {"id": 4, "label": lab.format(5, 1), "is_canceled": True},
            {"id": 5, "label": "fk-2026-12-19-sandownpark-r4-n3-s1", "triggered_at": "2026-12-18T21:00:00Z"}]
    asked = []

    class BM:
        def get_all(self, path, **k):
            assert path == "/notification/" and k == {"date_from": "2026-12-14", "date_to": "2026-12-22", "code": "Greyhounds"}
            return held

        def get(self, path):
            asked.append(path)
            return {"bets": [{"submit_result": "Success"}]} if "/bet/" in path else [
                {"logs": [{"log": "[2026/12/19 08:00:06] TAB, X Y : placed"}]}]
    days = G.listed(BM(), "2026-12-14", "2026-12-22")
    assert [len(v) for v in days["2026-12-19"].values()] == [3]
    got = G.read(BM(), next(iter(days["2026-12-19"].values())))
    assert len(asked) == 4 and G.race_times(got)["doubled"] == 1 and G.race_times(got)["got"] == [6, 6]


def test_a_dog_bet_by_two_orders_is_counted_once(capsys):
    at = {"created_at": "2026-12-18T21:00:00Z", "submit_time": "2026-12-18T21:00:07Z"}
    rows = [{"label": "gh-2026-12-19-sale-r1-n2-s3", "submit_result": "Success", **at},
            {"label": "gh-2026-12-19-sale-r1-n2-s4", "submit_result": "Success", **at},
            {"label": "gh-2026-12-19-sale-r1-n3-s1", "submit_result": "Failed", "submit_error": "Insufficient funds for BIG DARRYL", **at},
            {"label": "", "submit_result": "Success", **at}]

    class BM:
        def get_all(self, path, **k):
            return rows
    G.bets_on(BM(), "2026-12-18", "2026-12-20")
    out = capsys.readouterr().out
    assert "TAB took 3, 2 of them from our orders" in out and "on 1 dogs; 1 of them by more than one" in out
    assert "DARRYL" not in out.upper() and "insufficient funds" in out and "median 7" in out


def test_the_seconds_between_tries_come_from_one_race(capsys):
    r = lambda n, t: {"label": f"gh-2026-12-18-sale-r{n}-n1-s{t}", "submit_time": f"2026-12-18T10:0{n}:{t:02d}"}   # noqa: E731
    G.worked([r(1, 10), r(1, 12), r(1, 16), r(2, 10), {"label": "fk-x", "submit_time": "2026-12-18T10:01:11"}])
    out = capsys.readouterr().out
    assert "1 races with three or more orders tried, 3 a race" in out and "first try to last 6 seconds" in out
    assert "median 3.0" in out and "0 of 4" in out
