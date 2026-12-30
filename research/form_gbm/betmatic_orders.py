"""BetMatic order file for a meeting (13 Oct 2026; tested in t_betmatic.py).

    python betmatic_orders.py DAYPREFIX GTAG OUT.csv [--times "1=3:00pm,2=3:30pm,..."] [--after-open]

BEFORE THE MARKET (default): every runner the live rules could bet gets a minimum odds. From 20 Oct 2026 (with
--drift) it is 0.95 x the lowest price at which the forecast-BSP blend p^0.15 x qBSP(t)^0.85 times the price reaches
the edge (see BLEND_W below). The 13 Oct rule, kept behind --no-blend, was
    min odds = 0.95 x (1.2 / p_model^0.82)^(1/0.78)
(the blend with the open, worked backwards, shaded 5%: t_betmatic.py found 5% recovers most of the bets the unshaded
formula misses without letting weak ones in) and a stake in up to eight price steps (the minimum x1 to x2), so the stake grows with the
price the market opens at: each step its own order carrying the extra stake the live stake rule (stake_rule.py)
gives at the next step's price, with our chance at that open taken from the same blend.
Filters: our price $1.60-$30 ($15 outside VIC and NSW, MAX_OURS), no first starters, no first-up/bounce blocks, EARLY-only runners only at $15 or shorter,
and nothing at 3x our price or more. BIG OVERLAYS (2 Nov 2026, t_stake_edge.py): an open at 2.2x our price or more
on a horse we rate under $8 carries double the stake (10u cap), one extra order from 2.2x our price to the ceiling. The race-level first-starter rule is SCRAPPED
(1 Nov 2026, founder: "switch it, lets go"; t_fs_half.py): races holding first starters are bet like any other.

AFTER THE OPEN (--after-open): only the bets that were value at the opening price on the sheet's exact blend
(DAYPREFIX-GTAG-open-bets.csv, from open_book.py), with the sheet's take-at as the minimum and the same tiers. A horse
that was not value at the open never gets an order, so drift-made value cannot fire one.
"""
import argparse, csv, json, math, os, sys

# THE CEILING (12 Nov 2026, founder: "Put the 3x ceiling up to 6x"): an open above CEILING x our price is not a bet. It was
# 3x from 14 Oct; the night research (research/form_gbm/night/README.md 3.1, 3.6, 3.10, 3.14) found 6x adds a quarter to a
# third to the backtest profit on both prices and in every period, and nothing above 6x.
CEILING = 6.0
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import stake_rule
L = os.path.join(here, "../../data/live_bets")
# SHADE is the edge every bet needs at the open. 0.95 everywhere except QLD, which needs 1.05 (founder, 22 Dec 2026: "I want
# more profit so the 1.05x makes sense"): QLD's thin-edge bets were worth about +2% at BSP; at 1.05 its 2026 ROI goes
# 25.0% to 29.7% (BSP-expected 28.1% to 36.7%) and BSP-expected profit +2,019u to +2,077u. pipeline/price_state.sh sets it.
# 31 Dec 2026 (founder: "Yep do it", every state): every minimum 5% lower, 0.95 -> 0.9025 (QLD and WA 1.05 -> 0.9975).
# Re-tested on the field at TAB's open (t_open_field.py, t_lower_min_delay.py, t_lower_min_live.py): 2026 TAB $305,874 ->
# $324,187 at the open, $277,139 -> $298,657 twenty seconds after it, 10 of 12 months up; live sheets +$4,640. 10% lower adds nothing.
SHADE, TIERS = float(os.environ.get("FK_SHADE", "0.9025")), (1.0, 1.25, 1.5)
UNIT_DOLLARS = 50     # founder, 14 Nov 2026: "$50 units" (was $37.50 for the 13 Nov evening: "Can you do units at 37.50"; was $50 from 3 Nov evening: "Do $50 a bet and $200 a lay" (was $100 for an hour the same evening; before that (was $50 from 31 Oct; 31 Oct: "Make it $50 units" (was $37.50 from 28 Oct, $50 from 21 Oct, $25 before); sized so a $3,000 bank covers the bets out at once (the send workflow's unit input is what BetMatic gets)
# Short opens (founder, 16 Oct 2026: "do it for Moe and moving forward"; t_short_edge.py): when the TAB opens a runner
# under $4 the edge is 1.15, not 1.2. On the holdout the extra bets this lets in still beat the open like our normal ones
# (77% shortened after the open, open 1.23x BSP, against 83% and 1.31x for the live under-$4 bets); 1.10 and below fell
# to coin-flip. Built as two ladders per runner: the 1.2 ladder with every step under $4 lifted to $4.00 (fires only on
# an open of $4 or more), and a 1.15 ladder capped at $3.99 (fires only on an open under $4), so each open price meets
# exactly one rule and the stakes are the backtest's.
# THE FORECAST-BSP BLEND (founder, 19 Oct 2026: "switch models"; t_drift_blend_orders.py). With --drift, our chance at a
# step price t is p^W x qBSP(t)^(1-W), where qBSP(t) is the drift forecast's BSP chance for a horse opening at t
# (drift_forecast.Forecast.qbsp), instead of p^0.82 x t^-0.22 (the blend with the open). The market's own opening price
# is the weaker partner: it closes only part of the way to BSP, and the forecast says where BSP is likely to land. The
# minimum odds is 0.95 x the lowest price at which chance x price reaches the edge (1.2, or 1.15 under $4), under the
# same ceiling. Holdout from 3 Jun, forecast fitted only on earlier races: +564u against +475u (late, P 0.06 that it is
# no better), +1,037u against +801u (early, cross-fitted, P 0.01). --no-blend restores the 13 Oct rule.
BLEND_W = 0.15
GRID = [1.05 * (46.0 / 1.05) ** (k / 2999) for k in range(3000)]   # candidate prices for the blend's minimum odds
SHORT_OPEN, SHORT_EDGE = 4.0, 1.15
# METRO FIX (founder, 31 Oct 2026, after Derby Day: "Yes" to the fix at half stakes; t_metro_fix.py, t_metro_orders.py).
# At Flemington, Caulfield, Moonee Valley and Sandown the model overrates its picks (holdout from 3 Jun: 37 winners where it
# expected 53, +7% at the open). Our chance there leans 20% to the market before the live rule: at an open t it is
# C x p^0.8 x t^-0.2 (C 0.986, the median renormalisation), then the usual p^0.82 t^-0.22 blend. Holdout, as an order
# sheet: Jun-Jul +16% at the open (was +7%), Aug-Oct +26% (was +6%); still behind provincial and still loses at BSP,
# so metro stakes are halved until about 50 live metro bets show it holds.
METRO = {"flemington", "caulfield", "moonee valley", "sandown"}
# 1 Nov 2026 (founder: "we go back to normal stakes but we cap at $12"; t_price_bands.py): the overrating was the long
# prices. Metro fix bets at $12+ won 4 where the fix expected 9 (-24u); under $12 they won 23 against 24.5, as calibrated as
# provincial (196 v 197). Capped at $12 and back to full stakes: holdout +86u at +35.6% (halves +32% / +42%), worst
# drawdown 31u, against +62u at +19.6% uncapped.
# 26 Dec 2026 (founder: "Lift it"): THE $12 METRO CAP IS OFF. It rested on that one stretch of 4 winners against 9 expected.
# Re-run at TAB's first price (Betwatch) on every Melbourne metro race, Jul 2025 to 19 Dec 2026, own-state Victorian
# out-of-fold chances through the metro fix (scratch t_metro12_check.py): would-be bets at $12+ won 44 against 39.8
# expected (Betfair expected 45.2), +35% at flat stakes on 620; in the cap's own Jun-Oct window 13 against 10.2; under
# $12, 111 against 89.7, +39% on 430. Since the cap (1 Nov) it blocked 38: 2 won against 2.3 expected. Not yet re-run
# on the live model's own holdout (t_metro_fix.py is not in the repo). The metro fix itself (the 20% lean to the
# market) stays. FK_METRO_MAX_OPEN=12 puts the cap back.
METRO_MAX_OPEN = float(os.environ.get("FK_METRO_MAX_OPEN", "1e9"))
# The longest price we bet at (founder, 21 Dec 2026: "Yep add them to Vic and NSW"): $30 in Victoria and NSW, $15 in
# every other state. The $15-$30 horses re-run at TAB's first price, 2026 (t_state_tabfirst_check.py): VIC country +98u
# made / +152u expected at Betfair SP on 358u, NSW +249u / +207u on 483u; thin or negative elsewhere. Metro meetings
# reach it too since the $12 metro cap came off (26 Dec 2026). pipeline/price_state.sh sets FK_MAX_OURS=15 for every state but NSW.
MAX_OURS = float(os.environ.get("FK_MAX_OURS", "30"))
# 24 Dec 2026 (founder: "Yes cancel and re send"): orders for our TOP_N shortest-rated runners a race only. BetMatic
# works a race's orders one at a time, so 15 to 20 orders a race reached the bot 10 to 11 seconds after the open and the
# price had gone; with about 8 they are all there in about 6. On 2026 at TAB's first price the top 3 kept 87% of the
# profit at the same ROI, and on the live record (2 Nov to 23 Dec) they made more than every bet together
# (docs/MARKET_OPENS.md). FK_TOP_N=0 sends every runner in the band, as before.
TOP_N = int(os.environ.get("FK_TOP_N", "3"))
METRO_W, METRO_C, METRO_STAKE = 0.8, 0.986, 1.0
# BIG OVERLAYS (founder, 2 Nov 2026: "NIce fucking love it"; t_stake_edge.py). The live stake does not grow with the
# overlay at the open (about 2u in every edge band), yet bets that OPEN at 2.2x our price or more made +99% on the
# holdout. When the open is 2.2x our price or more and we rate the horse under $8, the stake is doubled, 10u cap kept.
# Holdout 3 Jun - 13 Oct, every live rule: +1,556u (+59.4%) against +1,236u (+52.6%), worst drawdown 58u v 52u, profit /
# drawdown 26.8 v 23.8, both halves up; about 6 bets a week. The thresholds were chosen on that holdout, so expect less.
# As orders: every step at or above 2.2x our price carries double its total, and a step is added at 2.2x itself when
# the ladder has none there. Pre-open sheets only: the test is at the open, not after it.
BIG_OVERLAY, BIG_OVERLAY_UNDER, BIG_OVERLAY_MULT = 2.2, 8.0, 2.0   # 14 Oct: 3 steps sized at the next step: same holdout profit as 8 (+801u), at most 3 bets a horse (t_monthly.py)


def tiers(min_odds, cap, chance_at, only_ride, field, mult_at=None):
    """[(price, extra stake, total stake)]: each step adds what the stake rule gives at the NEXT step's price over the
    steps before it, so a horse opening anywhere in a step is staked as if at the top of it (14 Oct 2026,
    t_betmatic_tiers.py: 8 steps sized this way made 18% more on the holdout than 3 steps sized at their own price,
    at the same ROI). The last step is sized at its own price.
    mult_at(t): the firm/drift multiplier at a step's own price (drift_forecast.py, 18 Oct 2026); the step's total is
    the stake rule's total times it, capped at the stake rule's maximum."""
    ts = [round(min_odds * m, 2) for m in TIERS if min_odds * m < cap]
    out, prev = [], 0.0
    for k, t in enumerate(ts):
        tp = ts[k + 1] if k + 1 < len(ts) else t
        s = stake_rule.stake(chance_at(tp), tp, only_ride, field)
        if mult_at is not None:
            s = round(min(stake_rule.MAX_UNITS, s * mult_at(t)), 2)
        if s - prev >= 0.01:
            out.append((t, round(s - prev, 2), s)); prev = s
    return out


def big_overlay(ts, ours, lo):
    """ts [(price, extra, total)] -> (ts with every step at or above the 2.2x-our-price line doubled (10u cap) and a step
    added on the line when the ladder has none there, the line). lo: the band's lowest price (the "open4+" ladder fires
    only at $4+, so its line is never under $4). Unchanged, with line None, when we rate it $8+ or the line is past the
    ceiling the caller checks."""
    if not ts or ours >= BIG_OVERLAY_UNDER:
        return ts, None
    line = max(lo, math.ceil(BIG_OVERLAY * ours * 100 - 1e-6) / 100)   # rounded UP: never fires under 2.2x
    tot = [(t, total) for t, _, total in ts]
    below = [total for t, total in tot if t <= line]
    new = [(t, total if t < line else min(stake_rule.MAX_UNITS, BIG_OVERLAY_MULT * total)) for t, total in tot]
    if below and not any(abs(t - line) < 0.005 for t, _ in tot):
        new.append((line, min(stake_rule.MAX_UNITS, BIG_OVERLAY_MULT * below[-1])))
    out, prev = [], 0.0
    for t, total in sorted(new):
        if total - prev >= 0.01:
            out.append((t, round(total - prev, 2), round(total, 2))); prev = total
    return out, line


def live_minimum(pm, blk, first_starter, is_metro):
    """Every rule that decides whether a runner is bet at the open and at what price, for one runner on the final field:
    pm = its model chance (re-spread over the final field), blk = its first-up block ("" if none), first_starter, and
    is_metro. Returns skip (the reason it is never bet, or None) and, when it can be bet: cap (the highest open that is
    still a bet), min_odds (the lowest open at the 1.2 edge, which an open of $4+ needs), min_short (the lowest open at
    the 1.15 edge, which an open under $4 needs), note and chance_at. base_cap / base_note are the cap and note before
    the metro fix, for the forecast-BSP blend (--drift), which prices its own minimum. The meeting page's "take at"
    reads the order sheet these rules write (page_takeat.py, 5 Nov 2026, founder: "why isn't the take at with ALL the
    rules"), so the page and the orders cannot disagree."""
    ours = 1 / pm
    if first_starter:
        return dict(skip="first starter: never bet")
    if blk and not blk.startswith("EARLY"):
        return dict(skip=f"first-up rule: {blk}")
    if not 1.6 <= ours <= MAX_OURS:
        return dict(skip=f"our price ${ours:.2f} is {'under $1.60' if ours < 1.6 else f'over ${MAX_OURS:g}'}")
    # Flemington straight forward runners: no ban; their chance is x0.7 in shade_back.py (1 Nov 2026, founder: ROI, not a ban)
    cap = min(CEILING * ours, 15.01 if blk.startswith("EARLY") else 1e9)   # EARLY cap $8 -> $15 (1 Nov 2026, founder; t_secup_cap.py: $8-12 +89%, $12-15 +42%, $15+ -24%)
    note = "EARLY: $15 or shorter only" if blk else ""
    out = dict(skip=None, base_cap=cap, base_note=note)
    if is_metro:
        k_ = METRO_C ** 0.82 * pm ** (0.82 * METRO_W); ex_ = 1 / (0.78 - 0.82 * (1 - METRO_W))
        out.update(cap=min(cap, METRO_MAX_OPEN), min_odds=round(SHADE * (1.2 / k_) ** ex_, 2),
                   min_short=round(SHADE * (SHORT_EDGE / k_) ** ex_, 2),
                   chance_at=lambda t, pm=pm: (METRO_C * pm ** METRO_W * t ** -(1 - METRO_W)) ** 0.82 * t ** -0.22,
                   note=(note + "; " if note else "") + ("metro fix, no bet at $%g+" % METRO_MAX_OPEN if METRO_MAX_OPEN < 1e8 else "metro fix"))
    else:
        out.update(cap=cap, min_odds=round(SHADE * (1.2 / pm ** 0.82) ** (1 / 0.78), 2),
                   min_short=round(SHADE * (SHORT_EDGE / pm ** 0.82) ** (1 / 0.78), 2),
                   chance_at=lambda t, pm=pm: pm ** 0.82 * t ** -0.22, note=note)
    return out


def no_gaps(rows):
    """23 Dec 2026 (founder: "yes fix the step"). The under-$4 ladder was capped at $3.99 and the $4+ ladder started at
    $4.00, so each open price met exactly one of them. BetMatic checks every order at its own instant, and a price
    that moves at the open can miss both: Graffiti Tycoon (Randwick R9, 26 Dec) showed $4.60 and $4.00 to the under-$4
    order (over its ceiling) and $3.90 to the $4+ order (under its floor), 4.06u lost on a horse that was a bet at all
    three prices; Champagne Sabre (Nhill R2) the same morning. Now the under-$4 steps carry the runner's real ceiling,
    and the $4+ steps hold only what they add on top of the under-$4 total, so every order is "this much more at this
    price or better" and no price between the floor and the ceiling can fall in a gap. The stake at each open price is
    the larger of the two ladders' totals: the same as before everywhere except where the under-$4 total is the
    bigger one just above $4 (the 1.15-edge ladder can out-stake the 1.2 ladder's first step), where the stake no
    longer dips."""
    by = {}
    for r in rows:
        by.setdefault((r["race"], r["horse"]), []).append(r)
    out = []
    for k, g in by.items():
        under = sorted((r for r in g if float(r["max_odds"]) < SHORT_OPEN), key=lambda r: float(r["min_odds"]))
        over = sorted((r for r in g if float(r["max_odds"]) >= SHORT_OPEN), key=lambda r: float(r["min_odds"]))
        if not under or not over:
            out += g; continue
        hi = over[0]["max_odds"]
        new, placed = [], 0.0
        for r in under:
            placed += float(r["stake_units"]); new.append(dict(r, max_odds=hi))
        target = 0.0
        for r in over:
            target += float(r["stake_units"])
            extra = round(max(placed, target) - placed, 2)
            if extra >= 0.01:
                placed = round(placed + extra, 2); new.append(dict(r, stake_units=f"{extra:.2f}"))
        tot = 0.0
        for i, r in enumerate(new, 1):
            tot = round(tot + float(r["stake_units"]), 2)
            r.update(order=f"{i} of {len(new)}", total_if_all_fire=f"{tot:.2f}u",
                     stake_dollars=f"{float(r['stake_units']) * UNIT_DOLLARS:.0f}")
        out += new
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefix"); ap.add_argument("gtag"); ap.add_argument("out")
    ap.add_argument("--times", default=""); ap.add_argument("--after-open", action="store_true")
    ap.add_argument("--v6", help="price file to use instead of DAYPREFIX-GTAG-v6.json (e.g. the version priced before the market)")
    ap.add_argument("--drift", metavar="DAY_NPZ", help="stake by the firm/drift forecast (drift_forecast.py): the day's "
                                      "final-field npz the model file was priced from; the forecast model is read from --drift-dir")
    ap.add_argument("--no-blend", action="store_true", help="price the orders on the 13 Oct blend with the open "
                    "(p^0.82 x t^-0.22) instead of the forecast-BSP blend")
    ap.add_argument("--drift-dir", default=os.environ.get("FK_MODEL_DIR", "."), help="directory holding drift_model.txt and drift_meta.json")
    ap.add_argument("--numbers", help="entry_numbers.py output (race|number|name|emergency|scratched): adds the saddlecloth "
                                      "number BetMatic bets on (default DAYPREFIX-entry-numbers.txt if it exists)")
    a = ap.parse_args()
    B = f"{L}/{a.prefix}-{a.gtag}"
    times = dict(x.split("=", 1) for x in a.times.split(",") if "=" in x)
    v = json.load(open(a.v6 or f"{B}-v6.json"))
    date, venue = a.prefix[:10], a.prefix[11:].replace("-", " ").title()
    is_metro = venue.lower() in METRO   # metro fix: 20% market lean (31 Oct 2026), $12 cap and full stakes (1 Nov 2026)
    import re
    nm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    nums_fn = a.numbers or (f"{L}/{a.prefix}-entry-numbers.txt" if os.path.exists(f"{L}/{a.prefix}-entry-numbers.txt") else None)
    numbers, out_ = {}, set()
    if nums_fn:
        for l in open(nums_fn):
            pa = l.strip().split("|")
            if len(pa) == 5 and pa[0].isdigit() and pa[1].isdigit():
                numbers[(int(pa[0]), nm(pa[2]))] = pa[1]
                if pa[3] == "True" or pa[4] == "True":
                    out_.add((int(pa[0]), nm(pa[2])))
    for pf in (f"{L}/{a.prefix}-prices-fields.txt", f"{L}/{a.prefix}-prices.txt"):   # SCR in a fields/prices file = out
        if os.path.exists(pf):
            for l in open(pf):
                pa = [x.strip() for x in l.split("#")[0].split(",")]
                if len(pa) >= 3 and pa[0].isdigit() and pa[2].upper().startswith("SCR"):
                    out_.add((int(pa[0]), nm(pa[1])))
    if not out_ and not nums_fn:
        print("WARNING: no entry-numbers or fields file, so emergencies and scratchings cannot be checked. Build orders "
              "only on a model file priced on the final field.")
    # FINAL FIELD ONLY (14 Oct 2026, t_overlap.py): the 5-9 Oct files were priced with emergencies and scratched horses
    # still in, so the runners who ran held only 81-90% of the probability, every price came out ~15% too long, and the
    # forward test staked half what the same races support. Emergencies and scratched runners are dropped here and each
    # race's model probability is re-spread over the runners left, so an order is never priced against a horse that will
    # not run. A race whose runners held under 97% before the re-spread is named: the model file was made before the
    # final field and should be re-made.
    dropped = [r for r in v if (int(r["race"]), nm(r["horse"])) in out_]
    v = [r for r in v if (int(r["race"]), nm(r["horse"])) not in out_]
    tot = {}
    for r in v:
        tot[int(r["race"])] = tot.get(int(r["race"]), 0.0) + r.get("p_model", r["p"])
    low = {rc: t for rc, t in tot.items() if abs(t - 1) > 0.03}
    if dropped:
        print(f"final field: dropped {len(dropped)} emergencies/scratched runners from the model file")
    if low:
        print("WARNING: model probability of the final field, by race (re-spread to 1.00 for these orders; re-make the "
              "model file on the final field): " + ", ".join(f"R{rc} {t:.2f}" for rc, t in sorted(low.items())))
    v = [dict(r, p_model=r.get("p_model", r["p"]) / tot[int(r["race"])]) for r in v]
    field = {}
    for r in v:
        field[int(r["race"])] = field.get(int(r["race"]), 0) + 1
    rows = []
    FC, XR = None, {}
    if a.drift:   # firm/drift stakes (founder, 18 Oct 2026: drop the forecast-to-drift third, x2 on the forecast-to-firm third)
        import numpy as np, drift_forecast
        FC = drift_forecast.Forecast(a.drift_dir); U = np.load(a.drift, allow_pickle=True)
        uc = {str(c): j for j, c in enumerate(U["cols"])}; miss = [c for c in FC.cols if c not in uc]
        # a going-record column (f_goingForm_<band>_*) is only built when some runner in the meeting HAS a record on
        # that band, and it is blank for every runner without one (97% blank in training for "fast"), so its absence
        # means blank for the whole field (21 Oct 2026: no Ballarat runner had raced on a fast track). Anything else
        # missing still stops.
        blank = [c for c in miss if c.startswith("f_goingForm_")]; miss = [c for c in miss if c not in blank]
        if miss:
            sys.exit(f"STOP: the day file lacks {len(miss)} columns the drift model needs ({', '.join(miss[:5])}...)")
        if blank:
            print(f"drift model: {', '.join(blank)} absent from the day file (no runner has that going record), read as blank")
        Xd = np.asarray(U["X"], np.float32)
        Xd = np.concatenate([Xd, np.full((len(Xd), len(blank)), np.nan, np.float32)], 1) if blank else Xd
        uc.update({c: Xd.shape[1] - len(blank) + k for k, c in enumerate(blank)})
        sel = [uc[c] for c in FC.cols]
        for i in range(len(U["name"])):
            XR[(int(U["race_number"][U["race_idx"][i]]), nm(str(U["name"][i])))] = Xd[i, sel]
        print(("orders priced on the 13 Oct blend with the open (--no-blend)" if a.no_blend else
               f"orders priced on the forecast-BSP blend: chance = p^{BLEND_W:g} x forecast BSP chance^{1 - BLEND_W:g}"))
        print(f"firm/drift stakes: drift third x{drift_forecast.DRIFT_MULT:g}, firm third x{drift_forecast.FIRM_MULT:g} "
              f"(forecast thresholds {FC.t1:.3f} / {FC.t2:.3f})")
    nodrift, big = [], []

    def add(r, ours, min_odds, cap, chance_at, note, band=None):
        """band: None for one ladder; "open4+" lifts every step under SHORT_OPEN to it; "under4" keeps only the steps
        under SHORT_OPEN and caps them there. Steps are sized on the full ladder first, so the stakes match the backtest."""
        rc = int(r["race"])   # max_odds: the CEILING x our price (6x from 12 Nov, 3x before; EARLY $15) ceiling; an open above it is not a bet (14 Oct 2026)
        mult_at = None
        if FC is not None:
            xr = XR.get((rc, nm(r["horse"])))
            if xr is None:
                sys.exit(f"STOP: R{rc} {r['horse']} is not in the day file given to --drift")
            mult_at = lambda t, xr=xr, pm=r["p_model"], f=field[rc]: FC.mult(xr, pm, t, f)[0]
            ms = [mult_at(round(min_odds * mm, 2)) for mm in TIERS if min_odds * mm < cap]
            lab_ = {0.0: "drift", 1.0: "middle", 2.0: "firm"}
            fc_note = "forecast " + "/".join(lab_.get(x, f"x{x:g}") for x in ms) + " by step"
            note = (note + "; " if note else "") + fc_note
        ts = tiers(min_odds, cap, chance_at, r.get("only_ride", False), field[rc], mult_at)
        if FC is not None and not ts:
            nodrift.append(f"R{rc} {r['horse']}")
        hi = cap
        if band == "open4+":
            ts = [(max(t, SHORT_OPEN), extra, total) for t, extra, total in ts]
        elif band == "under4":
            ts = [x for x in ts if x[0] < SHORT_OPEN]; hi = min(cap, SHORT_OPEN - 0.01)
        if is_metro:
            ts = [(t, round(extra * METRO_STAKE, 2), round(total * METRO_STAKE, 2)) for t, extra, total in ts]
        line = None
        if not a.after_open:   # big overlays: x2 at an open of 2.2x our price or more, rated under $8 (2 Nov 2026)
            ts2, line = big_overlay(ts, ours, SHORT_OPEN if band == "open4+" else 0.0)
            if line is not None and line < hi and ts2 != ts:
                ts = ts2; big.append(f"R{rc} {r['horse']} (ours ${ours:.2f}): x2 from ${line:.2f}")
            else:
                line = None
        for k, (t, extra, total) in enumerate(ts, 1):
            nt = note if line is None or t < line else (note + "; " if note else "") + f"opens ${line:.2f}+ (2.2x ours): stake doubled"
            rows.append(dict(date=date, venue=venue, race=rc, jump=times.get(str(rc), ""), number=numbers.get((rc, nm(r["horse"])), ""), horse=r["horse"], bet="WIN",
                             min_odds=f"{t:.2f}", max_odds=f"{hi:.2f}", stake_units=f"{extra:.2f}", stake_dollars=f"{extra * UNIT_DOLLARS:.0f}",
                             order=f"{k} of {len(ts)}", total_if_all_fire=f"{total:.2f}u", our_price=f"{ours:.2f}", note=nt))

    if a.after_open:
        by = {(int(r["race"]), r["horse"]): r for r in v}
        seen = set()
        for b in csv.DictReader(open(f"{B}-open-bets.csv")):
            k = (int(b["race"]), b["horse"])
            if b["plan"] == "top_pick" or k in seen or k not in by:
                continue
            seen.add(k); ours = float(b["model_price"]); pb = 1 / ours
            add(by[k], ours, round(1.2 * ours + 0.004, 2), CEILING * ours, lambda t, pb=pb: pb, f"value at the open (${b['fk_open'] or b['open']})")
    else:
        fs = set(json.load(open(f"{B}-first-starters.json")))
        fu = json.load(open(f"{B}-first-up-blocks.json"))
        for r in v:
            k = f"{int(r['race'])}|{r['horse']}"; pm = r["p_model"]; ours = 1 / pm; blk = fu.get(k, "")
            lm = live_minimum(pm, blk, k in fs, is_metro)
            if lm["skip"]:
                continue
            cap, note = lm["base_cap"], lm["base_note"]
            if FC is not None and not a.no_blend:
                import numpy as np
                xr = XR.get((int(r["race"]), nm(r["horse"])))
                if xr is None:
                    sys.exit(f"STOP: R{r['race']} {r['horse']} is not in the day file given to --drift")
                f_ = field[int(r["race"])]
                g = np.array([t for t in GRID if t < cap])
                if not len(g):
                    continue
                val = pm ** BLEND_W * FC.qbsp(xr, pm, g, f_) ** (1 - BLEND_W) * g
                first = lambda E: round(SHADE * float(g[np.argmax(val >= E)]), 2) if (val >= E).any() else 1e9
                min_odds, min_short = first(1.2), first(SHORT_EDGE)
                ch = lambda t, pm=pm, xr=xr, f_=f_: float(pm ** BLEND_W * FC.qbsp(xr, pm, [t], f_)[0] ** (1 - BLEND_W))
            else:   # the live rule (metro fix included): one definition, shared with the meeting page's "take at"
                cap, note, min_odds, min_short, ch = lm["cap"], lm["note"], lm["min_odds"], lm["min_short"], lm["chance_at"]
            if min_odds < cap and SHORT_OPEN < cap:
                add(r, ours, min_odds, cap, ch, note, "open4+")
            if min_short < min(cap, SHORT_OPEN):
                add(r, ours, min_short, cap, ch, (note + "; " if note else "") + "opens under $4: edge 1.15", "under4")
    if TOP_N:
        rated = {}
        for x in rows:
            rated.setdefault(x["race"], {})[x["horse"]] = float(x["our_price"])
        keep = {(rc, h) for rc, d in rated.items() for h, pz in d.items() if pz <= sorted(d.values())[min(TOP_N, len(d)) - 1]}
        left_out = sorted({f"R{x['race']} {x['horse']}" for x in rows if (x["race"], x["horse"]) not in keep})
        rows = [x for x in rows if (x["race"], x["horse"]) in keep]
        if left_out:
            print(f"top {TOP_N} rated a race only: {len(left_out)} runners in the band left off the sheet")
    rows = no_gaps(rows)
    rows.sort(key=lambda x: (x["race"], x["horse"], float(x["min_odds"])))
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["date"]); w.writeheader(); w.writerows(rows)
    print(f"{a.out}: {len(rows)} orders on {len({(x['race'], x['horse']) for x in rows})} runners")
    if big:
        print(f"big overlays, stake doubled at 2.2x our price (10u cap): {'; '.join(big)}")
    if FC is not None and nodrift:
        print(f"forecast to drift at every step, no order (ladder dropped): {', '.join(sorted(set(nodrift)))}")


if __name__ == "__main__":
    main()
