"""Mercer Tipping tip card: one image a day, the bets by meeting, 1080x1350 (Instagram/X portrait).
python tipcard.py CARD.json OUT.png
CARD.json: {"day": "Friday", "date": "9 Oct", "meetings": [{"name": "Ballarat", "note": "Good 4",
            "bets": [{"race": 5, "time": "3:00PM", "horse": "Old Time Rock", "price": "$17", "units": "0.5u"}]}]}"""
import asyncio, base64, glob, html, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
f = lambda n: base64.b64encode(open(os.path.join(here, n), 'rb').read()).decode()
NAVY, INK, GOLD, PALE, LINE = "#13233a", "#ffffff", "#e0b04a", "#9fb0c8", "#2a3d5a"
CSS = f"""@font-face{{font-family:BC;font-weight:800;src:url(data:font/woff2;base64,{f('BarlowCondensed-800.woff2')}) format('woff2')}}
@font-face{{font-family:BC;font-weight:600;src:url(data:font/woff2;base64,{f('BarlowCondensed-600.woff2')}) format('woff2')}}
@font-face{{font-family:LB;font-weight:700;src:url(data:font/woff2;base64,{f('LibreBaskerville-700.woff2')}) format('woff2')}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;background:{NAVY};color:{INK};font-family:BC;display:flex;flex-direction:column;padding:64px 72px 52px}}
.top{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:6px solid {GOLD};padding-bottom:22px}}
.lock{{display:flex;align-items:center;gap:22px}}
.mark{{width:104px;height:104px;border-radius:50%;border:4px solid {GOLD};display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 0 7px {NAVY},inset 0 0 0 9px {GOLD}55}}
.mark span{{font:700 58px/1 LB;color:{INK};margin-top:4px}}
.brand{{font:800 54px/0.9 BC;letter-spacing:2px}} .brand span{{display:block;font:600 22px/1 BC;color:{GOLD};letter-spacing:11px;margin-top:10px}}
.when{{text-align:right;font:800 92px/0.85 BC;text-transform:uppercase}} .when span{{display:block;font:600 30px/1 BC;color:{PALE};letter-spacing:6px;margin-top:10px}}
.list{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:34px}}
.mtg h2{{display:flex;align-items:baseline;gap:18px;font:800 40px/1 BC;color:{GOLD};text-transform:uppercase;letter-spacing:5px;margin-bottom:6px}}
.mtg h2 small{{font:600 24px/1 BC;color:{PALE};letter-spacing:3px}}
.row{{display:grid;grid-template-columns:96px 1fr auto 150px;align-items:center;column-gap:22px;padding:14px 0;border-bottom:2px solid {LINE}}}
.r{{font:800 34px/1 BC;color:{NAVY};background:{GOLD};border-radius:8px;text-align:center;padding:8px 0}}
.t{{font:600 22px/1 BC;color:{PALE};text-align:center;letter-spacing:1px;margin-top:7px}}
.h{{font:800 {{hs}}px/1 BC;text-transform:uppercase;letter-spacing:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.p{{font:800 {{hs}}px/1 BC;color:{GOLD};text-align:right}}
.tk{{display:block;font:600 22px/1 BC;color:{PALE};letter-spacing:3px;margin-top:6px}}
.u{{font:600 30px/1 BC;color:{INK};text-align:right;letter-spacing:2px;border-left:2px solid {LINE};padding-left:18px}}
.rt{{display:block;font:600 22px/1 BC;color:{PALE};letter-spacing:1px;margin-top:6px}}
.foot{{display:flex;justify-content:space-between;font:600 24px/1.2 BC;color:{PALE};letter-spacing:2px;border-top:2px solid {LINE};padding-top:22px}}
"""
def card_height(d):
    """1350px up to 15 rows; a longer one-line card grows by a row's height per extra bet, so nothing falls off the
    bottom (23 Dec 2026: Thursday's 17-bet card lost its last two rows)."""
    n = sum(len(m["bets"]) for m in d["meetings"])
    return 1350 if n <= 15 else 1350 + (n - 15) * 78
def card(d):
    n = sum(len(m["bets"]) for m in d["meetings"]); hs = 58 if n <= 6 else 48 if n <= 9 else 40
    # a heading takes about a row: eight rated rows over five meetings ran off the card (23 Dec 2026), so headings past the third count as rows
    n += max(0, len(d["meetings"]) - 3)
    # nine or more rows (was ten; 2 Nov 2026, nine rated rows over three meetings ran off the card): tighter rows and badges, or the last rows and the footer fall off the 1350px card (17 Oct 2026)
    dense = (".row{padding:7px 0}.r{font-size:28px;padding:4px 0}.t{font-size:19px;margin-top:4px}.list{gap:22px}"
             ".u{font-size:27px}") if n >= 9 else ""
    # ten or more rows that also carry rated prices, over three meetings: the rated line and the third heading still
    # push the footer off the card (24 Oct 2026), so the rows and headings close up further
    if n >= 9 and any(x.get("rated") for m in d["meetings"] for x in m["bets"]):
        dense += ".row{padding:3px 0}.list{gap:12px}.mtg h2{margin-bottom:2px}.top{padding-bottom:16px}"
    # optional (18 Oct 2026, founder): "prices": false drops the price column; "brand": false drops the Mercer mark;
    # "foot": false drops the notes line at the bottom (21 Oct 2026, founder), and a card without the brand has no notes
    # line unless "foot": true (22 Oct 2026, founder: "get rid of the bottom notes when I ask for no Mercer or just a
    # card"); the Twitter footer is "Win bets." (22 Oct 2026, founder); a bet's optional "rated" prints our price
    # under the taken price (22 Oct 2026, founder: "put rated prices next to them"); "scr": true shows a scratched bet as SCR / REFUND
    # a double-figure stake ("10.43u WIN") wraps in the 150px units column (13 Nov 2026): widen it when one is on the card
    if any(len(x.get("units", "")) > 5 for m in d["meetings"] for x in m["bets"]):
        dense += ".row{grid-template-columns:96px 1fr auto 190px}"
    if card_height(d) != 1350:
        dense += f"body{{height:{card_height(d)}px}}"
    show_p, brand = d.get("prices", True), d.get("brand", True)
    if not show_p:
        dense += ".row{grid-template-columns:96px 1fr 150px}.u{border-left:0;padding-left:0}"
    if not brand:
        dense += ".top{justify-content:flex-start}.when{text-align:left}"
    rows = []
    for m in d["meetings"]:
        b = "".join(f"<div class='row'><div><div class='r'>R{x['race']}</div>" + (f"<div class='t'>{html.escape(x['time'])}</div>" if x.get('time') else "") + f"</div><div class='h'>{html.escape(x['horse'])}" + (f"<small class='tk'>{html.escape(x['track'])}</small>" if x.get('track') else "") + "</div>"
                    + (f"<div class='p'>{'SCR' if x.get('scr') else html.escape(x['price'])}" + (f"<small class='rt'>rated {html.escape(x['rated'])}</small>" if x.get('rated') and not x.get('scr') else "") + "</div>" if show_p else "") + f"<div class='u'>{('' if d.get('refund') is False else 'REFUND') if x.get('scr') else html.escape(x['units']) + ' WIN'}</div></div>" for x in m["bets"])   # "refund": false on the card leaves a scratched row as SCR alone (founder, 4 Nov 2026: "leave scratchings on, just the refund bit")
        # a meeting with no name is one running list in race-time order, each row carrying its own "track" (23 Dec 2026, founder: "1 picture all in a big line in order of race times")
        rows.append(f"<div class='mtg'>" + (f"<h2>{html.escape(m['name'])}<small>{html.escape(m.get('note',''))}</small></h2>" if m.get('name') else "") + f"{b}</div>")
    return (f"<html><head><style>{CSS.replace('{hs}', str(hs))}{dense}</style></head><body>"
            f"<div class='top'><div class='lock'>" + ("<div class='mark'><span>M</span></div><div class='brand'>MERCER<span>TIPPING</span></div>" if brand else "") + f"</div><div class='when'>{html.escape(d['day'])}<span>{html.escape(d['date'])}</span></div></div>"
            f"<div class='list'>{''.join(rows)}</div>"
            + ("" if d.get("foot", brand) is False else f"<div class='foot'><span>{html.escape(d.get('footer','Win bets.'))}</span><span>18+ · Gamble responsibly</span></div>")
            + "</body></html>")
async def main(src, out):
    from playwright.async_api import async_playwright
    exe = glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")[0]
    async with async_playwright() as p:
        d = json.load(open(src))
        b = await p.chromium.launch(executable_path=exe); pg = await b.new_page(viewport={"width": 1080, "height": card_height(d)})
        await pg.set_content(card(d)); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=out); await b.close()
if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2])); print("ok", sys.argv[2])
