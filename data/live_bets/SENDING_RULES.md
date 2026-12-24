# Sending rules

**Nothing is sent without the founder's "send" on the exact final text (founder, 27 Oct 2026: "Never do that again, always ask send").**

Applies to every email, message, reply, tweet and bet. An instruction to send something ("ask him the issue", "send it about the ones that didn't fire") is a request for a draft, not permission to send it. Show the final text, wait for "send", then send exactly that text.

Broken on 27 Oct: a follow-up to BetMatic support about the Warrnambool Market Open orders was sent without the founder seeing the wording first.

## Top 3 rated a race (24 Dec 2026)

Founder, 24 Dec 2026, 1:50pm: "Yes cancel and re send." Orders go to BetMatic for our three shortest-rated runners in each race only
(betmatic_orders.py, TOP_N = 3; FK_TOP_N=0 is the old every-runner sheet). Each of the three keeps its full orders, first orders ahead of
extras. Why: BetMatic prepares and the bot works a race's orders one at a time, so 15 to 20 orders a race reached the bot 10 to 11
seconds after the open; about 8 are there in about 6. Cost on paper: 13% of the 2026 profit at the same ROI; on the live record the top 3
made more than every bet together (docs/MARKET_OPENS.md). The 14 meetings not yet open on 24 Dec were cut the same afternoon; each full
sheet is kept beside the sheet of record as <prefix>-betmatic-preopen-everyhorse.csv. The open book counts the sheet of record, so from
these meetings on it counts the top 3 only.

From the bot's logs the same day, three things hold the single TAB session for about 95 seconds (60 retries a second apart), with every
order behind them waiting: a scratched runner's order, an order the account cannot fund, and a price over the order's ceiling. So: a
runner scratched before its market opens has its orders cancelled as soon as the scratching shows; the TAB balance must cover the
biggest order; and no order may have a ceiling a real open can pass (the under-$4 cap was removed on 23 Dec).
