import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "betmatic"), str(ROOT)]
import again as A                          # noqa: E402
from sheet_once import FIELDS, read        # noqa: E402

D = "2026-12-29"


def order(i, venue, r, n, s, horse="Dog", **k):
    return {"id": i, "label": f"gh-{D}-{venue}-r{r}-n{n}-s{s}", "is_canceled": False, "triggered_at": None, "horse": f"{horse} {n}", **k}


class BM:
    """BetMatic: cancels mark the order, except the ones it refuses."""
    def __init__(self, orders, bets=(), refuse=()):
        self.o, self.b, self.refuse, self.asked = orders, list(bets), set(refuse), []

    def get_all(self, path, **k):
        assert k["code"] == "Greyhounds" and k["date_from"] == "2026-12-24"
        return [dict(x) for x in (self.o if path == "/notification/" else self.b)]

    def post(self, path, body=None):
        i = int(path.split("/")[2]); self.asked.append(i)
        if i in self.refuse:
            return 500, {}
        next(x for x in self.o if x["id"] == i)["is_canceled"] = True
        return 200, {}


def setup(tmp_path, races, orders):
    f = tmp_path / "sent.csv"
    with open(f, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows([dict(zip(FIELDS, (D, v, r, "x"))) for v, r in races])
    return str(f), [{"label": o["label"], "horse": o["horse"], "notification_ids": str(o["id"])} for o in orders]


def runners(number, dogs, tab):
    return {"number": number, "runners": [{"name": d, "scratched": None, "books": {"Tab": {"flucs": [[3.0, "2026-12-28T04:33:55Z"]] if tab else []}}} for d in dogs]}


def left(f):
    return [(o["venue"], o["race"]) for o in read(f)]


RACES = [("SANDOWN PARK", "1"), ("SANDOWN PARK", "11"), ("GAWLER", "2"), ("GAWLER", "3"), ("GAWLER", "4")]


def orders():
    return [order(1, "sandownpark", 1, 3, 1), order(2, "sandownpark", 1, 3, 2), order(3, "sandownpark", 11, 4, 1), order(4, "gawler", 2, 5, 1, "Open"), order(5, "gawler", 2, 6, 1, "Open"),
            order(6, "gawler", 3, 1, 1, triggered_at="2026-12-28T05:00:00Z"), order(7, "gawler", 3, 2, 1), order(8, "gawler", 4, 1, 1)]


def test_only_waiting_races_are_cancelled_and_let_go_again(tmp_path, capsys):
    o = orders(); f, led = setup(tmp_path, RACES, o)
    bm = BM(o, [{"label": f"gh-{D}-gawler-r4-n1-s1"}])
    feed = lambda: [runners(2, ["Open 5", "Open 6"], True)]
    assert A.swap(bm, f, led, D, feed, False) == 0 and bm.asked == [] and len(left(f)) == 5      # a dry run changes nothing
    assert A.swap(bm, f, led, D, feed, True) == 0
    assert bm.asked == [1, 2, 3]                                 # not the race TAB priced, the one that fired, or the one with a bet
    assert left(f) == [("GAWLER", "2"), ("GAWLER", "3"), ("GAWLER", "4")]
    said = capsys.readouterr().out
    assert "3 waiting orders to cancel" in said and "2 races may be sent once more, 3 left as they are" in said and "Dog" not in said and "Open 5" not in said


def test_a_race_with_one_order_still_on_is_never_sent_again(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(A.time, "sleep", lambda s: None)
    o = orders()[:3]; f, led = setup(tmp_path, RACES[:2], o)
    assert A.swap(BM(o, refuse=[2]), f, led, D, lambda: [], True) == 1
    assert left(f) == [("SANDOWN PARK", "1")] and "1 DID NOT COME CLEAR" in capsys.readouterr().out


def test_an_order_betmatic_does_not_list_or_that_fires_midway_holds_the_race(tmp_path):
    o = orders()[:3]; f, led = setup(tmp_path, RACES[:2], o)
    bm = BM(o[1:]); assert A.swap(bm, f, led, D, lambda: [], True) == 0 and bm.asked == [3] and left(f) == [("SANDOWN PARK", "1")]
    o = orders()[:3]; f, led = setup(tmp_path, RACES[:2], o); bm = BM(o); post = bm.post
    def fire(path, body=None):
        o[1]["triggered_at"] = "2026-12-28T14:00:00Z"            # TAB opens race 1 while its first order is being cancelled
        return post(path)
    bm.post = fire
    assert A.swap(bm, f, led, D, lambda: [], True) == 1 and left(f) == [("SANDOWN PARK", "1")]


def test_a_second_run_finishes_what_the_first_left(tmp_path, monkeypatch):
    monkeypatch.setattr(A.time, "sleep", lambda s: None)
    o = orders()[:3]; f, led = setup(tmp_path, RACES[:2], o); bm = BM(o, refuse=[2]); A.swap(bm, f, led, D, lambda: [], True)
    bm.refuse = set(); assert A.swap(bm, f, led, D, lambda: [], True) == 0 and left(f) == []
