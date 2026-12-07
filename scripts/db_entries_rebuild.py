"""Give fk.entries' dead space back to the disk when the disk is too full for VACUUM FULL.

    python scripts/db_entries_rebuild.py backup --out DIR            read-only: every row to a file
    python scripts/db_entries_rebuild.py verify --check DIR          read-only: the file holds the table exactly
    python scripts/db_entries_rebuild.py apply  --check DIR --yes    verify again, empty the table, reload it

7 Dec 2026. fk-db-weekly moved 693 old races (6,456 runner rows) to the history release and deleted
them, then VACUUM FULL died with "No space left on device": FULL writes a new copy of the table
before it frees the old one, and the disk had no room for the copy. The rows were gone but their
space was not, so the project stayed read-only and every pull failed.

This does what VACUUM FULL would, in an order a full disk allows (the reasoning in scripts/db_slim.py):
the rows that stay go to a file first, the file is uploaded to the private draft release, a FRESH
download is checked against the table, and only then is the table TRUNCATEd (which frees its files at
commit with almost no write-ahead log) and reloaded from that verified file into the space it freed.

Nothing about a row changes: COPY's text format round-trips every column exactly, and apply proves it:
the server's md5 of every row (row_digest, 32 bytes a row, so the proof costs no download allowance)
is taken at backup, again before the truncate, and again after the reload, and all three must match. If the reload fails the
table is empty and the file is intact: run apply again with the same file (an empty table is accepted
as "already truncated" and reloaded).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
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


def digest(lines) -> tuple[int, str]:
    """(line count, sha256 over the sorted md5 of every line): the same for the same rows in any order."""
    md5s = sorted(hashlib.md5(line).hexdigest() for line in lines)
    return len(md5s), hashlib.sha256("".join(md5s).encode()).hexdigest()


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


def row_digest(conn) -> tuple[int, str]:
    """The server's md5 of every row as Postgres prints it, digested like the file's lines. Only the
    md5s cross the wire, and nothing sorts on the server (the sort is here)."""
    md5s = sorted(r[0] for r in conn.execute(f"select md5(e::text) from {TABLE} e").fetchall())
    return len(md5s), hashlib.sha256("".join(md5s).encode()).hexdigest()


def check_file(d: Path) -> dict:
    """The file against its own manifest; a file that does not match is refused."""
    man = read_manifest(d)
    n, h = digest(file_lines(d))
    if (n, h) != (man["rows"], man["digest"]):
        sys.exit(f"REFUSED: {DATA} holds {n} rows digest {h[:12]}, the manifest says {man['rows']} rows {man['digest'][:12]}")
    return man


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
        rn, rh = row_digest(conn)
    md5s.sort()
    man = {"table": TABLE, "rows": len(md5s), "digest": hashlib.sha256("".join(md5s).encode()).hexdigest(),
           "row_digest": rh}
    if rn != len(md5s):
        sys.exit(f"REFUSED: the copy held {len(md5s)} rows and the table {rn}; the table moved during the backup")
    (out / MANIFEST).write_text(json.dumps(man), encoding="utf-8")
    print(f"backed up {man['rows']} rows of {TABLE}; file {mb((out / DATA).stat().st_size)} (gzip)")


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
    with connect(load_settings().database_url, autocommit=True) as conn:
        print("before: " + sizes(conn))
        n, h = row_digest(conn)
        if n and (n, h) != (man["rows"], man["row_digest"]):
            sys.exit(f"REFUSED: the table holds {n} rows digest {h[:12]} and the backup {man['rows']} rows "
                     f"{man['row_digest'][:12]}; the table changed since the backup, take a fresh one")
        conn.execute("set session characteristics as transaction read write")
        if n:
            conn.execute(f"truncate {TABLE}")      # its own transaction: the disk is freed at this commit
            print("after emptying: " + sizes(conn))
        else:
            print("the table is already empty (an earlier apply stopped after the truncate): reloading")
        with conn.transaction():
            with conn.cursor().copy(f"copy {TABLE} from stdin") as cp:
                for line in file_lines(d):
                    cp.write(line + b"\n")
        n2, h2 = row_digest(conn)
        if (n2, h2) != (man["rows"], man["row_digest"]):
            sys.exit(f"STOPPED: the table reads back {n2} rows digest {h2[:12]}, the backup {man['rows']} rows "
                     f"{man['row_digest'][:12]}; the file is intact on the release: truncate and run apply again")
        print(f"proved: all {n2} rows read back byte for byte")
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
    a = p.parse_args()
    {"backup": backup, "verify": verify, "apply": apply}[a.step](a)


if __name__ == "__main__":
    main()
