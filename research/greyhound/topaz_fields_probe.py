"""Field names in the cached Topaz files: does anything GRV gives us carry tote dividends? (12 Dec 2026)

Exotics (quinellas, exactas, trifectas, first fours) can only be tested against what the pools paid. Betwatch's race
results are the finishing order alone, and TAB's tab-info-service answers a script with a web page, so the question is
whether the race records (races_VIC_*) or the bulk runs hold dividends. This prints the field names of each file type
and any field whose name says dividend, pool, tote or an exotic bet. No value is printed.

    python research/greyhound/topaz_fields_probe.py DIR LABEL

Field names only: no race, dog or price is printed.
"""
import gzip
import json
import sys
from pathlib import Path

WORDS = ("div", "pool", "tote", "quin", "exacta", "trifect", "first4", "firstfour", "duet", "place", "return", "pay")


def keys_of(obj, prefix="", out=None, depth=0):
    """Every key path in a JSON record (lists read through their first element), to four levels."""
    out = set() if out is None else out
    if depth > 4:
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else str(k)
            out.add(p)
            keys_of(v, p, out, depth + 1)
    elif isinstance(obj, list) and obj:
        keys_of(obj[0], prefix + "[]", out, depth + 1)
    return out


def records(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                return v
        return [data]
    return data if isinstance(data, list) else []


def main(d, label):
    print(f"# {label}: field names in the cached Topaz files\n")
    root = Path(d)
    kinds = {}
    for f in sorted(root.glob("*.json.gz")):
        kind = f.name.split("_")[0]
        kinds.setdefault(kind, []).append(f)
    if not kinds:
        print("No .json.gz files in the folder")
        return 1
    for kind, files in sorted(kinds.items()):
        keys = set()
        n = 0
        for f in files[-3:]:                       # the three latest files of the kind
            try:
                recs = records(f)
            except (OSError, ValueError) as e:
                print(f"- {kind}: {f.name} unreadable ({type(e).__name__})")
                continue
            n += len(recs)
            for r in recs[:200]:
                keys_of(r, out=keys)
        hits = sorted(k for k in keys if any(w in k.lower() for w in WORDS))
        print(f"## {kind}: {len(files)} files, {n:,} records read from the latest three\n")
        print("Fields: " + ", ".join(sorted(keys)) + "\n")
        print("Named for dividends, pools, tote or returns: " + (", ".join(hits) if hits else "none") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "topaz fields"))
