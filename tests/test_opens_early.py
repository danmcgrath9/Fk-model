import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
import opens_early as E                    # noqa: E402


def race(loc, start, *tabs):
    return {"location": loc, "track": "T", "date": start[:10], "start": start,
            "runners": [{"books": {"Tab": {"flucs": [[2.5, t]] if t else []}}} for t in tabs]}


def test_a_race_priced_before_three_on_race_day_is_missed(tmp_path):
    # Melbourne is UTC+11 in December: 3am on the 26th is 16:00 UTC on the 25th
    got = [race("VIC", "2026-12-26T08:00:00Z", "2026-12-25T20:55:00Z", "2026-12-25T20:54:00Z"),   # 7:54am: in time
           race("VIC", "2026-12-26T08:00:00Z", "2026-12-23T03:38:00Z"),                            # the Wednesday: missed
           race("WA", "2026-12-26T14:30:00Z", "2026-12-25T15:59:00Z"),                             # 1:30am on the 27th in Melbourne
           race("SA", "2026-12-26T08:00:00Z", None), race("NSW", "2026-12-26T08:00:00Z", "2026-12-23T03:38:00Z")]
    with gzip.open(tmp_path / "betwatch_AU_G_2026-12.json.gz", "wt") as fh:
        json.dump({"races": got}, fh)
    x = E.early(E.races(str(tmp_path), "2026-08"))
    assert list(x.missed) == [False, True, True] and abs(x.hours.iloc[2] + 1 / 60) < 0.001 and len(E.races(str(tmp_path), "2027-01")) == 0
    assert abs(x.hours.iloc[0] - 4.9) < 0.01 and E.clock(x.hours.iloc[0], 3) == "7:54"


def test_a_race_priced_while_the_bot_is_on_another_waits_its_turn():
    import pandas as pd
    t = pd.Timestamp("2026-12-27 07:35:00", tz=E.MEL)
    x = pd.DataFrame({"tab": [t, t + pd.Timedelta(seconds=1), t + pd.Timedelta(seconds=6), t + pd.Timedelta(seconds=60), pd.NaT]})
    # the second waits 3 of the first's 4 seconds and ends at 8, so the third, priced at 6, waits 2
    assert E.clashes(x) == (4, 2, 2.5, 3.0)
