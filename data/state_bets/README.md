# Other states: paper sheets

Each meeting here is priced on its own state's model (the `challenger-<STATE>` folder on the `models` branch), never
Victoria's. PAPER ONLY: nothing in this folder is sent to BetMatic, and nothing here is part of Victoria's record in
`data/live_bets`. A state is bet only on the founder's word.

How a meeting is priced (FK_SCRATCH = a scratch folder):
1. `fk all states` pulls the day's fields for the other states (credits). It skips a meeting not yet at final fields.
2. `fk state inputs` (state, date) writes that state's pricing inputs to the `pricing-states` branch, one state at a time.
3. `research/form_gbm/pipeline/build_state_model.sh STATE` builds the state's model folder.
4. `price_state.sh STATE MEETING_ID PREFIX "# header"` prices it and writes the order sheet (the open-price rule the
   backtest was measured on: `betmatic_orders.py --no-blend`, 6x ceiling).
A whole day in one command: `FK_SCRATCH=<scratch> python3.13 research/form_gbm/pipeline/states_day.py DATE [--pull]`
(steps 1 to 4 for every state, and the row in `meetings.csv`).
5. `state_page.sh STATE MEETING_ID PREFIX "title" "note"` builds the page.

Betfair rules on paper: `research/form_gbm/track_rules_states.py` scores Victoria's ten Betfair SP rules on each
meeting here from its `-g1-v6.json` (the state model's prices as priced that day), `-prices.txt` (the open) and
`-results.txt` (`fk experiment`, script `meeting_results.py`, the morning after), and rebuilds `rule-tracker.csv`.
Every priced meeting gets a row in `meetings.csv`. No lay or Betfair bet is placed from it.

State rules on top of the sheet: SA is rated $10 or under and never Morphettville or Morphettville Parks.

| day | state | meeting | orders | horses | most units | page |
|---|---|---|---|---|---|---|
| Wed 23 Dec 2026 | NSW | Canterbury | 77 | 28 | 103.7u | https://claude.ai/artifact/HF8Ah5kHJvaQCrCegckCb5 |
| Wed 23 Dec 2026 | QLD | Ipswich | 86 | 34 | 89.3u | https://claude.ai/artifact/1Zv9mhzC5vcGumnEJ2gyDQ |
| Wed 23 Dec 2026 | SA | Strathalbyn | 63 | 22 | 88.0u | https://claude.ai/artifact/LA43qX1Qq7Q2F6kRSUaveW |
| Wed 23 Dec 2026 | TAS | Hobart | 118 | 44 | 148.4u | https://claude.ai/artifact/Mdmuq6qoYSU7q4s79ZgU6W |
| Wed 23 Dec 2026 | WA | Ascot | 84 | 30 | 120.8u | https://claude.ai/artifact/U6YrWLZiPik4iNx78SBsht |
| Tue 22 Dec 2026 | QLD | Mackay | 100 | 37 | 133.3u | https://claude.ai/artifact/5mz2NJQ9CutieHaer9RpDF |
| Tue 22 Dec 2026 | NSW | Orange | 91 | 34 | 115.5u | https://claude.ai/artifact/DYvETwkjfCzLGwcFkhUF22 |
| Mon 21 Dec 2026 | NSW | Tamworth | 105 | 40 | priced after the open: 9 bets, 18.31u, would have filled at the open | - |

