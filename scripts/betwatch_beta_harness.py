"""Does the Betwatch beta feed have harness fields, drivers and trainers earlier than the feed we use? (29 Dec 2026,
founder: "Can we pull drivers and trainers from somewhere else"). Read-only, own use: this log is public, so it prints
counts and field NAMES only, never a horse, a person or a price. Key from BETWATCH_BETA_API_KEY, never printed.
    python scripts/betwatch_beta_harness.py [YYYY-MM-DD ...]   (default: yesterday to three days on)"""
import collections, datetime as dt, gzip, json, os, sys, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

KEY = os.environ["BETWATCH_BETA_API_KEY"].strip()
UA = {"User-Agent": "fk-model/1.0", "X-API-Key": KEY, "Accept": "application/json", "Accept-Encoding": "gzip"}
Z = ZoneInfo("Australia/Sydney")


def body(r):
    b = r.read()
    return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b


def api(path, **q):
    url = "https://api-beta.betwatch.com/v2" + path + ("?" + urllib.parse.urlencode(q, doseq=True) if q else "")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
            return r.status, json.loads(body(r) or b"null")
    except urllib.error.HTTPError as e:
        return e.code, body(e)[:400].decode("utf-8", "replace").replace(KEY, "<KEY>")
    except Exception as e:
        return None, type(e).__name__


def paths(x, at="", out=None):
    """field name -> how many times it holds something"""
    out = collections.Counter() if out is None else out
    if isinstance(x, dict):
        for k, v in x.items(): paths(v, f"{at}.{k}" if at else k, out)
    elif isinstance(x, list):
        for v in x: paths(v, at + "[]", out)
    elif x not in (None, ""): out[at] += 1
    return out


try:
    with urllib.request.urlopen(urllib.request.Request("https://beta.betwatch.com/api/openapi.json", headers={"User-Agent": "fk-model/1.0"}), timeout=40) as r:
        spec = json.loads(r.read())
    print("paths:", ", ".join(sorted(spec.get("paths", {}))))
    words = [w for w in ("driver", "jockey", "trainer", "harness") if w in json.dumps(spec).lower()]
    print("the published spec mentions:", ", ".join(words) or "none of driver, jockey, trainer, harness")
except Exception as e:
    print("spec not read:", type(e).__name__)

now = dt.datetime.now(Z); days = sys.argv[1:] or [str(now.date() + dt.timedelta(days=n)) for n in (-1, 0, 1, 2, 3)]
print("asked at", now.strftime("%H:%M"), "Sydney")
for sport in ("harness", "thoroughbred"):
    for day in days if sport == "harness" else days[1:2]:
        a = dt.datetime.fromisoformat(day).replace(tzinfo=Z); b = a + dt.timedelta(hours=23, minutes=59)
        st, got = api("/events", sport=sport, country="AU", startFrom=a.isoformat(), startTo=b.isoformat(), limit=100)
        ev = got.get("items", []) if isinstance(got, dict) else []
        print(f"\n{sport} {day}: status {st}, {len(ev)} races" + (f" ({got[:200]})" if isinstance(got, str) else ""))
        if not ev: continue
        st, one = api("/events/" + urllib.parse.quote(str(ev[len(ev) // 2]["id"]), safe=""))
        c = paths(one if isinstance(one, dict) else {})
        for path, q in (("/entrants", {"event": ev[len(ev) // 2]["id"], "limit": 100}), ("/meetings/" + str((ev[0].get("racing") or {}).get("meetingId") or ev[0].get("meetingId") or ""), {})):
            if path == "/meetings/": continue
            s2, g2 = api(path, **q); c2 = paths(g2 if isinstance(g2, dict) else {})
            print(f"  {path.split('/')[1]}: status {s2};", g2[:200] if isinstance(g2, str) else ", ".join(f"{k} x{n}" for k, n in sorted(c2.items()))[:2000])
        print(f"  one race in full: status {st}; fields that hold something:", ", ".join(f"{k} x{n}" for k, n in sorted(c.items()))[:2500])
