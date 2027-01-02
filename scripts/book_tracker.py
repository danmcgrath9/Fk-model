"""What we WOULD have had on at the other bookmakers, and what each account would need (founder, 28 Dec 2026: "track today on
markets open for Wednesdays and moving forward with the other bookies, I wanna see what we need in those accounts and what we
would of got on"). PAPER ONLY: this file sends nothing.

    python scripts/book_tracker.py PULL.md [PULL.md ...] --from 2026-12-29 --to 2026-12-30 [--unit 50] [--detail]

PULL.md is a betwatch_national.py output made with --all (raw prices stay in scratch, never committed). A later file wins.
The rule: a bookmaker only gets a horse that TAB's own open made a bet; its stake is what the same order sheet gives at that
bookmaker's OWN first price. A race counts at a bookmaker only once TAB and that bookmaker have both opened it.
"before TAB" = the bookmaker opened before TAB did, so following TAB would have come after its first price (it may have moved).
Account needed = the most money out at once: stakes go out when the bookmaker opens, returns come back after the race (15
minutes after the jump), starting from an empty account and never re-using a winner before it is paid. Dead heats and late-scratching deductions are not
in it; scratched horses are left out."""
import argparse, collections, csv, datetime as dt, glob, io, os, re
csv.field_size_limit(10**9)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPENED = ["sportsbet", "noisy", "pulsebet", "surge", "betdeluxe", "betnation", "pointsbet", "neds", "ladbrokes", "unibet", "betr",
          "palmerbet", "elitebet", "betright", "swiftbet", "wishbet", "picnicbet", "crownbet", "realbookie"]
TO_OPEN = ["colossalbet", "ponybet", "upcoz", "puntx", "fatbet", "upyago", "chasebet", "starsports"]
MAJ = ["tab", "sportsbet", "ladbrokes", "neds", "pointsbet", "unibet", "betr"]
ALIAS = {"newcastle": "beaumont", "morphettville": "morphettvilleparks", "yarravalley": "yarraglen", "geraldtont": "geraldton", "murraybridge": "murraybridgegh", "darwin": "fanniebay", "alicesprings": "pioneerpark", "devonport": "devonportsynthetic"}
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(\d+e\)\s*$", "", s).lower())


def pull(f):
    t = open(f).read(); a, b = t.find("CSV-BEGIN"), t.find("CSV-END")
    if a < 0 or b < 0: raise SystemExit(f"{f}: no rows in this pull")
    return list(csv.DictReader(io.StringIO(t[a + 9:b].strip())))


def firsts(r):
    """{bookmaker: (first price, minutes to the jump)}, real prices only ($1.01 is a placeholder)."""
    o = {}
    for k in MAJ:
        c = (r.get(k + "_first") or "").split(":")
        if len(c) == 2: o[k] = (float(c[0]), float(c[1]))
    for col in ("xf", "xall"):
        for e in (r.get(col) or "").split(";"):
            q = e.split(":")
            if len(q) >= 3 and q[1] and q[2]: o[q[0]] = (float(q[1]), float(q[2]))
    return {k: v for k, v in o.items() if v[0] > 1.01}


def sheet(day, trk):
    ks = {ALIAS.get(norm(trk), norm(trk)), norm(trk)}   # the alias or the plain name (Devonport: turf and synthetic)
    for d in ("data/state_bets/", "data/live_bets/"):
        for f in glob.glob(f"{ROOT}/{d}{day}-*-betmatic-preopen.csv"):
            if norm(os.path.basename(f)[11:-len("-betmatic-preopen.csv")]) in ks:
                o = collections.defaultdict(list)
                for x in csv.DictReader(open(f)):
                    o[(int(x["race"]), norm(x["horse"]))].append((float(x["min_odds"]), float(x.get("max_odds") or 1e9), float(x["stake_units"])))
                return o
    return None


# From 31 Dec 2026 TAB's minimums are 5% lower (founder); the other bookies' paper bets keep the old ones, because 5% lower lost
# there from July (t_lower_min_open_field.py). These are the last sheets on the old minimums; every later one is on the new.
OLD_MIN = {"2027-01-01": {"canterbury", "mornington", "murraybridgegh", "murraybridge"}, "2027-01-02": {"eaglefarm", "gawler", "geelong", "randwick"},
           "2027-01-03": {"ascot", "gilgandra", "moe"}}
other_floor = lambda d, t: 1.0 if d < "2027-01-01" or norm(t) in OLD_MIN.get(d, ()) else 1 / 0.95


def main():
    p = argparse.ArgumentParser(); p.add_argument("pulls", nargs="+"); p.add_argument("--from", dest="a", required=True)
    p.add_argument("--to", dest="b", required=True); p.add_argument("--unit", type=float, default=50); p.add_argument("--detail", action="store_true")
    a = p.parse_args(); R = {}
    for f in a.pulls:
        for r in pull(f):
            if a.a <= r["date"] <= a.b: R[(r["date"], r["track"], int(r["race"]), norm(r["name"]))] = r
    # estimated deductions (founder, 2 Jan 2027: "clearly there's reductions"): 0.95 / the last TAB price of each runner scratched after
    # that bookmaker opened, added up, off the whole return. TAB's real figures run about 5c below this. $1.01 is a placeholder.
    SCR = collections.defaultdict(list)
    for (d, t, rc, h), r in R.items():
        try: sm, q = float(r["scr_min"]), float(r["tab_t1"])
        except (ValueError, KeyError): continue
        if q > 1.01: SCR[(d, t, rc)].append((sm, q))
    sh = {}; bets = []; tabbets = 0; opened = collections.defaultdict(set); tabraces = set(); races = set()
    for (d, t, rc, h), r in sorted(R.items()):
        if (d, t) not in sh: sh[(d, t)] = sheet(d, t)
        if sh[(d, t)] is None: continue
        races.add((d, t, rc)); f = firsts(r)
        if "tab" in f: tabraces.add((d, t, rc))
        for k in f: opened[k].add((d, t, rc))
        st = sh[(d, t)].get((rc, h))
        if not st or r["scr_min"] or "tab" not in f: continue
        units = lambda pr, fl=1.0: sum(u for lo, hi, u in st if lo * fl <= pr <= hi)
        if not units(f["tab"][0]): continue
        J = dt.datetime.strptime(r["jump_utc"], "%Y-%m-%dT%H:%M")
        done = r["pos"] != ""; won = r["pos"] == "1"
        for k in ["tab"] + OPENED + TO_OPEN:
            if k not in f: continue
            pr, m = f[k]; u = units(pr, 1.0 if k == "tab" else other_floor(d, t))
            ded = min(0.9, sum(0.95 / q for sm, q in SCR[(d, t, rc)] if sm > m)) if won else 0.0
            bets.append(dict(ded=ded, bk=k, d=d, t=t, rc=rc, h=r["name"], price=pr, tab=f["tab"][0], stake=round(u * a.unit), out=J + dt.timedelta(minutes=m),
                             back=J + dt.timedelta(minutes=15), done=done, won=won, early=m < f["tab"][1], lag=m - f["tab"][1]))
    print(f"{a.a} to {a.b}: {len(races)} races with orders, TAB open on {len(tabraces)}; {sum(b['bk'] == 'tab' for b in bets)} horses were a bet at TAB's open")
    print("| Bookie | Races open (of TAB's) | Bets | $ on | Before TAB | Median mins after TAB | Account needed | Settled | Before deductions | After (estimated) |"); print("|---|---|---|---|---|---|---|---|---|---|")
    tot = collections.Counter()
    for k in ["tab"] + OPENED + TO_OPEN:
        x = [b for b in bets if b["bk"] == k and b["stake"] > 0]; on = sum(b["stake"] for b in x)
        ev = sorted([(b["out"], 1, b["stake"]) for b in x] + [(b["back"], 0, -(b["stake"] * b["price"] if b["won"] else 0)) for b in x if b["done"]])
        need = run = 0
        for _, _, v in ev: run += v; need = max(need, run)
        s = [b for b in x if b["done"]]; pl = sum(b["stake"] * (b["price"] - 1) if b["won"] else -b["stake"] for b in s)
        net = sum(b["stake"] * (b["price"] * (1 - b["ded"]) - 1) if b["won"] else -b["stake"] for b in s)
        lag = sorted(b["lag"] for b in bets if b["bk"] == k)
        print(f"| {k} | {len(opened[k] & tabraces)}/{len(tabraces)} | {len(x)} | ${on:,.0f} | {sum(b['early'] for b in x)} | {lag[len(lag) // 2]:.0f} | ${need:,.0f} | {len(s)} | ${pl:+,.0f} | ${net:+,.0f} |" if lag else f"| {k} | {len(opened[k] & tabraces)}/{len(tabraces)} | - | | | | | | |")
        if k != "tab":
            g = "opened" if k in OPENED else "to open"; tot[g, "on"] += on; tot[g, "need"] += need; tot[g, "n"] += len(x); tot[g, "pl"] += pl; tot[g, "net"] += net
    for g in ("opened", "to open"): print(f"TOTAL {g}: {tot[g, 'n']} bets, ${tot[g, 'on']:,.0f} on, accounts need ${tot[g, 'need']:,.0f}, settled profit ${tot[g, 'pl']:+,.0f} before deductions, ${tot[g, 'net']:+,.0f} after (estimated)")
    if a.detail:
        for b in bets: print(b["d"], b["t"], f"R{b['rc']}", b["h"], b["bk"], b["price"], f"tab {b['tab']}", f"${b['stake']}", f"{b['lag']:+.0f}m")


if __name__ == "__main__": main()
