"""The BSP-taught model on paper, live (22 Dec 2026; Tests 23 and 25). It places nothing, except the bet
sheet while live_switch.json on main says the day is live (bw_send.py); on every other day BetMatic is only asked to CHECK it (sheet_check).

    python research/harness/bw_paper.py BETFAIR_DIR BETWATCH_DIR --td tas-data --rq rq-cache --pub PUBKEY_B64 --state FILE --publish CMD
    ... --selftest YYYY-MM-DD       a past day, priced from the card alone and the full way, compared; then stop

Test 25's model exactly: form, ratings, past market strength, time figures and sectionals (Victoria's too), taught BSP race by race on races
to Dec 2025, joined with TAB's first price. Built once before TAB opens, then today's card is read every 30 seconds. Kept for each race the
moment TAB has priced the whole field: our price and TAB's for EVERY runner, so new races can be scored against the final market, not only
the few bets. Kept for each pick (5% edge or more; 10% marked): TAB's price when found and 1 and 5 minutes later, and the driver as listed
then. The log shows counts only; everything else is sealed. On start it re-scores 2026, which must match Test 25.

THE SHEET (23 Dec 2026, founder: "When I say bet sheet I mean sent to betmatic", "Yes" to building it in check mode first; Test 27). Before
TAB opens, each race's orders: a horse, the lowest and highest TAB price that clear a 10% edge, worked out from our own price alone. Made
again when a race's card changes, frozen when TAB prices its first runner, and checked against BetMatic's own race schedule by
betmatic_send.py's dry run. LIVE only while live_switch.json says so (read every poll with --live), and only if the self-test and the 2026 re-score pass (23 Dec 2026, founder: "That's fine,
send them at $50 a bet live", for 24 Dec; VIC and QLD first, as agreed on 22 Dec). The live picks stay on paper either way.
    ... --sheet-only     today's sheet from the card as it stands, checked and sealed; then stop
"""
import argparse, base64, csv, gzip, json, math, os, signal, subprocess, sys, tempfile, time
from datetime import date, datetime, timedelta
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_fast, bw_scr
from bw_fast import SIG, hkey, fill_today
from bw_data import load_betwatch, runner_rows
from bw_live import frame, class_top, fetch_recent, late_share, FEATS, CATS, SYD, TRAIN_END, VALID_END, TEST_START, MAX_DRIFT, ORDER_COLS
from hx_data import load as load_bf
from rq_join import load_dir, run_features, attach, add_vs, norm_name, SECT_ALL
from bw_vic import usable, stage2
from bw_ratings import margins, ll
from bw_better import by_race, PAST
from bw_bsp import add_bsp
from tas_join import load_tas
from vic_join import load_vic
from hx_ratings import prepare, ratings, ahead, price, add_inputs, last_chance, TUNED, TUNED_MARKET
from hx_times import times, figures, add_figures, FIG
from bw_sheet import ranges
from bw_ladder import known
from bw_ladder2 import ladder, SHAPES as STAKES, STEPS
import bw_send

SEEDS, LOW, HIGH, MIN_TRAIN = 2, .05, .10, 20000
FOLLOW, BOOK = (.70 if os.environ.get("HARNESS_KEY") == "name" else .75), 1.37          # Tests 30 and 27, fitted on Jul to Dec 2025: TAB's opening share ~ our price to this power, and TAB's usual opening book
TEST25 = 1.6549 if os.environ.get("HARNESS_KEY") == "name" else 1.6771     # 2026 log loss with TAB (Test 29 by name, Test 25 by id): a model far from this is not the tested one, and may not bet
UNIT, TOP, LEAST = 3.46, 3, .05    # Test 38: units = 3.46 x our edge (to 50%), so the average bet is 1 unit (3.4632 in run 52194891069; its cap was never reached); only our 3 shortest runners; an extra under 0.05 units waits for the next step
STAKE = 100                       # dollars an order: only what the dry run is told


def rated(d, o, mk):
    """Ratings and past market strength as inputs, on rows in the same order (as bw_better.build). Returns the names."""
    new = add_inputs(d, o); mkt = add_inputs(d, mk, "rm"); g = d.groupby("race")
    for c in ("bwh_tab_mr_ewm", "bwh_tabperf_ewm"):
        d[f"{c}_vs"] = d[c] - g[c].transform("mean"); mkt.append(f"{c}_vs")
    return new + mkt + PAST


def stored(path, F, va):
    """(trees, weights) as bw_trees.py left them: 8 builds, made once (Test 42), so a run is ready about 10 minutes sooner and every run of a day prices alike. None, and the
    run builds its own 2 as before, when there is no file, the inputs are not the same ones, or the trees do not score Jul to Dec 2025 as they did when they were made."""
    if not path or not os.path.exists(path):
        return None
    try:
        import lightgbm as lgb
        k = json.load(gzip.open(path, "rt")); models = [lgb.Booster(model_str=x) for x in k["models"]] if k["F"] == list(F) else []
        got = ll(price(sum(m.predict(va[F]) for m in models) / len(models), va.race, 1.0), va) if models else float("nan")
    except Exception as e:                                             # a spoilt file must never stop a morning
        print(f"stored trees not used: {type(e).__name__}", flush=True); return None
    ok = abs(got - k["loss"]) <= .002; print(f"stored trees of {k['made']}: {len(models)} builds, {got:.4f} against {k['loss']:.4f} when made: {'used' if ok else 'NOT used'}", flush=True)
    return (models, {g: tuple(w) for g, w in k["w"].items()}) if ok else None


class Paper(bw_fast.Model):
    def __init__(self, hist, today, td, rq, bf, train=True):
        t0 = time.time(); self.hist, self.today, self.td, self.top = hist.reset_index(drop=True), today, td, class_top(hist)
        self.vic = self.exact = True; self.key = hkey(self.hist); ok = ~self.hist.scratched & self.hist.bw_start.notna()
        self.last_race = self.hist.loc[self.hist.bw_start.where(ok).idxmax(), "bw_race"]
        v = load_vic(td, hist); raw = pd.concat([load_dir(rq), load_tas(td), v], ignore_index=True); self.raw = raw[raw.date < pd.Timestamp(today)]
        print(f"Victoria's sectionals end {(today - v.date.max().date()).days} days ago", flush=True)
        self.runs = run_features(self.raw); self.tracks = set(self.runs.track)
        base = frame(self.hist, today, top=self.top).reset_index(drop=True); assert not base.today.any()
        P = prepare(base, margins(td, base)); self.s1, self.s2 = {}, {}
        o, mk = ratings(P, keep=self.s1, **TUNED), ratings(P, market=last_chance(base), keep=self.s2, **TUNED_MARKET)
        d = add_vs(attach(base, self.runs)); assert len(d) == len(base)
        d["qld"] = d["covered"] = d.rq_track & d.groupby("race").sec_runs.transform(lambda s: s.notna().any())
        fig = figures(base, times(td, self.raw, base), o[:, 1], TRAIN_END); self.past = pd.concat([d[["hkey", "start", "race"]], fig], axis=1)
        self.X = FEATS + SECT_ALL + rated(d, o, mk) + add_figures(d, fig); d = d.copy(); print(f"rows ready: {len(self.X)} inputs [{(time.time() - t0) / 60:.1f} min]", flush=True)
        if not train:
            return
        u = add_bsp(d, bf).loc[usable(d).index]; F = self.X + CATS; tr, va, full = u[u.date < TRAIN_END], u[(u.date >= TRAIN_END) & (u.date < VALID_END)], u[u.date < VALID_END]
        print(f"races: train {tr.race.nunique():,}, validation {va.race.nunique():,}; full BSP book on {full.drop_duplicates('race').p_bsp.notna().mean():.0%}", flush=True)
        if tr.race.nunique() < MIN_TRAIN:
            sys.exit("too few training races: the stored history is missing")
        assert not {"bsp", "p_bsp", "p_last", "target", "tab_last", "won", "bw_pos", "tab_open", "p_tab_open"} & set(F)
        kept = stored(os.environ.get("TREES"), F, va)
        if kept:
            self.models, self.w = kept
        else:
            pv, self.models = 0, []
            for s in range(SEEDS):
                m = by_race(tr, F, 3000, va, s, "target"); pv = pv + m.predict(va[F]) / SEEDS; self.models.append(by_race(full, F, int(m.best_iteration * 1.1), None, s, "target"))
                print(f"model {s + 1}: {m.best_iteration} rounds [{(time.time() - t0) / 60:.1f} min]", flush=True)
            v = va.assign(p_model=price(pv, va.race, 1.0)); _, self.w = stage2(v, v, True); print("stage 2: " + ", ".join(f"{k} {a:.2f}/{b:.2f}" for k, (a, b) in self.w.items()))
        self.te = u[u.date >= TEST_START]

    def chances(self, d):
        return price(sum(m.predict(d[self.X + CATS]) for m in self.models) / len(self.models), d.race, 1.0)

    def sections(self, df):
        """Everything after bw_live.frame for races still to come: sectionals, ratings, figures, our chance."""
        names = set(df.horse_name.map(norm_name).dropna()); few = self.runs[self.runs.name.isin(names | {self.runs.name.iloc[0]})]
        df = add_vs(attach(df, few, self.today)).reset_index(drop=True); df["qld"] = df["covered"] = df.k_track.isin(self.tracks)
        df["sec_runs"] = df.sec_runs.fillna(0.0); df[SECT_ALL] = df[SECT_ALL].where(df.qld)
        rated(df, ahead(self.s1, df), ahead(self.s2, df))
        x = pd.concat([self.past[self.past.hkey.isin(set(df.hkey.dropna()))], df[["hkey", "start", "race"]].assign(**{c: np.nan for c in FIG}, now=1.0)], ignore_index=True)
        x["start"] = x.start.where(x.now.isna(), x.start.max()); tim = add_figures(x, x[FIG].copy()); df[tim] = x.loc[x.now == 1, tim].to_numpy()
        df = df.copy(); df["p_model"] = self.chances(df) if hasattr(self, "models") else np.nan
        return df


def full_way(m, rows):
    """Today's races with every input worked out from the whole history with today's card in it: what sections() must equal."""
    base = frame(pd.concat([m.hist, m.known(rows)], ignore_index=True), m.today, top=m.top).reset_index(drop=True); P = prepare(base, margins(m.td, base))
    o, mk = ratings(P, **TUNED), ratings(P, market=last_chance(base), **TUNED_MARKET); d = add_vs(attach(base, m.runs, m.today)); assert len(d) == len(base)
    t = d.today; d["qld"] = d.k_track.isin(m.tracks); d.loc[t, "sec_runs"] = d.loc[t, "sec_runs"].fillna(0.0); d.loc[t, SECT_ALL] = d.loc[t, SECT_ALL].where(d.qld[t])
    rated(d, o, mk); add_figures(d, figures(base, times(m.td, m.raw, base), o[:, 1], TRAIN_END)); return d[t].copy()


def same_day_blind(rows):
    return rows.assign(bw_pos=np.nan, bw_has_results=False)


def rescore(m, bw_dir):
    """2026 to yesterday with this very model: the log loss and bets must match Test 25 (1.6771; 1,036 bets at 10% to 21 Dec)."""
    te = m.te.assign(p_model=m.chances(m.te)); p = m.price(te.assign(field=te.field))
    x = p.merge(bw_scr.read(bw_dir, TEST_START[:7]), on=["race", "number"], how="left"); bt = x.groupby("race").tab_open.transform(lambda s: (1 / s).sum()) + x.late_first
    q = x.p_s2 * (1 - x.late_first / bt); ok = x.late_n.notna() & (bt >= 1) & (x.tab_last > 1)
    print(f"2026 again: {te.race.nunique():,} races, log loss with TAB {ll(p.p_s2, p):.4f} (TAB first {ll(p.p_tab_open, p):.4f}), ours alone {ll(p.p_model, p):.4f}", flush=True)
    for e in (LOW, HIGH):
        b = x[ok & (q * x.tab_open >= 1 + e)]; r = np.where(b.won == 1, (b.tab_open - 1) * (1 - b.late_out), -1.0); big = (b.tab_open > 15).to_numpy(); top = np.sort(r)[::-1][:5]
        print(f"{e:.0%} edge: {len(b):,} bets, {int(b.won.sum())} winners, {r.mean():+.1%} ({r.sum():+.1f} units); $15 or less {(~big).sum():,}, {int(b.won[~big].sum())} winners, {r[~big].mean():+.1%} ({r[~big].sum():+.1f}); "
              f"over $15 {big.sum()}, {int(b.won[big].sum())} winners ({r[big].sum():+.1f}); five biggest wins {top.round(1).tolist()}", flush=True)
    return ll(p.p_s2, p)


def is_open(prices):
    """TAB is up on a race once at least half its field, and two horses, have a price. On 26 Dec 2026 Betwatch showed ONE horse at $1.01 in three races TAB had
    not opened (Melton R3 and R8, Globe Derby R3); any price at all used to count, so the orders waiting on them were cancelled as missed."""
    return int(prices.notna().sum()) >= max(2, math.ceil(len(prices) / 2))


def day_done(new, orders, opened, starts, utc):
    """The day is done once every race still without a result has been open 10 minutes or has started."""
    return all(starts[k] <= utc or k in opened and (utc - opened[k]).total_seconds() > 600 for k in new)


def switched(live, make, read=bw_send.read_switch):
    """The live sheet as the switch on GitHub says now: (Sender or None). A switch that cannot be read or understood changes nothing: off stays off, and
    orders already on stay on and watched."""
    try:
        want = bw_send.wanted(read(), make(0, []).day)
        if live is None:
            live = make(*want) if want else None; moved = bool(want)
        else:
            moved = live.turn(want)
        if moved:
            print(f"LIVE sheet: {f'ON, ${live.unit} a bet, {live.plan}, ' + ','.join(sorted(live.states)) if live.unit else 'OFF'}", flush=True)
    except Exception as e:                                    # noqa: BLE001
        print(f"LIVE switch: {type(e).__name__}, left as it was", flush=True)
    return live


def live_step(live, orders, tested, take=False):
    """One pass of the live sheet. A fault never ends the run and never sends: it is said, and tried again next time. Nothing is sent until any
    orders left by an earlier run are cancelled and the self-test has passed. take: the earlier run was today's own, so its orders are taken over as they
    stand instead (29 Dec 2026, founder: "keep orders open if the market hasn't opened")."""
    if not live or not tested:
        return
    def fresh():
        if not live.ready and take:
            live.adopt({(live.slug(live.day, b["track"]), b["race"]): k for k, b in orders.items()}); bm = live.bm(); live.ready = True
            for x in live.on.values():
                if x.get("end") == "fired":
                    x["bets"] = live.bets(bm, x["id"])
            print(f"LIVE sheet: took over {len(live.on)} orders from the run before", flush=True)
        elif not live.ready:
            ok, bad = live.clear("a fresh start"); live.ready = True; print(f"LIVE sheet: ready; {ok} old orders cancelled, {bad} would not cancel", flush=True)
    for step in (fresh, lambda: live.sync(orders) if live.ready else None, lambda: live.after_open(orders)):
        try:
            r = step()
            if isinstance(r, dict):
                print(f"LIVE sheet: {r['sent']} sent, {r['cancelled']} cancelled, {r['refused']} refused, {r['waiting']} waiting for TAB", flush=True)
            elif r:
                print(f"LIVE sheet: {live.counts()}", flush=True)
        except Exception as e:                                # noqa: BLE001
            live.problem = type(e).__name__; print(f"LIVE sheet: {type(e).__name__}, will try again", flush=True)


def selftest(m, rows):
    """The day's inputs from the card alone against the full way. On any difference: which inputs, and by how much."""
    k = ["race", "number"]; a = full_way(m, rows).set_index(k).sort_index(); t = time.time(); b = m.inputs(rows).set_index(k).sort_index(); t = time.time() - t
    if not a.index.equals(b.index):
        print("self-test: the runners differ"); return False
    f = lambda d, c: d[c].astype(float).to_numpy(); bad = [c for c in m.X if not np.allclose(f(a, c), f(b, c), rtol=1e-9, atol=1e-9, equal_nan=True)]
    bad += [c for c in CATS if not (a[c].astype(str).to_numpy() == b[c].astype(str).to_numpy()).all()]
    if hasattr(m, "models") and not np.allclose(m.chances(a.reset_index()), b.p_model, rtol=1e-9):
        bad.append("our chance")
    for c in bad:                                                      # what differs, for how many and by how much: counts only, the log is public (1 Jan 2027)
        if c in CATS:
            w = (a[c].astype(str).to_numpy() != b[c].astype(str).to_numpy()); print(f"  {c}: {int(w.sum())} runners", flush=True); continue
        u, v = (np.asarray(m.chances(a.reset_index()), float), b.p_model.to_numpy(float)) if c == "our chance" else (f(a, c), f(b, c))
        w = ~np.isclose(u, v, rtol=1e-9, atol=1e-9, equal_nan=True); g = np.abs(u - v)[w]; r = a.reset_index().race.to_numpy()[w]
        print(f"  {c}: {int(w.sum())} runners in {len(set(r))} races, blank one way only {int((np.isnan(u) != np.isnan(v)).sum())}, largest gap {np.nanmax(g) if np.isfinite(g).any() else float('nan'):.6g}", flush=True)
    print(f"self-test {m.today}: {len(a)} runners in {a.reset_index().race.nunique()} races, {len(m.X)} inputs, card alone {t:.1f}s: " + (f"DIFFERS in {len(bad)}: {bad[:10]}" if bad else "every input and chance agrees"), flush=True)
    return not bad


def sheet_orders(m, d):
    """{race: [[number, horse, lowest, highest price], ...]} for races not yet priced, from our own price and no price of today's."""
    d = d[d.groupby("race").race.transform("size") >= 4]
    if not len(d):
        return {}
    x = d.assign(gone=0.0, p0=d.p_model, grp=np.where(~d.covered.astype(bool), "none", np.where(d.state.astype(str).eq("VIC"), "VIC", "covered")))
    lo, hi = ranges(x, m.w, FOLLOW, BOOK)[HIGH].T; x = x.assign(lo=lo, hi=hi); out = {k: [] for k in x.race.unique()}
    for q in x[x.lo.notna()].itertuples():
        out[q.race].append([int(q.number), q.horse_name, round(float(q.lo), 2), round(float(q.hi), 2)])
    return out


def ladders(m, d):
    """{race: [[number, horse, lowest, highest price, units, step], ...]}: Test 38's edge ladder for races not yet priced. The same range as sheet_orders, cut at 1, 1.25, 1.5
    and 2 times the lowest price; what should be on at each step is worked out by the backtest's own functions, and each order carries only what the ones before it have not."""
    d = d[d.groupby("race").race.transform("size") >= 4]
    if not len(d):
        return {}
    x = d.assign(gone=0.0, p0=d.p_model, grp=np.where(~d.covered.astype(bool), "none", np.where(d.state.astype(str).eq("VIC"), "VIC", "covered")))
    lo, hi = ranges(x, m.w, FOLLOW, BOOK)[HIGH].T; due = UNIT * ladder(lo, hi, known(x, m.w, FOLLOW, BOOK), STAKES["edge"]); short = x.groupby("race").p0.rank(ascending=False, method="first").to_numpy(); out = {k: [] for k in x.race.unique()}
    for i, q in enumerate(x.itertuples()):
        on = 0.0
        for s in range(len(STEPS)) if lo[i] == lo[i] and short[i] <= TOP else ():
            if due[i, s] - on >= LEAST:                                    # not so for a step past the highest price (nan)
                out[q.race].append([int(q.number), q.horse_name, round(float(lo[i] * STEPS[s]), 2), round(float(hi[i]), 2), round(float(due[i, s] - on), 3), s + 1]); on = due[i, s]
    return out


def sheet_check(day, book, session, unit=STAKE):
    """The sheet through betmatic_send.py's DRY RUN: every order matched to BetMatic's schedule (venue, race, number, name). --send is never passed,
    so nothing can be placed. Returns (counts, which name no runner; the skipped orders, for the sealed record only)."""
    with tempfile.TemporaryDirectory() as f:
        fn = os.path.join(f, "sheet.csv")
        with open(fn, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow([*ORDER_COLS, "step"]); w.writerows([str(day), b["track"], b["race"], n, h, f"{lo:.2f}", f"{hi:.2f}", u, "WIN", s] for b in book.values() for n, h, lo, hi, u, s in b["ladder"])
        try:
            p = subprocess.run([sys.executable, str(ROOT / "betmatic/betmatic_send.py"), "send", fn, "--unit", str(unit), "--session", session, "--bookie", "TAB", "--code", "Harness"], capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            return "BetMatic did not answer in 75 seconds", []
    out = (p.stdout + "\n" + p.stderr).strip().splitlines(); skips = [l[:220] for l in out if l.startswith("SKIP")]
    tally = next((l for l in reversed(out) if l.startswith(("dry run, would send", "skipped", "nothing to send"))), "")
    if p.returncode or not tally:
        return next((n for k, n in (("is not running", "the BetMatic session is not running"), ("no bot machine", "no BetMatic machine is connected"), ("not found on this account", "BetMatic session not found")) if k in "\n".join(out)),
                    "BetMatic check failed (details sealed)"), skips + out[-3:]
    return tally[:300], skips


def look(m, races, late_of=None):
    """A whole day at TAB's first prices, the model blind to its results: every runner with our price, TAB's first, 1 and 5 minutes after the
    whole field was priced, TAB's last, and the result. The field and drivers are the day's latest; later scratchings are allowed for (at_open)."""
    from bw_books import secs, series, at
    raw = pd.DataFrame([x for r in races for x in runner_rows(r)]).drop_duplicates(["bw_race", "number"], keep="last"); rows = same_day_blind(fill_today(raw))
    d = m.price(m.inputs(rows), late_share(rows)); d = d[d.book_first >= 1]; px = {}
    for r in races:
        live = [x for x in r.get("runners") or [] if not x.get("scratched")]; t = [series(x, "Tab") for x in live]
        if t and all(z[0] for z in t):
            t0 = max(z[0][0] for z in t)
            for x, z in zip(live, t):
                px[(r["id"], float(x["number"]))] = (at(z, t0 + 60), at(z, t0 + 300))
    res = raw.set_index(["bw_race", "number"]); num = lambda v, n=2: None if v is None or v != v else round(float(v), n); out = []
    for q in d.sort_values(["start", "race", "number"]).itertuples():
        z = res.loc[(q.race, q.number)]; a, b = px.get((q.race, float(q.number)), (None, None))
        out.append({"track": q.TRACK, "state": str(q.state), "race": int(q.race_number), "no": int(q.number), "horse": q.horse_name, "start": str(q.start), "edge": num(q.edge, 3), "fair": num(q.tab_open / (q.edge + 1)),
                    "ours": num(1 / q.p_model), "tab_first": num(q.tab_open), "tab_1m": num(a), "tab_5m": num(b), "tab_last": num(z.tab_last), "pos": num(z.bw_pos, 0), "done": bool(z.bw_has_results),
                    "first_book": num(q.book_first, 3), "own_book": num((1 / d.tab_open[d.race == q.race]).sum(), 3)})
    return out


def card_test(m, races, session):
    """Test 28 (24 Dec 2026). The morning's edges on the day's picks were not there when the same card was priced again at night, by the same model.
    Track condition was blamed first and cleared (run 51589943436: blank or guessed, 2026 is the same). Horses' Betfair ids are the other blank: this
    prices the day with them blank as the runs did until now, with the names standing in (bw_fast.known), and as Betwatch has them now. Counts only."""
    from greyhound import betwatch as B
    raw = pd.DataFrame([x for r in races for x in runner_rows(r)]).drop_duplicates(["bw_race", "number"], keep="last"); rows = same_day_blind(fill_today(raw)); res = raw.set_index(["bw_race", "number"]).bw_pos
    for i in range(1, 4):
        r = pd.DataFrame([x for q in B.fetch_day(session, (date.today() + timedelta(days=i)).isoformat(), ("Harness",), B.AU_STATES) for x in runner_rows(B.compact(q))])
        if len(r):
            no = r.horse_bw.isna(); print(f"a card {i} days off: {len(r)} runners, {int(no.sum())} with no id, {int(m.known(r).horse_bw[no].notna().sum())} of them known by name", flush=True)
    h = m.hist[m.hist.horse_bw.notna() & m.hist.horse_name.notna()].sort_values("bw_start", kind="stable"); prev = h.groupby("horse_name").horse_bw.shift(1); new = h.bw_date.astype(str) >= "2026"
    first = ~h.horse_bw.duplicated(); print(f"2026: name gives the right id on {(prev == h.horse_bw)[new & ~first].mean():.2%} of {int((new & ~first).sum()):,} runners that had run before, a wrong one on {(prev.notna() & (prev != h.horse_bw))[new].mean():.2%} of all", flush=True)
    was = h.groupby("horse_bw").horse_name.shift(1); ran = h.duplicated("horse_name"); ids, nms = h.groupby("horse_name").horse_bw.nunique(), h.groupby("horse_bw").horse_name.nunique(); runs = h.groupby("horse_name").size()
    print(f"horse key: {os.environ.get('HARNESS_KEY') or 'id'}. {len(ids):,} names, {len(nms):,} ids; names with 5 runs or more have {ids[runs >= 5].median():.0f} ids over {runs[runs >= 5].median():.0f} runs (median); {(nms > 1).mean():.1%} of ids are on more than one name; "
          f"2026: the id's last run was ANOTHER horse for {(was.notna() & (was != h.horse_name))[new].mean():.1%} of runners, the id is new on a horse that has run before for {(first & ran)[new].mean():.1%}", flush=True)
    keep = m.known; none = rows.assign(horse_bw=np.nan)
    for name, r, fix in (("ids as they are now", rows, True), ("ids blank, as until now", none, False), ("ids blank, found by name", none, True)):
        m.known = keep if fix else (lambda z: z); x = m.inputs(r); d = m.price(x, late_share(r)); d = d[d.book_first >= 1]; d["won"] = [int(res.get((a, b)) == 1) for a, b in zip(d.race, d.number)]; d = d[d.groupby("race").won.transform("sum") == 1]
        print(f"{m.today}, {name}: {(x.bwh_runs.fillna(0) == 0).mean():.0%} of runners with no past run; {d.race.nunique()} races, log loss alone {ll(d.p_model, d):.4f}, with TAB {ll(d.p_s2, d):.4f}, TAB first {ll(d.p_tab_open, d):.4f}; "
              f"{int((d.edge >= LOW).sum())} at 5%, {int((d.edge >= HIGH).sum())} at 10%", flush=True)
    m.known = keep


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("bf"); ap.add_argument("cache"); ap.add_argument("--td", required=True); ap.add_argument("--rq", required=True); ap.add_argument("--pub", required=True)
    ap.add_argument("--until", default="22:45"); ap.add_argument("--hours", type=float, default=5.65, help="this run stops after so long, leaves its orders waiting, and the next one takes them over"); ap.add_argument("--every", type=float, default=30); ap.add_argument("--state", default=""); ap.add_argument("--publish", default=""); ap.add_argument("--session", default=""); ap.add_argument("--sheet-only", action="store_true"); ap.add_argument("--live", action="store_true"); ap.add_argument("--selftest", default=""); ap.add_argument("--look", default="", help="a day: price its whole card at TAB's first prices, sealed with the results; then stop")
    ap.add_argument("--only", default="", help="look after these tracks and no others (comma separated): a second run beside the morning's (27 Dec 2026)")
    ap.add_argument("--beta", action="store_true", help="cards from Betwatch's beta feed for races the usual one does not list yet (29 Dec 2026, founder; Test 39)")
    a = ap.parse_args()
    from greyhound import betwatch as B, sealed
    now = lambda: datetime.now(SYD); today = date.fromisoformat(a.selftest or a.look) if a.selftest or a.look else now().date(); t0 = time.time()
    bw = load_betwatch(a.cache).drop_duplicates(["bw_race", "number"], keep="last"); day = lambda d: pd.to_datetime(d.bw_date).dt.date
    if a.selftest:
        rows = same_day_blind(fill_today(bw[day(bw) == today]))
    if a.selftest and not len(rows):                                    # a day the store does not have yet is fetched, as the morning run does (1 Jan 2027)
        got = [x for r in B.fetch_day(B._session(), today.isoformat(), ("Harness",), B.AU_STATES) for x in runner_rows(B.compact(r))]; rows = same_day_blind(fill_today(pd.DataFrame(got).drop_duplicates(["bw_race", "number"], keep="last")))
    if pd.Timestamp(bw.bw_date.max()).date() < today - timedelta(days=1):
        bw = pd.concat([bw, fetch_recent(bw, today - timedelta(days=1))], ignore_index=True).drop_duplicates(["bw_race", "number"], keep="last")
    m = Paper(bw[day(bw) < today], today, a.td, a.rq, load_bf(a.bf)); fit = rescore(m, a.cache)
    print(f"ready in {(time.time() - t0) / 60:.1f} minutes at {now():%H:%M:%S}", flush=True)
    if a.selftest:
        ok = selftest(m, rows); d = m.price(m.inputs(rows), late_share(rows)); d = d[d.book_first >= 1]
        print(f"{d.race.nunique()} races priced; {int((d.edge >= LOW).sum())} picks at 5%, {int((d.edge >= HIGH).sum())} at 10%"); return None if ok else sys.exit("the card alone does not match the full way")
    with tempfile.NamedTemporaryFile("wb", suffix=".pem", delete=False) as fh:
        fh.write(base64.b64decode(a.pub)); pk = Path(fh.name)
    if a.look:
        rs = [B.compact(r) for r in B.fetch_day(B._session(), today.isoformat(), ("Harness",), B.AU_STATES)]; card_test(m, rs, B._session()); o = look(m, rs); lines, _ = sealed.seal(json.dumps(o).encode(), pk); print("\n".join(lines))
        print(f"{today}: {len({(x['track'], x['race']) for x in o})} races priced, {len({(x['track'], x['race']) for x in o if x['done']})} run; {sum(x['edge'] >= HIGH for x in o)} at 10%, {sum(x['edge'] >= LOW for x in o)} at 5%"); return
    s = B._session(); hh, mm = map(int, a.until.split(":")); form, sig, picks, sheet, orders, checked, check_at, check = {}, {}, {}, {}, {}, None, 0, None; tested, polls, errs, shown, last, line, lines, body = None, 0, 0, None, 0, 0, [], None
    if a.sheet_only:
        rows = fill_today(pd.DataFrame([x for r in B.fetch_day(s, today.isoformat(), ("Harness",), B.AU_STATES) for x in runner_rows(B.compact(r))]).drop_duplicates(["bw_race", "number"], keep="last")) if not a.beta else None
        if a.beta:                                                    # the same card the morning run would use
            import bw_beta; got = pd.DataFrame([x for r in B.fetch_day(s, today.isoformat(), ("Harness",), B.AU_STATES) for x in runner_rows(B.compact(r))])
            rows, use = bw_beta.Cards(m.hist).fill(fill_today(got.drop_duplicates(["bw_race", "number"], keep="last")) if len(got) else got, today, is_open); print(f"{len(use)} of {rows.bw_race.nunique()} races on the beta feed's card; self-test {selftest(m, rows)}", flush=True)
        x = m.inputs(rows); steps = ladders(m, x)
        for k, o in sheet_orders(m, x).items():
            q = x[x.race == k].iloc[0]; orders[k] = {"ladder": steps[k], "track": q.TRACK, "state": str(q.state), "race": int(q.race_number), "start": str(q.start), "made": f"{now():%H:%M:%S}", "orders": o}
        check = sheet_check(today, orders, a.session) if a.session else None; n = sum(len(b["orders"]) for b in orders.values())
        lines, _ = sealed.seal(json.dumps({"day": str(today), "orders": list(orders.values()), "check": check}).encode(), pk); print("\n".join(lines)); print(f"sheet for {today}: {len(orders)} races, {n} orders flat, {sum(len(b['ladder']) for b in orders.values())} in ladders; BetMatic check: {check and check[0]}"); return
    take, final, opened = now().hour >= 7, False, {}; began = pd.Timestamp.now(tz="UTC").tz_localize(None) - pd.Timedelta(seconds=time.time() - t0) - pd.Timedelta(minutes=8)      # take: a run that starts this late follows another of today's
    live = None; sure = a.live and bool(a.session) and abs(fit - TEST25) <= .01; only = [t.strip().upper() for t in a.only.split(",") if t.strip()]; make = lambda unit, states, plan="flat": bw_send.Sender(today, unit, a.session, states, only=only, plan=plan, shift=4 if a.beta and only else 0, slack=.01 if take else 0.0)
    if a.beta:
        import bw_beta; beta, told = bw_beta.Cards(m.hist), None
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("stopped from outside"))                    # so the finally below still runs
    print(f"LIVE switch: {'watched every poll' if sure else f'not watched, nothing can be sent (no session, or the model is not the tested one: {fit:.4f})'}", flush=True)
    try:
        while not final and time.time() - t0 < a.hours * 3600:
            if (now().hour, now().minute) >= (hh, mm):
                final = True; break
            t = time.time()
            try:
                races = B.fetch_day(s, today.isoformat(), ("Harness",), B.AU_STATES); rows = pd.DataFrame([x for r in races for x in runner_rows(B.compact(r))])
            except Exception as e:                                # noqa: BLE001 (a bad poll must not end the morning; wait, so the real run keeps its share)
                errs += 1; print(f"{now():%H:%M:%S} poll failed: {type(e).__name__}", flush=True)
                if errs >= 30:
                    sys.exit("30 polls failed in a row")
                time.sleep(120); continue
            errs = 0; polls += 1
            if a.beta and not only:                               # the morning run itself: the beta card stands in for each race the usual feed does not have yet
                rows, use = beta.fill(fill_today(rows.drop_duplicates(["bw_race", "number"], keep="last")) if len(rows) else rows, today, is_open)
                if len(use) != told:
                    told = len(use); print(f"{now():%H:%M:%S} {told} races on the beta feed's card, {rows.bw_race.nunique() - told if len(rows) else 0} on the usual one", flush=True)
            elif a.beta:                                          # named tracks, beside a morning run that does not use the beta feed
                z = beta.day(today); mine = fill_today(rows[rows.bw_track.isin(only)].drop_duplicates(["bw_race", "number"], keep="last")) if len(rows) and rows.bw_track.isin(only).any() else pd.DataFrame()
                rows, over = bw_beta.card(mine, z[z.bw_track.isin(only)] if len(z) else z, beta.thin, is_open)
                for k in over & set(orders):
                    orders.pop(k)
                try:
                    r = live.release(over) if live else None; r and print(f"LIVE sheet: {r}", flush=True)
                except Exception as e:                            # noqa: BLE001 (asked again next time)
                    print(f"LIVE sheet: could not hand over ({type(e).__name__}), will try again", flush=True)
            if len(rows):
                rows = rows if a.beta else fill_today(rows.drop_duplicates(["bw_race", "number"], keep="last"))
                # a race that already has its result is over: its card can wait for the settle
                rows = rows[~rows.bw_has_results.astype(bool)]
                rows = rows[rows.bw_track.isin(only)] if only else rows
            if len(rows):
                new = {k: hash(tuple(map(str, g[SIG].to_numpy().ravel()))) for k, g in rows.groupby("bw_race")}; ch = [k for k in new if sig.get(k) != new[k]]
                if tested is None:
                    no = rows.horse_bw.isna(); print(f"{int(no.sum())} of {len(rows)} runners have no Betfair id yet, {int(m.known(rows).horse_bw[no].notna().sum())} of them known by name", flush=True)
                    tested = selftest(m, rows)
                if ch:
                    x = m.inputs(rows[rows.bw_race.isin(ch)])
                    for k in ch:
                        form[k], sig[k] = x[x.race == k], new[k]
                    # the sheet: races TAB has not opened yet, made again whenever their card changes
                    wait = ~rows.groupby("bw_race").tab_open.apply(is_open).astype(bool); x = x[x.race.isin([k for k in ch if wait[k] and k not in sheet])]
                    steps = ladders(m, x)
                    for k, o in sheet_orders(m, x).items():
                        q = x[x.race == k].iloc[0]; was = orders.get(k); b = {"ladder": steps[k], "track": q.TRACK, "state": str(q.state), "race": int(q.race_number), "start": str(q.start), "made": f"{now():%H:%M:%S}", "orders": o}
                        orders[k] = dict(b, first=was["first"], changes=was["changes"] + 1) if was else dict(b, first=o, changes=0)
                for k in orders:
                    if "open_by" not in orders[k] and k in new and is_open(rows.loc[rows.bw_race == k, "tab_open"]):
                        orders[k]["open_by"] = f"{now():%H:%M:%S}"                                  # TAB is up: the orders stand as they were
                utc = pd.Timestamp.now(tz="UTC").tz_localize(None); g0 = rows.drop_duplicates("bw_race").set_index("bw_race")
                for k in new:
                    if k not in opened and is_open(rows.loc[rows.bw_race == k, "tab_open"]):
                        opened[k] = utc
                        if take and k not in orders and k in form and len(form[k]):                          # it opened under the run before: what still waits there is cancelled, what fired is recorded
                            q = form[k].iloc[0]; orders[k] = {"ladder": [], "orders": [], "first": [], "changes": 0, "track": q.TRACK, "state": str(q.state), "race": int(q.race_number), "start": str(q.start), "made": f"{now():%H:%M:%S}", "open_by": f"{now():%H:%M:%S}", "before": True}
                live = switched(live, make) if sure and tested else live; live_step(live, orders, tested, take)
                todo = {k: b for k, b in orders.items() if "open_by" not in b and k in new and b["orders"]}; key = json.dumps({k: b["ladder"] for k, b in todo.items()}, sort_keys=True)
                if a.session and todo and (key != checked and time.time() - check_at > 300 or time.time() - check_at > 1800):
                    check, checked, check_at = [f"{now():%H:%M:%S}", *sheet_check(today, todo, a.session)], key, time.time()
                    print(f"{check[0]} sheet: {len(todo)} races, {sum(len(b['ladder']) for b in todo.values())} ladder orders (this is a check, none sent by it); BetMatic check: {check[1]}", flush=True)
                have = [form[k] for k in new if len(form.get(k, ()))]; cur = pd.concat(have) if have else pd.DataFrame()
                if len(cur):
                    px = rows.set_index(["bw_race", "number"])[["tab_open", "tab_last", "tab_open_hours"]]; i = pd.MultiIndex.from_arrays([cur.race, cur.number])
                    for c in px:
                        cur[c] = px[c].reindex(i).to_numpy()
                    cur["tab_seen"] = pd.to_numeric(rows.set_index(["bw_race", "number"]).tab_now, errors="coerce").reindex(i).fillna(cur.tab_last.set_axis(i)).to_numpy()
                    d = m.price(cur, late_share(rows)); d = d[d.book_first >= 1]; utc = pd.Timestamp.now(tz="UTC").tz_localize(None); d = d[d.start > utc + pd.Timedelta(minutes=2)]
                    num = lambda v, n: None if v != v else round(float(v), n)
                    if take:                                                   # races that opened before this run are in the record of the one before
                        d = d[~((d.start - pd.to_timedelta(d.tab_open_hours, unit="h")).groupby(d.race).transform("max") < began)]
                    for k, g in d.groupby("race"):
                        if k not in sheet:
                            r = g.iloc[0]; sheet[k] = {"track": r.TRACK, "state": str(r.state), "race": int(r.race_number), "start": str(r.start), "seen": f"{now():%H:%M:%S}", "book": num(r.book_first, 3),
                                "secs": num((utc - (g.start - pd.to_timedelta(g.tab_open_hours, unit="h")).max()).total_seconds(), 0),
                                "runners": [[int(q.number), q.horse_name, num(q.p_model, 4), num(q.p_s2, 4), num(q.tab_open, 2), num(q.tab_seen, 2)] for q in g.itertuples()]}
                    keys = set()
                    for r in d[d.edge >= LOW].itertuples():
                        k = f"{r.TRACK}|{int(r.race_number)}|{int(r.number)}"; keys.add(k); q = (r.edge + 1) / r.tab_open              # our chance as at TAB's open
                        if k not in picks:
                            picks[k] = {"track": r.TRACK, "race": int(r.race_number), "no": int(r.number), "horse": r.horse_name, "driver": r.driver, "start": str(r.start), "tab_first": r.tab_open, "edge": round(r.edge, 3),
                                        "fair": round(1 / q, 2), "found_at": f"{now():%H:%M:%S}", "secs": num((utc - (r.start - pd.Timedelta(hours=r.tab_open_hours))).total_seconds(), 0) if r.tab_open_hours == r.tab_open_hours else None,
                                        "tab_found": num(r.tab_seen, 2), "min": math.ceil(110 / q) / 100, "max": math.floor(MAX_DRIFT * r.tab_open * 100 - 1e-6) / 100, "_t": time.time()}
                    seen = {f"{r.TRACK}|{int(r.race_number)}|{int(r.number)}": r.tab_seen for r in cur.itertuples()}
                    for k, p in picks.items():
                        p["still"] = k in keys
                        for n, z in (("tab_1m", 60), ("tab_5m", 300)):
                            if n not in p and time.time() - p["_t"] >= z:
                                p[n] = num(seen.get(k, np.nan), 2)                                                                   # None: scratched since
                    state = (len(sheet), len(picks), sum("tab_1m" in p for p in picks.values()), sum("tab_5m" in p for p in picks.values()), tuple(p["still"] for p in picks.values()), tuple((b["changes"], "open_by" in b) for b in orders.values()), check and check[1], live and len(live.log), live and sum("end" in x for x in live.on.values()))
                    if state != shown and (time.time() - last > 60 or shown is None) or time.time() - last > 900:
                        body = {"day": str(today), "updated": f"{now():%H:%M:%S}", "self_test": tested, "polls": polls, "races": len(new), "picks": [{k: v for k, v in p.items() if k != "_t"} for p in picks.values()], "sheet": list(sheet.values()), "orders": list(orders.values()), "check": check, "live": live and live.record()}
                        lines, _ = sealed.seal(json.dumps(body, default=str).encode(), pk); shown, last = state, time.time()
                        if a.state:
                            Path(a.state).write_text("\n".join(lines) + "\n")
                            if a.publish and subprocess.run(a.publish, shell=True, capture_output=True, text=True).returncode:
                                print("state not published", flush=True)
                if ch or time.time() - line > 600:
                    print(f"{now():%H:%M:%S} poll {polls}: {len(new)} races, {len(sheet)} priced so far, {sum(p['edge'] >= HIGH for p in picks.values())} paper picks at 10%, {len(picks)} at 5%; {len(ch)} rebuilt; {time.time() - t:.1f}s", flush=True); line = time.time()
                if tested and (now().hour, now().minute) >= (10, 50) and day_done(new, orders, opened, {k: pd.Timestamp(form[k].start.iloc[0]) if len(form.get(k, ())) else utc for k in new}, utc):
                    final = True; print(f"{now():%H:%M:%S} every race today has opened or started", flush=True)
            time.sleep(max(1, a.every * (2 if (now().hour, now().minute) >= (10, 50) else 1) - (time.time() - t)))
    finally:
        if live:
            if not final:                                     # markets still to open keep their orders; the next run takes them over
                print(f"LIVE sheet: this run is ending, its orders stay on for the next one; {live.counts()}", flush=True)
            for i in range(3 if final else 0):                # the day is done: nothing may be left waiting
                try:
                    ok, bad = live.clear("the run is ending"); print(f"LIVE sheet: ended, {ok} still waiting cancelled, {bad} would not cancel; {live.counts()}", flush=True); break
                except Exception as e:                        # noqa: BLE001
                    print(f"LIVE sheet: could not clear at the end ({type(e).__name__})", flush=True); time.sleep(5)
            if body:
                body.update(updated=f"{now():%H:%M:%S}", live=live.record()); lines, _ = sealed.seal(json.dumps(body, default=str).encode(), pk)
                if a.state:
                    Path(a.state).write_text("\n".join(lines) + "\n"); a.publish and subprocess.run(a.publish, shell=True, capture_output=True, text=True)
    print("\n".join(lines)); print(f"done at {now():%H:%M:%S}: {polls} polls, {len(sheet)} races priced, {len(picks)} paper picks; seconds from TAB's first price to found: {[p['secs'] for p in picks.values()]}")


if __name__ == "__main__":
    main()
