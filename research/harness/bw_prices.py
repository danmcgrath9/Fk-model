"""Today's harness prices from our own ratings (22 Dec 2026, founder: do what Form King does "and then build prices from that").

    python research/harness/bw_prices.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout)

Three prices a runner: from the rating alone (hx_ratings.py), from the rating and all our form (no bookmaker's price in either),
and that combined with TAB's first price. Test 21's settings and split: trained to Jun 2025, weights on Jul to Dec 2025. A price
sheet, not bets: nothing is sent. The sheet is sealed (greyhound/sealed.py); the log shows counts only.
"""
import base64, json, os, sys, tempfile
from datetime import datetime
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit
from bw_data import load_betwatch
from bw_live import frame, fetch_recent, at_open, late_share, FEATS, CATS, SYD, TRAIN_END, VALID_END
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL
from bw_vic import usable, stage2
from bw_ratings import margins, ll
from tas_join import load_tas
from vic_join import load_vic
from hx_ratings import prepare, ratings, price, add_inputs, TUNED

PUB = Path(__file__).with_name("live_pub.b64")


def main(_bf, bw_dir, label):
    from greyhound import sealed
    today = datetime.now(SYD).date(); td = os.environ.get("TAS_DIR", "tas-data")
    bw = load_betwatch(bw_dir); bw = pd.concat([bw, fetch_recent(bw, today)], ignore_index=True).drop_duplicates(["bw_race", "number"], keep="last").reset_index(drop=True)
    t = pd.to_datetime(bw.bw_date).dt.date == today; now = pd.to_numeric(bw.tab_now, errors="coerce").where(lambda x: x > 1)
    for c in ("tab_open", "tab_last"):
        bw.loc[t, c] = bw.loc[t, c].fillna(now[t])
    base = frame(bw, today).reset_index(drop=True)
    o = ratings(prepare(base, margins(td, base)), **TUNED)
    runs = run_features(pd.concat([load_dir(os.environ.get("RQ_DIR", "rq-cache")), load_tas(td), load_vic(td, bw)], ignore_index=True))
    runs = runs[runs.date < pd.Timestamp(today)]
    d = add_vs(attach(base, runs, today)); assert len(d) == len(base)
    new = add_inputs(d, o); F = FEATS + SECT_ALL + new
    d["covered"] = d.rq_track & (d.today | d.groupby("race").sec_runs.transform(lambda s: s.notna().any()))
    i = d.today                                                            # price today as the races were trained (bw_fast.sections)
    d.loc[i, "sec_runs"] = d.loc[i, "sec_runs"].fillna(0.0); d.loc[i & ~d.covered, SECT_ALL] = np.nan
    u = usable(d[~d.today]); c = d[d.today & (d.field >= 4)].copy()
    if not len(c):
        print("no races today"); return
    tr, va = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)]
    lam, sk = min(((l, s) for l in np.arange(.6, 3.01, .1) for s in np.arange(-.3, .61, .1)), key=lambda x: ll(price(va.rt_score, va.race, *x), va))
    va, c, _, _ = fit(tr, va, c, F, CATS)
    c["p_rate"] = price(c.rt_score, c.race, lam, sk); c["p_s2"], _ = stage2(va, c, True)
    c = at_open(c, late_share(bw[t]))
    c["sydney"] = c.start.dt.tz_localize("UTC").dt.tz_convert(SYD).dt.strftime("%H:%M"); c["run"] = c.res.astype(bool)
    assert np.allclose(c.groupby("race").p_model.sum(), 1) and np.allclose(c.groupby("race").p_rate.sum(), 1)
    rows = [dict(start=r.sydney, track=r.TRACK, state=str(r.state), race=int(r.race_number), run=bool(r.run), no=int(r.number), horse=r.horse_name, driver=r.driver,
                 rating=round(100 + 10 * float(r.rt_horse), 1), runs=int(r.rt_runs), rating_price=round(1 / r.p_rate, 2), our_price=round(1 / r.p_model, 2),
                 with_tab=round(1 / r.p_s2, 2) if r.p_s2 == r.p_s2 else None, tab_first=r.tab_open, tab_now=r.tab_last, edge=round(r.edge, 3) if r.edge == r.edge else None,
                 first_book=round(r.book_first, 3)) for r in c.sort_values(["start", "race", "number"]).itertuples()]
    print(f"# {label}: prices for {today}, made {datetime.now(SYD):%H:%M} Sydney\n\n{c.race.nunique()} races, {len(c)} runners priced; {c[~c.run].race.nunique()} still to run; "
          f"{c[c.p_s2.notna()].race.nunique()} with TAB on every runner; {int((c.rt_runs == 0).sum())} runners with no rated run")
    with tempfile.NamedTemporaryFile("wb", suffix=".pem", delete=False) as fh:
        fh.write(base64.b64decode(PUB.read_text()))
    lines, sha = sealed.seal(json.dumps(rows, default=float).encode(), Path(fh.name)); print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
