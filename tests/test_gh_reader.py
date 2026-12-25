"""scripts/gh_reader.py: a log unseals with the new key, and the ledger becomes the tracker's rows."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

from greyhound import sealed

spec = importlib.util.spec_from_file_location("gh_reader", Path(__file__).resolve().parents[1] / "scripts/gh_reader.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

BET = {"model": "open model", "day": "2026-12-24", "venue": "Sale", "race_no": 1, "box": "6.0", "dog": "Dog", "fair": 3.996,
       "tab_open": 4.8, "tab_at_detect": 4.8, "kelly": 0.0187, "placed": True, "start": "x"}


@pytest.mark.skipif(shutil.which("openssl") is None, reason="needs the openssl command")
def test_new_key_opens_a_log_and_is_never_replaced(tmp_path, monkeypatch):
    pub = tmp_path / "pub.pem"
    priv = R.newkey(tmp_path / "k", pub)
    lines, _ = sealed.seal(json.dumps({"ledger": [BET]}).encode(), pub)
    log = tmp_path / "log"
    log.write_text("\n".join("2026-12-24T11:00:00.0000000Z " + ln for ln in ["SEALED is a word", *lines]))
    monkeypatch.setenv("CARD_PRIV", str(priv))
    R.main(["unseal", str(log), str(tmp_path / "o.json")])
    assert json.loads((tmp_path / "o.json").read_text())["ledger"] == [BET]
    with pytest.raises(SystemExit):
        R.newkey(tmp_path / "k", pub)


def test_rows_by_result():
    won = {**BET, "settled": True, "won": True, "paid": 4.42, "ded": 0.10, "profit": 3.42, "tab_final": 3.0, "bsp": 3.4}
    gone = {**BET, "settled": True, "won": False, "refund": True, "paid": 4.8, "ded": 0.0, "profit": 0.0}
    rows = R.tracker_rows([won, gone, BET, {**BET, "placed": False}, {**won, "model": "corrected blend", "kelly": None}])
    assert R.tracker_rows([{**won, "model": "Small sheet"}]) == []             # the band sheet's bets again: not on the page
    assert [r["result"] for r in rows] == ["won", "refund", "waiting", "won"]
    assert (rows[0]["units"], rows[0]["units_won"], rows[0]["deduction_c"], rows[0]["paid_over_bsp"]) == (1.0, 3.42, 10, 1.3)
    assert rows[1]["units_won"] == 0.0 and rows[1]["paid"] is None and rows[2]["units_won"] is None and rows[3]["model"] == "Corrected blend"


def test_card_file_keeps_the_old_days_and_adds_the_new():
    base = {"venue": "Sale", "race_no": "1", "box": "6.0", "dog_name": "BIG DOG", "p_blend": 0.25, "grv_price": 3.0,
            "tab_first": 4.8, "ded": 0.1, "paid": 4.42, "best_first": 5.0, "units": 2.0, "bsp": None, "units_won": 6.84}
    led = [{**base, "variant": v, "day": d, "status": s} for v, d, s in (
        ("card", "2026-12-21", "lost"), ("card", "2026-12-23", "won"), ("card_still", "2026-12-23", "won"),
        ("corr11", "2026-12-23", "unsettled: no result yet"), ("rule", "2026-12-23", "won"))]
    old = {"way": "Card as sent", "day": "2026-12-21", "dog": "Kept", "units_won": 1.0}
    rows = R.card_rows(led, [old])
    assert rows[0] == old and len(rows) == 3
    assert (rows[1]["dog"], rows[1]["our_price"], rows[1]["still_1_3x"], rows[1]["units_won"]) == ("Big Dog", 4.0, "yes", 6.84)
    assert (rows[2]["way"], rows[2]["result"], rows[2]["units_won"]) == ("Corrected blend 1.1x", "waiting", None)


def test_a_log_with_several_days_cards_is_read_part_by_part():
    one, two = (sealed_lines(n) for n in (3, 2))
    assert R.payloads(one + two) == [one, two] and R.payloads([]) == []


def sealed_lines(n):
    return [f"SEALED {i:03d} 00000000 AAAA" for i in range(n)]
