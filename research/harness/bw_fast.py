"""The harness picks as ONE long run (22 Dec 2026, founder: "Of course? I don't understand why we don't do that").

    python research/harness/bw_fast.py BETWATCH_DIR --pub PUBKEY_B64 --rq DIR --tas DIR --until 10:55 --bet dry|send|off

The 5-minute runs (bw_live.py) rebuilt four years of form and retrained the model every time, so a pick took 6 to 15
minutes to reach BetMatic. Here that is done ONCE, before TAB opens; then every --every seconds today's races are read
from Betwatch, priced and any new pick sent. Which horses are picks, and their minimum and maximum prices, come from the
same functions as bw_live.py: this changes when we know, not what we pick.

A race's form inputs are rebuilt only when its field, drivers or conditions change, from just the history rows that can
touch them; a price move only re-prices it. --selftest DAY proves the shortcut: it prices that past day both ways and
stops unless every input and every price agree.

Public log: counts only. Picks are sealed (greyhound/sealed.py) into --state FILE for the reader and into the log.
"""
import argparse, base64, csv, json, math, os, subprocess, sys, tempfile, time
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hx_model import fit, renorm
from bw_data import load_betwatch, runner_rows
from bw_live import (frame, class_top, stage2_fit, apply2, fetch_recent, order_row, pick_row, at_open, late_share, ORDER_COLS, FEATS, CATS, SYD, EDGE,
                     TRAIN_END, VALID_END, TEST_START)
from rq_join import load_dir, run_features, attach, add_vs, SECT_ALL

MIN_TRAIN = 20000      # fewer training races than this means the stored history is missing (22 Dec 2026: 0): stop
SIG = ["number", "horse_bw", "horse_name", "driver", "trainer", "barrier", "scratched", "emergency", "class",
       "track_condition", "bw_distance", "bw_start", "race_name"]
FEAT = FEATS + SECT_ALL


def hkey(b):
    """bw_live.frame's horse key: Betfair id, else name."""
    k = b.horse_bw.map(lambda x: f"id{int(x)}" if pd.notna(x) else None)
    return k.fillna(b.horse_name.map(lambda n: f"nm{n}" if n else None))


def fill_today(rows):
    """TAB's current price stands in where Betwatch has logged no price change yet (as bw_live.py)."""
    rows = rows.copy(); now = pd.to_numeric(rows.tab_now, errors="coerce").where(lambda x: x > 1)
    rows["tab_open"], rows["tab_last"] = rows.tab_open.fillna(now), rows.tab_last.fillna(now)
    day = rows.bw_start.dt.tz_convert(SYD).dt.date                       # today's card up to midnight in Sydney (as frame)
    return rows[day == pd.to_datetime(rows.bw_date).dt.date]


def group(df, vic):
    """Which stage 2 weights a race uses: Victoria's covered races have their own once its sectionals are in (Test 17, E)."""
    return np.where(~df.qld.astype(bool), "none", np.where(vic & df.state.astype(str).eq("VIC"), "VIC", "covered"))


def by_name(hist):
    """{horse name: its Betfair id the last time it ran}, from every past runner row that has one."""
    h = hist[hist.horse_bw.notna() & hist.horse_name.notna()]
    return h.sort_values("bw_start", kind="stable").drop_duplicates("horse_name", keep="last").set_index("horse_name").horse_bw


def known(rows, ids):
    """A card's horses with their ids. Betwatch has no Betfair id on a horse until Betfair's market is mapped, on 24 Dec 2026 about 9:40am, after
    TAB's open; a horse without one was looked up as a stranger and priced with NO past form (Test 28). Its name finds it. An id Betwatch gives stands."""
    return rows.assign(horse_bw=pd.to_numeric(rows.horse_bw, errors="coerce").fillna(rows.horse_name.map(ids).astype(float)))


class Model:
    def __init__(self, hist, runs, today, vic=False):
        """hist: every Betwatch runner row before today. Trains once. vic: Victoria's sectionals are among `runs`."""
        self.vic, self.exact = vic, True
        self.hist, self.runs, self.today, self.top = hist.reset_index(drop=True), runs, today, class_top(hist)
        self.key, self.tracks = hkey(self.hist), set(runs.track)
        ok = ~self.hist.scratched & self.hist.bw_start.notna()
        self.last_race = self.hist.loc[self.hist.bw_start.where(ok).idxmax(), "bw_race"]   # today's 60-day windows end here
        df = add_vs(attach(frame(self.hist, today, top=self.top), runs, today))
        df["qld"] = df.rq_track & df.groupby("race").sec_runs.transform(lambda s: s.notna().any())
        past = df[df.res]; g = past.groupby("race")
        past = past[(g.won.transform("sum") == 1) & (past.field >= 4) & g.p_tab_open.transform(lambda s: s.notna().all())
                    & (past.date >= "2023-01-01")]
        tr, va = past[past.date < TRAIN_END], past[(past.date >= TRAIN_END) & (past.date < VALID_END)]
        te = past[past.date >= TEST_START]
        print(f"races: train {tr.race.nunique():,}, validation {va.race.nunique():,}, 2026 {te.race.nunique():,}", flush=True)
        if tr.race.nunique() < MIN_TRAIN:
            sys.exit(f"only {tr.race.nunique():,} training races: the stored history is missing. Not betting on this model")
        va, te, self.m, self.blend = fit(tr, va, te, FEAT, CATS)
        self.w = {}
        gv = group(va, vic)
        for k in ("covered", "none") + (("VIC",) if vic else ()):
            v = va[gv == k]; self.w[k] = stage2_fit(v if v.race.nunique() >= 200 else va)
        self.te = te[["race", "date", "won", "qld", "tab_open", "tab_last", "p_tab_open", "p_tree", "p_model", "state"]].copy()
        print("stage 2: " + ", ".join(f"{k} {a:.2f}/{b:.2f}" for k, (a, b) in self.w.items()), flush=True)

    def known(self, rows):
        if not hasattr(self, "ids"):
            self.ids = by_name(self.hist)
        return known(rows, self.ids)

    def inputs(self, rows):
        """Form inputs for today's races in `rows`, from only the history rows that can touch them."""
        rows = self.known(rows)
        if not self.exact:                                               # the shortcut failed its self-test: the slow, full way
            df = frame(pd.concat([self.hist, rows], ignore_index=True), self.today, top=self.top)
            return self.sections(df[df.today].copy())
        r = rows[~rows.scratched]; h = self.hist
        mine = self.key.isin(set(hkey(r).dropna()))
        races = h.bw_race.isin(set(h.bw_race[mine]) | {self.last_race})
        need = races | h.driver.isin(set(r.driver.dropna())) | h.trainer.isin(set(r.trainer.dropna())) | h.bw_track.isin(set(r.bw_track))
        sub = pd.concat([h[need], rows], ignore_index=True)
        whole = np.r_[races[need].to_numpy(), np.ones(len(rows), bool)]
        df = frame(sub, self.today, top=self.top, horse_rows=whole)
        return self.sections(df[df.today].copy())

    def sections(self, df):
        from rq_join import norm_name
        names = set(df.horse_name.map(norm_name).dropna())
        few = self.runs[self.runs.name.isin(names | {self.runs.name.iloc[0]})]      # never empty
        df = add_vs(attach(df, few, self.today))
        df["qld"] = df.k_track.isin(self.tracks)
        if self.vic:
            # price a race as it was trained (Test 17): sectionals only at tracks that are timed, and there a horse with no
            # timed run counts 0 runs, not blank. Without Victoria this hardly matters; with it NSW is full of timed horses
            df["sec_runs"] = df.sec_runs.fillna(0.0)
            df[SECT_ALL] = df[SECT_ALL].where(df.qld)
        df["p_model"] = renorm(self.m.predict_proba(df[FEAT + CATS], num_iteration=self.m.best_iteration_)[:, 1], df.race)
        return df

    def price(self, df, late=None):
        """Stage 2 on TAB's first prices; only races where every runner has one."""
        inv = (1 / df.tab_open).where(df.tab_open > 1); g = inv.groupby(df.race)
        df["p_tab_open"] = (inv / g.transform("sum")).where(inv.notna().groupby(df.race).transform("all"))
        d = df[df.groupby("race").p_tab_open.transform(lambda s: s.notna().all()) & (df.field >= 4)].copy()
        d["p_s2"] = np.nan; gd = group(d, self.vic)
        for k in self.w:
            i = pd.Series(gd == k, d.index)
            if i.any():
                d.loc[i, "p_s2"] = np.asarray(apply2(d[i], *self.w[k]))
        return at_open(d, {} if late is None else late)


def selftest(m, rows):
    """Today's shortcut against the full rebuild, on real rows. On any difference the shortcut is not used: a live morning
    carries on with full rebuilds (minutes slower when a field changes), so no bet ever rests on inputs that disagree."""
    rows = m.known(rows); full = frame(pd.concat([m.hist, rows], ignore_index=True), m.today, top=m.top)
    a = m.price(m.sections(full[full.today].copy())).set_index(["race", "number"]).sort_index()
    t = time.time(); b = m.price(m.inputs(rows)).set_index(["race", "number"]).sort_index(); t = time.time() - t
    bad = [c for c in FEAT + ["p_model", "p_s2", "edge"]
           if not np.allclose(a[c].astype(float), b[c].astype(float), rtol=1e-9, atol=1e-9, equal_nan=True)] if a.index.equals(b.index) else ["runners"]
    bad += [c for c in CATS if not (a[c].astype(str) == b[c].astype(str)).all()] if a.index.equals(b.index) else []
    print(f"self-test {m.today}: {len(a)} runners in {a.reset_index().race.nunique()} races, {len(FEAT)} inputs; shortcut {t:.1f}s; "
          + (f"DIFFERS in {len(bad)}: {bad[:8]}" if bad else "every input and price agrees"), flush=True)
    m.exact = not bad
    return not bad


def send(order, bet, stake, session, folder):
    """One pick through betmatic_send.py. Returns (done, what happened); the label check there stops a second bet."""
    fn = os.path.join(folder, f"harness-{order[0]}-betmatic.csv")
    with open(fn, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(ORDER_COLS); w.writerow(order)
    cmd = [sys.executable, str(ROOT / "betmatic/betmatic_send.py"), "send", fn, "--unit", str(stake), "--session", session,
           "--bookie", "TAB", "--now", "--code", "Harness", "--quiet"] + (["--send"] if bet == "send" else [])
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return False, "BetMatic did not answer in 2 minutes"
    out = (p.stdout + "\n" + p.stderr).strip().splitlines()
    tally = next((l for l in out if l.startswith(("sent:", "already on", "dry run", "skipped", "failed"))), "")
    if p.returncode or not tally:
        return False, (out[-1] if out else "no answer")[:160]
    return tally.startswith(("sent:", "already on", "dry run")), tally[:160]


def compare_live(m):
    """Live prices use the trees alone (as bw_live.py always has); every test used the trees + logistic blend, and stage 2
    is fitted on the blend. 2026, real books only: does it matter? Counts and scores only."""
    from hx_model import winner_ll
    t = m.te; t["book"] = (1 / t.tab_open).groupby(t.race).transform("sum"); out = {}
    for n, c in (("trees alone (live)", "p_tree"), (f"blend {m.blend:.1f}/{1 - m.blend:.1f} (tested)", "p_model")):
        x = t.assign(p_model=t[c]); p = pd.Series(np.nan, x.index)
        gx = group(x, m.vic)
        for k in m.w:
            i = pd.Series(gx == k, x.index)
            p[i] = np.asarray(apply2(x[i], *m.w[k]))
        b = (p * t.tab_open >= 1 + EDGE) & (t.book >= 1) & (t.tab_last > 1); out[n] = b
        for g, j in (("all", t.qld | True), ("VIC", t.state.astype(str) == "VIC"), ("QLD+TAS", t.state.astype(str).isin(["QLD", "TAS"])), ("other", ~t.state.astype(str).isin(["VIC", "QLD", "TAS"]))):
            y = t[b & j]
            # no ROI here: these bets include races with a later scratching, whose first prices were not real value (Test 20)
            print(f"{n}, {g}: log loss {winner_ll(p[j], t.won[j], t.race[j]):.4f}; {len(y)} bets")
    a, b = out.values(); print(f"bets in both {int((a & b).sum())}, trees alone only {int((a & ~b).sum())}, blend only {int((b & ~a).sum())}")


def betmatic_state(session):
    """Is BetMatic ready for a bet? {"running", "machines", "balance", "note"}; never raises."""
    try:
        sys.path.insert(0, str(ROOT / "betmatic"))
        import betmatic_send as S
        bm = S.BM(); mine = [x for x in S.sessions(bm) if str(x.get("id")) == str(session)]; rd = S.readiness(bm)
        if not mine:
            return {"running": False, "note": "session not found"}
        n, live = int(rd.get("bot_session_running") or 0), int(rd.get("accounts_running") or 0)
        # the same rule betmatic_send.send applies: a machine connected, and the session (or, if its snapshot is stale, some session) running
        return {"running": bool(n and (mine[0].get("bot_running") or live)), "machines": n, "sessions_running": live,
                "balance": mine[0].get("balance"), "as_at": mine[0].get("update_time")}
    except (Exception, SystemExit) as e:                      # noqa: BLE001
        return {"running": False, "note": f"could not ask BetMatic: {type(e).__name__}"}


def public(what):
    """What the public log may say about a send: its kind only. An error can carry a web address with the horse's label in it."""
    for key in ("sent:", "already on", "dry run", "is not running", "no bot machine", "skipped:", "failed", "did not answer"):
        if key in what:
            return key.rstrip(":")
    return "a problem (details sealed)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cache"); ap.add_argument("--pub", required=True); ap.add_argument("--rq", default=""); ap.add_argument("--tas", default="")
    ap.add_argument("--vic", action="store_true", help="Victoria's sectionals too (vic_join.py, from the same checkout as --tas; Test 17)")
    ap.add_argument("--until", default="10:55"); ap.add_argument("--every", type=float, default=20)
    ap.add_argument("--bet", choices=["off", "dry", "send"], default="dry"); ap.add_argument("--stake", default="0"); ap.add_argument("--session", default="")
    ap.add_argument("--state", default="", help="write the sealed state here"); ap.add_argument("--publish", default="", help="command run after each write")
    ap.add_argument("--selftest", default="", help="a past day: price it both ways, then stop")
    a = ap.parse_args()
    from greyhound import betwatch as B, sealed
    now = lambda: datetime.now(SYD)
    today = date.fromisoformat(a.selftest) if a.selftest else now().date()
    t0 = time.time()
    bw = load_betwatch(a.cache)
    if a.selftest:
        d = pd.to_datetime(bw.bw_date).dt.date
        rows, bw = fill_today(bw[d == today]), bw[d < today]
        rows = rows.assign(bw_pos=np.nan, bw_has_results=False)
    elif pd.Timestamp(bw.bw_date.max()).date() < today - timedelta(days=1):
        bw = pd.concat([bw, fetch_recent(bw, today - timedelta(days=1))], ignore_index=True)
    bw = bw.drop_duplicates(["bw_race", "number"], keep="last")              # as bw_live.py: a few runners are listed twice
    bw = bw[pd.to_datetime(bw.bw_date).dt.date < today]
    parts = [load_dir(a.rq)] if a.rq else []
    if a.tas:
        from tas_join import load_tas
        parts.append(load_tas(a.tas))
    if a.vic:
        from vic_join import load_vic
        v = load_vic(a.tas, bw); parts.append(v); age = (today - v.date.max().date()).days
        print(f"Victoria's sectionals end {age} days ago" + (": TOP UP the hub list" if age > 14 else ""), flush=True)
    runs = pd.concat(parts, ignore_index=True); runs = run_features(runs[runs.date < pd.Timestamp(today)])
    m = Model(bw, runs, today, a.vic)
    print(f"ready in {(time.time() - t0) / 60:.1f} minutes at {now():%H:%M:%S}", flush=True)
    if a.selftest:
        ok = selftest(m, rows); compare_live(m)
        return None if ok else sys.exit("the shortcut does not match the full rebuild")

    with tempfile.NamedTemporaryFile("wb", suffix=".pem", delete=False) as fh:
        fh.write(base64.b64decode(a.pub)); pk = Path(fh.name)
    folder = tempfile.mkdtemp(); s = B._session(); hh, mm = map(int, a.until.split(":"))
    form, sig, log, tested, last_pub, last_line, polls, errs = {}, {}, {}, False, 0, 0, 0, 0
    lag, shown, bmst, bm_at = [], None, None, 0
    while (now().hour, now().minute) < (hh, mm):
        t = time.time()
        if a.bet != "off" and t - bm_at > 600:
            was, bmst, bm_at = bmst, betmatic_state(a.session), t
            if not was or was["running"] != bmst["running"]:
                print(f"{now():%H:%M:%S} BetMatic session running: {'yes' if bmst['running'] else 'NO, ' + bmst.get('note', 'no bets can be placed')}", flush=True)
        try:
            races = B.fetch_day(s, today.isoformat(), ("Harness",), B.AU_STATES)
            rows = pd.DataFrame([x for r in races for x in runner_rows(B.compact(r))])
        except Exception as e:                                # noqa: BLE001 (a bad poll must not end the morning)
            errs += 1; print(f"{now():%H:%M:%S} poll failed: {type(e).__name__}", flush=True)
            if errs >= 30:
                sys.exit("30 polls failed in a row")
            time.sleep(a.every); continue
        errs = 0; polls += 1
        if len(rows):
            rows = fill_today(rows)
            new = {k: hash(tuple(map(str, g[SIG].to_numpy().ravel()))) for k, g in rows.groupby("bw_race")}
            ch = [k for k in new if sig.get(k) != new[k]]
            if ch:
                if not tested:
                    selftest(m, rows); tested = True
                x = m.inputs(rows[rows.bw_race.isin(ch)])
                for k in ch:
                    form[k], sig[k] = x[x.race == k], new[k]
            cur = pd.concat([form[k] for k in new if len(form.get(k, ()))])
            px = rows.set_index(["bw_race", "number"])[["tab_open", "tab_last", "tab_open_hours"]]
            i = pd.MultiIndex.from_arrays([cur.race, cur.number])
            for c in px:
                cur[c] = px[c].reindex(i).to_numpy()
            d = m.price(cur, late_share(rows)); d = d[d.book_first >= 1]       # a first book under 100% is a placeholder, not a price
            soon = pd.Timestamp.now(tz="UTC").tz_localize(None) + pd.Timedelta(minutes=2)
            picks = d[(d.edge >= EDGE) & (d.start > soon)].sort_values("start")
            keys = set()
            for r in picks.itertuples():
                k = f"{r.TRACK}|{int(r.race_number)}|{int(r.number)}"; keys.add(k)
                p = log.get(k)
                if p is None:
                    p = log[k] = dict(pick_row(r), found_at=f"{now():%H:%M:%S}", tab_at_found=r.tab_last, min_price=float(order_row(today, r)[5]),
                                      status="off" if a.bet == "off" else "waiting", tries=0, next_try=0)
                    lag.append((pd.Timestamp.now(tz="UTC").tz_localize(None) - (r.start - pd.Timedelta(hours=r.tab_open_hours))).total_seconds())
                p["tab_latest"] = r.tab_last
                if p["status"] == "waiting" and time.time() >= p["next_try"]:
                    ok, what = send(order_row(today, r), a.bet, a.stake, a.session, folder)
                    p["tries"] += 1; p["betmatic"] = what
                    if ok:
                        p["status"] = a.bet; p["sent_at"] = f"{now():%H:%M:%S}"; p["tab_at_send"] = r.tab_last
                    else:
                        p["next_try"] = time.time() + 60      # BetMatic down or the session stopped: again in a minute
                    print(f"{now():%H:%M:%S} BetMatic: {public(what)}", flush=True)
            for k, p in log.items():
                p["still_a_pick"] = k in keys
            priced = d.race.nunique(); state = json.dumps([bool(bmst and bmst["running"]), new.keys() == sig.keys() and priced == len(new)]) + json.dumps({k: (p["status"], p["still_a_pick"], p.get("betmatic")) for k, p in log.items()})
            if state != shown or time.time() - last_pub > 600:
                near = d[d.edge < EDGE].sort_values("edge", ascending=False).head(10)
                body = {"day": str(today), "updated": f"{now():%H:%M:%S}", "bet": a.bet, "stake": a.stake, "polls": polls, "races": len(new),
                        "priced": priced, "betmatic": bmst, "picks": [{k: v for k, v in p.items() if k != "next_try"} for p in log.values()],
                        "closest_not_bets": [pick_row(r) for r in near.itertuples()]}
                lines, sha = sealed.seal(json.dumps(body, default=str).encode(), pk)
                if state != shown:
                    print("\n".join(lines), flush=True)
                if a.state:
                    Path(a.state).write_text("\n".join(lines) + "\n")
                    if a.publish:
                        q = subprocess.run(a.publish, shell=True, capture_output=True, text=True)
                        if q.returncode:
                            print("state not published", flush=True)
                shown, last_pub = state, time.time()
            if ch or time.time() - last_line > 300:
                print(f"{now():%H:%M:%S} poll {polls}: {len(new)} races, {priced} priced, {len(keys)} picks now, {len(log)} so far; "
                      f"{len(ch)} races rebuilt; {time.time() - t:.1f}s", flush=True); last_line = time.time()
        time.sleep(max(1, a.every - (time.time() - t)))
    c = pd.Series([p["status"] for p in log.values()], dtype=object).value_counts().to_dict()
    print(f"done at {now():%H:%M:%S}: {polls} polls, {len(log)} picks {c}" + (f"; seconds from TAB's first price to found: {[round(x) for x in lag]}" if lag else ""))


if __name__ == "__main__":
    main()
