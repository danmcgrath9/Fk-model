"""The harness bet sheet sent DAYS AHEAD (26 Dec 2026, founder: "Send all to betmatic when fields come out as long as the send is quick from betmatic to fab").

    python research/harness/bw_ahead.py BETFAIR_DIR BETWATCH_DIR --td tas-data --rq rq-cache --pub PUBKEY_B64 --session ID --hours 5.3 --state FILE --publish CMD [--dry]
    python research/harness/bw_ahead.py --clear          cancel every waiting harness order from tomorrow on (no model needed); then stop

One model, built as bw_paper.py builds it and held to the same checks. Then, every few minutes, each day from TOMORROW on: the fields BetMatic's schedule holds
(and Betwatch's full card where it has one), our price for each horse, and the same sheet as race morning's: a horse, the lowest and highest TAB price that
clear a 10% edge. bw_send.py makes BetMatic hold exactly that sheet for races TAB has not opened.

- BetMatic's schedule gives only track, race, start, number and name. The rest is filled in by bw_thin.thin(); Test 35 says whether that is good enough.
- Nothing is sent unless live_switch.json says the race's own day is live, the model re-scores 2026 as tested, and that day's self-test passes.
- Orders are LEFT WAITING when this stops: the next run takes them over, and on race day the morning run cancels them and sends the full card's sheet.
- Switch off: that day's waiting orders are cancelled at the next look. --clear does it at once.
- TODAY's races are never touched here: they belong to the morning run. The public log gets counts only."""
import argparse, base64, json, os, re, subprocess, sys, tempfile, time
from datetime import date, datetime, timedelta
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bw_send
from bw_send import S, Sender
from bw_beta import Cards, named, repeats

DAYS, SLACK, LAST = 6, .03, (23, 50)      # days ahead looked at; a lowest price that moves by less than this leaves its order alone; the last look of a day
norm = S.name_norm("Harness")


def places(hist):
    """BetMatic's track name, as letters -> (Betwatch's name, state), from the tracks raced on in the last two years."""
    h = hist[hist.bw_start >= hist.bw_start.max() - pd.Timedelta(days=730)].sort_values("bw_start", kind="stable"); h = h[h.bw_track.astype(bool) & h.bw_state.notna()]
    return {S.vnorm(t): (t, str(s)) for t, s in h.drop_duplicates("bw_track", keep="last")[["bw_track", "bw_state"]].itertuples(index=False)}


def names(hist):
    """A name as BetMatic writes it, compared the way betmatic_send.py compares them -> Betwatch's own spelling, which is what the history is kept under."""
    return {norm(n): n for n in hist.horse_name.dropna().unique()}


def schedule_rows(entries, day, where, known):
    """BetMatic's Australian harness fields for one day as runner rows. Returns (rows, meetings whose track is not known). A race whose numbers and names do not
    line up is left out: a number must never be sent with another horse's price."""
    out, strange = [], set()
    for c in entries:
        if not isinstance(c, dict) or c.get("code") != "Harness" or c.get("country") != "AU" or str(c.get("startTime", ""))[:10] != str(day):
            continue
        v = S.vnorm(c.get("name", "")); w = where.get(v) or where.get(S.VENUE_ALIASES.get(v, ""))
        if not w:
            strange.add(str(c.get("name"))); continue
        no = [x.strip() for x in str(c.get("runners", "")).split(",")]; nm = [x.strip().upper() for x in str(c.get("runner_names", "")).split("#&#")]
        if len(no) != len(nm) or not all(x.isdigit() for x in no) or not all(nm) or len(set(no)) != len(no):
            continue
        r = int(c["event_number"])
        out += [{"bw_race": f"{w[0]}|{r}", "horse_name": known.get(norm(n), n), "bw_date": str(day), "bw_start": pd.Timestamp(c["startTime"]).tz_convert("UTC"), "bw_track": w[0], "race_number": r,
                 "bw_state": w[1], "number": int(k), "scratched": False} for k, n in zip(no, nm)]
    return pd.DataFrame(out), strange


def cards(sched, bw, thin_ok, fill, is_open, beta=None):
    """One day's card: BetMatic's fields, with Betwatch's own card in their place where it has one with drivers on it. fill = bw_thin.thin with the history.
    Returns (rows, the races TAB has opened)."""
    bw = bw.assign(bw_race=bw.bw_track.astype(str) + "|" + bw.race_number.astype(int).astype(str)) if len(bw) else bw; opened, full = set(), set()
    for k, g in (bw.groupby("bw_race") if len(bw) else ()):
        if is_open(g.tab_open):
            opened.add(k)
        elif g.driver[~g.scratched].notna().mean() >= .5:
            full.add(k)
    parts = [bw[bw.bw_race.isin(full)]] if full else []
    if beta is not None and len(beta[0]):                       # Test 39: Betwatch's beta feed, for races the usual one has no drivers for
        use = named(beta[0]) - full - opened; use -= repeats(beta[0][beta[0].bw_race.isin(use)], bw, beta[2]) if use else set(); full |= use; parts += [beta[1](beta[0][beta[0].bw_race.isin(use)])] if use else []
    if thin_ok and len(sched):
        t = sched[~sched.bw_race.isin(full | opened)]; parts += [fill(t)] if len(t) else []
    return (pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()), opened


class Day:
    """One race day ahead: its sheet, and the orders BetMatic holds for it."""
    def __init__(self, day):
        self.day, self.sig, self.tested, self.orders, self.live, self.said = day, None, None, {}, None, None

    def sheet(self, m, rows, opened, selftest, make, steps):
        """The day's orders, made again whenever its card changes. A race TAB has opened stands as it was."""
        for k in opened:
            t, r = k.rsplit("|", 1); self.orders.setdefault(k, {"track": t, "state": "", "race": int(r), "orders": []}).setdefault("open_by", time.strftime("%H:%M:%S"))
        sig = hash(tuple(map(str, rows[["bw_race", "number", "horse_name", "scratched", "driver", "trainer", "barrier", "class", "bw_distance"]].to_numpy().ravel()))) if len(rows) else 0
        if sig == self.sig:
            return False
        m.today = self.day
        if len(rows) and not self.tested:
            self.tested = selftest(m, rows)
        now = {}
        if len(rows):
            x = m.inputs(rows); L = steps(m, x)
            for k, o in make(m, x).items():
                q = x[x.race == k].iloc[0]; now[k] = {"track": q.TRACK, "state": str(q.state), "race": int(q.race_number), "start": str(q.start), "orders": o, "ladder": L[k]}
        self.orders = {**{k: b for k, b in self.orders.items() if "open_by" in b}, **{k: b for k, b in now.items() if k not in opened}}; self.sig = sig; return True

    def send(self, want, make):
        """BetMatic made to hold the sheet: want = (dollars, states) from the switch for this day, or None for off."""
        if self.live is None:
            z = make(self.day, *(want or (0, []))); keys = {}
            if not want:
                r = z.clear("the switch is off"); return {"cancelled": r[0], "would not cancel": r[1]} if any(r) else None
            for k, b in self.orders.items():
                keys[(re.match(rf"hn-{self.day}-(.+)-r\d+-n1-s1$", z.lab(b, 1))[1], b["race"])] = k
            z.adopt(keys); z.ready = True; self.live = z                                        # only once BetMatic has said what it already holds
            for q, x in list(z.on.items()):                                                     # a state taken off the switch while nothing was running
                if "end" not in x and self.orders[q[0]]["state"] not in z.states | {""} and z.cancel(z.bm(), x["id"]):
                    z.on.pop(q)
        if self.live.turn(want) and not want:
            self.live.clear("the switch is off"); self.live = None; return {"switched": "off"}
        r = self.live.sync(self.orders); self.live.after_open(self.orders); return r

    def record(self):
        return {"day": str(self.day), "self_test": self.tested, "orders": list(self.orders.values()), "live": self.live.record() if self.live else None}


def clear_ahead(today):
    bad = 0
    for i in range(1, DAYS + 1):
        d = today + timedelta(days=i); r = None
        for go in range(8):                                        # BetMatic can take over 30s to answer (29 Dec 2026: it stopped a clear half way); what is left is asked again
            try:
                r = Sender(d, 0, "", []).clear("asked"); break
            except Exception as e:                                 # noqa: BLE001
                print(f"harness orders of {d}: {type(e).__name__}, asking again", flush=True); time.sleep(10)
        if r is None:
            bad += 1; print(f"harness orders of {d}: COULD NOT CLEAR", flush=True); continue
        bad += r[1]; print(f"harness orders of {d}: {r[0]} still waiting cancelled, {r[1]} would not cancel", flush=True)
    return bad


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("bf", nargs="?"); ap.add_argument("cache", nargs="?"); ap.add_argument("--td"); ap.add_argument("--rq"); ap.add_argument("--pub"); ap.add_argument("--session", default="")
    ap.add_argument("--hours", type=float, default=5.3); ap.add_argument("--every", type=float, default=180); ap.add_argument("--state", default=""); ap.add_argument("--publish", default=""); ap.add_argument("--dry", action="store_true"); ap.add_argument("--clear", action="store_true"); ap.add_argument("--beta", action="store_true", help="cards from Betwatch's beta feed where the usual one has none (Test 39)")
    a = ap.parse_args(); t0 = time.time(); from zoneinfo import ZoneInfo
    now = lambda: datetime.now(ZoneInfo("Australia/Sydney"))
    if a.clear:
        sys.exit(1 if clear_ahead(now().date()) else 0)
    from greyhound import betwatch as B, sealed
    from bw_paper import Paper, rescore, selftest, sheet_orders, ladders, sheet_check, is_open, same_day_blind, TEST25, load_bf
    from bw_data import load_betwatch, runner_rows
    from bw_live import fetch_recent
    from bw_fast import fill_today
    from bw_thin import thin, THIN_OK
    today = now().date(); bw = load_betwatch(a.cache).drop_duplicates(["bw_race", "number"], keep="last"); at = lambda d: pd.to_datetime(d.bw_date).dt.date
    if pd.Timestamp(bw.bw_date.max()).date() < today - timedelta(days=1):
        bw = pd.concat([bw, fetch_recent(bw, today - timedelta(days=1))], ignore_index=True).drop_duplicates(["bw_race", "number"], keep="last")
    m = Paper(bw[at(bw) < today], today, a.td, a.rq, load_bf(a.bf)); fit = rescore(m, a.cache); sure = abs(fit - TEST25) <= .01 and bool(a.session)
    print(f"ready in {(time.time() - t0) / 60:.1f} minutes at {now():%H:%M:%S}; " + ("dry run: nothing is sent" if a.dry else "sends while the switch is on" if sure else f"nothing can be sent (no session, or the model is not the tested one: {fit:.4f})"), flush=True)
    with tempfile.NamedTemporaryFile("wb", suffix=".pem", delete=False) as fh:
        fh.write(base64.b64decode(a.pub)); pk = Path(fh.name)
    where, known, s = places(m.hist), names(m.hist), B._session(); D, errs, lines, looks = {}, 0, [], 0; make = lambda d, unit, states, plan="flat": Sender(d, unit, a.session, states, slack=SLACK, plan=plan)
    more = Cards(m.hist, every=max(a.every, 300)) if a.beta else None
    while time.time() - t0 < a.hours * 3600 and (now().hour, now().minute) < LAST and now().date() == today:
        t = time.time(); looks += 1; moved = False
        try:
            sched = S.BM().get_all("/competition/namecodes/"); assert sched, "BetMatic's schedule came back empty"; text = None if a.dry else bw_send.read_switch(); errs = 0
        except Exception as e:                                    # noqa: BLE001 (nothing is known, so nothing is changed)
            errs += 1; print(f"{now():%H:%M:%S} could not look: {type(e).__name__}", flush=True)
            if errs >= 20:
                sys.exit("20 looks failed in a row; the orders already on BetMatic stand")
            time.sleep(60); continue
        for i in range(1, DAYS + 1):
            day = today + timedelta(days=i); w = D.setdefault(day, Day(day))
            try:
                f, strange = schedule_rows(sched, day, where, known); got = [x for r in B.fetch_day(s, day.isoformat(), ("Harness",), B.AU_STATES) for x in runner_rows(B.compact(r))]
                full = same_day_blind(fill_today(pd.DataFrame(got).drop_duplicates(["bw_race", "number"], keep="last"))) if got else pd.DataFrame()
                rows, opened = cards(f, full, THIN_OK or a.dry and not a.beta, lambda q: thin(q.reindex(columns=m.hist.columns), m.hist), is_open, (more.day(day), more.thin, more.seen) if more else None); ch = w.sheet(m, rows, opened, selftest, sheet_orders, ladders)
                n = sum(len(b.get("ladder", ())) for b in w.orders.values() if "open_by" not in b); r = None
                if a.dry and ch and n:
                    r = {"BetMatic check": sheet_check(day, {k: b for k, b in w.orders.items() if "open_by" not in b}, a.session)[0]}
                elif sure and not a.dry and (w.tested or not n):
                    r = w.send(bw_send.wanted(text, day), make)
                if ch and (len(rows) or opened) or r:
                    moved = True; ran = rows.horse_name.isin(set(known.values())).mean() if len(rows) else 0
                    print(f"{now():%H:%M:%S} {day:%a %d %b}: BetMatic has {f.bw_race.nunique() if len(f) else 0} races, Betwatch {full.bw_race.nunique() if len(full) else 0}, TAB has opened {len(opened)}; {ran:.0%} of horses known; "
                          f"{n} orders on the sheet; {r or 'nothing to change'}" + (f"; tracks not known: {sorted(strange)}" if strange else "") + (f"; {w.live.problem}" if w.live and w.live.problem else ""), flush=True)
            except Exception as e:                                # noqa: BLE001 (one day's fault never stops the others, and never sends)
                if w.said != str(e)[:80]:
                    w.said = str(e)[:80]; print(f"{now():%H:%M:%S} {day:%a %d %b}: {type(e).__name__}, will try again", flush=True)
        if moved:
            lines, _ = sealed.seal(json.dumps({"made": f"{now():%F %H:%M:%S}", "dry": a.dry, "days": [w.record() for w in D.values() if w.orders]}, default=str).encode(), pk)
            if a.state:
                Path(a.state).write_text("\n".join(lines) + "\n")
                if a.publish and subprocess.run(a.publish, shell=True, capture_output=True, text=True).returncode:
                    print("state not published", flush=True)
        if a.dry:
            break
        time.sleep(max(5, a.every - (time.time() - t)))
    print("\n".join(lines)); print(f"done at {now():%H:%M:%S}: {looks} looks; the orders waiting on BetMatic are left there", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2])); main()
