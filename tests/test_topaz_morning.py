import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "research", "greyhound"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import topaz_morning as M  # noqa: E402


def test_latest_prices_takes_the_last_tab_fluc():
    races = [{"track": "Bendigo", "number": 7, "runners": [
        {"name": "Perfect Ace", "books": {"Tab": {"flucs": [[1.65, "2026-11-17T23:05:00Z"], [1.9, "2026-11-17T20:19:00Z"]]},
                                          "Sportsbet": {"last": [1.7, "2026-11-17T23:00:00Z"]}}}]}]
    got = M.latest_prices(races)
    k = ("Bendigo", "7", M.T.norm(pd.Series(["Perfect Ace"]))[0])
    assert got[k]["tab_now"] == 1.65 and got[k]["sportsbet_now"] == 1.7 and got[k]["ladbrokes_now"] is None


def test_morning_bets_rule_and_marks():
    # corrected chance 0.25 -> fair $4.00; need $4.40 at 1.1x and $4.80 at 1.2x
    # dog A: TAB opened $5.00 -> a bet at both; dog B: $4.50 -> 1.1x only; dog C: $4.00 -> no bet;
    # dog D: chance 0.6 -> fair $1.67, under $2 -> no bet however long TAB opened
    x = pd.DataFrame({"p_corr": [0.25, 0.25, 0.25, 0.6], "price": [5.0, 4.5, 4.0, 3.0],
                      "venue": ["Bendigo"] * 4, "race_no": ["7"] * 4, "start": ["2026-11-18T04:20:00Z"] * 4,
                      "card_box": ["1", "2", "3", "4"], "card_dog": ["A", "B", "C", "D"], "dog_name": ["A", "B", "C", "D"],
                      "tab_first_t": ["2026-11-17T20:19:00Z"] * 4})
    now = {("Bendigo", "7", M.T.norm(pd.Series(["A"]))[0]): {"tab_now": 4.2}}
    b = M.morning_bets(x, now)
    assert [r["dog"] for r in b] == ["A", "B"]
    assert [r["at_12"] for r in b] == [True, False]
    assert b[0]["need_11"] == 4.4 and b[0]["need_12"] == 4.8 and b[0]["tab_open"] == 5.0 and b[0]["tab_now"] == 4.2
    assert "tab_now" not in b[1]


def race(rid, prices, scratched=(), results=None):
    """A compacted Betwatch race: runner i+1 with TAB flucs [(price, time)] or none."""
    return {"id": rid, "date": "2026-11-18", "track": "Healesville", "number": 3, "start": "2026-11-18T00:27:00Z",
            "results": results, "runners": [
                {"number": i + 1, "name": f"Dog {i + 1}", "scratched": "2026-11-17T22:00:00Z" if i in scratched else None,
                 "books": {"Tab": {"flucs": fl}} if fl else {}} for i, fl in enumerate(prices)]}


def test_full_fields_waits_for_every_runner_not_scratched():
    a = race("a", [[[3.0, "t"]], [[4.0, "t"]]])
    b = race("b", [[[3.0, "t"]], []])                          # runner 2 has no TAB price yet
    c = race("c", [[[3.0, "t"]], []], scratched=(1,))          # runner 2 is scratched: the field is full
    assert M.full_fields([a, b, c]) == {"a", "c"}


def test_detect_marks_a_price_already_cut(monkeypatch):
    from datetime import datetime, timezone
    rows = [{"venue": "Healesville", "race_no": "3", "start": "s", "box": "6", "dog": "Dog 1", "fair": 4.32,
             "need_11": 4.75, "need_12": 5.18, "at_12": True, "tab_open": 5.5, "tab_open_at": "t", "tab_now": 4.0,
             "number": 1, "bw_race": "a"},
            {"venue": "Healesville", "race_no": "3", "start": "s", "box": "2", "dog": "Dog 2", "fair": 3.0,
             "need_11": 3.3, "need_12": 3.6, "at_12": False, "tab_open": 3.4, "tab_open_at": "t", "tab_now": 3.4,
             "number": 2, "bw_race": "a"}]
    monkeypatch.setattr(M, "morning_bets", lambda x, now: rows)
    got = M.detect(None, [], datetime(2026, 11, 17, 20, 17, tzinfo=timezone.utc), "2026-11-18")
    # You Good's morning: $5.50 at the open, $4.00 a minute later, under the $4.75 needed: missed
    assert [b["placed"] for b in got] == [False, True]
    assert got[0]["detected_at"] == "2026-11-17T20:17:00+00:00" and got[1]["tab_at_detect"] == 3.4


def test_settle_by_hand():
    r = race("a", [[[6.0, "2026-11-17T20:16:00Z"]], [[2.0, "2026-11-17T20:16:00Z"]]], results=[[1], [2]])
    rows = [{"placed": True, "bw_race": "a", "number": 1, "tab_at_detect": 6.0, "day": "2026-11-18"},
            {"placed": True, "bw_race": "a", "number": 2, "tab_at_detect": 2.0, "day": "2026-11-18"},
            {"placed": False, "bw_race": "a", "number": 2, "tab_at_detect": 2.0, "day": "2026-11-18"},
            {"placed": True, "bw_race": "zz", "number": 1, "tab_at_detect": 3.0, "day": "2026-11-18"}]
    got = M.settle(rows, [r])
    # dog 1 won at $6.00, no scratching: +5 units; dog 2 lost: -1; the missed bet is not settled; race zz has no result
    assert got[0]["won"] and got[0]["profit"] == 5.0 and got[1]["profit"] == -1.0
    assert "settled" not in got[2] and "settled" not in got[3]
    assert M.summary(got) == ("4 bets seen, 3 placed (1 missed: TAB had cut the price below the price it needed by then), "
                              "2 settled, 1 won, +4.00 units on 2.00 staked (+200.0%); 0 of 2 beat TAB's final price, by "
                              "+0.0% on average")


def test_settle_keeps_tab_s_final_price():
    # dog 1 taken at $6.00 at the open; TAB's last price before the race $4.50: beaten by 6 / 4.5 - 1 = 33.3%
    r = race("a", [[[6.0, "2026-11-17T20:16:00Z"], [4.5, "2026-11-18T00:20:00Z"]], [[2.0, "t"]]], results=[[2], [1]])
    got = M.settle([{"placed": True, "bw_race": "a", "number": 1, "tab_at_detect": 6.0, "day": "2026-11-18"}], [r])
    assert got[0]["tab_final"] == 4.5 and not got[0]["won"]
    assert M.summary(got).endswith("1 of 1 beat TAB's final price, by +33.3% on average")


def test_watch_prices_each_race_once(monkeypatch):
    from datetime import datetime
    t = iter([datetime(2026, 11, 18, 7, m, tzinfo=M.MEL) for m in (0, 0, 1, 1, 2, 2, 3)])
    calls = []
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame({"bw_race": [r["id"] for r in races]}))

    def at_open(facts, cards, bst, meta):
        calls.append(sorted(facts.bw_race))
        return facts
    monkeypatch.setattr(M.topaz_iso, "at_open", at_open)
    monkeypatch.setattr(M, "detect", lambda x, races, now, day: [{"placed": True, "bw_race": b} for b in x.bw_race])
    polls = [[race("a", [[[3.0, "t"]]]), race("b", [[]])],
             [race("a", [[[3.0, "t"]]]), race("b", [[[2.0, "t"]]])],
             [race("a", [[[3.0, "t"]]]), race("b", [[[2.0, "t"]]])]]
    bets, n, seen, h = M.watch("2026-11-18", None, None, None, datetime(2026, 11, 18, 7, 3, tzinfo=M.MEL), 0,
                            lambda: polls.pop(0), clock=lambda: next(t), sleep=lambda s: None)
    # poll 1 prices race a (b is not fully priced yet), poll 2 prices b only, poll 3 nothing new
    assert calls == [["a"], ["b"]] and n == 3 and seen == {"a", "b"} and len(bets) == 2


def test_feed_health_counts_runners_not_scratched():
    races = [race("a", [[[3.0, "t"]], []]), race("b", [[], []])]
    races[1]["runners"][0]["books"]["Sportsbet"] = {"last": [4.0, "t"], "flucs": []}
    races[1]["runners"][1]["scratched"] = "2026-11-19T07:00:00Z"
    h = M.feed_health(races)
    assert h == {"races": 2, "runners": 3, "tab_runners": 1, "tab_races": 1, "any_runners": 2}


def _clock(start, step_s):
    from datetime import timedelta
    state = {"t": start}

    def tick():
        return state["t"]

    def sleep(s):
        state["t"] = state["t"] + timedelta(seconds=step_s)
    return tick, sleep


def test_watch_waits_on_for_a_late_open(monkeypatch):
    """No TAB price at 8:20: the watch runs on to `late`; a stray runner priced is not TAB's open."""
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame())
    tick, sleep = _clock(datetime(2026, 11, 19, 8, 0, tzinfo=M.MEL), 600)
    stray = [race("a", [[[3.0, "t"]], []]), race("b", [[], []]), race("c", [[], []])]
    _, n, seen, h = M.watch("2026-11-19", None, None, None, datetime(2026, 11, 19, 8, 20, tzinfo=M.MEL), 0,
                            lambda: stray, clock=tick, sleep=sleep, late=datetime(2026, 11, 19, 9, 50, tzinfo=M.MEL))
    # polls at 8:00, 8:10, ..., 9:40: eleven, none past 9:50
    assert n == 11 and not seen and h["first_open"] is None and h["tab_runners"] == 1


def test_watch_stops_an_hour_after_a_late_open(monkeypatch):
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame())
    tick, sleep = _clock(datetime(2026, 11, 19, 8, 0, tzinfo=M.MEL), 600)
    closed = [race("a", [[]]), race("b", [[]])]
    opened = [race("a", [[[3.0, "t"]]]), race("b", [[[2.0, "t"]]])]
    feed = iter([closed] * 4 + [opened] * 20)          # TAB opens on the poll at 8:40
    _, n, _, h = M.watch("2026-11-19", None, None, None, datetime(2026, 11, 19, 8, 20, tzinfo=M.MEL), 0,
                         lambda: next(feed), clock=tick, sleep=sleep, late=datetime(2026, 11, 19, 9, 50, tzinfo=M.MEL))
    # open seen at 8:40, so the watch runs to 9:40: polls at 8:00 ... 9:30, ten
    assert h["first_open"].strftime("%H:%M") == "08:40" and n == 10


def test_watch_runs_on_while_tab_has_races_still_to_open(monkeypatch):
    """24 Dec 2026: half the races were open at 7:30, 6 of 51 were not at 8:30, and the watch stopped without them."""
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame())
    part = [race("a", [[[3.0, "t"]]]), race("b", [[]])]
    both = [race("a", [[[3.0, "t"]]]), race("b", [[[2.0, "t"]]])]

    def polls(feed):
        tick, sleep = _clock(datetime(2026, 12, 24, 7, 0, tzinfo=M.MEL), 600)
        return M.watch("2026-12-24", None, None, None, datetime(2026, 12, 24, 8, 20, tzinfo=M.MEL), 0,
                       lambda: next(feed), clock=tick, sleep=sleep,
                       late=datetime(2026, 12, 24, 9, 50, tzinfo=M.MEL))[1]
    assert polls(iter([part] * 30)) == 17                    # b never opens: 7:00 ... 9:40, to the latest time
    assert polls(iter([part] * 10 + [both] * 20)) == 11      # b opens on the 8:40 poll: nothing left after it


def test_watch_on_a_normal_morning_stops_at_until(monkeypatch):
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame())
    tick, sleep = _clock(datetime(2026, 11, 19, 7, 0, tzinfo=M.MEL), 600)
    opened = [race("a", [[[3.0, "t"]]])]
    _, n, _, h = M.watch("2026-11-19", None, None, None, datetime(2026, 11, 19, 8, 20, tzinfo=M.MEL), 0,
                         lambda: opened, clock=tick, sleep=sleep, late=datetime(2026, 11, 19, 9, 50, tzinfo=M.MEL))
    # open at 7:00, an hour after is 8:00, before 8:20: polls at 7:00 ... 8:10, eight
    assert n == 8 and h["first_open"].strftime("%H:%M") == "07:00"


def test_race_opened_at_is_the_earliest_tab_price():
    from datetime import datetime, timezone
    r = race("a", [[[3.0, "2026-11-18T22:19:10Z"], [4.4, "2026-11-18T22:18:55Z"]], [[2.0, "t"]], []])
    assert M.race_opened_at(r) == datetime(2026, 11, 18, 22, 18, 55, tzinfo=timezone.utc)
    assert M.race_opened_at(race("b", [[], []])) is None


def test_watch_polls_fast_while_tab_opens_races(monkeypatch):
    """Start to start: 30 seconds while nothing moves, 10 for ten minutes after TAB prices a race."""
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame())
    waits = []
    state = {"t": datetime(2026, 11, 19, 9, 0, tzinfo=M.MEL)}

    def sleep(s):
        waits.append(round(s))
        state["t"] = state["t"] + __import__("datetime").timedelta(seconds=s)
    closed = [race("a", [[]]), race("b", [[]])]
    opened = [race("a", [[[3.0, "t"]]]), race("b", [[]])]
    feed = iter([closed] * 3 + [opened] * 200)            # TAB prices race a on the fourth poll, at 9:01:30
    M.watch("2026-11-19", None, None, None, datetime(2026, 11, 19, 9, 20, tzinfo=M.MEL), 30, lambda: next(feed),
            clock=lambda: state["t"], sleep=sleep, fast=10, fast_for=10, timer=lambda: 0.0)
    assert waits[:3] == [30, 30, 30] and waits[3] == 10
    # fast from 9:01:30 to 9:11:30, then back to 30
    assert waits.count(10) == 60 and set(waits[63:]) == {30}


def test_watch_counts_the_poll_s_own_time_in_the_wait(monkeypatch):
    """A 30-second poll whose fetch took 12 seconds waits 18, not 30 (19 Nov: 45 after the work made 50 to 62)."""
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame())
    t = iter([datetime(2026, 11, 19, 7, 0, 0, tzinfo=M.MEL)] * 2 + [datetime(2026, 11, 19, 7, 0, 2, tzinfo=M.MEL)])
    ticks, waits = iter([0.0, 12.0, 12.0]), []           # the poll's start, its fetch done, the wait worked out
    M.watch("2026-11-19", None, None, None, datetime(2026, 11, 19, 7, 0, 1, tzinfo=M.MEL), 30, lambda: [],
            clock=lambda: next(t), sleep=waits.append, timer=lambda: next(ticks))
    assert waits == [18.0]


def test_watch_records_the_delay_from_tab_open(monkeypatch):
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame({"bw_race": [r["id"] for r in races]}))
    monkeypatch.setattr(M.topaz_iso, "at_open", lambda facts, cards, bst, meta: facts)
    monkeypatch.setattr(M, "detect", lambda x, races, now, day: [])
    t = iter([datetime(2026, 11, 19, 9, 19, 30, tzinfo=M.MEL)] * 2 + [datetime(2026, 11, 19, 9, 30, tzinfo=M.MEL)])
    r = race("a", [[[4.4, "2026-11-18T22:18:55Z"]]])          # 9:18:55 Melbourne; seen at 9:19:30
    _, _, _, h = M.watch("2026-11-19", None, None, None, datetime(2026, 11, 19, 9, 20, tzinfo=M.MEL), 30,
                         lambda: [r], clock=lambda: next(t), sleep=lambda s: None, timer=lambda: 0.0)
    assert h["lags"] == [35.0] and M.delay_line(h["lags"]).startswith("From Betwatch's first TAB price in a race to "
                                                                       "its bets being ready: median 35 seconds")


def test_summary_counts_quarter_kelly_in_units():
    # a quarter-Kelly row staked 3.74% of the bank is 2 units (1 unit = 1.87%); it won at $3.00: +4 units. A 0.935% row
    # (half a unit) lost: -0.5. Together +3.5 units on 2.5 staked, +140%
    rows = [{"placed": True, "settled": True, "won": True, "profit": 2.0, "kelly": 0.0374, "tab_at_detect": 3.0},
            {"placed": True, "settled": True, "won": False, "profit": -1.0, "kelly": 0.00935, "tab_at_detect": 5.0}]
    assert M.summary(rows) == "2 bets seen, 2 placed (0 missed: TAB had cut the price below the price it needed by " \
                              "then), 2 settled, 1 won, +3.50 units on 2.50 staked (+140.0%)"


def test_the_open_model_s_old_name_is_read_under_the_new_one():
    # 20 Nov 2026, founder: "stop sayin best model"
    assert M.BEST == "open model" and M.OLD_NAMES["best model"] == "open model"


def test_watch_leaves_a_race_tab_opened_days_early_out_of_the_delay(monkeypatch):
    # 21 Nov 2026: Sandown was priced on Wednesday, so its "delay" read 230,814 seconds
    from datetime import datetime
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame({"bw_race": [r["id"] for r in races]}))
    monkeypatch.setattr(M.topaz_iso, "at_open", lambda facts, cards, bst, meta: facts)
    monkeypatch.setattr(M, "detect", lambda x, races, now, day: [])
    t = iter([datetime(2026, 11, 21, 6, 45, tzinfo=M.MEL)] * 2 + [datetime(2026, 11, 21, 9, 30, tzinfo=M.MEL)])
    r = race("a", [[[6.0, "2026-11-18T03:38:13Z"]]])
    _, _, _, h = M.watch("2026-11-21", None, None, None, datetime(2026, 11, 21, 6, 46, tzinfo=M.MEL), 30,
                         lambda: [r], clock=lambda: next(t), sleep=lambda s: None, timer=lambda: 0.0)
    assert h["lags"] == []


def test_settle_refunds_a_dog_scratched_after_the_bet():
    # dog 1 taken at $6.00 at TAB's open (20:16), then scratched (22:00): TAB refunds it, profit 0, whatever the result
    r = race("a", [[[6.0, "2026-11-17T20:16:00Z"]], [[2.0, "2026-11-17T20:16:00Z"]], [[3.0, "2026-11-17T20:16:00Z"]]],
             scratched=(0,), results=[[2], [3]])
    rows = [{"placed": True, "bw_race": "a", "number": 1, "tab_at_detect": 6.0, "day": "2026-11-18"},
            {"placed": True, "bw_race": "a", "number": 3, "tab_at_detect": 3.0, "day": "2026-11-18"}]
    got = M.settle(rows, [r])
    assert got[0]["refund"] and got[0]["profit"] == 0.0 and not got[0]["won"]
    assert got[1]["profit"] == -1.0 and "refund" not in got[1]
    # the refund is out of the settled count and the stake: one loser, -1 on 1 staked
    assert M.summary(got).startswith("2 bets seen, 2 placed (0 missed: TAB had cut the price below the price it needed "
                                     "by then), 1 settled (1 refunded: the dog was scratched after the bet), 0 won, "
                                     "-1.00 units on 1.00 staked (-100.0%)")


def test_refund_scratched_rechecks_an_old_loser_once():
    # a loser settled before the fix, with the deduction its own scratching made: re-checked, it becomes a refund
    r = race("a", [[[6.0, "2026-11-17T20:16:00Z"]], [[2.0, "2026-11-17T20:16:00Z"]]], scratched=(0,), results=[[2]])
    old = [{"placed": True, "settled": True, "won": False, "ded": 0.16, "profit": -1.0, "bw_race": "a", "number": 1,
            "day": "2026-11-18"},
           {"placed": True, "settled": True, "won": True, "ded": 0.16, "profit": 0.84, "bw_race": "a", "number": 2,
            "day": "2026-11-18"}]
    assert M.to_recheck(old, "2026-11-19") == ["2026-11-18"]
    got = M.refund_scratched(old, [r])
    assert got[0]["refund"] and got[0]["profit"] == 0.0 and got[1]["profit"] == 0.84
    assert M.to_recheck(got, "2026-11-19") == []


def test_settle_runs_without_a_card_for_the_day(monkeypatch):
    # 21 Dec 2026: no Victorian racing on 22 Dec, so no card; the night's settle of the 21st must still run
    import pandas as pd
    monkeypatch.setenv("MORNING_MODE", "settle")
    monkeypatch.setenv("MORNING_DAY", "2026-12-22")
    monkeypatch.setattr(M.T, "load_iso", lambda d: (pd.DataFrame({"day": ["2026-12-21"]}), None, {}))
    seen = {}
    monkeypatch.setattr(M, "run_watch", lambda day, cards, bst, meta, watch_today=True:
                        seen.update(day=day, n=len(cards), watch=watch_today) or 0)
    assert M.main("t") == 0 and seen == {"day": "2026-12-22", "n": 0, "watch": False}
    monkeypatch.setenv("MORNING_MODE", "watch")
    assert M.main("t") == 1                                   # watching a day with no card still stops


def test_races_tab_opened_and_we_never_priced_are_said_out_loud():
    assert M.missed_card({"races": 11, "full_races": 11}, set()).startswith("NOT PRICED: TAB opened 11 of 11")
    assert M.missed_card({"races": 11, "full_races": 11}, set(range(11))) == ""
    assert M.missed_card({"races": 11}, set()) == ""


def test_the_price_needed_allows_for_the_reserves_deduction():
    # our 42% less 2 points needs 1 / 0.40 = $2.50 after a 10% deduction: 1 + 1.50 / 0.90 = $2.67 at TAB
    xb = pd.DataFrame([{"best_bet": True, "p_best": 0.42, "best_kelly": 0.01, "venue": "V", "race_no": "1", "start": "s",
                        "card_box": 1, "card_dog": "A", "dog_name": "A", "price": 3.0, "tab_first_t": "", "res_ded": 0.10}])
    from datetime import datetime
    b = M.best_detect(xb, [], datetime(2026, 12, 22, 7, 30, tzinfo=M.MEL), "2026-12-22")[0]
    assert b["need"] == 2.67


def test_a_second_read_keeps_the_bets_made_and_adds_only_new_dogs():
    made = {"model": M.BEST, "venue": "Mandurah", "race_no": "1", "dog": "A", "placed": True, "tab_open": 2.8}
    again = [{**made, "placed": False}, {**made, "dog": "B"}, {**made, "race_no": "4"}]
    assert M.new_bets(again, [made]) == again[1:]


def test_a_missed_bet_is_followed_at_tabs_first_price_and_stays_out_of_the_record():
    r = race("a", [[[4.2, "2026-12-21T20:12:00Z"]], [[2.0, "2026-12-21T20:12:00Z"]]])
    r["results"] = [[r["runners"][0]["number"]]]
    miss = {"model": M.BLEND, "day": "2026-12-22", "bw_race": "a", "number": r["runners"][0]["number"], "tab_open": 4.2,
            "tab_at_detect": 3.9, "placed": False}
    out = M.settle_missed([miss, {**miss, "placed": True}], [r])
    # $4.20 with nothing scratched: a win makes 3.20 for the unit
    assert out[0]["open_won"] is True and out[0]["open_profit"] == 3.2 and "settled" not in out[0]
    assert "open_won" not in out[1]
    assert M.missed_line(out).endswith("+3.20 units, 1 won") and "0 placed" in M.summary([out[0]])
    assert M.settle_missed([miss], [{**r, "results": None}]) == [miss]           # no result yet: left for the next time


def test_watch_reads_the_small_sheet_beside_the_band_sheet(monkeypatch):
    from datetime import datetime
    t = iter([datetime(2026, 12, 26, 7, m, tzinfo=M.MEL) for m in (0, 0, 1, 1, 2, 2, 3)])
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame({"bw_race": [r["id"] for r in races]}))
    monkeypatch.setattr(M.topaz_iso, "at_open", lambda facts, *a: facts)
    monkeypatch.setattr(M, "detect", lambda *a: [])
    monkeypatch.setattr(M.topaz_sheet, "fired", lambda sheet, sf, model=M.topaz_sheet.SHEET: [
        {"model": model, "kelly": float(sheet.stake.sum()), "bw_race": b} for b in sf.bw_race])
    monkeypatch.setattr(M, "sheet_detect", lambda rows, races, now, day: rows)
    feed = [race("a", [[[3.0, "t"]]])]
    bets, *_ = M.watch("2026-12-26", None, None, None, datetime(2026, 12, 26, 7, 3, tzinfo=M.MEL), 0, lambda: feed,
                       clock=lambda: next(t), sleep=lambda s: None, sheet=pd.DataFrame({"stake": [.02]}),
                       small=pd.DataFrame({"stake": [.01, .01]}))
    assert [b["model"] for b in bets] == ["Band sheet", "Small sheet"]              # once each, on the first poll


def _opening(flucs, rid="r1", number="7"):
    """A race whose dog has these [price, seconds after TAB's first price] flucs, and a rival priced throughout."""
    at = lambda s: f"2026-12-26T21:18:{51 + s:02d}.000Z" if s < 9 else f"2026-12-26T21:{19 + (s - 9) // 60:02d}:{(s - 9) % 60:02d}.000Z"
    return {"id": rid, "results": [["7"]], "runners": [
        {"number": number, "books": {"Tab": {"flucs": [[p, at(s)] for p, s in flucs]}}},
        {"number": "1", "books": {"Tab": {"flucs": [[2.0, at(0)]]}}}]}


def _bet(**k):
    return {"model": "open model", "day": "2026-12-27", "number": "7", "bw_race": "r1", "placed": True, "settled": True,
            "won": True, "ded": 0.0, "profit": 2.6, "need": 2.9, **k}


def test_the_price_tab_gave_is_the_feed_s_forty_seconds_on():
    race = _opening([(3.6, 0), (3.0, 40), (2.5, 80)])                  # Gawler R1, 27 Dec 2026
    assert M.given_price(race, "7") == 3.0
    b = M.add_given([_bet()], [race])[0]
    assert b["tab_given"] == 3.0 and b["given_share"] == 1.0 and b["given_profit"] == 2.0 and b["profit"] == 2.6
    assert not b["given_under"] and M.add_given([_bet(need=3.2)], [race])[0]["given_under"]
    assert M.add_given([_bet(won=False)], [race])[0]["given_profit"] == -1.0
    assert M.add_given([_bet(ded=0.1)], [race])[0]["given_profit"] == 1.8         # 10c in the dollar off the winnings


def test_the_small_sheet_s_orders_are_each_taken_or_refused():
    race = _opening([(3.6, 0), (2.6, 40)])                             # Statue Of Time, 27 Dec 2026
    small = _bet(model="Small sheet", need=None, low=2.91, high=16.23, kelly=0.02,
                 orders=[[2.91, 16.23, 0.005], [2.55, 16.23, 0.015]])
    assert M.add_given([small], [race])[0]["given_share"] == pytest.approx(0.75)
    kept_before = {k: v for k, v in small.items() if k != "orders"}
    b = M.add_given([kept_before], [race])[0]
    assert b["given_share"] is None and b["tab_given"] == 2.6 and M.given_clause([b], [1.0]) == ""


def test_given_leaves_refunds_unsettled_and_unknown_alone():
    race = _opening([(3.6, 0)])
    for b in (_bet(refund=True), _bet(settled=False), _bet(placed=False)):
        assert M.add_given([b], [race]) == [b]
    unknown = M.add_given([_bet(bw_race="other")], [race])[0]
    assert unknown["tab_given"] is None and M.given_clause([unknown], [1.0]) == ""


def test_given_clause_counts_the_units_at_the_price_given():
    race = _opening([(3.6, 0), (3.0, 40)])
    rows = M.add_given([_bet(), _bet(need=3.2, won=False)], [race])
    assert M.given_clause(rows, [2.0, 1.0]) == ("; at the price TAB gave (2 known), +3.00 units on 3.00 staked (+100.0%), "
                                                "1 under the minimum")


def test_the_given_price_counts_from_the_dog_s_own_first_price():
    race = _opening([(4.2, 70), (3.8, 75), (3.0, 100), (2.5, 111)])     # the rival was priced 70 seconds before
    assert M.given_price(race, "7") == 3.0
    first = M.add_given([_bet()], [race])[0]
    assert M.add_given([first], []) == [first]                          # looked up once, then left
    old = M.add_given([{**_bet(), "tab_given": 9.9, "given_checked": True, "given_ok": True}], [race])[0]
    assert old["tab_given"] == 3.0 and "given_ok" not in old            # marked by the first rule: once more by this one
