import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "betmatic"), str(ROOT)]
import open_now as O                       # noqa: E402
from greyhound import betwatch as B        # noqa: E402

COL = ["date", "venue", "race", "number", "horse", "stake_units", "min_odds", "max_odds", "bet"]


def feed(track, n, dogs, tab):
    return {"track": track, "number": n, "runners": [{"name": d, "emergency": False, "books": {"Tab": {"flucs": [[3.0, "2026-12-24T04:33:55Z"]] if tab else []}}} for d in dogs]}


def rows(*races):
    return [dict(zip(COL, ["2026-12-27", v, str(r), "1", d, "1", "2", "3", "WIN"])) for v, r, dogs in races for d in dogs]


def test_a_priced_race_is_found_by_its_dogs():
    sheet = rows(("SALE (SLE)", 4, ["Boom Bam", "Xara's Jai"]), ("HEALESVILLE", 4, ["Other"]), ("GAWLER", 1, ["Nobody"]))
    got = O.opened(sheet, [feed("Sale", 4, ["BOOM BAM", "XARAS JAI", "Z"], True), feed("Healesville", 4, ["Other"], False)])
    assert got == ({("2026-12-27", "SALE (SLE)", "4")}, {("2026-12-27", "GAWLER", "1")})


def test_a_reserve_in_an_open_race_does_not_stop_its_own():
    sheet = rows(("SALE", 9, ["Spare", "Mate"]), ("SALE", 8, ["Spare"]))
    got, _ = O.opened(sheet, [feed("Sale", 4, ["Spare", "A"], True), feed("Sale", 9, ["Spare", "Mate"], False), feed("Sale", 8, ["Spare"], False)])
    assert got == set()


def run(monkeypatch, tmp_path, sheet, answer):
    f, out = tmp_path / "s.csv", tmp_path / "o.csv"
    with open(f, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COL); w.writeheader(); w.writerows(sheet)
    monkeypatch.setattr(B, "_session", lambda: None); monkeypatch.setattr(B, "compact", lambda r: r)
    monkeypatch.setattr(B, "fetch_day", answer)
    monkeypatch.setattr(sys, "argv", ["x", str(f), str(out), "--day", "2026-12-27", "--states", "VIC", "SA"])
    return O.main(), (list(csv.DictReader(open(out))) if out.exists() else [])


def test_nothing_goes_when_the_feed_is_silent(monkeypatch, tmp_path):
    sheet = rows(("SALE", 4, ["A"]), ("SALE", 5, ["B"]))

    def broken(*a, **k):
        raise B.BetwatchError("gave up")
    assert run(monkeypatch, tmp_path, sheet, broken) == (1, [])
    assert run(monkeypatch, tmp_path, sheet, lambda *a, **k: []) == (1, [])


def test_the_rest_of_the_sheet_goes_as_it_was(monkeypatch, tmp_path):
    sheet = rows(("SALE", 4, ["A"]), ("SALE", 5, ["B", "C"]))
    asked = []

    def day(s, d, locations=()):
        asked.append((d, locations))
        return [feed("Sale", 4, ["A"], True), feed("Sale", 5, ["B", "C"], False)]
    assert run(monkeypatch, tmp_path, sheet, day) == (0, sheet[1:]) and asked == [("2026-12-27", ("VIC", "SA"))]
    assert run(monkeypatch, tmp_path, sheet[:1], day)[0] == 3


def test_orders_on_a_scratched_dog_are_left_out(monkeypatch, tmp_path, capsys):
    sheet = rows(("MOUNT GAMBIER", 4, ["Got To", "Got To", "Mate"]), ("MOUNT GAMBIER", 5, ["Got To", "Pal"]), ("GAWLER", 1, ["Got To"]))
    a, b = feed("Mount Gambier", 4, ["Got To", "Mate", "X"], False), feed("Mount Gambier", 5, ["GOT TO", "Pal"], False)
    a["runners"][0]["scratched"] = "2026-12-26T05:21:00Z"
    b["runners"][1]["scratched"] = None
    rc, out = run(monkeypatch, tmp_path, sheet, lambda *x, **k: [a, b])
    # the same name is a runner in race 5, and at Gawler (not listed) its race number matches neither, so both stay
    assert rc == 0 and [(o["venue"], o["race"], o["horse"]) for o in out] == [("MOUNT GAMBIER", "4", "Mate"), ("MOUNT GAMBIER", "5", "Got To"),
                                                                              ("MOUNT GAMBIER", "5", "Pal"), ("GAWLER", "1", "Got To")]
    said = capsys.readouterr().out
    assert "2 orders on 1 scratched dog(s) are left out" in said and "GOT TO" not in said.upper()


def test_a_live_send_goes_through_the_block():
    wf = (ROOT / ".github/workflows/gh-betmatic-sheet.yml").read_text()
    assert "--attempts 8 --session running" in wf          # 60 tries on one dead order held the shared session for 95 seconds
    assert wf.index("open_now.py \"$F\"") < wf.index("sheet_once.py pick") < wf.index("betmatic_send.py send") and "BETWATCH_API_KEY: ${{ secrets" in wf


def test_a_later_day_with_nothing_listed_goes_only_if_the_feed_is_alive(monkeypatch, tmp_path):
    sheet = rows(("SALE", 4, ["A"]))
    for r in sheet:
        r["date"] = "2099-01-01"
    f, out = tmp_path / "s.csv", tmp_path / "o.csv"
    with open(f, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COL); w.writeheader(); w.writerows(sheet)
    monkeypatch.setattr(B, "_session", lambda: None); monkeypatch.setattr(B, "compact", lambda r: r)
    monkeypatch.setattr(sys, "argv", ["x", str(f), str(out), "--day", "2099-01-01", "--states", "VIC"])
    monkeypatch.setattr(B, "fetch_day", lambda s, d, locations=(): [])
    assert O.main() == 1 and not out.exists()
    monkeypatch.setattr(B, "fetch_day", lambda s, d, locations=(): [] if d == "2099-01-01" else [feed("Sale", 1, ["Z"], True)])
    assert O.main() == 0 and list(csv.DictReader(open(out))) == sheet
