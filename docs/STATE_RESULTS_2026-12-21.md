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

## Full recipe so far (6x ceiling, 2026)

| state | test model | full recipe | months up | holdout KL |
|---|---|---|---|---|
| QLD | +1,466u (+19.0%) | +1,689u (+23.1%) | 12/12 | 0.0843 |
| NT | +210u (+78.1%, 8 months) | +198u (+49.5%, 12 months) | 10/12 | 0.0688 |
| TAS | -17u (-3.9%) | +67u (+13.7%) | 7/12 | 0.0862 |

TAS is not proven: February alone made +107u and the second half lost 27u. NSW, SA and WA were still training.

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
