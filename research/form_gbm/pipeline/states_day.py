"""Price one race day's meetings in the other states, on paper, each on its own state's model.

    FK_SCRATCH=<scratch> python3.13 states_day.py 2026-12-23 [--pull] [--states QLD,NSW,SA,TAS,WA,NT]

--pull first runs `fk all states` (mode pull) for the date: that is the only step that costs Form King credits.
Then, one state at a time (fk state inputs force-pushes one branch): the state's pricing inputs from the database, the
state's model folder (built once per scratch folder), and for every meeting at FINAL_FIELDS a paper sheet, the price
files the Betfair paper tracker reads (track_rules_states.py) and a row in data/state_bets/meetings.csv.
A meeting already in meetings.csv is left alone unless --again is given. PAPER ONLY: nothing is sent to BetMatic.
SA uses the same rule as the other states, Morphettville included (founder, 22 Dec 2026: "Add morphetville"; the old
SA rule, rated $10 or under and never Morphettville, stopped paying on the SA-pool model).
"""
import csv, datetime as dt, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price_run  # noqa: E402

REPO = Path("/home/user/fk-model"); SB = REPO / "data/state_bets"; P = Path(__file__).resolve().parent
S = Path(os.environ["FK_SCRATCH"])
STATES = ["QLD", "NSW", "SA", "TAS", "WA", "NT"]
# Which models-branch folder prices each state (founder, 21 Dec 2026: switch a state to the model trained with borrowed
# races once it beats the current one on that state's own 2026 races). A state not listed uses challenger-<STATE>.
# 22 Dec 2026: SA, NT, TAS, WA and NSW moved to the tuned models (closer to BSP on 2026, BSP-expected profit no lower). QLD stays on
# QLD-pool: tuned is closer to BSP but its bets expect 2-3% less.
MODEL = {"TAS": "TAS-pool-tune", "SA": "SA-pool-tune", "NT": "NT-pool-tune", "QLD": "QLD-pool", "WA": "WA-pool-tune", "NSW": "NSW-pool-tune"}


METRO = {"randwick", "royalrandwick", "rosehill", "rosehillgardens", "canterbury", "canterburypark", "warwickfarm",
         "kensington", "eaglefarm", "doomben", "sunshinecoast", "goldcoast", "morphettville", "morphettvilleparks",
         "ascot", "belmont", "belmontpark", "hobart", "launceston", "darwin", "fanniebay"}

def run_workflow(wf, inputs, again=False):
    t0 = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=5)
    price_run.gh(f"/actions/workflows/{wf}/dispatches", {"ref": "main", "inputs": inputs})
    run = None
    while run is None:
        time.sleep(10)
        for x in price_run.gh(f"/actions/workflows/{wf}/runs?per_page=5")["workflow_runs"]:
            if dt.datetime.fromisoformat(x["created_at"].replace("Z", "+00:00")) >= t0: run = x["id"]
    while True:
        r = price_run.gh(f"/actions/runs/{run}")
        if r["status"] == "completed": break
        # 29 Dec 2026: two dispatches sat "queued" with no job for 10+ minutes while newer runs went straight through.
        # A run with no job after 4 minutes is dispatched once more and that run is followed instead.
        if r["status"] == "queued" and not again and dt.datetime.now(dt.timezone.utc) - t0 > dt.timedelta(minutes=4) \
                and not price_run.gh(f"/actions/runs/{run}/jobs").get("jobs"):
            price_run.log(f"{wf} run {run} never started; dispatching it again")
            return run_workflow(wf, inputs, again=True)
        time.sleep(15)
    price_run.log(f"{wf} {inputs} run {run}: {r['conclusion']}")
    return r["conclusion"]


def sh(cmd, **kw):
    kw.setdefault("shell", True)
    return subprocess.run(cmd, text=True, capture_output=True, **kw)


def main():
    a = sys.argv[1:]
    date = a[0]; dt.date.fromisoformat(date)
    states = a[a.index("--states") + 1].split(",") if "--states" in a else STATES
    day = dt.date.fromisoformat(date).strftime("%a %-d %b")
    now = dt.datetime.now(price_run.MEL).strftime("%Y-%m-%d %H:%M")
    if "--pull" in a and run_workflow("fk-allstates.yml", {"mode": "pull", "date": date}) != "success":
        price_run.log("the pull failed; pricing what the database already holds")
    mf = SB / "meetings.csv"
    have = {r["prefix"] for r in csv.DictReader(open(mf))} if mf.exists() else set()
    out = []
    for st in states:
        ind = S / "st" / f"{st}-{date}" / "in"
        # --inputs-ready (30 Dec 2026): a --fetch-only run has already put this state's files in place while another
        # meeting was being priced, so nothing is dispatched here.
        if "--inputs-ready" in a and (ind / "STATE").exists():
            price_run.log(f"{st} {date}: files fetched earlier")
        else:
            if run_workflow("fk-state-inputs.yml", {"state": st, "dates": date}) != "success":
                out.append(f"{st}: inputs run failed"); continue
            shutil.rmtree(ind, ignore_errors=True); ind.mkdir(parents=True)
            sh("git fetch -q origin +pricing-states:refs/remotes/origin/pricing-states", cwd=REPO)
            sh(f"git archive origin/pricing-states | tar -x -C {ind}", cwd=REPO)
        if "--fetch-only" in a:
            print(f"{st} {date}: fetched"); continue
        if (ind / "STATE").read_text().strip() != st:
            out.append(f"{st}: the inputs branch holds another state, skipped"); continue
        idx = list(csv.DictReader(open(ind / "index.tsv"), delimiter="\t")) if (ind / "index.tsv").exists() else []
        status = {}
        for f in ind.glob("meeting_status-*.md"):
            for m in re.finditer(r"^## \S+ .+? \(([\w-]+)\) (\{.*\})", f.read_text(), re.M):
                status[m.group(1)] = json.loads(m.group(2))
        if not idx: out.append(f"{st}: no meeting {day}"); continue
        src = MODEL.get(st, st); mf_ = S / f"model-{st}" / "metrics.json"
        if not mf_.exists() or json.load(open(mf_)).get("role") != f"challenger-{src}":
            shutil.rmtree(S / f"model-{st}", ignore_errors=True)
            r = sh(f"FK_SCRATCH={S} bash {P}/build_state_model.sh {st} {src}")
            price_run.log(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else f"{st} model build: {r.stderr[-300:]}")
        # 23 Dec 2026: fields landed at 11:48am, TAB opened three Randwick races at 12:27pm, and Randwick was fifth
        # in an alphabetical queue of eight NSW meetings (about 4 minutes each), so its orders were 13 minutes late.
        # Metropolitan meetings are priced first, then the rest by most races.
        idx.sort(key=lambda m: (0 if re.sub(r"[^a-z]", "", m["track"].lower()) in METRO else 1,
                                -int(m.get("races") or 0), m["track"]))
        for m in idx:
            mid, track, pre = m["meeting_id"], m["track"], m["prefix"]
            stt = status.get(mid, {})
            if stt.get("status") != "FINAL_FIELDS":
                out.append(f"{st} {track}: {stt.get('status', 'no status')}, not priced"); continue
            if pre in have and "--again" not in a:
                out.append(f"{st} {track}: already priced"); continue
            # 30 Dec 2026: Canterbury showed FINAL_FIELDS while races 1 to 5 still held the nominations (every number a multiple
            # of ten, horses entered twice). BetMatic refused all 33 orders. Such a meeting waits for the next check.
            nums = {}
            for l in (open(ind / mid / "entry_numbers.md") if (ind / mid / "entry_numbers.md").exists() else []):
                q = l.split("|")
                if len(q) > 2 and q[0].isdigit() and q[1].isdigit(): nums.setdefault(int(q[0]), []).append(int(q[1]))
            half = [r_ for r_, v in sorted(nums.items()) if len(v) > 1 and all(x % 10 == 0 for x in v)]
            if half: out.append(f"{st} {track}: races {half} still have nomination numbers, not priced yet"); continue
            pf = SB / f"{pre}-prices.txt"
            if pre in have and pf.exists() and "fk_open" in pf.read_text():
                # 21 Dec 2026: a re-price after the market opened replaced Canterbury's sheet of record (Claudel 1.73u
                # lost from the card). Once a meeting has an open, its sheet stays the record, --again or not.
                out.append(f"{st} {track}: market already open, the sheet of record stays"); continue
            head = f"# {track} ({st}) {day}, {stt.get('going', 'going n/a')}, final fields; {st}'s own model; PAPER ONLY"
            r = sh(f"FK_SCRATCH={S} IN_ST={ind} bash {P}/price_state.sh {st} {mid} {pre} \"{head}\"")
            sl = S / "states/data/live_bets"; sheet = sl / f"{pre}-betmatic-preopen.csv"
            if r.returncode or not sheet.exists():
                out.append(f"{st} {track}: pricing failed: {(r.stderr or r.stdout)[-300:]}"); continue
            rows = list(csv.DictReader(open(sheet)))
            for suf in ("-betmatic-preopen.csv", "-prices.txt", "-entry-numbers.txt", "-g1-v6.json", "-g1-first-starters.json"):
                shutil.copy(sl / f"{pre}{suf}", SB / f"{pre}{suf}")
            first = ""
            rt = ind / mid / "race_times.md"
            if rt.exists():
                mm = re.search(r"R1 .*raw=(\S+)", rt.read_text()); first = mm.group(1) if mm else ""
            new = not mf.exists()
            with open(mf, "a", newline="") as fh:
                if new: fh.write("prefix,state,priced,note\n")
                if pre not in have: csv.writer(fh).writerow([pre, st, now, f"final fields; first race {first}".strip()])
            have.add(pre)
            horses = len({(x["race"], x["horse"]) for x in rows})
            best = {}
            for x in rows:
                k = (x["race"], x["horse"]); best[k] = max(best.get(k, 0.0), float(x["total_if_all_fire"].rstrip("u")))
            units = sum(best.values())
            sent = ""
            if "--send" in a:
                # 23 Dec 2026 (founder: "Need this process to hurry up? We missed to much today"): the sheet goes to
                # BetMatic the moment it is priced, not after the whole state has finished and been read by hand.
                # Commit this meeting's files, push, dispatch the send; the run is not waited on. A label already
                # live is never re-sent, so a repeat cannot double.
                files = " ".join(str(SB / f"{pre}{suf}") for suf in ("-betmatic-preopen.csv", "-prices.txt",
                                 "-entry-numbers.txt", "-g1-v6.json", "-g1-first-starters.json"))
                sh(f"git add {files} {mf}", cwd=REPO)
                foot = os.environ.get("FK_COMMIT_FOOTER", "")   # the session's own trailer lines, if it sets them
                sh(["git", "commit", "-q", "-m", f"{st} {date}: {track} priced (final fields)"] + (["-m", foot] if foot else []),
                   cwd=REPO, shell=False)
                ok = False
                for i in range(4):
                    sh("git pull -q --rebase --autostash origin main", cwd=REPO)
                    if sh("git push -q origin HEAD:main", cwd=REPO).returncode == 0: ok = True; break
                    time.sleep(3 * (i + 1))
                if ok:
                    price_run.gh("/actions/workflows/fk-betmatic.yml/dispatches", {"ref": "main", "inputs": {
                        "action": "send", "file": f"data/state_bets/{pre}-betmatic-preopen.csv", "unit": "50",
                        "when": "open", "dry_run": "no"}})
                    sent = "; SENT to BetMatic " + dt.datetime.now().strftime("%H:%M")
                    price_run.log(f"{st} {track}: send dispatched")
                else:
                    sent = "; NOT SENT (push failed)"
            out.append(f"{st} {track}: {len(rows)} orders, {horses} horses, up to {units:.1f}u, first race {first}{sent}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
