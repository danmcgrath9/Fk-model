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


def test_a_race_sent_a_day_early_is_ours_when_tab_opens_it_the_afternoon_before():
    small = [{**fired("Mount Gambier", 2, 1, "LATE ONE", "2026-12-26T06:00:00Z"), "sheet_at": made} for made in
             ("2026-12-25T12:10:00+00:00", "2026-12-26T12:10:00+00:00")]                  # made 11:10pm Friday, and Saturday
    assert [G.went(r, SENT).day for r in small] == [26, 27] and G.went(fired("x", 1, 1, "y", None), SENT) == SENT
    for r, end in zip(small, ("$15", "never sent")):                                     # TAB opened it 5pm Saturday
        assert G.new_open(feed(small=[r]), {"fired": {}, "open": 1, "told": []}, {}, 15.0, SENT)[-1].endswith(end)


def test_a_bet_taken_before_race_day_says_when():
    a = G.new_bets([rec("mount-gambier", 2, 1, "6", "4.0", at="2026-12-26T17:01:02")], {"dogs": {}, "why": []}, G.card(feed()), "2026-12-27")
    assert a[0].endswith("jumps 1:10pm, TAKEN EARLIER, 2026-12-26 17:01")


def test_later_looks_at_the_days_after_and_says_each_dog_once(monkeypatch, tmp_path, capsys):
    asked = []

    def run(wf, inputs, allow):
        asked.append((wf, inputs["day"]))
        return feed() if wf == "gh-sheet-now.yml" else {"records": [rec("mount-gambier", 2, 1, "6", "4.0")] if inputs["day"] == "2026-12-27" else []}
    monkeypatch.setattr(G, "run", run)
    a = type("A", (), {"dir": str(tmp_path), "day": "2026-12-26", "days": 2})
    G.later(a)
    assert "2026-12-27: TAKEN: Mount Gambier R2, 1 Late One" in capsys.readouterr().out
    assert asked == [("gh-taken.yml", "2026-12-27"), ("gh-sheet-now.yml", "2026-12-27"), ("gh-taken.yml", "2026-12-28")]
    G.later(a)
    assert capsys.readouterr().out.startswith("0 new lines") and len(asked) == 5


def test_a_track_has_one_name_and_races_13_and_on_are_found():
    f = feed(); f["races"] += [{"track": "Sandown Park", "race": 6, "start": "2026-12-27T09:50:00Z", "dogs": [dog(3, "Lulu", 10.0), dog(4, "F", 3.0), dog(5, "G", 3.0)]},
                               {"track": "Shepparton Extra", "race": 2, "start": "2026-12-27T03:27:00Z", "dogs": [dog(2, "Wally", 5.0)]}]
    seen = {"dogs": {}, "why": []}
    a = G.new_bets([rec("sandown(sap)", 6, 3, "6", "8.5"), rec("shepparton", 14, 2, "4", "5.0")], seen, G.card(f))
    assert a == ["TAKEN: Sandown Park R6, 3 Lulu, price $8.50, total $6 in 1 orders, jumps 8:50pm", "TAKEN: Shepparton R14, 2 Wally, price $5.00, total $4 in 1 orders, jumps 2:27pm"]
    small = [fired("Sandown Park", "6", 3, "LULU", "2026-12-26T20:55:00Z"), fired("Shepparton Extra", "2", 2, "WALLY", "2026-12-26T20:55:00Z")]
    st = {"fired": {}, "open": 3, "told": []}
    G.new_open({**f, "small": small}, st, seen["dogs"], 15.0, SENT)
    assert set(st["fired"]) == set(seen["dogs"]) == {"sandown|6|3", "shepparton|14|2"}      # neither is called missed
    assert [r[1:3] for r in G.rows([rec("sandown(sap)", 6, 3, "6", "8.5"), rec("shepparton", 14, 2, "4", "5.0")], f)] == [("Shepparton", 14), ("Sandown Park", 6)]
    assert G.key("Meadows (MEP)") == G.key("The Meadows") and G.key("Angle Park") == G.key("angle-park")


def test_betmatics_own_result_is_the_result():
    done = lambda r, status, profit: {**r, "status": status, "profit": profit}
    f = feed()
    won = [done(rec("mount-gambier", 2, 1, "10", "4.0"), "Won", "29.20"), done(rec("mount-gambier", 2, 1, "5", "4.0"), "Won", "14.6")]   # as BetMatic has it, 2% already off
    lost, back = done(rec("healesville", 5, 4, "8", "2.5"), "Lost", -8), done(rec("healesville", 5, 5, "6", "9.0"), "Refund", 0)
    won = [{**r, "deduction": d} for r, d in zip(won, ("2.000%", 2.0))]
    wait, no = done(rec("healesville", 5, 6, "4", "9.0"), "", None), done(rec("mount-gambier", 2, 3, "4", None, False, "x"), "", None)
    rs = G.settled(won + [lost, back, wait, no], f)
    assert [(r["dog"], r["status"], r["profit"], r["ded"]) for r in rs] == [("D", "Refund", 0.0, None), ("E", "waiting", None, None), ("First Up", "Lost", -8.0, None), ("Late One", "Won", 43.8, .02)]
    a = G.result_lines(rs)
    assert a[4] == "| Mount Gambier | R2 | 1 | Late One | $15 | $4.00 | 2% | Won | +$43.80 |"
    assert a[5] == "3 bets, 2 settled, 1 won, $23 staked on the settled, net +$35.80" and a[6] == "REFUND: Healesville R5 D $6" and a[7].startswith("NOT SETTLED YET: Healesville R5 E")
    assert G.settled([won[0], {**won[1], "status": "Lost", "profit": -5}], f)[0]["status"] == "check" and G.result_lines([]) == ["no bets"]
    plain = [{**r, "deduction": "0%", "profit": p} for r, p in zip(won, ("30.00", "15"))]        # its record of a bet with none
    out = next(x for q in f["races"] if q["track"] == "Mount Gambier" and q["race"] == 2 for x in q["dogs"] if x["n"] != 1)
    out["tab_open"], out["out"] = out.get("tab_open") or [5.0, "2026-12-26T20:00:00Z"], "2099-01-01T00:00:00Z"
    b = G.result_lines(G.settled(plain, f))
    assert b[-1] == f"CHECK THE PAYOUT ON TAB: Mount Gambier R2 Late One won $45.00 at the full price, but {out['dog']} came out after the bet"
    out["out"] = "2020-01-01T00:00:00Z"
    assert not any("CHECK" in x for x in G.result_lines(G.settled(plain, f)))         # out before the bet: no deduction to look for
