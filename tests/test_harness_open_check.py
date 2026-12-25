"""The check of what we got against TAB's open."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "harness"))
from open_check import check, totals


def test_each_order_is_judged_against_the_open():
    r = lambda n, p: [n, f"H{n}", .1, .1, p, p]; ok = lambda c: [{"amount": 25.0, "current_odds": c, "submit_result": "Success", "submit_error": "Bet has been placed."}]
    no = lambda c: [{"amount": 0.0, "current_odds": c, "submit_result": "Error", "submit_error": "Current odds is less than the notification odds."}]
    o = lambda n, lo, bets, **k: {"track": "T", "race": 1, "no": n, "horse": f"H{n}", "lo": lo, "hi": 30.5, "end": "fired", "bets": bets, **k}
    orders = [o(1, 7.0, ok(8.5)), o(2, 4.0, no(3.5)), o(3, 5.0, no(2.0)), o(4, 6.0, ok(6.5)), o(5, 3.0, []), o(9, 3.0, no(2.0))]
    day = {"sheet": {"T|1": {"track": "T", "race": 1, "runners": [r(1, 10.0), r(2, 4.2), r(3, 2.0), r(4, 5.5), r(5, 3.2)]}}, "live": {"orders": {str(i): x for i, x in enumerate(orders)}}}
    wait = dict(o(6, 2.0, [])); wait.pop("end"); day["live"]["orders"]["w"] = wait
    got = check(day); assert [x["what"] for x in got] == ["got", "missed", "right", "lucky", "missed", "no open"]
    t = totals(got); assert (t["bets"], t["better"], t["worse"]) == (2, 1, 1) and t["pays_got"] == 25 * 15 and t["pays_open"] == 25 * 15.5      # by hand: 8.5 + 6.5 against 10 + 5.5
