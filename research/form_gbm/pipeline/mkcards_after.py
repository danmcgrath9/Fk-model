"""Today's no-Mercer and Mercer cards for every meeting, from the sheets of record.
no-Mercer: Form King's opening price (TAB's first price, said so, where Form King's is not stored); an order fills when
min_odds <= open <= max_odds; units = the sum of the filled orders; a filled bet since scratched stays on as SCR/REFUND.
Mercer: the same horses and units at the best major price now (Betwatch, the latest snapshot per bookie), prices_as_at."""
import csv, io, json, re, sys
sys.path.insert(0, "/home/user/fk-model/research/form_gbm"); from opens import parse_opens, book_open
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
L = "/home/user/fk-model/data/live_bets"
day, date_s, dayname, T, BW, ASAT, out = sys.argv[1:8]
meetings = [x.split(":") for x in sys.argv[8].split(",")]          # Track:mid:paper(0/1)
csv.field_size_limit(10 ** 9)
t = open(BW).read(); a = t.find("CSV-BEGIN") + 9; b = t.find("CSV-END")
MAJ = ("tab", "sportsbet", "ladbrokes", "neds", "pointsbet", "unibet", "betr")
f = lambda x: float(x) if x not in ("", None) and float(x) > 1.011 else None
bw = {}
for r in csv.DictReader(io.StringIO(t[a:b].strip())):
    now = []
    for m in MAJ:
        last = None
        for col in ("_0900", "_t240", "_t60", "_t10", "_t1"):
            v = f(r.get(m + col))
            if v: last = v
        if last: now.append(last)
    bw[(norm(r["track"]), int(r["race"]), norm(r["name"]))] = dict(scr=bool(r["scr_min"]), first=f((r.get("tab_first") or ":").split(":")[0]), now=max(now) if now else None)
times = {}; cur = None
for l in open(T):
    if l.startswith("## "): cur = l[3:].strip()
    m = re.match(r"R(\d+) .*raw=(\S+)", l)
    if cur and m: times[(cur, int(m.group(1)))] = m.group(2).upper()
fmt = lambda x: f"${x:.2f}"[:-3] if f"{x:.2f}".endswith(".00") else f"${x:.2f}"
plain, mercer, notes = [], [], []
for track, mid, paper in meetings:
    P = f"{day}-{track.lower().replace(' ', '-')}"
    px = {}
    for l in open(f"{L}/{P}-prices.txt"):
        if l.startswith("#"): continue
        p = [x.strip() for x in l.split(",")]
        if len(p) < 3: continue
        _fk, _tab = parse_opens(", ".join(p[3:])) if p[2] != "SCR" else (None, None)
        op = book_open(_fk, _tab)   # founder, 2 Dec 2026: "Yes using tabs" (the longer of Form King's open and TAB's first)
        px[(int(p[0]), norm(p[1]))] = dict(scr=p[2] == "SCR", open=op)
    # Form King's open where it is stored; TAB's first price, race by race, where Form King has not opened that race yet
    fk_races = {rc for (rc, _), q in px.items() if q["open"]}
    tab_races = set()
    for (rc, h), q in px.items():
        if rc not in fk_races:
            w = bw.get((norm(track), rc, h)); q["open"] = w["first"] if w else None
            if q["open"]: tab_races.add(rc)
    src = "Form King's open" + (f"; TAB's first price in R{','.join(map(str, sorted(tab_races)))}" if tab_races else "")
    by = {}
    import glob, os; OF = next((x for x in (os.environ.get("ORDERS") or "").split(",") if os.path.basename(x).startswith(P + "-r")), None) or sorted(glob.glob(f"{L}/{P}-r*-orders-all.csv"))[-1]; print("orders", OF)
    for o in csv.DictReader(open(OF)):
        k = (int(o["race"]), norm(o["horse"])); q = px.get(k)
        if not q or q["open"] is None: continue
        if float(o["min_odds"]) <= q["open"] <= float(o["max_odds"]):
            w = bw.get((norm(track), k[0], k[1])) or {}
            bb = by.setdefault(k, dict(race=k[0], horse=o["horse"], ours=float(o["our_price"]), units=0.0, open=q["open"],
                                      now=w.get("now"), scr=q["scr"] or bool(w.get("scr"))))
            bb["units"] += float(o["stake_units"])
    opened = {r for (r, _), q in px.items() if q["open"]}
    unopened = sorted({r for (r, _) in px} - opened)
    bets = sorted((b for b in by.values() if not b["scr"]), key=lambda b: (b["race"], -b["units"]))   # scratched: off the card (founder)
    name = track + (" (paper)" if paper == "1" else "")
    note = "" if not unopened else (f"R{unopened[0]}-R{unopened[-1]} not open yet" if len(unopened) > 1 else f"R{unopened[0]} not open yet") if unopened and opened else ("not open yet" if unopened else "")
    print(f"{name}: opens from {src}; {len(bets)} bets, {sum(b['units'] for b in bets):.2f}u" + (f"; {note}" if note else ""))
    if not bets:
        notes.append(f"{name}: no bet" + (f" ({note})" if note else "")); continue
    mk = lambda b, price: dict(race=b["race"], time=times.get((mid, b["race"]), ""), horse=b["horse"], price=price, units=f"{b['units']:.2f}u", **({"scr": True} if b["scr"] else {}))
    plain.append(dict(name=track, note=note, bets=[dict(mk(b, fmt(b["open"])), rated=f"${b['ours']:.2f}") for b in bets]))
    mercer.append(dict(name=track, note=note, bets=[mk(b, fmt(b["now"]) if b["now"] else fmt(b["open"])) for b in bets]))
base = dict(day=dayname, date=date_s)
json.dump(dict(base, brand=False, meetings=plain), open(f"/home/user/fk-model/branding/mercer-tipping/card_{out}_plain_open.json", "w"), indent=1)
json.dump(dict(base, footer="Win bets.", brand=True, prices_as_at=ASAT, meetings=mercer), open(f"/home/user/fk-model/branding/mercer-tipping/card_{out}_mercer_now.json", "w"), indent=1)
for m in plain:
    for b in m["bets"]: print("  ", m["name"], f"R{b['race']} {b['time']}", b["horse"], "open", b["price"], "rated", b["rated"], b["units"], "SCR" if b.get("scr") else "")
for m in mercer:
    for b in m["bets"]: print("   MERCER", m["name"], f"R{b['race']}", b["horse"], b["price"])
print("\n".join(notes))
