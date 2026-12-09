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
