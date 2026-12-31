# Sending rules

**Nothing is sent without the founder's "send" on the exact final text (founder, 27 Oct 2026: "Never do that again, always ask send").**

Applies to every email, message, reply, tweet and bet. An instruction to send something ("ask him the issue", "send it about the ones that didn't fire") is a request for a draft, not permission to send it. Show the final text, wait for "send", then send exactly that text.

Broken on 27 Oct: a follow-up to BetMatic support about the Warrnambool Market Open orders was sent without the founder seeing the wording first.

## Minimums 5% lower at TAB, every state (31 Dec 2026)

Founder, 31 Dec 2026: "Yep do it." Every TAB minimum is 5% lower: 0.9025 where it was 0.95, 0.9975 in Queensland and WA where it was
1.05 (betmatic_orders.py, pipeline/price_state.sh). Tested first on the field at TAB's open: 2026 $305,874 to $324,187, and 20 seconds
after the open $277,139 to $298,657, 10 of 12 months up; our own live sheets +$4,640. 10% lower made no more. Meetings not yet open were
swapped the same morning; the orders taken off are kept as <prefix>-low5-cancel.csv. Meetings already open, and Port Lincoln (31 Dec,
about to open), stay on the old sheets. The other bookies' paper bets stay on the old minimums. Units stay at $50 until the bot is sorted.

## One of our top 3 scratched before the open (31 Dec 2026)

Founder, 31 Dec 2026: "Of course?" (asked whether to do this from now on without asking). When a horse we have orders on comes out before
its market opens: cancel its orders, re-price that race on the horses left, and swap that race's orders. No question to him. Every other
race on the sheet must rebuild unchanged first. If an emergency can now get a start she keeps a small share of the race, because she is not
priced. Never in a race whose market is open. Steps: respread1.py then respread1.sh in the scratch folder.

## Top 3 rated a race (24 Dec 2026)

Founder, 24 Dec 2026, 1:50pm: "Yes cancel and re send." Orders go to BetMatic for our three shortest-rated runners in each race only
(betmatic_orders.py, TOP_N = 3; FK_TOP_N=0 is the old every-runner sheet). Each of the three keeps its full orders, first orders ahead of
extras. Why: BetMatic prepares and the bot works a race's orders one at a time, so 15 to 20 orders a race reached the bot 10 to 11
seconds after the open; about 8 are there in about 6. Cost on paper: 13% of the 2026 profit at the same ROI; on the live record the top 3
made more than every bet together (docs/MARKET_OPENS.md). The 14 meetings not yet open on 24 Dec were cut the same afternoon; each full
sheet is kept beside the sheet of record as <prefix>-betmatic-preopen-everyhorse.csv. The open book counts the sheet of record, so from
these meetings on it counts the top 3 only.

From the bot's logs the same day (21 meetings, 1,190 orders at the 23 and 24 Dec opens): three kinds of order retry 60 times a second
apart, about 95 seconds: a scratched runner's order, an order the account cannot fund, and a price over the order's ceiling. They do NOT
hold up the rest of the race (Toowoomba R7, 26 Dec: the scratched runner's order looped 92 seconds while the other four orders were
done in 1 to 2), so they cost nothing but log lines. TAB rejected 7 bets after review ("Your bet has not been accepted"), $6 to $155
each, $373 in all, every one in NSW or SA, where the minimum bet rule does not yet start at the open; none in Victoria or Queensland.

## $1 practice orders at Sportsbet (24 Dec 2026)

Founder, 4:40pm: "Yeah let's do $1 practices on those starting next open." Then, minutes later: "I thought we only do horses that
are taken at open?" He is right, and that is the rule on record (21 Dec, docs/STATE_RESULTS_2026-12-21.md): another
bookie is bet only on a horse TAB's open filled (+27% on stake in the backtest); its own open on a horse TAB missed
roughly breaks even. The first practice sheets (an order on every top-3 horse, 269 orders) were pulled unsent.

- After a race opens at TAB, each horse that was a bet at TAB's opening price gets ONE $1 order at Sportsbet, at that
  horse's lowest minimum (`scripts/sportsbet_practice.py SHEET RACE-NUMBER ...` writes `PREFIX-sportsbet-practice.csv`;
  fk-betmatic `unit` 1, `bookie` Sportsbet; labels end `-sb`). Market Open if Sportsbet has not priced the race yet,
  placed now if it has.
- It answers four things: does BetMatic fire at Sportsbet's open, how many seconds after, does Sportsbet accept, and does a
  second running session slow the TAB one.
- Not sent until BetMatic shows a Sportsbet session with its bot running (the send refuses otherwise, and that refusal is
  not bypassed).
- Ladbrokes has no session on BetMatic, so there is no practice there. Real stakes at Sportsbet need the founder's word.
- **EMAILS AND MESSAGES (founder, 28 Dec 2026: "Don't send ever again until I see final draft"):** nothing goes to anyone until he has seen the final wording in full and said send. If he asks for any change, however small, even with a "yeah", show the whole new version and wait for a yes to that version.

**SAVE IT UP FOR BETMATIC (founder, 28 Dec 2026: "Let's start saving things rather than just firing off things to Thomas"):** bot problems and
timings go in data/live_bets/BETMATIC-SAVED-UP.md as they happen. Do not offer or draft an email each time. When he asks, one email covers the lot,
and he sees the final wording before it goes. If support writes to us first, tell him; a reply to that is still drafted for him.

**ALWAYS WHAT WAS ACTUALLY PAID (founder, 28 Dec 2026; "just from now on and use betmatic"):** from Mon 28 Dec, real-money results use BetMatic's own settled
figures, deductions off. Hand bets use what he says TAB paid, otherwise the price, marked "price only". Never ask him for payouts. Earlier days stay as recorded.

**BETMATIC IS THE RECORD OF WHAT WAS TAKEN (founder, 28 Dec 2026: "Why don't you check Betmatic for what was actually taken"):** any list or total of bets
that are on comes from BetMatic's own status on EVERY order of the meeting, plus his hand bets. Never from the price feed. After each open, read every order in
the race, not only the ones the feed says are due.

**LEAVE HIS TAB BALANCE ALONE (founder, 28 Dec 2026: "leave my balance alone it's me"):** never mention or question the TAB balance or a change in it unless he asks. He moves money and bets there himself.

**KEEP ORDERS OPEN UNTIL THE MARKET OPENS (founder, 29 Dec 2026, 11:23am, to all the models: "Tell all models to keep orders open if the market hasn't opened"):**
an order waiting on a market that has not opened stays on, however late the open is. Our orders carry no end time and nothing cancels them on a
timer; keep it that way. The only cancel before an open is an order on a scratched horse (his 28 Dec rule).

**"NOT ACCEPTED" USUALLY MEANS THE PRICE MOVED (founder, 29 Dec 2026, 12:13pm: "I think it's when they move the price so quick, not a rejection"):** BetMatic shows the same "Bet Rejected (Your bet
has not been accepted.)" for a price that moved during TAB's review and for a real refusal. Check how the price moved straight after the open first. If it moved, say "TAB moved the price before it went through"; call it a refusal,
or raise the minimum bet rule, only when the price held steady.

## Keep track of everything (31 Dec 2026)

Founder, 31 Dec: "Keep track of everything". Every horse that is a bet at the TAB open goes in MISSED-OPENS.md whether it went on or not, with dollars due, dollars on, the reason and the later price. Each morning it is settled twice: his real money, and every opening bet at the open. The two are never mixed.

## After-scratching paper bets are logged silently (1 Jan 2027)

Founder, 1 Jan: "Then why are you telling me bout them?" Bets that only appear after a scratching lose money in the backtest, so they are never sent and never mentioned during the day. They are logged, with one total line in the 5:15am results.
