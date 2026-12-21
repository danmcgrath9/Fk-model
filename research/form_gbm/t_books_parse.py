"""Every bookmaker's first price (and its minutes before the jump) and 9am price per runner, from the stored Betwatch
national pulls. Own use only; output stays in scratch."""
import subprocess, csv, io, re, pickle
REPO = "/home/user/fk-model"
BOOKS = ["tab", "sportsbet", "ladbrokes", "neds", "pointsbet", "unibet", "betr"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(\d+e\)\s*$", "", s).lower())
files = sorted(f for f in subprocess.run(["git", "ls-tree", "--name-only", "origin/experiments"], cwd=REPO, capture_output=True, text=True).stdout.split() if "betwatch_national" in f)
out = {}
def fl(x):
    try: v = float(x); return v if v > 1 else None
    except Exception: return None
for f in files:
    t = subprocess.run(["git", "show", f"origin/experiments:{f}"], cwd=REPO, capture_output=True, text=True).stdout
    if "CSV-BEGIN" not in t: continue
    body = t.split("CSV-BEGIN", 1)[1].split("CSV-END", 1)[0].strip()
    for r in csv.DictReader(io.StringIO(body)):
        k = (r["date"], r["state"], norm(r["track"]), r["race"], norm(r["name"]))
        rec = out.setdefault(k, {})
        for bk in BOOKS:
            fv = r.get(f"{bk}_first") or ""
            if ":" in fv and f"{bk}_first" not in rec:
                p, m = fv.split(":", 1)
                if fl(p): rec[f"{bk}_first"] = fl(p); rec[f"{bk}_min"] = float(m)
            nv = fl(r.get(f"{bk}_0900"))
            if nv and f"{bk}_0900" not in rec: rec[f"{bk}_0900"] = nv
pickle.dump(out, open("/tmp/claude-0/s/108683065754/scratchpad/bwnat/books.pkl", "wb"))
print(len(files), "files", len(out), "runners")
for bk in BOOKS: print(bk, sum(f"{bk}_first" in v for v in out.values()), sum(f"{bk}_0900" in v for v in out.values()))
