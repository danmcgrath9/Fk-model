# Bookie accounts to open

Written 21 Dec 2026. Updated the same night: TABtouch dropped (WA only, no Victorian accounts); opened and logged in from TAB down to RealBookie (Betr included); Colossalbet down still to open. **Start with TAB only.** The rest are opened and funded as you go. Nothing is sent to them until you say to spread out.

## How it works
- TAB takes the open bet first, the same as now.
- Each other bookie only bets horses that **TAB's open filled**. A horse TAB missed goes nowhere else.
- Same order sheet, sent by the follow-TAB watcher (betmatic/follow_tab.py) to each bookie's BetMatic session.

## CORRECTED 31 Dec 2026: the profit figures below are too high

The backtest priced each race on the horses that ran, but TAB's first price is quoted with every later scratching still in,
so it bet on value that was never there. Re-priced on the field at the open (research/form_gbm/t_open_field.py; emergencies
are not in a bookmaker's book and are left out), 1 Jan to 19 Dec 2026 at $50 a unit, all seven states:

| | Before | Corrected |
|---|---|---|
| TAB | 9,378 bets, $1,292,850 staked, $609,511 | 4,612 bets, $506,100 staked, **$305,873** (+60%) |
| Sportsbet, Neds, Ladbrokes, PointsBet, Unibet, Betr, Palmerbet together | 4.5x TAB's stake, $1,934,026 | 3.5x TAB's stake, **$710,147** (+40%) |

Check: the corrected price matches what our live Victorian sheets said at the open (median ratio 0.999 on 1,616 horses; it was
1.12 before), and November's corrected Victorian turnover is 259u against 277u live (691u before).

All 28 bookies on the corrected field (t_open_field_all28.py; TAB on the 5% lower minimums, the others on the old ones, live
big-overlay doubling on, scaled to 365 days, $50 a unit): TAB $425,000 (+63%), the seven above $904,000 (+41%), the other 20
$1,392,000 (+32%), all 28 $2,721,000 on $7.25M staked. Without the doubling: $335,000 / $726,000 / $1,049,000. The bookies outside TAB
returned 44% to June and 24% from July. First-starter and first-up rules are not in it. Replaces the $5.95M.

## Totals (2026 backtest, $50 units, uncapped)
- **28 accounts** (TAB plus 27)
- **$5.95M a year**: TAB $695k, the other 27 $5.25M. The real figure is probably nearer $5.5M, because this list keeps only bookies that tested well.
- With the MBL cap on (VIC/NSW/QLD): **$4.08M**
- **$241,000** to fund every account at $50 units. Double these figures at $100 units.
- TAS and NT: TAB only.

Tick off each account as it moves from **Opened** to **In BetMatic** to **Funded**.

| # | Bookie | Profit 2026 at $50 units | Return on stake | Fund with (at $50 units) | Over $5M? | Status | Notes |
|---|---|---|---|---|---|---|---|
| 0 | TAB | $694,988 | +42% | $17,000 | Over | Open, logged in; needs funding and the session started | Live now (VIC) |
| 1 | Sportsbet | $410,347 | +35% | $12,000 | Over | Opened, logged in | Session already in BetMatic ($0) |
| 2 | Noisy | $337,417 | +30% | $12,000 | Probably under | Opened, logged in | Same platform and prices as Noisy, Pulsebet, Surge, BetNation, BetDeluxe |
| 3 | Pulsebet | $337,288 | +30% | $12,000 | Probably under | Opened, logged in | Same platform and prices as Noisy, Pulsebet, Surge, BetNation, BetDeluxe |
| 4 | Surge | $336,714 | +30% | $12,000 | Probably under | Opened, logged in | Same platform and prices as Noisy, Pulsebet, Surge, BetNation, BetDeluxe |
| 5 | BetDeluxe | $336,546 | +30% | $12,000 | Over | Opened, logged in | Same platform and prices as Noisy, Pulsebet, Surge, BetNation, BetDeluxe |
| 6 | BetNation | $336,546 | +30% | $12,000 | Probably under | Opened, logged in | Same platform and prices as Noisy, Pulsebet, Surge, BetNation, BetDeluxe |
| 7 | PointsBet | $329,442 | +30% | $11,000 | Over | Opened, logged in |  |
| 8 | Neds | $321,327 | +30% | $11,000 | Over | Opened, logged in | Entain (same owner as Ladbrokes) |
| 9 | Ladbrokes | $320,199 | +30% | $11,000 | Over | Opened, logged in | Entain (same owner as Neds) |
| 10 | Unibet | $310,594 | +30% | $11,000 | Over | Opened, logged in |  |
| 11 | Betr | $272,899 | +28% | $10,000 | Over | Opened, logged in |  |
| 12 | Palmerbet | $263,051 | +30% | $9,000 | Over | Opened, logged in |  |
| 13 | EliteBet | $192,109 | +23% | $9,000 | Probably under | Opened, logged in |  |
| 14 | BetRight | $179,240 | +22% | $9,000 | Probably under | Opened, logged in |  |
| 15 | Swiftbet | $148,575 | +19% | $8,000 | Probably under | Opened, logged in |  |
| 16 | WishBet | $131,070 | +20% | $7,000 | Probably under | Opened, logged in |  |
| 17 | PicnicBet | $123,259 | +17% | $8,000 | Probably under | Opened, logged in |  |
| 18 | Crownbet | $94,859 | +16% | $6,000 | Probably under | Opened, logged in |  |
| 19 | RealBookie | $92,552 | +14% | $7,000 | Probably under | Opened, logged in |  |
| 20 | Colossalbet | $90,075 | +17% | $6,000 | Probably under | To open |  |
| 21 | PonyBet | $81,749 | +17% | $5,000 | Probably under | To open |  |
| 22 | Upcoz | $50,286 | +11% | $5,000 | Probably under | To open |  |
| 23 | PuntX | $43,173 | +9% | $5,000 | Probably under | To open |  |
| 24 | FatBet | $38,827 | +10% | $5,000 | Probably under | To open |  |
| 25 | Upyago | $33,964 | +7% | $5,000 | Probably under | To open |  |
| 26 | ChaseBet | $25,759 | +9% | $3,000 | Probably under | To open |  |
| 27 | Starsports | $12,385 | +24% | $1,000 | Probably under | To open |  |

## Status checklist
| Bookie | Opened | In BetMatic | Funded |
|---|---|---|---|
| TAB | [x] | [x] | [ ] |
| Sportsbet | [x] | [x] | [ ] |
| Noisy | [x] | [ ] | [ ] |
| Pulsebet | [x] | [ ] | [ ] |
| Surge | [x] | [ ] | [ ] |
| BetDeluxe | [x] | [ ] | [ ] |
| BetNation | [x] | [ ] | [ ] |
| PointsBet | [x] | [ ] | [ ] |
| Neds | [x] | [ ] | [ ] |
| Ladbrokes | [x] | [ ] | [ ] |
| Unibet | [x] | [ ] | [ ] |
| Betr | [x] | [ ] | [ ] |
| Palmerbet | [x] | [ ] | [ ] |
| EliteBet | [x] | [ ] | [ ] |
| BetRight | [x] | [ ] | [ ] |
| Swiftbet | [x] | [ ] | [ ] |
| WishBet | [x] | [ ] | [ ] |
| PicnicBet | [x] | [ ] | [ ] |
| Crownbet | [x] | [ ] | [ ] |
| RealBookie | [x] | [ ] | [ ] |
| Colossalbet | [ ] | [ ] | [ ] |
| PonyBet | [ ] | [ ] | [ ] |
| Upcoz | [ ] | [ ] | [ ] |
| PuntX | [ ] | [ ] | [ ] |
| FatBet | [ ] | [ ] | [ ] |
| Upyago | [ ] | [ ] | [ ] |
| ChaseBet | [ ] | [ ] | [ ] |
| Starsports | [ ] | [ ] | [ ] |

## Notes
- Noisy, Pulsebet, Surge, BetNation and BetDeluxe run on one platform with the same prices. Five accounts, one price.
- Ladbrokes and Neds are both owned by Entain.
- "Fund with" is about 1% of a year's turnover at that bookie, rounded up to the next $1,000.
- "Over $5M?" is a guess. No public list exists. A bookie under $5M turnover in NSW or QLD only has to lay $1,000 a race once it restricts you.

## Skip
- **TABtouch**: WA's tote, no accounts for Victorians.
- **Dabble and Picklebet**: BetMatic doesn't support them.
- **Bet365**: not on BetMatic (none of its 187 bookies), and Betwatch carries no Bet365 prices, so there is no backtest. Manual only (founder, 21 Dec: their prices are soft). Same rule: only horses TAB's open filled, only at or above the minimum price on the order.
- **23 bookies lost money** on the TAB-filled horses, including ReadyBet, BetEstate, VicBet, BaggyBet and RobWaterhouse.
