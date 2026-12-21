"""Paper tracker of the ten Betfair SP rules for every state other than Victoria (21 Dec 2026, founder: "Yep give
Betfair a go"). The rules and the scoring are track_rules.py's, unchanged: 1u per bet at BSP, 8% commission, a lay is
1u of the backer's stake, first starters never count. PAPER ONLY: no lay or Betfair bet is placed from this.

It reads data/state_bets:
  meetings.csv                    prefix,state,priced (Melbourne time the meeting was priced),note
  <prefix>-g1-v6.json             the state model's own prices, as priced that day
  <prefix>-g1-first-starters.json
  <prefix>-prices.txt             carries fk_open
  <prefix>-results.txt            scripts/meeting_results.py output (fk experiment, script meeting_results.py)
and rebuilds data/state_bets/rule-tracker.csv from scratch each run.
    python3.13 track_rules_states.py
"""
import collections, csv, os
import track_rules as tr

SB = os.path.join(tr.REPO, "data/state_bets")
tr.L, tr.ARCH = SB, os.path.join(SB, "results-archive")      # results() and opens() read these


def main():
    res = tr.results()
    meets = list(csv.DictReader(open(f"{SB}/meetings.csv")))
    bets, missing = [], []
    for m in sorted(meets, key=lambda m: m["prefix"]):
        pre = m["prefix"]; f = f"{SB}/{pre}-g1-v6.json"
        mid = f"{pre[11:]}-{pre[:10].replace('-', '')}"
        if not os.path.exists(f) or mid not in res: missing.append(pre); continue
        for b in tr.meeting_bets(pre, f, res[mid], tr.opens(pre)):
            bets.append(dict(state=m["state"], **b))
    with open(f"{SB}/rule-tracker.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(bets[0]) if bets else ["state", "date"]); w.writeheader(); w.writerows(bets)
    done = {b["date"] + b["meeting"] for b in bets}
    print(f"{len(done)} meetings settled, {len(bets)} paper bets -> data/state_bets/rule-tracker.csv"
          + (f"; no results yet: {', '.join(missing)}" if missing else ""))
    if not bets: return
    states = sorted({b["state"] for b in bets})
    line = lambda g: f"{len(g):4d} {sum(b['won'] for b in g):3d} won ({sum(1 / b['bsp'] for b in g):5.1f}) {sum(b['units'] for b in g):+8.2f}u ${sum(b['units'] for b in g) * tr.UNIT:+8,.0f}"
    print("\nBy state, all ten rules:")
    for s in states: print(f"  {s:4} {line([b for b in bets if b['state'] == s])}")
    print(f"  {'ALL':4} {line(bets)}")
    print("\nBy rule, all states:")
    for key, side, desc, _ in tr.RULES: print(f"  {desc:52} | {line([b for b in bets if b['rule'] == key])}")
    print("\nBy state and rule (units):")
    print("  " + f"{'rule':12}" + "".join(f"{s:>9}" for s in states))
    for key, *_ in tr.RULES:
        print("  " + f"{key:12}" + "".join(f"{sum(b['units'] for b in bets if b['rule'] == key and b['state'] == s):+9.2f}" for s in states))


if __name__ == "__main__":
    main()
