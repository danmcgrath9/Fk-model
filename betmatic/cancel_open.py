"""Cancel the band-sheet orders still waiting on BetMatic for races TAB has ALREADY opened (18 Dec 2026, founder:
"work out what fixed odds are already put. Cancel just those orders"). A Market Open order made after its market
opened missed TAB's first price; cancelling it keeps it from placing at a later price on a dog the founder may have
backed by hand. An order that already fired is not waiting, so it is not touched.

Open races come from Betwatch (a race counts once TAB has priced its whole field, the morning watch's rule). Orders
are matched by label (gh-DAY-venue-rRACE-nBOX-sSTEP[-TAG]) from GET /notification/scheduled/. Counts only in the
output: venue and race, never a dog (Actions logs on this repository are public)."""

import os
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "research", "greyhound"))
import betmatic_send as S     # noqa: E402
import topaz_morning as M      # noqa: E402


def main() -> int:
    day = os.environ.get("DAY", "").strip() or datetime.now(M.MEL).strftime("%Y-%m-%d")
    # "none" names the untagged first send: a blank workflow input falls back to its default ("b"), which on 18 Dec
    # 2026 turned a dry run meant for the dead-session set into one that matched the live Bendigo orders
    tag = os.environ.get("TAG", "").strip()
    if tag.lower() == "none":
        tag = ""
    elif not tag:
        sys.exit("TAG is blank: name the send (b) or the untagged first send (none)")
    send = os.environ.get("DRY", "yes").strip() != "yes"
    races = [M.B.compact(r) for r in M.B.fetch_day(M.B._session(), day)]
    full = M.full_fields(races)
    facts = M.T.open_field(races)
    opened = set()
    if len(facts) and full:
        f = facts[facts.bw_race.isin(full)][["venue", "race_no"]].drop_duplicates()
        opened = {(S.vnorm(v), str(int(float(n)))) for v, n in zip(f.venue, f.race_no)}
    print(f"{day}: TAB has opened {len(opened)} races: " + ", ".join(
        f"{v} R{n}" for v, n in sorted(opened, key=lambda x: (x[0], int(x[1])))))
    bm = S.BM()
    got = bm.get_all("/notification/scheduled/")
    pat = re.compile(rf"^gh-{re.escape(day)}-([a-z]+)-r(\d+)-n\d+-s\d+" + (rf"-{re.escape(tag)}$" if tag else "$"))
    hit = []
    for n in got:
        # a fired order is not waiting: never touch it (it may be mid-placement)
        if not isinstance(n, dict) or n.get("is_canceled") or n.get("is_triggered") or n.get("triggered_at"):
            continue
        m = pat.match(str(n.get("label") or ""))
        # SCOPE=all (18 Dec 2026, founder: "Cancel the old orders on the dead session"): every waiting order of this
        # day and tag, open race or not
        if m and (os.environ.get("SCOPE", "").strip() == "all" or (S.vnorm(m.group(1)), m.group(2)) in opened):
            hit.append((m.group(1), m.group(2), n.get("id")))
    by = {}
    for v, r, _ in hit:
        by[(v, r)] = by.get((v, r), 0) + 1
    print(f"{len(got)} orders waiting on BetMatic; {len(hit)} are this sheet's"
          + (f" (tag {tag})" if tag else " (untagged)") + (" waiting, all races: " if os.environ.get("SCOPE", "").strip() == "all" else " in races TAB has opened: ")
          + (", ".join(f"{v} R{r} {c}" for (v, r), c in sorted(by.items(), key=lambda x: (x[0][0], int(x[0][1])))) or "none"))
    # what became of this day's orders in the opened races (18 Dec 2026: none were waiting a minute after a send made
    # them, so say whether they fired, placed or were dropped): counts by venue and state, newest notifications first
    if os.environ.get("AUDIT", "").strip() == "yes":
        allp = bm.get_all("/notification/")
        mine = [n for n in allp if isinstance(n, dict) and pat.match(str(n.get("label") or ""))]
        st = {}
        for n in mine:
            m = pat.match(str(n.get("label")))
            v, r = m.group(1), m.group(2)
            key = (v, "open" if (S.vnorm(v), r) in opened else "not open",
                   "cancelled" if n.get("is_canceled") else "fired" if (n.get("is_triggered") or n.get("triggered_at")) else "waiting")
            st[key] = st.get(key, 0) + 1
        print(f"{len(allp)} notifications listed; this sheet's: " + "; ".join(f"{v} ({o}) {k}: {c}" for (v, o, k), c in sorted(st.items())))
        fired = [n for n in mine if (n.get("is_triggered") or n.get("triggered_at")) and not n.get("is_canceled")]
        took = 0.0; placed = 0
        for n in fired:
            got = bm.get(f"/bet/notification/{n.get('id')}/")
            recs = got.get("bets", S.results(got)) if isinstance(got, dict) else got
            recs = [x for x in (recs if isinstance(recs, list) else [recs]) if isinstance(x, dict)]
            amt = sum(float(x.get("amount") or 0) for x in recs if not x.get("submit_error"))
            placed += amt > 0; took += amt
        print(f"fired: {len(fired)}; placed at TAB: {placed}, ${took:,.2f} in all")
    if not send:
        print("DRY RUN: nothing cancelled")
        return 0
    ok = bad = 0
    for _, _, i in hit:
        code, _resp = bm.post(f"/notification/{i}/cancel/")
        ok += code == 200
        bad += code != 200
    print(f"cancelled {ok}, failed {bad}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
