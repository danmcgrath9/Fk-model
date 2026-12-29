"""The harness bet sheet as real Market Open orders on BetMatic (23 Dec 2026, founder: "That's fine, send them at $50 a bet live", for 24 Dec).

bw_paper.py makes the sheet and calls this only while live_switch.json on main says the day is live (read every poll, so no restart). Rules, all tested in test_bw_send.py:
- a horse has ONE label for the day (hn-DAY-venue-rR-nN-s1), and betmatic_send.py refuses a label BetMatic already holds uncancelled, so no horse
  can have two orders, whatever restarts or timeouts happen;
- when a race's card changes before TAB opens, the orders that changed are cancelled first; an order that will not cancel is left as it is and
  that horse is not sent again (it may already be bet);
- nothing is sent for a race TAB has begun to price, or for a state not on the list;
- an order still waiting 3 minutes after its race opened is cancelled, and so is everything still waiting when the morning run stops or restarts.
  bw_ahead.py (26 Dec 2026, founder: "Send all to betmatic when fields come out") sends days ahead and leaves its orders waiting; the morning run cancels
  those of its own day when it starts and sends the full card's sheet in their place.
THE LADDER (28 Dec 2026, Test 38, founder: "Yes build and send to betmatic"): with "stakes": "ladder" in the switch a horse has up to four orders, steps 1 to 4 (labels ending
-s1 to -s4), all with the same highest price, each carrying only the extra stake its lowest price has earned. The rules above then hold for each step, and: once any order of a
horse has fired or would not cancel, nothing more is sent for that horse; every horse's first order goes before any second one, biggest first, BATCH at a time.
Every BetMatic check (session, machine, schedule, number, name) is betmatic_send.py's own. The public log gets counts only."""
import csv, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "betmatic"))
import betmatic_send as S

COLS = ["date", "venue", "race", "number", "horse", "min_odds", "max_odds", "stake_units", "bet", "step"]
WAIT, RETRY, PER_RACE = 180, 240, 6.0      # seconds after the open; seconds before a refused order is tried again; more orders a race than this is a fault (the by-name sheet averages 3.4, Test 30)

LADDER_RACE, HORSES, STEPS, TOTAL, BATCH = 10.5, 3, 4, 1.8, 60      # the ladder: orders a race on average (Test 38: 7.7), horses a race, orders a horse, units a horse; orders sent in one go (about 1.9 s each)
MOST = 200                                 # dollars a bet: a switch asking for more is taken as a typing slip and changes nothing

TOO_MANY = "far more orders than races, nothing sent"


def wanted(text, day):
    """The live switch (live_switch.json on main), read every poll: (dollars a bet, states) if it is on for this day, or None. A switch that cannot be
    understood raises, and the caller leaves things as they are. day = the one day it is on, or "every" (only on the founder's own words)."""
    w = json.loads(text)
    if w["day"] not in (str(day), "every"):
        return None
    unit, states = w["unit"], sorted(x.strip() for x in w["states"].split(",") if x.strip())
    if isinstance(unit, bool) or not isinstance(unit, (int, float)) or not 1 <= unit <= MOST or not states or not set(states) <= {"VIC", "NSW", "QLD", "TAS", "SA", "WA"}:
        raise ValueError("the switch's stake or states make no sense")
    plan = w.get("stakes", "flat")
    if plan not in ("flat", "ladder"):
        raise ValueError("the switch's stakes are neither flat nor ladder")
    return (unit, states) if plan == "flat" else (unit, states, plan)


def read_switch():
    """The switch as it is on GitHub's main branch now, so the founder's yes reaches a run already going (26 Dec 2026: the first live day cost a 20 minute
    rebuild because the run only looked when it started)."""
    import requests
    r = requests.get(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/contents/research/harness/live_switch.json", params={"ref": "main"}, timeout=8,
                     headers={"Authorization": f"Bearer {os.environ['PUSH_TOKEN']}", "Accept": "application/vnd.github.raw+json"})
    r.raise_for_status(); return r.text


def run_send(fn, unit, session):
    p = subprocess.run([sys.executable, str(ROOT / "betmatic/betmatic_send.py"), "send", fn, "--unit", str(unit), "--session", session, "--bookie", "TAB", "--code", "Harness",
                        "--attempts", "20", "--quiet", "--send"], capture_output=True, text=True, timeout=420)
    return p.returncode, (p.stdout + "\n" + p.stderr).strip()


norm = S.name_norm("Harness")


def runner(comp, no):
    """The horse BetMatic has at this number in the race an order is on, or None if it does not say (or no longer runs that number)."""
    if not isinstance(comp, dict) or not comp.get("runners"):
        return None
    nums, names = str(comp["runners"]).split(","), str(comp.get("runner_names") or "").split("#&#")
    return dict(zip([x.strip() for x in nums], names)).get(str(no), "(not running)") if len(nums) == len(names) else None


class Sender:
    def __init__(self, day, unit, session, states, bm=S.BM, send=run_send, clock=time.time, slack=0.0, only=(), plan="flat", shift=0):
        self.shift = shift                                                 # 4 = the beta feed's orders (29 Dec 2026): labels -s5 to -s8, so they are never taken for the morning run's, and neither run touches the other's
        self.plan, self.done = plan, set()                                 # done: horses (track as in the label, race, number) that already had an order fire today
        self.only = {t: self.slug(day, t) for t in only}                    # tracks this one looks after; blank = all. It never sees, or cancels, another track's orders
        self.slack = slack                                                 # a lowest price that moves by less than this share leaves the order alone (bw_ahead.py)
        self.day, self.unit, self.session, self.states, self.bm, self.send, self.clock = str(day), unit, session, set(states), bm, send, clock
        self.on, self.log, self.tried, self.opened, self.problem = {}, [], {}, {}, ""; self.ready, self.asked = False, -1e9      # on: (race, number) -> its live order

    def note(self, what, **k):
        self.log.append({"at": time.strftime("%H:%M:%S", time.gmtime(self.clock())) + " UTC", "what": what, **k})

    def lab(self, b, n, step=1):
        return S.label({"date": self.day, "venue": b["track"], "race": b["race"], "number": n}, step + self.shift, "", "Harness")

    def sheet(self, b):
        """A race's orders under the plan in force: [number, horse, lowest, highest price, units, step]."""
        return [[*o[:4], 1, 1] for o in b["orders"]] if self.plan == "flat" else b["ladder"]

    def dollars(self, o):
        return S.whole_stake(o[4] * self.unit)

    def fault(self, live, want):
        """What is wrong with the sheet as a whole, or "": a sheet like that is not sent at all."""
        if len(live) >= 10 and len(want) > (PER_RACE if self.plan == "flat" else LADDER_RACE) * len(live):
            return TOO_MANY
        if self.plan == "ladder":
            for k, b in live.items():
                h = {}; [h.setdefault(o[0], []).append(o) for o in b["ladder"]]
                if len(h) > HORSES or any(len(v) > STEPS or len({o[5] for o in v}) < len(v) or len({o[3] for o in v}) > 1 or min(o[4] for o in v) <= 0 or sum(o[4] for o in v) > TOTAL for v in h.values()):
                    return "a ladder that breaks its own limits, nothing sent"
        return ""

    def find(self, bm, label):
        """BetMatic's own uncancelled order under this exact label, or None."""
        return next((n for n in S.results(bm.get("/notification/", label=label, page_size=100)) if isinstance(n, dict) and n.get("label") == label and not n.get("is_canceled")), None)

    @staticmethod
    def slug(day, track):
        return re.match(rf"hn-{day}-(.+)-r1-n1-s1$", S.label({"date": str(day), "venue": track, "race": 1, "number": 1}, 1, "", "Harness"))[1]

    def held(self, bm):
        """Every uncancelled order of this day on BetMatic, however long ago it was sent, found by the start of its label (26 Dec 2026: bw_ahead.py sends days
        ahead, and BetMatic's own list of waiting orders is only said to go back 24 hours)."""
        q, page, out = f"hn-{self.day}-", 1, {}
        while True:
            got = bm.get("/notification/", label=q, page=page, page_size=100)
            out.update({n["id"]: n for n in S.results(got) if isinstance(n, dict) and str(n.get("label") or "").startswith(q) and not n.get("is_canceled")})
            if not isinstance(got, dict) or page >= int(got.get("total_pages") or 1):
                return [n for n in out.values() if (not self.only or any(str(n["label"]).startswith(f"{q}{t}-r") for t in self.only.values())) and (not self.only or (int(str(n["label"])[-1]) > STEPS) == bool(self.shift))]
            page += 1

    def adopt(self, keys):
        """Take over what BetMatic already holds for the day. keys: (track as in the label, race) -> the sheet's race. A fired order is kept as ended, so its
        horse is never sent again."""
        for n in self.held(self.bm()):
            m = re.match(rf"hn-{self.day}-(.+)-r(\d+)-n(\d+)-s(\d)$", str(n["label"])); k = m and keys.get((m[1], int(m[2]))); t = n.get("tip") or {}
            if k and 1 <= int(m[4]) - self.shift <= STEPS:
                x = {"label": n["label"], "id": str(n["id"]), "track": m[1], "race": int(m[2]), "no": int(m[3]), "step": int(m[4]) - self.shift, "horse": runner(t.get("competition"), m[3]), "lo": float(t.get("odds") or 0), "hi": float(t.get("max_odds") or 0), "stake": float(n.get("stake") or 0)}
                if n.get("is_triggered") or n.get("triggered_at"):
                    x.update(end="fired", stuck=True)
                self.on[(k, x["no"], x["step"])] = x

    def cancel(self, bm, ids):
        return all(bm.post(f"/notification/{i}/cancel/")[0] == 200 for i in str(ids).split("&") if i)

    def clear(self, why):
        """Cancel every order of this day still waiting on BetMatic, known to this run or not. An order that has fired is not touched."""
        bm = self.bm(); ok = bad = 0
        for n in self.held(bm):
            if not (n.get("is_triggered") or n.get("triggered_at")):
                done = self.cancel(bm, n.get("id")); ok += done; bad += not done
            elif m := re.match(rf"hn-{self.day}-(.+)-r(\d+)-n(\d+)-s\d$", str(n["label"])):
                self.done.add((m[1], int(m[2]), int(m[3])))
        self.note(f"cleared, {why}", cancelled=ok, failed=bad); return ok, bad

    def turn(self, want):
        """The switch moved: want = (dollars a bet, states), or None for off. What is waiting at the old setting is cancelled first; the next sync sends the
        sheet at the new one. An order that will not cancel (it may be firing) is kept, so its horse is never sent again. True if anything changed."""
        unit, states, plan = (*want, "flat")[:3] if want else (0, [], self.plan)
        if (unit, set(states), plan) == (self.unit, self.states if self.unit else set(), self.plan):
            return False
        if self.unit and self.ready:
            bm = self.bm()
            for q, x in list(self.on.items()):
                if "end" not in x and self.cancel(bm, x["id"]):
                    self.on.pop(q)
        self.unit, self.states, self.plan = unit, set(states), plan; self.tried, self.asked = {}, self.clock()
        self.note(f"switched to ${unit} a bet, {plan}, {', '.join(sorted(states))}" if unit else "switched off", still_on=len(self.on)); return True

    def sync(self, orders):
        """Make BetMatic hold exactly the sheet for the races not yet open. orders: bw_paper's {race: {track, state, race, orders, open_by?}}."""
        if not self.unit:                                                  # off: anything that would not cancel is asked again until its race opens
            left = [q for q, x in self.on.items() if "end" not in x and "open_by" not in orders.get(q[0], {})]
            if left and self.clock() - self.asked > RETRY:
                bm = self.bm(); self.asked = self.clock(); [self.on.pop(q) for q in left if self.cancel(bm, self.on[q]["id"])]
            return None
        live = {k: b for k, b in orders.items() if b["state"] in self.states and "open_by" not in b and (not self.only or b["track"] in self.only)}
        want = {(k, o[0], o[5]): (b, o) for k, b in live.items() for o in self.sheet(b)}; bad = self.fault(live, want)
        if bad:
            if self.problem != bad:
                self.problem = bad; self.note(bad, orders=len(want), races=len(live)); print(f"LIVE sheet: {bad}", flush=True)
            return None
        self.problem = "" if self.problem.endswith("nothing sent") else self.problem
        same = lambda x, o: (x["horse"] is None or norm(x["horse"]) == norm(o[1])) and abs(x["stake"] - self.dollars(o)) <= 4 * self.slack * self.dollars(o) + 1e-9 and abs(x["lo"] - o[2]) <= self.slack * o[2] + 1e-9 and abs(x["hi"] - o[3]) <= self.slack * o[3] + 1e-9
        left = lambda: {q[:2] for q, x in self.on.items() if x.get("stuck") or "end" in x}; keep = left()                       # one order fired or stuck: the horse is left alone, whole
        gone = {(k, o[0]) for k, b in live.items() for o in self.sheet(b) if (self.slug(self.day, b["track"]), b["race"], o[0]) in self.done}
        drop = [q for q, x in self.on.items() if q[0] in live and q[:2] not in keep and not (q in want and same(x, want[q][1]))]
        add = [q for q in want if q[:2] not in keep | gone and (q not in self.on or q in drop) and self.clock() - self.tried.get((q, tuple(want[q][1])), -1e9) > RETRY]
        if not drop and not add:
            return None
        bm = self.bm(); c = 0
        for q in drop:
            if self.cancel(bm, self.on[q]["id"]):
                self.note("cancelled", **self.on.pop(q)); c += 1
            else:
                self.on[q]["stuck"] = True; self.note("would not cancel, left as it is", **self.on[q])
        keep = left(); add = sorted((q for q in add if q not in self.on and q[:2] not in keep), key=lambda q: (q[2] > 1, -want[q][1][4]))[:BATCH]; n = self.place(bm, [(q, *want[q]) for q in add]) if add else 0
        return {"cancelled": c, "sent": n, "refused": len(add) - n, "waiting": sum(q[0] in live for q in self.on)}

    def release(self, races):
        """These races are another run's from now on (the usual feed has their card): cancel what this one has waiting there. What has fired stays, and is said."""
        mine = [q for q, x in self.on.items() if q[0] in races and "end" not in x and not x.get("stuck")]
        if not mine:
            return None
        bm, c, bad = self.bm(), 0, 0
        for q in mine:
            if self.cancel(bm, self.on[q]["id"]):
                self.note("handed over, cancelled", **self.on.pop(q)); c += 1
            else:
                self.on[q]["stuck"] = True; bad += 1; self.note("handed over, but it would not cancel (it may be a bet)", **self.on[q])
        return {"handed over": c, "would not cancel": bad}

    def place(self, bm, rows):
        with tempfile.TemporaryDirectory() as f:
            fn = os.path.join(f, "live.csv"); led = fn.replace(".csv", "-ledger.csv")
            with open(fn, "w", newline="") as fh:
                w = csv.writer(fh); w.writerow(COLS); w.writerows([self.day, b["track"], b["race"], o[0], o[1], f"{o[2]:.2f}", f"{o[3]:.2f}", o[4], "WIN", o[5] + self.shift] for _, b, o in rows)
            for q, b, o in rows:
                self.tried[(q, tuple(o))] = self.clock()
            try:
                rc, out = self.send(fn, self.unit, self.session)
            except subprocess.TimeoutExpired:
                rc, out = 1, "BetMatic took too long"
            got = {r["label"]: r for r in csv.DictReader(open(led))} if os.path.exists(led) else {}
        self.problem = "" if rc == 0 else out.splitlines()[-1][:200]; n = 0
        if rc:
            self.note("send failed", why=self.problem)
        for q, b, o in rows:
            l = self.lab(b, o[0], o[5]); r = got.get(l, {}); i = r.get("notification_ids", "")
            if not i:                                                      # refused, or sent without us hearing back: BetMatic is asked
                try:
                    i = (self.find(bm, l) or {}).get("id", "")
                except Exception as e:                                     # noqa: BLE001 (not known: the label stops a second one)
                    self.note("could not ask BetMatic", label=l, why=type(e).__name__)
            x = {"label": l, "id": str(i or ""), "track": b["track"], "race": b["race"], "no": o[0], "step": o[5], "horse": o[1], "lo": o[2], "hi": o[3], "stake": self.dollars(o)}
            if i:
                self.on[q] = x; n += 1; self.note("sent", **x)
            else:
                self.note("not sent", why=r.get("message") or self.problem or "no answer", **x)
        return n

    def after_open(self, orders):
        """Once a race has been open 3 minutes: what TAB did with each order, and anything still waiting is cancelled."""
        due = [q for q, x in self.on.items() if "open_by" in orders.get(q[0], {}) and "end" not in x and self.clock() - self.opened.setdefault(q[0], self.clock()) >= WAIT]
        if not due:
            return 0
        bm = self.bm()
        for q in due:
            x = self.on[q]; n = self.find(bm, x["label"]) or {}
            if n and not (n.get("is_triggered") or n.get("triggered_at")):
                x["end"] = "still waiting after the open: " + ("cancelled" if self.cancel(bm, x["id"]) else "would not cancel")
            else:
                x["end"] = "fired" if n else "not found on BetMatic"
            x["bets"] = self.bets(bm, x["id"])
        return len(due)

    def bets(self, bm, ids):
        out = []
        for i in str(ids).split("&"):
            got = bm.get(f"/bet/notification/{i}/"); recs = got.get("bets", S.results(got)) if isinstance(got, dict) else got
            out += [{k: r.get(k) for k in ("amount", "current_odds", "submit_result", "submit_error", "status", "profit")} for r in (recs if isinstance(recs, list) else [recs]) if isinstance(r, dict)]
        return out

    def counts(self):
        took = [b for x in self.on.values() for b in x.get("bets", []) if b["submit_result"] == "Success"]
        return f"{len(self.on)} orders on BetMatic, {len(took)} bets taken by TAB, ${sum(float(b['amount'] or 0) for b in took):,.0f}"

    def record(self):
        return {"unit": self.unit, "plan": self.plan, "states": sorted(self.states), "problem": self.problem, "orders": list(self.on.values()), "log": self.log}


if __name__ == "__main__":
    # python bw_send.py clear YYYY-MM-DD: cancel that day's waiting harness orders. The workflow runs it after the morning run however that ended.
    if len(sys.argv) != 3 or sys.argv[1] != "clear" or len(sys.argv[2]) != 10:
        sys.exit("usage: bw_send.py clear YYYY-MM-DD")
    for i in range(5):
        try:
            ok, bad = Sender(sys.argv[2], 0, "", []).clear("after the run"); print(f"harness orders of {sys.argv[2]}: {ok} still waiting cancelled, {bad} would not cancel"); sys.exit(1 if bad else 0)
        except Exception as e:                                             # noqa: BLE001
            print(f"BetMatic did not answer ({type(e).__name__})"); time.sleep(10)
    sys.exit("COULD NOT CLEAR the waiting orders: cancel them in BetMatic by hand")
