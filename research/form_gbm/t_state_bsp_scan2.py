"""A wider search for a state's own Betfair SP rules (21 Dec 2026, founder: "keep trying rules for ALL states").

    python3.13 t_state_bsp_scan2.py DATASET.npz CHANCES.npy STATE

t_state_bsp_scan.py tried a BSP band and one condition. This adds a second filter on top (the BSP favourite, 2nd-3rd
in the market, 4th or longer, our top pick, field size, distance, metro or not, Saturday or not) and four conditions
that use our price and the market move together. 2026 only (Form King's open changed in Jan 2026), in three parts:
Jan-Apr, May-Aug, Sep-Dec. 1u at BSP, 8% commission, a lay is 1u of the backer's stake, first starters out.

The score is winners against what Betfair SP expects, in standard errors (a run of lays with no winner is not a
perfect score). With thousands of candidates many pass by luck, so two checks:
  - the search as a whole: rules picked on two parts are scored on the third, all three ways;
  - each rule: up in all three parts, and a rule that does not use the open must also be up in Jul-Dec 2025.
Totals only. Needs numpy alone.
"""
import datetime as dt, sys, numpy as np

path, pf, state = sys.argv[1], sys.argv[2], sys.argv[3].upper()
METRO = {"VIC": {"flemington", "caulfield", "moonee valley", "sandown", "sandown hillside", "sandown lakeside", "caulfield heath"},
         "NSW": {"randwick", "royal randwick", "rosehill", "rosehill gardens", "canterbury", "canterbury park", "warwick farm", "randwick kensington", "kensington"},
         "QLD": {"eagle farm", "doomben"}, "WA": {"ascot", "belmont", "belmont park"},
         "SA": {"morphettville", "morphettville parks"}, "TAS": {"hobart", "launceston"}, "NT": {"darwin", "fannie bay"}}[state]
z = np.load(path, allow_pickle=True)
p = np.load(pf).astype(float); ri = z["race_idx"]; nR = len(z["race_id"]); assert len(p) == len(ri)
rdate = np.asarray(z["date"]).astype(str); date = rdate[ri]
bsp = np.asarray(z["bsp"], float); op = np.asarray(z["open"], float); won = np.asarray(z["finish"], float) == 1
fs = np.asarray(z["X"][:, list(z["cols"]).index("firstStarter")], float) == 1
okb = np.isfinite(bsp) & (bsp > 1); has_w = np.bincount(ri, weights=won & okb, minlength=nR) > 0
ours = 1 / np.maximum(np.where(np.isfinite(p), p, np.nan), 1e-9)
base = okb & np.isfinite(p) & has_w[ri] & ~fs; ho = np.isfinite(op) & (op > 1)
field = np.bincount(ri, weights=okb, minlength=nR)[ri]
def rank_in_race(v):                       # 1 = smallest v in its race, among runners with a BSP
    o = np.lexsort((np.where(okb, v, np.inf), ri)); r = np.empty(len(ri), int)
    start = np.r_[0, np.flatnonzero(np.diff(ri[o])) + 1]; first = np.repeat(start, np.diff(np.r_[start, len(ri)]))
    r[o] = np.arange(len(ri)) - first + 1; return r
mrank = rank_in_race(bsp); orank = rank_in_race(ours)
dist = np.asarray(z["distance"], float)[ri]
metro = np.isin(np.char.lower(np.asarray(z["track"]).astype(str)), list(METRO))[ri]
sat = np.array([dt.date.fromisoformat(d).weekday() == 5 for d in rdate])[ri]

PARTS = [("Jan-Apr", "2026-01-01", "2026-05-01"), ("May-Aug", "2026-05-01", "2026-09-01"), ("Sep-Dec", "2026-09-01", "2027-01-01")]
T = [(date >= a) & (date < b) for _, a, b in PARTS]; Y25 = (date >= "2025-07-01") & (date < "2026-01-01")
BANDS = [(1.5, 3), (3, 5), (4, 7), (5, 8), (8, 12), (12, 15), (15, 25), (25, 40)]
ONE = np.ones(len(ri), bool)
PRIM = [("any runner", ONE, False)]
PRIM += [(f"BSP {x}x our price or more", bsp >= x * ours, False) for x in (1.25, 1.5, 2.0)]
PRIM += [(f"our price {x}x BSP or more", ours >= x * bsp, False) for x in (1.25, 1.5, 2.0)]
PRIM += [(f"firmed {x}x from the open", ho & (bsp * x <= op), True) for x in (1.25, 1.5, 2.0)]
PRIM += [(f"drifted {x}x from the open", ho & (bsp >= x * op), True) for x in (1.25, 1.5, 2.0)]
PRIM += [("firmed 1.25x and we had it shorter than BSP", ho & (bsp * 1.25 <= op) & (ours <= bsp), True),
         ("firmed 1.25x and our price 1.25x BSP or more", ho & (bsp * 1.25 <= op) & (ours >= 1.25 * bsp), True),
         ("drifted 1.25x and BSP 1.25x our price or more", ho & (bsp >= 1.25 * op) & (bsp >= 1.25 * ours), True),
         ("drifted 1.25x and our price 1.25x BSP or more", ho & (bsp >= 1.25 * op) & (ours >= 1.25 * bsp), True)]
SEC = [("", ONE), ("the BSP favourite", mrank == 1), ("2nd or 3rd in the market", (mrank == 2) | (mrank == 3)), ("4th or longer in the market", mrank >= 4),
       ("our top pick", orank == 1), ("fields of 8 or fewer", field <= 8), ("fields of 9 to 11", (field >= 9) & (field <= 11)), ("fields of 12 or more", field >= 12),
       ("under 1200m", dist < 1200), ("1200m to 1599m", (dist >= 1200) & (dist < 1600)), ("1600m or more", dist >= 1600),
       ("metro", metro), ("not metro", ~metro), ("Saturday", sat), ("not Saturday", ~sat)]
PL = {"Lay": np.where(won, -(bsp - 1), 0.92), "Back": np.where(won, (bsp - 1) * 0.92, -1.0)}
n26 = int((base & (date >= "2026-01-01")).sum()); MIN = 30 if n26 >= 15000 else 12

q = 1 / np.where(okb, bsp, np.nan)
def zs(m, side):   # winners against what Betfair SP expects, in standard errors; positive = good for that side
    d = (won[m] - q[m]).sum(); sd = np.sqrt((q[m] * (1 - q[m])).sum())
    return (d if side == "Back" else -d) / sd if sd > 0 else 0.0
C = []
for side in ("Back", "Lay"):
    pl = PL[side]
    for lo, hi in BANDS:
        band = base & (bsp >= lo) & (bsp < hi)
        for pn, pm, uo in PRIM:
            bp = band & pm
            if bp.sum() < 3 * MIN: continue
            for sn, sm in SEC:
                if sn and pn == "any runner" and sn == "the BSP favourite" and lo >= 8: continue
                m = bp & sm; ns = [int((m & t).sum()) for t in T]
                if min(ns) < MIN: continue
                m26 = m & (date >= "2026-01-01")
                if q[m26].sum() < 6: continue                      # under 6 expected winners is a lottery, not a rule
                C.append(dict(name=f"{side} ${lo:g}-${hi:g}, {pn}" + (f", {sn}" if sn else ""), ns=ns, u=[pl[m & t].sum() for t in T], z=[zs(m & t, side) for t in T],
                              zall=zs(m26, side), tot=pl[m26].sum(), n=int(m26.sum()), w=int(won[m26].sum()), e=q[m26].sum(), uo=uo, y25=pl[m & Y25].sum(), n25=int((m & Y25).sum())))
print(f"## {state}: wider Betfair SP rule search, 2026 only ({n26} runners; {len(C)} candidates with {MIN}+ bets in each part)\n")
up3 = [c for c in C if min(c["u"]) > 0]
print(f"Up in all three parts: {len(up3)} of {len(C)} ({len(up3) / max(len(C), 1):.0%}). With no edge at all, about 6% would be.\n")
print("### The search as a whole: rules picked on two parts, scored on the third")
gtot = gn = 0
for k, (lab, _, _) in enumerate(PARTS):
    o = [i for i in range(3) if i != k]
    for thr in (1.0, 1.5):
        pick = [c for c in C if c["z"][o[0]] >= thr and c["z"][o[1]] >= thr]
        tot = sum(c["u"][k] for c in pick); n = sum(c["ns"][k] for c in pick); pos = sum(c["u"][k] > 0 for c in pick)
        print(f"- scored on {lab}: the {len(pick)} rules with score {thr}+ in both other parts made {tot:+.0f}u ({n} bets, {tot / max(n, 1):+.3f}u a bet); {pos} of {len(pick)} up")
        if thr == 1.0: gtot += tot; gn += n
print(f"- all three ways at score 1.0+: {gtot:+.0f}u on {gn} bets, {gtot / max(gn, 1):+.3f}u a bet (rules overlap, so the per-bet figure is the one to read)\n")
keep = [c for c in up3 if c["zall"] >= 2.0 and (c["uo"] or c["y25"] > 0)]
print(f"### Rules up in all three parts, overall score 2.0+, and (when the open is not used) up in Jul-Dec 2025 too: {len(keep)}\n")
print("| rule | bets 2026 | won (BSP expects) | Jan-Apr | May-Aug | Sep-Dec | 2026 | per bet | Jul-Dec 2025 | score |\n|---|---|---|---|---|---|---|---|---|---|")
for c in sorted(keep, key=lambda c: -c["zall"])[:20]:
    y = "uses the open" if c["uo"] else f"{c['y25']:+.0f}u ({c['n25']})"
    print(f"| {c['name']} | {c['n']} | {c['w']} ({c['e']:.1f}) | {c['u'][0]:+.0f}u | {c['u'][1]:+.0f}u | {c['u'][2]:+.0f}u | {c['tot']:+.0f}u | {c['tot'] / c['n']:+.3f}u | {y} | {c['zall']:.1f} |")
