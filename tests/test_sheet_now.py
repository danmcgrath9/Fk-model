import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
import sheet_now as N                      # noqa: E402


def test_each_state_is_read_with_its_own_sheet(monkeypatch, tmp_path, capsys):
    M, asked = N.M, []
    monkeypatch.setenv("SHEETS_DIR", str(tmp_path)); monkeypatch.setenv("MORNING_DAY", "2026-12-27")
    monkeypatch.setattr(M.B, "_session", lambda: None)
    monkeypatch.setattr(M.B, "fetch_day", lambda s, d, locations=("VIC",): [locations[0]])
    monkeypatch.setattr(M.B, "compact", lambda r: r)
    monkeypatch.setattr(M, "full_fields", lambda races: {races[0]})
    monkeypatch.setattr(M.T, "open_field", lambda races: pd.DataFrame({"bw_race": races}))
    monkeypatch.setattr(M, "feed_health", lambda races: {}); monkeypatch.setattr(M, "health_line", lambda h: "ok")
    monkeypatch.setattr(N, "prices_now", lambda day: [])

    def load(d, day, which=M.topaz_sheet.SHEET):
        asked.append(Path(d).name)
        return pd.DataFrame() if Path(d).name == "TAS" else pd.DataFrame({"of": [Path(d).name]})
    monkeypatch.setattr(M.topaz_sheet, "load_sheet", load)
    monkeypatch.setattr(M.topaz_sheet, "fired", lambda sheet, f, model="": [{"sheet": sheet.of[0], "race": f.bw_race.iloc[0]}])
    monkeypatch.setattr(M, "sheet_detect", lambda bets, races, now, day: bets)
    sealed = []
    from greyhound import sealed as X
    monkeypatch.setattr(X, "seal", lambda b: (sealed.append(b) or [], "x"))
    assert N.main() == 0
    import json
    got = json.loads(sealed[0])
    assert [(r["state"], r["sheet"], r["race"]) for r in got["small"]] == [(s, s, s) for s in ("VIC", "SA", "WA")]
    assert set(asked) == {"VIC", "SA", "WA", "TAS"} and "TAS: no band sheet" in capsys.readouterr().out
