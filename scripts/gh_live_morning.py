"""A live morning for the dogs, from this machine: each bet as TAB takes it, and the picture at the end (founder, 26 Dec
2026: "Send a bet here when we take it and then send a photo at the end"). READ ONLY: it starts the two read-only
workflows (gh-taken, gh-sheet-now) over and over and opens what they seal; it sends, changes and cancels nothing.

    CARD_PRIV=KEY.pem python3 scripts/gh_live_morning.py watch DIR --day 2026-12-27 --until 10:00 --sent 03:00
        writes DIR/events.txt, one line an event: TAKEN / MORE ON (a dog, its orders added up), SHEET (what TAB's first price
        should have fired), NOT TAKEN (fired on the sheet, no bet from TAB after 3 minutes), REFUSED (a reason not seen
        before today), OPEN (how many races are priced), PROBLEM, WATCH ENDED. Start it again and it carries on.
    CARD_PRIV=KEY.pem python3 scripts/gh_live_morning.py later DIR --day 2026-12-27 --days 3
        one look at the days AFTER --day, for meetings TAB opens days ahead (they are sent early, 26 Dec 2026): prints each
        dog taken since the last look (DIR/later_state.json), or that there is nothing new.
    CARD_PRIV=KEY.pem python3 scripts/gh_live_morning.py results DIR --day 2026-12-27
        the day's real bets with BetMatic's OWN result and profit (28 Dec 2026, founder: "they should be able to pull actual
        results from betmatic"): a table row a dog, the totals, refunds apart, and what TAB has not settled yet.
    python3 scripts/gh_live_morning.py picture DIR OUT.png --day 2026-12-27 [--unit 15]
        his card style: race-time order, units, the price we got big, TAB's price at the last look small. Needs the font:
        npm pack @fontsource/barlow-condensed@5.3.1, unpacked into DIR/font (DIR/font/package/files/...).

DIR stays outside the repository: it holds bets and prices. Paper dollars are never used here: --unit is that day's live unit.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
MEL = ZoneInfo("Australia/Melbourne")
REPO = "repos/danmcgrath9/Fk-model"


def key(v) -> str:
    """One name a track: our orders say "Sandown (SAP)" and "Meadows (MEP)" where the price feed says "Sandown Park" and
    "The Meadows" (28 Dec 2026: a Sandown bet TAB took came out with no name and would have been called missed)."""
    k = re.sub(r"[^a-z]", "", re.sub(r"\(.*?\)", "", str(v).lower()))
    return {"sandownpark": "sandown", "themeadows": "meadows"}.get(k, k)


def mel(t) -> datetime:
    return datetime.fromisoformat(str(t).replace("Z", "+00:00")).astimezone(MEL)


def clock(t: datetime) -> str:
    return t.strftime("%-I:%M%p").lower()


def load(p: Path, empty):
    return json.loads(p.read_text()) if p.exists() else empty


def raced(track, race) -> tuple:
    """(track's one name, race number) as our orders have them: the feed lists a meeting's races 13 and on as "Shepparton
    Extra" 1, 2, and our orders call them Shepparton 13, 14."""
    name, more = re.subn(r"\s+Extra$", "", str(track))
    return key(name), int(float(race)) + 12 * more


def card(feed: dict) -> dict:
    """{(track, race): (its name, its start, {number: dog})} from the prices the sheet check sealed."""
    return {raced(r["track"], r["race"]): (re.sub(r"\s+Extra$", "", r["track"]), mel(r["start"]), {int(d["n"]): d["dog"] for d in r["dogs"]})
            for r in feed.get("races", [])}


def by_dog(records: list) -> dict:
    """TAB's bets a dog: {"track|race|number": amt, pay, orders, at}."""
    out: dict = {}
    for r in records:
        if r["took"]:
            d = out.setdefault("{}|{}|{}".format(*raced(r["venue"], r["race"]), r["n"]), {"amt": 0.0, "pay": 0.0, "orders": 0, "at": r["at"]})
            d["amt"] += float(r["amount"]); d["pay"] += float(r["amount"]) * float(r["odds"]); d["orders"] += 1
            d["at"] = min(d["at"], r["at"])
    return out


def new_bets(records: list, seen: dict, races: dict, day: str = "") -> list:
    """The lines to say since the last look; seen is kept up to date. A bet taken before race day (`day`) says when: it was
    most likely told then."""
    out = []
    for k, d in sorted(by_dog(records).items(), key=lambda kv: kv[1]["at"]):
        old = seen["dogs"].get(k)
        if old and abs(old["amt"] - d["amt"]) < .01:
            continue
        v, race, n = k.split("|")
        t, start, dogs = races.get((v, int(race)), (v, None, {}))
        out.append(f'{"MORE ON" if old else "TAKEN"}: {t} R{race}, {n} {dogs.get(int(n), "(name not in the feed)")}, price ${d["pay"] / d["amt"]:.2f}, '
                   f'total ${d["amt"]:.0f} in {d["orders"]} orders' + (f", jumps {clock(start)}" if start else "")
                   + (f", TAKEN EARLIER, {d['at'][:16].replace('T', ' ')}" if day and d["at"][:10] < day else "") + (f', was ${old["amt"]:.0f}' if old else ""))
        seen["dogs"][k] = d
    for r in records:
        w = re.sub(r"\d+(\.\d+)?", "#", r["why"])
        if not r["took"] and w not in seen["why"]:
            seen["why"].append(w)
            out.append(f'REFUSED, a reason not seen before today: {r["why"]}')
    return out


def went(r: dict, sent: datetime) -> datetime:
    """When the row's race went to BetMatic: the first nightly send after its sheet was made. A race sent early keeps the
    sheet it was sent with (topaz_sheet.keep_sent), so its row says so; a race with no time takes the day's own send."""
    if not r.get("sheet_at"):
        return sent
    made = mel(r["sheet_at"])
    t = made.replace(hour=sent.hour, minute=sent.minute, second=0, microsecond=0)
    return min(t if t >= made else t + timedelta(days=1), sent)


def new_open(feed: dict, seen: dict, took: dict, unit: float, sent: datetime) -> list:
    """How far TAB's open has got, what the small sheet says should have fired, and what of it TAB has not taken. A race
    TAB priced before its send was never sent (betmatic/open_now.py), so its dogs are not looked for."""
    out, at = [], mel(feed["at"])
    n = sum(sum(bool(x.get("tab_open")) for x in r["dogs"] if not x["out"]) >= max(3, sum(not x["out"] and not x["res"] for x in r["dogs"]) - 1) for r in feed["races"])
    if n != seen["open"]:
        if n == len(feed["races"]) or seen["open"] == 0 or n // 10 != seen["open"] // 10:
            out.append(f'OPEN: TAB has {n} of {len(feed["races"])} races priced at {clock(at)}')
        seen["open"] = n
    for r in feed["small"]:
        k = "{}|{}|".format(*raced(r["venue"], r["race_no"])) + str(int(float(r["box"])))
        if k in seen["fired"]:
            continue
        ours = bool(r.get("placed")) and not (r.get("tab_open_at") and mel(r["tab_open_at"]) < went(r, sent))
        seen["fired"][k] = {"at": at.isoformat(), "dog": r["dog"], "open": r["tab_open"], "ours": ours}
        u = r["kelly"] / .0187
        out.append(f'SHEET: {r["venue"]} R{r["race_no"]} {r["dog"]} box {r["box"]} at ${r["tab_open"]}, {u:.2f}u, ${u * unit:.0f}' + ("" if ours else ", PRICED BEFORE THE SEND, never sent"))
    for k, f in seen["fired"].items():
        if f["ours"] and k not in took and k not in seen["told"] and at - datetime.fromisoformat(f["at"]) >= timedelta(minutes=3):
            seen["told"].append(k)
            out.append(f'NOT TAKEN after 3 minutes: {k} {f["dog"]} at ${f["open"]}')
    return out


def gh(*a, tries: int = 3) -> str:
    for i in range(tries):
        r = subprocess.run(["gh", "api", *a], capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout.strip()
        time.sleep(3)
    raise RuntimeError(f"gh api: {r.stderr.strip()[:120]}")


def run(wf: str, inputs: dict, allow: int) -> dict:
    """One run of a read-only workflow on main, and what it sealed."""
    last = f"{REPO}/actions/workflows/{wf}/runs?per_page=1"
    before = gh(last, "--jq", ".workflow_runs[0].id")
    gh("-X", "POST", f"{REPO}/actions/workflows/{wf}/dispatches", "-f", "ref=main", *(x for k, v in inputs.items() for x in ("-f", f"inputs[{k}]={v}")), tries=1)
    now = before
    for _ in range(20):
        time.sleep(2)
        now = gh(last, "--jq", ".workflow_runs[0].id")
        if now != before:
            break
    else:
        raise RuntimeError(f"{wf}: no run appeared")
    end = time.monotonic() + allow
    while time.monotonic() < end:
        st = gh(f"{REPO}/actions/runs/{now}", "--jq", '.status+" "+(.conclusion//"")')
        if st.startswith("completed"):
            break
        time.sleep(3)
    if st != "completed success":
        raise RuntimeError(f"{wf} run {now}: {st}")
    log = gh(f"{REPO}/actions/jobs/" + gh(f"{REPO}/actions/runs/{now}/jobs", "--jq", ".jobs[0].id") + "/logs")
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
    import gh_reader
    from greyhound import sealed
    return json.loads(sealed.unseal(gh_reader.log_lines(log), Path(os.environ["CARD_PRIV"])))


def watch(a) -> int:
    d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
    day = datetime.strptime(a.day, "%Y-%m-%d").replace(tzinfo=MEL)
    at = lambda t: day.replace(hour=int(t[:2]), minute=int(t[3:]))
    until, sent, lock = at(a.until), at(a.sent), threading.Lock()

    def say(lines):
        with lock, open(d / "events.txt", "a") as fh:
            fh.writelines(x + "\n" for x in lines)

    def loop(what, once):
        bad = 0
        while datetime.now(MEL) < until:
            try:
                say(once())
                bad = 0
                (d / f"beat_{what}.txt").write_text(datetime.now(MEL).isoformat())
            except Exception as e:
                bad += 1
                if bad % 3 == 0:
                    say([f"PROBLEM: {what} has failed {bad} times: {type(e).__name__} {str(e)[:120]}"])
                time.sleep(15)

    def taken():
        while not (d / "open.json").exists() and datetime.now(MEL) < until:      # it holds the dogs' names and the race times
            time.sleep(5)
        seen = load(d / "taken_state.json", {"dogs": {}, "why": []})
        got = run("gh-taken.yml", {"day": a.day, "known": sum(x["orders"] for x in seen["dogs"].values()), "minutes": 6}, 600)
        out = new_bets(got["records"], seen, card(load(d / "open.json", {})), a.day)
        (d / "taken.json").write_text(json.dumps(got)); (d / "taken_state.json").write_text(json.dumps(seen))
        return out

    def opened():
        feed = run("gh-sheet-now.yml", {"day": a.day}, 300)
        seen = load(d / "open_state.json", {"fired": {}, "open": 0, "told": []})
        out = new_open(feed, seen, load(d / "taken_state.json", {"dogs": {}})["dogs"], a.unit, sent)
        (d / "open.json").write_text(json.dumps(feed)); (d / "open_state.json").write_text(json.dumps(seen))
        time.sleep(15)
        return out

    ts = [threading.Thread(target=loop, args=x) for x in (("taken", taken), ("open", opened))]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    say([f"WATCH ENDED at {a.until}"])
    return 0


def later(a) -> int:
    d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
    state, said = load(d / "later_state.json", {}), 0
    for i in range(1, a.days + 1):
        day = (datetime.strptime(a.day, "%Y-%m-%d") + timedelta(days=i)).strftime("%Y-%m-%d")
        seen = state.setdefault(day, {"dogs": {}, "why": []})
        got = run("gh-taken.yml", {"day": day, "known": 0, "minutes": 0}, 300)["records"]
        fresh = [r for r in got if r["took"]] and by_dog(got) != seen["dogs"]
        for x in new_bets(got, seen, card(run("gh-sheet-now.yml", {"day": day}, 300)) if fresh else {}):
            print(f"{day}: {x}"); said += 1
        (d / "later_state.json").write_text(json.dumps(state))
    print(f"{said} new lines for the {a.days} days after {a.day}")
    return 0


def share_off(v) -> float:
    """BetMatic's deduction ("38%", 38, None) as a share of the winnings."""
    t = str(v if v is not None else "0").strip().rstrip("%")
    return min(max(float(t) / 100, 0), 1) if re.fullmatch(r"\d+(\.\d+)?", t) else 0.0


def settled(records: list, feed: dict) -> list:
    """Each dog TAB took with BetMatic's own result, in race order: {start, track, race, box, dog, amt, price, status,
    profit, ded}. Its orders are added up. status is "waiting" until every one of them is settled, and "check" if
    BetMatic gives them different results. BetMatic's profit on a winner is the full price, and the deduction it holds
    beside a bet has been 0% on every bet ever read, even with a dog scratched after the bet (Sat 26 Dec's three winners),
    so neither says whether TAB took one. Any it does hold comes off here (ded, None on any other result), and late names
    the dogs scratched after the bet, so a winner's payout can be checked on TAB."""
    races, box, gone, out = card(feed), {}, {}, []
    for r in feed["races"]:
        gone[raced(r["track"], r["race"])] = [(x["dog"], x["out"]) for x in r["dogs"] if x.get("out") and x.get("tab_open")]
        box.update({(*raced(r["track"], r["race"]), int(x["n"])): int(x["box"] or x["n"]) for x in r["dogs"]})
    for k, b in by_dog(records).items():
        v, race, n = k.split("|")
        mine = [r for r in records if r["took"] and (*raced(r["venue"], r["race"]), r["n"]) == (v, int(race), int(n))]
        t, start, dogs = races.get((v, int(race)), (v, None, {}))
        kinds = {str(r.get("status") or "") for r in mine}
        status = "waiting" if "" in kinds or any(r.get("profit") is None for r in mine) else kinds.pop() if len(kinds) == 1 else "check"
        net = lambda r: float(r["profit"]) * (1 - share_off(r.get("deduction")) if r["status"] == "Won" else 1)
        profit = None if status == "waiting" else round(sum(map(net, mine)), 2)
        full = b["pay"] - b["amt"]
        ded = round(1 - profit / full, 3) if status == "Won" and full > 0 else None
        out.append({"start": start.isoformat() if start else "", "track": t, "race": int(race), "box": box.get((v, int(race), int(n)), int(n)),
                    "dog": dogs.get(int(n), f"runner {n}"), "amt": b["amt"], "price": b["pay"] / b["amt"], "status": status, "profit": profit, "ded": ded,
                    "late": [dog for dog, at in gone.get((v, int(race)), []) if mel(at) > mel(b["at"])]})
    return sorted(out, key=lambda r: (r["start"], r["track"], r["race"], r["dog"]))


def result_lines(rs: list) -> list:
    """The table, a row a dog, then the totals. Refunds are not bets: they are listed apart."""
    money = lambda x: f"{'-' if x < 0 else '+'}${abs(x):.2f}"
    row = lambda r: (f'| {r["track"]} | R{r["race"]} | {r["box"]} | {r["dog"]} | ${r["amt"]:.0f} | ${r["price"]:.2f} | '
                     f'{f"{r["ded"]:.0%}" if r["ded"] else "none" if r["status"] == "Won" else "-"} | {r["status"]} | {"" if r["profit"] is None else money(r["profit"])} |')
    bets = [r for r in rs if r["status"] != "Refund"]; done = [r for r in bets if r["status"] != "waiting"]; back = [r for r in rs if r["status"] == "Refund"]
    out = ["| Meeting | Race | Box | Dog | Stake | Price | Deduction | Result | Profit |", "|---|---|---|---|---|---|---|---|---|", *map(row, bets)] if bets else ["no bets"]
    if bets:
        out.append(f'{len(bets)} bets, {len(done)} settled, {sum(r["status"] == "Won" for r in done)} won, ${sum(r["amt"] for r in done):.0f} staked on the settled, net {money(sum(r["profit"] for r in done))}')
    out += [f'REFUND: {r["track"]} R{r["race"]} {r["dog"]} ${r["amt"]:.0f}' for r in back]
    out += [f'NOT SETTLED YET: {r["track"]} R{r["race"]} {r["dog"]} ${r["amt"]:.0f}' for r in bets if r["status"] == "waiting"]
    out += [f'CHECK THE PAYOUT ON TAB: {r["track"]} R{r["race"]} {r["dog"]} won ${r["profit"]:.2f} at the full price, but {" and ".join(r["late"])} came out after the bet'
            for r in done if r["status"] == "Won" and r.get("late") and not r["ded"]]
    return out + [f'CHECK, BetMatic gives this dog two results: {r["track"]} R{r["race"]} {r["dog"]}' for r in bets if r["status"] == "check"]


def results(a) -> int:
    d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
    got = run("gh-taken.yml", {"day": a.day, "known": 0, "minutes": 0}, 900)["records"]
    rs = settled(got, run("gh-sheet-now.yml", {"day": a.day}, 300)) if any(r["took"] for r in got) else []
    (d / f"results_{a.day}.json").write_text(json.dumps(rs))
    print("\n".join(result_lines(rs)))
    return 0


CSS = """*{margin:0;padding:0;box-sizing:border-box;font-style:normal}body{width:1080px;background:#14233a;color:#fff;font-family:BC;padding:52px 72px}
h1{font-weight:800;font-size:92px;line-height:.95}.dt{display:flex;justify-content:space-between;color:#8f9ebb;font-weight:500;font-size:32px;letter-spacing:4px;margin-top:2px}
.bar{height:6px;background:#dfb04a;margin:10px 0 4px}.r{display:flex;align-items:center;height:88px;border-bottom:2px solid #2a3a56}.l{width:96px;text-align:center}.l b{display:block;background:#dfb04a;color:#14233a;border-radius:8px;font-weight:700;font-size:28px;line-height:36px}.l i{font-weight:500;font-size:20px;color:#9aa8c4;letter-spacing:1px;line-height:24px;display:block}
.d{flex:1;padding-left:22px;font-weight:700;font-size:42px;line-height:42px;white-space:nowrap}.d em{display:block;font-weight:500;font-size:22px;line-height:24px;color:#9aa8c4;letter-spacing:1.5px}
.p{text-align:right;width:190px}.p b{display:block;color:#dfb04a;font-weight:700;font-size:42px;line-height:42px}.p i{color:#9aa8c4;font-weight:500;font-size:22px;letter-spacing:1px;line-height:24px}
.s{width:150px;margin-left:22px;border-left:2px solid #2a3a56;text-align:right}.s b{display:block;font-weight:700;font-size:38px;line-height:42px}.s i{color:#9aa8c4;font-weight:500;font-size:22px;letter-spacing:1px;line-height:24px}.p .g{color:#6fd08c;font-weight:700}.f{margin-top:18px;color:#9aa8c4;font-weight:500;font-size:22px;letter-spacing:1px}"""
SHOT = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:400},deviceScaleFactor:2});await p.goto('file://'+process.argv[2]);await p.evaluate(()=>document.fonts.ready);console.log(await p.evaluate(()=>[document.documentElement.scrollWidth,[...document.querySelectorAll('.d')].filter(e=>e.scrollWidth>e.clientWidth).length]));await p.screenshot({path:process.argv[3],fullPage:true});await b.close()})()"""


def rows(records: list, feed: dict) -> list:
    """The bets TAB took, in race-time order: (start, track, race, dog, box, price, note, dollars, green)."""
    races, at, out = card(feed), mel(feed["at"]), []
    live = {raced(r["track"], r["race"]): {int(x["n"]): x for x in r["dogs"]} for r in feed["races"]}
    money = lambda p: "$" + (f"{p:.2f}" if round(p, 2) % 1 else f"{int(round(p))}")
    for k, b in by_dog(records).items():
        v, race, n = k.split("|")
        t, start, _ = races[(v, int(race))]
        x = live[(v, int(race))][int(n)]
        tab, price = (x.get("Tab") or [None])[0], b["pay"] / b["amt"]
        note = "scratched" if x["out"] else "jumped" if start <= at else f"now {money(tab)}" if tab else ""
        out.append((start, t, int(race), x["dog"], x["box"] or n, money(price), note, b["amt"], note.startswith("now") and tab >= price - 1e-9))
    return sorted(out, key=lambda r: (r[0], r[3]))


def picture(a) -> int:
    d = Path(a.dir); feed = load(d / "open.json", None); got = rows(load(d / "taken.json", None)["records"], feed)
    if not got:                                          # 26 Dec: "Why are you sending me a picture when we haven't bet anything?"
        print("TAB has taken nothing: no picture"); return 1
    f = d / "font/package/files"
    face = "".join("@font-face{font-family:BC;font-weight:%d;src:url(data:font/woff2;base64,%s)}" % (w, base64.b64encode((f / f"barlow-condensed-latin-{w}-normal.woff2").read_bytes()).decode()) for w in (500, 600, 700, 800))
    tot, day = sum(r[7] for r in got), datetime.strptime(a.day, "%Y-%m-%d")
    body = "".join(f"<div class=r><div class=l><b>R{q}</b><i>{clock(s).upper()}</i></div><div class=d>{dog.upper()}<em>{t.upper()}, BOX {int(b)}</em></div>"
                   f"<div class=p><b>{p}</b><i{' class=g' if g else ''}>{note}</i></div><div class=s><b>{x / a.unit:.2f}u</b><i>${x:.0f}</i></div></div>" for s, t, q, dog, b, p, note, x, g in got)
    foot = "Big price is the price we got." + (f" Now is TAB at {clock(mel(feed['at']))}. Green is still our price or better." if any(r[6].startswith("now") for r in got) else "")
    (d / "live.html").write_text(f"<!doctype html><meta charset=utf-8><style>{face}{CSS}</style><h1>LIVE BETS</h1><div class=dt><span>{day.strftime('%A %-d %b').upper()}</span>"
                                 f"<span style='letter-spacing:2px'>{len(got)} BET{'S' * (len(got) != 1)}, {tot / a.unit:.2f}u, ${tot:.0f}</span></div><div class=bar></div>{body}<div class=f>{foot}</div>")
    (d / "shot.js").write_text(SHOT)
    r = subprocess.run(["node", str(d / "shot.js"), str(d / "live.html"), a.out], capture_output=True, text=True)
    print(f"{len(got)} bets, {tot / a.unit:.2f}u, ${tot:.0f}; width and names cut off: {r.stdout.strip()} {r.stderr.strip()[:200]}")
    return r.returncode


def main() -> int:
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("watch"); w.add_argument("dir"); w.add_argument("--until", default="10:00"); w.add_argument("--sent", default="03:00")
    p = sub.add_parser("picture"); p.add_argument("dir"); p.add_argument("out")
    n = sub.add_parser("later"); n.add_argument("dir"); n.add_argument("--days", type=int, default=3)
    q = sub.add_parser("results"); q.add_argument("dir")
    for x in (w, p, n, q):
        x.add_argument("--day", required=True); x.add_argument("--unit", type=float, default=15.0)
    a = ap.parse_args()
    return {"watch": watch, "later": later, "picture": picture, "results": results}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
