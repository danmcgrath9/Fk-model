import subprocess, csv, io, re, pickle
REPO = "/home/user/fk-model"
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(\d+e\)\s*$", "", s).lower())
B = pickle.load(open("books.pkl", "rb")); n = 0
for rid in ("50761642528", "50761699061", "50761759250"):
    f = [x for x in subprocess.run(["git", "ls-tree", "--name-only", "origin/experiments"], cwd=REPO, capture_output=True, text=True).stdout.split() if rid in x][0]
    t = subprocess.run(["git", "show", f"origin/experiments:{f}"], cwd=REPO, capture_output=True, text=True).stdout
    body = t.split("CSV-BEGIN", 1)[1].split("CSV-END", 1)[0].strip()
    for r in csv.DictReader(io.StringIO(body)):
        k = (r["date"], r["state"], norm(r["track"]), r["race"], norm(r["name"])); rec = B.setdefault(k, {})
        for it in (r.get("xf") or "").split(";"):
            p = it.split(":")
            if len(p) == 3:
                try: pr = float(p[1]); m = float(p[2])
                except ValueError: continue
                if pr > 1: rec[f"{p[0]}_first"] = pr; rec[f"{p[0]}_min"] = m; n += 1
pickle.dump(B, open("books.pkl", "wb")); print(n, "small-bookie first prices added")
for bk in ["tabtouch", "dabble", "palmerbet", "swiftbet", "betright", "picnicbet", "betdeluxe"]: print(bk, sum(f"{bk}_first" in v for v in B.values()))
