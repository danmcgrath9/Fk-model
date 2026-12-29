# NFL player props (started 29 Dec 2026)

Passing yards, rushing yards, receiving yards and receptions. Separate from the racing code:
everything lives in `nfl/` and the `nfl-*` workflow. No Form King key, no BetMatic, no secrets,
no paid API. **Paper only. No bets. Nothing here has been tested against a bookmaker's line yet,
so nothing here is an edge.**

## Where it stands

| Step | What | Status |
|---|---|---|
| Data | nflverse release files 2013-2026: player stats, snap counts, schedule with spread and total, injury reports, weekly rosters (game-day inactives) | done, checked: `docs/DATA_CHECK.md` |
| 1. Projection | snaps x opportunities per snap x yield per opportunity, plus a direct model, walk-forward by season | done: `docs/STEP1_RESULTS.md` |
| 2. Probabilities | spread of outcomes taken from earlier out-of-sample projections, calibration checked | done: `docs/STEP2_RESULTS.md` |
| 3. Backtest against real lines, Benter blend, closing-line value | **not started: no prop prices exist in any free source.** Costed below, nothing bought |
| 4. Australian books vs US | not started: needs the same paid history (AU region), or OddsMatic recording going forward (paid, NFL coverage unconfirmed) |
| 5. Paper season | script, scorer and workflow built and tested; **the schedule is off** until the workflow file is on `main` |

## The data can be trusted

Run 29 Dec 2026, season 2026 through week 16 (240 games). Full table in `docs/DATA_CHECK.md`.

| Check | Result |
|---|---|
| Games played 2013-2026 with both teams' players in the table | 3,802 of 3,802 |
| Stat rows with a pass, carry or target matched to a snap count | 74,618 of 74,618 |
| Passing / receiving / rushing yards equal to the NFL's own Next Gen Stats figure (2016-2026) | 99.73% / 99.67% / 99.65% exact |
| Attempts, completions, targets, receptions, carries equal to Next Gen's | 99.87% to 99.97% exact |
| Carries equal to Pro Football Reference (2018-2026) | 99.98% exact |
| The four prop stats rebuilt from play-by-play, 2024-2026 | 99.55% to 100.00% exact |

Things found on the way, so nobody relearns them:
- **The 2012 snap-count file is published empty**, so the data starts in 2013.
- **The stats file only lists a player-week if he recorded a stat.** 11,319 player-games took
  snaps and recorded nothing; averages built on the stats file alone are too high. The snap file
  is the base here and those games are real zeros.
- Old seasons use old team codes in the schedule and snap files (OAK, SD, STL) and new ones in
  the stats file. One code per franchise is used everywhere.
- **Depth charts changed format in 2025** (weekly club charts before; a timestamped ESPN feed of
  977,000 rows for 2026). Not used yet for that reason.
- The injury file holds one row per player per week (the final status) with **no timestamp from
  2025 on**, so a Saturday downgrade cannot be told apart from Friday's report.

## Step 1: the projection

Trained on every season before the one projected, nothing else. Which of three variants to use
was chosen on 2018-2020 (the blend won all four stats); **2021-2026 were then judged untouched**.
Scored on players a book would post a line for (the named starting quarterback; backs averaging
8+ carries; anyone averaging 4+ targets), regular season. Miss = average error per player-game.

| Stat, 2021-2026 | Player-games | Model | Season avg | Last-5 avg | Gain on the better average (95% range) | Seasons won |
|---|---|---|---|---|---|---|
| Passing yards | 3,038 | 58.18 | 69.34 | 68.67 | +10.49 (+9.14 to +11.91) | 6 of 6 |
| Passing yards, established starters only | 2,772 | 57.82 | 65.54 | 64.73 | +6.91 (+5.73 to +8.04) | 6 of 6 |
| Rushing yards | 4,894 | 24.40 | 26.10 | 26.39 | +1.69 (+1.35 to +2.08) | 6 of 6 |
| Receiving yards | 9,683 | 25.41 | 27.25 | 27.42 | +1.84 (+1.58 to +2.10) | 6 of 6 |
| Receptions | 9,683 | 1.78 | 1.91 | 1.90 | +0.12 (+0.11 to +0.14) | 6 of 6 |

**Read this as "better than the averages a punter would use", not as an edge.** A bookmaker's
line already has the spread, the total, the injury report and the starting quarterback in it,
which is where most of this gain comes from. The NBA model beat the same averages and still lost
to the closing line every time. The passing figure is flattered by the averages being poor for a
quarterback who has just become the starter; the "established starters" row is the fairer one.

Two findings worth having:
- **Waiting for the inactive list added nothing measurable** over the final injury report (passing
  0.2 yards WORSE, the other three within noise of zero). Either the Friday report already says
  nearly everything, or the missing-teammate inputs here are too crude. That needs real lines to
  settle, and it is the opposite of the NBA result.
- **Playoffs are a different animal.** 130 quarterback games 2021-2026: no gain on the season
  average (-0.09, range -4.28 to +4.14). Rushing and receiving yards still gain. Samples are tiny.

## Step 2: probabilities

For a projection, the chance of beating any line is read from what actually happened around
earlier out-of-sample projections of the same size (no bell curve assumed). Each season is priced
only from seasons before it. 2021-2026:

| Stat | Inside the 25-75% range (want 50%) | Inside the 10-90% range (want 80%) |
|---|---|---|
| Passing yards | 50.8% | 80.5% |
| Rushing yards | 51.3% | 80.9% |
| Receiving yards | 50.0% | 82.8% |
| Receptions | 50.1% | 83.6% |

The ranges hold. **The extremes are overconfident** for rushing, receiving and receptions: when
the model said 78-80% to go over a stand-in line it happened 72-74% of the time, and "22%" came
in at 23-28%. Passing is clean (84.8% stated, 84.7% happened). A strong opinion from this model
should be shaded toward 50% until that is fixed. The stand-in line is the player's season
average, not a bookmaker's line; no return is quoted against it on purpose.

## Known limits, stated loudly

1. **No real prop lines.** Steps 3 and 4 cannot start without buying them. Until then there is no
   evidence of an edge and the working assumption is that there is none.
2. **Spread, total and starting quarterback are the closing versions** (nflverse's schedule file).
   A bet placed on Friday sees a slightly different spread, and a late quarterback change would
   not be known.
3. **A player is only scored in games he played**, the same way a prop is void if he does not.
   Who else is missing comes from the injury report and the inactive list, never from who took
   the field.
4. Weather is not used (the file holds the weather that happened, not the forecast).
5. Model settings were fixed up front and never tuned. There may be easy gains left; there is no
   tuned-on-the-test-set risk.
6. The live run uses the injury-report view only: nflverse publishes no live inactive list.

## What costs money (nothing has been spent)

`python nfl/odds_cost.py`. Prices are The Odds API's as read through a web search on 29 Dec 2026;
their site cannot be reached from the build box, so **re-read them on the site before paying**.
Player props are on file from 3 May 2023 every 5 minutes, for US and AU books; 10 credits per
region, per market, per game, per snapshot. 1,095 games played since then.

| Pull | Credits | Smallest monthly plan that covers it |
|---|---|---|
| US books, two prices a game (after the final injury report, and the close) | 88,695 | US$59 (100,000 credits) |
| US books, four prices a game (open, after the report, after inactives, close) | 176,295 | US$119 (5,000,000) |
| US and AU books, four prices a game | 351,495 | US$119 (5,000,000) |

One month of the US$119 plan covers steps 3 and 4 in full, then it can be cancelled. GitHub Actions
minutes are free on this repo (it is public).

Other options:

- **DunkAPI**: basketball only on the one listing found (no NFL).
- **OddsMatic** (oddsmatic.app, BetMatic's separate odds WebSocket): **not free.** `docs/BETMATIC_RUNDOWN.md`
  on `main` records $2,995 a month, first month $1,500, not bought. It streams prices from when markets
  open, so it holds no history: it cannot run step 3 on past seasons, only record from the day it is
  switched on (32 regular-season games are left in 2026, plus 13 playoff games if the format matches
  2023-2025, which are not in the schedule file yet). Whether it carries
  NFL player props is **not known**: no OddsMatic documentation is in this repo.
- **BetMatic's own odds request** (prices read by our bot from our logged-in bookmaker sessions): free,
  but documented for racing only. The NBA probe of 14 Dec 2026 read BetMatic's schedule: 1,128 rows,
  all racing, none for any sport. No sports endpoint has been given to us and none is guessed here.

An earlier version of this file called BetMatic / OddsMatic "free to us". That was wrong for OddsMatic.

## Running it

```
pip install -r nfl/requirements.txt
python nfl/fetch_data.py --pbp 2024 2025 2026   # ~110 MB into nfl/data/ (git-ignored)
python nfl/verify_data.py                        # docs/DATA_CHECK.md
python nfl/features.py                           # one row per player per game, pre-game inputs only
python nfl/project.py                            # ~9 minutes; docs/STEP1_RESULTS.md
python nfl/probs.py                              # docs/STEP2_RESULTS.md, live/reference_fri.csv.gz
python -m pytest nfl/tests -q                    # 14 tests
```

| File | Job |
|---|---|
| `fetch_data.py` | Downloads nflverse release files. Keeps what it has; `--refresh 2026` re-pulls a season |
| `load.py` | One row per skill player per game: snap counts as the base, stats joined, zeros real |
| `verify_data.py` | The data check above |
| `features.py` | Pre-game features, in two views: `fri` (final injury report) and `ina` (inactive list) |
| `project.py` | Walk-forward training and the scorecard |
| `probs.py` | Chance of beating a line; calibration tables |
| `odds_cost.py` | The credit arithmetic for a historical odds pull |
| `live/weekly.py` | Paper projections for games kicking off within 40 hours |
| `live/score.py` | Scores projections made before kick-off against what happened |
| `tests/test_nfl.py` | Includes: rewriting one game's box score moves none of that game's features |

## The paper run

`live/weekly.py` projects a game only if both teams have an injury report on file, drops anyone
listed Out or Doubtful, and writes `live/projections/<season>_wk<week>_<UTC stamp>.csv` with the
projection, the 10/25/50/75/90% figures and both averages. It **refuses** (exit code 2, workflow
goes red, reason in `live/STATUS.md`) when a game is due and there is no injury report, or the
data cannot be read. `live/score.py` only scores a projection stamped before kick-off.

The workflow `.github/workflows/nfl-weekly.yml` has its own concurrency group (`nfl-weekly`) and
runs every four hours, but **GitHub only fires schedules from `main`**, and this file is only on
`claude/nfl-props`. Until it is copied to `main` it runs only when started by hand.

Not yet seen live: whether nflverse publishes the week's injury report before the games (as of
29 Dec the 2026 file stops at week 16; week 17 kicks off 31 Dec). If it does not, the run will
refuse every week and say so, and the injury report will need another source.
