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
TEN = list(tr.RULES)

# Each state's own best rules from its 2026-only search (t_state_bsp_scan.py with FK_FROM=2026-01-01, 21 Dec 2026;
# docs/STATE_RESULTS_2026-12-21.md). Tracked on paper beside the ten in EVERY state
# (founder, 21 Dec: "keep track of all betfair, or try other rules on other states, but keep tracking all of them").
OWN = {
    "SA": [("SA_B1215x15", "BACK", "SA own: back $12-$15, ours >= 1.5x BSP", lambda r: 12 <= r["bsp"] < 15 and r["ours"] >= 1.5 * r["bsp"]),
           ("SA_L1215x125", "LAY", "SA own: lay $12-$15, BSP >= 1.25x ours", lambda r: 12 <= r["bsp"] < 15 and r["bsp"] >= 1.25 * r["ours"])],
    "NT": [("NT_L1525x125", "LAY", "NT own: lay $15-$25, BSP >= 1.25x ours", lambda r: 15 <= r["bsp"] < 25 and r["bsp"] >= 1.25 * r["ours"])],
    "TAS": [("TAS_L1525drift15", "LAY", "TAS own: lay $15-$25, drifted 1.5x from open", lambda r: 15 <= r["bsp"] < 25 and r["open"] and r["bsp"] >= 1.5 * r["open"])],
    "WA": [("WA_L2540worse125", "LAY", "WA own: lay $25-$40, ours >= 1.25x BSP", lambda r: 25 <= r["bsp"] < 40 and r["ours"] >= 1.25 * r["bsp"]),
           ("WA_B812x15", "BACK", "WA own: back $8-$12, ours >= 1.5x BSP", lambda r: 8 <= r["bsp"] < 12 and r["ours"] >= 1.5 * r["bsp"])],
    "QLD": [("QLD_L812x15", "LAY", "QLD own: lay $8-$12, BSP >= 1.5x ours", lambda r: 8 <= r["bsp"] < 12 and r["bsp"] >= 1.5 * r["ours"])],
}

# The wider search (t_state_bsp_scan2.py, 21 Dec 2026, founder: "keep trying rules for ALL states"): the best two
# per state that were up in all three parts of 2026. Also tracked in every state.
METRO = {"flemington", "caulfield", "moonee-valley", "sandown", "randwick", "rosehill", "canterbury", "warwick-farm", "kensington",
         "eagle-farm", "doomben", "ascot", "belmont", "morphettville", "morphettville-parks", "hobart", "launceston", "darwin"}
dr = lambda r, x: r["open"] and r["bsp"] >= x * r["open"]          # drifted x from the open
fm = lambda r, x: r["open"] and r["bsp"] * x <= r["open"]          # firmed x from the open
WIDE = [
    ("NSW_B2540dl_metro", "BACK", "NSW wide: back $25-$40, drifted 1.25x and BSP >= 1.25x ours, metro", lambda r: 25 <= r["bsp"] < 40 and dr(r, 1.25) and r["bsp"] >= 1.25 * r["ours"] and r["track"] in METRO),
    ("NSW_B812dl_4th", "BACK", "NSW wide: back $8-$12, drifted 1.25x and BSP >= 1.25x ours, 4th+ in market", lambda r: 8 <= r["bsp"] < 12 and dr(r, 1.25) and r["bsp"] >= 1.25 * r["ours"] and r["mrank"] >= 4),
    ("QLD_L812x15_notsat", "LAY", "QLD wide: lay $8-$12, BSP >= 1.5x ours, not Saturday", lambda r: 8 <= r["bsp"] < 12 and r["bsp"] >= 1.5 * r["ours"] and not r["sat"]),
    ("QLD_B1525dl_f8", "BACK", "QLD wide: back $15-$25, drifted 1.25x and BSP >= 1.25x ours, fields <= 8", lambda r: 15 <= r["bsp"] < 25 and dr(r, 1.25) and r["bsp"] >= 1.25 * r["ours"] and r["field"] <= 8),
    ("WA_B812x125_sprint", "BACK", "WA wide: back $8-$12, ours >= 1.25x BSP, under 1200m", lambda r: 8 <= r["bsp"] < 12 and r["ours"] >= 1.25 * r["bsp"] and 0 < r["dist"] < 1200),
    ("WA_L2540dw", "LAY", "WA wide: lay $25-$40, drifted 1.25x and ours >= 1.25x BSP", lambda r: 25 <= r["bsp"] < 40 and dr(r, 1.25) and r["ours"] >= 1.25 * r["bsp"]),
    ("SA_B1525fw", "BACK", "SA wide: back $15-$25, firmed 1.25x and ours >= 1.25x BSP", lambda r: 15 <= r["bsp"] < 25 and fm(r, 1.25) and r["ours"] >= 1.25 * r["bsp"]),
    ("SA_L47drift2", "LAY", "SA wide: lay $4-$7, drifted 2x from the open", lambda r: 4 <= r["bsp"] < 7 and dr(r, 2.0)),
    ("TAS_B1215dl", "BACK", "TAS wide: back $12-$15, drifted 1.25x and BSP >= 1.25x ours", lambda r: 12 <= r["bsp"] < 15 and dr(r, 1.25) and r["bsp"] >= 1.25 * r["ours"]),
    ("TAS_L812d_f8", "LAY", "TAS wide: lay $8-$12, drifted 1.25x, fields <= 8", lambda r: 8 <= r["bsp"] < 12 and dr(r, 1.25) and r["field"] <= 8),
    ("NT_L1525dl", "LAY", "NT wide: lay $15-$25, drifted 1.25x and BSP >= 1.25x ours", lambda r: 15 <= r["bsp"] < 25 and dr(r, 1.25) and r["bsp"] >= 1.25 * r["ours"]),
    ("NT_L812d_f911", "LAY", "NT wide: lay $8-$12, drifted 1.25x, fields of 9 to 11", lambda r: 8 <= r["bsp"] < 12 and dr(r, 1.25) and 9 <= r["field"] <= 11),
    # 21 Dec 2026, the same search on the borrowed-races models (now pricing SA, TAS, NT, QLD): the best new keepers
    ("SA_L1530x125_f8", "LAY", "SA pool: lay $1.50-$3, ours >= 1.25x BSP, fields <= 8", lambda r: 1.5 <= r["bsp"] < 3 and r["ours"] >= 1.25 * r["bsp"] and r["field"] <= 8),
    ("NT_L58dl_f8", "LAY", "NT pool: lay $5-$8, drifted 1.25x and BSP >= 1.25x ours, fields <= 8", lambda r: 5 <= r["bsp"] < 8 and dr(r, 1.25) and r["bsp"] >= 1.25 * r["ours"] and r["field"] <= 8),
    ("NT_L35d_1200", "LAY", "NT pool: lay $3-$5, drifted 1.25x, 1200m to 1599m", lambda r: 3 <= r["bsp"] < 5 and dr(r, 1.25) and 1200 <= r["dist"] < 1600),
    ("QLD_L35fm_top", "LAY", "QLD pool: lay $3-$5, firmed 1.25x, our top pick", lambda r: 3 <= r["bsp"] < 5 and fm(r, 1.25) and r["orank"] == 1),
    ("QLD_B47d15_f8", "BACK", "QLD pool: back $4-$7, drifted 1.5x, fields <= 8", lambda r: 4 <= r["bsp"] < 7 and dr(r, 1.5) and r["field"] <= 8),
    ("NSW_L47fm_short_notsat", "LAY", "NSW pool: lay $4-$7, firmed 1.25x, ours shorter than BSP, not Saturday", lambda r: 4 <= r["bsp"] < 7 and fm(r, 1.25) and r["ours"] < r["bsp"] and not r["sat"]),
    ("NSW_B2540x15_metro", "BACK", "NSW pool: back $25-$40, BSP >= 1.5x ours, metro", lambda r: 25 <= r["bsp"] < 40 and r["bsp"] >= 1.5 * r["ours"] and r["track"] in METRO),
]
ALL_OWN = [r for st in OWN for r in OWN[st]] + WIDE


def main():
    res = tr.results()
    meets = list(csv.DictReader(open(f"{SB}/meetings.csv")))
    bets, missing = [], []
    for m in sorted(meets, key=lambda m: m["prefix"]):
        pre = m["prefix"]; f = f"{SB}/{pre}-g1-v6.json"
        mid = f"{pre[11:]}-{pre[:10].replace('-', '')}"
        if not os.path.exists(f) or mid not in res: missing.append(pre); continue
        tr.RULES = TEN + ALL_OWN
        for b in tr.meeting_bets(pre, f, res[mid], tr.opens(pre)):
            # home: 1 when a state's own rule is scored in that state, 0 when it is scored somewhere else, blank for the ten
            # (founder, 23 Dec 2026: "States own rules should only apply there?"). The headline counts home rows only.
            own = b["rule"].split("_")[0] if "_" in b["rule"] and b["rule"].split("_")[0] in ("NSW", "QLD", "SA", "WA", "TAS", "NT") else ""
            bets.append(dict(state=m["state"], home=("" if not own else int(own == m["state"])), **b))
    with open(f"{SB}/rule-tracker.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(bets[0]) if bets else ["state", "date"]); w.writeheader(); w.writerows(bets)
    done = {b["date"] + b["meeting"] for b in bets}
    print(f"{len(done)} meetings settled, {len(bets)} paper bets -> data/state_bets/rule-tracker.csv"
          + (f"; no results yet: {', '.join(missing)}" if missing else ""))
    if not bets: return
    states = sorted({b["state"] for b in bets})
    line = lambda g: f"{len(g):4d} {sum(b['won'] for b in g):3d} won ({sum(1 / b['bsp'] for b in g):5.1f}) {sum(b['units'] for b in g):+8.2f}u ${sum(b['units'] for b in g) * tr.UNIT:+8,.0f}"
    ten = {k for k, *_ in TEN}; tb = [b for b in bets if b["rule"] in ten]
    print("\nBy state, Victoria's ten rules:")
    for s in states: print(f"  {s:4} {line([b for b in tb if b['state'] == s])}")
    print(f"  {'ALL':4} {line(tb)}")
    print("\nBy rule, all states:")
    for key, side, desc, _ in TEN: print(f"  {desc:76} | {line([b for b in bets if b['rule'] == key])}")
    hb = [b for b in bets if b["home"] == 1]
    print("\nEach state's own rules, in that state only (the headline for own rules):")
    for s in states: print(f"  {s:4} {line([b for b in hb if b['state'] == s])}")
    print(f"  {'ALL':4} {line(hb)}")
    for key, side, desc, _ in ALL_OWN:
        g = [b for b in hb if b["rule"] == key]
        if g: print(f"  {desc:76} | {line(g)}")
    print("\nThe states' own rules, in every state (home state first in the name; away rows are tracking only):")
    for key, side, desc, _ in ALL_OWN: print(f"  {desc:76} | {line([b for b in bets if b['rule'] == key])}")
    print("\nBy state and rule (units):")
    print("  " + f"{'rule':20}" + "".join(f"{s:>9}" for s in states))
    for key, *_ in TEN + ALL_OWN:
        print("  " + f"{key:20}" + "".join(f"{sum(b['units'] for b in bets if b['rule'] == key and b['state'] == s):+9.2f}" for s in states))


if __name__ == "__main__":
    main()
