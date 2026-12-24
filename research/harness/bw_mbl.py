"""Test 31: betting once TAB HAS to take the bet (25 Dec 2026).

    python research/harness/bw_mbl.py BETFAIR_DIR BETWATCH_DIR LABEL      (RQ_DIR; TAS_DIR = the harness-data checkout; HARNESS_KEY=name)

Founder, of the thoroughbreds' accepted bets: "Yeah but that's MBL stuff, harness we might get knocked back a bunch". The harness minimum bet rules
start later than TAB's open: 10am on race day in Victoria and NSW, and, by a secondary source, the last hour in Queensland. Before that TAB may
refuse. So: what is the edge worth at those moments? Three ways to bet at each:
  PICK LEFT OVER: a 10% pick at TAB's first price whose price then is still at least our minimum (and under 1.25 x the first): what a refused bet can still get;
  PRICED AGAIN:   every runner, our price joined with TAB's price AT THAT MOMENT (weights fitted at that moment on Jul to Dec 2025), 10% edge;
  each also with the stake cut so a win pays no more than 10u ($500 at $50 a bet: the rule outside the big meetings).
Counts and scores only.
"""
import gzip, json, os, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_proof as T
from bw_drift import trained, H
from bw_books import secs, series, at
from bw_live import TRAIN_END
from bw_vic import stage2

SYD = ZoneInfo("Australia/Sydney")
WHEN = {"open": "TAB's first price", "ten": "10:01am Sydney on race day", "hour": "59 minutes before the start"}


def moments(t0, st):
    """{name: the time to read TAB} for one race: t0 = its whole field priced, st = its start (epoch seconds). None = not a time a bet could go on."""
    d = datetime.fromtimestamp(st, SYD); ten = datetime(d.year, d.month, d.day, 10, 1, tzinfo=SYD).timestamp()
    ok = lambda t: t if t0 <= t <= st - 120 else None
    return {"open": t0, "ten": ok(ten), "hour": ok(st - 59 * 60)}


def read(d, since):
    rows = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json.gz") or name.rsplit("_", 1)[-1][:7] < since:
            continue
        for r in json.load(gzip.open(os.path.join(d, name), "rt", encoding="utf-8")).get("races") or []:
            live = [x for x in r.get("runners") or [] if not x.get("scratched")]; tab = [series(x, "Tab") for x in live]; st = secs(r.get("start"))
            if not live or st is None or any(not t[0] for t in tab) or (t0 := max(t[0][0] for t in tab)) >= st:
                continue
            m = moments(t0, st); ten = datetime.fromtimestamp(st, SYD).replace(hour=10, minute=0, second=0, microsecond=0).timestamp()
            rows += [dict(race=r["id"], number=pd.to_numeric(ru.get("number"), errors="coerce"), wait=(ten - t0) / 60, **{f"m_{k}": at(s, t) if t else np.nan for k, t in m.items()}) for ru, s in zip(live, tab)]
    return pd.DataFrame(rows).drop_duplicates(["race", "number"], keep="last")


def capped(b, px, most=10.0):
    """Return on money staked when a win may pay at most `most` units."""
    s = np.minimum(1.0, most / (b[px] - 1)); r = s * np.where(b.won == 1, (b[px] - 1) * (1 - b.late_out), -1.0)
    return f"{r.sum():+,.0f}u on {s.sum():,.0f}u staked, {r.sum() / max(s.sum(), 1e-9):+.1%}; {(s < 1).mean():.0%} of bets cut" if len(b) else "no bets"


def main(bf_dir, bw_dir, label):
    t0 = time.time(); clock = lambda: f"[{(time.time() - t0) / 60:.1f} min]"
    print(f"# {label}: Test 31, once TAB has to take the bet\n"); P, cut, _ = trained(bf_dir, bw_dir, label, clock); q = read(bw_dir, TRAIN_END[:7]); X = {}
    for k, (x, p) in P.items():
        z = x.merge(q, on=["race", "number"], how="left").set_index(x.index); z["p0"] = p; X[k] = z[z.late_n.notna() & (z.bt >= 1) & (z.tab_last > 1)].copy()
    v, t = X["Jul to Dec 2025"], X["2026"]; w = t.drop_duplicates("race").wait.dropna()
    print(f"minutes from TAB's whole field up to 10am on race day, 2026: middle {w.median():.0f}, a quarter under {w.quantile(.25):.0f}, a quarter over {w.quantile(.75):.0f}; not up by 10am {(w < 0).mean():.0%}\n")
    groups = (("all", lambda z: z.state.notna()), ("VIC", lambda z: z.state.astype(str) == "VIC"), ("NSW", lambda z: z.state.astype(str) == "NSW"), ("QLD", lambda z: z.state.astype(str) == "QLD"))
    for m, name in WHEN.items():
        c = f"m_{m}"; full = [z[z[c].gt(1).groupby(z.race).transform("all")].copy() for z in (v, t)]
        for z in full:
            i = 1 / z[c]; z["first"] = z.p_tab_open; z["p_tab_open"] = i / i.groupby(z.race).transform("sum")
        (sv, sw), (st, _) = stage2(full[0], full[0], True), stage2(full[0], full[1], True)
        print(f"\n## At {name}: {full[1].race.nunique():,} of {t.race.nunique():,} races in 2026 {clock()}\n<!-- weights {sw} -->\n\n| " + H)
        for yr, z, s in (("Jul to Dec 2025", full[0], sv), ("2026", full[1], st)):
            fair = z.p0 * (1 - z.late_first / z.bt); pick = z[(fair * z.tab_open >= 1.10) & (z[c] >= np.ceil(110 / fair) / 100 - 1e-9) & (z[c] < 1.25 * z.tab_open)]
            again = z[s.reindex(z.index) * (1 - z.late_first / z.bt) * z[c] >= 1.10]; h = cut if yr == "2026" else None
            for g, f in groups if yr == "2026" else groups[:1]:
                for n, b in (("pick left over", pick), ("priced again", again)):
                    b = b[f(b)]; T.line(f"{yr}, {n}, {g}", b, c, h); print(f"|  - a win capped at 10u: {capped(b, c)} |")
            print(f"|  - {len(pick):,} of {int((fair * z.tab_open >= 1.10).sum()):,} first-price picks left over |")
    print(clock())


if __name__ == "__main__":
    main(*sys.argv[1:4])
