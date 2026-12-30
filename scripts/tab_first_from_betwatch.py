"""Record TAB's first price from a Betwatch pull into each meeting's prices file, as "tab_open X" beside Form King's
"fk_open" (founder, 2 Dec 2026: "Yes using tabs": the open book fills at the longer of Form King's open and TAB's
first price, research/form_gbm/opens.py book_open).
    python3.13 scripts/tab_first_from_betwatch.py BETWATCH.md data/live_bets/<date>-<track>-prices.txt [...]
BETWATCH.md is research/form_gbm/night/r9/natrun.py output; its tab_first column is "price:minutes-before-jump".
A runner is matched by date, track (either name a prefix of the other, letters only), race and letters of the name.
A scratched runner is never touched. A tab_open already recorded (the founder's screenshot) is NOT overwritten.
Prints, per file, how many runners got a TAB open and every runner Betwatch had no first price for."""
import csv, io, os, re, sys

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
ALIAS = {"yarraglen": "yarravalley", "murraybridgegh": "murraybridge", "fanniebay": "darwin", "pioneerpark": "alicesprings"}   # Form King names the course by its town, Betwatch by the club
csv.field_size_limit(10 ** 9)
bwf, files = sys.argv[1], sys.argv[2:]
t = open(bwf).read()
a, b = t.find("CSV-BEGIN") + len("CSV-BEGIN"), t.find("CSV-END")
first = {}   # (date, track, race, name) -> TAB first price
for r in csv.DictReader(io.StringIO(t[a:b].strip())):
    if r["track"].endswith(" T"):   # "Geraldton T" is Betwatch's second copy of the same meeting
        continue
    v = (r.get("tab_first") or "").split(":")[0]
    try:
        v = float(v)
    except ValueError:
        continue
    if v > 1.0:
        first[(r["date"], norm(r["track"]), int(r["race"]), norm(r["name"]))] = v
tracks = {}
for (d, tr, _, _) in first:
    tracks.setdefault(d, set()).add(tr)

for f in files:
    P = os.path.basename(f)[:-len("-prices.txt")]
    day, trk = P[:10], norm(P[11:])
    trk = {"beaumont": "newcastle"}.get(trk, trk)   # Betwatch and BetMatic both list Beaumont as Newcastle (23 Dec 2026)
    trk = ALIAS.get(trk, trk)
    cand = [tr for tr in tracks.get(day, ()) if tr.startswith(trk) or trk.startswith(tr)]
    if len(cand) != 1:
        print(f"{P}: no single Betwatch track for '{P[11:]}' (found {sorted(cand)}); left as is"); continue
    tr = cand[0]
    out, n, kept, miss = [], 0, 0, []
    for l in open(f):
        body, hsh, cmt = l.rstrip("\n").partition("#")
        pa = [x.strip() for x in body.split(",")]
        if len(pa) >= 3 and pa[0].isdigit() and not pa[2].upper().startswith("SCR"):
            v = first.get((day, tr, int(pa[0]), norm(pa[1])))
            if v is None:
                miss.append(f"R{pa[0]} {pa[1]}")
            else:
                while len(pa) < 5:
                    pa.append("")
                if re.search(r"tab_open\s+[\d.]+", pa[4]):
                    kept += 1
                else:
                    pa[4] = (pa[4] + f" tab_open {v:g}").strip(); n += 1
                l = ", ".join(pa) + (f" #{cmt}" if hsh else "") + "\n"
        out.append(l if l.endswith("\n") else l + "\n")
    open(f, "w").writelines(out)
    print(f"{P}: {n} TAB opens added, {kept} already recorded, {len(miss)} without a Betwatch first price"
          + (f" ({', '.join(miss[:6])}{'...' if len(miss) > 6 else ''})" if miss else ""))
