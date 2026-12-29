# Step 2 results: probabilities

Written by `python nfl/probs.py` on 2026-12-29 21:26 UTC. Every figure is printed by that script.

# Final-injury-report view

Regular-season player-games 2021-2026, each priced only from seasons before it. Stand-in line = the player's season average moved to the nearest .5 (NOT a bookmaker's line: it is only a place to test whether a stated chance comes true).

## Do the ranges hold what they say

| Stat | Player-games | Inside the 25%-75% range (should be 50%) | Inside the 10%-90% range (should be 80%) | Below the middle figure (should be 50%) |
|---|---|---|---|---|
| Passing yards | 3,038 | 50.8% | 80.5% | 50.7% |
| Rushing yards | 4,894 | 51.3% | 80.9% | 49.5% |
| Receiving yards | 9,682 | 50.0% | 82.8% | 50.3% |
| Receptions | 9,682 | 50.1% | 83.6% | 51.0% |

## Does a stated chance come true

Each row: bets the model gave that chance of going over the stand-in line, and how often they did. The range is 95% for the observed share.

### Passing yards

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 304 | 21.8% | 24.7% | 19.8% to 29.5% |
| 30% to 40% | 435 | 35.3% | 33.3% | 28.9% to 37.8% |
| 40% to 45% | 345 | 42.5% | 43.2% | 38.0% to 48.4% |
| 45% to 50% | 380 | 47.4% | 45.5% | 40.5% to 50.5% |
| 50% to 55% | 351 | 52.4% | 48.1% | 42.9% to 53.4% |
| 55% to 60% | 287 | 57.4% | 58.5% | 52.8% to 64.2% |
| 60% to 70% | 381 | 64.4% | 66.4% | 61.7% to 71.1% |
| 70% to 100% | 555 | 84.8% | 84.7% | 81.7% to 87.7% |

Brier score 0.2110 against 0.2493 for always quoting the overall over rate (52.7%); lower is better.

### Rushing yards

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 881 | 22.4% | 28.4% | 25.4% to 31.4% |
| 30% to 40% | 1,151 | 35.3% | 34.5% | 31.7% to 37.2% |
| 40% to 45% | 630 | 42.4% | 41.9% | 38.1% to 45.8% |
| 45% to 50% | 663 | 47.5% | 44.5% | 40.7% to 48.3% |
| 50% to 55% | 491 | 52.3% | 50.5% | 46.1% to 54.9% |
| 55% to 60% | 347 | 57.2% | 55.0% | 49.8% to 60.3% |
| 60% to 70% | 495 | 64.4% | 62.0% | 57.7% to 66.3% |
| 70% to 100% | 236 | 78.1% | 72.5% | 66.8% to 78.2% |

Brier score 0.2308 against 0.2456 for always quoting the overall over rate (43.4%); lower is better.

### Receiving yards

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 1,523 | 23.0% | 24.8% | 22.6% to 26.9% |
| 30% to 40% | 2,666 | 35.5% | 35.7% | 33.9% to 37.5% |
| 40% to 45% | 1,565 | 42.5% | 42.1% | 39.7% to 44.6% |
| 45% to 50% | 1,327 | 47.3% | 48.0% | 45.3% to 50.7% |
| 50% to 55% | 929 | 52.3% | 49.2% | 46.0% to 52.4% |
| 55% to 60% | 620 | 57.3% | 53.9% | 49.9% to 57.8% |
| 60% to 70% | 595 | 64.0% | 61.3% | 57.4% to 65.3% |
| 70% to 100% | 457 | 79.7% | 74.0% | 69.9% to 78.0% |

Brier score 0.2293 against 0.2444 for always quoting the overall over rate (42.5%); lower is better.

### Receptions

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 1,546 | 22.9% | 23.4% | 21.2% to 25.5% |
| 30% to 40% | 2,347 | 35.1% | 34.6% | 32.7% to 36.6% |
| 40% to 45% | 1,522 | 42.5% | 40.3% | 37.8% to 42.7% |
| 45% to 50% | 1,291 | 47.3% | 44.8% | 42.1% to 47.6% |
| 50% to 55% | 1,041 | 52.1% | 52.3% | 49.2% to 55.3% |
| 55% to 60% | 892 | 57.4% | 57.7% | 54.5% to 61.0% |
| 60% to 70% | 694 | 63.7% | 60.1% | 56.4% to 63.7% |
| 70% to 100% | 349 | 78.3% | 73.1% | 68.4% to 77.7% |

Brier score 0.2269 against 0.2441 for always quoting the overall over rate (42.3%); lower is better.

# Inactive-list view

Regular-season player-games 2021-2026, each priced only from seasons before it. Stand-in line = the player's season average moved to the nearest .5 (NOT a bookmaker's line: it is only a place to test whether a stated chance comes true).

## Do the ranges hold what they say

| Stat | Player-games | Inside the 25%-75% range (should be 50%) | Inside the 10%-90% range (should be 80%) | Below the middle figure (should be 50%) |
|---|---|---|---|---|
| Passing yards | 3,038 | 51.4% | 80.6% | 50.6% |
| Rushing yards | 4,894 | 51.3% | 81.0% | 49.4% |
| Receiving yards | 9,682 | 49.9% | 82.8% | 50.3% |
| Receptions | 9,682 | 50.3% | 83.2% | 50.5% |

## Does a stated chance come true

Each row: bets the model gave that chance of going over the stand-in line, and how often they did. The range is 95% for the observed share.

### Passing yards

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 293 | 22.0% | 24.9% | 20.0% to 29.9% |
| 30% to 40% | 423 | 35.3% | 36.2% | 31.6% to 40.7% |
| 40% to 45% | 339 | 42.5% | 37.5% | 32.3% to 42.6% |
| 45% to 50% | 397 | 47.3% | 45.6% | 40.7% to 50.5% |
| 50% to 55% | 338 | 52.4% | 50.0% | 44.7% to 55.3% |
| 55% to 60% | 313 | 57.4% | 57.8% | 52.4% to 63.3% |
| 60% to 70% | 373 | 64.3% | 64.6% | 59.8% to 69.5% |
| 70% to 100% | 562 | 84.5% | 84.9% | 81.9% to 87.8% |

Brier score 0.2114 against 0.2493 for always quoting the overall over rate (52.7%); lower is better.

### Rushing yards

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 859 | 22.2% | 27.5% | 24.5% to 30.5% |
| 30% to 40% | 1,138 | 35.4% | 35.4% | 32.6% to 38.2% |
| 40% to 45% | 663 | 42.4% | 40.7% | 37.0% to 44.5% |
| 45% to 50% | 627 | 47.5% | 47.8% | 43.9% to 51.8% |
| 50% to 55% | 504 | 52.4% | 48.2% | 43.9% to 52.6% |
| 55% to 60% | 374 | 57.4% | 51.6% | 46.5% to 56.7% |
| 60% to 70% | 478 | 64.5% | 62.6% | 58.2% to 66.9% |
| 70% to 100% | 251 | 77.6% | 71.3% | 65.7% to 76.9% |

Brier score 0.2312 against 0.2456 for always quoting the overall over rate (43.4%); lower is better.

### Receiving yards

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 1,509 | 22.9% | 24.9% | 22.7% to 27.0% |
| 30% to 40% | 2,609 | 35.4% | 34.7% | 32.9% to 36.6% |
| 40% to 45% | 1,627 | 42.5% | 43.0% | 40.6% to 45.4% |
| 45% to 50% | 1,336 | 47.4% | 49.0% | 46.3% to 51.6% |
| 50% to 55% | 899 | 52.3% | 47.7% | 44.5% to 51.0% |
| 55% to 60% | 658 | 57.3% | 54.9% | 51.1% to 58.7% |
| 60% to 70% | 587 | 64.0% | 61.2% | 57.2% to 65.1% |
| 70% to 100% | 457 | 79.8% | 73.1% | 69.0% to 77.2% |

Brier score 0.2295 against 0.2444 for always quoting the overall over rate (42.5%); lower is better.

### Receptions

| Model's chance of over | Player-games | Average stated | Went over | 95% range |
|---|---|---|---|---|
| 0% to 30% | 1,514 | 22.5% | 23.7% | 21.6% to 25.9% |
| 30% to 40% | 2,556 | 35.4% | 34.7% | 32.9% to 36.6% |
| 40% to 45% | 1,347 | 42.5% | 39.6% | 37.0% to 42.2% |
| 45% to 50% | 1,275 | 47.5% | 45.0% | 42.3% to 47.8% |
| 50% to 55% | 1,175 | 52.3% | 53.5% | 50.7% to 56.4% |
| 55% to 60% | 822 | 57.2% | 56.7% | 53.3% to 60.1% |
| 60% to 70% | 628 | 64.1% | 60.4% | 56.5% to 64.2% |
| 70% to 100% | 365 | 77.9% | 73.7% | 69.2% to 78.2% |

Brier score 0.2269 against 0.2441 for always quoting the overall over rate (42.3%); lower is better.

