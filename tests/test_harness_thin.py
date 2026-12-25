import sys
from datetime import date, timedelta
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research/harness"))
import bw_thin as T


def row(race, day, no, horse, **k):
    return {"bw_race": race, "horse_bw": 5.0, "horse_name": horse, "bw_date": day, "bw_start": pd.Timestamp(day + " 09:00", tz="UTC"), "bw_track": "MELTON", "race_name": "SMITH PACE", "race_number": 1, "bw_state": "VIC",
            "bw_distance": 1720, "class": "NR 50", "track_condition": "GOOD", "number": no, "barrier": 0, "scratched": False, "scr_first": np.nan, "emergency": False, "driver": "D1", "trainer": "T1", "bw_pos": 1, "bw_has_results": True,
            "tab_open": 3.0, "tab_open_hours": 1, "tab_last": 3.0, "tab_n": 1, "tab_now": 3.0, **k}


def test_thin_uses_only_what_the_schedule_gives():
    hist = pd.DataFrame([row("a", "2026-01-01", 1, "ONE", driver="OLD"), row("b", "2026-01-08", 1, "ONE", driver="NEW", trainer="T9"), row("b", "2026-01-08", 2, "TWO", race_name="THE TROTTERS CUP", bw_distance=2240),
                         row("c", "2026-01-09", 1, "THREE", race_name="A TROT", bw_distance=2240, **{"class": "NR 70"}), row("c", "2026-01-09", 2, "TWO", race_name="A TROT", bw_distance=2240, **{"class": "NR 70"})])
    card = pd.DataFrame([row("z", "2026-01-12", 1, "TWO", driver="SECRET", bw_distance=9999, barrier=20), row("z", "2026-01-12", 2, "THREE", trainer="SECRET", **{"class": "SECRET"}), row("z", "2026-01-12", 3, "STRANGER", driver="SECRET")])
    o = T.thin(card, hist); assert list(o.columns) == list(card.columns)
    assert not o.astype(str).isin(["SECRET", "9999"]).any().any() and o.tab_open.isna().all() and o.horse_bw.isna().all() and not o.bw_has_results.any()
    assert set(o.race_name) == {"TROT"} and set(o["class"]) == {"NR 70"} and set(o.bw_distance) == {2240} and set(o.barrier) == {0}
    assert pd.isna(o.driver.iloc[2]) and o.driver.iloc[0] == "D1"
    p = T.thin(card.assign(horse_name=["ONE", "X", "Y"]), hist); assert p.driver.iloc[0] == "NEW" and p.trainer.iloc[0] == "T9" and set(p.race_name) == {"PACE"}      # the last run, not the first


def test_days():
    d = T.days({date(2026, 1, 1) + timedelta(days=i) for i in range(350)}); assert len(d) == 18 and sum(x.weekday() == 5 for x in d) == 12 and max(d) <= date(2026, 12, 9)
