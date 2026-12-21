"""The no-Mercer card for one race day's meetings in the other states: what filled at the open, from the sheets of record.

    FK_SCRATCH=<scratch> python3.13 states_opens.py 2026-12-23 [--pull] [--vic Track,Track] [--out CARD.json]

--pull first runs `fk odds` for the date and the day's states (one Get Meeting Summary a meeting, 5 credits each), so
the database holds each market's opening price. Then, one state at a time, `fk state inputs` and a fresh prices file
for every meeting in data/state_bets/meetings.csv on that date (the SHEET is never re-priced: the sheet of record stays).
An order fills when min_odds <= open <= max_odds; units are the sum of the filled orders; scratched horses are left off.
--vic adds Victorian meetings from data/live_bets, read as they stand (their prices files are kept by the live run).
Writes the card JSON for branding/mercer-tipping/tipcard.py and prints a line a meeting. PAPER ONLY.
"""
import csv, datetime as dt, json, os, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import price_run  # noqa: E402
from states_day import run_workflow, sh  # noqa: E402
from opens import parse_opens  # noqa: E402

REPO = Path("/home/user/fk-model"); SB = REPO / "data/state_bets"; LB = REPO / "data/live_bets"; P = Path(__file__).resolve().parent
S = Path(os.environ["FK_SCRATCH"])
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
fmt = lambda x: f"${x:.2f}"[:-3] if f"{x:.2f}".endswith(".00") else f"${x:.2f}"


def fills(folder, pre):
    """(bets, runners with an open, runners) for one meeting: the sheet's orders that fill at the open. TAB's first price
    when the prices file holds one (tab_open, from scripts/tab_first_from_betwatch.py), else Form King's (founder: the cards
    run on TAB's open; Form King's earlier opens for other states were averages, not TAB's)."""
    px = {}
    for l in open(folder / f"{pre}-prices.txt"):
        if l.startswith("#"): continue
        p = [x.strip() for x in l.split(",")]
        if len(p) < 3 or not p[0].isdigit(): continue
        fk, tab = parse_opens(", ".join(p[3:]))
        px[(int(p[0]), norm(p[1]))] = (None if p[2].upper().startswith("SCR") else (tab or fk), p[2].upper().startswith("SCR"))
    by = {}
    for o in csv.DictReader(open(folder / f"{pre}-betmatic-preopen.csv")):
        k = (int(o["race"]), norm(o["horse"])); op, scr = px.get(k, (None, True))
        if scr or op is None or op < float(o["min_odds"]) or (o.get("max_odds") and op > float(o["max_odds"])): continue
        b = by.setdefault(k, dict(race=int(o["race"]), horse=o["horse"], units=0.0, open=op, rated=float(o["our_price"])))
        b["units"] += float(o["stake_units"])
    live = [v for v in px.values() if not v[1]]
    return sorted(by.values(), key=lambda b: (b["race"], -b["units"])), sum(1 for v in live if v[0]), len(live)


def times(fn):
    t = {}
    if fn and Path(fn).exists():
        for l in open(fn):
            m = re.match(r"R(\d+) .*raw=(\S+)", l)
            if m: t[int(m.group(1))] = m.group(2).upper()
    return t


def main():
    a = sys.argv[1:]; date = a[0]; d = dt.date.fromisoformat(date)
    vic = a[a.index("--vic") + 1].split(",") if "--vic" in a else []
    out = a[a.index("--out") + 1] if "--out" in a else None
    rows = [r for r in csv.DictReader(open(SB / "meetings.csv")) if r["prefix"].startswith(date)]
    states = sorted({r["state"] for r in rows})
    if "--pull" in a and states:
        run_workflow("fk-odds.yml", {"key": "live", "date": date, "states": ",".join(states)})
    rt = {}
    for st in states:
        if run_workflow("fk-state-inputs.yml", {"state": st, "dates": date}) != "success":
            print(f"{st}: inputs run failed"); continue
        ind = S / "st" / f"{st}-{date}" / "open"
        shutil.rmtree(ind, ignore_errors=True); ind.mkdir(parents=True)
        sh("git fetch -q origin +pricing-states:refs/remotes/origin/pricing-states", cwd=REPO)
        sh(f"git archive origin/pricing-states | tar -x -C {ind}", cwd=REPO)
        if (ind / "STATE").read_text().strip() != st:
            print(f"{st}: the inputs branch holds another state, skipped"); continue
        for m in csv.DictReader(open(ind / "index.tsv"), delimiter="\t"):
            pre, mid = m["prefix"], m["meeting_id"]
            if not (SB / f"{pre}-betmatic-preopen.csv").exists(): continue
            head = open(SB / f"{pre}-prices.txt").readline().rstrip("\n")
            r = sh(f"python3.13 {P}/mkprices.py {ind}/{mid}/scratchings.md {ind}/{mid}/entry_numbers.md {SB}/{pre}-prices.txt \"{head}\"")
            if r.returncode: print(f"{st} {pre}: prices not refreshed: {(r.stderr or r.stdout)[-200:]}")
            rt[pre] = ind / mid / "race_times.md"
    card = dict(day=d.strftime("%A"), date=d.strftime("%-d %b"), brand=False, meetings=[]); tot = 0.0; n = 0
    todo = [(SB, r["prefix"], r["state"]) for r in rows] + [(LB, f"{date}-{t.lower().replace(' ', '-')}", "VIC") for t in vic]
    for folder, pre, st in todo:
        name = pre[11:].replace("-", " ").title()
        if not (folder / f"{pre}-prices.txt").exists(): print(f"{st} {name}: no prices file"); continue
        bets, withopen, runners = fills(folder, pre)
        if not withopen:
            print(f"{st} {name}: market not open yet"); continue
        tm = times(rt.get(pre) or next(iter(sorted((S / "st").glob(f"{st}-{date}/*/{'*'}/race_times.md"))), None)) if st != "VIC" else {}
        u = sum(b["units"] for b in bets); tot += u; n += len(bets)
        print(f"{st} {name}: {len(bets)} bets at the open, {u:.2f}u ({withopen} of {runners} runners have an open)")
        if bets:
            card["meetings"].append(dict(name=f"{name} ({st})" if st != "VIC" else name, note="", bets=[
                dict(race=b["race"], time=tm.get(b["race"], ""), horse=b["horse"], price=fmt(b["open"]), units=f"{b['units']:.2f}u", rated=fmt(b["rated"])) for b in bets]))
    print(f"TOTAL {n} bets, {tot:.2f}u")
    if out:
        json.dump(card, open(out, "w"), indent=1); print("wrote", out)


if __name__ == "__main__":
    main()
