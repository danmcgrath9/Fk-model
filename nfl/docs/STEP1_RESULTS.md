# Step 1 results: the projection

Written by `python nfl/project.py` on 2026-12-29 21:26 UTC. Data through season 2026 week 16. Every figure is printed by that script.

Miss = mean absolute error per player-game, in the stat's own units (yards, catches). Lower is better.

## Which projection is used (chosen on 2018-2020 only)

Average miss per player-game (mean absolute error). Final-injury-report view.

| Stat | volume x efficiency | direct | blend of the two | chosen |
|---|---|---|---|---|
| Passing yards | 63.22 | 63.38 | 62.97 | blend |
| Rushing yards | 25.60 | 25.55 | 25.47 | blend |
| Receiving yards | 26.03 | 26.10 | 26.02 | blend |
| Receptions | 1.82 | 1.82 | 1.82 | blend |

## Judged seasons, after the final injury report

| Season | Stat | Player-games | Model | Season avg | Last-5 avg |
|---|---|---|---|---|---|
| 2021 | Passing yards | 521 | 57.82 | 71.46 | 70.18 |
| 2021 | Rushing yards | 804 | 24.17 | 26.07 | 26.57 |
| 2021 | Receiving yards | 1,679 | 25.51 | 27.25 | 27.38 |
| 2021 | Receptions | 1,679 | 1.80 | 1.93 | 1.91 |
| 2022 | Passing yards | 526 | 55.17 | 63.77 | 66.32 |
| 2022 | Rushing yards | 844 | 25.77 | 28.33 | 28.53 |
| 2022 | Receiving yards | 1,641 | 25.30 | 27.63 | 27.41 |
| 2022 | Receptions | 1,641 | 1.82 | 1.98 | 1.96 |
| 2023 | Passing yards | 519 | 60.61 | 72.10 | 70.01 |
| 2023 | Rushing yards | 826 | 23.09 | 24.52 | 25.04 |
| 2023 | Receiving yards | 1,730 | 25.52 | 27.28 | 28.05 |
| 2023 | Receptions | 1,730 | 1.78 | 1.89 | 1.90 |
| 2024 | Passing yards | 496 | 59.82 | 70.08 | 68.02 |
| 2024 | Rushing yards | 843 | 25.01 | 26.27 | 26.21 |
| 2024 | Receiving yards | 1,585 | 25.46 | 27.09 | 27.46 |
| 2024 | Receptions | 1,585 | 1.81 | 1.91 | 1.92 |
| 2025 | Passing yards | 522 | 58.46 | 67.73 | 68.42 |
| 2025 | Rushing yards | 839 | 23.90 | 25.11 | 25.57 |
| 2025 | Receiving yards | 1,604 | 25.16 | 26.83 | 26.79 |
| 2025 | Receptions | 1,604 | 1.73 | 1.86 | 1.87 |
| 2026 | Passing yards | 454 | 57.17 | 71.23 | 69.12 |
| 2026 | Rushing yards | 738 | 24.44 | 26.26 | 26.36 |
| 2026 | Receiving yards | 1,444 | 25.51 | 27.41 | 27.33 |
| 2026 | Receptions | 1,444 | 1.74 | 1.88 | 1.85 |

Pooled over 2021-2026 (after the final injury report). Gain = the average's miss minus the model's; the range is 95%, resampling whole games.

| Stat | Player-games | Model | Season avg | Last-5 avg | Gain on season avg | Gain on last-5 avg | Seasons model beat both |
|---|---|---|---|---|---|---|---|
| Passing yards | 3,038 | 58.18 | 69.34 | 68.67 | +11.16 (+9.62 to +12.80) | +10.49 (+9.14 to +11.91) | 6 of 6 |
| Passing yards, established starters only (20+ attempts a game coming in) | 2,772 | 57.82 | 65.54 | 64.73 | +7.72 (+6.34 to +8.92) | +6.91 (+5.73 to +8.04) | 6 of 6 |
| Rushing yards | 4,894 | 24.40 | 26.10 | 26.39 | +1.69 (+1.35 to +2.08) | +1.98 (+1.63 to +2.37) | 6 of 6 |
| Receiving yards | 9,683 | 25.41 | 27.25 | 27.42 | +1.84 (+1.58 to +2.10) | +2.00 (+1.75 to +2.26) | 6 of 6 |
| Receptions | 9,683 | 1.78 | 1.91 | 1.90 | +0.13 (+0.11 to +0.15) | +0.12 (+0.11 to +0.14) | 6 of 6 |

## Judged seasons, after the inactive list (about 90 minutes before kick-off)

| Season | Stat | Player-games | Model | Season avg | Last-5 avg |
|---|---|---|---|---|---|
| 2021 | Passing yards | 521 | 58.22 | 71.46 | 70.18 |
| 2021 | Rushing yards | 804 | 24.20 | 26.07 | 26.57 |
| 2021 | Receiving yards | 1,679 | 25.58 | 27.25 | 27.38 |
| 2021 | Receptions | 1,679 | 1.80 | 1.93 | 1.91 |
| 2022 | Passing yards | 526 | 55.52 | 63.77 | 66.32 |
| 2022 | Rushing yards | 844 | 25.87 | 28.33 | 28.53 |
| 2022 | Receiving yards | 1,641 | 25.39 | 27.63 | 27.41 |
| 2022 | Receptions | 1,641 | 1.82 | 1.98 | 1.96 |
| 2023 | Passing yards | 519 | 60.62 | 72.10 | 70.01 |
| 2023 | Rushing yards | 826 | 23.15 | 24.52 | 25.04 |
| 2023 | Receiving yards | 1,730 | 25.54 | 27.28 | 28.05 |
| 2023 | Receptions | 1,730 | 1.77 | 1.89 | 1.90 |
| 2024 | Passing yards | 496 | 60.20 | 70.08 | 68.02 |
| 2024 | Rushing yards | 843 | 24.96 | 26.27 | 26.21 |
| 2024 | Receiving yards | 1,585 | 25.44 | 27.09 | 27.46 |
| 2024 | Receptions | 1,585 | 1.81 | 1.91 | 1.92 |
| 2025 | Passing yards | 522 | 58.48 | 67.73 | 68.42 |
| 2025 | Rushing yards | 839 | 23.83 | 25.11 | 25.57 |
| 2025 | Receiving yards | 1,604 | 25.20 | 26.83 | 26.79 |
| 2025 | Receptions | 1,604 | 1.73 | 1.86 | 1.87 |
| 2026 | Passing yards | 454 | 57.28 | 71.23 | 69.12 |
| 2026 | Rushing yards | 738 | 24.41 | 26.26 | 26.36 |
| 2026 | Receiving yards | 1,444 | 25.46 | 27.41 | 27.33 |
| 2026 | Receptions | 1,444 | 1.74 | 1.88 | 1.85 |

Pooled over 2021-2026 (after the inactive list (about 90 minutes before kick-off)). Gain = the average's miss minus the model's; the range is 95%, resampling whole games.

| Stat | Player-games | Model | Season avg | Last-5 avg | Gain on season avg | Gain on last-5 avg | Seasons model beat both |
|---|---|---|---|---|---|---|---|
| Passing yards | 3,038 | 58.39 | 69.34 | 68.67 | +10.95 (+9.42 to +12.57) | +10.28 (+8.94 to +11.67) | 6 of 6 |
| Passing yards, established starters only (20+ attempts a game coming in) | 2,772 | 58.09 | 65.54 | 64.73 | +7.44 (+6.07 to +8.64) | +6.63 (+5.47 to +7.75) | 6 of 6 |
| Rushing yards | 4,894 | 24.41 | 26.10 | 26.39 | +1.69 (+1.34 to +2.07) | +1.98 (+1.61 to +2.36) | 6 of 6 |
| Receiving yards | 9,683 | 25.44 | 27.25 | 27.42 | +1.81 (+1.56 to +2.08) | +1.98 (+1.71 to +2.22) | 6 of 6 |
| Receptions | 9,683 | 1.78 | 1.91 | 1.90 | +0.13 (+0.11 to +0.15) | +0.12 (+0.11 to +0.14) | 6 of 6 |

## What waiting for the inactive list is worth

Same player-games, 2021-2026: miss with the final injury report minus miss with the inactive list.

| Stat | Miss, injury report | Miss, inactive list | Gain from waiting (95% range) |
|---|---|---|---|
| Passing yards | 58.18 | 58.39 | -0.215 (-0.422 to -0.019) |
| Rushing yards | 24.40 | 24.41 | -0.006 (-0.058 to +0.047) |
| Receiving yards | 25.41 | 25.44 | -0.025 (-0.060 to +0.007) |
| Receptions | 1.78 | 1.78 | +0.000 (-0.002 to +0.003) |

## The snaps model on its own

Backs, receivers and tight ends averaging 15+ snaps coming in, 2021-2026, 26,489 player-games.

| Model | Season avg | Last-5 avg | Last game |
|---|---|---|---|
| 8.97 | 10.00 | 10.05 | 10.89 |

## Playoffs (not in the tables above)

Playoff games 2021-2026, final-injury-report view. Small samples: read the range, not the point.

| Stat | Player-games | Model | Season avg | Last-5 avg | Gain on the better average (95% range) |
|---|---|---|---|---|---|
| Passing yards | 130 | 55.86 | 55.78 | 63.36 | -0.09 (-4.28 to +4.14) |
| Rushing yards | 235 | 21.72 | 23.86 | 23.83 | +2.11 (+0.53 to +3.68) |
| Receiving yards | 437 | 26.90 | 28.05 | 29.06 | +1.15 (+0.22 to +2.08) |
| Receptions | 437 | 1.83 | 1.83 | 1.91 | -0.01 (-0.07 to +0.06) |
