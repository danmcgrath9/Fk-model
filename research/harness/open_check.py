"""What we got against what TAB opened at (26 Dec 2026, founder: "add a check to open price of what we should of got").
    python3 research/harness/open_check.py <the day file from process_paper.py>
Every real order whose race has opened, beside TAB's first price as Betwatch recorded it:
    got        TAB took it: our price against the open
    missed     the open was inside our range and no bet was taken: we should have had it
    lucky      the open was outside our range, but the price had moved inside it by the time the order went in
    right      the open was outside our range and nothing was taken
    no open    the order fired but Betwatch has no first price for the horse yet (or Betwatch is behind)
Betwatch's first price and the price Betmatic saw are read seconds apart, so a small gap either way is the clock, not a fault."""
import json, sys


def check(day):
    first = {(r["track"], r["race"], x[0]): x[4] for r in day["sheet"].values() for x in r["runners"]}
    out = []
    for o in (day.get("live") or {}).get("orders", {}).values():
        if "end" not in o:
            continue
        k = (o["track"], o["race"], o["no"]); p = first.get(k); bets = o.get("bets") or []
        won = next((b for b in bets if b.get("submit_result") == "Success" and float(b.get("amount") or 0) > 0), None); inside = p is not None and o["lo"] <= p <= o["hi"]
        out.append({"track": o["track"], "race": o["race"], "no": o["no"], "horse": o["horse"], "min": o["lo"], "open": p, "got": won and float(won["current_odds"]), "amount": won and float(won["amount"]),
                    "seen": float(bets[0]["current_odds"]) if bets and bets[0].get("current_odds") else None, "why": "" if won else (bets[0].get("submit_error") or "") if bets else o["end"],
                    "what": ("got" if inside or p is None else "lucky") if won else "no open" if p is None else "missed" if inside else "right"})
    return out


def totals(rows):
    """For a win on every bet taken: what they pay at our price and at the open, on the bets that have both."""
    b = [r for r in rows if r["got"] and r["open"]]; at = lambda c: sum(r["amount"] * r[c] for r in b)
    return {"bets": len(b), "better": sum(r["got"] > r["open"] for r in b), "same": sum(r["got"] == r["open"] for r in b), "worse": sum(r["got"] < r["open"] for r in b),
            "pays_got": round(at("got"), 2), "pays_open": round(at("open"), 2), "gap": round(at("got") / at("open") - 1, 4) if b else None}


if __name__ == "__main__":
    rows = check(json.load(open(sys.argv[1]))); order = ["got", "lucky", "missed", "no open", "right"]
    for r in sorted(rows, key=lambda r: (order.index(r["what"]), r["track"], r["race"], r["no"])):
        if r["what"] != "right":
            print(f"{r['what']:8} {r['track']} R{r['race']} No {r['no']} {r['horse']}: open {r['open']}, min {r['min']}, got {r['got'] or '-'}" + (f", Betmatic saw {r['seen']} ({r['why']})" if not r["got"] else ""))
    print({w: sum(r["what"] == w for r in rows) for w in order}); print(totals(rows))
