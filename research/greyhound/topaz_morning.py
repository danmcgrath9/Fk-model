"""The corrected blend at TAB's open, the morning TAB opens (18 Nov 2026, founder: "the GRV price is horrific, how
aren't we matching against TAB opening price")

The nightly card is made the evening before, when TAB has no price yet (TAB opens Victorian greyhounds at a median
7:25am, Test 92), so its rule reads GRV's evening price, which TAB's market does not agree with (the live tracker). The
corrected blend (Tests 80 and 81) is built to be matched against TAB's first price, and until now it has only been
matched after the races, by the tracker (variants 4 and 5). This prices it the same way on the morning itself:

  1. today's Victorian greyhound races from Betwatch, as they stand: TAB's field at its first price (the tracker's
     open_field), and each runner's latest TAB, Sportsbet and Ladbrokes prices
  2. last night's kept card_iso (CARDS_DIR) and the saved correction (MODEL_DIR), through topaz_iso.at_open: ours
     with Isolynx over TAB's field at its first price, blended at 0.54 / 0.67 and corrected
  3. the rule: the corrected price $2 to $15 and TAB's first price at least 1.1x it (and, marked, 1.2x); one unit flat,
     paper only

The bets, with TAB's first price and when, and TAB's price now, are SEALED to the card key (Betwatch's data and the
card's inputs are never shown in this public log); the log prints counts only.

    python research/greyhound/topaz_morning.py LABEL     (MORNING_DAY=YYYY-MM-DD, default today in Melbourne;
                                                          CARDS_DIR, MODEL_DIR, BETWATCH_API_KEY)
"""
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=pd.errors.PerformanceWarning)   # polls every few seconds, one line each

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import topaz_best                 # noqa: E402
import topaz_iso                  # noqa: E402
import topaz_round33 as R33       # noqa: E402
import topaz_sheet                # noqa: E402
import topaz_track as T           # noqa: E402
from greyhound import betwatch as B   # noqa: E402

MEL = ZoneInfo("Australia/Melbourne")
# 20 Nov 2026, founder: "stop sayin best model". Test 98's model is the OPEN model (our chance read against TAB's
# opening prices); ledger rows written before under its old name are read under the new one
BLEND, BEST = "corrected blend", "open model"
OLD_NAMES = {"best model": BEST}


def locations() -> tuple:
    """The states whose races are read from Betwatch: MORNING_LOCATIONS, comma separated, Victoria by default (21 Dec
    2026: SA's paper morning reads SA's races with SA's cards and models, never Victoria's)."""
    return tuple(s.strip().upper() for s in (os.environ.get("MORNING_LOCATIONS", "") or "VIC").split(",") if s.strip())


def latest_prices(races: list) -> dict:
    """(venue, race number, normalised name) -> TAB's latest price and when, and Sportsbet's and Ladbrokes' latest."""
    out = {}
    for r in races:
        for ru in r.get("runners", []):
            b = ru.get("books") or {}
            tab = sorted(((b.get("Tab") or {}).get("flucs") or []), key=lambda f: str(f[1]))
            out[(r.get("track"), str(r.get("number")), T.norm(pd.Series([ru.get("name") or ""]))[0])] = {
                "number": ru.get("number"), "bw_race": r.get("id"),
                "tab_now": tab[-1][0] if tab else None, "tab_now_at": tab[-1][1] if tab else None,
                "sportsbet_now": ((b.get("Sportsbet") or {}).get("last") or [None])[0],
                "ladbrokes_now": ((b.get("Ladbrokes") or {}).get("last") or [None])[0]}
    return out


def morning_bets(x: pd.DataFrame, now: dict) -> list:
    """The rule's bets at 1.1x, each with the 1.2x mark, the price needed at each, and TAB's first and latest price."""
    if x.empty:
        return []
    m11 = topaz_iso.bets(x, 1.1)
    m12 = topaz_iso.bets(x, 1.2)
    out = []
    for i in np.where(m11)[0]:
        r = x.iloc[i]
        fair, cut = 1 / float(r.p_corr), 1 - float(getattr(r, "res_ded", 0) or 0)
        lp = now.get((r.venue, str(r.race_no), T.norm(pd.Series([r.dog_name or ""]))[0]), {})
        out.append({"venue": r.venue, "race_no": str(r.race_no), "start": r.start, "box": str(r.card_box),
                    "dog": r.card_dog, "fair": round(fair, 3), "need_11": round(1 + (1.1 * fair - 1) / cut, 2),
                    "need_12": round(1 + (1.2 * fair - 1) / cut, 2), "at_12": bool(m12[i]), "tab_open": float(r.price),
                    "tab_open_at": r.tab_first_t, **lp})
    return sorted(out, key=lambda b: str(b["start"]))


def full_fields(races: list) -> set:
    """Races whose every runner not scratched has a TAB price. Only these are priced: a part-priced field would put
    the whole book on the dogs TAB has priced so far."""
    out = set()
    for r in races:
        live = [ru for ru in r.get("runners", []) if not ru.get("scratched")]
        if live and all(((ru.get("books") or {}).get("Tab") or {}).get("flucs") for ru in live):
            out.add(r.get("id"))
    return out


def detect(x: pd.DataFrame, races: list, now: datetime, day: str) -> list:
    """The bets of the races just priced, each with when it was seen and TAB's price then (its latest), and whether that
    price still cleared 1.1x: the paper bet is placed at that price, or missed."""
    stamp = now.astimezone(timezone.utc).isoformat(timespec="seconds")
    out = []
    for b in morning_bets(x, latest_prices(races)):
        p = b.get("tab_now")
        out.append({**b, "model": BLEND, "day": day, "detected_at": stamp, "tab_at_detect": p,
                    "placed": bool(p is not None and float(p) >= b["need_11"])})
    return out


def best_detect(xb: pd.DataFrame, races: list, now: datetime, day: str, name: str = BEST,
                margin: float = topaz_best.MARGIN) -> list:
    """The best model's bets in the races just priced: the 2-point margin at TAB's first price, our fair price under
    $15, the price it needs (1 / (our chance - 2 points)), the quarter-Kelly share of the bank; placed at TAB's price
    when seen if that still needs no more than it, else missed."""
    if xb is None or xb.empty or "best_bet" not in xb:
        return []
    stamp = now.astimezone(timezone.utc).isoformat(timespec="seconds")
    lp = latest_prices(races)
    out = []
    for _, r in xb[xb.best_bet.values].iterrows():
        p = float(r.p_best)
        cut = 1 - float(getattr(r, "res_ded", 0) or 0)          # TAB's price that still clears it after the reserves
        need = round(1 + (1 / (p - margin) - 1) / cut, 2)
        now_p = lp.get((r.venue, str(r.race_no), T.norm(pd.Series([r.dog_name or ""]))[0]), {})
        tp = now_p.get("tab_now")
        out.append({"model": name, "venue": r.venue, "race_no": str(r.race_no), "start": r.start,
                    "box": str(r.card_box), "dog": r.card_dog, "fair": round(1 / p, 3), "need": need,
                    "kelly": round(float(r.best_kelly), 4), "tab_open": float(r.price), "tab_open_at": r.tab_first_t,
                    **now_p, "day": day, "detected_at": stamp, "tab_at_detect": tp,
                    "placed": bool(tp is not None and float(tp) >= need)})
    return sorted(out, key=lambda b: str(b["start"]))


def card_cutoff(day: str) -> datetime:
    """When last night's card (and its band sheet) existed, for rows that do not carry the sheet's own time: 11pm
    Melbourne the night before the race day (the nightly card is made from 10:40pm)."""
    d = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=MEL) - timedelta(days=1)
    return d.replace(hour=23)


def opened_early(b: dict) -> bool:
    """TAB opened this market before the card and the sheet existed (21 Nov 2026: TAB priced all twelve Sandown races
    on Wednesday afternoon, three days early), so no order made the night before could have caught its first price."""
    t = B._ts(b.get("tab_open_at")) if b.get("tab_open_at") else None
    at = B._ts(b["sheet_at"]) if b.get("sheet_at") else card_cutoff(b["day"])
    return t is not None and t < at


def sheet_detect(rows: list, races: list, now: datetime, day: str) -> list:
    """The band sheet's orders that TAB's first price fired (topaz_sheet.fired), as paper bets: placed at TAB's first
    price, which is what a BetMatic market-open order is paid, with the dog's number for the result. Not placed when
    TAB opened the market before the sheet was made (opened_early): a market-open order cannot catch an open that
    came before it."""
    stamp = now.astimezone(timezone.utc).isoformat(timespec="seconds")
    lp = latest_prices(races)
    out = []
    for b in rows:
        now_p = lp.get((b["venue"], str(b["race_no"]), T.norm(pd.Series([b["dog"] or ""]))[0]), {})
        r = {**b, **{k: v for k, v in now_p.items() if k != "bw_race"}, "day": day, "detected_at": stamp,
             "tab_at_detect": b["tab_open"]}
        out.append({**r, "placed": not opened_early(r)})
    return out


def recheck_sheet(ledger: list) -> list:
    """Band-sheet rows kept before 21 Nov 2026 were placed even when TAB had opened the market before the sheet was
    made; an unsettled one is re-marked by the same rule as a new one (sheet_detect)."""
    return [{**b, "placed": not opened_early(b)} if b.get("model") in (topaz_sheet.SHEET, topaz_sheet.SMALL) and not b.get("settled") else b
            for b in ledger]


def tab_final(race: dict, number) -> float | None:
    """TAB's last price for the runner before the race (its latest TAB fluc in the settled race), or None."""
    for ru in race.get("runners", []):
        if str(ru.get("number")) == str(number):
            fl = sorted((((ru.get("books") or {}).get("Tab") or {}).get("flucs") or []), key=lambda f: str(f[1]))
            return float(fl[-1][0]) if fl else None
    return None


def scratched(race: dict, number) -> bool:
    """Whether the runner was scratched. A bet is struck only in a full field of dogs not scratched (full_fields), so a
    scratching of the bet's own dog came after the bet: TAB refunds it (11 Dec 2026: Dr. Autumn, Warragul R8 on
    10 Dec, was settled as a loss before this; the tracker, topaz_track.settle, always refunded it)."""
    for ru in race.get("runners", []):
        if str(ru.get("number")) == str(number):
            return bool(ru.get("scratched"))
    return False


def refund_scratched(rows: list, races: list) -> list:
    """Settled losers re-checked once against the day's races: a bet whose own dog was scratched becomes a refund
    (profit 0). Each row checked against its race is marked, so the ledger is fetched for this only once."""
    byid = {r.get("id"): r for r in races}
    out = []
    for b in rows:
        r = byid.get(b.get("bw_race"))
        if not b.get("settled") or b.get("scratch_checked") or not r:
            out.append(b)
            continue
        if not b.get("won") and scratched(r, b.get("number")):
            out.append({**b, "refund": True, "profit": 0.0, "scratch_checked": True})
        else:
            out.append({**b, "scratch_checked": True})
    return out


def to_recheck(ledger: list, day: str) -> list:
    """Days before `day` holding a settled loser not yet checked for its own dog's scratching. A scratching makes a
    deduction in the race, so only losers with one are looked at."""
    return sorted({b["day"] for b in ledger if b.get("settled") and not b.get("won") and not b.get("refund")
                   and not b.get("scratch_checked") and float(b.get("ded") or 0) > 0 and b["day"] < day})


def settle(rows: list, races: list) -> list:
    """Each placed paper bet settled on Betwatch's result: one unit at TAB's price when it was seen, less TAB's deduction
    for the dogs scratched after its first price; a bet whose own dog was scratched is refunded (scratched). A race
    with no result yet stays unsettled. Each also carries TAB's final price (20 Nov 2026, founder: "I need to see this
    profitable before it's live"): a price taken above TAB's final price is the edge showing itself in weeks, where the
    wins and losses need months."""
    byid = {r.get("id"): r for r in races}
    out = []
    for b in rows:
        if not b.get("placed") or b.get("settled"):
            out.append(b)
            continue
        r = byid.get(b.get("bw_race"))
        res = (r or {}).get("results")
        if not r or not res:
            out.append(b)
            continue
        first = res[0] if isinstance(res[0], list) else [res[0]]
        won = str(b.get("number")) in {str(v) for v in first}
        fr = R33.field_rows(r, times=(0,))
        ded = float(fr[0]["ded"]) if fr else 0.0
        paid = 1 + (float(b["tab_at_detect"]) - 1) * (1 - ded)
        fin = tab_final(r, b.get("number"))
        gone = scratched(r, b.get("number"))
        out.append({**b, "settled": True, "won": won and not gone, "ded": ded, "paid": round(paid, 4),
                    "profit": 0.0 if gone else round(paid - 1, 4) if won else -1.0, "tab_final": fin,
                    "scratch_checked": True, **({"refund": True} if gone else {})})
    return out


GIVEN_AFTER = 40.0


def given_price(race: dict, number, after: float = GIVEN_AFTER) -> float | None:
    """TAB's price for the runner in the feed `after` seconds after its own first TAB price (27 Dec 2026, Test 139: the
    bot saw $3.60, bet in the same second, and TAB gave $3.00, which the feed showed 40 seconds later). Its own, not the
    race's: TAB can price another dog of the race minutes before (Healesville R12, 13 Dec 2026). None when the feed has
    no price for it."""
    for ru in race.get("runners", []):
        if str(ru.get("number")) == str(number):
            fl = sorted(((B._ts(f[1]), f[0]) for f in ((ru.get("books") or {}).get("Tab") or {}).get("flucs") or []
                         if f and len(f) > 1 and B._ts(f[1]) is not None), key=lambda f: f[0])
            had = [p for t, p in fl if (t - fl[0][0]).total_seconds() <= after]
            return float(had[-1]) if had else None
    return None


GIVEN_RULE = 2                                     # bumped when the rule changes, so every row is marked once more by it


def add_given(rows: list, races: list) -> list:
    """The price TAB gave beside the price it showed, on each settled paper bet: tab_given; given_profit, a unit's result at
    it after the race's deduction; and given_share, the part of the stake it takes. The models' bets and the band sheet
    are taken whole at whatever TAB gave (given_under marks one under its minimum). The small sheet is what BetMatic
    holds, so each of its orders is taken or refused by its own range: a dog's lower order still goes on when its higher
    one is refused (Statue Of Time, 27 Dec 2026: shown $3.60, given $2.60). Its rows kept before the orders were (27 Dec
    2026) get no share, and BetMatic's own record stands for them. The record at the price shown (profit) is untouched."""
    byid = {r.get("id"): r for r in races}
    out = []
    for b in rows:
        if not b.get("placed") or not b.get("settled") or b.get("refund") or b.get("given_rule") == GIVEN_RULE:
            out.append(b)
            continue
        r = byid.get(b.get("bw_race"))
        g = given_price(r, b.get("number")) if r else None          # None: not known, and left out of given_clause
        share = None if g is None else 1.0
        if g is not None and b.get("model") == topaz_sheet.SMALL:
            o = b.get("orders") or []
            share = sum(k for lo, hi, k in o if lo - 1e-9 <= g <= hi + 1e-9) / sum(k for _, _, k in o) if o else None
        floor = next((float(b[k]) for k in ("need", "need_11", "low") if b.get(k)), 0.0)
        paid = 1 + (g - 1) * (1 - float(b.get("ded") or 0)) if g is not None else None
        b = {k: v for k, v in b.items() if k not in ("given_ok", "given_checked")}
        out.append({**b, "tab_given": g, "given_rule": GIVEN_RULE, "given_share": share,
                    "given_under": g is not None and g < floor - 1e-9,
                    "given_profit": None if g is None else round(paid - 1, 4) if b.get("won") else -1.0})
    return out


def given_clause(st: list, stake: list) -> str:
    """The settled bets at the price TAB gave: the units staked and won, and how many it gave under the minimum."""
    have = [(b, u * b["given_share"]) for b, u in zip(st, stake) if b.get("given_share") is not None]
    if not have:
        return ""
    staked, won = sum(u for _, u in have), sum(b["given_profit"] * u for b, u in have)
    return (f"; at the price TAB gave ({len(have)} known), {won:+.2f} units on {staked:.2f} staked "
            f"({won / staked if staked else 0:+.1%}), {sum(bool(b['given_under']) for b, _ in have)} under the minimum")


MISSED_FROM = "2026-12-22"


def settle_missed(rows: list, races: list) -> list:
    """What each bet we did not get would have made at TAB's first price, after its deduction (open_won, open_paid,
    open_profit), for the founder to see beside the record (22 Dec 2026: "keep track"). Never placed, never in a
    total. A race with no result yet is left for the next settle; a dog scratched makes nothing."""
    byid = {r.get("id"): r for r in races}
    out = []
    for b in rows:
        r = byid.get(b.get("bw_race"))
        if b.get("placed") or "open_won" in b or not (r or {}).get("results") or not b.get("tab_open"):
            out.append(b)
            continue
        res = r["results"]
        first = res[0] if isinstance(res[0], list) else [res[0]]
        gone = scratched(r, b.get("number"))
        won = not gone and str(b.get("number")) in {str(v) for v in first}
        fr = R33.field_rows(r, times=(0,))
        paid = 1 + (float(b["tab_open"]) - 1) * (1 - (float(fr[0]["ded"]) if fr else 0.0))
        out.append({**b, "open_won": won, "open_paid": round(paid, 4),
                    "open_profit": 0.0 if gone else round(paid - 1, 4) if won else -1.0})
    return out


def missed_line(rows: list) -> str:
    """The settled bets we did not get, at TAB's first price: counts and units, apart from every total (blank when
    there are none)."""
    m = [b for b in rows if not b.get("placed") and "open_won" in b]
    if not m:
        return ""
    st = [topaz_best.units_of(b["kelly"]) if b.get("kelly") is not None else 1.0 for b in m]
    return (f"not in the record: {len(m)} missed bet(s) at TAB's first price would have made "
            f"{sum(b['open_profit'] * u for b, u in zip(m, st)):+.2f} units, {sum(b['open_won'] for b in m)} won")


def add_bsp(ledger: list, bf_dir: str) -> list:
    """Betfair's starting price on each settled bet that has none yet (21 Dec 2026, founder: "add the Betfair SP
    column to the tracker"), from Betfair's free monthly ANZ files in BETFAIR_DIR, matched on the day and the dog's
    name within MORNING_LOCATIONS' states. A name twice in one day is left without a price, never guessed. Betfair
    publishes a month's file early the next month, so a day carries its BSP from then on; once kept it stays."""
    want = [b for b in ledger if b.get("placed") and b.get("settled") and not b.get("refund") and not b.get("bsp")]
    if not want or not bf_dir or not os.path.isdir(bf_dir):
        return ledger
    try:
        import gbm_v0
        bf = gbm_v0.load(bf_dir)
    except Exception as e:                               # no file published for these months yet
        print(f"Betfair SP: no file read ({type(e).__name__})")
        return ledger
    bf = bf[bf.STATE_CODE.isin(locations()) & (bf.WIN_BSP > 1)]
    bf = bf.assign(day=bf.date.dt.strftime("%Y-%m-%d"), dn=bf.dog)
    bf = bf[bf.day.isin({b["day"] for b in want})].drop_duplicates(["day", "dn"], keep=False)
    price = {(d, n): float(v) for d, n, v in zip(bf.day, bf.dn, bf.WIN_BSP)}
    ids = {id(b) for b in want}
    names = T.norm([b.get("dog") for b in ledger])
    out = [{**b, "bsp": price[(b["day"], n)]} if id(b) in ids and (b["day"], n) in price else b
           for b, n in zip(ledger, names)]
    print(f"Betfair SP: {sum(1 for b in out if b.get('bsp')) - sum(1 for b in ledger if b.get('bsp'))} more bets "
          f"carry it, {sum(1 for b in out if b.get('bsp'))} in all ({len(want)} settled bets were without one)")
    return out


def bsp_clause(st: list, stake: list) -> str:
    """What Betfair's starting price says the settled bets were worth against what they made, in units: a bet taken at
    paid against a BSP of s is worth paid / s - 1 a unit if the BSP is the dog's true chance. Wins and losses take
    months to settle the edge; this settles it on the day."""
    have = [(b, u) for b, u in zip(st, stake) if b.get("bsp")]
    if not have:
        return ""
    says = sum((float(b["paid"]) / float(b["bsp"]) - 1) * u for b, u in have)
    made = sum(b["profit"] * u for b, u in have)
    longer = sum(float(b["paid"]) > float(b["bsp"]) for b, _ in have)
    return (f"; Betfair SP on {len(have)}: it says {says:+.2f} units, made {made:+.2f}, {longer} of {len(have)} paid "
            f"more than BSP")


def by_model(rows: list) -> str:
    """Each model's summary on one line ('corrected blend' for rows from before the best model)."""
    models = sorted({b.get("model", BLEND) for b in rows}, key=lambda m: (m != BEST, m))
    return "; ".join(f"{m}: " + summary([b for b in rows if b.get("model", BLEND) == m]) for m in models) or "no bets"


def summary(rows: list) -> str:
    """Counts and units only (the log is public). A unit is the backtest's average quarter-Kelly bet (topaz_best.UNIT_SHARE,
    1.87% of the bank); a flat row is one unit."""
    placed = [b for b in rows if b.get("placed")]
    refunded = sum(1 for b in placed if b.get("settled") and b.get("refund"))
    st = [b for b in placed if b.get("settled") and not b.get("refund")]
    # quarter-Kelly rows (the best model, the band sheet) count their stake in units of the backtest's average bet;
    # the corrected blend is flat, one unit a bet (Test 80)
    stake = [topaz_best.units_of(b["kelly"]) if b.get("kelly") is not None else 1.0 for b in st]
    units = sum(b["profit"] * u for b, u in zip(st, stake))
    staked = sum(stake)
    fin = [b for b in st if b.get("tab_final")]
    beat = (f"; {sum(float(b['tab_at_detect']) > float(b['tab_final']) for b in fin)} of {len(fin)} beat TAB's final "
            f"price, by {np.mean([float(b['tab_at_detect']) / float(b['tab_final']) - 1 for b in fin]):+.1%} on average"
            if fin else "")
    early = sum(opened_early(b) for b in rows if not b.get("placed"))
    cut = len(rows) - len(placed) - early
    why_cut, why_early = "TAB had cut the price below the price it needed by then", "TAB opened the market before the card was made"
    missed = (f"{cut} because {why_cut}, {early} because {why_early}" if cut and early else why_early if early
              else why_cut)
    return (f"{len(rows)} bets seen, {len(placed)} placed ({len(rows) - len(placed)} missed: {missed}), {len(st)} settled"
            + (f" ({refunded} refunded: the dog was scratched after the bet)" if refunded else "")
            + f", {sum(b['won'] for b in st)} won, {units:+.2f} units on "
            f"{staked:.2f} staked ({units / staked if staked else 0:+.1%}){beat}{given_clause(st, stake)}{bsp_clause(st, stake)}" if st else
            f"{len(rows)} bets seen, {len(placed)} placed" + (f" ({early} missed: {why_early})" if early else "")
            + ", none settled yet")


def feed_health(races: list) -> dict:
    """Counts only, for the public log: today's races and runners not scratched, how many of them TAB has priced, and
    how many any bookmaker has priced. A morning with no TAB price is told apart from a morning with no bet."""
    rn = [(r.get("id"), ru) for r in races for ru in r.get("runners", []) if not ru.get("scratched")]
    tab = [i for i, ru in rn if ((ru.get("books") or {}).get("Tab") or {}).get("flucs")]
    priced = sum(1 for _, ru in rn if any((b or {}).get("flucs") or ((b or {}).get("last") or [None])[0]
                                          for b in (ru.get("books") or {}).values()))
    return {"races": len(races), "runners": len(rn), "tab_runners": len(tab), "tab_races": len(set(tab)),
            "any_runners": priced}


def health_line(h: dict) -> str:
    return (f"TAB has priced {h.get('tab_races', 0)} of {h.get('races', 0)} races ({h.get('tab_runners', 0)} of "
            f"{h.get('runners', 0)} runners); any bookmaker {h.get('any_runners', 0)} runners")


def race_opened_at(r: dict) -> datetime | None:
    """When Betwatch first showed a TAB price in this race (its earliest TAB fluc), or None."""
    ts = [B._ts(f[1]) for ru in r.get("runners", []) for f in (((ru.get("books") or {}).get("Tab") or {}).get("flucs")
                                                                or []) if f and len(f) > 1]
    ts = [t for t in ts if t is not None]
    return min(ts) if ts else None


def delay_line(lags: list) -> str:
    """The delay from Betwatch's first TAB price in a race to that race's bets being ready, in seconds."""
    if not lags:
        return "No race priced, so no delay to measure"
    a = np.sort(np.asarray(lags, float))
    return (f"From Betwatch's first TAB price in a race to its bets being ready: median {np.median(a):.0f} seconds, "
            f"9 in 10 within {np.quantile(a, 0.9):.0f}, longest {a[-1]:.0f} ({len(a)} races)")


def watch(day: str, cards, bst, meta, until: datetime, every: float, fetch, clock=None, sleep=time.sleep,
          best=None, late: datetime | None = None, after_open: float = 60, fast: float | None = None,
          fast_for: float = 10, timer=time.monotonic, sheet: pd.DataFrame | None = None, pricer=None, small: pd.DataFrame | None = None,
          expect: int = 0) -> tuple:
    """Poll today's races until `until`, pricing each race the first time TAB has priced its whole field: the corrected
    blend, and the best model when `best` is (booster, meta, Betwatch history). The band sheet's orders (`sheet`, last
    night's topaz_sheet orders) and the small sheet's (`small`, paper beside it) are read against each race's TAB first
    price the first time its field is full.

    TAB's open is the bet, whenever it comes (19 Nov 2026: at 8:38am Betwatch showed no price from any bookmaker on 390
    runners, against 338 of 338 by 8am the day before). So when `late` is later than `until`, the watch runs past
    `until`: to `late` until TAB has opened (priced half the day's races), else to `after_open` minutes after the poll
    that first saw it open, never past `late`. While TAB has races still to open it runs on to `late` (24 Dec 2026:
    the watch stopped at 8:30am with 6 of 51 Victorian races unopened). (bets, polls, races priced, the last poll's feed_health with
    'first_open', the poll time that first saw TAB open, and 'lags', 'fetch_s', 'price_s': the seconds from each
    race's first TAB price to its bets being ready, and each poll's fetching and pricing time).

    The edge goes in the first minutes after TAB's open (Test 95), so the polls run start to start, `every` seconds
    apart (19 Nov: a 45-second wait AFTER each poll's fetch and pricing made 50 to 62 seconds), and `fast` seconds
    apart for `fast_for` minutes after a poll that saw a race newly priced by TAB or newly full, while any race is
    still to price. pricer(facts, races, now) -> (the runners priced, the bets), when given, prices the races in place
    of the two models (topaz_blend.py: the new blend, on its own card and ledger); that watch ends once every race is
    priced: every race in the feed, and no fewer than the `expect` races on the card (26 Dec 2026: at 6:02am the feed
    listed 3 of the day's 36, all priced, and the watch ended there)."""
    clock = clock or (lambda: datetime.now(MEL))
    began = None                          # the first poll: a race TAB opened well before it is not a delay of ours
    seen, bets, polls, sheet_seen = set(), [], 0, set()
    first_open, shown, h = None, None, {}
    moved, lags, fetch_s, price_s = None, [], [], []

    def both_models(facts, races, now) -> tuple:
        x = topaz_iso.at_open(facts, cards, bst, meta)
        if not len(x):
            return x, []
        new = detect(x, races, now, day)
        if best is not None and best[1] is not None:
            new += best_detect(topaz_best.at_open(x, *best), races, now, day)
        return x, new

    def stop_at() -> datetime:
        if late is None or late <= until:
            return until
        if first_open is None:
            return late
        if h.get("tab_races", 0) < h.get("races", 0):
            return late                       # TAB has races still to open (24 Dec 2026: 6 of 51 at 8:30am)
        settle = moved + timedelta(minutes=3) if moved is not None else until    # the last race's field may still fill
        return min(late, max(until, first_open + timedelta(minutes=after_open), settle))

    while clock() < stop_at():
        t_start = timer()
        races = fetch()
        polls += 1
        now = clock()
        began = began or now
        fetch_s.append(timer() - t_start)
        h = feed_health(races)
        if first_open is None and h["races"] and 2 * h["tab_races"] >= h["races"]:
            first_open = now                  # TAB's open: half the day's races priced (19 Nov: 3 stray runners at 6:25)
        full = full_fields(races)
        h["full_races"] = len(full)
        if (h["tab_races"], len(full)) != shown:
            if shown is not None or h["tab_races"]:
                moved = now                   # a race newly priced by TAB, or newly full: TAB is opening races
            shown = (h["tab_races"], len(full))
            print(f"{now:%H:%M:%S} poll {polls}: {health_line(h)}; {len(full)} fields full")
        facts = T.open_field(races)
        if sheet is not None and len(sheet) and len(facts) and full - sheet_seen:
            sf = facts[facts.bw_race.isin(full - sheet_seen)]
            fs = sheet_detect(topaz_sheet.fired(sheet, sf), races, now, day)
            bets += fs + sheet_detect(topaz_sheet.fired(small, sf, topaz_sheet.SMALL), races, now, day)
            sheet_seen |= set(sf.bw_race.unique())
            if fs:
                print(f"{now:%H:%M:%S} poll {polls}: {len(fs)} band-sheet order(s) fired at TAB's first price")
        full -= seen
        if len(facts) and full:
            t_price = timer()
            facts = facts[facts.bw_race.isin(full)]
            x, new = (pricer or both_models)(facts, races, now) if len(facts) else (pd.DataFrame(), [])
            if len(x):
                bets += new
                done = set(x.bw_race.unique())
                took = timer() - t_price
                price_s.append(took)
                for r in races:
                    o = race_opened_at(r) if r.get("id") in done else None
                    if o is not None and o >= began - timedelta(minutes=10):   # not one TAB opened days early
                        lags.append((now - o).total_seconds() + took)
                seen |= done
                print(f"{now:%H:%M:%S} poll {polls}: {len(set(x.bw_race.unique()))} race(s) priced, {len(new)} bet(s) "
                      f"({sum(b['placed'] for b in new)} still at the price); {len(seen)} races priced today")
        if pricer is not None and 0 < max(h["races"], expect) <= len(seen):
            break                             # every race priced: nothing left to wait for
        quick = (fast is not None and moved is not None and now < moved + timedelta(minutes=fast_for)
                 and len(seen) < h.get("races", 0))
        sleep(max(1.0, (fast if quick else every) - (timer() - t_start)))
    return bets, polls, seen, {**h, "first_open": first_open, "lags": lags, "fetch_s": fetch_s, "price_s": price_s}


def new_bets(found: list, had: list) -> list:
    """The bets not already on the day's ledger, told by model, race and dog."""
    def key(b):
        return b.get("model"), b.get("venue"), str(b.get("race_no")), b.get("dog"), b.get("low")
    have = {key(b) for b in had}
    return [b for b in found if key(b) not in have]


def missed_card(h: dict, seen: set) -> str:
    """A line when TAB priced races that were never priced here (blank when every one was): the day's bets are then
    incomplete, not none (22 Dec 2026: SA's card held each race twice, so 11 races opened, none was priced, and the
    morning said "no bets")."""
    gap = h.get("full_races", 0) - len(seen)
    if gap <= 0:
        return ""
    return (f"NOT PRICED: TAB opened {gap} of {h.get('races', 0)} races we could not match to last night's card. Read "
            "the bets as incomplete, not as a day with no bet.")


def ledger_path() -> Path:
    return Path(os.environ.get("MORNING_DIR", "greyhound/cache/morning")) / "ledger.json"


def run_watch(day: str, cards, bst, meta, watch_today: bool = True, pricer=None) -> int:
    """Settle the earlier days, watch today until MORNING_UNTIL (Melbourne, default 08:20), or later when TAB opens
    late (MORNING_LATE, default 09:50; see watch), keep the ledger, seal it. watch_today=False (mode=settle) settles,
    keeps and seals without waiting for or watching the day: the night's results when the night run passes midnight
    (20 Dec 2026: a long weekly train put the settle at 12:50am, and a watch run slept toward 6:45am and would have hit
    its time limit before keeping anything). pricer: see watch; the open model and the band sheet are then left out."""
    from greyhound import sealed
    lp = ledger_path()
    ledger = json.loads(lp.read_text()) if lp.exists() else []
    ledger = [{**b, "model": OLD_NAMES.get(b.get("model"), b.get("model"))} if b.get("model") in OLD_NAMES else b
              for b in ledger]
    ledger = recheck_sheet(ledger)
    session = B._session()
    open_days = sorted({b["day"] for b in ledger if b.get("placed") and not b.get("settled") and b["day"] < day})
    for d in open_days[-7:]:
        races = [B.compact(r) for r in B.fetch_day(session, d, locations=locations())]
        mine = [b for b in ledger if b["day"] == d]
        rest = [b for b in ledger if b["day"] != d]
        ledger = rest + settle(mine, races)
    for d in sorted({b["day"] for b in ledger if not b.get("placed") and "open_won" not in b
                     and MISSED_FROM <= b["day"] < day})[-7:]:
        races = [B.compact(r) for r in B.fetch_day(session, d, locations=locations())]
        ledger = [b for b in ledger if b["day"] != d] + settle_missed([b for b in ledger if b["day"] == d], races)
    for d in to_recheck(ledger, day):
        races = [B.compact(r) for r in B.fetch_day(session, d, locations=locations())]
        mine = [b for b in ledger if b["day"] == d]
        rest = [b for b in ledger if b["day"] != d]
        ledger = rest + refund_scratched(mine, races)
    for d in sorted({b["day"] for b in ledger if b.get("placed") and b.get("settled") and not b.get("refund")
                     and b.get("given_rule") != GIVEN_RULE and b["day"] < day})[-60:]:
        races = [B.compact(r) for r in B.fetch_day(session, d, locations=locations())]
        if races:                                         # an empty answer is tried again tomorrow, not written down
            ledger = [b for b in ledger if b["day"] != d] + add_given([b for b in ledger if b["day"] == d], races)
    ledger = add_bsp(ledger, os.environ.get("BETFAIR_DIR", ""))
    for d in sorted({b["day"] for b in ledger})[-14:]:
        mine = [b for b in ledger if b["day"] == d]
        print(f"{d}: " + by_model(mine) + (f"; {missed_line(mine)}" if missed_line(mine) else ""))
    if ledger:
        print("All days: " + by_model(ledger))
    best, sheet, small = None, None, None
    if pricer is None:
        bb, bm = topaz_best.load_best()
        bdir = os.environ.get("BETWATCH_DIR", "")
        if bm is None:
            print("No open model yet (best_meta.json in MODEL_DIR): the corrected blend only")
        elif not bdir or not os.path.isdir(bdir):
            print("No Betwatch history (BETWATCH_DIR): the open model is left out")
        else:
            import topaz_round65 as R65
            hist = topaz_best.runs_history(R65.tab_and_books(bdir))
            best = (bb, bm, topaz_best.mh_table(hist))     # built once, so a poll at TAB's open prices in seconds
            print(f"The open model: {bm.get('rounds', 0)} rounds, trained {bm.get('trained', '?')}; "
                  f"{len(hist):,} Betwatch runs of history")
        sheet = topaz_sheet.load_sheet(os.environ.get("CARDS_DIR", ""), day)
        print(f"The band sheet: {len(sheet)} orders on {sheet.groupby(['race_key', 'dog']).ngroups if len(sheet) else 0} "
              f"dogs" if len(sheet) else f"No band sheet for {day} (sheet_{day}.csv.gz in CARDS_DIR): left out")
        small = topaz_sheet.load_sheet(os.environ.get("CARDS_DIR", ""), day, topaz_sheet.SMALL)
        print(f"The small sheet (paper): {len(small)} orders on "
              f"{small.groupby(['race_key', 'dog']).ngroups if len(small) else 0} dogs")
    hh, mm = (int(v) for v in os.environ.get("MORNING_UNTIL", "08:20").split(":"))
    until = datetime.now(MEL).replace(hour=hh, minute=mm, second=0, microsecond=0)
    every = float(os.environ.get("MORNING_EVERY", "30") or 30)
    fast = float(os.environ.get("MORNING_FAST", "10") or 10)
    today = []
    fh, fm = (int(v) for v in os.environ.get("MORNING_FROM", "06:45").split(":"))
    start = datetime.now(MEL).replace(hour=fh, minute=fm, second=0, microsecond=0)
    if not watch_today:
        print(f"\nSettle only: {day} is not watched (mode=settle)")
    elif datetime.now(MEL) < start and not any(b["day"] == day for b in ledger):
        time.sleep((start - datetime.now(MEL)).total_seconds())     # a start in standard time comes an hour early
    # a second read of a morning (gh topaz state's `until`): the bets already on the ledger stay as they were made, and
    # only bets on dogs not on it are added
    had = [b for b in ledger if b["day"] == day]
    reread = os.environ.get("MORNING_REREAD", "").strip().lower() == "yes"
    if watch_today and datetime.now(MEL) < until and (reread or not had):
        print(f"\nWatching {day} until {until:%H:%M} Melbourne, every {every:.0f} seconds, and every {fast:.0f} "
              "while TAB is opening races")
        lh, lm = (int(v) for v in os.environ.get("MORNING_LATE", "09:50").split(":"))
        late = datetime.now(MEL).replace(hour=lh, minute=lm, second=0, microsecond=0)
        if late > until:
            print(f"If TAB has not opened by then, watching on to {late:%H:%M} at the latest")
        today, polls, seen, h = watch(day, cards, bst, meta, until, every,
                                      lambda: [B.compact(r) for r in B.fetch_day(session, day, locations=locations())], best=best, late=late,
                                      fast=fast, sheet=sheet, pricer=pricer, small=small,
                                      expect=cards.race_key.nunique() if pricer is not None else 0)
        print(f"{polls} polls, {len(seen)} races priced. {day}: " + by_model(today))
        if missed_card(h, seen):
            print(missed_card(h, seen))
        if not h.get("races"):
            print(f"NO RACES IN THE FEED: Betwatch listed none for {', '.join(locations())} on {day}, and our card holds "
                  f"{cards.race_key.nunique():,}. Read the day as unpriced, not as a day with no bet.")
        fo = h.get("first_open")
        print(f"At the last poll: {health_line(h)}. TAB open (half the races priced) first seen: "
              + (f"{fo:%H:%M}" if fo else "never") + ".")
        print(delay_line(h.get("lags", [])) + ". A poll's fetch took a median "
              f"{np.median(h['fetch_s']) if h.get('fetch_s') else 0:.1f} seconds; pricing the races it found full, a "
              f"median {np.median(h['price_s']) if h.get('price_s') else 0:.1f}.")
        if not h.get("tab_runners"):
            print("NO TAB PRICE: Betwatch showed none for today's races all morning, so nothing could be priced. The "
                  "feed, or TAB, was late; this is not a day without a bet.")
        today = new_bets(today, had)
        if had:
            print(f"Read again: {len(had)} bet(s) already on the ledger kept, {len(today)} added")
        ledger += today
        today = had + today
    lp.parent.mkdir(parents=True, exist_ok=True)
    lp.write_text(json.dumps(ledger, default=str))
    lines, sha = sealed.seal(json.dumps({"day": day, "today": today, "ledger": ledger}, default=str).encode())
    print(f"sealed, sha256 {sha}")
    print("\n".join(lines))
    return 0


def main(label):
    day = os.environ.get("MORNING_DAY", "").strip() or datetime.now(MEL).strftime("%Y-%m-%d")
    print(f"# {label}: the corrected blend at TAB's open, {day}\n")
    iso = T.load_iso(os.environ.get("CARDS_DIR", ""))
    if iso is None:
        return 1
    cards, bst, meta = iso
    cards = cards[cards.day.astype(str) == day] if len(cards) else cards
    if os.environ.get("MORNING_MODE", "").strip() == "settle":
        # settling the days before `day` needs no card for `day` (21 Dec 2026: no Victorian racing on 22 Dec, and the
        # night's settle stopped here on the missing card before settling the 21st)
        return run_watch(day, cards, bst, meta, watch_today=False)
    if cards.empty:
        print(f"No kept card_iso for {day} (CARDS_DIR): nothing to price")
        return 1
    if os.environ.get("MORNING_MODE", "").strip() == "watch":
        return run_watch(day, cards, bst, meta)
    races = [B.compact(r) for r in B.fetch_day(B._session(), day, locations=locations())]
    facts = T.open_field(races)
    x = topaz_iso.at_open(facts, cards, bst, meta) if len(facts) else pd.DataFrame()
    bets = morning_bets(x, latest_prices(races))
    print(f"Card races: {cards.race_key.nunique():,}. TAB's market: {len(races):,} races, "
          f"{int(facts.bw_race.nunique()) if len(facts) else 0:,} with a first price. Priced on the corrected blend: "
          f"{int(x.bw_race.nunique()) if len(x) else 0:,} races. Bets at 1.1x: {len(bets)}, of them at 1.2x: "
          f"{sum(b['at_12'] for b in bets)}.")
    from greyhound import sealed
    lines, sha = sealed.seal(json.dumps({"day": day, "bets": bets}, default=str).encode())
    print(f"sealed, sha256 {sha}")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "topaz morning"))
