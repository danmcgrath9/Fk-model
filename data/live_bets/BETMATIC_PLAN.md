# BetMatic go-live plan (14 Oct 2026)

From BetMatic support's answers (14 Oct): market-open bets fire within seconds; min and max odds supported
(check_max_odds + max_odds); bets load as soon as fields are out; several bets on one runner = one bet each;
cancel via POST /notification/{id}/cancel/ (no editing); bet status and P/L by WebSocket or REST; a market-open bet
targets ONE bookmaker (no failover); the bot must run on a real machine 24/7 (bookmakers block VPS), and a bet
pending when the machine is offline at the open expires. $199/month + 1% of turnover ($10k-$300k); no trial.
(31 Dec 2026, founder: "it's free till $10,000": the 1% starts above $10,000 of turnover.)

Standing rule: Claude builds the order files and the API payloads; the founder's machine sends them. Claude does not
place bets.

## LIVE from Monday 19 Oct 2026 (founder, Sat 17 Oct)
Founder: "I've been holding off actually betting until I saw the model work, but I think it's time to fire it up starting Monday next week. Leave all the orders but we are firing live live on Monday." Every order already on BetMatic stays. Sunday's Moe orders stay pending and are paper unless the TAB account is funded; from Monday 19 Oct (Echuca, 68 orders already scheduled at $100 a unit) the BetMatic fills are real bets, recorded in betmatic-book.md from TAB's actual fills and deductions (-deductions-actual.txt), not Form King's open. Before each first race: the account funded, and a BetMatic check showing the bot machine connected and the session running (the 17 Oct check found it offline while the app looked connected).

## Stakes from 18 Oct 2026
Founder: "Yep do it" (after t_stakes.py). stake_rule.py is plain Kelly x125 on the blend, x5/8, max 5u; the only-ride
and small-field multipliers are gone. Kyneton 20 Oct is the first order file built on it. Orders already on BetMatic
(Moe, Echuca) keep their old stakes.

## Phase 0: set-up (this week)
Founder:
- Take Dave's intro to Joel (BetMatic waives the subscription for a group of FK subscribers).
- An always-on mini PC at home, on a UPS if possible, wired internet.
- Sign up; connect the TAB account only.
- Paste the Create Bet and WebSocket pages (betmatic.gitbook.io is blocked from the cloud session).
- Set the bank (at least twice the worst backtest drawdown at the chosen unit).
Claude:
- betmatic_send.py: order file -> one market-open bet per price step (TAB, min_odds, max_odds, stake), with a dry-run
  mode that prints the payloads; a cancel list for scratchings and rating changes.
- A fill logger: WebSocket/REST bet status -> betmatic-book.md (price taken, stake placed, account), then the
  forward test reads real fills instead of Form King's open.
- Correct the backtest page's expenses for the 1% turnover fee.

## Phase 1: small stakes (about 2 weeks)
- First meeting through BetMatic's Simulation tab (no real bets), then live at a small unit (founder's call).
- Live model: v10 from Sat 17 Oct pricing (gear detail + past price moves; founder 15 Oct).
- Daily flow: fields pull per meeting at the time the founder gives, after its riders are declared (15 Oct: Bendigo 12:15, Avoca 12:45, Wodonga, Horsham, Moe 1:15) -> price -> order file -> founder approves -> founder's machine sends -> before the
  open, cancel and resend anything hit by a scratching or rating change -> bets fire at TAB's open -> fills logged ->
  results settled with TAB's actual deductions -> tips posted at the opening price.
- JOCKEYS AND GEAR ARRIVE AFTER THE FIELDS (found 15 Oct 2026): at Cranbourne 16 Oct's 11:21am fields pull, 27 of 105
  runners had no jockey and no runner had a gear change posted; by the 5pm market snapshot jockeys were in (4 blank) and
  37 runners carried gear changes. The model was trained on races pulled after the fact, with every jockey and gear
  change, so a fields-time price is off its training data for a quarter of the field (Strike Package $9.26 -> $3.15
  once Mark Zahra was booked). The Meeting Summary refresh (scripts/morning_odds.py, odds_only in fk-daily-pull, 5
  credits a meeting) writes the fresh entry over the stored one, jockeys and gear included, so the routine is: fields
  pull, then the refresh once riders are declared, then export, price and build the orders. Check jockey coverage on
  the export before pricing (run_meeting.sh prints it); price anyway only with the blank-jockey runners named.
- Measure every meeting: fill rate against the paper book, price taken against Form King's open, speed, partial
  stakes, any account restriction.

## Phase 2: review after about 150-200 bets
Scale to $100 a unit if: fills track the paper book, prices match the open, no TAB restriction, and results sit
within the forward test's range. Then decide: the 40% edge on long ones, a second early bookmaker, the odds feed
(oddsmatic.app) for live opens.

## Stop conditions
- TAB limits or restricts the account.
- Fills or prices fall well short of the paper book for two straight weeks.
- The machine misses a market open twice in a week (fix the machine before going on).

## Notes (14 Oct)
- Founder: TAB's opening price matches Form King's open "and it's normally slightly better", so the backtest's fills
  at Form King's open are, if anything, conservative on price.
- Account limits: deal with them when they come (founder). Every bet reports Placed / Not Placed / Rejected with the
  stake and price; the ladder sends each horse as several small bets; Victoria's MBL makes the TAB take a win bet to
  win $1,000 (country/provincial) or $2,000 (metro). Planned: a post-open check that resends a refused or cut step
  at an MBL-sized stake with the same minimum odds. Asked BetMatic whether the bot accepts a reduced offer.

## Order of play (founder, 14 Oct): "Big dog eats first"
Our orders fire at TAB's open; members get the tips (with minimum prices) once our fills are back; then the public X
post. No member cap is needed to protect our fills, because we are already on.

## Start-up checklist (14 Oct)
1. Machine: the 2019 MacBook Air (1.6GHz dual-core, under BetMatic's 4GHz spec) for sign-up and tests; buy the GMKtec
   M8 (Ryzen 5 PRO 6650H, 16GB, $549.99 Amazon AU) for live betting; confirm Windows 11 on arrival.
2. Sign up to BetMatic; install the bot; connect TAB as the only session.
3. On that machine: Python, the repo's betmatic/ folder, BETMATIC_EMAIL and BETMATIC_PASSWORD set as environment
   variables there (never in the repo, never sent to Claude). Run `betmatic_send.py check`.
4. $2,000 into TAB (covers a two-meeting day at $25 a unit if every order fired).
5. Simulation tab once, then one $1 bet to the TAB session, then the first meeting at $25 a unit.

## Sending from GitHub, not the PC (14 Oct)
The fk-betmatic workflow runs betmatic_send.py on GitHub: Claude commits the order file and starts the workflow
(dry run first), the founder sees the payloads and approves in the GitHub app, and the bets go to BetMatic; the PC
only runs the BetMatic bot. Environment "betmatic" (required reviewer: the founder) holds BETMATIC_EMAIL,
BETMATIC_PASSWORD and BETMATIC_TAB_SESSION. Ledgers and placements are committed back to data/live_bets/. The
seconds-level shortfall resend (later) is the one piece that may still need to live on the PC.

## Unit size (founder, 16 Oct): $100 a unit from Moe Sun 18 Oct and every meeting after ("we are at $100 a unit for moe and moving forward").

## Start (founder, 14 Oct): $75 units (was $50 earlier the same day), first live meeting Bendigo Saturday or a Sunday meeting (decided 15 Oct)
TAB balance about $5,600, bank about $7,500. Biggest single bet $375 (5u); a big Saturday card is about 11u ($850)
out at once. Worst losing run at $75: about $2,000 in the holdout with the live rules, $3,600 in the full backtest. Orders must be with BetMatic before TAB opens, and non-metro Saturday
fields come out on the Thursday, Sunday fields on the Friday, so the set-up (bot running with TAB connected, the
"betmatic" GitHub environment and its secrets, check run, $1 test) has to be done by about 11am on the day the
chosen meeting's fields come out.

## Keeping the volume up (14 Oct 2026, t_overlap.py)
The forward test staked half what its races support because the 5-9 Oct model files were priced before final fields:
horses that never ran held 10-19% of each race's probability, so every starter's price was ~15% too long. Rules from here:
1. Price on the FINAL field only (the 11am routine). betmatic_orders.py now drops emergencies and scratched runners
   (entry-numbers file and any SCR in the fields/prices file) and re-spreads each race's probability over the runners
   left; it prints a WARNING naming any race whose runners held under 97% before the re-spread. A warning means re-make
   the model file on the final field before sending.
2. A scratching that lands before the open: rebuild that race's orders and, once live, cancel and resend that race
   (Caulfield 17 Oct R10 Pillow Fight is the first case: three runners' minimum odds tighten).
3. Weekly check: staked per race. Expect about 1.0u a race with the live rules (holdout 1.14u); under 0.7u for a week
   means something is starving the orders again.
4. Planning figure at $75 a unit: about $2,000 a week, $8,250-9,000 a month before $359 expenses (at $50: $1,300-1,400
   and $5,500-6,000; holdout with live rules at $50: full months +$6,500 to +$14,600 net, median week +$1,825;
   t_live_monthly.py).
5. TAB limits (t_mbl.py): Victoria only guarantees a fixed-odds win bet to win $1,000 at non-metro meetings and $2,000
   at metro. At $75 units 23% of holdout bets try to win more than that (44% of the profit); at $50, 9%. If TAB cut every
   one of them to the guarantee, $75 units still makes 80% of its uncapped profit, which is more than $50 uncapped
   ($45,300 against $37,600 over the holdout). BetMatic takes a reduced offer at the reduced stake, so log every
   reduced offer: the stake TAB actually took is the number that matters.

## Approval (15 Oct 2026, founder)
The "betmatic" environment has NO required-reviewer gate, by the founder's choice ("I'm fine without approval right
now, you can send me the copy here and I'll have enough time to review"). So the approval is in the chat: Claude shows
the exact bets (meeting, race, horse, number, minimum and maximum odds, stake in dollars, total) and starts the send only
after the founder approves that exact list. Any change to the list after approval is shown again. Dry run first,
every time. TAB session: 636816 (BETMATIC_TAB_SESSION); the Sportsbet session is set up as a spare and is never sent to.

## Standing approval to send (12 Nov 2026, founder: "I'm also comfortable now that you can send the sheets yourself")
Replaces the chat approval above for the model's own order sheets. Once a meeting is priced, Claude sends its pre-open
sheet to BetMatic without asking first and without checking the TAB balance (founder, 12 Nov: "Don't check balance of
TAB, just send"): the live send (a dry run only when liquidity is in doubt, founder 3 Nov), confirm every order is
scheduled, then tell the founder exactly what went (the
list, the sheet and the day page) in the same message as the prices. Never sent: a paper-only meeting (picnic, or a
meeting type with no holdout). If BetMatic refuses a send, run check and read the connect log before saying the bot is
off. A provisional sheet (riders missing) is sent when the open will not wait for the riders: a price made before riders
keeps about two thirds of the profit and a missed open keeps none (night research, Part 4.4); when the riders land, every
race not yet open is re-priced and its orders replaced (cancel that race, send its new orders). Still on the founder's
word: tweets and cards, copied tips, any message or email, and any change to a rule or the model. First money in:
Fri 13 Nov (founder, 12 Nov: "its paper only until money goes in account tomorrow").

## Pricing earlier (12 Nov 2026, founder: "lesson learnt today? The time needs to be earlier")
Moe R8 (Sun 15 Nov) opened on TAB at 12:17pm Thursday, the minute the pricing run started, and its sheet was ready at
1:15pm. Night research Part 4.1: 58% of meetings open before 12:17pm on their opening day (Tuesday meetings on Saturday
9:45am-12, Saturday metro on Wednesday from 11:51am, Sunday on Friday 9:40-10:45am), and 21% of races opened before the
sheet existed. The founder's time (12 Nov: "the pricing should be done around 11:15 like I said"; fields are not out
at 9am): the pricing routine runs at 11:15am Melbourne and prices every meeting whose fields are final and which has no
sheet, riders or not (riders missing = provisional); a 12:15pm run re-pulls (force) and re-prices the provisional
meetings once their riders are declared, replacing the orders of each race not yet open. Cost: 2 credits a race for the
rider re-pulls, roughly 200-300 a month.
And it has to be quick (founder, 12 Nov: "the run takes an hour? Thats way to fkn long"): one GitHub run does the
pulls, every input script and the exports (fk price run), and the meetings are priced side by side.

## A missed open: the same bets, within 2 hours, every bookmaker (12 Nov 2026, founder: "clearly we stick with same",
## "I also LOVE the two hours, can get on like every bookmaker")
research/form_gbm/night/t_minutes.py, 1,515 timed races (Jul-Oct 2025, Sep-Nov 2026): the bets that were value at the
open, struck at the price later, beat a sheet built at the later price on ROI at every minute to 2 hours (+59% at the
open, +41% at 5 minutes, +31% at 30, +24% at 2 hours). So when a race opens before its sheet is in, the horses whose
orders would have filled at the open are backed for that stake at any price now, within 2 hours of the open, at the best
price across every bookmaker session (fk-betmatic when=best): price_run.py writes them to <prefix>-late.csv and the run
sends it straight away. After 2 hours, nothing.

## Lessons from the first live day (15 Oct 2026)
- GitHub keeps one waiting run per concurrency group and cancels the older one when another is queued: Wodonga's live
  send was cancelled behind Horsham's and had to be resent. The group is removed; runs may overlap and the ledger push
  retries.
- Horsham (Sunday) was sent, then cancelled at the founder's word to re-price after the evening gear changes. A
  cancelled notification keeps its label, so the duplicate check now ignores cancelled ones; otherwise the re-send would
  have skipped every bet.
- Form King lags the rider declarations and posts gear changes later still: a refresh (5 credits a meeting) before
  pricing took Bendigo from 15 riderless runners to 4 and 0 gear changes to 29.

## Short opens: edge 1.15 when TAB opens under $4 (founder, 16 Oct 2026, from Moe Sun 18 Oct on)
research/form_gbm/t_short_edge.py. Each runner whose 1.15 minimum is under $4 gets a second ladder capped at $3.99; the
normal 1.2 ladder's steps under $4 are lifted to $4.00, so any opening price meets exactly one rule. Under $3 opens were
break-even at every edge tried; the 1.15 extras still beat the open (77% shortened, open 1.23x BSP). Moe: 1 runner
affected (The Minstrel Boy), Echuca: 1 (Sihaya).

## Firm/drift stakes from 18 Oct 2026 (founder: "Yeah fine, let's do it")
Every order ladder now carries the firm/drift forecast (research/form_gbm/drift_forecast.py): at each price step, a
runner forecast to firm (the market expected to come to us) gets twice the stake rule's stake (still capped at 5u), a
runner forecast to drift gets no order at that step, the middle third is unchanged. Backtest as the orders fire: +1,860u
on 3,797u (+49%) against +1,347u on 3,170u (+42%) on the live stakes, better in both halves. The order sheet's note
shows the forecast for each step ("forecast drift/firm/firm by step"). Built by run_meeting.sh from the next meeting.

**Changed 18 Oct night (founder: bet more until limited):** forecast-to-drift steps keep their normal stake instead of
no order; firmers still x2, 5u cap. Backtest as the orders fire: +1,937u on 4,363u (+44%), worst losing run 78u, against
+1,347u / 58u on the old stakes and +1,860u / 86u dropping the drifters.

**Final, 18 Oct (founder: "double the top third bets, keep mid tier the same and then lower tier half"):** firm third
x2, middle x1, drift third x0.5, 5u cap. Backtest as the orders fire: +1,899u on 4,080u (+47%). The units go to the best
bets first; when the accounts get limited, spread them wider.

**Unit size from 18 Oct 2026: $50** (founder: "$50 unit sizes today and moving forward until I tell you"; was $100). The fk-betmatic send workflow defaults to 50; the most on one horse is 5u = $250.

**Unit size from Wednesday 21 Oct 2026: $25** (founder, 19 Oct: "We are going to start at $25 for Wednesday"), replacing the $50 set on 18 Oct. The most on one horse is 5u = $125. The actual P&L in betmatic-book.md is kept in real dollars from the bets TAB took; paper is kept in units only.

**19 Oct 2026, 10:36am: no live orders on BetMatic** (founder: "any live order delete them all"). Pending showed 0 scheduled; a cancel run on all 70 Echuca notifications returned "not a scheduled / on market open notification or already triggered" for every one (Echuca's market opened Saturday, before any money went in, so nothing fired). Every earlier ledger's races have been run. Wednesday 21 Oct's orders are the first to go on.

**Geelong Wed 21 Oct, R7 (Geelong Cup): NO pre-open orders** (founder, 19 Oct: "be careful, Geelong race 7, the cup has internationals in it"). Form King sends overseas runs with almost no ratings, margins or sectionals (Caulfield Cup check, 16 Oct), so the model under-rates the imports and that probability lands on the local runners, making them look like value they are not (Cosmic Crusader, 17 Oct). Once the market is up: re-price R7 with every mostly-overseas-form runner at the market's price, and show the founder any local still value at that point. The general import rule is still to be built and backtested. **Outcome, 21 Oct (founder: "completely up to you"): NO BET.** With the three no-Australian-form imports (Small Fry, Omni Man, Manzor Blue) at market, Vegas Jack re-priced $13.03 against TAB $31, a 0.86u bet; with all ten runners carrying any overseas form at market it re-priced $17.96, outside the $15 band. A bet that exists under one untested adjustment and not the other, in a market TAB had ready and sharp, is not one the model has earned. Watch it for the import-rule backtest: Vegas Jack, TAB $31 at 11:36.

**Quoting a taken price (founder, 19 Oct 2026: "Dont quote the taken price, quote the taken price - deductions").** Any price we took is quoted AFTER the scratching deductions that hit it: 1 + (taken - 1) x (1 - deduction). Mickio at $7.50 with a 5c deduction is quoted as $7.18, never $7.50. Until the deductions are known, say the price is before deductions.

**No follower-book orders (founder, 19 Oct 2026: "the sharps are already on the TAB market... We got $11 and then it got hammered, then everyone else opened up $5.50").** The follower books (about 2.5 hours after TAB at Geelong midweek) copy TAB's corrected price: our firmers opened shorter there (Murshidi $11 TAB open, $4.80 at the followers; Celsius Star $12, $5.50), and the only runners they offered over our minimums were the ones the sharps passed on at TAB (Meness $9 to $12, Expensive Taste $19 to $46), which is betting the drift. TAB's open is the bet; the work goes into BetMatic firing on it.

**Unit: $50 from the orders sent Tue 20 Oct (founder, 19 Oct 2026 evening: "Also $50 units tomorrow").** Geelong Wed 21 Oct stays at $25 (already placed).

**Testing the live rule on new results (19 Oct 2026):** fk-oos.yml runs research/form_gbm/t_weekly_oos.py every morning at 10am Melbourne: each new race day, and each new Monday-Sunday week, priced by v10 stage-1 trees trained only on earlier races, the orders as they would fire at the open with the firm/drift stakes, settled at the open (16c) and at BSP. Ledgers in research/form_gbm/oos/. The old fk-live-replay schedule (9am methods) is off.

## Orders priced on the forecast-BSP blend from Tue 20 Oct 2026 (founder, 19 Oct: "switch models")
Our chance at each order step price t is now p^0.15 x qBSP(t)^0.85, where qBSP(t) is the drift forecast's BSP chance for a horse opening at t ((1/t) / the median opening book for the field x exp(forecast)), in place of p^0.82 x t^-0.22 (the blend with the open). The minimum odds is 0.95 x the lowest price where that chance x price reaches the edge (1.2, or 1.15 under $4), under the same 3x / EARLY $8 ceiling; the steps, the firm/drift stake multipliers, the 5u cap and every block are unchanged. Holdout from 3 Jun with the forecast fitted only on earlier races (t_drift_blend_orders.py): late +564u (+38.5%) against +475u (+33.6%), P 0.06 it is no better; early, cross-fitted, +1,037u against +801u, P 0.01. It still does not beat BSP. On the Geelong 21 Oct file it moved most minimums under 15%, out for forecast drifters (Mr O'Reilly $6.85 to $8.32) and in for forecast firmers (Mr Assertive $16.10 to $14.54); Murshidi ($11 open, new minimum $5.03) and Jenni You Think ($12, new minimum $10.91) both still fire. The live forecast is the one already used for the firm/drift stakes (drift_model.txt, fitted on the stage-2 price to 9 Oct), not a refit. `betmatic_orders.py --no-blend` rebuilds the 13 Oct rule. fk-oos now scores BOTH rules on the same trees every morning: oos/daily_blend.csv and DAILY_BLEND.md beside the old daily.csv, so the switch is measured on new races.

**Bounce block (spike rating) stays (20 Oct 2026).** The block is: last start a new career-best rating by 3+ points. The repo removed it on 13 Oct but the live model dir kept applying it; on the holdout the bets it stops make 0% at the open and -20% at BSP. Split by career starts (founder: "a spike rating but has had less than 5 starts?"): under 5 starts 59 bets, 0% at the open, -23% at BSP, and our model over-rates them (49 won against 58.4 expected); 5+ starts back within 21 days +14% at the open but -5% at BSP on 43 bets. No exemption earns its place; the repo's fu_json.py now matches live.

**Imports: the rule test waits for the spring carnival (founder, 19 Oct: "let's test after the carnival at start of November, it's the only time imports are there").** Until then any race with overseas-form runners is handled as the Geelong Cup was (no pre-open orders, re-price with the imports at market, show the founder), and every such race is logged for the test.

**Mornington Thu 22 Oct: R1 and R4 dropped before sending (founder, 20 Oct: "can race 1 - I haven't had time and those two unraced horses have been trialling well", "race 4 - skip as well").** Both races hold first starters (R1 Top Ace, Mystic River Queen; R4 Janie's Got A Gun, Regal Harry, Scoot, Debut Author) that the model cannot price from form; the race-level first-starter rule can only be checked at the open, so the races are left out of the pre-open orders. Dropped: Deadly Force, Prolific Angel (R1), Big Kapow, Model Gigi (R4). The full file is kept in the scratchpad as orders-all.csv.

**First starters: flag every race, the founder decides (founder, 20 Oct 2026: "if there is a first starter, lets just flag it with me and I'll say if I'm happy to let it roll").** Found when Kyneton R3 (20 Oct) was bet on paper with Merry Chase, a first starter, opening $6.00, which the race-level rule (no bets where a first starter opens $6 or shorter) should have stopped; the rule needs the market, so it was never checked. From now on: before any order file is sent, every race holding a first starter is named to the founder with the first starters and our orders in it, and the founder says roll or drop (as he did for Mornington R1 and R4). Once a market opens, the same check runs again on the opening prices before any bet is quoted, recorded or tweeted. Kyneton R3 Bourne Legacy stays in the paper record, flagged as bet against the first-starter rule.

**Max bet 10u from 20 Oct 2026 (founder: "fkn love it").** stake_rule.MAX_UNITS 5 -> 10 ($500 at $50 a unit). Holdout (t_cap.py): +1,989u (+46.0%) against +1,601u (+43.7%) at 5u, worst drawdown 68u against 54u; ROI rises with stake to the 7.5-10u band (+63%), the bets at the cap make +47%. TAB may not take $500 at an open; BetMatic's status shows any reduced fill, and the cap comes back down if TAB keeps cutting us. Also from 20 Oct: TAB account must be funded before the opens (Mornington 22 Oct: every order fired on time, all skipped for balance; missed Russian Benefits 5u at $14, which went $14 into $6 instantly).

**Unit $37.50 from Wed 28 Oct (founder: "Yeah let's go $37.50").** The stake rule went up on 21 Oct and each meeting now asks 75-170u and fills about 20-25u at the open, over roughly nine Victorian meetings a week, so 90-130u is out at once. At $50 a unit that is $4,500-6,500 tied up and a $3,000 bank runs dry midweek (Warrnambool R5/R6 skipped for balance, 27 Oct). At $37.50 it is about $3,400-4,900 at the peak, so the bank will still be short at the busiest point of a week; orders that fire then are skipped. Victoria only; national data waits until after 15 Nov. Orders already sent at $50 (Warrnambool R1/R2/R7/R8) keep their stakes. The fk-betmatic unit default and UNIT_DOLLARS are 37.5.

## Never again: the send gate (31 Oct 2026, founder: "This better not fucking happen again")
From Fri 30 Oct afternoon to Sat 31 Oct 10:42am every send was refused with "bot_running false" while the bot was connected
(BetMatic's own connect log: connected 6:08am and 8:21am Sat). The script gated on the session's bot_running field, a stored
snapshot that can sit stale for hours. It cost the open at Mornington, Traralgon, Flemington R2-R6 and Ballarat R4/R5/R7.
Rules from here:
1. The send gates on GET /account/readiness/ (a bot machine connected AND a session running), never on the session snapshot.
2. If a send is refused, run `check` straight away and read the connect log before telling the founder the bot is off.
   Never ask the founder to restart a bot the connect log shows connected.
3. A refusal is reported with what `check` shows (readiness, connect log, snapshot time), not the refusal message alone.
