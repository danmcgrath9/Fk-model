"""Betwatch's beta feed as a second source of harness cards (29 Dec 2026, founder: "Can we pull drivers and trainers from somewhere else").

The feed the model learned from (greyhound/betwatch.py) often has no harness card until race morning. The beta feed, same company, has fields with drivers and
trainers days ahead. fetch_day() returns its races in the shape of the first feed's, so greyhound.betwatch.compact and bw_data.runner_rows read both alike.
Prices are not read here: a race from this feed says nothing about whether TAB is up.
Own use only, never stored or shared; nothing here prints a horse, a person or a price. Key: BETWATCH_BETA_API_KEY.

    python research/harness/bw_beta.py YYYY-MM-DD ...      how closely the two feeds agree on those days, counts only
"""
import collections, datetime as dt, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
import requests

URL, Z = "https://api-beta.betwatch.com/v2", ZoneInfo("Australia/Sydney")


def session():
    s = requests.Session(); s.headers.update({"User-Agent": "fk-model (python-requests)", "X-API-Key": os.environ["BETWATCH_BETA_API_KEY"].strip(), "Accept": "application/json", "Accept-Encoding": "gzip"}); return s


def get(s, path, tries=4, **q):
    for i in range(tries):
        r = s.get(URL + path, params=q, timeout=30)
        if r.status_code == 200:
            return r.json()
        if r.status_code != 429 and r.status_code < 500:
            break
        time.sleep(2 * 2 ** i)
    raise RuntimeError(f"beta feed {path.split('/')[1]}: HTTP {r.status_code}")


def pages(s, path, **q):
    out, cur = [], None
    while True:
        g = get(s, path, limit=100, **q, **({"after": cur} if cur else {})); it = g.get("items") or []; out += it; more = {**g, **(g.get("page") or {}), **(g.get("pagination") or {})}
        cur = next((more[k] for k in ("next", "nextCursor", "after", "endCursor", "cursor") if isinstance(more.get(k), str) and more[k]), None)
        if len(it) == 100 and not cur:
            raise RuntimeError(f"beta feed {path}: a full page and no way to the next; it has {sorted(more)}")          # never a day cut short in silence
        if not cur or not it:
            return out


def fetch_day(s, day, sport="harness", states=None):
    """Every Australian harness race of one day, as greyhound.betwatch.fetch_day gives them (no prices, no Betfair ids)."""
    # from 5am: Perth's night meetings run past midnight in Sydney, and those last races are the evening before's, not this day's (1 Jan 2027: six races already run sat on New Year's Day's card)
    a = dt.datetime.fromisoformat(str(day)).replace(tzinfo=Z); ev = pages(s, "/events", sport=sport, country="AU", startFrom=a.replace(hour=5).isoformat(), startTo=a.replace(hour=23, minute=59, second=59).isoformat())
    states = {} if states is None else states
    for v in {e["venueId"] for e in ev if e.get("venueId")} - set(states):
        states[v] = get(s, f"/venues/{v}")
    with ThreadPoolExecutor(4) as ex:
        who = list(ex.map(lambda e: pages(s, "/entrants", event=e["id"]), ev))
    out = []
    for e, en in zip(ev, who):
        r, v = e.get("racing") or {}, states.get(e.get("venueId")) or {}
        out.append({"id": f"beta-{e['id']}", "name": e.get("name"), "number": r.get("raceNumber"), "status": e.get("status"), "startTime": e.get("scheduledStartAt"), "distance": r.get("distanceMeters"), "classConditions": r.get("classConditions"),
                    "raceClass": r.get("raceClass"), "trackCondition": r.get("trackCondition"), "meeting": {"id": e.get("meetingId"), "date": str(day), "track": v.get("name"), "location": v.get("state") or v.get("region") or v.get("subdivision"), "type": "Harness"},
                    "runners": [{"id": x.get("id"), "name": x.get("name"), "number": (x.get("racing") or {}).get("number"), "barrier": (x.get("racing") or {}).get("barrier"), "scratchedTime": (x.get("racing") or {}).get("scratchedAt") or (x.get("updatedAt") if x.get("scratched") else None),
                                 "emergency": bool((x.get("racing") or {}).get("emergency")), "trainerName": (((x.get("racing") or {}).get("trainer")) or {}).get("name"), "riderName": (((x.get("racing") or {}).get("rider")) or {}).get("name")} for x in en if not x.get("vacant")]})
    return out


def person(x):
    """A driver or trainer as the first feed writes them: the beta feed gives first names in full and a claim in brackets, the first feed an initial."""
    x = re.sub(r"\([^)]*\)", " ", str(x or "")).upper(); w = [a for a in re.split(r"[^A-Z'\-]+", x.split(",")[0].split("&")[0]) if a]
    return None if not w else w[0] if len(w) == 1 else f"{w[0][0]} {' '.join(w[1:])}"


def loose(x):
    """The same person however each feed spells them: initial and last word of the surname, letters only."""
    p = person(x); w = (p or "").split(); return (w[0][0], re.sub(r"[^A-Z]", "", w[-1])) if len(w) > 1 else (p,)


def spelling(hist):
    """How the history spells each driver and trainer: {column: {loose name: its latest spelling}}, and every spelling it holds."""
    h = hist.sort_values("bw_start", kind="stable"); return {c: ({loose(n): n for n in h[c].dropna()}, set(h[c].dropna())) for c in ("driver", "trainer")}


def as_history(x, book):
    """One name from the beta feed as the history spells it, so the model knows who it is; a person it has never seen keeps the first feed's style."""
    by, all_ = book; p = person(x); return p if p in all_ else by.get(loose(x), p)


def tag(d):
    """Races known as track|number, the same in either feed."""
    return d.assign(bw_race=d.bw_track.astype(str) + "|" + d.race_number.astype(int).astype(str)) if len(d) else d


def named(d):
    """The races of a card with a driver on at least three quarters of the runners still in."""
    return {k for k, g in d.groupby("bw_race") if g.driver[~g.scratched].notna().mean() >= .75} if len(d) else set()


def repeats(d, taken, seen=None):
    """Races of d that are another race under a second track name: half or more of the runners still in are also in a race of `taken`, or in one of d's own whose track the
    history knows better. (29 Dec 2026: today's Maitland meeting is listed again as Newcastle, and each horse would have been ordered twice.)"""
    if not len(d):
        return set()
    held = lambda g: set(g.horse_name[~g.scratched.astype(bool)].dropna()); n = seen if seen is not None else {}
    kept = {k: held(g) for k, g in taken.groupby("bw_race")} if len(taken) else {}; out = set()
    R = sorted(((k, g.bw_track.iloc[0], held(g)) for k, g in d.groupby("bw_race")), key=lambda x: (-n.get(x[1], 0), x[1], x[0]))
    for k, _, h in R:
        if h and any(j != k and len(h & o) >= .5 * min(len(h), len(o)) for j, o in kept.items() if o):
            out.add(k)
        else:
            kept[k] = h
    return out


def moved(d, later):
    """Races of d that a later day lists again: the same track, half or more of the same horses. (29 Dec 2026: Mildura was moved from Tuesday evening to Wednesday
    afternoon for the heat, the feed went on listing both, and orders sat on a meeting that was not going to be run.) The later card is the one that stands."""
    held = lambda x: {k: (g.bw_track.iloc[0], set(g.horse_name[~g.scratched.astype(bool)].dropna())) for k, g in x.groupby("bw_race")} if len(x) else {}
    after = [v for x in later for v in held(x).values() if v[1]]
    return {k for k, (t, h) in held(d).items() if h and any(t == u and len(h & o) >= .5 * min(len(h), len(o)) for u, o in after)}


class Cards:
    """The beta feed's cards for any day, in the history's own spelling, looked at again every `every` seconds; a failed look leaves the last card standing."""
    def __init__(self, hist, every=120, s=None):
        self.hist, self.book, self.every, self.s, self.venues, self.got = hist, spelling(hist), every, s or session(), {}, {}; self.gone = {}
        self.seen = hist.drop_duplicates("bw_race").bw_track.value_counts().to_dict()

    def day(self, day):
        """Every runner the beta feed lists that day, races as track|number, without the races it lists again on one of the next three days."""
        from datetime import date, timedelta
        d = self.listed(day); out = moved(d, [self.listed(date.fromisoformat(str(day)) + timedelta(days=i), 1800) for i in (1, 2, 3)]) if len(d) else set()
        if out != self.gone.get(str(day), set()):
            self.gone[str(day)] = out; print(f"beta feed, {day}: {len(out)} races are listed again on a later day and left out", flush=True)
        return d[~d.bw_race.isin(out)] if out else d

    def listed(self, day, every=0):
        """Every runner the beta feed lists that day, as it stands."""
        import pandas as pd
        from greyhound.betwatch import compact
        from bw_data import runner_rows
        at, d = self.got.get(str(day), (-1e9, pd.DataFrame()))
        if time.time() - at > max(self.every, every):
            try:
                z = pd.DataFrame([x for r in fetch_day(self.s, day, states=self.venues) for x in runner_rows(compact(r))])
                for c in ("driver", "trainer") if len(z) else ():
                    z[c] = [as_history(v, self.book[c]) for v in z[c]]
                d = tag(z.drop_duplicates(["bw_track", "race_number", "number"], keep="last").assign(bw_state=z.bw_state.astype(str).str.split("-").str[-1].str.upper())) if len(z) else z
            except Exception as e:                                # noqa: BLE001
                print(f"beta feed, {day}: {type(e).__name__}", flush=True)
            self.got[str(day)] = (time.time(), d)
        return d

    def thin(self, d):
        """Beta runners as a card the model can price: the feed's driver, trainer and distance, the rest guessed from past runs (Test 39)."""
        from bw_thin import thin
        return thin(d.reindex(columns=self.hist.columns), self.hist, ("driver", "trainer", "bw_distance"))

    def fill(self, old, day, is_open):
        """The usual feed's card for the day with the beta card in place of each race it does not list, or lists unpriced and without drivers."""
        import pandas as pd
        old, b = tag(old), self.day(day); up = {k for k, g in old.groupby("bw_race") if is_open(g.tab_open)} if len(old) else set(); use = named(b) - named(old) - up; use -= repeats(b[b.bw_race.isin(use)], old, self.seen) if use else set()
        return pd.concat(([old[~old.bw_race.isin(use)]] if len(old) else []) + ([self.thin(b[b.bw_race.isin(use)])] if use else []), ignore_index=True) if len(old) or use else pd.DataFrame(), use


def card(old, beta, thin, is_open):
    """What a beta run looks after, from the usual feed's rows and the beta feed's, races known as track|number in both. Returns (rows, handed over):
    a race the usual feed does not list is priced from the beta card, its missing details guessed by thin(); one it lists and TAB has priced is over to the
    usual feed's prices, our orders standing; one it lists unpriced is the morning run's own, so it is handed over and never on two sheets."""
    import pandas as pd
    old, beta = tag(old), tag(beta); known = set(old.bw_race) if len(old) else set(); up = {k for k, g in old.groupby("bw_race") if is_open(g.tab_open)} if len(old) else set()
    use = named(beta) - known; parts = ([old[old.bw_race.isin(up)]] if up else []) + ([thin(beta[beta.bw_race.isin(use)])] if use else [])
    return (pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()), known - up


def compare(days):
    from greyhound import betwatch as B
    from bw_data import runner_rows
    shape = lambda v: re.sub(r"[a-z]+", "a", re.sub(r"[A-Z]+", "A", re.sub(r"\d+", "9", str(v))))
    s, old, st = session(), B._session(), {}
    for day in days:
        t = time.time(); new = fetch_day(s, day, states=st); t = time.time() - t; was = B.fetch_day(old, day, ("Harness",), B.AU_STATES)
        if st and day == days[0]:
            v = next(iter(st.values())); print("a venue holds:", ", ".join(f"{k}={shape(x)}" for k, x in v.items() if not isinstance(x, (dict, list))))
        rows = lambda q: {(x["race_number"], x["horse_name"]): x for r in q for x in runner_rows(B.compact(r))}
        a, b = rows(new), rows(was); both = set(a) & set(b)
        print(f"\n{day}: beta {len(new)} races, {len(a)} runners ({t:.0f}s); the first feed {len(was)} races, {len(b)} runners; the same horse in the same race number: {len(both)}")
        at = lambda q: {(x["bw_track"], x["race_number"], x["number"]): x["horse_name"] or "" for x in q.values()}; i, j = at(a), at(b); off = [(i[k], j[k]) for k in set(i) & set(j) if i[k] != j[k]]; why = collections.Counter()
        for x, y in off:                                     # how a horse's name differs, never the name: what one has at the end that the other has not
            l = re.sub(r"[^A-Z0-9]", "", x), re.sub(r"[^A-Z0-9]", "", y); why["spaces or marks only" if l[0] == l[1] else f"the first feed ends in {y[len(x):].strip()!r}" if y.startswith(x) and len(y) - len(x) <= 6 else f"the beta ends in {x[len(y):].strip()!r}" if x.startswith(y) and len(x) - len(y) <= 6 else "another horse at that number"] += 1
        print(f"  horse names: {len(set(i) & set(j)) - len(off)} of {len(set(i) & set(j))} at the same number the same; the rest {dict(why)}")
        for c in ("driver", "trainer"):
            q = [(k, a[k][c], b[k][c]) for k in both if a[k][c] and b[k][c]]; n = max(len(q), 1); bad = [(k, x, y) for k, x, y in q if loose(x) != loose(y)]; kind = collections.Counter(); seen = {loose(y) for _, _, y in q}
            for k, x, y in bad:                                  # which part differs, never the name
                (i, w), (j, z) = (loose(v) if len(loose(v)) > 1 else ("", v) for v in (x, y))
                kind["the surname is the same, the initial not" if w == z else "one surname holds the other" if w and z and (w in z or z in w) else "another person" + (" who also drives that day" if loose(x) in seen else "") + (", horse scratched" if b[k]["scratched"] else "")] += 1
            print(f"  {c} once rewritten: {sum(person(x) == y for _, x, y in q) / n:.1%} exactly the first feed's spelling, {1 - len(bad) / n:.1%} by initial and surname; the first feed has a bracket on {sum('(' in y for _, _, y in q)}, the beta on {sum('(' in x for _, x, _ in q)}; {len(bad)} differ: {dict(kind)}")
        for c, f in (("class", "raceClass"), ("race_name", "classConditions")):
            z = {(x["race_number"], x["horse_name"]): r.get(f) for r in new for x in runner_rows(B.compact(r))}; print(f"  {c} against the beta's {f}: {sum(str(z[k]).upper() == str(b[k][c]).upper() for k in both)} of {len(both)}; shapes {collections.Counter((shape(z[k]), shape(b[k][c])) for k in both).most_common(3)}")
        print(f"  the first feed's barrier: {collections.Counter(b[k]['barrier'] for k in both).most_common(4)}; the beta's: {collections.Counter(a[k]['barrier'] for k in both).most_common(4)}")
        for c in ("bw_track", "bw_state", "bw_start", "bw_distance", "class", "track_condition", "race_name", "number", "barrier", "scratched", "emergency", "driver", "trainer"):
            miss = [(a[k][c], b[k][c]) for k in both if not (a[k][c] == b[k][c] or (a[k][c] != a[k][c] and b[k][c] != b[k][c]))]; blank = sum(x is None or x == "" for x, _ in miss), sum(y is None or y == "" for _, y in miss)
            how = collections.Counter((shape(x), shape(y)) for x, y in miss).most_common(3)
            print(f"  {c}: {len(both) - len(miss)} of {len(both)} the same" + (f"; blank in beta {blank[0]}, in the first {blank[1]}; shapes (beta, first): {how}" if miss else ""))


if __name__ == "__main__":
    from pathlib import Path
    sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]
    s = requests.get("https://beta.betwatch.com/api/openapi.json", timeout=30).json()
    for p in ("/events", "/entrants", "/venues", "/odds"):
        print(p, "takes", [x.get("name") or x.get("$ref", "").split("/")[-1] for x in s["paths"][p]["get"].get("parameters", [])])
    compare(sys.argv[1:])
