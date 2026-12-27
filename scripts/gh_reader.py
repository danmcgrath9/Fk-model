"""Read the greyhound runs' sealed results on the reader's side (25 Dec 2026).

    python scripts/gh_reader.py newkey DIR                  a new key pair: DIR/card_priv.pem, and the public half over
                                                            greyhound/keys/card_pub.pem (commit that one only)
    python scripts/gh_reader.py unseal LOG OUT.json         a run's log, unsealed with $CARD_PRIV
    python scripts/gh_reader.py day MORNING.json YYYY-MM-DD the day's bets and each model's total
    python scripts/gh_reader.py bets MORNING.json OUT.json  the tracker page's bets file, from the morning ledger
    python scripts/gh_reader.py cards TRACK.json PREV.json OUT.json
                                                            the tracker page's card file: PREV plus the newer days

These lived in a cloud container's scratch folder with the private key, and went with it on 24 Nov and again on 24 Dec.
The key is never committed, so a lost one is replaced (newkey, merge, run the settles again: the ledgers are in the
Actions cache, nothing is lost with it). The unsealed files hold TAB prices and stay out of the repository; `day`
prints bets, so run it only where its output is private.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from greyhound import sealed  # noqa: E402

UNIT_SHARE = 0.0187                                         # research/greyhound/topaz_best.UNIT_SHARE
NAMES = {"open model": "Open model", "Band sheet": "Band sheet (live)", "corrected blend": "Corrected blend"}
BESIDE = {"Small sheet"}                                    # the band sheet's own bets in fewer orders (Test 135): on the
                                                            # tracker page, which adds the models up, they would count twice


def units(b: dict) -> float:
    k = b.get("kelly")
    return 1.0 if k is None else float(k) / UNIT_SHARE


def newkey(folder: Path, pub: Path = sealed.PUBKEY) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    priv = folder / "card_priv.pem"
    if priv.exists():
        raise SystemExit(f"{priv} is already there: not replaced")
    subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072", "-out", str(priv)],
                   check=True, capture_output=True)
    priv.chmod(0o600)
    subprocess.run(["openssl", "pkey", "-in", str(priv), "-pubout", "-out", str(pub)], check=True, capture_output=True)
    return priv


def log_lines(text: str) -> list[str]:
    """The SEALED lines of an Actions log (each line starts with GitHub's timestamp)."""
    return re.findall(r"(?:^|\s)(SEALED \d+ [0-9a-f]{8} [A-Za-z0-9+/=]+)\s*$", text, re.M)


def payloads(lines: list[str]) -> list[list[str]]:
    """The sealed parts of a log that holds several (a price run of several days seals each day's card), in order."""
    out: list[list[str]] = []
    for ln in lines:
        if ln.split()[1] == "000" or not out:
            out.append([])
        out[-1].append(ln)
    return out


def result(b: dict) -> str:
    return "waiting" if not b.get("settled") else "refund" if b.get("refund") else "won" if b.get("won") else "lost"


def tracker_rows(ledger: list) -> list[dict]:
    """Every placed bet as the tracker page shows it, in the ledger's order."""
    out = []
    for b in ledger:
        if b.get("placed") and b.get("model") not in BESIDE:
            name = NAMES[b.get("model", "corrected blend")]
            u, res = units(b), result(b)
            paid = None if res == "refund" else b.get("paid")
            bsp = b.get("bsp")
            out.append({"model": name, "day": b["day"], "venue": b["venue"], "race": str(b["race_no"]),
                        "box": str(b.get("box")), "dog": b["dog"].title(),
                        "our_price": round(float(b["fair"]), 2) if b.get("fair") else None,
                        "tab_price": b.get("tab_at_detect"), "deduction_c": None if res == "waiting" else round(100 * float(b.get("ded") or 0)),
                        "paid": None if paid is None else round(float(paid), 2), "tab_final": b.get("tab_final"),
                        "bsp": None if not bsp else round(float(bsp), 2), "units": round(u, 2), "result": res,
                        "units_won": None if res == "waiting" else round(float(b["profit"]) * u, 2),
                        "paid_over_bsp": round(float(paid) / float(bsp), 2) if bsp and paid else None})
    return out


WAYS = {"card": "Card as sent", "corr11": "Corrected blend 1.1x", "corr12": "Corrected blend 1.2x"}


def card_rows(ledger: list, kept: list) -> list[dict]:
    """The page's card ledger with the days after its last one added, from a gh topaz track run. The days already there
    stay as they were first scored. Holds GRV's price, as the page's file always has: never print or commit it."""
    last = max(r["day"] for r in kept)
    key = lambda r: (r["day"], r["venue"], r["race_no"], r["dog_name"])
    still = {key(r) for r in ledger if r["variant"] == "card_still"}
    out = []
    for way, name in WAYS.items():
        out += [r for r in kept if r["way"] == name]
        for r in ledger:
            if r["variant"] != way or r["day"] <= last:
                continue
            st = r["status"].split(":")[0]
            st = {"unsettled": "waiting", "void": "void (not in TAB's market)"}.get(st, st)
            out.append({"way": name, "day": r["day"], "venue": r["venue"], "race": str(r["race_no"]),
                        "box": str(int(float(r["box"]))), "dog": r["dog_name"].title(), "grv_price": r["grv_price"],
                        "our_price": round(1 / r["p_blend"], 2), "tab_first": r["tab_first"],
                        "deduction_c": round(100 * (r["ded"] or 0)), "paid": round(r["paid"], 2) if r["paid"] else None,
                        "best_first": r["best_first"], "still_1_3x": "yes" if key(r) in still and way == "card" else "no",
                        "units": r["units"], "result": st, "units_won": None if st == "waiting" else round(r["units_won"], 2),
                        "bsp": r["bsp"]})
    return out


def day_lines(ledger: list, day: str) -> list[str]:
    out = []
    for m in sorted({b.get("model", "corrected blend") for b in ledger if b["day"] == day}):
        rows = [b for b in ledger if b["day"] == day and b.get("model", "corrected blend") == m]
        out.append(f"== {m}")
        for b in sorted(rows, key=lambda b: str(b.get("start"))):
            got = "" if not b.get("placed") else f"{float(b.get('profit') or 0) * units(b):+.2f}u" if b.get("settled") else ""
            out.append(f"{b['venue']} R{b['race_no']} box {b.get('box')} {b['dog']} open {b.get('tab_open')} "
                       f"{units(b):.2f}u {'' if b.get('placed') else 'MISSED '}{result(b)} {got} "
                       f"paid {b.get('paid')} final {b.get('tab_final')}"
                       + (f" given {b['tab_given']}{' (under)' if b.get('given_under') else ''}" if b.get("tab_given") else ""))
        st = [b for b in rows if b.get("placed") and b.get("settled") and not b.get("refund")]
        out.append(f"{m}: {len(st)} settled, {sum(bool(b['won']) for b in st)} won, {sum(units(b) for b in st):.2f}u staked, "
                   f"{sum(float(b['profit']) * units(b) for b in st):+.2f}u")
        g = [b for b in st if b.get("given_share") is not None]   # the price TAB gave, not the one it showed (Test 139)
        if g:
            out.append(f"{m} at the price TAB gave: {len(g)} known, {sum(units(b) * b['given_share'] for b in g):.2f}u staked, "
                       f"{sum(float(b['given_profit']) * units(b) * b['given_share'] for b in g):+.2f}u, "
                       f"{sum(bool(b['given_under']) for b in g)} under the minimum")
    return out


def main(a: list[str]) -> None:
    if a[:1] == ["newkey"]:
        print(newkey(Path(a[1])))
    elif a[:1] == ["unseal"]:
        lines = log_lines(Path(a[1]).read_text(errors="replace"))
        bad = sealed.check_lines(lines)
        if not lines or bad:
            raise SystemExit(f"{len(lines)} sealed lines, {len(bad)} damaged")
        for i, part in enumerate(payloads(lines)):          # the first is OUT.json, the next OUT-2.json, ...
            f = Path(a[2]) if i == 0 else Path(a[2]).with_name(f"{Path(a[2]).stem}-{i + 1}.json")
            f.write_bytes(sealed.unseal(part, Path(os.environ["CARD_PRIV"])))
            print(f"{len(part)} lines, unsealed: {f.name}")
    elif a[:1] == ["day"]:
        print("\n".join(day_lines(json.loads(Path(a[1]).read_text())["ledger"], a[2])))
    elif a[:1] == ["bets"]:
        rows = tracker_rows(json.loads(Path(a[1]).read_text())["ledger"])
        Path(a[2]).write_text(json.dumps(rows))
        print(f"{len(rows)} bets")
    elif a[:1] == ["cards"]:
        rows = card_rows(json.loads(Path(a[1]).read_text())["ledger"], json.loads(Path(a[2]).read_text()))
        Path(a[3]).write_text(json.dumps(rows))
        print(f"{len(rows)} card bets")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
