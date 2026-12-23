"""Each race on the band sheet goes to BetMatic once: the record, the sheet that stays as sent, BetMatic's own check."""
import csv
import os
import sys
import types

import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "betmatic"), os.path.join(ROOT, "research", "greyhound")]
import betmatic_send as S   # noqa: E402
import sheet_once as O      # noqa: E402
import topaz_sheet as T     # noqa: E402

COLS = ["date", "venue", "race", "number", "horse", "stake_units", "min_odds", "max_odds", "bet"]


def sheet(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(["2026-12-24", v, r, n, h, 1.0, lo, lo + 1, "WIN"] for v, r, n, h, lo in rows)
    return str(path)


def races(path):
    return sorted({(o["venue"], o["race"]) for o in csv.DictReader(open(path))})


def test_a_race_sent_once_is_left_out_of_every_later_sheet(tmp_path):
    sent, out = str(tmp_path / "sent.csv"), str(tmp_path / "out.csv")
    early = sheet(tmp_path / "a.csv", [("SANDOWN PARK", 1, 3, "A", 2), ("SANDOWN PARK", 2, 4, "B", 2)])
    assert O.pick(early, sent, out) == 0 and O.mark(out, sent) == 0
    # priced again later: Sandown's race 1 now backs another dog at other prices, and Shepparton is on the sheet
    late = sheet(tmp_path / "b.csv", [("SANDOWN PARK", 1, 7, "Z", 5), ("Sandown Park", 2, 4, "B", 2),
                                      ("SHEPPARTON", 1, 1, "C", 2)])
    assert O.pick(late, sent, out) == 0 and races(out) == [("SHEPPARTON", "1")]
    O.mark(out, sent)
    assert O.pick(late, sent, out) == 3                     # nothing left


def test_a_cancelled_day_goes_once_more_only_when_nothing_is_waiting(tmp_path):
    sent, out, led, ids = (str(tmp_path / n) for n in ("sent.csv", "out.csv", "x-ledger.csv", "ids.txt"))
    f = sheet(tmp_path / "a.csv", [("SALE", 1, 3, "A", 2), ("SALE", 2, 4, "B", 2)])
    assert O.pick(f, sent, out) == 0 and O.mark(out, sent) == 0
    with open(led, "w") as fh:
        fh.write("label,race,notification_ids\na,1,11&12\nb,2,13\n")
    with open(ids, "w") as fh:
        fh.write("99\n12\n")                               # someone else's order, and one of ours
    assert O.release(sent, [led], ids) == 1 and O.pick(f, sent, out) == 3
    with open(ids, "w") as fh:
        fh.write("99\n")
    assert O.release(sent, [led], ids) == 0 and O.pick(f, sent, out) == 0
    assert races(out) == [("SALE", "1"), ("SALE", "2")]
    assert O.release(sent, [str(tmp_path / "none.csv")], ids) == 1   # no ledger: nothing to go on


def test_only_the_named_meetings_go(tmp_path):
    out = str(tmp_path / "out.csv")
    f = sheet(tmp_path / "a.csv", [("THE MEADOWS", 1, 3, "A", 2), ("CRANBOURNE", 1, 4, "B", 2)])
    assert O.pick(f, str(tmp_path / "none.csv"), out, "the meadows") == 0 and races(out) == [("THE MEADOWS", "1")]


def test_a_sent_race_stays_on_the_sheet_as_it_was_sent():
    col = ["day", "race_key", "venue", "race_no", "box", "dog_name", "dog", "low", "high", "stake", "made_at"]
    old = pd.DataFrame([["d", "k1", "Sandown Park", "1", "3", "A", "1", 2.0, 3.0, 0.01, "early"],
                        ["d", "k2", "Shepparton", "1", "2", "B", "2", 2.0, 3.0, 0.01, "early"]], columns=col)
    new = pd.DataFrame([["d", "k1", "Sandown Park", "1", "7", "Z", "9", 5.0, 6.0, 0.02, "late"],
                        ["d", "k2", "Shepparton", "1", "2", "B", "2", 2.5, 3.5, 0.01, "late"]], columns=col)
    k = T.keep_sent(new, old, {("SANDOWN PARK", "1")})
    assert k[["venue", "dog_name", "low", "made_at"]].values.tolist() == [["Sandown Park", "A", 2.0, "early"],
                                                                          ["Shepparton", "B", 2.5, "late"]]
    assert T.keep_sent(new, old, set()) is new and T.keep_sent(new, pd.DataFrame(), {("X", "1")}) is new


def test_betmatic_is_asked_too_on_every_box():
    live = {"gh-2026-12-24-sandownpark-r1-n3-s1": False, "gh-2026-12-24-shepparton-r1-n2-s1": True}   # label: cancelled

    def get(path, label=None, **kw):
        return {"results": [{"label": label, "is_canceled": live[label]}] if label in live else []}
    rows = [{"date": "2026-12-24", "venue": v, "race": "1", "number": "7"} for v in ("SANDOWN PARK", "SHEPPARTON")]
    got = S.races_on_betmatic(types.SimpleNamespace(get=get), rows, "Greyhounds")
    assert got == {("2026-12-24", "SANDOWN PARK", "1")}       # another dog's order there; the cancelled one does not count


@pytest.mark.parametrize("ours, theirs", [("Meadows (MEP)", "The Meadows"), ("The Meadows", "MEADOWS"),
                                          ("Sandown (SAP)", "Sandown"), ("Sandown Park", "SANDOWN PARK")])
def test_a_midweek_meetings_code_does_not_hide_the_track(ours, theirs):
    assert S.vnorm(ours) == S.vnorm(theirs)
