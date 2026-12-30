"""How far TAB cuts a runner in the first minutes after it opens (30 Dec 2026, after Maryvale opened $3.20 and was $2.40 when the bet went in).
    python scripts/betwatch_early.py DATE_FROM DATE_TO
Between CSV-BEGIN and CSV-END, one row per runner TAB cut by 3% or more inside ten minutes of its first price:
  date, state, name, first, then the price 10, 20, 30, 60, 120 and 600 seconds after the first.
Everything else opened and held. TAB only, so it is quick. Key from BETWATCH_API_KEY, never printed. Our own use only."""
import datetime as dt, os, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "betwatch", "backoff", "gql[all]", "pydantic"], check=False)
import betwatch
from betwatch.types import RaceProjection, RacesFilter
KEY = os.environ["BETWATCH_API_KEY"].strip(); client = betwatch.connect(api_key=KEY)
proj = RaceProjection(markets=True, flucs=True, bookmakers=["Tab"])
d, d1 = dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2])
SECS = (10, 20, 30, 60, 120, 600); fails = []; seen = kept = 0; t0 = time.time()
ts = lambda x: dt.datetime.fromisoformat(str(x).replace("Z", "+00:00"))
print("CSV-BEGIN"); print("date,state,name,first," + ",".join(f"s{s}" for s in SECS))
while d <= d1:
    for st in ("NSW", "QLD", "SA", "WA", "TAS", "NT", "VIC"):
        off = 0
        while True:
            page = None
            for k in range(4):
                try:
                    page = client.get_races_between_dates(str(d), str(d), projection=proj, parse_result=False,
                                                          filter=RacesFilter(locations=[st], types=["Thoroughbred"], limit=100, offset=off)); break
                except Exception as ex:
                    time.sleep(8 * (k + 1))
                    if k == 3: fails.append(f"{d} {st} {type(ex).__name__}")
            for r in page or []:
                for ru in r.get("runners") or []:
                    for bm in ru.get("bookmakerMarkets") or []:
                        if str(bm.get("bookmaker") or "").lower() != "tab" or not bm.get("fixedWin"): continue
                        fl = sorted((ts(f["lastUpdated"]), f["price"]) for f in bm["fixedWin"].get("flucs") or []
                                    if f.get("price") and f["price"] > 1.01 and f.get("lastUpdated"))
                        if not fl: continue
                        seen += 1; a, p0 = fl[0]; at = []
                        for s in SECS: at.append([p for t, p in fl if (t - a).total_seconds() <= s][-1])
                        if min(at) <= .97 * p0:
                            kept += 1; print(f"{d},{st},{str(ru.get('name')).replace(',', ' ')},{p0:g}," + ",".join(f"{x:g}" for x in at))
            if not page or len(page) < 100: break
            off += 100
    d += dt.timedelta(days=1)
print("CSV-END"); print(f"{seen} runners with a TAB price, {kept} cut 3% or more inside ten minutes, {time.time() - t0:.0f}s, failed {len(fails)} {fails[:5]}")
