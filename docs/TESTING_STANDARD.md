# How an idea is tested before it touches the model (founder, 9 Dec 2026: "Test everything like this")

Every idea (an X post, Dave, a pro punter's method, our own hunch) gets the same three checks before it changes a price,
a rule or a bet:
1. Out of sample: measured on data the idea was not chosen on (a time split, or folds by meeting day).
2. A control: the same test with the idea scrambled (shuffled wind, shuffled jockey labels, random groups). The real result
   has to beat what scrambling produces, not just look big.
3. Against the market: winners vs BSP-implied winners (A/E), and the return at BSP after 8% commission, by price band.
   Beating the results is not enough; it has to beat the price.
A result is "holds" only if it passes all three in both halves. Results go in docs/ with the date; scripts in research/.

## Tested, 9 Dec 2026 (VIC, Jul 2025 - Oct 2026, 48,000 runners; first half Jul-Feb, second half Mar-Oct)
- Wind (docs/WIND_TEST_2026-12-09.md): no signal in Form King's closing figures; on-pace runners slightly worse on windy days, inside the noise.
- Jockeys: a jockey's A/E against BSP in the first half does not carry into the second (correlation -0.12, p = 0.86; top 10
  vs bottom 10 gap +0.03, p = 0.35). The pasted top-20 list's Victorian riders together: 525 won vs 504 expected, A/E 1.04,
  inside the noise. The market prices jockeys.
- Trainers: the same, and if anything reversing (correlation -0.27, p = 0.99).
- Gear (blinkers on, off, any change), apprentice claims, barriers, first starters, first-up, second-up, quick backups,
  step-downs in trip: nothing holds in both halves.
- ONE that holds: stepping up 300m+ from the last race (trials ignored): A/E 1.07 (1.01-1.15) and 1.13 (1.04-1.21).
  At flat stakes on BSP after commission it only pays at the short end: under $5, +10.0% (323 bets) and +15.1% (264 bets,
  90% range +1% to +31%); $10-$20 +5.9% and +25.2% (ranges cross zero); $5-$10 and $20+ lose. The price band was picked
  after seeing the table, so it is a candidate, not a rule: re-test on the all-states archive (about 5x the races), and
  check whether our model (which has a distance-change input) already prices it.

## Step-up, taken to a retrain (9 Dec 2026, t_stepup_ab.py): does not sharpen the model
- Our own out-of-fold price under-rated 300m+ step-ups too (won 1.09x and 1.13x our expectation in the two halves), and
  the model's dist_change input does not carry it (correlation -0.1 with the race-to-race change), so six step-up inputs
  were added and the stage-1 trees retrained on races before 3 Jun 2026 (3 seeds), scored on 3 Jun - 9 Nov.
- Result: log loss 1.9053 -> 1.9039 and profit +1,237.8u -> +1,340.6u over the whole holdout, but the gain on winners is
  inside the noise (90% range -0.0019 to +0.0047 in log p; 75% of resamples above zero), the live weeks went the other way
  on profit (+347.1u -> +317.3u), and the under-rating itself was not fixed (step-ups 1.16 -> 1.15 of expectation in
  Jun-Oct). In the newest month (9 Oct - 9 Nov) step-ups won 0.81 of expectation: 27 from 417, against 33 expected.
- Verdict: not promoted, live model unchanged. The effect is too small for 4,000 pre-June races to teach the trees.
  Re-test on the all-states archive.

## A fourth check (10 Dec 2026): the live month
4. Against our LIVE prices on races run since the idea was chosen (research/form_gbm/t_gap_live.py reads every settled
   meeting's live price file, inputs and results). The history tests use the stage-1 price; the live price adds stage 2
   and the market shading, so a gap in the history may already be closed live. On 10 Dec this check turned down five
   multipliers that had passed everything else (docs/FACTOR_SCAN_2026-12-10.md).

## Went back last start, normally top 6 (10 Dec 2026, t_goback.py)
- Settled 8th+ last start, usually settles in the first 6 (4,741 runners): won 1.05x and 1.07x BSP in the two halves, 1.05x
  and 1.05x our price, every range across 1.00; live month 29 won vs 28.2 our price. A small lean, not proven, and backing
  them at BSP lost (-16.2% and -1.5% a bet). The ones that still finished top 6 after getting back: 1.09x and 1.04x BSP.
- Finished 7th+ last start, usually finishes top 6 (8,547): 0.96x and 0.93x BSP. If anything punters forgive these too
  much; our price has them right (0.97x, 0.95x; live month 42 won vs 42.9).
- Verdict: no angle, no model change. The market and our price already allow for a bad last run.

## Drew wide and went back, now drawn 1-6 (10 Dec 2026, t_wide_back.py; tested at the open AND at BSP)
- The group: usually settles midfield or closer, last start drawn in the outer 40% and settled in the back 30%, today
  barrier 1-6. The idea works on the track: in 1,633 such runs (2025-26) the horse settled 0.87 of the way back last start
  and 0.50 this time, about 4 places closer in a 12-runner field (2 pairs), against 2.8 places for the same horses still
  drawn wide.
- The market prices it. Today's races: won 1.06x and 1.07x the open, 1.02x and 1.09x BSP, 1.05x and 1.07x our price (every
  range across 1.00). Backing them lost: -25.2% and -6.8% a bet at the open, -19.0% and -8.5% at BSP. The 1,633 past pairs:
  1.04x BSP, -10.5% a bet. Live month: 8 won from 86 against 7.0 expected at the open (too few to read).
- The controls (still wide; went back from an inside draw; a natural backmarker) sit in the same 0.94x-1.18x band, so
  nothing marks this group out. No angle, no model change.

## Trainers and barriers (10 Dec 2026, t_trainer_barrier.py; at the open AND at BSP)
- Ciaron Maher (1,891 runners): from barrier 1-4, won 1.08x the open and 1.02x BSP over the whole period (ranges across
  1.00); backing them returned +0.7% at the open, -6.1% at BSP. From 9+: 0.98x the open, -21.4% a bet. Priced right.
- Does he use the draw more than others? No: from barrier 1-4 his horses settled 0.053 of the field closer than their own
  average; every other stable's horses settled 0.054 closer. The same.
- Every stable (59 with enough runners from both draws in both halves): a stable's inside-against-wide edge in the first
  half does carry a little into the second (correlation +0.25, p = 0.031 against 2,000 shuffles), but it is not a bet: the
  20 stables with the biggest first-half edge, backed from barrier 1-4 in the second half, won 1.08x the open and 1.06x BSP
  and returned -1.5% at the open and -13.4% at BSP; live month 20 won from 165 against 22.8 expected. The 20 with the
  weakest edge returned -25.9% at the open. Worth keeping an eye on as the record grows; no angle and no model change now.

## Everything in at once (10 Dec 2026, t_all_ab.py; founder: "If it makes our model slightly better, wouldn't we incorporate all of these?")
- 24 inputs (step-up, the five scan gaps, went back last start, wide draw then inside, each stable's inside-against-wide
  record from earlier races only), stage-1 trees trained before 3 Jun, scored 3 Jun - 9 Nov.
- 3 Jun - 8 Oct, the period the ideas were picked on: log loss 1.9087 -> 1.9045, profit +890.7u -> +974.5u.
- 9 Oct - 9 Nov, the live weeks: log loss 1.8931 -> 1.8951 (worse), profit +347.1u -> +263.2u. On the winner's chance, the
  month no idea was picked on came out -0.0026 (above zero in 32% of resamples).
- Whole holdout: profit +1,237.8u -> +1,237.7u, the same. The trees gave all 24 inputs together 2.5% of their weight and
  did not close any of the five gaps.
- Verdict: not promoted. On the races the ideas were picked from they help; on the races after, they do not. Founder's
  challenge on the same day ("Whose to say that these are just small samples and the backtest is right?"): fair, and the
  answer is that the June-October backtest picked the ideas, so it cannot judge them; the clean months are small, so
  neither side is proven. The way to settle it is the all-states archive: every idea here was chosen on Victoria, so
  the other states are fresh races (about 5x the data).
