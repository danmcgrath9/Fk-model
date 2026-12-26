"""When does Betwatch first hold a harness race, and is that before TAB opens it? (26 Dec 2026, Test 36's follow-up.) Counts only: no horse, price or track.

    python research/harness/bw_created.py [--weeks 10]     every Saturday and Tuesday of the last weeks, our four states

Race.createdAt against TAB's first price. A race made in Betwatch before TAB's open could be priced from its full card in time; drivers are looked at for the
days ahead, as they stand now."""
import argparse, os, statistics as st, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from greyhound import betwatch as B

Q = B.QUERY.replace("id name number status startTime", "id createdAt updatedAt name number status startTime"); assert Q != B.QUERY
SYD, STATES = ZoneInfo("Australia/Sydney"), ["VIC", "NSW", "QLD", "TAS"]


def opened(r):
    """TAB's open: when half the field, and at least two, had a price."""
    t = sorted(B._ts(m["fixedWin"]["flucs"][0]["lastUpdated"]) for x in r["runners"] for m in x.get("bookmakerMarkets") or [] if str(m.get("bookmaker")).lower() == "tab" and (m.get("fixedWin") or {}).get("flucs"))
    n = max(2, -(-len(r["runners"]) // 2)); return t[n - 1] if len(t) >= n else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--weeks", type=int, default=10); a = ap.parse_args(); today = datetime.now(SYD).date()
    days = [today - timedelta(days=i) for i in range(0, 7 * a.weeks) if (today - timedelta(days=i)).weekday() in (1, 5)]; get = lambda d: B.fetch_day(B._session(), d.isoformat(), ("Harness",), STATES, query=Q)
    with ThreadPoolExecutor(3) as p:
        got = dict(zip(days, p.map(get, days)))
    g = defaultdict(list)
    for d, rs in got.items():
        for r in rs:
            c, o, s = B._ts(r.get("createdAt")), opened(r), B._ts(r["startTime"])
            if c and o and s:
                k = "Saturday" if d.weekday() == 5 else "Tuesday"; early = o.astimezone(SYD).date() < d
                for q in ((k, "all", early), (k, r["meeting"]["location"], early)):
                    g[q].append(((o - c).total_seconds() / 60, (s - c).total_seconds() / 3600))
    print("| day | state | TAB opened | races | in Betwatch before TAB opened | 5+ minutes before | minutes before (middle) | hours before the start, made (middle) |\n|---|---|---|---|---|---|---|---|")
    for (k, s, e), v in sorted(g.items()):
        x = [i for i, _ in v]; print(f"| {k} | {s} | {'days before' if e else 'race day'} | {len(v)} | {sum(i > 0 for i in x) / len(v):.0%} | {sum(i >= 5 for i in x) / len(v):.0%} | {st.median(x):.0f} | {st.median(h for _, h in v):.0f} |")
    for i in range(0, 7):
        d = today + timedelta(days=i); rs = B.fetch_day(B._session(), d.isoformat(), ("Harness",), B.AU_STATES, query=Q); ru = [x for r in rs for x in r["runners"]]
        print(f"now, {d:%a %d %b}: {len(rs)} races, {sum(opened(r) is not None for r in rs)} open at TAB, drivers on {sum(bool(x.get('riderName')) for x in ru)} of {len(ru)} runners")


if __name__ == "__main__":
    main()
