# 8:30am routine: scratchings, every state

The scheduled task fires with a pointer to this file. Edit the routine here.

Founder, 24 Dec 2026: "Scratchings? Check at 8:30 and re send everything"; the same day he stopped the 9am bets, so there is no 9am list, no morning re-price and no push. No Mercer card is made unless he asks.

1. If no meeting today (Victoria in data/live_bets, other states in data/state_bets) has a sheet of record, end silently.
2. Prices and scratchings for today from Betwatch: the open watcher's newest pull in the scratch folder (bw-watch-all.md, or bw-watch-prev.md while a pull is running) when its range includes today; otherwise one pull with natrun.py, never while another is running. A runner is scratched when scr_min is not empty. The price now is the last non-empty of _0900, _t240, _t60, _t10, _t1; tab_first is the open.
3. Today's cards: the no-Mercer card at the open (every state, one list in race-time order) and the card of what the founder is actually on (his hand bets plus what BetMatic's status confirms placed). Take off every scratched horse, redraw, look at each picture, send both, commit.
4. The message, short, his bets first: his live bets and dollars with the price now, any of them scratched (refunded), any with a scratching in the race after the bet was placed (a deduction may apply); then the horses that came off the card; then the movement table (Time, Horse, Open, Now, Move) with the average weighted by stake; then any opening bet still at or above its minimum at a bookie other than TAB (opening bets only, no drifters).
5. If the previous race day is not settled yet (the 5:14am routine normally has done it), settle it as docs/routines/results-0514.md says.

Orders come first: if a field is waiting to be priced or a market is opening, do that before this. Nothing in this routine places, sends or cancels a bet. Never report a bet as placed unless BetMatic's own status confirms it.
