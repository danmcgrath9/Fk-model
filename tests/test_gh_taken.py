import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "betmatic"), str(ROOT)]
import requests         # noqa: E402
import gh_taken as T    # noqa: E402


def rec(lab, took=True, **k):
    return {"label": lab, "submit_result": "Success" if took else "Failed", "amount": 4, "current_odds": 5.5,
            "submit_time": "2026-12-25T20:25:09Z", "submit_error": "" if took else "current odds is less than the notification odds", **k}


class BM:
    def __init__(self, *answers):
        self.answers, self.asked = list(answers), []

    def get_all(self, path, **k):
        self.asked.append((path, k))
        a = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(a, Exception):
            raise a
        return a


def test_only_the_days_own_dog_orders_are_read():
    bm = BM([rec("gh-2026-12-26-themeadows-r4-n3-s2"), rec("gh-2026-12-26-cranbourne-r10-n8-s1", took=False),
             rec("gh-2026-12-27-sale-r1-n1-s1"), rec("fk-2026-12-26-flemington-r1-n1-s1"), rec("")])
    r = T.records(bm, "2026-12-26")
    assert [(x["venue"], x["race"], x["n"], x["s"], x["took"]) for x in r] == [("themeadows", 4, 3, 2, True), ("cranbourne", 10, 8, 1, False)]
    assert r[0]["why"] == "" and "less than" in r[1]["why"]
    assert bm.asked == [("/bet/", {"date_from": "2026-12-22", "date_to": "2026-12-27", "code": "Greyhounds"})]


def test_betmatics_own_result_comes_with_each_bet():
    bm = BM([rec("gh-2026-12-26-themeadows-r4-n3-s1", status="Won", profit="18.00", display_name="someone", notification=7),
             rec("gh-2026-12-26-themeadows-r5-n1-s1", status="")])
    bm.get = lambda path: {"average_deduction_percentage": "8%"} if path == "/bet/notification/7/" else 1 / 0       # winners only
    won, waiting = T.records(bm, "2026-12-26")
    assert (won["status"], won["profit"], won["deduction"]) == ("Won", "18.00", "8%")
    assert (waiting["status"], waiting["profit"], waiting["deduction"]) == ("", None, None)
    assert T.deduction(bm, {"status": "Won", "notification": {"id": 7, "label": "x"}}) == "8%" and T.deduction(bm, {"status": "Lost", "notification": 7}) is None
    assert "display_name" in won["fields"] and "someone" not in str(won)


def test_it_ends_on_a_new_bet_and_takes_the_rest_of_the_race():
    one, two = rec("gh-2026-12-26-themeadows-r4-n3-s1"), rec("gh-2026-12-26-themeadows-r4-n5-s1")
    bm, slept = BM([], requests.ConnectionError(), [one], [one, two]), []
    got = T.wait(bm, "2026-12-26", 0, 8, 6, clock=lambda: sum(slept), sleep=slept.append)
    assert len(got) == 2 and slept == [6, 6, 5]


def test_with_nothing_new_it_ends_on_time_with_what_there_is():
    one, slept = rec("gh-2026-12-26-themeadows-r4-n3-s1"), []
    got = T.wait(BM([one]), "2026-12-26", 1, 1, 6, clock=lambda: sum(slept), sleep=slept.append)
    assert len(got) == 1 and sum(slept) <= 60


def test_the_bots_log_of_one_race_only():
    held = [{"id": 1, "label": "gh-2026-12-26-cranbourne-r1-n1-s1"}, {"id": 5, "label": "gh-2026-12-26-cranbourne-r11-n1-s1"},
            {"id": 7, "label": "gh-2026-12-26-cranbourne-r11-n2-s1"}]
    asked = []

    class B:
        def get_all(self, path, **k):
            return held

        def get(self, path):
            asked.append(path)
            if path.endswith("/7/"):
                raise requests.ConnectionError()
            return {"bets": [{"submit_result": "Success", "amount": 4, "display_name": "someone"}]} if "/bet/" in path else [{"logs": []}]
    got = T.logs(B(), "2026-12-26", "cranbourne-r1")
    assert [g["label"] for g in got] == [held[0]["label"]] and asked == ["/bot/logs/1/", "/bet/notification/1/"]
    assert len(T.logs(B(), "2026-12-26", "all")) == 3 and T.logs(B(), "2026-12-25", "all") == []
    assert got[0]["bets"][0]["amount"] == 4 and "display_name" not in got[0]["bets"][0]
    assert [g["bets"] for g in T.logs(B(), "2026-12-26", "cranbourne-r11")][1] == []


def test_every_real_bet_between_two_days_with_betmatics_result():
    bm = BM([rec("gh-2026-12-17-healesville-r4-n7-b12", status="Lost", profit="-4.00"), rec("gh-2026-12-26-themeadows-r2-n1-s1-x", status="Won", profit=18),
             rec("gh-2026-12-20-sale-r1-n2-s1", took=False), rec("gh-2026-12-14-sale-r1-n2-s1", status="Won", profit=9), rec("fk-2026-12-20-flemington-r1-n1-s1", status="Won", profit=9)])
    got = T.between(bm, "2026-12-15", "2026-12-27")
    assert [(g["day"], g["venue"], g["race"], g["n"], g["status"]) for g in got] == [("2026-12-17", "healesville", 4, 7, "Lost"), ("2026-12-26", "themeadows", 2, 1, "Won")]
    assert bm.asked == [("/bet/", {"date_from": "2026-12-11", "date_to": "2026-12-28", "code": "Greyhounds"})]
