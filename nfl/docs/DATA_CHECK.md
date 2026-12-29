# NFL data check

Written by `python nfl/verify_data.py` on 2026-12-29 21:19 UTC. Every figure below is printed by that script; nothing is typed in by hand.

| Check | Count | Result |
|---|---|---|
| Games played, 2013 to 2026 (incl. playoffs) | 3,802 |  |
| ...with both teams' players in the table | 3,802 | 100.00% |
| Regular-season games per finished season | 256, 271, 272 | 256 to 2020, 272 from 2021 (2022: 271, one game cancelled) |
| Stat rows (QB/RB/WR/TE) with a pass, carry or target | 74,618 |  |
| ...matched to a snap count | 74,618 | 100.000% |
| Players who took snaps but have no stat row (added as true zeros) | 11,347 |  |
| NFL Next Gen Stats passing player-weeks, 2016 to 2026 | 6,008 | 100.00% found in the stats file |
| ...attempts equal to Next Gen's figure | 6,008 | 99.90% exact, 100.00% within 1 |
| ...completions equal to Next Gen's figure | 6,008 | 99.93% exact, 100.00% within 1 |
| ...passing_yards equal to Next Gen's figure | 6,008 | 99.73% exact, 99.85% within 1 |
| NFL Next Gen Stats receiving player-weeks, 2016 to 2026 | 14,587 | 100.00% found in the stats file |
| ...targets equal to Next Gen's figure | 14,587 | 99.90% exact, 100.00% within 1 |
| ...receptions equal to Next Gen's figure | 14,587 | 99.97% exact, 100.00% within 1 |
| ...receiving_yards equal to Next Gen's figure | 14,548 | 99.67% exact, 99.70% within 1 |
| NFL Next Gen Stats rushing player-weeks, 2016 to 2026 | 6,045 | 100.00% found in the stats file |
| ...carries equal to Next Gen's figure | 6,045 | 99.87% exact, 99.98% within 1 |
| ...rushing_yards equal to Next Gen's figure | 6,045 | 99.65% exact, 99.75% within 1 |
| Pro Football Reference carries, 2018 to 2026 | 20,304 | 99.98% exact, 100.00% within 1 |
| 2024 passing_yards rebuilt from play-by-play | 706 | 100.00% exact, 100.00% within 1 |
| 2024 rushing_yards rebuilt from play-by-play | 2,358 | 99.92% exact, 99.96% within 1 |
| 2024 receiving_yards rebuilt from play-by-play | 4,454 | 99.55% exact, 99.60% within 1 |
| 2024 receptions rebuilt from play-by-play | 4,454 | 100.00% exact, 100.00% within 1 |
| 2025 passing_yards rebuilt from play-by-play | 690 | 100.00% exact, 100.00% within 1 |
| 2025 rushing_yards rebuilt from play-by-play | 2,355 | 99.96% exact, 99.96% within 1 |
| 2025 receiving_yards rebuilt from play-by-play | 4,533 | 99.62% exact, 99.65% within 1 |
| 2025 receptions rebuilt from play-by-play | 4,533 | 100.00% exact, 100.00% within 1 |
| 2026 passing_yards rebuilt from play-by-play | 573 | 100.00% exact, 100.00% within 1 |
| 2026 rushing_yards rebuilt from play-by-play | 1,924 | 99.95% exact, 100.00% within 1 |
| 2026 receiving_yards rebuilt from play-by-play | 3,829 | 99.63% exact, 99.66% within 1 |
| 2026 receptions rebuilt from play-by-play | 3,829 | 100.00% exact, 100.00% within 1 |
| Injury report rows per season (one per player per week, final status) | 5,070 to 6,215 | 2013.0 to 2026.0; current season through week 16 |
| Game-day inactives per season (weekly roster status INA) | 2,966 to 3,611 | 2013 to 2026 |
| Latest data: season 2026 | through week 16 | 240 games |
