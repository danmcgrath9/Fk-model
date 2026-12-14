"""db_entries_rebuild --drop-moved: the reload leaves out exactly the races the history release holds
before the cutoff, and refuses before emptying anything when the release or the file disagrees."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

import pytest

from fk import history as H

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import db_entries_rebuild as R  # noqa: E402
import db_to_history as M  # noqa: E402


def _lines():
    # race_id is the first column of a COPY text line (sql/001)
    return [b"OLD_1\tH1\t3\t{}", b"OLD_1\tH2\t5\t{}", b"NEW_1\tH3\t1\t{}", b"UNRESULTED_1\tH4\t2\t{}"]


def _backup(tmp_path, lines):
    d = tmp_path / "bk"; d.mkdir()
    with gzip.open(d / R.DATA, "wb") as f:
        for line in lines:
            f.write(line + b"\n")
    # the server's md5 of a row differs from the md5 of its COPY line; any stand-in per row will do here
    by_race = {}
    for line in lines:
        by_race.setdefault(R.line_race(line), []).append(hashlib.md5(b"server:" + line).hexdigest())
    by_race = {k: sorted(v) for k, v in by_race.items()}
    n, h = R.digest(lines)
    _, rh = R.digest_of(x for v in by_race.values() for x in v)
    (d / R.MANIFEST).write_text(json.dumps({"rows": n, "digest": h, "row_digest": rh, "by_race": by_race}))
    return d


def _history(tmp_path, race_ids, cutoff="2026-12-07", hold=None):
    d = tmp_path / "hist"; d.mkdir()
    rows = [M.normalise({"race_id": rid, "date": "2026-11-20", "entries": [], "state": "VIC"}) for rid in race_ids]
    held = [r for r in rows if hold is None or r["race_id"] in hold]
    for day, bundles in M.plan_days(held).items():
        H.write_day(d, day, bundles)
    (d / M.MANIFEST).write_text(json.dumps({"cutoff": cutoff, "races": {r["race_id"]: M.fingerprint(r) for r in rows}}))
    return d


class _Conn:
    """Answers the one query races_to_drop makes: the moved races dated before the cutoff."""
    def __init__(self, before):
        self.before = before

    def execute(self, sql, params):
        ids, _cutoff = params
        return type("C", (), {"fetchall": lambda s: [(i,) for i in ids if i in self.before]})()


def test_the_reload_leaves_out_only_moved_races_before_the_cutoff(tmp_path):
    bk = _backup(tmp_path, _lines())
    man = R.check_file(bk)
    hist = _history(tmp_path, ["OLD_1", "NEW_1"])
    drop = R.races_to_drop(_Conn(before={"OLD_1"}), man, hist)   # NEW_1 is moved but dated after the cutoff
    assert drop == {"OLD_1"}
    assert R.kept(man, drop) == R.digest_of(x for k in ("NEW_1", "UNRESULTED_1") for x in man["by_race"][k])
    assert R.kept(man, drop)[0] == 2                                # UNRESULTED_1 was never moved: it stays


def test_a_moved_race_missing_from_the_release_refuses_before_anything_is_emptied(tmp_path):
    man = R.check_file(_backup(tmp_path, _lines()))
    hist = _history(tmp_path, ["OLD_1", "NEW_1"], hold={"NEW_1"})
    with pytest.raises(SystemExit, match="REFUSED"):
        R.races_to_drop(_Conn(before={"OLD_1"}), man, hist)


def test_a_file_whose_rows_per_race_disagree_with_the_manifest_is_refused(tmp_path):
    bk = _backup(tmp_path, _lines())
    man = json.loads((bk / R.MANIFEST).read_text())
    man["by_race"]["NEW_1"], man["by_race"]["OLD_1"] = man["by_race"]["OLD_1"], man["by_race"]["NEW_1"]
    (bk / R.MANIFEST).write_text(json.dumps(man))
    with pytest.raises(SystemExit, match="rows per race"):
        R.check_file(bk)


def test_only_races_with_no_result_anywhere_are_left_out(tmp_path):
    lines = [b"OLD_NORESULT\tH1\t3\t{}", b"OLD_RESULT_IN_RAW\tH2\t5\t{\"horseResult\": {\"finishPosition\": 1}}",
             b"OLD_RESULT_IN_TABLE\tH3\t1\t{}", b"NEW_NORESULT\tH4\t2\t{}"]
    bk = _backup(tmp_path, lines)
    man = R.check_file(bk)

    class Conn:   # fk.results says: before the day, these races have no finish recorded
        def execute(self, sql, params):
            return type("C", (), {"fetchall": lambda s: [("OLD_NORESULT",), ("OLD_RESULT_IN_RAW",)]})()

    assert R.unresulted_to_drop(Conn(), man, bk, "2026-11-23") == {"OLD_NORESULT"}
