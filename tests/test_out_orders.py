import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "betmatic"), str(ROOT)]
import out_orders as O                     # noqa: E402
from greyhound import betwatch as B        # noqa: E402

COL = ["label", "race", "number", "horse", "min_odds", "max_odds", "stake", "notification_ids", "message"]


def order(venue, race, number, step, horse, ids):
    return dict(zip(COL, [f"gh-2026-12-28-{venue}-r{race}-n{number}-s{step}", str(race), str(number), horse, "2", "3", "5", ids, "OK"]))


def feed(number, out, dogs, tab=False):
    return {"number": number, "runners": [{"name": d, "scratched": "2026-12-27T05:21:00Z" if d in out else None,
                                           "books": {"Tab": {"flucs": [[3.0, "2026-12-27T04:33:55Z"]] if tab else []}}} for d in dogs]}


def run(monkeypatch, tmp_path, ledger, answer):
    f, out = tmp_path / "l.csv", tmp_path / "o.csv"
    out.unlink(missing_ok=True)
    with open(f, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COL); w.writeheader(); w.writerows(ledger)
    monkeypatch.setattr(B, "_session", lambda: None); monkeypatch.setattr(B, "compact", lambda r: r)
    monkeypatch.setattr(B, "fetch_day", answer)
    monkeypatch.setattr(sys, "argv", ["x", str(f), str(out), "--day", "2026-12-28", "--states", "VIC", "SA"])
    return O.main(), (list(csv.DictReader(open(out))) if out.exists() else [])


def test_only_the_orders_on_scratched_dogs_come_out(monkeypatch, tmp_path, capsys):
    ledger = [order("mountgambier", 4, 4, 1, "Got To", "11&12"), order("mountgambier", 4, 4, 2, "Got To", "13"), order("mountgambier", 4, 5, 1, "Mate", "14"),
              order("mountgambier", 4, 6, 1, "Never Sent", ""), order("sale", 2, 1, 1, "Early", "15"), order("gawler", 1, 1, 1, "Nobody", "16")]
    races = [feed(4, {"GOT TO", "Never Sent"}, ["GOT TO", "Mate", "Never Sent"]), feed(2, {"Early"}, ["Early", "X"], tab=True)]
    rc, out = run(monkeypatch, tmp_path, ledger, lambda s, d, locations=(): races)
    assert rc == 0 and out == ledger[:2]
    said = capsys.readouterr().out
    assert "3 orders on 1 scratched" not in said and "2 orders on 1 scratched dog(s)" in said and "1 already priced" in said and "GOT" not in said.upper()


def test_nothing_comes_out_when_no_one_is_scratched_or_the_feed_is_silent(monkeypatch, tmp_path):
    ledger = [order("sale", 2, 1, 1, "Early", "15")]
    assert run(monkeypatch, tmp_path, ledger, lambda s, d, locations=(): [feed(2, set(), ["Early", "X"])]) == (3, [])
    assert run(monkeypatch, tmp_path, ledger, lambda s, d, locations=(): []) == (3, [])

    def broken(*a, **k):
        raise B.BetwatchError("gave up")
    assert run(monkeypatch, tmp_path, ledger, broken) == (1, [])


def test_the_workflow_cancels_only_that_file():
    wf = (ROOT / ".github/workflows/gh-betmatic-sheet.yml").read_text()
    a = wf[wf.index("            cancel-scratched)"):wf.index("            release)")]
    assert a.count("betmatic_send.py cancel") == 1 and 'cancel "$RUNNER_TEMP/out.csv" $SEND' in a
