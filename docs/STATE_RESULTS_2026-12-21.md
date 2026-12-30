# Every state on its own model: results to 21 Dec 2026

Backtests only, never live money. Each state's model is trained on its own races and nothing else. Totals only.
How to rerun any of it is at the bottom.

## What the numbers are

- **Test model**: stage-1 trees (3 seeds, 4000 rounds), walk-forward: each window of 2026 is priced by a model trained
  only on that state's races before it. NT and TAS are retrained on the first of each month (too few races for four
  windows). A conservative stand-in for the live recipe.
- **Full recipe**: the live Victorian recipe (`retrain.sh`) run on the state, saved as `challenger-STATE` on the
  `models` branch. Its prices are out of fold over five date blocks: no race prices itself, but the models did train on
  later races, so it reads a little kinder than walk-forward.
- **Betting**: at the opening price, 16% off winners, `statelab.bets`. "Yardstick" is edge x0.95, rated $1.60 to $15.
  The live Victorian ceiling is 6x (12 Nov 2026); the first tables of the day used the older 3x.
- **Honest check**: a rule picked on one half of the year is scored on the other half, both ways.

## Open-price rule, 2026, 6x ceiling, test models

| state | bets | staked | profit | ROI | at $50 | months up |
|---|---|---|---|---|---|---|
| NSW | 5,868 | 13,732u | +5,160u | +37.6% | +$258,005 | 12/12 |
| VIC | 4,362 | 9,150u | +4,125u | +45.1% | +$206,235 | 12/12 |
| QLD | 3,819 | 7,732u | +1,466u | +19.0% | +$73,320 | 10/12 |
| WA | 1,542 | 3,314u | +930u | +28.1% | +$46,510 | 12/12 |
| NT | 138 | 269u | +210u | +78.1% | +$10,520 | 8/8 |
| SA | 1,037 | 1,818u | +84u | +4.6% | +$4,200 | 7/12 |
| TAS | 199 | 424u | -17u | -3.9% | -$830 | 5/11 |
| all | 16,965 | 36,440u | +11,959u | +32.8% | +$597,960 | every month up |

Under the 3x ceiling the same table totalled +9,666u at +27.8%.

## Full recipe (6x ceiling, 2026)

| state | test model | full recipe, yardstick | full recipe, its own rule | months up | holdout KL |
|---|---|---|---|---|---|
| NSW | +5,160u (+37.6%) | +5,570u (+41.6%), 5,818 bets | edge x1.0: +5,540u (+45.6%), 5,030 bets | 12/12 | 0.0840 |
| QLD | +1,466u (+19.0%) | +1,689u (+23.1%) | edge x1.0: +1,730u (+26.8%), 3,094 bets | 12/12 | 0.0843 |
| WA | +930u (+28.1%) | +1,048u (+33.0%) | edge x1.0: +1,068u (+39.9%), 1,198 bets | 12/12 | 0.0784 |
| SA | +84u (+4.6%) | +111u (+6.4%) | no Morphettville, rated to $10: +250u (+24.8%), 495 bets | 8/12 | 0.0891 |
| NT | +210u (+78.1%, 8 months) | +198u (+49.5%) | edge x1.1: +243u (+112%), 100 bets | 9/12 | 0.0688 |
| TAS | -17u (-3.9%) | +67u (+13.7%) | nothing held | 7/12 | 0.0862 |

- QLD and WA: in the half-against-half check the yardstick did as well as the picked rule, so edge x1.0 is a trim, not
  a discovery.
- SA: the no-Morphettville rule was found on the test versions and held on the full recipe, a different model on the
  same races: up in all four windows (+53 / +90 / +105 / +2), lost in 1.9% of race-day resamples against 21% for
  every track. October lost 68u across all SA tracks.
- TAS is not proven: February alone made +107u, the second half lost 27u, and it loses in about a quarter of
  resamples.
- NSW's full recipe landed 21 Dec about 11:30am (trained to 20 Dec): every month of 2026 up, +2,916u and +2,654u by
  half. A tighter edge trades profit for return: x1.1 +5,111u (+52.2%), x1.2 +4,825u (+63.1%).
- All seven states on the full recipe, yardstick rule, 6x: 16,658 bets, 35,408u staked, +13,063u (+36.9%).

## Each state's own rule (test models)

- **NSW**: edge x1.0 under 6x made +5,216u at +41.9%, 12/12 months. Passed the honest check.
- **VIC**: edge x1.0 under 6x made +4,192u at +50%, best on both halves. The live rule is not changed by this.
- **QLD**: edge x1.1, 15 busiest tracks made about +1,600u at +32%, 11/12 months. Bets where the open was 1.3 to 1.6x
  our price made +3.6%; 1.6x and over made +27% to +37% in both halves.
- **WA**: edge x1.1 under 6x made +931u at +43%, 12/12 months. Passed the honest check.
- **NT**: no rule beat the yardstick by more than noise (138 bets).
- **SA**: the loss is Morphettville and Morphettville Parks (-44u at -7%, 4/12 months, both model versions). The
  opening book there is 120% against 131% at the country tracks and the model is least accurate there (KL 0.102
  against 0.093). On the two SA test versions averaged: no Morphettville, rated $10 or under made +249u at +26% (434
  bets, +128u / +120u by half, 10/12 months); with edge x1.1 as well, +280u at +40% (292 bets, +147u / +133u, up in
  all four windows, lost in 0.7% of race-day resamples). Passed the honest check both ways. Three dials on about
  1,000 bets: to be confirmed on the full-recipe SA model.
- **TAS**: nothing has held on the open-price side.

## What did not help

- **Inputs built over every state's races** (a horse's, jockey's and trainer's record followed across borders, model
  still trained on the one state): no gain in VIC, NSW, QLD, WA, SA, NT or TAS.
- **Model settings**: ten or eleven settings screened in QLD, SA, TAS and NT; none beat the standard one beyond noise.
- **Retraining every month** instead of four times a year: no gain in QLD.
- **Training SA longer with more seeds** (5 seeds, 8000 rounds against 3 and 4000): KL 0.0971 to 0.0966, nothing.

## Betfair SP rules (the ten in track_rules.py), 2026, 1u at BSP, 8% commission

| state | bets | all ten rules |
|---|---|---|
| VIC | 10,216 | +956u |
| SA | 3,995 | +158u |
| NT | 661 | +34u |
| WA | 4,966 | -141u |
| TAS | 960 | -191u |
| QLD | 8,476 | -505u |
| NSW | 12,338 | -596u |

The rules were found on Victorian races and they hold there (live tracker +284u since 9 Oct). They do not carry to the
other states as they stand. One did: back the BSP favourite at $4 to $7 when our price is 1.6x BSP or more, up in six
states and level in Tasmania (+101u on 694 bets).

Each state's own search (`t_state_bsp_scan.py`, a few hundred candidates, rules found on one half scored on the
other): failed in QLD and WA, about level in SA, mixed in VIC, passed in TAS and NT. In TAS the lays at $15 to $25
(drifters, or BSP 1.25x our price or more) made about +100u on 260 to 370 bets and were up in both halves.

## Rerunning

`fk state lab` workflow (dataset branch, tag, command line). Scripts in `research/form_gbm`:
`t_state_walk.py` (walk-forward, saves prices), `t_state_rules.py` (rule grid, honest check, month tables),
`t_state_break.py` (where the profit sits), `t_state_tune.py` (settings), `t_state_bsp.py` (the ten Betfair rules),
`t_state_bsp_scan.py` (a state's own Betfair search), `merge_states.py` (several states in one file).
`fk retrain` with `state` and `dataset` trains a state's full recipe from its exported dataset branch.

## The edge with the luck taken out (full recipe, 2026, 6x ceiling; t_state_clv.py)

"Profit BSP expects" is what the same bets would make if every horse won as often as its Betfair SP says.

| state | bets | beat BSP | open / BSP | actual profit | profit BSP expects | first half | second half |
|---|---|---|---|---|---|---|---|
| VIC | 4,252 | 78% | 1.45x | +4,381u | +3,792u | +1,486u | +2,306u |
| NSW | 5,818 | 78% | 1.43x | +5,570u | +5,614u | +2,554u | +3,060u |
| QLD | 3,666 | 67% | 1.25x | +1,689u | +1,939u | +648u | +1,291u |
| WA | 1,477 | 70% | 1.23x | +1,048u | +620u | +330u | +290u |
| NT | 195 | 69% | 1.31x | +198u | +98u | +43u | +55u |
| SA | 1,014 | 72% | 1.26x | +111u | +360u | +208u | +153u |
| SA, Morphettville | 336 | 67% | 1.16x | -70u | +69u | +32u | +37u |
| SA, other tracks | 678 | 75% | 1.32x | +182u | +291u | +176u | +116u |
| TAS | 236 | 69% | 1.21x | +67u | +76u | +41u | +35u |

- Across the seven states the two columns agree (+13,064u actual, +12,499u expected), so the measure is sound.
- SA beats Betfair SP as often as QLD and WA. Its 2026 result ran about 250u under what its prices earned.
- TAS is up on this measure in both halves; it is small (236 bets a year), not broken.
- Leaning SA's or Tasmania's chance toward the open (Victoria's metro fix, t_state_lean.py) did not help: Morphettville
  loses at every lean, and Tasmania's second half does not improve.

## Betfair SP rules on the full-recipe prices (Jul 2025 to Dec 2026, 1u at BSP, 8% commission)

Each state's own search (t_state_bsp_scan.py), with the honest check (rules picked on one part, scored on the other):
- NT passed both ways. Best: lay $15-$25 when BSP is 1.25x our price or more, +164u on 351 bets, 14/18 months.
- TAS passed one way. Lay $15-$25 drifters (2x from the open) +142u on 326 bets, 14/18 months: the same rule the test
  model found, so it has now shown up on two versions of the model.
- SA passed one way. Back $12-$15 when our price is 1.5x BSP or more, +148u on 215 bets, 13/18 months.
- VIC: the search as a whole fails, but one lay stands out: $25-$40 when our price is 2x BSP or more, +128u on 167
  bets, 17/18 months.
- NSW, QLD, WA: nothing holds. Fewer rules were up in both parts than luck alone would give.
- The ten tracked rules, all ten together: VIC +195u, SA +1u, TAS -100u, NT -196u, WA -605u, QLD -1,039u, NSW -962u.

## Betfair SP rules, 2026 only (corrected 21 Dec, founder: "I just don't think this is right")

The table above ran from Jul 2025, and the five rules that use the opening price are only comparable from Jan 2026,
when Form King's open changed. The data itself checks out in every state: every runner has an open and a BSP, the
open's book is 113% to 131%, and our prices sum to 1 in each race. `FK_FROM=2026-01-01` on `t_state_bsp.py` and
`t_state_bsp_scan.py` gives the 2026-only view.

The ten Victorian rules, 2026 only (Jan to 2 Jun / 3 Jun to Dec / total):

| State | Bets | Jan to 2 Jun | 3 Jun to Dec | 2026 | At $50 |
|---|---|---|---|---|---|
| VIC | 10,070 | +94u | +725u | +818u | +$40,900 |
| SA | 3,874 | -41u | +275u | +234u | +$11,700 |
| NT | 901 | -24u | -107u | -131u | -$6,550 |
| TAS | 1,125 | -53u | -145u | -198u | -$9,900 |
| WA | 4,941 | +146u | -415u | -268u | -$13,400 |
| NSW | 12,245 | +335u | -715u | -380u | -$19,000 |
| QLD | 8,333 | -516u | +48u | -468u | -$23,400 |

Why Victoria's ten do not carry: they were found on Victorian races, and Betfair prices those moves in properly
elsewhere. Back $4-$7 firmers won 248 against 210 Betfair expected in Victoria, 272 against 269 in NSW. $25-$40
drifters won 33 against 47 expected in Victoria, 52 against 54 in NSW.

Each state's own search, 2026 only (rules picked on one part, scored on the other):
- SA passes both ways (+313u and +250u on the other part). Best: back $12-$15 when our price is 1.5x BSP or more,
  +143u on 142 bets, 10/12 months; lay $12-$15 when BSP is 1.25x our price or more, +96u on 382 bets.
- NT passes both ways (+52u, +28u). Best: lay $15-$25 when BSP is 1.25x our price or more, +115u on 225 bets, 9/12.
- TAS passes one way (+72u, +4u). Best: lay $15-$25 drifted 1.5x from the open, +115u on 358 bets.
- WA fails the check as a whole; stand-outs: lay $25-$40 when our price is 1.25x BSP or more, +171u on 341 bets,
  10/12 months; back $8-$12 when our price is 1.5x BSP or more, +102u on 367 bets, 10/12.
- QLD fails as a whole; stand-out: lay $8-$12 when BSP is 1.5x our price or more, +128u on 632 bets, 9/12.
- NSW fails; nothing stands out (lay $12-$15 drifted 1.25x from the open, +126u on 1,474 bets, 8/12).
- VIC passes one way; lay $25-$40 drifted 2x from the open +375u on 1,459 bets.

## Betfair SP rules, the wider search (21 Dec, founder: "keep trying rules for ALL states")

`t_state_bsp_scan2.py`: about 2,000 candidates a state (a BSP band, a condition on our price or the market move or
both together, and a second filter: market rank, our top pick, field size, distance, metro, Saturday). 2026 only, in
three parts (Jan-Apr, May-Aug, Sep-Dec). Score = winners against what Betfair SP expects.

The search as a whole (rules picked on two parts, scored on the third, all three ways): TAS +0.046u a bet, VIC
-0.009u, WA -0.020u, SA -0.036u, NSW -0.082u, NT -0.092u, QLD -0.140u. Commission alone costs about 0.08u a bet, so
only Tasmania's picks carried as a group. Single rules that were up in all three parts (bets, 2026 profit, winners
against Betfair's expected):

| State | Rule | Bets | 2026 | Won (expected) |
|---|---|---|---|---|
| NSW | Back $25-$40, drifted 1.25x and BSP 1.25x our price or more, metro | 397 | +370u | 26 (12.8) |
| NSW | Back $8-$12, drifted 1.25x and BSP 1.25x our price or more, 4th or longer in the market | 731 | +133u | 93 (72.6) |
| QLD | Lay $8-$12, BSP 1.5x our price or more, not Saturday (also +22u in Jul-Dec 2025) | 362 | +130u | 22 (37.3) |
| QLD | Back $15-$25, drifted 1.25x and BSP 1.25x our price or more, fields of 8 or fewer | 408 | +177u | 35 (22.0) |
| WA | Back $8-$12, our price 1.25x BSP or more, under 1200m (also +4u in Jul-Dec 2025) | 120 | +112u | 25 (12.4) |
| WA | Lay $25-$40, drifted 1.25x and our price 1.25x BSP or more | 195 | +153u | 1 (6.2) |
| SA | Back $12-$15, our price 1.5x BSP or more (also +5u in Jul-Dec 2025) | 142 | +143u | 23 (10.6) |
| SA | Back $15-$25, firmed 1.25x and our price 1.25x BSP or more | 113 | +94u | 13 (6.2) |
| TAS | Back $12-$15, drifted 1.25x and BSP 1.25x our price or more | 110 | +82u | 16 (8.3) |
| TAS | Lay $8-$12, drifted 1.25x from the open, fields of 8 or fewer | 129 | +82u | 4 (13.6) |
| NT | Lay $15-$25, drifted 1.25x and BSP 1.25x our price or more | 200 | +123u | 4 (10.7) |
| NT | Lay $8-$12, drifted 1.25x from the open, fields of 9 to 11 | 80 | +53u | 2 (8.2) |

These are the best of thousands, so some are luck. All of them are on the paper tracker (`track_rules_states.py`)
in every state, beside Victoria's ten and each state's first own rules: 29 rules in all.

## Staking and value check, every state (21 Dec 2026)

Each state's current full-recipe out-of-fold prices, 2026, the open-price rule at the 6x ceiling
(research/form_gbm/t_state_staking_check.py). "Expected" is profit Betfair SP expects at the prices taken.

| State | Bets | Profit | Expected | Winners / BSP expected | Our prices vs results |
|---|---|---|---|---|---|
| VIC | 4,252 | +4,381u | +3,792u | 766 / 740 | within 3% from $2 to $20 |
| NSW | 5,818 | +5,570u | +5,614u | 1,083 / 1,080 | within 3% from $2 to $50 |
| QLD | 3,666 | +1,689u | +1,939u | 551 / 554 | within 2% except $5-$8 (+7%) |
| WA | 1,477 | +1,048u | +620u | 261 / 241 | within 6% to $8, small sample above |
| SA | 1,014 | +111u | +360u | 126 / 142 | within 3% from $3 to $20 |
| TAS | 236 | +67u | +76u | 37 / 39 | small sample |
| NT | 195 | +198u | +98u | 37 / 33 | small sample |

- Every slice (by our price, by edge, by stake size) has positive expected profit in every state: the value is real.
- Bigger stakes go on better bets: expected ROI rises with stake size (VIC 37%, 40%, 44%, 46% across under 1u, 1-2u,
  2-4u, 4u+; QLD 12%, 22%, 29%, 34%).
- The thinnest slice everywhere is an open only 1.0-1.6x our price (expected ROI 3-17%).
- Horses we rate $15-$30, left out by the rule: expected VIC +146u on 382u, NSW +173u on 468u, QLD +35u on 391u,
  WA +23u, SA +31u, TAS +9u, NT +2u. A test of raising the $15 limit, not a change.
- SA ran 16 winners short of what Betfair SP expected: +111u made against +360u expected.

## The $15-$30 horses at TAB's first price (21 Dec 2026)

The same bets re-run at TAB's first price from Betwatch instead of Form King's average open (2026, races where every
runner has a TAB first price; research/form_gbm/t_state_tabfirst_check.py). In 2026 Form King's open and TAB's first
price are the same price for most runners (median ratio 1.00 in every state; VIC 78% identical), so the 2026 opens are
real TAB prices, not the soft back-filled opens that fooled the October test.

| State | $15-$30 at TAB first: bets, staked | profit | expected at Betfair SP | winners / expected |
|---|---|---|---|---|
| VIC | 880, 393u | +128u (+33%) | +155u (+39%) | 34 / 37.0 |
| NSW | 1,069, 483u | +249u (+52%) | +207u (+43%) | 44 / 45.4 |
| QLD | 681, 303u | -51u | +41u | 17 / 23.9 |
| WA | 202, 91u | +16u | +11u | 8 / 7.1 |
| SA | 188, 85u | -25u | +19u | 5 / 7.5 |
| TAS | 66, 28u | +28u | +11u | 3 / 2.8 |
| NT | 47, 22u | -22u | +2u | 0 / 1.7 |

Holds in VIC and NSW; thin elsewhere. Caveat: Betfair SP overrates long shots by about 5% in VIC at $20-$50, which
flatters "expected" here by a few points.

## Every bookie's first price, spread across bookies, and the minimum bet limit (21 Dec 2026)

t_books_parse.py + t_books_mbl_check.py: the bet rule re-run at TAB, Sportsbet, Ladbrokes and Neds first prices (Betwatch), 2026, current models. 'All four' = one bet at each bookie whose own first price qualifies. MBL cap = stake limited so a winner wins at most $1,000 (country) or $2,000 (metro) at $50 a unit. 9am = the same at each bookie's 9am price. Backtest, not live.

| state | TAB first | best of four, one bet | all four, MBL cap | 9am, all four, MBL cap |
|---|---|---|---|---|
| VIC | +4,556u | +5,066u | +8,676u | -1,941u |
| NSW | +5,973u | +7,308u | +14,026u | +421u |
| QLD | +1,750u | +1,970u | +3,173u | -698u |
| SA | +452u | +449u | +634u | -224u |
| WA | +478u | +579u | +1,496u | +275u |
| TAS | +19u | +59u | -110u | -358u |
| NT | +125u | +152u | +207u | -6u |
| Total | +13,353u | +15,583u | +28,102u | -2,531u |

Adding PointsBet, Unibet and Betr (seven bookies, one bet each, MBL cap; founder: Ladbrokes and Neds count as two under MBL): VIC +12,695u, NSW +21,718u, QLD +3,105u, SA +1,001u, WA +2,495u, TAS -319u, NT +193u; total +40,888u. Per bookie at its own first price, VIC/NSW: PointsBet +1,834u/+3,514u, Unibet +1,636u/+3,860u, Betr +1,497u/+2,660u.

Fourteen bookies (the seven majors plus TABtouch, Dabble, Palmerbet, Swiftbet, BetRight, PicnicBet, BetDeluxe, first prices from the 21 Dec re-pull), one bet each, MBL cap, each bookie on the races it priced in full (t_books_mbl_check14.py): VIC +18,520u, NSW +36,584u, QLD +5,707u, SA +1,273u, WA +5,439u, TAS -796u, NT +305u; total +67,032u. By bookie, all states: TAB +11,500u, Sportsbet +6,923u, TABtouch +6,354u, BetDeluxe +5,440u, Unibet +5,289u, PointsBet +5,204u, Neds +5,024u, Ladbrokes +5,005u, Palmerbet +3,964u, Betr +3,781u, Dabble +3,264u, BetRight +2,331u, Swiftbet +1,665u, PicnicBet +1,286u. Backtest, not live.

Founder decision, 21 Dec 2026: "start with tab make the most profit and then spread it out". TAB first; the other bookies (14-bookie backtest above) come later, funded from TAB's winnings.

When TAB's open misses (t_books_tab_missed.py, VIC/NSW/QLD 2026, 8 other bookies, MBL cap): another bookie's own open filling the same horse made +655u on 19,723u (+3%) when it opened within an hour of TAB and -365u on 8,342u (-4%) when later; TAB's own 9am price on those horses -12%. When TAB also filled: +39,162u on 145,924u (+27%). Founder, 21 Dec 2026: other bookies only on horses TAB's open filled; their job is to get more money on, not to find new bets.

## The TAB-led spread across every BetMatic bookmaker (21 Dec 2026)

t_books_parse_all.py (63 bookmakers from Betwatch --all) + t_books_follow_tab.py: TAB at its open as now; each other bookmaker BetMatic supports bets only the horses TAB's open filled, at its own first price, full stakes (no account restricted), $50 units, 2026. All 51 supported bookmakers, all states: TAB $694,988 + others $5,201,994 = $5,896,982 on $30.9M turnover. Keeping only the 28 bookmakers at +5% or better on VIC/NSW/QLD/SA/WA and none in TAS/NT: TAB $694,988 + others $5,625,357 = $6,320,345 on $24.0M turnover (VIC $1,927,499, NSW $3,147,023, QLD $639,868, SA $165,415, WA $433,470). The cut is chosen on the same year it is scored on, so it flatters. Noisy, Pulsebet, Surge, BetNation and BetDeluxe post identical prices (one platform). Backtest, not live. Founder, 21 Dec 2026: TAB only to start.

Same spread with EVERY account restricted to the minimum bet limit (t_books_follow_mbl.py): only VIC, NSW, QLD (the states where the limit covers the open); a winner wins at most $1,000 country / $2,000 metro ($1,000 metro at the small operators). TAB $524,192 + 28 others $3,823,294 = $4,347,486 (VIC $1,548,357, NSW $2,422,065, QLD $377,064) on $19.9M turnover.

## Overnight 21-22 Dec: each state's rule re-checked on its pooled model (2026, 6x ceiling)

The pooled models went live on paper today, and every state rule was picked on the old ones, so each was re-checked.
"BSP expects" is the profit the same bets make if every horse wins as often as its Betfair SP says.

| state | rule | bets | profit | BSP expects | expects, 1st half / 2nd half |
|---|---|---|---|---|---|
| NSW | yardstick | 5,760 | +5,630u (+42.7%) | +5,669u | +2,624u / +3,045u |
| NSW | rated to $30 | 6,829 | +5,861u (+42.8%) | +5,838u | +2,694u / +3,144u |
| QLD | yardstick | 3,617 | +1,800u (+25.0%) | +2,019u | +667u / +1,352u |
| QLD | edge x1.1, 15 busiest tracks | 2,033 | +1,596u (+35.1%) | +1,976u | +712u / +1,264u |
| WA | yardstick | 1,461 | +958u (+30.9%) | +652u | +351u / +301u |
| WA | edge x1.0 | 1,213 | +1,051u (+38.9%) | +664u | +354u / +310u |
| SA | yardstick | 962 | +396u (+23.1%) | +434u | +234u / +199u |
| SA | no Morphettville, rated to $10 (the rule on the sheet) | 471 | +420u (+41.2%) | +309u | +179u / +130u |
| NT | yardstick | 195 | +170u (+43.0%) | +103u | +40u / +63u |
| TAS | yardstick | 225 | +78u (+16.5%) | +105u | +52u / +53u |

- **SA's Morphettville rule no longer earns its place.** On the pooled model the plain rule expects +434u against +309u
  for the rule, lower in both halves. Pooling fixed what the rule was working around: the model is no longer worst at
  Morphettville. Recommendation for the founder: drop it from SA's sheet (states_day.py).
- Everywhere else the plain yardstick is as good as any filter on expected profit; the filters only raise the ROI.

## Overnight: the old own-state model blended with the pooled one

Blending the two (log-average, 80% pooled) moves KL to BSP by 0.0003 to 0.0028 and expected profit by -6u to +8u in
every state. Not worth the extra moving part: the pooled model alone stays.

## Overnight: how much to borrow (the lab runs of 21 Dec, walk-forward test models)

"tune" = a model trained on every state's races, then more trees fitted on the state's own races on top of it.

| state | own | pool 0.3 | tune 1 | BSP expects, own / pool 0.3 / tune 1 |
|---|---|---|---|---|
| NSW | KL 0.0955 | 0.0913 | 0.0902 | +5,284u / +5,401u / +5,481u |
| QLD | KL 0.0986 | 0.0928 | 0.0917 | +1,842u / +1,925u / +1,953u |
| WA | KL 0.0890 | 0.0823 | 0.0807 | +562u / +648u / +672u |

| SA | KL 0.0994 | 0.0863 | 0.0856 (tune 0.3: 0.0851) | profit +103u / +451u / +335u (tune 0.3: +372u) |
| TAS | KL 0.0901 | 0.0759 | 0.0729 (tune 0.3: 0.0723) | profit +1u / +14u / +23u |
| NT | KL 0.0787 | 0.0771 | 0.0707 (tune 0.3: 0.0704) | BSP expects +61u / +46u / +65u |

Tune is the closest to BSP of every version in all six states, and beats a plain pool share on expected profit in the
three big ones. The full-recipe retrain only knows a pool
share today; adding tune to it is the next model step for the other states if the founder wants it.

## Overnight: Victoria borrowing from the other states (walk-forward test models, 2026, 6x ceiling)

The live model trains on Victoria's races alone. The same test as the other states, scored on Victoria's races only:

| learns from | KL to BSP | bets | profit | 1st half | 2nd half | BSP expects |
|---|---|---|---|---|---|---|
| own (as live) | 0.0945 | 4,430 | +3,871u (+41.9%) | +1,680u | +2,191u | +3,614u |
| pool 0.3 | 0.0901 | 4,305 | +4,070u (+45.3%) | +1,871u | +2,199u | +3,701u |
| pool 1 | 0.0916 | 4,363 | +4,085u (+45.3%) | +1,871u | +2,214u | +3,620u |
| own + NSW at 0.3 | 0.0914 | 4,323 | +4,224u (+46.1%) | +1,952u | +2,272u | +3,698u |
| tune 0.3 | 0.0890 | 4,326 | +4,288u (+47.5%) | +1,942u | +2,346u | +3,760u |
| tune 1 | 0.0887 | 4,381 | +4,393u (+48.4%) | +2,049u | +2,344u | +3,746u |

- Tune is 6% closer to BSP than the live way of training, and makes +417u to +522u more (+11% to +13%), up in both
  halves. BSP expects +132u to +146u more (+4%): most of the extra profit is real edge, some is luck.
- Running overnight on the FULL recipe, both saved apart and never live: challenger-VIC-pool (pool 0.3) and
  challenger-VIC-pool-tune (pool 0.3 + tune, oof_trees.py TUNE_STATE). fk-retrain now lets Victoria run the pool test
  and refuses promote with it.
- To price live on a tuned model, the day pricer would also need the tune trees (train_all_f9.py and the pricer add a
  second booster). Not built: only worth doing if the full-recipe test wins.

## Victoria full recipe with borrowed races (overnight, 21-22 Dec)

The full recipe (challenger-VIC-pool, 30% of other states' races) against Victoria's live full recipe, Victoria's 2026 races, 6x cap.

| band | model | KL to BSP | bets | profit | ROI | first half | second half | BSP expects |
|---|---|---|---|---|---|---|---|---|
| to $15 | live | 0.0869 | 4252 | +4381u | +49.3% | +1964u | +2417u | +3792u |
| to $15 | borrowed | 0.0857 | 4255 | +4148u | +47.1% | +1763u | +2385u | +3827u |
| to $30 | live | 0.0869 | 5106 | +4527u | +48.8% | +2024u | +2503u | +3938u |
| to $30 | borrowed | 0.0857 | 5083 | +4352u | +47.5% | +1830u | +2521u | +3994u |

A little closer to BSP and +56u (1.4%) on what BSP expects, but 175u less actual profit, all of it in the first half. On the full recipe the gain the test models showed mostly disappears: Victoria already has the most races, so borrowing adds least here. Not worth changing the live model on this. The tuned version (challenger-VIC-pool-tune) is still training.

### Tuned version (challenger-VIC-pool-tune)

Borrowed races, then 1,000 more trees on Victoria's own races. Same test.

| band | model | KL to BSP | bets | profit | ROI | first half | second half | BSP expects |
|---|---|---|---|---|---|---|---|---|
| to $15 | live | 0.0869 | 4252 | +4381u | +49.3% | +1964u | +2417u | +3792u |
| to $15 | tuned | 0.0853 | 4248 | +4238u | +48.3% | +1788u | +2451u | +3836u |
| to $30 | live | 0.0869 | 5106 | +4527u | +48.8% | +2024u | +2503u | +3938u |
| to $30 | tuned | 0.0853 | 5093 | +4425u | +48.3% | +1867u | +2558u | +4004u |

Closest to BSP of the three, +66u (1.7%) on what BSP expects and up in the second half, but 102u behind the live model on actual profit. Better than plain borrowing, still too small a gain to change Victoria's live model. Pricing live on it would also need train_all_f9 and the day pricer to carry the tuning step, which they do not yet.

## QLD: raising its ROI (22 Dec, founder: "get QLD ROI higher and up to vic / nsw")

QLD-pool model, 2026, 6x cap. "Edge" is how far TAB's open must sit above the price we need (x0.95 is the rule every state uses now).

| rule | bets | profit | ROI | BSP-expected ROI | BSP-expected profit | H1 ROI | H2 ROI |
|---|---|---|---|---|---|---|---|
| to $15, edge x0.95 (now) | 3617 | +1800u | +25.0% | +28.1% | +2019u | +16.3% | +34.5% |
| to $15, edge x1.05 | 2627 | +1681u | +29.7% | +36.7% | +2077u | +18.1% | +42.3% |
| to $15, edge x1.1 | 2218 | +1565u | +31.8% | +40.9% | +2013u | +21.9% | +42.7% |
| to $15, edge x1.15 | 1928 | +1491u | +34.2% | +45.0% | +1961u | +27.1% | +42.1% |
| to $15, edge x1.2 | 1655 | +1358u | +36.1% | +50.3% | +1888u | +29.2% | +43.7% |
| to $15, edge x1.2, 10 busiest tracks | 1291 | +1271u | +42.0% | +53.8% | +1628u | +34.1% | +50.0% |
| to $30, edge x0.95 | 4437 | +1707u | +22.6% | +27.3% | +2063u | +13.8% | +32.4% |

- QLD's thin-edge bets (open under 1.1x the needed price) are worth about +2% at BSP: break-even work. Edge x1.05 drops them, lifts ROI 25% to 30% (BSP 28% to 37%) and keeps the expected profit.
- On the same rule Victoria returns 48.8% (BSP 42.5%) and NSW 42.8% (42.7%): the rule is not the cause (the QLD opens are wrong before mid-September, see "Why QLD paid less" below). Raising the edge lifts every state's ROI (VIC x1.1: 66%), so comparing QLD at x1.2 with VIC at x0.95 is not like for like.
- $15 to $30 adds nothing in QLD: horses we rate over $15 expect +6% to +16% at BSP.

### QLD set to edge x1.05 (founder, 22 Dec: "I want more profit so the 1.05x makes sense"), and the wet tracks

From 22 Dec, QLD's sheets need 1.05x at the open (FK_SHADE in betmatic_orders.py, set by price_state.sh); Wednesday's Ipswich sheet was rebuilt at 1.05 before TAB opened. Every other state stays at 0.95.

Going, 2026 (1 good, 2 soft, 3 heavy, 4 synthetic). **Corrected 22 Dec:** the first version of this table labelled 1-2 "dry" and 3-4 "wet", which was wrong. QLD at x1.05 to $15, VIC and NSW at x0.95 to $30.

| state | going | bets | ROI | BSP-expected ROI | wins the model expected / won / BSP expected |
|---|---|---|---|---|---|
| QLD | good | 1373 | +20.7% | +34.3% | 248 / 186 / 201 |
| QLD | soft | 944 | +23.5% | +34.6% | 173 / 133 / 140 |
| QLD | heavy | 231 | +95.8% | +57.3% | 44 / 46 / 38 |
| QLD | synthetic | 79 | +54.1% | +39.0% | 14 / 14 / 12 |
| VIC | good | 2340 | +51.5% | +37.7% | 401 / 378 / 359 |
| VIC | soft | 1431 | +43.9% | +39.7% | 236 / 218 / 216 |
| VIC | heavy | 1018 | +48.3% | +54.4% | 166 / 152 / 152 |
| VIC | synthetic | 317 | +52.5% | +52.7% | 53 / 52 / 50 |
| NSW | good | 3296 | +41.3% | +41.5% | 600 / 549 / 547 |
| NSW | soft | 2520 | +40.1% | +39.7% | 454 / 401 / 408 |
| NSW | heavy | 1013 | +55.0% | +54.2% | 178 / 163 / 164 |

- Heavy tracks expect more at BSP in every state. Soft is about the same as good.
- A smaller edge on soft or heavy tracks adds nothing in QLD (+1,953u to +2,054u BSP-expected against +2,077u). Leaning QLD's chance toward the price (weight 0.9/0.8/0.7) lifts ROI but lowers BSP-expected profit (+1,972u/+1,845u/+1,640u).

### Why QLD paid less: our record of its opens is wrong before mid-September (22 Dec)

**Found by the founder ("Tab is always first, I think there is a data problem"). This replaces two earlier explanations: "the model forgives weak form" and "TAB used to open QLD after everyone else". Both were wrong.**

At every QLD track except Eagle Farm, Doomben and the Gold Coast, the recorded "first" prices before mid-September are not opening prices. The market was already up when the record starts.

- A real TAB open sits about 0.14 from BSP and the bookies that follow it about 0.10 (NSW, Victoria, QLD metro, every period). At QLD's other tracks TAB's recorded first price was 0.068 and Sportsbet's 0.055.
- Even the earliest price recorded by any of about 49 bookies in those races was 0.060 from BSP. Somebody had to open soft, and that price is not in the record.
- From mid-September the same tracks read 0.153, with TAB first or level. QLD metro was right all year: TAB 52 minutes ahead of Sportsbet.
- Form King's opens at those tracks are too sharp in the same months, so switching source does not fix it.

TAB's first price, 2026, 6x cap, to $15:

| QLD tracks | races | edge x0.95: profit, ROI | BSP expected | edge x1.05: profit, ROI | BSP expected |
|---|---|---|---|---|---|
| metro, to 13 Sep | 674 | +816u, +46% | +847u, +48% | +692u, +48% | +843u, +58% |
| metro, since | 253 | +300u, +43% | +326u, +47% | +325u, +57% | +315u, +55% |
| other, to 13 Sep (BAD OPENS) | 1621 | +337u, +14% | +343u, +15% | +367u, +21% | +430u, +24% |
| other, since | 577 | +667u, +58% | +548u, +48% | +673u, +73% | +534u, +58% |
| **real opens only** | 1484 | **+1783u, +50%** | **+1720u, +48%** | **+1690u, +57%** | **+1692u, +57%** |

- On real opens QLD matches NSW (+46%, BSP +45%) and Victoria (+48%, BSP +44%) on the same rule.
- Every QLD total for 2026 in this file and in the month-by-month includes the bad opens, so it understates QLD.
- Edge x1.05 was chosen on the bad opens. On real opens it expects the same profit as x0.95 on 18% less staked.
- Other states: WA has TAB clearly first (24 min). In SA, TAS and NT all the bookies' records start within a couple of minutes of each other, so their first prices could be partly late too. Not shown either way.
- Any QLD opening-price test must use metro all year plus the other tracks from 14 September only.

### QLD drift forecast: tested, not adopted (22 Dec)

A forecast of each runner's drift from the open to BSP, fitted month by month on earlier dates only. "Steadiness" is BSP-expected profit over its standard deviation, which bet size cannot move.

| rule | steadiness | first half | second half |
|---|---|---|---|
| today, edge x1.05 | 5.80 | 3.40 | 4.82 |
| best with a QLD-only forecast | 6.08 | 3.67 | 4.89 |
| best with an all-states forecast | 5.98 | 3.49 | 4.95 |

About 5% at best, picked as the best of many settings, and next to nothing in the second half. Raw profit rises only because it stakes more. The first half used QLD's bad opens (above), so only the second half says much, and it shows almost no gain.

Founder's read (22 Dec): QLD's talent pool is spread wider, so a 65 rater is further from an 85 than in Victoria. Checked against Form King's benchmark and peak ratings: the model and BSP both price the gap to the top-rated horse correctly in QLD (winners per expected 0.95 to 1.08 in every gap band), and wins fall off with the gap at about the same rate as in Victoria and NSW.

## Tuned models, all six other states (22 Dec 2026)

Borrowed races, then 1,000 more trees on the state's own races, against the borrowed-only model then in use. 2026, edge x0.95 (QLD x1.05), 6x cap, NSW to $30, others to $15.

| state | KL to BSP: before / tuned | gain in standard errors | profit: before / tuned | BSP expects: before / tuned | decision |
|---|---|---|---|---|---|
| NSW | 0.0862 / 0.0860 | 1.5 | +5861u / +5966u | +5838u / +5853u | switched (tiny gain) |
| QLD | 0.0878 / 0.0873 | 2.7 | +1681u / +1678u | +2077u / +2007u | kept as is |
| SA | 0.0839 / 0.0829 | 3.6 | +396u / +353u | +434u / +439u | switched |
| WA | 0.0788 / 0.0779 | 4.3 | +958u / +959u | +652u / +683u | switched |
| TAS | 0.0731 / 0.0717 | 2.9 | +78u / +99u | +105u / +118u | switched |
| NT | 0.0681 / 0.0661 | 3.7 | +170u / +256u | +103u / +118u | switched |

QLD on real opens only (1,484 races, x1.05): BSP expects +1,692u before, +1,658u tuned. All paper. Meetings TAB had already opened keep the sheet they were priced on.

## WA, SA, TAS, NT: raising ROI (22 Dec 2026, founder: "should be enough data to get ROI up")

Tuned models, TAB's first price, three separate periods (Jul-Dec 2025, Jan-Jun 2026, Jul-Dec 2026), 6x cap, rated to $15. Tested: edge x0.85 to x1.4, rated-price bands, the ceiling, field size, distance, going, Saturday, track.

The one thing that holds in every state and every period: bets where the open is under 1.1x the price we need are worth about nothing at BSP (WA +0%, SA +4%, TAS +4%, NT -2%). Edge x1.05 drops them.

| state | edge | bets | profit (18 months) | ROI | BSP-expected profit | BSP-expected ROI |
|---|---|---|---|---|---|---|
| WA | x0.95 | 1617 | +508u | +15% | +547u | +16% |
| WA | x1.05 | 1038 | +725u | +31% | +565u | +24% |
| SA | x0.95 | 1454 | +543u | +21% | +643u | +25% |
| SA | x1.05 | 953 | +506u | +27% | +632u | +34% |
| TAS | x0.95 | 379 | +120u | +16% | +180u | +23% |
| TAS | x1.05 | 243 | +69u | +13% | +179u | +33% |
| NT | x0.95 | 333 | +284u | +42% | +172u | +26% |
| NT | x1.05 | 223 | +275u | +55% | +188u | +38% |

- 2026 only, the four together: +1,043u on 4,695u (22%) at x0.95; +1,114u on 3,246u (34%) at x1.05. BSP expects +902u and +927u.
- Bigger edges lift ROI further but cost profit: WA at x1.2 is 47% but BSP-expected profit falls from +547u to +468u.
- Nothing else held across the three periods: price bands, ceiling, field size, distance, going, day and track all move with luck.
- WA: TAB opens about 90 minutes after TABtouch there, so its WA open is a follower's price (0.103 from BSP against 0.146 in NSW). That caps WA below Victoria and NSW.
- Not applied yet: the four states stay at x0.95 until the founder says.

## 22 Dec 2026, 1:40pm: live in every state, and a two-meeting fault fixed
- Founder, 22 Dec: "We are live for every single state", then "send like you normally would". The other states' sheets are
  sent to BetMatic the same way Victoria's are ($50 a unit, at the open) once a TAB session is running. Before this they were paper.
- Fault: the state pricer priced a state's whole-day export for each meeting, so on the first two-meeting day (QLD, Sat 26 Dec)
  Eagle Farm's races 9 and 10 leaked into the Sunshine Coast sheet (24 orders, no saddlecloth numbers). price_state.sh now cuts
  each meeting's races out of the export first. The Sunshine Coast sheet had those 24 orders removed (75 orders left); prices
  for its own 8 races are unchanged because each race is normalised on its own.

## TAB and the 8 big bookmakers, re-run Sun 27 Dec 2026 (founder: "Give me backtest for TAB and the 8 big bookies" / "And since we've been live")
Top 3 rated a race, no metro cap, current state models, other bookmakers only on TAB-filled horses at their own first price, $50 a unit.
2026 (to mid December): $2,838,015 on $7,813,081, +36%; every month up; held to the MBL in VIC/NSW/QLD only, $2,151,383 on $6,604,245, +33%.
TAB $609,511 +47%, Sportsbet $336,927 +38%, BetDeluxe $293,927 +34%, PointsBet $285,422 +34%, Ladbrokes $278,321 +33%, Neds $277,398 +33%,
Unibet $274,398 +34%, Palmerbet $243,570 +36%, Betr $238,540 +32%. (t_big9_months_top3.py, t_big9_table.py; run states one at a time, memory.)
Since live (VIC 9 Oct, other states 23 Dec, to 26 Dec), the live record's own bets: TAB 393 bets, 815.58u, +797.85u, +98%. The other eight
694.0u on 1,991.7u, +35%: Neds +121.9u, Ladbrokes +121.5u, Sportsbet +117.1u, BetDeluxe +103.5u, Unibet +93.2u, PointsBet +88.6u,
Palmerbet +30.6u, Betr +17.6u. October's other-bookmaker figures rest on 90 of the 112 bets that could be rebuilt; BetDeluxe has no prices
for the other states. Only about a third of TAB's bets were still in price at another bookmaker. (t_big9_since_live.py.)

## TAB and the 8 big bookmakers since live, re-run Tue 29 Dec 2026 to Mon 28 Dec (founder: "Surely there's more than that we have on file since live")
TAB (the record): 417 bets, 95 won, 861.59u, +886.47u, +103%. The other eight at their own first prices, on TAB's opening bets still in price, paper: 2,074u, +734.8u, +35%:
Neds +130.4u, Ladbrokes +130.1u, Sportsbet +118.3u, BetDeluxe +103.5u, PointsBet +98.3u, Unibet +96.2u, Palmerbet +33.6u, Betr +24.4u.
Since 28 Nov: TAB +426.5u on 370.2u; the other eight +600.4u on 816.8u, +74%. October rests on 90 of its 112 bets. (t_big9_since_live.py; needs FK_SCRATCH.)
Smaller bookmakers (EliteBet, BetRight and the rest) have no history before Mon 28 Dec.

## Each state on its own Betfair rules only (31 Dec, founder: "What about the ones that if we went live we'd get for each state?")

`t_state_bsp_home.py`: 2026 to 20 Dec, 1u at BSP, 8% commission, a horse in two rules on the same side counted once.

| State | Bets | 2026 | Months up | Jul-Dec 2025 |
|---|---|---|---|---|
| VIC (the seven that hold) | 5,676 | +736u | 10/12 | -479u |
| NSW | 1,524 | +509u | 9/12 | +78u |
| QLD | 1,543 | +411u | 10/12 | -75u |
| SA | 747 | +382u | 11/12 | +18u |
| WA | 754 | +328u | 11/12 | -275u |
| TAS | 597 | +278u | 12/12 | +10u |
| NT | 453 | +235u | 11/12 | +57u |
| All | 11,294 | +2,879u | | -666u |

Chosen on these same races, from about 2,000 candidates a state, so most of this is hindsight. The search as a whole
only carried to unseen months in Tasmania. Live on paper to 30 Dec the states' own rules are -96.6u on 135 bets.
