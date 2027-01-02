# 8:30am routine: scratchings, every state

The scheduled task fires with a pointer to this file. Edit the routine here.

Founder, 24 Dec 2026: "Scratchings? Check at 8:30 and re send everything"; the same day he stopped the 9am bets, so there is no 9am list, no morning re-price and no push. No Mercer card is made unless he asks.

1. If no meeting today (Victoria in data/live_bets, other states in data/state_bets) has a sheet of record, end silently.
2. Prices and scratchings for today from Betwatch: the open watcher's newest pull in the scratch folder (bw-watch-all.md, or bw-watch-prev.md while a pull is running) when its range includes today; otherwise one pull with natrun.py, never while another is running. A runner is scratched when scr_min is not empty. The price now is the last non-empty of _0900, _t240, _t60, _t10, _t1; tab_first is the open.
3. Today's cards: the no-Mercer card at the open (every state, one list in race-time order) and the card of what the founder is actually on (his hand bets plus what BetMatic's status confirms placed). Take off every scratched horse, redraw, look at each picture, send both, commit.
4. The message, short, his bets first: his live bets and dollars with the price now, any of them scratched (refunded), any with a scratching in the race after the bet was placed (a deduction may apply); then the horses that came off the card; then the movement table (Time, Horse, Open, Now, Move) with the average weighted by stake; then any opening bet still at or above its minimum at a bookie other than TAB (opening bets only, no drifters).
5. End the message, by 8:50am, with one table headed "BETS FOR THE 9AM PICTURE" and today's date (founder to his main chat, 26 Dec 2026: "Can you do this at 9am everyday", the all-codes picture; a daily job there reads this chat at about 8:56am and draws it). Columns: jump time (Melbourne), meeting, race, horse number, horse, stake in dollars, price taken; then the count and the total. Only real bets on today that were taken (his hand bets plus what BetMatic's status confirms placed), scratched horses and abandoned meetings left out. No bets today: the heading and "no bets" (this one line is sent even when step 1 would end silently). It is only a list of what is already on: not the 9am bets he stopped, and it changes no order.
6. If the previous race day is not settled yet (the 5:14am routine normally has done it), settle it as docs/routines/results-0514.md says.

Orders come first: if a field is waiting to be priced or a market is opening, do that before this. Nothing in this routine places, sends or cancels a bet. Never report a bet as placed unless BetMatic's own status confirms it.

## Meetings Betwatch does not carry yet (added Sat 2 Jan 2027)
Betwatch often has no runners for a country meeting until its market opens, so the normal scratching check cannot see them
(Seymour, Mon 4 Jan: two horses scratched on Friday still had live orders at Saturday's open, and the races were never re-priced).
Every morning, and again at about 5pm, for each waiting meeting with no Betwatch rows: build a sheet with one line a horse from the
`-betmatic-preopen.csv` files, commit and push it, then run `bash scripts/scratched_dry_run.sh SHEET`. It is a DRY RUN: it sends nothing and prints
"SKIP ... not running (scratched)" for any horse BetMatic no longer lists. Cancel and re-price those as usual (before the open only).

**CORRECTION, Sat 2 Jan, 10:20am: the dry run is NOT reliable.** At 10:00am it passed Vanara Princess (Hamilton R4, Tue 5 Jan), scratched at 10:08pm the night before:
BetMatic's field still listed the horse. A "SKIP" from it is real; a clean result proves nothing. The live order on a scratched horse also costs time: the bot retried it from
10:14:25 to 10:15:08, 43 seconds, while the next races were opening. A fresh Form King runner list is the other source (about 3 credits a race): needs the founder's OK.

**APPROVED, Sat 2 Jan 2027 (founder: "If we have enough credits left over"), about 120 credits a day.** Once each morning with the 8:30am check, for waiting meetings Betwatch does not carry:
1. Read the balance in the last fk-allstates log ("live balance now"). Bundle 30,000 a month, resets on the 12th; keep the 5,000 reserve. Skip the pull if the bundle would not last to the 12th at about 900 a day.
2. `fk-allstates` with `inputs[mode]=pull`, `inputs[date]`, `inputs[states]` (only the states that race), `inputs[force]=yes`.
3. `bash scripts/scratched_form_king.sh ST:DATE[,DATE] ...` in the background: it waits for the pull, reads the lists and prints any of our horses scratched or missing.
4. Cancel and re-price those before the open, as usual. Victorian meetings: the same idea through the Victorian pull (fk-price-run).

**Dual entries:** when cancelling a scratched horse's orders, match the race as well as the name. On 3 Jan 2027 Looming One was entered in Townsville R7 and R8, and a name-only match cancelled both (the R8 orders went back on within three minutes).
