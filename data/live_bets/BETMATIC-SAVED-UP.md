# Saved up for BetMatic support

Founder, 28 Dec 2026: "Let's start saving things rather than just firing off things to Thomas". So every problem goes here as it happens,
with the bot's own times. Nothing is emailed until he asks for it; then one email covers the lot, drafted for him to read first.
No account, session or contact names in this file (the repo is public).

## Timings at each open (seconds, Melbourne time)

| Race day | Race | Horse | TAB open | To fire | To reach bot | Waiting for a price | Placing | TAB decides | Total from open | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| Wed 30 Dec | Bendigo R5 | Courvet | 3:52:18pm Mon 28 | 7 | 6 | 19 | 2 | 6 | 40 | rejected; $4.40 was $3.90 at the first price seen, then $3.50 |
| Wed 30 Dec | Ipswich R1 | Arctic Bright | 4:08:24pm Mon 28 | 3 | 5 | 12 | 2 | 11 | 33 | $153 on at $5.50; opened $7.00 |
| Wed 30 Dec | Ipswich R5 | Facundo | fired 4:15:47pm Mon 28 | - | 6 | 4 | 2 | 7 | 19 from the fire | rejected by TAB at a steady $11 |

Before these, timed from BetMatic firing: Corowa R1 56 seconds, Bowraville R4 64 seconds (both Tue 29 Dec races, placed Mon 28 Dec, bot version before 1.2.74).

## To raise

1. The bot waits 12 to 19 seconds for a price after the order reaches it. TAB already has prices up, but the bot looks about once a second and
   its log says "scrapeRacingOdds returned no runners" each time. This is the biggest single delay.
2. Orders on a horse scratched before the open are retried about 60 times, one a second, and hold up everything behind them (Naracoorte, 28 Dec).
   Worked around by cancelling those orders before each open.
3. The remote Update button does not work on a Mac yet. Support said on 28 Dec they would check whether it can be added.
