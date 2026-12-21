"""Follow TAB's open onto the other bookmakers (21 Dec 2026, founder: "would we get a notification of tab bets, then
change the order for the others?" ... "Yep do it").

The rule (t_books_tab_missed.py, VIC/NSW/QLD 2026): another bookmaker's own open is only worth betting on a horse that
TAB's open ALSO filled (+27% on stake); on horses TAB missed, the other bookmakers' fills roughly break even (+3% when
they open within the hour, -4% later). TAB is the signal; the other bookmakers only get more money on.

How it runs: the TAB sheet is sent as now (betmatic_send.py send, Market Open). This watcher then reads that send's
ledger every minute; the moment a TAB bet on a horse is placed (submit_result Success), every order row for that horse
is copied from the TAB sheet to a follow-up sheet per bookmaker and sent to that bookmaker's session as Market Open bets
(same minimum and maximum odds; each bookmaker fills on its own opening price). Most bookmakers open 10-16 minutes after
TAB (Unibet and Betr about an hour later), so a one-minute watcher is in time for about 75-85% of them.

    python follow_tab.py ORDERS.csv --unit 50 --follow Sportsbet:638357,Ladbrokes:123456:mbl [--hours 6] [--send]

--follow  BOOKIE:SESSION[:mbl[:METRO_LIMIT]] for each bookmaker; "mbl" marks a restricted account: each step's stake is
          cut so a winner at that step's minimum odds wins no more than the minimum bet limit ($1,000 country, the
          METRO_LIMIT on metro races: 2000 by default, 1000 for an operator under $5m turnover).
Dry run by default (prints what would follow); --send posts. State in ORDERS-follow-state.json, so a restart never
re-sends a horse, and every follow-up bet carries its own label (betmatic_send.py skips a label already on BetMatic).

NOT KNOWN YET: what BetMatic does with a Market Open bet sent to a bookmaker whose market is ALREADY open (the ~12-28%
that open before or with TAB). The docs say it "triggers when each bookmaker's market first becomes available". Prove it
with one $1 bet before relying on it; until then those bookmakers may simply miss that horse.
"""
import argparse, csv, json, os, sys, time
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import betmatic_send as bs  # noqa: E402

METRO = {"flemington", "caulfield", "moonee valley", "sandown", "randwick", "rosehill", "rosehill gardens", "warwick farm",
         "canterbury", "eagle farm", "doomben", "morphettville", "morphettville parks", "ascot", "belmont"}


def parse_follow(s):
    out = []
    for item in [x for x in s.split(",") if x.strip()]:
        p = item.strip().split(":")
        if len(p) < 2 or not p[1].isdigit():
            sys.exit(f"--follow {item!r}: want BOOKIE:SESSION_ID[:mbl[:METRO_LIMIT]] (session ids from 'check')")
        out.append(dict(bookie=p[0], session=p[1], mbl=len(p) > 2 and p[2].lower() == "mbl",
                        metro_limit=float(p[3]) if len(p) > 3 else 2000.0))
    return out


def capped(rows, unit, metro_limit):
    """Each step's stake cut so a winner at its minimum odds wins at most the limit (whole dollars, back into units)."""
    out = []
    for r in rows:
        lim = metro_limit if r["venue"].strip().lower() in METRO else 1000.0
        dollars = min(float(r["stake_units"]) * unit, lim / max(float(r["min_odds"]) - 1, 0.01))
        out.append(dict(r, stake_units=f"{dollars / unit:.4f}"))
    return out


def tab_filled(bm, ledger):
    """(race, number) of every horse with at least one TAB bet placed (submit_result Success) in the TAB ledger."""
    hit = set()
    for r in csv.DictReader(open(ledger)):
        for i in (r.get("notification_ids") or "").split("&"):
            if not i: continue
            got = bm.get(f"/bet/notification/{i}/")
            recs = got.get("bets", bs.results(got)) if isinstance(got, dict) else got
            recs = [x for x in (recs if isinstance(recs, list) else [recs]) if isinstance(x, dict)]
            if any(x.get("submit_result") == "Success" and float(x.get("amount") or 0) > 0 for x in recs):
                hit.add((r["race"], r["number"]))
    return hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("orders"); ap.add_argument("--unit", type=float, required=True)
    ap.add_argument("--follow", required=True); ap.add_argument("--hours", type=float, default=6.0)
    ap.add_argument("--every", type=float, default=60.0, help="seconds between reads of TAB's fills")
    ap.add_argument("--ledger", help="the TAB send's ledger (default ORDERS-ledger.csv)")
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args()
    follow = parse_follow(a.follow)
    ledger = a.ledger or a.orders.replace(".csv", "-ledger.csv")
    if not os.path.exists(ledger):
        sys.exit(f"no TAB ledger at {ledger}: send the TAB sheet first (betmatic_send.py send ... --send)")
    rows = list(csv.DictReader(open(a.orders)))
    state_fn = a.orders.replace(".csv", "-follow-state.json")
    state = json.load(open(state_fn)) if os.path.exists(state_fn) else {}
    t_end = time.time() + a.hours * 3600
    print(f"following TAB on {os.path.basename(a.orders)} to {', '.join(f['bookie'] for f in follow)} for {a.hours:g}h"
          + ("" if a.send else " (DRY RUN)"), flush=True)
    while True:
        bm = bs.BM()
        hit = tab_filled(bm, ledger)
        for f in follow:
            done = set(state.get(f["bookie"], []))
            new = sorted(k for k in hit if f"{k[0]}-{k[1]}" not in done)
            if not new: continue
            pick = [r for r in rows if (r["race"], r["number"]) in set(new)]
            if f["mbl"]: pick = capped(pick, a.unit, f["metro_limit"])
            fn = a.orders.replace(".csv", f"-follow-{f['bookie'].lower()}.csv")
            fresh = not os.path.exists(fn)
            with open(fn, "a", newline="") as fh:   # the follow-up sheet grows as TAB fills; the send below takes only the new rows
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader() if fresh else None; w.writerows(pick)
            part = fn.replace(".csv", f"-{int(time.time())}.csv")
            with open(part, "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(pick)
            print(f"TAB filled {', '.join(f'R{r} No.{n}' for r, n in new)}: following to {f['bookie']} ({len(pick)} order rows"
                  + (", MBL cap" if f["mbl"] else "") + ")", flush=True)
            bs.send(SimpleNamespace(orders=part, unit=a.unit, session=f["session"], bookie=f["bookie"], attempts=60, now=False,
                                    best_price=False, allow_short=True, tag=f["bookie"].lower()[:4], race=None, number=None,
                                    send=a.send, code="Galloping", quiet=False, round_to=0))
            if a.send:
                state[f["bookie"]] = sorted(done | {f"{r}-{n}" for r, n in new})
                json.dump(state, open(state_fn, "w"))
        if time.time() > t_end:
            print("watch ended", flush=True); break
        time.sleep(a.every)


if __name__ == "__main__":
    main()
