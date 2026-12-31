# Back-test against Betfair SP

Fitted 2026-12-15 18:00 UTC over 5671 resulted races (56312 runners), 2025-07-01 to 2026-12-15. Out of sample = fitted on the first 3969 races by date, scored on the last 1702.

Each model is a conditional logit fitted to minimise the cross-entropy against a target: the BSP-implied chances, or ('@winners') the actual result. 'KL to BSP' is how far it sits from Betfair SP, the sharpest price anyone gets and so the stand-in for the truth. **The bar is not zero, it is the morning market**, which sits at 0.1476 out of sample: that is the price we bet into, so a model closer to BSP than it is has beaten the market it is betting against. 'log loss' is scored on the actual winners and 'top pick won' is the share of races the model's highest-rated runner won.

| model | KL to BSP (in / out) | vs the morning market | ridge | log loss vs winners (in / out) | top pick won (in / out) |
|---|---|---|---|---|---|
| bsp_itself | 0.0000 / 0.0000 | - | - | 1.7842 / 1.7847 | 34.7% / 34.9% |
| opening_market | 0.1216 / 0.1476 | the bar | - | 1.9134 / 1.9382 | 29.3% / 30.0% |
| neural_only | 0.2740 / 0.2773 | +0.1297 | 0.01 | 2.0679 / 2.0721 | 23.6% / 24.1% |
| kitchen_sink | 0.1799 / 0.1810 | +0.0334 | 1 | 1.9778 / 1.9684 | 27.1% / 28.1% |
| all_form_plus_open_market | 0.1142 / 0.1381 | BEATS IT | 1 | 1.9049 / 1.9238 | 29.8% / 30.7% |
| all_form_plus_open_market @winners | 0.1148 / 0.1385 | BEATS IT | 1 | 1.9042 / 1.9241 | 29.6% / 31.0% |
| market_plus_class | 0.1136 / 0.1374 | BEATS IT | 1 | 1.9056 / 1.9230 | 29.9% / 31.1% |
| market_plus_distance | 0.1136 / 0.1373 | BEATS IT | 1 | 1.9054 / 1.9231 | 29.8% / 31.2% |
| market_plus_speed | 0.1134 / 0.1374 | BEATS IT | 1 | 1.9055 / 1.9229 | 29.8% / 31.2% |
| market_plus_position | 0.1135 / 0.1372 | BEATS IT | 1 | 1.9057 / 1.9228 | 29.9% / 30.8% |
| market_plus_everything | 0.1131 / 0.1372 | BEATS IT | 1 | 1.9054 / 1.9227 | 29.7% / 31.3% |
| market_the_lot | 0.1131 / 0.1372 | BEATS IT | 1 | 1.9051 / 1.9225 | 29.6% / 31.3% |
| market_shaped | 0.1130 / 0.1374 | BEATS IT | 1 | 1.9047 / 1.9233 | 29.8% / 31.1% |
| market_shaped_all | 0.1125 / 0.1372 | BEATS IT | 1 | 1.9045 / 1.9229 | 29.7% / 31.3% |
| market_kitchen_sink | 0.1082 / 0.1301 | BEATS IT | 1 | 1.9009 / 1.9157 | 29.6% / 30.8% |
| market_kitchen_sink @winners | 0.1124 / 0.1349 | BEATS IT | 1 | 1.8959 / 1.9204 | 29.9% / 31.3% |
| market_plus_experience | 0.1130 / 0.1368 | BEATS IT | 1 | 1.9043 / 1.9231 | 29.8% / 30.8% |
| market_kitchen_sink_exp | 0.1077 / 0.1296 | BEATS IT | 1 | 1.9000 / 1.9158 | 29.7% / 30.8% |
| memory_plus_market | 0.1168 / 0.1421 | BEATS IT | 1 | 1.9081 / 1.9322 | 29.8% / 30.2% |
| market_plus_memory | 0.1115 / 0.1344 | BEATS IT | 1 | 1.9029 / 1.9210 | 30.0% / 30.9% |
| market_kitchen_sink_memory | 0.1063 / 0.1276 | BEATS IT | 1 | 1.8990 / 1.9135 | 29.4% / 30.8% |
| market_kitchen_sink_memory_intent **(deployed)** | 0.1051 / 0.1264 | BEATS IT | 1 | 1.8971 / 1.9129 | 29.9% / 30.3% |
| projection_sim | 0.3267 / 0.3329 | +0.1853 | - | 2.1107 / 2.1154 | 24.6% / 25.7% |

Deployed: **market_kitchen_sink_memory_intent**, the model closest to BSP out of sample, refitted on all 5671 races. It BEATS the morning market. The morning price is a legitimate input: we bet into it, so using it and landing closer to BSP than it does is exactly what beating the market means. EXP is the one thing barred, because Form King derives it from the market without saying which one and it scores like a figure that already knows the close. '@winners' marks a model fitted to the actual result rather than to the closing price.

## Coefficients of the deployed model

- neural_rel: +0.1148
- last_rel: +0.0271
- peak_rel: -0.0086
- peak12_rel: +0.0115
- wfa_rel: -0.0362
- wfa_best_rel: -0.0409
- ohr_rel: +0.0007
- dist_rel: +0.0203
- dist_win: +0.2266
- last_vs_lws: +0.0271
- best_vs_lws: +0.0461
- trend_slope: +0.0023
- starts_log: -0.0337
- last_dist_rel: -0.0015
- best_dist_rel: +0.0055
- dist_change: +0.0034
- speed_rel: +0.0038
- speed_best_rel: +0.0001
- finish_speed_rel: +0.0073
- last600_rel: -0.0042
- to600_rel: +0.0014
- settle_share: -0.0184
- pos800_share: -0.1686
- pos_gain: -0.1351
- late_gain: +0.1994
- early_pos: +0.1087
- early_x_tempo: -0.0350
- style_x_tempo: +0.0197
- map_vs_habit: -0.1477
- barrier_share: -0.0707
- days_log: -0.0362
- run_in_prep: -0.0046
- weight_rel: -0.0100
- wfa_diff: +0.0526
- beaten_3: +0.0003
- prize_log: -0.0032
- track_win: +0.3119
- going_win: +0.4667
- class_win: -0.0000
- td_win: +0.1251
- wet_win: +0.2186
- up_win: +0.1255
- jockey_win: +0.0230
- trainer_win: +0.0075
- jt_combo_win: +0.0000
- open_logit: +0.8570
- market_prob: -0.4742
- market_x_neural: -0.0493
- first_starter: +0.4741
- unrated: +0.0496
- trial_margin: -0.0079
- trialled_recently: +0.0178
- first_starter_x_market: +0.2481
- mkt_class: +0.0536
- beat_market: -0.2567
- beat_market_last: +0.0335
- field_strength: +0.0022
- strength_last: +0.0008
- trainer_only: +0.0197
- jockey_only: -0.0243
- apprentice_claim: -0.0609
- days_since_win_log: +0.0085
- dual_acceptor: +0.0195
- emergency: +0.1376

projection_sim parameters on the training races: recent_runs 4, decay 0.7, scope_bonus 1.0, trend_weight 0.0, shape_weight 0.0, late_weight 0.5, sd_floor 3.0, light_sd 1.5, sd_scale 3.0, unrated_gap 7.0, unrated_sd 3.0, neural_weight 15.0

Runners with no rated run (projected at the field mean less the unrated gap): 3969 of 56312.

Features, all relative within the race: neural_rel = Neural points / the race's top (top = 1); last_rel, peak_rel, peak12_rel = points below the race's best of the latest rated run (adjusted to today's weight), the open_logit = the log of the opening-market chance and market_prob the chance itself, carried together so the fit can bend the market's own curve (short prices are historically underbet and long ones overbet, and log-chance alone cannot correct that); market_x_neural = the market read against Neural. The move from the open to the price NOW is deliberately absent: a race pulled after it ran carries its FINAL price, so it would be reading the answer. career peak and the 12-month peak; speed_rel, speed_best_rel = points below the race's best of Form King's speed figure (100 = class par) read over the last 4 races newest-weighted, and of the best one; finish_speed_rel = the same over finishing speed (last 600 as a share of the run to the 600); last600_rel, to600_rel = the last 600m and the run to it against the class standard, in lengths; settle_share, pos800_share = where the horse settles and where it sits with 800m to run, as a share of its own field (0 = on the lead, 1 = last) read over its recent races and centred on today's field; pos_gain, late_gain = positions made up from settling and from the 400m to the post, on the same share; style_x_tempo = that settling share against the expected tempo, so a backmarker in a slow-run race reads negative; map_vs_habit = how far today's speedmap asks the horse to race from where it usually does; wfa_rel, wfa_best_rel = points below the best of the latest and the best WFA rating; ohr_rel = points below the top official handicap rating; dist_rel = points below the best mean rating of runs within 200m of today's trip; dist_win = the record at the distance as a shrunk win rate, against the race mean; last_vs_lws, best_vs_lws = the latest and the best rated run against the race's Likely Winning Standard (class); trend_slope = rating points per run over the last six runs; starts_log = log of career starts against the race mean (scope); open_logit = log of the opening-market chance (comparison only, never deployed, so Value keeps meaning disagreement with the market).

## Calibration of the deployed model

| rated chance | runners | mean rated | share that won |
|---|---|---|---|
| 0% to 5% | 21192 | 2.5% | 2.4% |
| 5% to 10% | 14076 | 7.3% | 7.2% |
| 10% to 20% | 13488 | 14.1% | 14.6% |
| 20% to 30% | 4878 | 24.2% | 24.2% |
| 30% to 50% | 2320 | 36.7% | 35.8% |
| 50% to 100% | 306 | 57.8% | 59.5% |

## The plans, replayed over 5671 races the fit never saw

Five blocks by date, each priced by a model fitted on the other four. Every bet is chosen against the OPENING market. The two profit columns are the SAME bets on two settlement bases: paid at Betfair SP, which is what betting into the jump gets you, and paid at Form King's AVERAGE OPENING price (avgOpen).

**Read the opening-price column as an upper bound, not a result.** avgOpen is an average of the first prices bookmakers put up, which nobody can take as a single bet, and it is the one price history holds. The live paper book bets at the price on the page when the morning run happens, which is later and sharper than the open, and there the value selections have drifted and lost (see the paper book). Profit is judged at Betfair SP here and at the struck price in the live book; this column only shows how much the open itself was beatable.

| plan | bets | winners | staked | at BSP: profit | return | at the average opening price: profit | return |
|---|---|---|---|---|---|---|---|
| top_pick | 5671 | 1705 | 5671.0 | -22.8 | -0.4% | -47.9 | -0.8% |
| value_flags | 1770 | 562 | 1770.0 | +18.8 | +1.1% | +390.1 | +22.0% |
| value_under_8 | 1752 | 561 | 1752.0 | +21.3 | +1.2% | +396.1 | +22.6% |
| top_pick_to_win_1 | 5654 | 1700 | 3339.3 | +573.2 | +17.2% | -466.4 | -14.0% |
| kelly_quarter | 12806 | 1840 | 9760.6 | +19.7 | +0.2% | +4477.3 | +45.9% |
| value_ev20 | 5328 | 830 | 5328.0 | +226.1 | +4.2% | +3345.7 | +62.8% |
| value_ev05 | 10287 | 1534 | 10287.0 | +203.7 | +2.0% | +3953.0 | +38.4% |
| value_ev10 | 8241 | 1243 | 8241.0 | +156.7 | +1.9% | +3752.3 | +45.5% |
| value_tiered | 10287 | 1534 | 23856.0 | +586.5 | +2.5% | +11050.9 | +46.3% |
| value_ev20_kelly | 5328 | 830 | 7162.3 | +63.3 | +0.9% | +4228.1 | +59.0% |

## Choosing the value rule: value_flags

gap = our chance beats the opening market's by more than the threshold in percentage points (the live rule is gap 0.05). ev = our chance times the average opening price is more than 1 plus the threshold. Each rule is picked on the OLDER 3 fifths of the racing by its return at Betfair SP (at least 30 bets), then shown on the NEWER two fifths it never saw. Returns are one unit a bet, before commission.

| rule | threshold | older: bets | at BSP | at avg opening price | newer: bets | at BSP | at avg opening price |
|---|---|---|---|---|---|---|---|
| gap | 0.02 | 4320 | -0.4% | +15.0% | 2679 | -5.5% | +14.3% |
| gap | 0.03 | 2639 | -3.8% | +16.7% | 1627 | -0.8% | +24.5% |
| gap (live) | 0.05 | 1099 | +1.4% | +21.8% | 661 | +0.1% | +23.5% |
| gap | 0.08 | 318 | -6.2% | +17.9% | 187 | -2.0% | +18.5% |
| gap | 0.10 | 133 | -10.8% | -3.1% | 78 | -12.7% | +8.2% |
| ev | 0.05 | 6602 | +0.2% | +34.8% | 4238 | +5.8% | +40.0% |
| ev | 0.10 | 5283 | +2.3% | +42.0% | 3396 | +4.6% | +46.9% |
| ev | 0.20 | 3392 | -1.0% | +55.7% | 2203 | +9.4% | +69.2% |
| ev | 0.30 | 2206 | +3.2% | +70.6% | 1424 | +18.0% | +84.5% |
| ev **(chosen)** | 0.50 | 1002 | +10.4% | +104.9% | 669 | +0.9% | +85.9% |

## Choosing the value rule: value_under_8

gap = our chance beats the opening market's by more than the threshold in percentage points (the live rule is gap 0.05). ev = our chance times the average opening price is more than 1 plus the threshold. Each rule is picked on the OLDER 3 fifths of the racing by its return at Betfair SP (at least 30 bets), then shown on the NEWER two fifths it never saw. Returns are one unit a bet, before commission.

| rule | threshold | older: bets | at BSP | at avg opening price | newer: bets | at BSP | at avg opening price |
|---|---|---|---|---|---|---|---|
| gap **(chosen)** | 0.02 | 3588 | +2.0% | +13.7% | 2228 | -2.5% | +12.7% |
| gap | 0.03 | 2450 | -3.4% | +15.0% | 1533 | -0.9% | +19.4% |
| gap (live) | 0.05 | 1089 | +0.9% | +21.9% | 652 | +1.5% | +25.2% |
| gap | 0.08 | 318 | -6.2% | +17.9% | 187 | -2.0% | +18.5% |
| gap | 0.10 | 133 | -10.8% | -3.1% | 78 | -12.7% | +8.2% |
| ev | 0.05 | 2948 | -2.9% | +29.6% | 1888 | +4.3% | +35.8% |
| ev | 0.10 | 2388 | -4.5% | +33.8% | 1541 | +3.1% | +39.2% |
| ev | 0.20 | 1538 | -7.1% | +41.5% | 1047 | +0.9% | +50.2% |
| ev | 0.30 | 1032 | -10.0% | +49.9% | 701 | -1.6% | +56.7% |
| ev | 0.50 | 495 | -12.2% | +72.0% | 340 | +6.6% | +80.5% |

## The strategy search: where, if anywhere, the bets make money

161 strategies: each betting rule (ev = our chance x the opening price must beat 1 by the threshold; gap = our chance must beat the market's by the threshold in points) crossed with a slice of the racing (price band, field size, first starters, metro or not). Every one is scored on the OLDER three fifths of the racing and then on the NEWER two fifths it never saw. One unit a bet, before commission. '±' is one standard error: a return inside about two of them is indistinguishable from luck. With this many tried, some look good on the older racing by chance alone, so only the newer column counts.

- Profitable at Betfair SP in BOTH halves: 51 of 161
- Profitable at the average opening price in BOTH halves: 149 of 161 (upper bound: an average, not a takeable price)
- Profitable at Betfair SP on the newer racing by more than two standard errors, and profitable on the older: 0
- Profitable at the average opening price on the newer racing by more than two standard errors, and on the older: 115


### Best twelve on the older racing at Betfair SP, and how they did on the newer

| rule | slice | older: bets | at BSP | at open | newer: bets | at BSP | at open |
|---|---|---|---|---|---|---|---|
| ev 0.35 | metro | 255 | +71.7% ±35.5% | +135.4% ±43.2% | 169 | +12.8% ±24.1% | +91.3% ±44.4% |
| ev 0.25 | metro | 440 | +48.4% ±24.9% | +93.4% ±28.5% | 278 | +3.0% ±18.0% | +61.4% ±30.7% |
| ev 0.50 | we rate $10+ | 395 | +38.8% ±29.0% | +147.7% ±48.9% | 254 | -6.7% ±26.0% | +86.7% ±49.2% |
| ev 0.20 | metro | 591 | +32.7% ±19.6% | +70.4% ±22.4% | 344 | -4.4% ±15.2% | +48.0% ±25.7% |
| gap 0.05 | price $8-16 | 100 | +31.8% ±34.5% | +60.8% ±36.2% | 56 | -10.8% ±32.6% | +49.1% ±46.4% |
| ev 0.50 | price $16+ | 466 | +31.6% ±24.9% | +154.2% ±43.3% | 293 | -7.3% ±23.0% | +97.7% ±44.8% |
| ev 0.35 | we rate $10+ | 768 | +24.9% ±19.9% | +106.8% ±30.4% | 464 | -0.3% ±19.3% | +117.0% ±42.3% |
| ev 0.35 | Saturdays | 269 | +18.8% ±24.5% | +96.9% ±40.5% | 123 | +26.5% ±28.3% | +131.9% ±58.1% |
| ev 0.35 | price $16+ | 790 | +18.5% ±19.1% | +110.2% ±30.0% | 479 | -3.5% ±18.5% | +122.7% ±41.5% |
| ev 0.15 | price $16+ | 1664 | +18.3% ±18.8% | +72.5% ±19.2% | 1053 | +17.9% ±21.2% | +84.3% ±25.6% |
| gap 0.05 | metro | 177 | +18.1% ±13.5% | +49.5% ±17.5% | 97 | +20.9% ±17.7% | +58.4% ±23.4% |
| ev 0.25 | Saturdays | 446 | +18.0% ±20.2% | +72.7% ±27.9% | 218 | -1.1% ±19.1% | +76.7% ±37.8% |

### Best twelve on the older racing at the opening price, and how they did on the newer

| rule | slice | older: bets | at BSP | at open | newer: bets | at BSP | at open |
|---|---|---|---|---|---|---|---|
| ev 0.50 | price $16+ | 466 | +31.6% ±24.9% | +154.2% ±43.3% | 293 | -7.3% ±23.0% | +97.7% ±44.8% |
| ev 0.50 | we rate $10+ | 395 | +38.8% ±29.0% | +147.7% ±48.9% | 254 | -6.7% ±26.0% | +86.7% ±49.2% |
| ev 0.50 | field <=8 | 490 | +14.6% ±15.9% | +140.9% ±34.6% | 329 | +4.4% ±16.2% | +77.3% ±26.7% |
| ev 0.35 | metro | 255 | +71.7% ±35.5% | +135.4% ±43.2% | 169 | +12.8% ±24.1% | +91.3% ±44.4% |
| ev 0.50 | weekdays | 858 | +16.8% ±14.3% | +115.3% ±23.8% | 607 | -1.2% ±13.2% | +84.9% ±23.9% |
| ev 0.35 | price $16+ | 790 | +18.5% ±19.1% | +110.2% ±30.0% | 479 | -3.5% ±18.5% | +122.7% ±41.5% |
| ev 0.50 | raced horses | 950 | +12.6% ±13.3% | +108.5% ±22.7% | 644 | +0.0% ±12.9% | +87.5% ±23.2% |
| ev 0.50 | country and provincial | 878 | +10.8% ±13.8% | +107.7% ±23.3% | 590 | +1.1% ±13.4% | +92.0% ±24.8% |
| ev 0.35 | we rate $10+ | 768 | +24.9% ±19.9% | +106.8% ±30.4% | 464 | -0.3% ±19.3% | +117.0% ±42.3% |
| ev 0.50 | all | 995 | +11.2% ±12.8% | +106.4% ±21.8% | 669 | +0.9% ±12.5% | +85.9% ±22.4% |
| ev 0.35 | field <=8 | 775 | +8.1% ±11.9% | +100.2% ±23.3% | 503 | +12.6% ±15.0% | +99.8% ±30.5% |
| ev 0.35 | Saturdays | 269 | +18.8% ±24.5% | +96.9% ±40.5% | 123 | +26.5% ±28.3% | +131.9% ±58.1% |

### Beating the morning price, ranked by how far clear of luck on the newer racing

| rule | slice | older: bets | at open | newer: bets | at open | at BSP | standard errors clear |
|---|---|---|---|---|---|---|---|
| ev 0.20 | all | 3385 | +56.0% | 2203 | +69.2% ±13.0% | +9.4% | 5.3 |
| ev 0.20 | raced horses | 3249 | +55.2% | 2132 | +70.6% ±13.4% | +10.0% | 5.3 |
| ev 0.15 | all | 4199 | +52.0% | 2754 | +56.3% ±10.9% | +6.6% | 5.2 |
| ev 0.15 | raced horses | 4039 | +51.5% | 2668 | +57.8% ±11.2% | +7.4% | 5.2 |
| ev 0.05 | raced horses | 6349 | +34.7% | 4107 | +41.2% ±8.0% | +6.6% | 5.1 |
| ev 0.05 | all | 6595 | +35.0% | 4238 | +40.0% ±7.8% | +5.8% | 5.1 |
| ev 0.10 | all | 5276 | +42.2% | 3396 | +46.9% ±9.2% | +4.6% | 5.1 |
| ev 0.10 | raced horses | 5071 | +41.8% | 3294 | +47.9% ±9.5% | +5.2% | 5.1 |
| ev 0.20 | weekdays | 2811 | +56.0% | 1922 | +72.1% ±14.3% | +12.7% | 5.0 |
| ev 0.05 | we rate $5-10 | 2038 | +31.0% | 1306 | +49.3% ±9.8% | +9.4% | 5.0 |
| ev 0.10 | weekdays | 4303 | +43.9% | 2903 | +51.4% ±10.3% | +8.8% | 5.0 |
| ev 0.10 | we rate $5-10 | 1629 | +35.2% | 1073 | +56.3% ±11.3% | +9.0% | 5.0 |
| ev 0.20 | country and provincial | 2794 | +53.0% | 1859 | +73.1% ±14.7% | +11.9% | 5.0 |
| ev 0.15 | country and provincial | 3433 | +52.3% | 2296 | +60.9% ±12.4% | +9.9% | 4.9 |
| ev 0.25 | all | 2757 | +63.2% | 1790 | +73.2% ±15.0% | +10.2% | 4.9 |
| ev 0.25 | raced horses | 2651 | +63.6% | 1728 | +74.7% ±15.4% | +10.6% | 4.8 |
| ev 0.05 | weekdays | 5295 | +39.0% | 3581 | +41.9% ±8.7% | +7.0% | 4.8 |
| ev 0.15 | weekdays | 3475 | +53.4% | 2390 | +57.7% ±11.9% | +8.9% | 4.8 |
| ev 0.10 | country and provincial | 4263 | +42.8% | 2789 | +50.9% ±10.6% | +6.7% | 4.8 |
| ev 0.05 | country and provincial | 5241 | +37.1% | 3454 | +42.7% ±8.9% | +6.5% | 4.8 |

## Should we skip apprentices? (founder, 31 Dec 2026)

2026 opening bets at TAB's first price, top 3 rated a race, current minimums, on the field TAB had at the open
(`research/form_gbm/t_apprentices.py`, run in scratch own/).

- SA, everything: 415 bets, 833u, +377u, +45%. Without apprentices: 309 bets, 626u, +295u, +47%. The apprentices: 106 bets, 206u, +83u, +40%.
- SA apprentices made +88u Jan to Jun and lost 5u Jul to Dec. Apprentices claiming 0 to 1.5kg: 38 bets, -29u. Claiming 2kg or more: 68 bets, +111u. Too few bets for a rule.
- All seven states: apprentices 1,054 bets, 1,974u, +825u, +42%. Only the NT lost (24 bets, -18u).
- Result: skipping them costs units in SA and moves the return by 2 points, inside the noise. No rule change.
