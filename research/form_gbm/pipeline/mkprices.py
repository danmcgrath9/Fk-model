"""A live_bets prices file from scratchings.py output, on the FINAL field.
    python3.13 mkprices.py SCR_OUTPUT.md ENTRY_NUMBERS.txt OUT.txt "# header line" [--race-morning | --not-race-morning]

SCR_OUTPUT.md is the fk-experiment output of scripts/scratchings.py (its "## prices file" section is the body);
ENTRY_NUMBERS.txt is entry_numbers.py output (race|number|name|emergency|scratched).

Emergencies (14 Oct 2026, betmatic_orders.py "FINAL FIELD ONLY"): an emergency is priced as SCR, because pricing it in
spreads the race's probability over a horse that will not run. On race morning Form King scratches the emergencies
that did not gain a start, so an emergency still standing on race morning has gained one and is priced in. Race morning
is the meeting's own date in Melbourne (from the section's meeting id), unless a flag says otherwise. Every runner the
entry numbers scratch is SCR too, even when the prices section was fetched before the scratching.
Prints: "<file> priced N SCR M emergencies in: [...]"."""
import datetime as dt
import re
import sys
from zoneinfo import ZoneInfo

scr_fn, nums_fn, out, head = sys.argv[1:5]
flags = sys.argv[5:]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

txt = open(scr_fn).read()
m = re.search(r"## prices file: (\S+)\n(.*?)(?:\n\s*\n|\Z)", txt, re.S)
if not m:
    sys.exit(f"STOP: no '## prices file' section in {scr_fn}")
# Before any market is up Form King writes every runner as "# 1, Name, NOPRICE". Those lines were dropped as comments, so
# the prices file came out with no runners and nothing was scratched: Dunkeld 14 Nov was first priced with its 17
# emergencies still in (12 Nov 2026). A NOPRICE runner is a runner with no price yet: "1, Name, 0, 0".
nopr = re.compile(r"#\s*(\d+),\s*(.*?),\s*NOPRICE\s*$")
lines = [nopr.sub(lambda g: f"{g.group(1)}, {g.group(2)}, 0, 0", l) for l in m.group(2).split("\n")]
mid, body = m.group(1), [l for l in lines if l.strip() and l[0].isdigit()]
if not body:
    sys.exit(f"STOP: the '## prices file' section in {scr_fn} holds no runners")
md = re.search(r"(\d{8})$", mid)
today = dt.datetime.now(ZoneInfo("Australia/Melbourne")).strftime("%Y%m%d")
race_morning = ("--race-morning" in flags) or (md is not None and md.group(1) == today and "--not-race-morning" not in flags)

status = {}
for l in open(nums_fn):
    pa = l.strip().split("|")
    if len(pa) == 5 and pa[0].isdigit():
        status[(int(pa[0]), norm(pa[2]))] = (pa[3] == "True", pa[4] == "True")
if not status:
    sys.exit(f"STOP: {nums_fn} has no race|number|name|emergency|scratched lines")

res, n_in, n_scr, em_in, unknown = [head], 0, 0, [], []
for l in body:
    pa = [x.strip() for x in l.split(",")]
    rn, name = int(pa[0]), pa[1]
    em, sc = status.get((rn, norm(name)), (None, None))
    already = len(pa) > 2 and pa[2].upper().startswith("SCR")
    if em is None and not already:
        unknown.append(f"R{rn} {name}")
    fk_open = next((x for x in pa[2:] if x.startswith("fk_open")), None)
    if already or sc or (em and not race_morning):
        res.append(l if already else f"{rn}, {name}, SCR" + (f", {fk_open}" if fk_open else "")); n_scr += 1
    else:
        res.append(l); n_in += 1
        if em: em_in.append(f"R{rn} {name}")
# TAB's first price (founder, 2 Dec 2026: "Yes using tabs"; scripts/tab_first_from_betwatch.py writes it as "tab_open X"
# beside fk_open) is the first price, so it never changes: carry it over from the file being replaced, or every re-price
# would wipe it and the open book would quietly fall back to Form King's open.
import os
_tab = {}
if os.path.exists(out):
    for l in open(out):
        pa = [x.strip() for x in l.split("#")[0].split(",")]
        mm = re.search(r"tab_open\s+[\d.]+", ", ".join(pa[3:])) if len(pa) >= 3 and pa[0].isdigit() else None
        if mm:
            _tab[(int(pa[0]), norm(pa[1]))] = mm.group(0)
if _tab:
    for i, l in enumerate(res):
        pa = [x.strip() for x in l.split(",")]
        if len(pa) >= 3 and pa[0].isdigit() and not pa[2].upper().startswith("SCR") and "tab_open" not in l:
            k = (int(pa[0]), norm(pa[1]))
            if k in _tab:
                while len(pa) < 5:
                    pa.append("")
                pa[4] = (pa[4] + " " + _tab[k]).strip()
                res[i] = ", ".join(pa)
open(out, "w").write("\n".join(res) + "\n")
print(f"{out.split('/')[-1]} priced {n_in} SCR {n_scr} emergencies in: {em_in}"
      + ("" if race_morning else " (not race morning: every emergency SCR)"))
if unknown:
    print(f"WARNING: not in the entry numbers (check the spelling or re-pull the numbers): {unknown}")
