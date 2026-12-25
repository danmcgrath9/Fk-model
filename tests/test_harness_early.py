import gzip, json, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research/harness"))
import bw_early as E


def ts(*a):
    return datetime(*a, tzinfo=ZoneInfo("Australia/Sydney")).timestamp()


def test_when():
    assert E.when(ts(2026, 12, 26, 7, 3), "2026-12-26") == "race morning"
    assert E.when(ts(2026, 12, 25, 20, 0), "2026-12-26") == "the night before"
    assert E.when(ts(2026, 12, 24, 12, 0), "2026-12-26") == "1 to 2 days before"
    assert E.when(ts(2026, 12, 22, 19, 58), "2026-12-26") == "more than 2 days before"


def test_read_and_newer(tmp_path):
    iso = lambda *a: datetime(*a, tzinfo=ZoneInfo("Australia/Sydney")).isoformat()
    run = lambda n, name, t: {"number": n, "name": name, "scratched": None, "books": {"Tab": {"flucs": [[3.0, t]] if t else []}}}
    big = {"id": "a", "date": "2026-12-26", "location": "VIC", "start": iso(2026, 12, 26, 20), "runners": [run(1, "One", iso(2026, 12, 21, 9)), run(2, "Two", iso(2026, 12, 22, 20)), run(3, "Three", iso(2026, 12, 22, 20))]}
    mid = {"id": "b", "date": "2026-12-24", "location": "VIC", "start": iso(2026, 12, 24, 20), "runners": [run(1, "Two", iso(2026, 12, 24, 8)), run(2, "Four", None)]}
    gzip.open(tmp_path / "x_2026-12.json.gz", "wt").write(json.dumps({"races": [big, mid]}))
    R, ran = E.read(str(tmp_path)); assert list(R.race) == ["a"]          # b has one horse priced: not open
    r = next(R.itertuples(index=False)); assert r.opened == ts(2026, 12, 22, 20)      # one stray price is not the open
    assert E.newer(r, 2, ran) and not E.newer(r, 1, ran)
