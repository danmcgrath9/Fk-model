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


def test_the_states_sheets_go_as_one(tmp_path, capsys):
    a = sheet(tmp_path / "vic.csv", [("SALE", 1, 3, "A", 2), ("SALE", 1, 4, "B", 2)])
    b = sheet(tmp_path / "sa.csv", [("ANGLE PARK", 1, 3, "C", 2)])
    f, out, sent = (str(tmp_path / n) for n in ("all.csv", "out.csv", "sent.csv"))
    assert O.join(f, [f"VIC={a}", f"SA={b}", f"TAS={tmp_path / 'none.csv'}"]) == 0
    assert "TAS: no sheet that day" in capsys.readouterr().out
    assert O.pick(f, sent, out) == 0 and [r["horse"] for r in O.read(out)] == ["A", "B", "C"]
    O.mark(b, sent)                                            # SA went earlier: only Victoria is left
    assert O.pick(f, sent, out) == 0 and races(out) == [("SALE", "1")]
    assert O.join(f, [f"TAS={tmp_path / 'none.csv'}"]) == 1
    (tmp_path / "odd.csv").write_text("date,venue\n")
    assert O.join(f, [f"VIC={a}", f"WA={tmp_path / 'odd.csv'}"]) == 1


def test_a_live_send_waits_for_the_horses_and_takes_approved_states_only():
    import yaml
    from pathlib import Path
    d = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/gh-betmatic-sheet.yml").read_text())
    run = d["jobs"]["run"]
    assert "environment" not in d["jobs"]["wait"] and run["concurrency"]["cancel-in-progress"] is False
    names = [s.get("name", "") for s in run["steps"]]
    assert names.index("Real orders go from main only") < names.index("One BetMatic job at a time") < names.index("BetMatic (counts only)")
    assert any("VIC|SA|WA|TAS)" in s.get("run", "") for s in run["steps"])
    assert d[True]["workflow_dispatch"]["inputs"]["dry_run"]["default"] == "yes"


def test_a_later_day_sends_only_the_races_that_are_ready(tmp_path, capsys):
    cols = ["date", "venue", "race", "number", "horse", "stake_units", "min_odds", "max_odds", "bet"]
    sheet, sent, out, ok = (tmp_path / n for n in ("s.csv", "sent.csv", "o.csv", "ready.csv"))
    row = lambda v, r: ["2026-12-28", v, r, "1", "DOG", "1", "2", "3", "WIN"]                       # noqa: E731
    sheet.write_text("\n".join(",".join(x) for x in [cols, row("SHEPPARTON", "1"), row("SHEPPARTON", "2"), row("BALLARAT", "1")]) + "\n")
    ok.write_text("date,venue,race\n2026-12-28,SHEPPARTON,1\n2026-12-28,SHEPPARTON,2\n")
    sent.write_text("date,venue,race,sent_at\n2026-12-28,SHEPPARTON,2,x\n")
    assert O.pick(str(sheet), str(sent), str(out), ready=[str(ok), str(tmp_path / "none.csv")]) == 0
    assert [(r["venue"], r["race"]) for r in O.read(str(out))] == [("SHEPPARTON", "1")]
    assert "1 races not ready yet, left for a later night: BALLARAT" in capsys.readouterr().out
    assert O.pick(str(sheet), str(sent), str(out), ready=[str(tmp_path / "none.csv")]) == 3          # no list = nothing goes early


def test_the_first_day_goes_whole_and_later_days_only_when_ready():
    wf = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github/workflows/gh-betmatic-sheet.yml")).read()
    loop = wf[wf.index("for i in $(seq 0"):wf.index("cancel|cancel-waiting)")]
    assert '[ "$i" = 0 ] || READY="--ready ' in loop and "$READY" in loop and "exit 0" not in loop
    assert loop.index("python betmatic/open_now.py") < loop.index("sheet_once.py pick") < loop.index("betmatic_send.py send")


def test_perths_late_dogs_are_found_on_the_day_they_belong_to(tmp_path, monkeypatch, capsys):
    """Mandurah R10 of Tuesday jumps at 12:02am Wednesday: the order is dated Tuesday."""
    def entry(n, start, dog):
        return {"code": "Greyhounds", "name": "MANDURAH", "event_number": n, "startTime": start, "runners": "1,2", "runner_names": f"{dog}#&#OTHER"}

    class BM:
        def get_all(self, path, **k):
            return [entry(9, "2026-12-29T23:47:00+11:00", "A"), entry(10, "2026-12-29T00:02:00+11:00", "MONDAYS DOG"),
                    entry(10, "2026-12-30T00:02:00+11:00", "B")] if path == "/competition/namecodes/" else []
    monkeypatch.setattr(S, "BM", BM)
    monkeypatch.setattr(S, "sessions", lambda bm: [{"id": 1, "bookie": "TAB", "bot_running": True, "balance": 100}])
    monkeypatch.setattr(S, "readiness", lambda bm: {"bot_session_running": 1, "accounts_running": 1})
    monkeypatch.setattr(S, "bookie_id", lambda bm, name: 1)
    f = tmp_path / "o.csv"
    with open(f, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(COLS)
        w.writerows([["2026-12-29", "MANDURAH", r, 1, d, 1.0, 2.0, 3.0, "WIN"] for r, d in ((9, "A"), (10, "B"))])
    S.send(types.SimpleNamespace(orders=str(f), code="Greyhounds", unit=8.0, session="running", bookie="TAB", attempts=60, now=False, send=False))
    out = capsys.readouterr().out
    assert "dry run, would send: 2" in out and "2026-12-30T00:02:00+11:00" in out and "skipped" not in out
    late = entry(1, "2026-12-30T00:02:00+11:00", "B")
    assert S.race_day(late, "Greyhounds") == "2026-12-29" and S.race_day(late, "Harness") == S.race_day(late, "Galloping") == "2026-12-30"


def test_a_send_waits_for_betmatic_to_answer_and_gives_up_in_the_end(monkeypatch, capsys):
    tries, clock = [], [0.0]
    monkeypatch.setattr(O.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(O.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))

    def connect(addr, timeout):
        tries.append(addr)
        if len(tries) < 4:
            raise O.socket.gaierror(-5, "No address associated with hostname")
        return types.SimpleNamespace(close=lambda: None)
    monkeypatch.setattr(O.socket, "create_connection", connect)
    assert O.answers(20) == 0 and len(tries) == 4 and clock[0] == 60
    assert "answered after 3 missed tries" in capsys.readouterr().out

    def never(addr, timeout):
        raise TimeoutError
    monkeypatch.setattr(O.socket, "create_connection", never)
    clock[0] = 0.0
    assert O.answers(20) == 1 and clock[0] == 1200
    assert "nothing sent" in capsys.readouterr().out


def test_the_wait_comes_before_the_look_at_tabs_prices():
    yml = open(os.path.join(ROOT, ".github", "workflows", "gh-betmatic-sheet.yml")).read()
    send = yml[yml.index("            send)"):]
    assert send.index("sheet_once.py answers") < send.index("open_now.py") < send.index("betmatic_send.py send")
