# The other bookies, on paper

Founder, 28 Dec 2026: "track today on markets open for Wednesdays and moving forward with the other bookies, I wanna see what we
need in those accounts and what we would of got on". **Paper only: nothing here is ever sent.** Starts with Wednesday 30 Dec's meetings;
Tuesday 29 Dec is the test day.

- A bookie only counts a horse that TAB's own open made a bet, at that bookie's own first price, on the same order sheet, $50 a unit.
- "Account needed" is the most money that would be out at that bookie at once, starting from $0 and paid back 15 minutes after each race.
- Late scratching deductions and account limits are not in it.
- Script: scripts/book_tracker.py on a betwatch_national.py pull made with --all (free). Prices by horse stay out of the repo; totals only.
- When: after the last open of the day (or the 9pm check), and again in the 5:14am results once the races are run.

## When they open (Mon 28 Dec's races)
- Sportsbet, PointsBet, Neds and Ladbrokes: 2 to 5 minutes after TAB. Unibet about 5 minutes, sometimes a day. Betr hours later on some meetings.
- Palmerbet: often the next morning. EliteBet: about the day before. BetRight, Swiftbet, PicnicBet, Crownbet, Colossalbet: about 7pm the night
  before. RealBookie, PuntX, Upyago: about 9pm the night before. WishBet, ChaseBet, PonyBet, Upcoz: race morning.
- So a day is only complete on race morning: pull at the 9pm check AND after the 8:30am scratchings.
- Noisy, Pulsebet, Surge, BetDeluxe and BetNation (one platform): Betwatch has had no prices for them since 20 Dec, so they can't be tracked for now.

## Totals ($50 units, settled later)
| Race day | Bookie | Bets | $ on | Account needed | Profit |
|---|---|---|---|---|---|
| Mon 28 Dec (test) | TAB | 10 | $809 | $809 | +$2,568 |
| Mon 28 Dec (test) | Sportsbet | 4 | $331 | $331 | -$331 |
| Mon 28 Dec (test) | Neds, Ladbrokes, Betr, Palmerbet | 2 each | $223 each | $223 each | -$223 each |
| Mon 28 Dec (test) | BetRight | 2 | $207 | $207 | -$207 |
| Mon 28 Dec (test) | PointsBet, Unibet | 1 each | $186 each | $186 each | -$186 each |
| Mon 28 Dec (test) | EliteBet | 2 | $77 | $77 | +$563 |
| Mon 28 Dec (test) | Colossalbet | 1 | $37 | $37 | -$37 |
| Mon 28 Dec (test) | Swiftbet, WishBet, PicnicBet, Crownbet, RealBookie and the rest | 0 | $0 | $0 | |
| **Mon 28 Dec (settled)** | **All nine opened accounts, on top of TAB** | **18** | **$1,879** | | **-$1,239** |
| Tue 29 Dec (test, 12:45pm Mon) | TAB | 7 | $1,034 | $1,034 | to come |
| Tue 29 Dec (test, 12:45pm Mon) | Sportsbet | 3 | $373 | $373 | to come |
| Tue 29 Dec (test, 12:45pm Mon) | PointsBet, Neds, Ladbrokes, Unibet, Betr | 2 each | $128 each | $128 each | to come |
| Tue 29 Dec (settled) | TAB | 6 | $842 | $842 | +$62 |
| Tue 29 Dec (settled) | Sportsbet | 2 | $295 | $295 | +$489 |
| Tue 29 Dec (settled) | PointsBet, Neds, Ladbrokes, Unibet, Betr | 1 each | $50 each | $50 each | -$50 each |
| Tue 29 Dec (settled) | BetRight | 1 | $148 | $148 | -$148 |
| **Tue 29 Dec (settled)** | **All opened accounts, on top of TAB** | **8** | **$693** | | **+$91** |
| Wed 30 Dec (8:43pm Mon, Pinjarra not open) | TAB | 7 | $1,103 | $1,103 | to come |
| Wed 30 Dec (8:43pm Mon, Pinjarra not open) | Sportsbet, Neds, Ladbrokes | 2 each | $343 each | $343 each | to come |
| Wed 30 Dec (8:43pm Mon, Pinjarra not open) | PointsBet, Unibet, Palmerbet | 1 each | $190 each | $190 each | to come |
| Wed 30 Dec (8:43pm Mon, Pinjarra not open) | Swiftbet, WishBet, PicnicBet, Crownbet, PuntX, PonyBet (Ipswich only so far) | 0 | $0 | $0 | too short |
| Wed 30 Dec (8:43pm Mon, Pinjarra not open) | the other opened accounts | not open yet | | | |
| Wed 30 Dec (8:43pm Mon, Pinjarra not open) | FatBet (account not opened) | 1 | $190 | $190 | to come |
| Wed 30 Dec (settled) | TAB | 6 | $1,033 | $1,033 | +$1,368 |
| Wed 30 Dec (settled) | Sportsbet, Neds, Ladbrokes | 2 each | $343 each | $343 each | -$343 each |
| Wed 30 Dec (settled) | PointsBet, Unibet, Betr, Palmerbet, EliteBet and five more | 1 each | $190 each | $190 each | -$190 each |
| **Wed 30 Dec (settled)** | **All opened accounts, on top of TAB** | **16** | **$2,929** | | **-$2,929** |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | TAB | 41 | $5,167 | $5,167 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Sportsbet | 13 | $1,369 | $1,369 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Neds, Ladbrokes | 9 each | $876 each | $876 each | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Unibet | 7 | $709 | $709 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | PointsBet | 5 | $552 | $552 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Betr | 5 | $533 | $533 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Crownbet | 2 | $400 | $400 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Palmerbet | 2 | $178 | $178 | to come |
| Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB) | Swiftbet, WishBet, PicnicBet | 1 each | $160 each | $160 each | to come |
| **Thu 31 Dec to Mon 4 Jan (5:30pm Wed, 127 of 136 races open at TAB)** | **All opened accounts, on top of TAB** | **55** | **$5,973** | | to come |
| Thu 31 Dec (settled) | TAB | 15 | $1,433 | $1,433 | -$656 |
| Thu 31 Dec (settled) | Sportsbet | 8 | $726 | $726 | -$60 |
| Thu 31 Dec (settled) | Unibet | 3 | $380 | $380 | +$264 |
| Thu 31 Dec (settled) | Neds, Ladbrokes | 3 each | $182 each | $182 each | -$182 each |
| Thu 31 Dec (settled) | PointsBet, Betr, Palmerbet | 1 each | $24 each | $24 each | -$24 each |
| Thu 31 Dec (settled) | EliteBet | 4 | $551 | $551 | +$226 |
| Thu 31 Dec (settled) | BetRight | 3 | $397 | $397 | +$358 |
| **Thu 31 Dec (settled)** | **All opened accounts, on top of TAB** | **27** | **$2,490** | | **+$352** |
| **Thu 31 Dec (corrected Sun 3 Jan, after estimated deductions)** | **All opened accounts, on top of TAB** | **27** | **$2,490** | | **-$442** |
| Fri 1 Jan (settled, before deductions) | TAB | 16 | $2,304 | $2,304 | +$6,164 |
| Fri 1 Jan (settled, before deductions) | Sportsbet | 9 | $1,106 | $1,106 | +$957 |
| Fri 1 Jan (settled, before deductions) | Unibet | 7 | $823 | $823 | +$1,091 |
| Fri 1 Jan (settled, before deductions) | PointsBet, Neds, Ladbrokes, Betr | 6 each | $642 each | $642 each | -$37 each |
| Fri 1 Jan (settled, before deductions) | Palmerbet | 4 | $404 | $404 | +$201 |
| Fri 1 Jan (settled, before deductions) | EliteBet, RealBookie | 4 each | $427 each | $427 each | -$427 each |
| Fri 1 Jan (settled, before deductions) | BetRight | 4 | $401 | $401 | -$401 |
| Fri 1 Jan (settled, before deductions) | Swiftbet, PicnicBet, Crownbet | 5 each | $587 each | $587 each | +$5, +$21, +$5 |
| Fri 1 Jan (settled, before deductions) | WishBet 1, Colossalbet 2, PuntX 5 | 8 | $875 | | +$697 |
| **Fri 1 Jan (settled, before deductions)** | **All opened accounts, on top of TAB** | **72** | **$8,077** | | **+$1,309** |
| **Fri 1 Jan (corrected Sun 3 Jan, after estimated deductions)** | **All opened accounts, on top of TAB** | **72** | **$8,077** | | **-$3,630** (Bobbiwaa alone had about 73c taken off; TAB +$3,650) |
| Sat 2 Jan (settled, after estimated deductions) | TAB | 29 | $3,415 | $3,415 | -$628 |
| Sat 2 Jan (settled, after estimated deductions) | Sportsbet | 17 | $1,352 | $1,352 | -$77 |
| Sat 2 Jan (settled, after estimated deductions) | Unibet | 11 | $1,119 | $1,119 | -$434 |
| Sat 2 Jan (settled, after estimated deductions) | Neds, Ladbrokes | 12 each | $1,548 each | $1,548 each | +$71 each |
| Sat 2 Jan (settled, after estimated deductions) | PointsBet | 12 | $1,464 | $1,464 | +$89 |
| Sat 2 Jan (settled, after estimated deductions) | Betr | 11 | $1,385 | $1,385 | +$197 |
| Sat 2 Jan (settled, after estimated deductions) | Palmerbet | 9 | $1,276 | $1,276 | +$395 |
| Sat 2 Jan (settled, after estimated deductions) | EliteBet | 8 | $872 | $872 | -$21 |
| Sat 2 Jan (settled, after estimated deductions) | BetRight | 6 | $598 | $598 | +$158 |
| Sat 2 Jan (settled, after estimated deductions) | Crownbet | 6 | $703 | $703 | +$148 |
| Sat 2 Jan (settled, after estimated deductions) | Swiftbet, PicnicBet | 5 each | $527 each | $527 each | +$324 each |
| Sat 2 Jan (settled, after estimated deductions) | WishBet 4, Colossalbet 4, RealBookie 5, PuntX 5 | 18 | $2,068 | | see total |
| **Sat 2 Jan (settled, after estimated deductions)** | **All opened accounts, on top of TAB** | **123** | **$13,949** | | **+$1,387** (before deductions +$9,244, nearly all Titan Punch, six scratchings) |
