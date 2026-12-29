# NFL player props model: project brief

Paste this into a new Claude Code session on the GitHub repo danmcgrath9/Fk-model.

## Who I am and what this is
I run a racing model (Form King, BetMatic, TAB) and an NBA props model in this repo. I want an NFL
player-props model built the same careful way: data first, test honestly against real bookie lines,
paper only until the numbers say otherwise. Plain English, short answers, tables. Flag risks loudly.
I'd rather you refuse than guess: every number must trace to code you ran.

## Where it lives
- Repo danmcgrath9/Fk-model, new folder `nfl/`, new branch `claude/nfl-props`. Commit and push there.
  No pull request unless I ask.
- Separate from everything else: don't change anything under `research/form_gbm`, `data/live_bets`,
  `nba/`, `afl/` or any fk-*, nba-* or afl-* workflow.
- Any GitHub workflow is a new `nfl-*.yml` with its own concurrency group, so it can't queue behind
  or block the racing pulls and BetMatic orders.

## Hard rules
1. Never paste or ask for API keys or passwords. Secrets live only in GitHub environment secrets,
   never in chat or the repo.
2. No bets of any kind, and nothing sent to BetMatic, without my OK in chat on the exact list.
   Paper only until I say otherwise.
3. Never send a message or email on my behalf without showing me the exact final draft first.
4. Don't bulk-scrape sites that forbid it; use official or paid APIs or documented open datasets.
5. No model or AI identifiers in commit messages.
6. Don't use the Form King key or credits (racing only). BetMatic is fine for its odds watch;
   orders only after my OK on the exact list, same as racing.
7. Tell me what costs money before spending it.

## Data
- Stats: nflverse (nflverse.com; files on GitHub in the nflverse-data releases, Parquet/CSV, readable
  from their URLs; Python package nflreadpy). Play-by-play, player stats, schedules, rosters, and
  check what it has for snap counts, depth charts and injury reports before relying on any of them.
  Check the data against official totals before building on it, and write down the match rate.
- Odds: free projects carry stats, not prop prices. Options to price out (cost first, nothing bought
  without my OK): The Odds API historical props, DunkAPI (check whether it covers NFL), BetMatic /
  OddsMatic for Australian books going forward.

## What to build, in order
1. **Projection:** volume x efficiency. Snaps, then targets / carries / pass attempts per snap, then
   yards per target / carry / attempt. Start with passing yards, rushing yards, receiving yards and
   receptions. Leak-free features (only games before the one projected), walk-forward by season,
   judged on seasons it never trained on, against simple averages as the bar to beat.
2. **Probabilities** for each line, with the spread of outcomes fitted out of sample and checked for
   calibration.
3. **Backtest against real lines**, at the time a bet could actually be made (the final injury report,
   then inactives about 90 minutes before kick-off), never with hindsight of who played. Blend the
   model with the bookie's no-vig price (Benter style) and let the data say how much weight the model
   earns. Closing-line value, not just results.
4. **Australian books vs US:** do AU books lag the US market or post softer prop lines, especially
   near the open?
5. **Paper season:** daily/weekly projections committed with timestamps before kick-off, scored after.

## Lessons from the NBA model (don't relearn these)
- The US closing line beat our NBA model every time; any "edge" from the model alone was mostly
  model error. Expect the same in the NFL and test for it rather than assume an edge.
- A +4.9% NBA "edge" existed only with hindsight of who played. Decision-time inputs only.
- An angle that won on 12 players (+12%) lost -14.7% on 44 new ones. Fix every rule before seeing new
  data and test it out of sample before calling it real.
- NFL samples are far smaller (about 272 games a season, one game a week per player). Show 95% ranges
  on every ROI and say when a sample is too small to mean anything.
- A live bot must refuse to run without the injury report rather than treat everyone as available,
  must never crash on one bad file, and must tell me when it stops.

## Timing
It's late December 2026: the regular season is ending and the playoffs run to early February. Use the
playoffs for a paper trial if the pipeline is ready; the real target is the 2027 season.
