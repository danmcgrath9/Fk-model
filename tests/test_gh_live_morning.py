import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gh_live_morning as G                # noqa: E402

SENT = datetime(2026, 12, 27, 3, tzinfo=G.MEL)


def dog(n, name, tab=None, out=None, res=False):
    return {"n": n, "box": n, "dog": name, "res": res, "out": out, "tab_open": [tab, "x"] if tab else None, "Tab": [tab, "x"]}


def feed(at="2026-12-27T08:00:00+11:00", small=()):
    return {"at": at, "small": list(small), "races": [
        {"track": "Mount Gambier", "race": 2, "start": "2026-12-27T02:10:00Z", "dogs": [dog(1, "Late One", 4.0), dog(2, "B", 3.0), dog(3, "C", 9.0)]},
        {"track": "Healesville", "race": 5, "start": "2026-12-27T01:40:00Z", "dogs": [dog(4, "First Up", 2.5), dog(5, "D"), dog(6, "E")]}]}


def rec(venue, race, n, amount, odds, took=True, why="", at="2026-12-27T08:01:02"):
    return {"venue": venue, "race": race, "n": n, "s": 1, "took": took, "amount": amount, "odds": odds, "at": at, "why": why}


def fired(venue, race, box, name, opened, placed=True):
    return {"venue": venue, "race_no": race, "box": float(box), "dog": name, "tab_open": 4.0, "tab_open_at": opened, "placed": placed, "kelly": .0187}


def test_a_dogs_orders_are_added_up_and_said_once():
    seen, races = {"dogs": {}, "why": []}, G.card(feed())
    got = [rec("mount-gambier", 2, 1, "6", "4.0"), rec("mount-gambier", 2, 1, "3", "4.6"), rec("mount-gambier", 2, 2, "5", None, False, "Less than 3.5")]
    a = G.new_bets(got, seen, races)
    assert a[0] == "TAKEN: Mount Gambier R2, 1 Late One, price $4.20, total $9 in 2 orders, jumps 1:10pm" and a[1].startswith("REFUSED") and len(a) == 2
    assert G.new_bets(got + [rec("mount-gambier", 2, 2, "5", None, False, "Less than 9.1")], seen, races) == []
    assert G.new_bets(got + [rec("mount-gambier", 2, 1, "6", "4.2")], seen, races)[0].startswith("MORE ON: Mount Gambier R2, 1 Late One, price $4.20, total $15")


def test_a_race_priced_before_the_send_is_not_looked_for():
    seen = {"fired": {}, "open": 0, "told": []}
    small = [fired("Mount Gambier", 2, 1, "LATE ONE", "2026-12-26T20:55:00Z"), fired("Healesville", 5, 4, "FIRST UP", "2026-12-26T15:59:00Z"),
             fired("Healesville", 5, 5, "D", "2026-12-26T20:55:00Z", False)]
    a = G.new_open(feed(small=small), seen, {}, 15.0, SENT)
    assert a[0] == "OPEN: TAB has 1 of 2 races priced at 8:00am"
    assert a[1].endswith("1.00u, $15") and a[2].endswith("never sent") and a[3].endswith("never sent")
    assert G.new_open(feed("2026-12-27T08:02:00+11:00", small), seen, {}, 15.0, SENT) == []
    assert G.new_open(feed("2026-12-27T08:03:30+11:00", small), seen, {}, 15.0, SENT) == ["NOT TAKEN after 3 minutes: mountgambier|2|1 LATE ONE at $4.0"]


def test_the_picture_holds_only_what_tab_took_in_race_order():
    got = G.rows([rec("mount-gambier", 2, 1, "9", "3.8"), rec("healesville", 5, 4, "15", "2.6"), rec("healesville", 5, 5, "9", None, False)], feed())
    assert [(r[1], r[2], r[3], r[5], r[6], r[7], r[8]) for r in got] == [("Healesville", 5, "First Up", "$2.60", "now $2.50", 15.0, False), ("Mount Gambier", 2, "Late One", "$3.80", "now $4", 9.0, True)]
