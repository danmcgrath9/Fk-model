"""A harness card without Betfair ids must still find each horse's past runs (Test 28, 24 Dec 2026)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
pytest.importorskip("lightgbm")
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research/harness"))
from bw_fast import by_name, hkey, known

T = lambda d: pd.Timestamp(d, tz="UTC")
HIST = pd.DataFrame({"horse_name": ["AAA", "AAA", "BBB", "CCC", None], "horse_bw": [5, 7, 9, np.nan, 11],
                     "bw_start": [T("2024-01-01"), T("2026-01-01"), T("2025-01-01"), T("2025-01-01"), T("2025-01-01")]})


def test_blank_id_is_found_by_name_newest_horse_first():
    card = pd.DataFrame({"horse_name": ["AAA", "BBB", "CCC", "NEW"], "horse_bw": [None, np.nan, np.nan, np.nan]})
    assert list(hkey(known(card, by_name(HIST)))) == ["id7", "id9", "nmCCC", "nmNEW"]


def test_an_id_on_the_card_is_never_replaced():
    card = pd.DataFrame({"horse_name": ["AAA", "BBB"], "horse_bw": [5, 9]})
    assert list(hkey(known(card, by_name(HIST)))) == ["id5", "id9"]


def test_horse_key_by_id_or_by_name(monkeypatch):
    b = pd.DataFrame({"horse_name": ["AAA", "BBB", None], "horse_bw": [5, np.nan, 7]})
    monkeypatch.delenv("HARNESS_KEY", raising=False); assert list(hkey(b)) == ["id5", "nmBBB", "id7"]
    monkeypatch.setenv("HARNESS_KEY", "name"); assert list(hkey(b)) == ["nmAAA", "nmBBB", "id7"]


def test_minimum_bet_moments():
    """10:01am on the race's Sydney day, an hour out, and nothing before TAB is up or too near the start."""
    from bw_mbl import moments
    s = lambda t: pd.Timestamp(t, tz="Australia/Sydney").timestamp()
    m = moments(s("2026-12-24 09:00"), s("2026-12-24 18:30")); assert m["ten"] == s("2026-12-24 10:01") and m["hour"] == s("2026-12-24 17:31")
    assert moments(s("2026-12-24 11:00"), s("2026-12-24 18:30"))["ten"] is None and moments(s("2026-12-23 16:00"), s("2026-12-24 09:30"))["ten"] is None
    assert moments(s("2026-12-24 18:00"), s("2026-12-24 18:30"))["hour"] is None
