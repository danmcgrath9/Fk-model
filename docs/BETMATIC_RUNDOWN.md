# BetMatic at TAB's open: what works (as at Fri 25 Dec 2026)

For the greyhound and harness sessions. This is what the thoroughbred side learned on 23 and 24 Dec 2026, when most
opening bets were missed for two days and then got on. The detail and the working are in `docs/MARKET_OPENS.md` and
`data/live_bets/SENDING_RULES.md`; BetMatic's API notes are in `betmatic/API_NOTES.md`.
How the stakes and the order ladder are worked out: `docs/STAKING_AND_ORDERS.md`.

## The short version

1. **Send few orders a race.** BetMatic hands a race's Market Open orders to the bot one at a time. About 8 orders a
   race are with the bot in about 6 seconds; 15 to 20 take 10 to 11 seconds, and the opening price is gone by then.
2. **Biggest order first.** The bot works a TAB session's orders one at a time, first in first out, a second or two
   each once TAB's page has loaded. Whatever is sent first is bet first.
3. **Have the orders on BetMatic before the market opens**, and never send or re-send into a market that is already open.
4. **One BetMatic job at a time.** All three codes share the one TAB session and the one queue.
5. **Judge speed from BetMatic's own `triggered_at` and the bot's step log.** Never from `created_at`, never from
   Betwatch's open time.

Result: the first meeting sent this way (Sapphire Coast, opened 24 Dec, 2:53pm to 3:05pm) had the bot's first order
on each race 5 to 10 seconds after the fire and $346 on of $453 due. The day before, on full sheets, most opening
bets were missed.

## How Market Open orders really behave

From BetMatic support (24 Dec) and the bot's logs for 43 races:

- BetMatic fires a race 1 to 22 seconds after TAB's API opens it (usually 2).
- It then builds each order's payload one by one and sends each as its own websocket message. An order reaches the
  bot a median 5.8 seconds after `triggered_at` (middle 80%: 3.7 to 7.5). There is no setting that batches them.
- An order sent into a market that is already open reaches the bot in under a second. The wait is on the Market Open
  path only.
- TAB's page is often blank for a few seconds after the first price shows ("scrapeRacingOdds returned no runners").
  That comes from TAB, not the bot machine. A faster or hosted machine does not help.
- The bot's first look at a horse, against the opening price (190 horses):

  | first look after the fire | horses | already shorter than the open |
  |---|---|---|
  | under 10 seconds | 31 | 0 |
  | 10 to 14 seconds | 47 | 4 (9%) |
  | 15 to 19 seconds | 49 | 9 (18%) |

- An order is retried only while the price is still at or above its minimum. Once the price drops below the minimum
  (or goes "In Review") it stops after one try, whatever `max_attempts` says.
- Three kinds of order loop 60 times a second apart (about 95 seconds): a scratched runner, an order the account
  cannot fund, and a price over the order's ceiling. They do not hold up the other orders in the race. They can hold up
  the NEXT race to open (Naracoorte, 28 Dec: a missed price), so cancel a scratched runner's orders before the open.
- An order that has triggered cannot be cancelled through the API (400 "already triggered"). An order that never
  reached the bot will not fire later.
- A BetMatic server update restarts the websocket. Orders pushed during the reconnect are lost: the bot does not
  replay them. That is what lost Seymour and Murwillumbah on 23 Dec, and it was BetMatic's side.
- Two bots or two sessions on one TAB login double the bets and risk TAB flagging the account. Do not do it.
- If the session's bookmaker balance cannot cover an order, the bot skips it. Every order is skipped while the
  account is empty.

## What we changed on the thoroughbreds

- **Top 3 rated runners a race only** (`research/form_gbm/betmatic_orders.py`, `TOP_N = 3`). Each keeps its full
  ladder of orders, about 2.5 a horse, so a race is about 8 orders. On paper this costs 13% of the 2026 backtest
  profit at the same ROI; on the live record the top 3 made more than every bet together.
- **Order of sending:** every horse's first order before any second order, largest stake first
  (`betmatic_send.py`, the sort in `send`; today it applies to `--code Galloping` only).
- **No gaps between a horse's order steps:** each order is "this much more at this price or better", up to the
  runner's ceiling.
- **The minimum odds were not lowered.** Tested: taking less to get on more loses.
- **Final fields are watched every 15 minutes** and a new meeting is priced and sent at once, so the orders are
  always on before the open. Christmas week markets open days early.
- **Bot delay settings** (delay bet time, constant delay, random delay) should all be 0. Support's advice.

## The sheet and the send

One CSV row is one order. Columns the sender reads:

`date, venue, race, number, horse, bet, min_odds, max_odds, stake_units` (the sheet also carries `jump`,
`stake_dollars`, `order`, `total_if_all_fire`, `our_price`, `note`).

- `venue` must match BetMatic's competition name and the race must be in BetMatic's schedule, or the row is
  skipped ("not in BetMatic's race schedule": picnic meetings are not there).
- Stake = `stake_units` x unit, whole dollars; a step under $1 is dropped.
- Every order gets a unique label (`fk-<date>-<venue>-r<race>-n<number>-s<step>`; the greyhound sheets use `gh-`).
  A label BetMatic already holds is skipped, so a repeat send cannot double a bet.
- Orders go to one bookmaker and one session (`--session running` picks the session whose bot is running). The send
  refuses when no session is running. Do not get around that.
- The send writes `<sheet>-ledger.csv` with BetMatic's notification ids.

Through the `fk betmatic` workflow (`.github/workflows/fk-betmatic.yml`), one run at a time:

| action | file | what it does |
|---|---|---|
| `check` | none | sessions, whether each bot is running, balances. Never bets |
| `send` | the sheet | `when=open` for Market Open orders; `dry_run=no` to really send |
| `pending` | the `-ledger.csv` | how many of the sheet's orders BetMatic still holds waiting |
| `status` | the `-ledger.csv` | what each order did. On a ledger whose name contains `-timing` it also prints `triggered_at` and the bot's steps |
| `summary` | a date | won, lost and pending that day |
| `cancel` | the `-ledger.csv` | cancels waiting orders only; needs the founder's word |

`betmatic_send.py` already takes `--code Greyhounds` and `--code Harness`, `--once` and `--quiet`.

## After an open

Copy the meeting's ledger to `<prefix>-timing-ledger.csv`, commit, run `status` on it, and read for each opening
bet: dollars on against dollars due, seconds from `triggered_at` to the bot's first order, and whether TAB accepted
or rejected it. TAB rejected 7 bets after review on 23 and 24 Dec ($373), all in NSW or SA; none in Victoria or
Queensland.

BetMatic support has asked for one thing: when the bot logs "betting not available / market is not open" and then
gets a bet on that same runner, lodge a support ticket from My-Bets while the bot is running. They are logging TAB's
open so orders are only sent once the market can take a bet.

## Sharing the account

- The three codes share one TAB session, so one balance and one queue. Orders from two codes that trigger in the
  same seconds wait behind each other.
- Labels keep them apart: `fk-` is the thoroughbreds, `gh-` the greyhounds. Never cancel or touch another code's orders.
- Never put session ids, session names or account names in chat, commits or workflow logs. The Actions logs are public.

## Not bought

BetMatic's faster route is the Oddsmatic websocket feed (read the opening prices, then fire targeted bets):
$2,995 a month, first month $1,500. Not taken up; the top-3 change got the bets on without it. BetMatic says it is
also shortening the Market Open delay on its own side, with no date.
