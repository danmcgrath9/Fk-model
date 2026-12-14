"""Give fk.entries' dead space back to the disk when the disk is too full for VACUUM FULL, and (with
--drop-moved) take out the old races the history release already holds, when the disk is too full
for the weekly DELETE.

    python scripts/db_entries_rebuild.py backup --out DIR            read-only: every row to a file
    python scripts/db_entries_rebuild.py verify --check DIR          read-only: the file holds the table exactly
    python scripts/db_entries_rebuild.py apply  --check DIR --yes    verify again, empty the table, reload it
    python scripts/db_entries_rebuild.py apply  --check DIR --drop-moved HIST --yes
                                                                     ... reload every row except the moved races

7 Dec 2026. fk-db-weekly moved 693 old races (6,456 runner rows) to the history release and deleted
them, then VACUUM FULL died with "No space left on device": FULL writes a new copy of the table
before it frees the old one, and the disk had no room for the copy. The rows were gone but their
space was not, so the project stayed read-only and every pull failed.

This does what VACUUM FULL would, in an order a full disk allows (the reasoning in scripts/db_slim.py):
the rows that stay go to a file first, the file is uploaded to the private draft release, a FRESH
download is checked against the table, and only then is the table TRUNCATEd (which frees its files at
commit with almost no write-ahead log) and reloaded from that verified file into the space it freed.

14 Dec 2026, --drop-moved. The weekly clear-out failed three Sundays running (29 Nov, 6 and 7 Dec): it
copied the old races to the history release, then its DELETE died with "No space left on device",
because a DELETE needs room for its write-ahead log before it frees anything. Founder: "Go ahead" with
keeping 7 days. HIST is a FRESH download of the history release, with the moved.json that
scripts/db_to_history.py copy wrote. apply checks every race in moved.json is on that download byte for
byte (db_to_history.check), then reloads every row EXCEPT those races' (the same rows db_to_history.py
delete would remove: listed in moved.json and before its cutoff). A race not in moved.json always comes
back, whatever its date, so a race the copy did not take (no result yet) is never lost.

Nothing about a kept row changes: COPY's text format round-trips every column exactly, and apply proves
it: the server's md5 of every row (row_digest, 32 bytes a row, so the proof costs no download allowance)
is taken at backup, again before the truncate, and again after the reload, and they must match (with
--drop-moved, the reload must match the backup's md5s of the kept races exactly). If the reload fails
the table is empty and the file is intact: run apply again with the same files (an empty table is
accepted as "already truncated" and reloaded).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from psycopg import connect

from _common import load_settings

TABLE = "fk.entries"
DATA = "entries.copy.gz"
MANIFEST = "entries-manifest.json"


def mb(n) -> str:
    return f"{(n or 0) / 1024 / 1024:.1f} MB"


def sizes(conn) -> str:
    db, t = conn.execute(
        f"select pg_database_size(current_database()), pg_total_relation_size('{TABLE}')").fetchone()
    return f"database {mb(db)}, {TABLE} {mb(t)}"


def digest_of(md5s) -> tuple[int, str]:
    """(count, sha256 over the sorted md5s): the same for the same rows in any order."""
    s = sorted(md5s)
    return len(s), hashlib.sha256("".join(s).encode()).hexdigest()


def digest(lines) -> tuple[int, str]:
    """The file's lines, digested: the md5 of every COPY line."""
    return digest_of(hashlib.md5(line).hexdigest() for line in lines)


def line_race(line: bytes) -> str:
    """The race id of a COPY text line: race_id is fk.entries' first column (sql/001)."""
    return line.split(b"\t", 1)[0].decode()


def table_lines(conn):
    """The table as COPY text lines. A plain COPY of a table streams; it sorts nothing and spills nothing."""
    with conn.cursor().copy(f"copy {TABLE} to stdout") as cp:
        buf = b""
        for chunk in cp:
            buf += bytes(chunk)
            *full, buf = buf.split(b"\n")
            yield from full
        if buf:
            yield buf


def file_lines(d: Path):
    with gzip.open(d / DATA, "rb") as f:
        for line in f:
            yield line.rstrip(b"\n")


def read_manifest(d: Path) -> dict:
    return json.loads((d / MANIFEST).read_text(encoding="utf-8"))


def server_rows(conn) -> dict[str, list[str]]:
    """The server's md5 of every row as Postgres prints it, by race. Only ids and md5s cross the wire,
    and nothing sorts on the server (the grouping is here)."""
    by: dict[str, list[str]] = defaultdict(list)
    for rid, h in conn.execute(f"select race_id::text, md5(e::text) from {TABLE} e"):
        by[rid].append(h)
    return {rid: sorted(hs) for rid, hs in by.items()}


def row_digest(conn) -> tuple[int, str]:
    return digest_of(h for hs in server_rows(conn).values() for h in hs)


def check_file(d: Path) -> dict:
    """The file against its own manifest; a file that does not match is refused."""
    man = read_manifest(d)
    n, h = digest(file_lines(d))
    if (n, h) != (man["rows"], man["digest"]):
        sys.exit(f"REFUSED: {DATA} holds {n} rows digest {h[:12]}, the manifest says {man['rows']} rows {man['digest'][:12]}")
    if "by_race" in man:
        if digest_of(h for hs in man["by_race"].values() for h in hs) != (man["rows"], man["row_digest"]):
            sys.exit("REFUSED: the manifest's per-race md5s do not add up to its row digest")
        per_race = Counter(line_race(line) for line in file_lines(d))
        if per_race != Counter({rid: len(hs) for rid, hs in man["by_race"].items()}):
            sys.exit("REFUSED: the file's rows per race do not match the manifest's")
    return man


def kept(man: dict, drop: set[str]) -> tuple[int, str]:
    """The digest the table must read back after a reload that leaves out the races in drop."""
    return digest_of(h for rid, hs in man["by_race"].items() if rid not in drop for h in hs)


def races_to_drop(conn, man: dict, hist: Path) -> set[str]:
    """The races db_to_history.py delete would take out: in moved.json, held byte for byte by the fresh
    download of the history release, and before its cutoff. Refuses (exits) if any is not held."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from db_to_history import check, load_manifest
    cutoff, moved = load_manifest(hist)
    missing = check(moved, hist)
    if missing:
        sys.exit(f"REFUSED: {len(missing)} of {len(moved)} moved races are not on the fresh history download, "
                 f"e.g. {missing[:5]}; nothing emptied")
    ids = sorted(str(r) for r in moved)
    rows = conn.execute("""select r.race_id::text from fk.races r join fk.meetings m using (meeting_id)
                           where r.race_id::text = any(%s) and m.meeting_date < %s::date""", (ids, cutoff)).fetchall()
    drop = {r[0] for r in rows} & set(man["by_race"])
    runners = sum(len(man["by_race"][rid]) for rid in drop)
    print(f"history release holds all {len(moved)} moved races before {cutoff}; leaving out {len(drop)} races "
          f"({runners} runner rows) that the table holds, keeping {man['rows'] - runners} rows")
    return drop


def resulted_in_file(d: Path) -> set[str]:
    """Races whose runners carry a result in the backup file itself (a race pulled after it ran)."""
    return {line_race(line) for line in file_lines(d) if b'"horseResult"' in line}


def unresulted_to_drop(conn, man: dict, d: Path, before: str) -> set[str]:
    """Races before `before` that Db.resulted_races can never return, so no fit, export or trial reads
    them (14 Dec 2026, founder: "Move those old races out too if it doesn't affect the model"): no
    finish in fk.results and no horseResult in any runner. Worked out from fk.results and the backup
    FILE rather than the table, so a rerun on an emptied table drops the same races."""
    rows = conn.execute("""select r.race_id::text from fk.races r join fk.meetings m using (meeting_id)
                           where m.meeting_date < %s::date
                             and not exists (select 1 from fk.results x
                                             where x.race_id = r.race_id and x.finish_position is not null)""",
                        (before,)).fetchall()
    drop = ({r[0] for r in rows} & set(man["by_race"])) - resulted_in_file(d)
    runners = sum(len(man["by_race"][rid]) for rid in drop)
    print(f"leaving out {len(drop)} races before {before} with no result anywhere ({runners} runner rows); "
          f"they stay in the dated backup on the private release")
    return drop


def backup(a) -> None:
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with connect(load_settings().database_url, autocommit=True) as conn:
        conn.read_only = True
        print("before: " + sizes(conn))
        md5s = []
        with gzip.open(out / DATA, "wb") as f:
            for line in table_lines(conn):
                f.write(line + b"\n")
                md5s.append(hashlib.md5(line).hexdigest())
        by_race = server_rows(conn)
    n, h = digest_of(md5s)
    rn, rh = digest_of(x for hs in by_race.values() for x in hs)
    man = {"table": TABLE, "rows": n, "digest": h, "row_digest": rh, "by_race": by_race}
    if rn != n:
        sys.exit(f"REFUSED: the copy held {n} rows and the table {rn}; the table moved during the backup")
    (out / MANIFEST).write_text(json.dumps(man), encoding="utf-8")
    print(f"backed up {man['rows']} rows of {TABLE} from {len(by_race)} races; file {mb((out / DATA).stat().st_size)} (gzip)")


def verify(a) -> None:
    d = Path(a.check)
    man = check_file(d)
    with connect(load_settings().database_url, autocommit=True) as conn:
        conn.read_only = True
        n, h = row_digest(conn)
    if (n, h) != (man["rows"], man["row_digest"]):
        sys.exit(f"VERIFY FAILED: the table holds {n} rows digest {h[:12]}, the backup {man['rows']} rows {man['row_digest'][:12]}")
    print(f"verified: the fresh download is whole ({man['rows']} rows) and the table is still the table it copied")


def apply(a) -> None:
    if not a.yes:
        sys.exit("apply empties and reloads a table: pass --yes")
    d = Path(a.check)
    man = check_file(d)
    dropping = bool(a.drop_moved or a.drop_unresulted_before)
    if dropping and "by_race" not in man:
        sys.exit("REFUSED: this backup has no per-race md5s (taken before 14 Dec 2026); take a fresh one")
    with connect(load_settings().database_url, autocommit=True) as conn:
        print("before: " + sizes(conn))
        n, h = row_digest(conn)
        if n and (n, h) != (man["rows"], man["row_digest"]):
            sys.exit(f"REFUSED: the table holds {n} rows digest {h[:12]} and the backup {man['rows']} rows "
                     f"{man['row_digest'][:12]}; the table changed since the backup, take a fresh one")
        drop = races_to_drop(conn, man, Path(a.drop_moved)) if a.drop_moved else set()
        if a.drop_unresulted_before:
            drop |= unresulted_to_drop(conn, man, d, a.drop_unresulted_before)
        want = kept(man, drop) if dropping else (man["rows"], man["row_digest"])
        conn.execute("set session characteristics as transaction read write")
        if n:
            conn.execute(f"truncate {TABLE}")      # its own transaction: the disk is freed at this commit
            print("after emptying: " + sizes(conn))
        else:
            print("the table is already empty (an earlier apply stopped after the truncate): reloading")
        with conn.transaction():
            with conn.cursor().copy(f"copy {TABLE} from stdin") as cp:
                for line in file_lines(d):
                    if line_race(line) not in drop:
                        cp.write(line + b"\n")
        n2, h2 = row_digest(conn)
        if (n2, h2) != want:
            sys.exit(f"STOPPED: the table reads back {n2} rows digest {h2[:12]}, expected {want[0]} rows "
                     f"{want[1][:12]}; the file is intact on the release: truncate and run apply again")
        print(f"proved: all {n2} kept rows read back byte for byte" + (f" ({man['rows'] - n2} left out)" if drop else ""))
        conn.execute(f"analyze {TABLE}")
        print("after: " + sizes(conn))
        # Supabase turns writes back on by itself once usage is under 95% of the disk; this session's own
        # setting says nothing about that, so print the database's stored default instead.
        row = conn.execute("""select array_to_string(setconfig, ', ') from pg_db_role_setting
                              where setrole = 0 and setdatabase = (select oid from pg_database
                                                                   where datname = current_database())""").fetchone()
        print("database settings now: " + (row[0] if row and row[0] else "none stored"))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["backup", "verify", "apply"])
    p.add_argument("--out"); p.add_argument("--check"); p.add_argument("--yes", action="store_true")
    p.add_argument("--drop-moved", help="a FRESH download of the history release, with moved.json")
    p.add_argument("--drop-unresulted-before", help="YYYY-MM-DD: leave out races before this day that have no result")
    a = p.parse_args()
    {"backup": backup, "verify": verify, "apply": apply}[a.step](a)


if __name__ == "__main__":
    main()
