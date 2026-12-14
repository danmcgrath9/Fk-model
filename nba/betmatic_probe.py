"""What does BetMatic / OddsMatic expose for the NBA? A READ-ONLY probe, step 1 of the line recorder.

BetMatic's API notes (betmatic/API_NOTES.md on main) only document racing. Rather than guess sports endpoints, this
reads the two documented lists and reports what is in them for basketball:
  GET /competition/namecodes/   the event schedule (racing rows carry code Galloping/Harness/Greyhounds)
  GET /bookie/names/            each bookmaker's "sports" and "markets_unavailable"
and, only if the schedule holds basketball rows that carry a competition and an event number, asks for their odds with
the documented POST /notification/odds/request/ and keeps every WebSocket message raw for a minute.

Safety: this client has GET plus ONE allowed POST path (the odds request). It cannot create, trigger or cancel a bet,
control a session or log out: any other path raises before a request is made. Nothing is bet. The login is read from
the BETMATIC_EMAIL / BETMATIC_PASSWORD environment secrets and the token is never printed or saved.

    python nba/betmatic_probe.py [--ask-odds] [--listen 60]
Writes nba/lines/betmatic/probe_<UTC time>.json (summary + examples) and, with --ask-odds, a .jsonl of raw messages.
"""
import argparse
import collections
import datetime as dt
import json
import os
import sys
import threading
import time
from pathlib import Path

import requests

API = "https://betmatic.app/api"
OUT = Path(__file__).resolve().parent / "lines" / "betmatic"
RACING = {"Galloping", "Harness", "Greyhounds"}
ALLOWED_POST = {"/account/login/", "/notification/odds/request/"}


class ReadOnly:
    def __init__(self):
        r = requests.post(f"{API}/account/login/", json={"email": os.environ["BETMATIC_EMAIL"],
                                                         "password": os.environ["BETMATIC_PASSWORD"],
                                                         "version": "API"}, timeout=30)
        # stateless JWT: a login per run does not disturb the bot; never call /account/logout/ (disconnects the bot)
        r.raise_for_status()
        self.token = r.json()["token"]
        self.h = {"Authorization": f"Token {self.token}", "Content-Type": "application/json"}

    def get(self, path, **params):
        r = requests.get(f"{API}{path}", headers=self.h, params=params, timeout=30)
        r.raise_for_status()
        return r.json()

    def get_all(self, path, **params):
        """Every page (BetMatic pages at 10-20 rows, 100 max; walk total_pages, count rows from "results")."""
        first = self.get(path, page=1, page_size=100, **params)
        if not isinstance(first, dict) or "results" not in first:
            return first if isinstance(first, list) else []
        rows = list(first["results"])
        for pg in range(2, int(first.get("total_pages") or 1) + 1):
            rows += list(self.get(path, page=pg, page_size=100, **params).get("results") or [])
        return rows

    def post(self, path, body):
        if path not in ALLOWED_POST:
            raise PermissionError(f"read-only probe: POST {path} is not allowed")
        r = requests.post(f"{API}{path}", headers=self.h, json=body, timeout=30)
        return r.status_code, r.text[:300]


def is_basketball(row: dict) -> bool:
    """Basketball by the row's own code / sport / competition name, as whole words. Runner names are left out:
    the first probe (14 Dec) matched "nba" inside five racing rows and sent three racing odds requests."""
    import re
    if row.get("code") in RACING:
        return False
    text = " ".join(str(row.get(k, "")) for k in ("code", "sports", "sport", "name")).lower()
    return bool(re.search(r"\b(basketball|nba)\b", text))


def summarise(sched: list, books: list) -> dict:
    codes = collections.Counter(str(c.get("code")) for c in sched if isinstance(c, dict))
    sports = collections.Counter(str(c.get("sports", c.get("sport"))) for c in sched if isinstance(c, dict))
    non_racing = [c for c in sched if isinstance(c, dict) and c.get("code") not in RACING]
    bball = [c for c in sched if isinstance(c, dict) and is_basketball(c)]
    return {
        "schedule_rows": len(sched),
        "codes": dict(codes),
        "sports_field": dict(sports),
        "keys_seen": sorted({k for c in sched if isinstance(c, dict) for k in c}),
        "non_racing_rows": len(non_racing),
        "non_racing_examples": non_racing[:5],
        "basketball_rows": len(bball),
        "basketball_examples": bball[:10],
        "bookmakers": [{k: b.get(k) for k in ("id", "title", "enabled", "maintain", "sports", "markets_unavailable")}
                       for b in books if isinstance(b, dict)],
    }


def ask_odds(bm: ReadOnly, rows: list, listen: int, log: Path) -> dict:
    """Odds requests for basketball rows that carry what the documented request needs; every reply kept raw."""
    import websocket
    asks = [r for r in rows if r.get("code") and r.get("name") and r.get("event_number") is not None][:3]
    if not asks:
        return {"asked": 0, "why": "no basketball row carries code, name and event_number"}
    got = collections.Counter()
    lock = threading.Lock()

    def on_message(ws, message):
        try:
            m = json.loads(message)
        except ValueError:
            m = {"category": "unparsed", "raw": message}
        m["_received"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        with lock, open(log, "a") as fh:
            fh.write(json.dumps(m) + "\n")
            got[str(m.get("category"))] += 1

    ws = websocket.WebSocketApp(f"wss://betmatic.app/ws/private?token={bm.token}", on_message=on_message)
    threading.Thread(target=lambda: ws.run_forever(reconnect=5), daemon=True).start()
    time.sleep(5)
    replies = []
    for r in asks:
        body = {"code": r["code"], "competition": r["name"], "event_number": r["event_number"]}
        code, text = bm.post("/notification/odds/request/", body)
        replies.append({"request": body, "status": code, "reply": text})
    time.sleep(listen)
    ws.close()
    return {"asked": len(asks), "replies": replies, "websocket_messages": dict(got), "log": log.name}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ask-odds", action="store_true")
    ap.add_argument("--listen", type=int, default=60)
    a = ap.parse_args(argv)
    bm = ReadOnly()
    sched = bm.get_all("/competition/namecodes/")
    books = bm.get_all("/bookie/names/")
    s = summarise(sched, books)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%MZ")
    OUT.mkdir(parents=True, exist_ok=True)
    if a.ask_odds and s["basketball_rows"]:
        bball = [c for c in sched if isinstance(c, dict) and is_basketball(c)]
        s["odds_request"] = ask_odds(bm, bball, a.listen, OUT / f"probe_{stamp}_ws.jsonl")
    (OUT / f"probe_{stamp}.json").write_text(json.dumps(s, indent=1, default=str))
    print(f"schedule rows {s['schedule_rows']}; codes {s['codes']}; basketball rows {s['basketball_rows']}")
    print("bookmakers with sports listed:")
    for b in s["bookmakers"]:
        print(f"  {b['title']}: sports={b['sports']} enabled={b['enabled']} maintain={b['maintain']}")
    if "odds_request" in s:
        print(f"odds request: {json.dumps(s['odds_request'])[:600]}")
    if not s["basketball_rows"]:
        print("NO basketball rows in the documented schedule: NBA odds must live behind an endpoint we have not been "
              "given; ask BetMatic for the sports API docs rather than guess one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
