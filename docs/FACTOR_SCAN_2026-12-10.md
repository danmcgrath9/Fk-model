# Factor scan, 10 Dec 2026

Founder: "Surely can run more test thinking of things". 81 pre-race factors, each defined once before looking (last-start
shapes, jockey and weight changes, course and trip history, wet form, spells, age, pace make-up of the race, barriers,
ratings ranks, market history, trials, gear), on Victoria Jul 2025 - Oct 2026 (48,000 runners), first half against second.
Scripts: research/form_gbm/factors/factor_scan.py, factor_money.py; t_scan_ab.py, t_gap_adjust.py, t_gap_live.py.

## What passed both halves (a control of 400 random groups passed 0 times)
| Factor | Runners | Won / BSP, 1st and 2nd half | Won / our price, 1st and 2nd half |
|---|---|---|---|
| Last-start winner keeping its jockey | 2,040 | 1.13, 1.16 | 1.12, 1.20 |
| Won within 30 days | 4,610 | 1.12, 1.10 | 1.10, 1.12 |
| Trained at today's course | 7,210 | 1.06, 1.09 | 1.12, 1.16 |
| Wet track, wet winner before | 7,655 | 1.07, 1.04 | 1.07, 1.05 |
| Habitual leader in a race with 3+ leaders | 813 | 0.79, 0.81 | 0.76, 0.79 |
Leak checks clean (no past run dated on or after the race; the form counts do not include the day's result). Betfair SP
itself is within 5% of right in every price band, so these are not a price-mix effect.

## Money at Betfair SP (8% commission): not enough on their own
Backing last-start winners with the same jockey: 0.0% and +17.8% a bet in the two halves (range -2% to +40%). Home-trained
and wet winners lose a little: the edge is smaller than the commission. Laying the contested leaders at $3-$40: +115.5u
then +21.5u (251 such races in 4,875).

## Putting them in the model
1. As inputs to the trees (11 inputs, trained before 3 Jun, scored 3 Jun - 9 Nov): profit +1,237.8u -> +1,387.2u, but the
   five gaps were not closed (the trees gave the inputs under 1% of their weight) and the month blind to the choice
   (15 Oct - 9 Nov) was slightly worse.
2. As five multipliers on our price, fitted on races before 3 Jun only (x1.13 last-start winner same jockey, x1.20 home
   course, x1.14 wet winner, x1.09 won within 30 days, x0.79 contested leader): on 3 Jun - 9 Nov the winner's chance
   improved in 98% of resamples and profit went +1,237.8u -> +1,334.0u; in the blind month 75% and profit -32u.
   Home course reversed in the blind month.
3. THE LIVE MONTH, in no test before (13 Nov - 9 Dec, 41 meetings, 330 races, our real live prices): the multipliers made
   the live price slightly WORSE (-0.0043 on the winner's log chance, above zero in 17% of resamples). By group, won
   against our live price: last-start winner same jockey 22 vs 20.5; home course 38 vs 42.0; wet winner 48 vs 46.3; won
   within 30 days 41 vs 43.6; contested leader 7 vs 7.4. Against BSP: 0.95, 0.90, 1.04, 0.86, 1.10.

## Verdict
Not promoted; live model unchanged. The five gaps were real in the history but our live price (stage 2 and the market
shading on top of stage 1) shows none of them in the month since, and home course has now run the wrong way two months
running. A month is 330 races, so "no gap" is not proven either: re-run t_gap_live.py as the live record grows.
