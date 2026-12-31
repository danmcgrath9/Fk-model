# When TAB opens each meeting's market, every state (23 Nov 2026)

From Betwatch's record of TAB's first price on every runner, 3,193 meetings, 1 Jul 2025 to 16 Nov 2026 (scratchpad
nat.npz, the national pull behind night/r9). Melbourne time. A meeting's open is its earliest race's first TAB price,
as Betwatch first saw it (TAB's true open can be a little earlier). "9 in 10 after" is the time only one meeting in
ten opened before: the latest a sheet can be written and still be safe for nearly every meeting of that kind.
Acceptance (final fields) times are not in this data: fk-fields-watch.yml records them for the week of 23-30 Nov.

| State | Race day | Kind | Meetings | Opens (median) | 9 in 10 open after |
|---|---|---|---|---|---|
| VIC | Mon | country | 60 | Sat 9:36am | Sat 8:39am |
| VIC | Tue | country | 73 | Sat 9:58am | Sat 9:11am |
| VIC | Wed | metro | 44 | Mon 2:36pm | Mon 11:58am |
| VIC | Wed | country | 29 | Mon 2:43pm | Mon 12:53pm |
| VIC | Thu | country | 76 | Tue 3:38pm | Tue 2:21pm |
| VIC | Fri | country | 112 | Wed 3:49pm | Wed 2:49pm |
| VIC | Sat | metro | 64 | Wed 12:32pm | Wed 11:50am |
| VIC | Sat | country | 95 | Fri 3:35pm | Fri 6:10am |
| VIC | Sun | metro | 5 | Thu 12:49pm | Thu 12:30pm |
| VIC | Sun | country | 121 | Fri 10:52am | Thu 2:10pm |
| NSW | Mon | metro | 6 | Fri 11:21am | Thu 2:25pm |
| NSW | Mon | country | 122 | Sat 10:23am | Sat 9:15am |
| NSW | Tue | country | 120 | Sat 10:21am | Sat 9:27am |
| NSW | Wed | metro | 61 | Mon 3:17pm | Mon 1:10pm |
| NSW | Wed | country | 21 | Mon 3:40pm | Mon 12:44pm |
| NSW | Thu | country | 113 | Tue 3:40pm | Tue 12:43pm |
| NSW | Fri | metro | 13 | Wed 3:16pm | Wed 2:58pm |
| NSW | Fri | country | 120 | Wed 4:11pm | Wed 2:23pm |
| NSW | Sat | metro | 64 | Wed 12:23pm | Wed 11:43am |
| NSW | Sat | country | 186 | Fri 9:34am | Fri 6:23am |
| NSW | Sun | country | 142 | Fri 11:00am | Thu 1:00pm |
| QLD | Mon | country | 29 | Sun 12:01pm | Sun 6:35am |
| QLD | Tue | country | 56 | Mon 12:21pm | Mon 6:37am |
| QLD | Wed | metro | 51 | Tue 7:49am | Tue 6:31am |
| QLD | Wed | country | 24 | Tue 7:30am | Tue 6:38am |
| QLD | Thu | country | 72 | Wed 11:44am | Wed 6:40am |
| QLD | Fri | country | 102 | Thu 10:35am | Wed 4:46pm |
| QLD | Sat | metro | 63 | Wed 12:21pm | Wed 11:29am |
| QLD | Sat | country | 209 | Fri 10:11am | Thu 1:15pm |
| QLD | Sun | country | 73 | Sat 9:12am | Sat 6:28am |
| SA | Wed | country | 65 | Tue 3:12pm | Tue 6:44am |
| SA | Fri | country | 31 | Fri 5:48am | Thu 6:50am |
| SA | Sat | metro | 56 | Wed 3:06pm | Wed 11:55am |
| SA | Sat | country | 18 | Wed 3:17pm | Wed 12:20pm |
| SA | Sun | country | 49 | Sun 5:39am | Sat 6:42am |
| WA | Mon | country | 8 | Sat 12:33pm | Sat 10:11am |
| WA | Tue | country | 6 | Mon 9:45am | Sun 12:53pm |
| WA | Wed | metro | 48 | Tue 10:10am | Tue 6:39am |
| WA | Wed | country | 21 | Tue 10:18am | Tue 7:04am |
| WA | Thu | country | 64 | Wed 10:56am | Wed 9:33am |
| WA | Fri | country | 21 | Thu 10:53am | Wed 10:29am |
| WA | Sat | metro | 63 | Wed 4:31pm | Wed 3:31pm |
| WA | Sat | country | 69 | Fri 10:12am | Wed 4:32pm |
| WA | Sun | country | 80 | Sat 10:00am | Fri 11:26am |
| TAS | Wed | country | 17 | Tue 9:18am | Tue 6:39am |
| TAS | Fri | country | 26 | Thu 11:29am | Thu 6:50am |
| TAS | Sun | country | 38 | Sat 10:36am | Sat 6:54am |
| NT | Fri | country | 11 | Thu 12:52pm | Thu 11:03am |
| NT | Sat | country | 65 | Fri 11:01am | Fri 8:59am |
| NT | Sun | country | 13 | Sat 10:04am | Sat 9:33am |
| ACT | Fri | country | 25 | Wed 3:24pm | Wed 2:49pm |

## 23 Dec 2026: never late to an open again (founder: "This can never happen again")

Saturday 26 Dec lost about 11.75u at the open: Eagle Farm 6.25u and Nhill 4.06u because TAB opened before our first
run of the day had a sheet, Randwick R10 1.17u because its orders were 13 minutes late, and 0.27u TAB knocked back.
The rules that came out of it:

1. Fields are watched every 15 minutes from 6am (fk-fields-watch, about 68 credits a day, approved 23 Dec). New final
   fields are priced and sent at once, not at the next hourly fire. `fieldscheck.py` in the scratch folder lists
   meetings with final fields and no order sheet.
2. Metropolitan meetings are priced first (`METRO` in states_day.py), then the rest by most races.
3. Each sheet is sent the moment it is priced: `states_day.py <date> --pull --send`.
4. One fk-betmatic job at a time. Five at once timed BetMatic's schedule read out and three sends died (23 Dec, 1:20pm).
5. After every open, read BetMatic's status for the meeting. Any opening bet TAB knocked back or missed that is still
   at or above its minimum at another bookmaker is sent to the founder straight away (opening bets only, no drifters).
6. Betwatch's first TAB price lags the true open by a few minutes. BetMatic's own status is the record of what the
   open was; a card built from Betwatch can show horses that were under the minimum at the true open.

## 23 Dec 2026: no gaps between order steps

Founder: "yes fix the step", "And change the way it's bet". The under-$4 orders were capped at $3.99 and the $4+ orders
started at $4.00. BetMatic checks each order at its own instant, so a price moving at the open could miss both:
Graffiti Tycoon (Randwick R9) opened $4.60, $4.00, $3.90 and neither order fired (4.06u lost); Champagne Sabre (Nhill R2)
the same morning. From now every order is "this much more at this price or better" up to the runner's ceiling
(betmatic_orders.no_gaps). The stake at each open price is unchanged, except that it no longer dips just above $4
where the under-$4 ladder was already the bigger one. Sheets already sent are re-cut with scripts/nogap_sheet.py
--ledger: only the changed orders are cancelled and sent again.

## 23 Dec 2026: updating sent orders, the fast way and the 2% rule

Founder: "I don't like this changeover for odds, it's taking to long", then "Yep let's do it" to the 2% rule.
- An order already on BetMatic is left alone unless its minimum or ceiling moved 2% or more, or its stake by 2%
  (and more than $1). Measured against what BetMatic actually holds, so small moves cannot pile up unseen. The
  3:55pm re-price of Seymour and Kerang replaced 204 orders; under this rule it would have been 17.
- Every meeting goes in one pass: `python3.13 scripts/swap_orders.py prepare OUT PREFIX... [--bw betwatch files]`,
  commit and push, fk-betmatic cancel on OUT-cancel.csv, fk-betmatic send on OUT.csv, then
  `python3.13 scripts/swap_orders.py merge OUT`, commit and push. No ledger is retired: unchanged orders keep their
  rows, cancelled rows sit in <prefix>-betmatic-preopen-ledger-gapcancel.csv.
- fk-betmatic now saves its ledger in 2 seconds (it was pulling every branch: 7 minutes a job).
- BetMatic itself takes about 2.4 seconds an order, so 200 orders is still 8 to 10 minutes; fewer orders is the cure.
- Never run two dispatch scripts at once: they find their run by "newest run" and mix each other up.

## Christmas week 2026: opens run early (founder, 24 Dec 2026)

Founder: "All these markets are opening early because of Christmas FYI and opening so quick ... normally Sunday wouldn't be till tomorrow I think". On Wed 23 Dec TAB opened Saturday 26 and Sunday 27 Dec meetings, many of them close together. Do not use this week's times to predict a normal week, and do not use the normal times this week: watch Betwatch and have every final field priced and sent as soon as it is out.

## Timing audit, 24 Dec 2026 (1pm), 43 races on 23 and 24 Dec, every step of the bot's log

Read with a `-timing` ledger (`status` prints BetMatic's own `triggered_at` and each bot step). Times are seconds.
- BetMatic marks the first order fired, then the bot has each order a median 5.8 later (middle 80%: 3.7 to 7.5). An order sent
  straight into a market that is already open reaches the bot in under a second (206 orders). So the wait belongs to BetMatic's Market Open path.
- A race's orders are fired over a median 3 to 4, up to 16.
- First order fired to first price seen: median 7 to 11, up to 34. The TAB page was blank for 3+ in 11 of 40 races.
- The bot then works through the race in a median 7, up to 20. First fired to last decision: median 20 (23 Dec), 26 (24 Dec).
- Nothing got slower: hand-over was 8.4 at Horsham on 19 Dec. The account had no money then, so no late bet was visible.
- Betwatch's open time is loose: BetMatic fired before it in 27 of 91 races, by up to 2.5 minutes. Time from `triggered_at`, never
  from Betwatch, and treat a "TAB opening price" as the first price Betwatch saw.
- 15 opening bets the bot priced: first look within 10 of the fire, 3 of 3 still at the opening price; 11 to 17, 4 of 8; 19 or later, 0 of 4.
- Stony Creek R1 and R2 (1:15pm and 1:16pm), first races after the biggest-first move: the biggest order was fired first in both; the first order was with the bot about 6 and 4 after the fire (all orders, median 6.0 and 3.9). Every order was skipped for an empty account, so no price was read.

## Targeted horses, 24 Dec 2026 (founder: "fuck around with targeted horses")

Orders for only K horses a race, chosen before the open by our own price (shortest rated first). Year 2026, every state's live rule,
TAB first price, 15,559 races (scratch: own/target.py). Paper figures at TAB's first price.

| orders sent for | horses a race | bets | staked | profit | ROI | share of profit |
|---|---|---|---|---|---|---|
| every horse in the band (now) | 6.1 | 16,013 | 31,305u | +13,993u | +45% | 100% |
| top 1 rated | 1.0 | 3,840 | 15,497u | +7,092u | +46% | 51% |
| top 2 rated | 2.0 | 6,834 | 22,054u | +10,456u | +47% | 75% |
| top 3 rated | 3.0 | 9,398 | 25,904u | +12,130u | +47% | 87% |
| top 4 rated | 3.9 | 11,546 | 28,256u | +13,050u | +46% | 93% |
| top 5 rated | 4.7 | 13,303 | 29,733u | +13,569u | +46% | 97% |
| rated under $6 | 1.9 | 6,733 | 22,340u | +10,885u | +49% | 78% |
| rated under $8 | 2.8 | 9,276 | 26,069u | +12,377u | +47% | 88% |

ROI hardly moves: the profit sits with the short-rated horses, so cutting the long ones costs little. Not a rule change; nothing live uses it yet.

The same cut on the live record (the running record's open book, 2 Nov to 23 Dec 2026: Victoria 239 bets, other states 30; scratch: livetarget.py):

| horse's place in our prices for its race | bets | won | staked | profit | ROI |
|---|---|---|---|---|---|
| 1st | 97 | 34 | 317.8u | +264.4u | +83% |
| 2nd | 61 | 10 | 105.6u | +46.2u | +44% |
| 3rd | 39 | 5 | 57.0u | +78.0u | +137% |
| 4th or longer | 72 | 3 | 62.5u | -22.7u | -36% |
| top 3 together | 197 | 49 | 480.4u | +388.6u | +81% |
| every bet | 269 | 52 | 542.9u | +365.9u | +67% |

72 bets is a small sample: the 2026 backtest has the 4th-and-longer horses making 13% of the profit, so read this as "they add little", not "they lose".

## Lowering the minimum to allow for movement, 24 Dec 2026 (founder: "lowering our gap a little bit")

Top 3 rated a race, 2026, every state, TAB first price (scratch: own/slack.py, own/firm.py). Paper figures.

Minimum lowered across the board, price not moved (the extra bets are horses that opened under today's minimum, plus bigger stakes on the rest):

| minimum lowered by | bets | profit | ROI | the extra money on its own |
|---|---|---|---|---|
| 0 (now) | 9,398 | +12,130u | +47% | |
| 5% | 11,009 | +12,062u | +42% | 2,913u staked, -68u, -2% |
| 10% | 12,947 | +11,522u | +36% | 5,767u staked, -608u, -11% |
| 15% | 15,185 | +10,680u | +31% | 8,282u staked, -1,450u, -18% |

Opening bets that then shortened, scored at TAB's 9am race-day price (the only later reading held; the price seconds after the open sits
between the first price and this one), same stake, same 16% allowance off winnings as every backtest here. (First written without that
allowance, which made the later-price column look 13 to 19 points better than it is; corrected the same afternoon.)

| where the later price sat | bets | won | ROI at the first price | ROI at the later price |
|---|---|---|---|---|
| shortened, still at or above our minimum | 1,511 | 16.9% | +42% | -2% |
| 0 to 5% under our minimum | 554 | 22.7% | +32% | -6% |
| 5 to 10% under | 575 | 21.4% | +29% | -12% |
| 10 to 15% under | 720 | 21.4% | +28% | -17% |
| 15 to 25% under | 1,631 | 24.6% | +46% | -11% |
| 25%+ under | 3,401 | 26.2% | +69% | -15% |

6,223 of the 9,361 opening bets (66%) were 25% or more shorter by 9am on race day. Those 6,223 made +11,008u of the +12,075u total (91%)
at the first price, and -13% at the 9am price. The profit is the opening price. Lowering the minimum loses at every step. Not a rule
change: nothing live uses it.

## How long the opening price lasts, 24 Dec 2026 (founder: "backtest this 6 second thing")

Every price the bot saw at a real open on 23 and 24 Dec: 190 horses, 42 races, 7 meetings (scratch: surv.py), by seconds from
BetMatic firing the race's first order to the bot's first look at that horse, against Betwatch's first TAB price.

| bot's first look | horses | already shorter than the open |
|---|---|---|
| under 10 seconds | 31 | 0 |
| 10 to 14 seconds | 47 | 4 (9%) |
| 15 to 19 seconds | 49 | 9 (18%) |
| 20 seconds or more | 63 | 2 (3%: mostly long-priced horses nobody is chasing) |

The 13 that were opening bets (first price at or above our minimum): looked at within 13 seconds, 6 of 7 still a bet; 15 to 19 seconds,
2 of 5; 34 seconds, 0 of 1. Median first look for those 13 was 13 seconds, and 5 of the 13 were gone.

"6 seconds" is when the orders reach the bot, not when it bets: it then loads TAB's page (first price in a race 7 to 11 seconds after
the fire) and works the orders one at a time, about 0.4 seconds each. With about 8 orders a race that is first horse at 7 to 11 seconds,
last by about 10 to 15, against 20 to 26 with 15 to 20 orders. Races that already had 9 orders or fewer did not get an earlier first
look (median 15 seconds, 6 races), so the count shortens the tail of a race, not its start.

What the share of bets got on does to the 2026 top-3 backtest (+12,130u, $606,505 at $50). The bets missed are not random: the 6,223
that were 25%+ shorter by 9am made 91% of the profit, about 1.77u a bet, so the low figure takes every miss from them.

| share of opening bets got on | profit a year, misses at random | misses all from the big shorteners |
|---|---|---|
| all | $606,505 | $606,505 |
| 6 in 7 (looked at within 13 seconds) | $520,000 | $488,000 |
| 8 in 13 (this week, before top 3) | $373,000 | $285,000 |
| 1 in 2 | $303,000 | $190,000 |

13 opening bets is a small sample. Paper figures at TAB's first price.

## First open on top 3: Sapphire Coast R2, 24 Dec 2026, 2:53pm

Setta Icon (No. 1), first price $16, minimum $10.51, 1.36u ($68) due. Fired 2:53:28.9; with the bot 2:53:33 (4s); TAB's page blank at
:38; price $16 read at :39 and the $55 order placed at once, 10 seconds after the fire, price still there. TAB put it "In Review" for
16 seconds and rejected it ("Your bet has not been accepted"). The $13 order went in at :43, was reviewed 12 seconds and accepted at
$17. On: $13 of $68. Price $10 at TAB and Sportsbet two minutes later, under the minimum.

Speed was not the problem. TAB's review was: this week at NSW and SA meetings TAB accepted 10 bets and rejected 8 that reached it at a
good price (Ballina 4 and 2, Randwick 2 and 2, Murwillumbah 1 and 2, Morphettville Parks 2 and 1, Sapphire Coast 1 and 1); in Victoria
and Queensland it accepted 13 and rejected none (Nhill 3, Toowoomba 2, Warwick 8). NSW and SA have no minimum bet rule at the open.

## Sapphire Coast, Mon 28 Dec: the whole meeting on top 3 (opened 2:53pm to 3:05pm, 24 Dec)

| race | horse | first price | due | on | bot placed the first order | why short |
|---|---|---|---|---|---|---|
| R2 | Setta Icon | $16 | $68 | $13 @ $17 | 10s after the fire | TAB rejected the $55 order after review |
| R5 | Double Rainbow | $13 | $53 | $53 @ $13 | 5s | |
| R7 | Johntialjo | $4.80 | $222 | $170 @ $4.20 | 8s | already $4.20 at 8s, so the $37 order (needs $4.61) missed; TAB rejected the $16 order |
| R8 | Mandy Canrun | $6.50 | $110 | $110 @ $6.50 | 7s | |
| total | | | $453 | $346 (76%) | | TAB rejected $71; the price moved on $37 |

Every opening bet got a bet on. The bot placed its first order 5 to 10 seconds after the fire in all four races. TAB reviewed every
bet for 6 to 16 seconds; it accepted 4 and rejected 2 (NSW, no minimum bet rule at the open).

## NSW at Sportsbet and Ladbrokes, 26 to 28 Dec meetings (founder, 24 Dec: "Could we get more on?")

Top-3 opening bets at TAB at Ballina, Newcastle, Randwick, Murwillumbah, Orange and Sapphire Coast: 24 bets, 53.2u ($2,662) due at
TAB's first price; BetMatic placed $818 of it at TAB (TAB's rejections, the 23 Dec outage, an empty account at Orange). Each bookie's
own first price against our minimum (scratch: nswbooks.py, from the open watcher's file):

| bookie | still a bet at its own first price | TAB-size stake on those |
|---|---|---|
| Sportsbet | 8 of 24 | 16.9u ($846) |
| Ladbrokes | 5 of 24 | 13.4u ($670) |
| either | 9 of 24 | 20.7u ($1,034) |

They open shorter than TAB on our horses two times in three, so they are a second chance for part of what TAB misses or rejects, not
a second TAB. TAB only still stands; a $1 Market Open test at Sportsbet comes first, on the founder's word.

## Following TAB to Sportsbet and Ladbrokes, top 3 rated (founder, 24 Dec: "Is that what the backtest was though?")

The 21 Dec test (t_books_tab_missed.py) was every horse in the band: another bookie at its own first price made +27% on
horses that were also a bet at TAB's first price and about break-even on the rest. Re-run on the top 3 rated a race with
today's rules (scratch: own/follow3.py; 2026; VIC, NSW, QLD, SA, WA; races where TAB and the bookie priced every runner;
bookie's own first price, full stake, no knock-backs; backtest, not live):

| | bets | staked | profit | on stake |
|---|---|---|---|---|
| TAB opening bets | 8,919 | 24,603u | +11,548u | +47% |
| Sportsbet, horse also a bet at TAB's open | 6,367 | 17,858u | +6,631u | +37% |
| Sportsbet, horse not a bet at TAB's open | 1,962 | 4,296u | +234u | +5% |
| Ladbrokes, horse also a bet at TAB's open | 5,896 | 16,772u | +5,477u | +33% |
| Ladbrokes, horse not a bet at TAB's open | 1,294 | 2,982u | +29u | +1% |

Sportsbet-only by state: NSW +15%, VIC -8%, QLD +3%, SA 0%, WA +16%. 71% of TAB's opening bets were still a bet at
Sportsbet's first price in the backtest; this week's NSW sample was 9 of 24. The rule stands: other bookies only on
horses that were a bet at TAB's open.

### Sat 26 Dec 2026 opens (status reads 9:50am to 10:05am)

- Sunshine Coast (Sat 26 Dec): no opening bet, $0 due, $0 on. The $1.01 "prices" Betwatch showed from 8:07am were placeholders on scratched runners; real prices came up R1 9:17:24, R8 9:20:00, R7 9:20:12, R5 9:20:36, R6 9:20:48, R2 9:24:24, R3 9:26:18, R4 9:27:06. The bot had been polling each selection once a second since about 8:30am (price=0) and checked our orders within 1 to 5 seconds of the first real price, 3 seconds a race (R1 9:17:29 to 9:17:32; R5 9:20:22 to 9:20:25; R6 9:20:20; R7 9:20:12 to 9:20:14; R8 9:20:06 to 9:20:08). R3: all three of ours scratched. FAULT, R4: from 9:19:32 to at least 9:54:58 the bot's log reads "scrapeRacingOdds returned no runners yet" / "Market had not been released yet", 11 attempts an order, while Betwatch has TAB's first price on R4 at 9:27:06 (Cast Party $4.00 against a $8.72 minimum, I'm Nelson $4.80 against $10.01: no bet was lost). Logs: scratch tim/2026-12-26-sunshine-coast.log and -r4.log.
- Newcastle re-run (Sun 27 Dec, "Beaumont" in Form King; today's meeting was called off about 9:38am): fields seen 9:13am, sent 9:35am, TAB opened R1 9:49, R2 9:51, R3-R7 by 9:55. $115 due, $115 on: Mochima R1 $115 at $5.50 (minimum $5.47), TAB accepted. R1 nine orders worked 9:49:07 to 9:49:13; R2 six orders 9:51:47 to 9:51:53.
- Gosford (Tue 29 Dec) R1-R8 opened 10:01 to 10:06am: $245 due, $204 on. Four Inthe Morning R6 $66 at $11 (nine orders worked 10:02:40 to 10:02:46); Bivouella R8 opened $6.50 at 10:05:54, placed $138 at $6.00 at 10:06:55 (asked $148, TAB took the whole balance; the $31 step rejected for funds). BetMatic's status still said "no placement yet" at 10:10, four minutes after the bot placed it: its records lag, so a late status read is "not showing yet", never "not on".
- Townsville (Sun 27 Dec) R1-R9 opened 10:01 to 10:17am: $162 due, $0 on. Hurkle Durkle R8 opened $7.00 at 10:12:06; the bot logged "Skipped - Account balance is below Min Stake" at 10:11:32 (TAB balance about $0 after Bivouella).
- Kerang (Sun 27 Dec) R1, R4, R7, R8 open by 10:20am: no opening bet.
- Kerang (Sun 27 Dec) R2 opened 10:46:42: Diesel Desmond $3.30 against a $3.22 minimum, $189 due, $0 on: the bot logged "Skipped - Account balance is below Min Stake" 10:45:59 to 10:46:06. R3 no opening bet. Hobart R1-R7 open 10:40 to 10:50am, no opening bet.
- WATCHER FAULT fixed 10:58am 26 Dec: openwatch.py marked a race open on a $1.01 placeholder (scratched runner) and never re-checked, so Kerang R1 (real prices 10:46:12, Theycallmethunder $14 against $11.78, $48 due, not placed for no funds) was reported as no bet. It now needs a real price on a live runner and respects max odds. Kerang R7 and R8 were reset (placeholders only).
- Kerang R7, R8 opened on real prices at about 11:03am: no opening bet. Kerang fully open: $237 due (Diesel Desmond $189, Theycallmethunder $48), $0 on, both skipped for no funds. Diesel Desmond was under its $3.22 minimum everywhere by 11:03am.
- Lismore (Mon 28 Dec) R1-R4 opened about 11:15am: $97 due, $0 on. Down Under Stunnah R2 opened $6.50 at 11:15:48 against $6.32; the bot logged "Skipped - Account balance is below Min Stake" at 11:15:17.
- Yarra Valley (Tue 29 Dec) R1-R4 and R8 opened 11:57am to 12:00pm: $496 due (Monumentum $156, Lilac Storm $148, Hustle In Heels $192), $0 on. The bot logged "Skipped - Account balance is below Min Stake" five seconds after each first price (11:57:06 -> 11:57:11; 11:59:06 -> 11:59:11; 11:59:54 -> 12:00:03). Victoria: flagged to the founder at once.
- Yarra Valley R5-R7 opened 12:03pm: R6 Couldthisbetheone $12 (min $11.52, $50 due) and Cashemcowboy $11 (min $10.72, $54 due), $0 on, no funds. Yarra Valley fully open: $600 due, $0 on.
- Bunbury (Mon 28 Dec) opened R1 to R7 between 1:37pm and 1:45pm Sun 27 Dec: no opening bet, $0 due. Every top-3 horse opened under its minimum; closest were Grey Ol' Day R5 $4.20 (min $4.91) and Buster Biff R7 $6.50 (min $7.55).
- Naracoorte (Mon 28 Dec, SA) R1, R2 and R7 opened 8:20am to 8:21am Mon 28 Dec, R3 by 8:24am: $37 due (Bolshoi Babe R7, $17 against $15.32), $0 on. The bot sent $37 at $18 at 8:20:59 and TAB rejected it by 8:21:30.
- Naracoorte R5 opened 8:26:18 Mon 28 Dec, R4 8:26:42, R6 about 8:30: Ratnaraj R5 $16 against $14.30, $40 due, $0 on. Naracoorte fully open: $77 due, $0 on.
- CAUSE FOUND (28 Dec): an order left on a horse scratched BEFORE the open is retried by the bot 60 times (about one a second), and nothing else
  is tried meanwhile. At Naracoorte three scratched horses (Celtic Maley R3, Shaddap R4, Liberty Rae R5) made 428 of the bot's 469 tries and
  held it up between races, so Ratnaraj was first checked at 8:27:36 by the bot's own log, 1m18s after its open (record created_at times run later than the bot; do not time from them). The same fault shows at Randwick on 23 Dec (353 tries,
  12:43pm to 1:43pm, 3 horses), Toowoomba 23 Dec (60) and Dunkeld 14 Nov (1,215). FIX: cancel the orders on scratched horses before a market
  opens. APPROVED by the founder 28 Dec, 8:50am ("Yep you can"): scripts/scratched_orders.py lists them (horse, race and meeting must all match, race not open yet), then fk-betmatic cancel. First run: 8 Corowa orders cancelled, confirmed by BetMatic; Bowraville needed none (Sweet Disposition and Songbird Yessiree are out of other races only).
- Corowa (Tue 29 Dec, NSW) R1 opened 10:17am Mon 28 Dec: Silver Serenade $3.10 against $2.67, $245 due, $245 on (TAB accepted in full). BetMatic fired at 10:17:31, the bot first checked at 10:17:39 and the bet was placed at 10:18:27, 56 seconds after the fire. First open after the scratched horses' orders were cancelled.
- Corowa (Tue 29 Dec) R2 to R7 opened 10:20am to 10:31am Mon 28 Dec with no opening bet; closest was Aerialize R2 at $8.00 against $8.41. Corowa in full: $245 due, $245 on. Silver Serenade was $2.25 at TAB by 10:34am.
- Bowraville (Tue 29 Dec, NSW) R1 to R4 opened 10:39am to 10:44am Mon 28 Dec: Egotistic R4 $4.60 against $4.49, $145 due, $145 on (TAB accepted in full). Fired 10:42:50, bot first checked 10:42:55, placed 10:43:54, 64 seconds after the fire. Nothing due in R1 to R3.
- Bowraville R5 opened 10:45am Mon 28 Dec, no opening bet. Bowraville in full: $145 due, $145 on. Every Tuesday market is open.
- Yarra Valley (Tue 29 Dec) was moved earlier on Mon 28 Dec about 10:47am: R1 10:00am to R8 1:30pm (was 1:30pm to 5:00pm).
- Bendigo (Wed 30 Dec) R1 to R8 opened 3:44pm to 4:00pm Mon 28 Dec: $272 due, $0 on. Courvet R5 opened $4.40 at 3:52:18 against $2.96. BetMatic fired at 3:52:25, the bot first had a price at 3:52:50 ($3.90), TAB moved it to $3.50 as the $212 went in and rejected it at 3:52:58 ("Your bet has not been accepted"). First VICTORIAN rejection on record: flagged to the founder at once; he sent TAB a question about it and Facundo at about 5pm (28 Dec). $2.70 by 3:57pm. Nothing else due; closest were Gunz R7 $8.00 (min $8.06) and Brandon Bay R3 $5.00 (min $5.69).
- Ipswich (Wed 30 Dec, QLD) R1 to R7 opened 4:08pm to 4:18pm Mon 28 Dec: $245 due, $153 on. Arctic Bright R1 opened $7.00 against $5.25 ($175 due), $153 on at $5.50, 33 seconds after the open. Facundo R5 $11 against $10.45, $70 due: fired 4:15:47pm, bet in 4:15:59, TAB rejected it 4:16:06 at a STEADY $11, to win $700, inside Queensland's $1,000 minimum bet limit; $7.50 by 4:20pm. Flagged to the founder at once. Closest of the rest: Yotei R2 $4.00 (min $4.41), Golden Eyes R7 $3.00 (min $3.58).
- Coffs Harbour (Wed 30 Dec, NSW) R1 to R7 opened 4:27pm to about 4:44pm Mon 28 Dec: $584 due, $407 on. R1 Dream Invader $8.00 (min $5.15) $149 on in full, $123 at $6.00 and $26 at $8.50; Nordic Star $4.40 (min $3.22) $190 of $246 on at $3.90. R2 Kahina $15 (min $10.64) $68 on in full at $16. R3 Sneaky $6.00 (min $5.22), $121 due, TAB rejected it at a steady $6.00 at 4:36:58pm (NSW, before the 1 Feb rule); $4.60 by 4:40pm. Closest of the rest: Lunaite R4 $3.50 (min $3.57).
- Pinjarra (Wed 30 Dec, WA country) R1 to R7 opened 11:16am to 11:32am Tue 29 Dec, about an hour later than the usual Wednesday country open (10:18am); Sportsbet had prices from about 9:30am. No opening bet: all 21 rated horses opened under our minimum, closest Gingerbread Girl R6 at $6.50 against $8.31. $0 due.
- Flemington (Thu 31 Dec, VIC metro) R3 opened 11:50am Tue 29 Dec, on its own, 36 minutes after final fields: Everain $15 against $11.57, $53 due, $45 on at $15; TAB rejected the $8 second order. Our orders went in at 11:27am. Bot had a price 5 seconds after the fire.
- Flemington (Thu 31 Dec) R4 opened 11:55:48am Tue 29 Dec: Inevitable Award $6.00 against $4.92, $118 due, $0 on: "not accepted" 12 seconds into review while the price fell to $3.90 (inside 96 seconds of the open). Founder: a fast price move, not a rejection.
- Flemington (Thu 31 Dec) R2 opened 12:05pm Tue 29 Dec: Maisy $9.00 against $8.42, $64 due, $64 on at $9.50 (TAB accepted in full, 12:06:11pm, 13 seconds in review).
- Flemington (Thu 31 Dec) R1 opened 12:12pm, R5 12:42pm and R6 1:11pm Tue 29 Dec: nothing due, every top-3 horse opened below our minimum (closest: R5 Royal Flare $7.50 against $7.73).
- Flemington (Thu 31 Dec) R7 opened 1:26pm Tue 29 Dec: nothing due.
- Flemington (Thu 31 Dec) R8 opened 1:46pm Tue 29 Dec: nothing due. Meeting complete: $235 due, $109 on.
- Nowra (Thu 31 Dec, NSW) all six races opened 9:49am to 9:56am Wed 30 Dec, the day before (earlier than the usual 11am or later): La Pelago (R2) $52 on at $12.00 of $52 due; Gunfighter Road (R5) $52 on at $15.00 of $64 due (the $12 second step saw $14 against $14.05); Spring Ruler (R4) $0 on of $30 due, not accepted at $31 as the price fell. Total $146 due, $104 on. Closest others: Royal Memory (R3) $5.50 seen by the bot, $6 on the feed, against $6.01.
- Warrnambool (Thu 31 Dec) R1 to R6 opened 10:09am to 10:18am Wed 30 Dec, the day before: $493 due, $26 on (Balgownie Miss R2 at $6.00; the account was empty). Superwill R1 $13, Call Me Charlie R3 $13, Haiiro R4 $5.50 and Thaimor R5 $11 kept as paper on his word. R6 nothing due. R8 opened 10:36am and R7 about 10:48am: nothing due. Meeting complete.
- Sunshine Coast (Thu 31 Dec, QLD) all eight races opened 10:51am to about 11:07am Wed 30 Dec: Baciami R3 $13 against $8.78, $99 due, $0 on (account empty, paper); nothing else due.
- Port Lincoln (Thu 31 Dec, SA) all nine races opened about 8:26am to 8:37am the same morning (SA same-day markets open about 8:20am): $551 due, $148 on. Lumber Dream R5 $3.50 against $2.86, $222 due, $148 on at $3.30: BetMatic fired 8:30:13, bot 8:30:23, placed 8:31:01. The Last Dance R4 $13 against $11.69, $49 due, $0 on: the bot was there first (waiting from 8:28:58), saw $13 at 8:29:05, bet at 8:29:07 and TAB had cut it to $8. Lady Memphis R7 $9.50 against $6.20 ($121) and Welcome Gypsy R9 $16 against $9.08 ($159) are paper (founder, 8:33am). On the OLD minimums.
- Inverell (Fri 1 Jan, NSW country) all eight races opened about 9:59am to 10:15am Thu 31 Dec, the day before: $70 due, $0 on (paper). Zamborghini R7 $13 against $9.36, skipped 10:10:18 on the balance. First meeting on the 5% lower minimums; nothing opened between the old and new minimums.
- Burrumbeet (Fri 1 Jan, VIC country) all eight races opened about 10:20am to 10:30am Thu 31 Dec, the day before: $287 due, $0 on (paper). Montoya Mak R1 $6 against $5.70, Cracked It R2 $19 against $15.07, Regal Surge R7 $6 against $4.69.
- Port Macquarie (Fri 1 Jan, NSW country) all six races opened about 10:35am to 10:49am Thu 31 Dec, the day before: $327 due, $0 on (paper). Bobbiwaa R3 $5.50 against $5.02, Prince Of Wants R3 $5.50 against $4.59, Aerofoil R5 $6 against $5.72 (a bet only because of the 5% lower minimums).
- Hanging Rock (Fri 1 Jan, VIC country) all seven races opened about 10:43am to 11:04am Thu 31 Dec, the day before: $775 due, $0 on (paper). Commandeur R1 $8.50 against $3.71 (cut to $6 in four minutes), Yakapna R2, Trinity's D'oro and Amphactor R4, Cashemcowboy R6; the last three are bets only because of the 5% lower minimums.
- Longford (Fri 1 Jan, TAS) all seven races opened about 11:19am to 11:41am Thu 31 Dec, the day before: $280 due, $0 on (paper). The Pirate Queen R5 $11 against $5.00, cut to $5.50 within five minutes.
- Esperance (Sat 2 Jan, WA country) all seven races opened about 12:11pm to 12:21pm Thu 31 Dec, two days before: $372 due, $0 on (paper). Market Player R1 $2.25 against $2.21.
- Gilgandra (Sun 3 Jan, NSW) Race 7 opened 12:48pm Wed 30 Dec, four days out and 94 minutes after final fields; a Sunday country meeting can open on the Wednesday, so new fields are priced by how recently they landed, not only by date.
- Ascot (Sun 3 Jan, WA) began opening 1:08pm Wed 30 Dec: R10 Westbound $3.40 against $3.30, $240 due, $240 on, 21 seconds from the trigger to accepted.
- Randwick (Sat 2 Jan, NSW metro) all ten races opened 12:18pm to 1:55pm Wed 30 Dec, $517 due, $140 on: Berkshire R1 $0 of $74, Cardamom R6 $196 missed (account empty), Overzone R2 $140 on at $5.50 of $170, Shortcut R2 $0 of $77.
- Gilgandra (Sun 3 Jan) R1 to R4 opened about 1:18pm to 1:21pm Wed 30 Dec: King Larry R4 $16 on at $11 of $172 due at $15 (the rest not accepted as TAB cut the price). R5 opened 1:28pm: Maryvale $3.20 against $2.55, $319 due, $0 on (page blank for 15 seconds, then $2.40).
- Eagle Farm (Sat 2 Jan, QLD metro) R5 to R8 opened 1:30pm Tue 29 Dec, 26 minutes after our orders went on: R5 Ted Lasso $11 against $9.44, $79 due, $79 on at $11 (TAB accepted in full, 13 seconds after the open); R6, R7, R8 nothing due. R9 opened 1:31pm: Diamond Epic $10 against $9.63, $77 due, $77 on at $10. R4 opened 2:13pm: Better Not Slip $9 against $8.70, $86 due, $86 on; R10 opened 2:13pm, nothing due. R1 and R2 opened together at 3:05:06pm: R2 Yoyo Yeezy $3.60 against $3.48, $224 due, $0 on ($3.40 by the bot's first look, 31 seconds after the open); R1 nothing due. R3 opened 3:06:48pm, nothing due. Meeting complete: $466 due, $242 on.
- Geelong (Sat 2 Jan, VIC) R8 and R9 opened 1:54pm and R10 2:00pm Tue 29 Dec, 44 minutes after our orders went on: R9 Hankee Alpha $4.40 against $3.57, $180 due, $166 on at $4.00 (the $14 second step needed $4.00 and TAB had cut it to $3.90); R10 Mathematician $2.50 against $2.20, $326 due, $326 on at $2.40; R8 nothing due. R6 opened 2:17pm and R1 2:19pm, nothing due (R1 Carriedo $2.40 against $2.66). R3 opened 2:45pm, nothing due. R4 opened 3:10pm and R5 3:18pm, nothing due. R2 opened 3:22:54pm: Running Rich $7 against $6.87, $88 due, $0 on ("not accepted" after a 16-second review). R7 opened about 3:42pm: Jackpot Park $7 against $6.59, $92 due, $0 on ("not accepted" after 6 seconds). Geelong is complete: $686 due, $492 on. Mornington R7 and Gosford (Thu) R1 opened by 3:30pm, nothing due. Gosford R2 and R3 nothing due; R4 opened 3:30:24pm, The Pacific $26 against $23.60, $24 due, $24 on at $34. R5 opened 4:04:42pm, nothing due; R6 4:04:48pm, Adeleke $13 against $11.46, $50 due, $0 on ("not accepted" at $14, then cut to $8). R7 4:06:06pm, Crimean General $4.80 against $3.90, $162 due, $0 on ($4.20 at the bot's first look, $3.70 two seconds later). Murray Bridge (Fri 1 Jan, SA) R1 to R3 opened by 4:33pm, nothing due. Gawler (Sat 2 Jan, SA) R1 opened 4:32:00pm, Reciprocal $4.80 against $4.28, $154 due, $154 on. Murray Bridge R4 to R8 and Gawler R2 to R9 opened 4:34pm to 4:41pm: only Gawler R4 Zouwin ($6 against $5.88) and R5 Noah's Ark ($12 against $10.64) due, $161 due, $161 on (placed 4:36pm and 4:37pm). Gawler is complete: $315 due, $315 on.
- Mornington (Fri 1 Jan, VIC) R2 and R8 opened 2:23pm Tue 29 Dec, nothing due (R2 Cosmic Awe $2.50 against $3.37). R4 opened 2:36:42pm: Viasain $7 against $6.07, $101 due, $0 on (already $5.50 at the bot's first look, 15 seconds later). R6 opened 2:43:54pm: Can't Be Reel $9 against $6.33, $118 due, $96 on at $9. R1 open by 2:47pm, nothing due. R3 opened 2:57pm and R5 3:06pm, nothing due.

## A lower minimum on the short ones only, 29 Dec 2026 (founder: "can we lower it a little on these sub $5 or sub $7.50 horses")

Top 3 rated a race, 2026, every state, TAB first price, paper, 16% allowance off winnings (research/form_gbm/t_short_minimum*.py; the
Victorian metro fix is not in it). One extra order 5% under today's minimum, today's steps untouched, so these are only the bets it ADDS:

| our minimum now | extra bets | won | staked | profit | ROI |
|---|---|---|---|---|---|
| under $5, lowered 5% | 608 | 229 | 981u | +100u | +10% |
| $5 to $7.50, lowered 5% | 456 | 98 | 459u | +55u | +12% (July on: -13u on 197u) |
| under $5, lowered 8% | 1,025 | 362 | 1,251u | +5u | 0% |

Under $5 by quarter: +45u, +46u, +33u, -23u (Oct to Dec). A miss saved at 2.5% under is worth about +2%, at 5% under about nothing.

Every price range (founder, 3:15pm: "Do all the testing for others as well"; t_short_minimum_all.py). Extra bets from a 5% lower minimum:

| our minimum | Jan-Jun | Jul-Dec |
|---|---|---|
| under $3 | +16u | 0u |
| $3 to $4 | +51u (+27%) | +21u (+13%) |
| $4 to $5 | +24u | -12u |
| $5 to $6 | +82u | +2u |
| $6 to $7.50 | -15u | -15u |
| $7.50 to $10 | +38u | -34u |
| $10 to $15 | +11u | -18u |

Picking each range's best setting on Jan-Jun and scoring it on Jul-Dec loses 44u on 845u. Only $3 to $4 holds in both halves (254 bets,
+72u, +20%), so the "under $5" version above is withdrawn. Raising the minimum gives up profit in nearly every range. Not live: waiting on his word.

Against Betfair SP (founder: "What about versus bsp"; t_short_minimum_bsp.py). Value = the bet at TAB's open if each horse's true chance is its
Betfair SP chance, after the usual 16% allowance:

| our minimum | extra bets, 5% lower | opened over BSP | value after 16% | the bets we make now |
|---|---|---|---|---|
| under $3 | 159 | 62% | +0.5% | +42% |
| $3 to $4 | 254 | 71% | +3.1% | +37% |
| $4 to $5 | 195 | 65% | +0.5% | +43% |
| $5 to $6 | 168 | 65% | +2.2% | +41% |
| $6 to $7.50 | 288 | 64% | +5.4% | +43% |
| $7.50 to $10 | 347 | 61% | +4.6% | +40% |

So the extra bets beat BSP but only just cover the deductions, and most of the +20% on $3 to $4 was luck (won 39.8%, BSP said 33.9%): worth
about 11u a year, not 72u. Verdict given to the founder: leave the minimum alone and work on the bot's speed.

## Where the seconds go at an open, 29 Dec 2026

Founder, 3:20pm: "Okay leave minimum, work on speed". The bot's own log for all 60 races opened since Monday (t_open_speed.py). The 32 with a
usable TAB open time from Betwatch, Pinjarra left out:

| step | median seconds |
|---|---|
| TAB opens to BetMatic firing | 3 |
| to the bot on the race page | 5 |
| the race page blank, no prices | 8 |
| all up, open to first price | 15 |
| then placing | 1 to 2 |
| then TAB's review | 6 to 16 |

- The blank page is the biggest and least steady part: under 5 seconds in 11 races, 15 seconds or more in 9, worst 35 (Eagle Farm R7).
- The number of orders in a race makes no difference to it (correlation -0.14), so cutting orders would not help.
- With another race at the meeting opening within 20 seconds, open to first price is 18.5 seconds against 14.5 on its own.
- While blank the log says "scrapeRacingOdds returned no runners", "not found" or "price=0" once a second, then every horse is priced at once.
  Betwatch already had prices in most of those races, so they were on TAB somewhere. Betwatch's times can be out by up to about 30 seconds, and the
  log does not show whether the page itself or the bot's reading of it was behind. That is the question for BetMatic.
- Murray Bridge (Fri 1 Jan, SA) all 8 races opened about 2:18pm Wed 30 Dec; no bets. Favourite Chair (R2) opened $5.50 against a $5.51 minimum ($114), $6 on the feed minutes later.

## Horses that open over our minimum and are cut under it, 30 Dec 2026 (founder: "So you still think lowering our limit won't help?")

Top 3 rated, every state, 1 Jan to 28 Dec 2026, live minimum, 16% allowance (t_cut_after_open.py on TAB's own price changes from
scripts/betwatch_early.py). 9,792 opening bets. Already under our minimum: 52 (0.5%) at 20 seconds, 142 (1.5%) at 30, 546 (5.6%) at 60.
Taken at the cut price they are still good bets: at 60 seconds, 0-10% under the minimum, 276 bets, 315u, +43u (+14%), +13% against Betfair SP.

But a lower minimum takes every horse that OPENS just under it as well, and those are 99% of the extra bets:

| minimum lowered | extra bets | staked | 2026 | Jan-Jun | Jul-Dec | v Betfair SP |
|---|---|---|---|---|---|---|
| 3% | 939 | 1,292u | +87u | +120u | -32u | +2.6% |
| 6% | 2,011 | 2,480u | +102u | +193u | -91u | +2.7% |
| 10% | 3,607 | 3,854u | +72u | +191u | -119u | +1.7% |

The bets saved from a cut (bot at 20 seconds): 7, 14 and 22 a year, +11u, +10u, +11u. Verdict: the minimum stays; the money is in a second
try at the cut price only for a horse that opened over the minimum. The feed shows far fewer cuts in the first 20 seconds than the bot met on 30 Dec.

How fast TAB cuts our opening bets (3% or more), same data:

| | bets | within 20s | within 30s | within 60s |
|---|---|---|---|---|
| January | 905 | 0.7% | 1.3% | 7% |
| June | 871 | 0.3% | 1.5% | 10% |
| September | 758 | 2.1% | 5.3% | 17% |
| November | 877 | 3.4% | 8.2% | 23% |
| December (to 28 Dec) | 485 | 8.5% | 17% | 33% |
| meetings of 31 Dec to 3 Jan opened so far | 32 | 28% | 41% | 69% |

So the feed is not slow: the cuts have got faster. Overzone at Gilgandra had no order of ours on it and still went $3.50, $3.00 inside a minute, so it is
not only our bets that move them. A second go at the cut price (0-10% under) lost 15u on 76u in Nov-Dec (69 bets, +16% against Betfair SP): too few to
call, not a proven gain. Every second the bot saves is worth more than a lower minimum.

- Moe (Sun 3 Jan) opened 2:40pm to 3:08pm Wed 30 Dec, one or two races every three to six minutes. Two bets, both in R5, $178 due, $0 on (cut inside ten seconds).
- Canterbury (Fri 1 Jan, NSW): R7 opened about 2:50pm Wed 30 Dec, the rest 3:51pm to 4:01pm. Three bets, $586 due, $397 on (All Over Harry $99 of $99, Aurora Boom $138 of $277, Stunning Future $160 of $210).
- Ascot (Sun 3 Jan, WA): R10 opened 1:08pm Wed 30 Dec, the rest 4:33pm to 4:46pm. Four bets, $676 due, $298 on (Westbound $240, Articole $58; I Love Ya Money $95 and Don't Declare $283 missed).

## Should we bet after a scratching in an open race? (31 Dec 2026)

Founder: "if there are scratchings the race should be re-ran ... and there's a bet sitting there we should take it". Tested on 2026 races, every state (t_after_scratching.py): chances spread over the horses left, TAB's 9am price, only bets that were not bets at the open.

- Races that lost a horse between the open and 9am: 1,228 bets, 1,642u staked, -449u (-27%). Jan to Jun -242u, Jul to Dec -208u.
- By size: 10% or more of the book out, -246u on 1,199u; 3% to 10% out, -203u on 443u.
- Same method, same races at the open: the rule makes money in all seven states. TAB re-prices the race when a horse comes out, so the value has gone by 9am.
- Not tested: the first minutes after a scratching (this data has only the 9am price). Kept on paper from today (ops/rescr.py), nothing sent.
- A scratching BEFORE the open still means a re-price and new orders without asking.
