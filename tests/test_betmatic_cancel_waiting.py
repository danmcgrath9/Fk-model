"""23 Dec 2026: 79 of 1,282 cancels came back 500 and the orders stayed live. A second pass goes only to what BetMatic
still lists as waiting, and a 5xx is tried again."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "betmatic"))
import betmatic_send as B


class Fake:
    def __init__(self, waiting, fails):
        self.waiting, self.fails, self.asked = waiting, dict(fails), []

    def get(self, path, **kw):
        return [{"id": int(i)} for i in self.waiting] + [{"id": 99, "is_canceled": True}]

    def post(self, path, body=None):
        i = path.split("/")[2]
        self.asked.append(i)
        if self.fails.get(i, 0) > 0:
            self.fails[i] -= 1
            return 500, ""
        return 200, "OK"


def run(monkeypatch, tmp_path, fake, **kw):
    f = tmp_path / "l.csv"
    f.write_text("race,number,notification_ids\n1,1,11&12\n2,3,13\n")
    monkeypatch.setattr(B, "BM", lambda: fake)
    monkeypatch.setattr(B.time, "sleep", lambda s: None)
    B.cancel(SimpleNamespace(ledger=str(f), race=None, number=None, send=True, **kw))


def test_waiting_only_touches_what_is_still_waiting(monkeypatch, tmp_path):
    f = Fake(["12", "77"], {})
    run(monkeypatch, tmp_path, f, waiting=True)
    assert f.asked == ["12"]                                  # 77 is waiting but is not this ledger's


def test_a_500_is_tried_again(monkeypatch, tmp_path, capsys):
    f = Fake([], {"12": 2, "13": 9})
    run(monkeypatch, tmp_path, f, waiting=False)
    assert f.asked == ["11"] + ["12"] * 3 + ["13"] * 4
    assert "1 NOT CANCELLED" in capsys.readouterr().out


def test_a_cancel_betmatic_does_not_answer_is_tried_again_and_the_rest_still_go(tmp_path, monkeypatch, capsys):
    # 29 Dec 2026: one read timeout ended the run with 184 of 418 orders still on
    import argparse, requests
    from betmatic import betmatic_send as B
    led = tmp_path / "l.csv"
    led.write_text("race,number,label,notification_ids\n1,1,a,11\n1,2,b,12&13\n")
    asked = []

    class Slow:
        def post(self, path, body=None):
            i = path.split("/")[2]; asked.append(i)
            if i == "13" or (i == "11" and asked.count("11") == 1):
                raise requests.exceptions.ReadTimeout("slow")
            return 200, "OK"

    monkeypatch.setattr(B, "BM", Slow); monkeypatch.setattr(B.time, "sleep", lambda s: None)
    B.cancel(argparse.Namespace(ledger=str(led), race="", number="", send=True, waiting=False))
    out = capsys.readouterr().out
    assert asked == ["11", "11", "12", "13", "13", "13", "13"]
    assert "11 200 OK" in out and "12 200 OK" in out and "1 NOT CANCELLED" in out
