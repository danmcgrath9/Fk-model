"""Betwatch price history for Victorian greyhounds (founder, 13 Nov 2026: "We have betwatch").

Betwatch (Jamie Watts, founder, email of 13 Nov 2026):
  - history back to November 2022, every bookmaker's price changes ("flucs") with timestamps up to the jump, TAB
    included
  - the first price is the first one Betwatch picked up that day: usually close to the open, but it can miss a sharp
    early move, so it is not a guaranteed opening price
  - GraphQL rate limits are dynamic, so big pulls need pacing
  - using the data for our own models, not shared or resold, is fine

    python -m greyhound.betwatch probe
        counts only, for five sample days from Nov 2022 to now: what the API holds and when TAB's first price lands
    python -m greyhound.betwatch pull --from 2022-11 --to 2026-11 --dir greyhound/cache/betwatch [--max-minutes N]
        a month file at a time (betwatch_VIC_G_YYYY-MM.json.gz), resumable; a month is redone only if not complete
    python -m greyhound.betwatch pull --place --dir greyhound/cache/betwatch_place ...
        the same with each bookmaker's fixed place price and the opening prices (betwatch_VIC_GP_YYYY-MM.json.gz)

Harness and thoroughbreds (13 Nov 2026, founder: harness first; Betwatch covers all three codes on one key):
    python -m greyhound.betwatch probe --type Harness --locations Australia
    python -m greyhound.betwatch pull --type Harness --locations Australia --dir harness/cache/betwatch ...
        month files betwatch_AU_H_YYYY-MM.json.gz. Greyhounds stay the default (Victoria), unchanged.
Each runner also keeps its Betfair selection id, trainer and driver/jockey, and each race its Betfair win and place
market ids, so a Betwatch race joins straight onto Betfair's files.

Nothing here prints a price, a dog or a time: the Actions log is public. The data lives in this repository's Actions
cache. Key: BETWATCH_API_KEY (an Actions secret), sent as the X-Api-Key header with an honest client name.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import statistics
import sys
import time
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

URL = "https://api.betwatch.com/query"
AGENT = "fk-model greyhound research (python-requests)"
FLUC_BOOKIES = ("Tab", "Sportsbet", "Ladbrokes")
PAGE = 50
PAUSE = 1.0          # seconds between calls, so a long pull stays well inside Betwatch's dynamic limits
QUERY = """
query GetRaces($limit: Int, $offset: Int, $types: [RaceType!], $locations: [String!], $dateFrom: String!, $dateTo: String!) {
  races(limit: $limit, offset: $offset, types: $types, locations: $locations, dateFrom: $dateFrom, dateTo: $dateTo) {
    id name number status startTime actualStartTime results distance classConditions trackCondition
    betfairMapping { win place }
    meeting { id location track type date }
    runners {
      id name number barrier scratchedTime emergency betfairId trainerName riderName
      bookmakerMarkets(bookmakers: [""], bookmakersWithFlucs: %s) {
        bookmaker fixedWin { price lastUpdated flucs { price lastUpdated } }
      }
    }
  }
}
""" % json.dumps(list(FLUC_BOOKIES))

# The same races with each bookmaker's fixed PLACE price beside the win price, and the opening price Betwatch records
# for both (12 Dec 2026, field names read from Betwatch's own schema by `schema`: BookmakerMarket.fixedPlace and
# Price.openingPrice). Pulled into their own files (betwatch_VIC_GP_...) so the win files the card and every test read
# are never touched.
QUERY_PLACE = QUERY.replace(
    "bookmaker fixedWin { price lastUpdated flucs { price lastUpdated } }",
    "bookmaker fixedWin { price lastUpdated openingPrice flucs { price lastUpdated } }\n"
    "        fixedPlace { price lastUpdated openingPrice flucs { price lastUpdated } }")
assert QUERY_PLACE != QUERY


AU_STATES = ["ACT", "NSW", "NT", "QLD", "SA", "TAS", "VIC", "WA"]


def locations_arg(s: str) -> list[str]:
    """'Australia' is every state (as Betwatch's own SDK expands it); otherwise a comma-separated list."""
    return AU_STATES if s.strip().lower() == "australia" else [x.strip().upper() for x in s.split(",") if x.strip()]


def tag(types: list[str], locations: list[str]) -> str:
    """File tag: VIC_G for Victorian greyhounds (the original files), AU_H for every state's harness, and so on."""
    where = "AU" if sorted(locations) == sorted(AU_STATES) else "-".join(locations)
    return f"{where}_{''.join(t[0].upper() for t in types)}"


class BetwatchError(RuntimeError):
    pass


def _post(session: requests.Session, variables: dict, tries: int = 6, query: str = QUERY) -> list:
    """One page of races; retries a 429, a 5xx or a dropped connection with backoff, and stops loudly on anything
    else (an empty page from an error must never be filed as a day with no races)."""
    wait = 5.0
    for attempt in range(tries):
        try:
            r = session.post(URL, json={"query": query, "variables": variables}, timeout=120)
        except requests.RequestException as e:
            err = f"connection: {type(e).__name__}"
        else:
            if r.status_code == 200:
                body = r.json()
                if body.get("errors"):
                    msgs = "; ".join(str(e.get("message", ""))[:160] for e in body["errors"])
                    if "rate" in msgs.lower() or "too many" in msgs.lower():
                        err = f"rate limited: {msgs}"
                    else:
                        raise BetwatchError(f"GraphQL error: {msgs}")
                else:
                    return (body.get("data") or {}).get("races") or []
            elif r.status_code in (401, 403):
                raise BetwatchError(f"HTTP {r.status_code}: the key was refused (BETWATCH_API_KEY)")
            elif r.status_code == 429 or r.status_code >= 500:
                err = f"HTTP {r.status_code}"
            else:
                raise BetwatchError(f"HTTP {r.status_code}: {r.text[:200]}")
        if attempt < tries - 1:
            print(f"  retry {attempt + 1} after {err}, waiting {wait:.0f}s")
            time.sleep(wait)
            wait = min(wait * 2, 300)
    raise BetwatchError(f"gave up after {tries} tries: {err}")


def fetch_day(session: requests.Session, day: str, types=("Greyhound",), locations=("VIC",),
              query: str = QUERY) -> list[dict]:
    """Every race of these types in these states on `day` (YYYY-MM-DD), paged. Default: Victorian greyhounds."""
    races, offset = [], 0
    while True:
        page = _post(session, {"limit": PAGE, "offset": offset, "types": list(types), "locations": list(locations),
                               "dateFrom": day, "dateTo": day}, query=query)
        races.extend(page)
        if len(page) < PAGE:
            return races
        offset += PAGE
        time.sleep(PAUSE)


def _ts(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def compact(race: dict) -> dict:
    """The race in the shape we keep: race fields, and per runner each bookmaker's flucs as [price, time] pairs in
    time order (TAB, Sportsbet, Ladbrokes) or its last price only (the rest)."""
    m = race.get("meeting") or {}
    bf = race.get("betfairMapping") or {}
    out = {"id": race.get("id"), "date": m.get("date"), "track": m.get("track"), "location": m.get("location"),
           "type": m.get("type"), "betfair_win": bf.get("win"), "betfair_place": bf.get("place"),
           "number": race.get("number"), "name": race.get("name"), "status": race.get("status"),
           "start": race.get("startTime"), "actual_start": race.get("actualStartTime"),
           "distance": race.get("distance"), "class": race.get("classConditions"),
           "track_condition": race.get("trackCondition"), "results": race.get("results"), "runners": []}
    for ru in race.get("runners") or []:
        books = {}
        for bm in ru.get("bookmakerMarkets") or []:
            fw = bm.get("fixedWin") or {}
            fl = sorted(([f.get("price"), f.get("lastUpdated")] for f in (fw.get("flucs") or [])
                         if f.get("price") and f.get("lastUpdated")), key=lambda x: x[1])
            books[bm.get("bookmaker")] = {"last": [fw.get("price"), fw.get("lastUpdated")], "flucs": fl}
        out["runners"].append({"id": ru.get("id"), "number": ru.get("number"), "barrier": ru.get("barrier"),
                               "name": ru.get("name"), "scratched": ru.get("scratchedTime"),
                               "betfair_id": ru.get("betfairId"), "trainer": ru.get("trainerName"),
                               "rider": ru.get("riderName"),
                               "emergency": ru.get("emergency"), "books": books})
    return out


def _market(m: dict) -> dict:
    """One fixed market (win or place) as kept: the last price, Betwatch's opening price, and the flucs in time order."""
    m = m or {}
    fl = sorted(([f.get("price"), f.get("lastUpdated")] for f in (m.get("flucs") or [])
                 if f.get("price") and f.get("lastUpdated")), key=lambda x: x[1])
    return {"last": [m.get("price"), m.get("lastUpdated")], "open": m.get("openingPrice"), "flucs": fl}


def compact_place(race: dict) -> dict:
    """compact(), with each bookmaker's win AND place market (last, opening price, flucs) under books[b]["win"] and
    books[b]["place"]. The race's finishing order (results) settles a place bet: the number of places paid is not
    in the feed and is decided by the reader from the field size."""
    out = compact(race)
    by_id = {ru.get("id"): ru for ru in race.get("runners") or []}
    for ru in out["runners"]:
        raw = by_id.get(ru["id"]) or {}
        ru["books"] = {bm.get("bookmaker"): {"win": _market(bm.get("fixedWin")), "place": _market(bm.get("fixedPlace"))}
                       for bm in raw.get("bookmakerMarkets") or []}
    return out


def first_price(runner: dict, bookie: str = "Tab"):
    """(price, time) of the bookmaker's first recorded fluc, or None."""
    fl = ((runner.get("books") or {}).get(bookie) or {}).get("flucs") or []
    return (fl[0][0], fl[0][1]) if fl else None


def dog_key(s) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(s).upper())


def same_race(races: dict, feed: list[dict]) -> dict:
    """{race: the places in feed (compact races) of the one holding most of its dogs, by name}, a race the feed does not
    list left out. races: {race: (dogs' names, race number)}. Neither a track's name nor a renumbered race can hide one; a
    tie (a dog that is also a reserve elsewhere) goes to the race number, and more than one place means it still ties."""
    where, out = {}, {}
    for i, r in enumerate(feed):
        for ru in r.get("runners") or []:
            where.setdefault(dog_key(ru.get("name")), []).append(i)
    for k, (names, number) in races.items():
        hits = Counter(i for n in {dog_key(n) for n in names} for i in where.get(n, []))
        if hits:
            most = max(hits.values())
            tied = [i for i, c in hits.items() if c == most]
            out[k] = [i for i in tied if str(feed[i].get("number")) == str(number)] or tied
    return out


def scratched_in(races: dict, feed: list[dict]) -> dict:
    """{race: the dog_keys Betwatch has scratched in it}, for every race it lists (27 Dec 2026: GRV's record of an SA race
    does not mark a scratched dog, so six dogs scratched at 4:21pm were still on the card priced at 10:40pm)."""
    out = {}
    for k, at in same_race(races, feed).items():
        gone = [{dog_key(ru.get("name")) for ru in feed[i].get("runners") or [] if ru.get("scratched")} for i in at]
        out[k] = set.intersection(*gone) & {dog_key(n) for n in races[k][0]}
    return out


def day_counts(races: list[dict]) -> dict:
    """Counts only: races, runners, TAB coverage, flucs a runner, and when TAB's first price came against the jump."""
    rows = [compact(r) for r in races]
    runners = [ru for r in rows for ru in r["runners"] if not ru.get("scratched")]
    tab = [ru for ru in runners if first_price(ru)]
    lead, nfl = [], []
    for r in rows:
        st = _ts(r["start"])
        for ru in r["runners"]:
            fp = first_price(ru)
            if ru.get("scratched") or not fp:
                continue
            nfl.append(len(ru["books"]["Tab"]["flucs"]))
            t = _ts(fp[1])
            if st and t:
                lead.append((st - t).total_seconds() / 3600)
    books = {}
    for ru in runners:
        for b, v in ru["books"].items():
            if v["flucs"] or v["last"][0]:
                books[b] = books.get(b, 0) + 1
    q = (lambda xs, p: sorted(xs)[min(len(xs) - 1, int(p * len(xs)))]) if lead else None
    return {"races": len(rows), "tracks": len({r["track"] for r in rows}), "runners": len(runners),
            "with_tab_flucs": len(tab),
            "tab_flucs_median": statistics.median(nfl) if nfl else None,
            "hours_first_tab_before_jump": None if not lead else
            {"p10": round(q(lead, 0.1), 1), "median": round(q(lead, 0.5), 1), "p90": round(q(lead, 0.9), 1)},
            "first_tab_after_jump": sum(1 for x in lead if x < 0),
            "bookmakers_on_10pct_of_runners": sorted(b for b, n in books.items() if n >= 0.1 * max(len(runners), 1))}


def months(a: str, b: str) -> list[str]:
    y, m = map(int, a.split("-"))
    y2, m2 = map(int, b.split("-"))
    out = []
    while (y, m) <= (y2, m2):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def month_days(month: str, today: date) -> list[str]:
    y, m = map(int, month.split("-"))
    d = date(y, m, 1)
    out = []
    while d.month == m and d < today:
        out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _session() -> requests.Session:
    key = os.environ.get("BETWATCH_API_KEY", "").strip()
    if not key:
        raise SystemExit("BETWATCH_API_KEY is not set (add it as an Actions secret)")
    s = requests.Session()
    s.headers.update({"X-Api-Key": key, "User-Agent": AGENT, "Content-Type": "application/json"})
    return s


def probe(days: list[str], types=("Greyhound",), locations=("VIC",)) -> int:
    s = _session()
    print(f"# Betwatch probe: {', '.join(types)} in {tag(list(types), list(locations))}, counts only\n")
    print("| day | races | tracks | runners | with TAB flucs | TAB flucs a runner (median) | hours from TAB's first "
          "price to the jump (p10 / median / p90) | first TAB price after the jump | bookmakers on 10%+ of runners |\n"
          "|---|---|---|---|---|---|---|---|---|")
    keys_shown = False
    for d in days:
        try:
            races = fetch_day(s, d, types, locations)
        except BetwatchError as e:
            print(f"| {d} | refused: {str(e)[:150]} | | | | | | | |")
            continue
        c = day_counts(races)
        h = c["hours_first_tab_before_jump"]
        hs = "" if not h else f"{h['p10']} / {h['median']} / {h['p90']}"
        print(f"| {d} | {c['races']} | {c['tracks']} | {c['runners']} | {c['with_tab_flucs']} | {c['tab_flucs_median']} | "
              f"{hs} | {c['first_tab_after_jump']} | "
              f"{', '.join(c['bookmakers_on_10pct_of_runners'])} |")
        rs = [compact(r) for r in races]
        rn = [ru for r in rs for ru in r["runners"] if not ru.get("scratched")]
        print(f"|  | with a Betfair market id: {sum(1 for r in rs if r.get('betfair_win'))} of {len(rs)} races; "
              f"runners with a trainer {sum(1 for ru in rn if ru.get('trainer'))}, with a driver/jockey "
              f"{sum(1 for ru in rn if ru.get('rider'))}, with a Betfair id {sum(1 for ru in rn if ru.get('betfair_id'))}"
              f" | | | | | | | |")
        if races and not keys_shown:
            ru = (races[0].get("runners") or [{}])[0]
            print(f"\nfield names: race {sorted(races[0])}; runner {sorted(ru)}; market "
                  f"{sorted((ru.get('bookmakerMarkets') or [{}])[0])}\n")
            keys_shown = True
        time.sleep(PAUSE)
    return 0


def _has_place(ru: dict) -> bool:
    return bool((((ru.get("books") or {}).get("Tab") or {}).get("place") or {}).get("flucs"))


def pull(a: str, b: str, out_dir: Path, max_minutes: float, types=("Greyhound",), locations=("VIC",),
         place: bool = False) -> int:
    """place=True pulls the win and place markets (QUERY_PLACE, compact_place) into betwatch_<tag>P_ files; the
    'with TAB flucs' column then counts runners with TAB place flucs."""
    s = _session()
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    today = datetime.now(ZoneInfo("Australia/Melbourne")).date()
    tg = tag(list(types), list(locations)) + ("P" if place else "")
    query, shape, has = (QUERY_PLACE, compact_place, _has_place) if place else (QUERY, compact, first_price)
    print(f"# Betwatch pull {a} to {b}: {', '.join(types)} in {tg}{' (win and place)' if place else ''}, "
          f"counts only\n")
    print("| month | days | races | runners | with TAB flucs | status |\n|---|---|---|---|---|---|")
    for mo in months(a, b):
        f = out_dir / f"betwatch_{tg}_{mo}.json.gz"
        days = month_days(mo, today)
        prior = {}
        if f.exists():
            prior = json.load(gzip.open(f, "rt", encoding="utf-8"))
            if prior.get("complete") and set(prior.get("days", [])) >= set(days):
                continue
        done, races = set(prior.get("days", [])), list(prior.get("races", []))
        status = "complete"
        for d in days:
            if d in done:
                continue
            if (time.monotonic() - t0) / 60 > max_minutes:
                status = "partial: time budget"
                break
            try:
                races.extend(shape(r) for r in fetch_day(s, d, types, locations, query))
            except BetwatchError as e:
                status = f"partial: {str(e)[:120]}"
                break
            done.add(d)
            time.sleep(PAUSE)
        with gzip.open(f, "wt", encoding="utf-8") as fh:
            json.dump({"month": mo, "days": sorted(done), "complete": status == "complete", "races": races}, fh)
        runners = [ru for r in races for ru in r["runners"] if not ru.get("scratched")]
        print(f"| {mo} | {len(done)} of {len(days)} | {len(races):,} | {len(runners):,} | "
              f"{sum(1 for ru in runners if has(ru)):,} | {status} |")
        if status != "complete":
            break
    print(f"\n{(time.monotonic() - t0) / 60:.0f} minutes")
    return 0


def now_rows(races: list[dict]) -> list[dict]:
    """Per runner of the day's races (compacted): TAB's first price and when, TAB's latest price and when, and the
    latest Sportsbet and Ladbrokes prices. For the founder's own card, sealed: Betwatch data is never shown."""
    rows = []
    for r in races:
        c = compact(r)
        for ru in c["runners"]:
            b = ru.get("books") or {}
            tab = (b.get("Tab") or {}).get("flucs") or []
            row = {"track": c.get("track"), "race": c.get("number"), "start": c.get("start"), "number": ru.get("number"),
                   "name": ru.get("name"), "scratched": ru.get("scratched"),
                   "tab_open": tab[0][0] if tab else None, "tab_open_at": tab[0][1] if tab else None,
                   "tab_now": tab[-1][0] if tab else None, "tab_now_at": tab[-1][1] if tab else None,
                   "tab_flucs": tab, "results": c.get("results")}
            for bk in ("Sportsbet", "Ladbrokes"):
                last = (b.get(bk) or {}).get("last") or [None, None]
                row[f"{bk.lower()}_now"], row[f"{bk.lower()}_now_at"] = last[0], last[1]
            rows.append(row)
    return rows


def now(day: str, types=("Greyhound",), locations=("VIC",)) -> int:
    """The day's prices as they stand, sealed to the card key: the log carries counts and sealed lines only."""
    import json as _json

    from greyhound import sealed

    rows = now_rows(fetch_day(_session(), day, types, locations))
    with_tab = sum(1 for x in rows if x["tab_open"])
    print(f"{day}: {len(rows):,} runners, {with_tab:,} with a TAB price")
    lines, sha = sealed.seal(_json.dumps({"day": day, "rows": rows}).encode())
    print(f"sealed, sha256 {sha}")
    print("\n".join(lines))
    return 0


SCHEMA_QUERY = """
query { __schema { queryType { name } types { name kind fields { name type { name kind ofType { name kind ofType {
  name kind ofType { name kind } } } } } } } }
"""
SCHEMA_WORDS = ("place", "div", "exotic", "tote", "quinella", "exacta", "trifecta", "first4", "result", "pool")


def _type_name(t: dict) -> str:
    """A field's type as GraphQL writes it ([Price!]! and so on)."""
    if not t:
        return "?"
    if t.get("kind") == "NON_NULL":
        return _type_name(t.get("ofType")) + "!"
    if t.get("kind") == "LIST":
        return "[" + _type_name(t.get("ofType")) + "]"
    return t.get("name") or "?"


def _base(t: dict) -> str:
    while t and t.get("kind") in ("NON_NULL", "LIST"):
        t = t.get("ofType")
    return (t or {}).get("name") or ""


def schema() -> int:
    """Betwatch's own description of its API (GraphQL introspection): every type the races query reaches, with its
    field names and types, and any field anywhere whose name says place, dividend, pool or the like. Field names only:
    no race, runner or price is fetched (12 Dec 2026, before re-pulling with TAB's fixed place price, so the field is
    read from the API rather than guessed)."""
    s = _session()
    r = s.post(URL, json={"query": SCHEMA_QUERY}, timeout=120)
    print(f"# Betwatch schema, field names only\n\nHTTP {r.status_code}")
    if r.status_code != 200:
        return 1
    body = r.json()
    if body.get("errors"):
        print("refused: " + "; ".join(str(e.get("message", ""))[:200] for e in body["errors"]))
        return 1
    sch = (body.get("data") or {}).get("__schema") or {}
    types = {t["name"]: t for t in sch.get("types") or [] if t.get("name") and not t["name"].startswith("__")}
    root = types.get((sch.get("queryType") or {}).get("name") or "Query", {})
    start = [_base(f["type"]) for f in root.get("fields") or [] if f["name"] == "races"]
    seen, todo = [], list(start)
    while todo:
        n = todo.pop(0)
        if n in seen or n not in types or types[n].get("kind") != "OBJECT":
            continue
        seen.append(n)
        todo += [_base(f["type"]) for f in types[n].get("fields") or []]
    print(f"\nThe query's fields: {', '.join(f['name'] for f in root.get('fields') or [])}\n")
    for n in seen:
        fs = types[n].get("fields") or []
        print(f"- **{n}**: " + ", ".join(f"{f['name']} {_type_name(f['type'])}" for f in fs))
    hits = [(n, f["name"], _type_name(f["type"])) for n, t in types.items() for f in t.get("fields") or []
            if any(w in f["name"].lower() for w in SCHEMA_WORDS)]
    print("\nFields anywhere named for place, dividends, pools or results: "
          + ("; ".join(f"{n}.{f} {ty}" for n, f, ty in hits) if hits else "none"))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["probe", "pull", "now", "schema"])
    p.add_argument("--day", default=datetime.now().strftime("%Y-%m-%d"), help="mode=now: the day, YYYY-MM-DD")
    p.add_argument("--days", default="2022-11-15,2023-11-14,2024-11-12,2025-11-11,2026-11-10")
    p.add_argument("--from", dest="a", default="2022-11")
    p.add_argument("--to", dest="b", default=datetime.now().strftime("%Y-%m"))
    p.add_argument("--dir", default="greyhound/cache/betwatch")
    p.add_argument("--max-minutes", type=float, default=300)
    p.add_argument("--type", default="Greyhound", help="Greyhound, Harness or Thoroughbred (comma separated for more)")
    p.add_argument("--locations", default="VIC", help="'Australia' for every state, or e.g. VIC,NSW")
    p.add_argument("--place", action="store_true", help="mode=pull: the win and place markets, into betwatch_<tag>P_ files")
    a = p.parse_args(argv)
    types, locs = [t.strip() for t in a.type.split(",") if t.strip()], locations_arg(a.locations)
    if a.mode == "probe":
        return probe(a.days.split(","), types, locs)
    if a.mode == "now":
        return now(a.day, types, locs)
    if a.mode == "schema":
        return schema()
    return pull(a.a, a.b, Path(a.dir), a.max_minutes, types, locs, a.place)


if __name__ == "__main__":
    sys.exit(main())
