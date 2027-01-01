# Saved up for BetMatic support

Founder, 28 Dec 2026: "Let's start saving things rather than just firing off things to Thomas". So every problem goes here as it happens,
with the bot's own times. Nothing is emailed until he asks for it; then one email covers the lot, drafted for him to read first.
No account, session or contact names in this file (the repo is public).

## Timings at each open (seconds, Melbourne time)

| Race day | Race | Horse | TAB open | To fire | To reach bot | Waiting for a price | Placing | TAB decides | Total from open | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| Wed 30 Dec | Bendigo R5 | Courvet | 3:52:18pm Mon 28 | 7 | 6 | 19 | 2 | 6 | 40 | rejected; $4.40 was $3.90 at the first price seen, then $3.50 |
| Wed 30 Dec | Ipswich R1 | Arctic Bright | 4:08:24pm Mon 28 | 3 | 5 | 12 | 2 | 11 | 33 | $153 on at $5.50; opened $7.00 |
| Wed 30 Dec | Ipswich R5 | Facundo | fired 4:15:47pm Mon 28 | - | 6 | 4 | 2 | 7 | 19 from the fire | rejected by TAB at a steady $11 |
| Wed 30 Dec | Coffs Harbour R1 | Dream Invader | 4:27:36pm Mon 28 | 5 | 6 | 3 | 1 to 4 | up to 19 | 37 at most, both parts | $149 on in full: $26 at $8.50, $123 at $6.00; opened $8.00 |
| Wed 30 Dec | Coffs Harbour R1 | Nordic Star | 4:27:36pm Mon 28 | 5 | 9 | 1 | 3 | up to 19 | 37 at most | $190 on at $3.90; opened $4.40 |
| Wed 30 Dec | Coffs Harbour R2 | Kahina | fired 4:35:06pm Mon 28 | - | 5 | 16 | 1 | up to 11 | 34 from the fire | $68 on in full at $16; opened $15 |
| Wed 30 Dec | Coffs Harbour R3 | Sneaky | fired 4:36:35pm Mon 28 | - | 6 | 9 | 2 | 6 | 23 from the fire | rejected by TAB at a steady $6.00 |

Before these, timed from BetMatic firing: Corowa R1 56 seconds, Bowraville R4 64 seconds (both Tue 29 Dec races, placed Mon 28 Dec, bot version before 1.2.74).

## To raise

**TOP ITEM, SPEED (29 Dec, 60 races opened since Monday):** the bot is on the race page about 8 seconds after TAB opens, then finds no prices for a
median 8 seconds more, 15 or more in 9 of 32 races and 35 at worst (Eagle Farm R7: on the page 1:30:20pm, first price 1:30:55pm; Eagle Farm R2:
3:05:19pm to 3:05:37pm; Geelong R4: 3:10:30pm to 3:10:49pm). ASK: does the bot reload the page or ask TAB for the prices again while it says "returned no
runners", or does it sit on the page it first loaded? Can it reload after 2 seconds? Does the newest version or a faster computer change this?

1. The bot waits 12 to 19 seconds for a price after the order reaches it. TAB already has prices up, but the bot looks about once a second and
   its log says "scrapeRacingOdds returned no runners" each time. This is the biggest single delay.
2. Orders on a horse scratched before the open are retried about 60 times, one a second, and hold up everything behind them (Naracoorte, 28 Dec).
   Worked around by cancelling those orders before each open.
3. The remote Update button does not work on a Mac yet. Support said on 28 Dec they would check whether it can be added.
- **Remote update on Mac (Mon 28 Dec, about 10:26pm):** the remote upgrade to 1.2.75-beta01 was sent from the website and showed as sent. Nine minutes later (10:35pm) the bot was still on the old
  version, running and logged in, and BetMatic still said "The bot is outdated". Does a Mac need someone at the machine for it to install?
- **Flemington R3 (Thu 31 Dec), opened 11:50:24am Tue 29 Dec, Everain $15:** orders fired 11:50:28, reached the bot 11:50:31, first price 11:50:33 (2 seconds, against 12 to 19 on Monday), placing 11:50:35, TAB
  accepted $45 at 11:50:50. The second order on the same horse ($8, placing 11:50:38) was rejected at the same second as the first was accepted.
- **Flemington R4 (Thu 31 Dec), opened 11:55:48am Tue 29 Dec, Inevitable Award $6.00:** fired 11:55:50, reached the bot 11:55:53, first price 11:55:58, in review 11:55:59, "not accepted" ($118) at 11:56:11.
  The bot was quick (8 seconds from fire to bet). The price was on its way from $6.00 to $3.90; most likely it moved during the 12-second review (founder's reading).
- **Flemington R2 (Thu 31 Dec), opened 12:05:42pm Tue 29 Dec, Maisy $9:** reached the bot 12:05:50, first price 12:05:56, placing 12:05:58, accepted 12:06:11 at $9.50, $64 in full.
- **Eagle Farm R5 (Sat 2 Jan), opened about 1:30:00pm Tue 29 Dec, Ted Lasso $11:** fired 1:30:02, first price 1:30:08, in review 1:30:09, accepted 1:30:15, $79 in full.
- **Eagle Farm R9 (Sat 2 Jan), opened 1:31:24pm Tue 29 Dec, Diamond Epic $10:** fired 1:31:26, placing 1:31:31, accepted 1:31:44, $77 in full.
- **Eagle Farm R4 (Sat 2 Jan), opened about 2:13:23pm Tue 29 Dec, Better Not Slip $9:** reached the bot 2:13:23, placing 2:13:42, in review 2:13:43, accepted 2:13:49, $86 in full (19 seconds from reaching the bot to placing, slower than the others).
- **Geelong R9 (Sat 2 Jan), opened 1:54:24pm Tue 29 Dec, Hankee Alpha $4.40:** fired 1:54:25, first price 1:54:39 ($4.00, already cut), accepted 1:54:41, $166; the $14 second step was too late at $3.90 (1:54:43).
- **Geelong R10 (Sat 2 Jan), opened about 2:00:05pm Tue 29 Dec, Mathematician $2.50:** fired 2:00:05, placing 2:00:12, accepted 2:00:13 at $2.40, $326 in full.
- **Mornington R4 (Fri 1 Jan), opened 2:36:42pm Tue 29 Dec, Viasain $7:** reached the bot 2:36:56, first price 2:36:57 ($5.50, under our $6.07), nothing placed, $101 missed.
- **Mornington R6 (Fri 1 Jan), opened 2:43:54pm Tue 29 Dec, Can't Be Reel $9:** reached the bot 2:44:05, placing 2:44:06, $96 accepted 2:44:16; the $22 step placed 2:44:09, "not accepted" 2:44:16.
- **Eagle Farm R2 (Sat 2 Jan), opened 3:05:06pm Tue 29 Dec, Yoyo Yeezy $3.60:** fired 3:05:09, reached the bot 3:05:17, FIRST PRICE NOT UNTIL 3:05:37 ($3.40, 8c under our $3.48), nothing placed, $224 missed. R1 opened the same second, so up to 17 orders arrived together. ASK: why 20 seconds between the task arriving and the first price?
- **Geelong R2 (Sat 2 Jan), opened 3:22:54pm Tue 29 Dec, Running Rich $7:** fired 3:22:58, reached the bot 3:23:03, first price 3:23:07 ($7), in review 3:23:10, "not accepted" ($88) 3:23:26. Quick by the bot; lost in the 16-second review.
- **Gosford R4 (Thu 31 Dec), opened 3:30:24pm Tue 29 Dec, The Pacific $26:** fired 3:30:30, reached the bot 3:30:36, first price 3:30:53 (17 seconds waiting), accepted 3:31:17 at $34, $24 in full.
- **Geelong R7 (Sat 2 Jan), opened about 3:42:25pm Tue 29 Dec, Jackpot Park $7:** fired 3:42:17, reached the bot 3:42:21, first price 3:42:23, in review 3:42:25, "not accepted" ($92) 3:42:31. The bot was as quick as it gets.
- **Gosford R6 (Thu 31 Dec), opened 4:04:48pm Tue 29 Dec, Adeleke $13:** fired 4:04:53, reached the bot 4:05:01, placing 4:05:07 at $14, in review 4:05:08, "not accepted" ($50) 4:05:14. TAB had it at $8 by 4:05:36.
- **Gosford R7 (Thu 31 Dec), opened 4:06:06pm Tue 29 Dec, Crimean General $4.80:** reached the bot 4:06:15, first price 4:06:21 ($4.20, over our $3.90), "Placing the bet" 4:06:23 by when it was $3.70, nothing placed, $162 missed.
- **Gawler R1 (Sat 2 Jan), opened 4:32:00pm Tue 29 Dec, Reciprocal $4.80:** reached the bot 4:32:04, first price 4:32:18 (14 seconds waiting), in review 4:32:20, $154 on in full.
- **BOT'S REPORTS STUCK, Tue 29 Dec 4:35pm to 4:48pm:** the bot kept working (Gawler Sat R4 Zouwin $106 placed 4:36:16pm; R5 Noah's Ark $55 placed 4:37:16pm) but nothing it did from 4:35:09pm on reached the website: no steps, no bets, session still shown as running. The missing records came through only after a restart about 4:48pm, and even then the two placed bets still read as having no placement at 4:54pm. ASK: why, and will those two bets show?
- **Scratched horse again:** Captain Happy (Gawler R8) was tried 60 times on 29 Dec.
- **Gawler R4/R5:** Zouwin fired 4:35:22, reached the bot 4:35:28, in review 4:35:32, accepted 4:36:16. Noah's Ark fired 4:35:47, reached the bot 4:35:53, first look 4:37:08 (75 seconds queued), accepted 4:37:16.
- **Gawler R4/R5, Wed 30 Dec 7:25am:** he sees both bets at TAB, so both are on, but BetMatic still shows "no placement yet" for them (last read 5:19am, over 12 hours later). Ask why, and will they settle on BetMatic?
- **Nowra (Thu 31 Dec), opened Wed 30 Dec:** R2 La Pelago fired 9:49:15, reached the bot 9:49:22, page blank until 9:49:58 (36 seconds), accepted 9:50:12.
  R4 Spring Ruler fired 9:51:53, bot 9:52:00, page blank until 9:52:19 (19 seconds), in review 9:52:20, not accepted 9:52:42. R5 Gunfighter Road fired 9:53:54,
  bot 9:54:03, first price 9:54:11, accepted 9:54:27.
- **Randwick R6 (Sat 2 Jan), opened Wed 30 Dec 12:26pm:** all four Cardamom orders were skipped once at 12:26:08 to 12:26:09 for the account balance and never tried again, though the account was topped up about two minutes later. Ask: does a skipped order get another try once the account is funded, and how long after a deposit does BetMatic see it?
- **Ascot R10 (Sun 3 Jan), opened Wed 30 Dec:** Westbound fired 13:08:10, reached the bot 13:08:15, priced 13:08:22, accepted 13:08:31 (21 seconds, $240 in full).
- **Gilgandra R4 King Larry (Sun 3 Jan), opened Wed 30 Dec:** fired 13:20:44, reached the bot 13:20:50, page blank to 13:20:52, $15 seen 13:20:54, in review 13:20:55, not accepted 13:21:02 (TAB was moving it: $11, then $10). The $16 step went on at $11 at 13:21:01.
- **Randwick R2 (Sat 2 Jan), opened Wed 30 Dec about 13:20pm:** Overzone in review 13:20:08, accepted 13:20:14 at $5.50; Shortcut was $6.50 by the time it was read (first price $8).
- **Gilgandra R5 Maryvale (Sun 3 Jan), opened Wed 30 Dec, the clearest case yet:** fired 13:28:08, reached the bot 13:28:13, "returned no runners" once a second until 13:28:28 (15 seconds), then $3.20, bet going in at 13:28:28, "odds changed to 2.4" at 13:28:29, under our $2.55. $319 due, $0 on. The bot itself took one second once it had a price. Ask: why is the page blank for that long when the race has already been marked open?
- **Randwick R1 Berkshire (Sat 2 Jan), opened Wed 30 Dec:** fired 13:55:13, $15 seen 13:55:20, in review 13:55:22, price $10 at 13:55:23, not accepted 13:55:28.
- **Retry after a knock-back (30 Dec: King Larry $156 at Gilgandra R4, Berkshire $60 at Randwick R1):** both bets went in at $15, were not accepted as TAB cut the price, and the new price ($11 and $10) was still over our minimum, but the order was finished. Ask: can the bot try once more at the new price when it is still over the notification's minimum odds?
- **Moe R5 (Sun 3 Jan), opened Wed 30 Dec:** fired 14:55:11, first price read 14:55:21 (ten seconds), Can't Be Reel already $4.60 (first price $5.50, our minimum $4.84) and Bemm River $12 (first price $14, minimum $12.30). $178 due, $0 on.
- **Before he buys the new computer (30 Dec):** ask what runs the bot fastest: Mac or Windows, and what processor, memory and connection they would pick for a TAB session that has to be quick at the open.
- **Canterbury R3 (Fri 1 Jan), opened Wed 30 Dec:** fired 15:52:01, reached the bot 15:52:11 (ten seconds), All Over Harry $99 in full at $7 and Aurora Boom $138 of $277, accepted 15:52:14 and 15:52:35. No blank page this time.
- **EMAILED Wed 30 Dec, about 3:57pm (his go-ahead):** best computer, waiting for a price, second try after the price moves, queueing, scratched horses, Gawler R4/R5 not showing, low-balance skips, remote update on Mac. Waiting on the reply; do not raise these again until then.
- **REPLY Wed 30 Dec, 4:03pm:** "several" of the seven are fixed in the new version (not said which); no tickets needed now, raise one on the specific bet if a problem comes back after the update. Computer: they recommend Windows, because it gives them more detailed logs (they did not say it is faster, and gave no specs).
- **Ascot R3 (Sun 3 Jan), opened Wed 30 Dec:** Articole fired 16:33:52, in review 16:34:04, accepted 16:34:21 (29 seconds), $58 in full at $14.
- **Ascot R6 (Sun 3 Jan), opened Wed 30 Dec:** I Love Ya Money fired 16:40:23, in review 16:40:41 at $8, not accepted; TAB $7.50 afterwards (minimum $7.95).
- **Ascot R8 (Sun 3 Jan), opened Wed 30 Dec:** fired 16:43:25, reached the bot 16:43:32, first price 16:43:43 ($3.00, 11 seconds waiting), placing 16:43:44, cut to $2.80, under our $2.92. $283 missed.
- OURS, NOT A QUESTION FOR BETMATIC (founder, 31 Dec: "That's not a question for them it's us"; the fix is our setup: bot update, cable, new computer). Thu 31 Dec, Port Lincoln R4 #7: bot waiting 8:28:58, price up 8:29:05, bet 8:29:07, TAB cut $13 to $8 in those two seconds. R5 #6: fired 8:30:13, bot 8:30:23, placed 8:31:01 (48 seconds). R7 #11: about 95 retries a second or so apart on an unfunded order.
- **Lismore R3 (Sun 3 Jan), opened 9:37am Sat 2 Jan, Sovereign Style $7.50:** reached the bot 9:36:17, first price 9:37:02, "Placing the bet" 9:37:05, "odds changed to 5.5" the same second. 3 seconds from price to bet; TAB moved first.
- **Seymour R2, R3, R6 (Mon 4 Jan), opened Sat 2 Jan:** Setfortakeoff reached the bot 9:39:35, bet 9:40:15, on at $17 at 9:40:16. Victorious Dream fired 9:41:31, in review at $6, still "In Review" at 9:53am, shown on in full at 9:54am. Hard Liner fired 9:44:04, read at $5.50 after a $7 open.
- **Lismore R4, R6 (Sun 3 Jan), opened Sat 2 Jan:** Voltessa fired 9:41:43, read at $5 after a $6 open (minimum $5.64). Whispering Rogue fired 9:46:01, no placement shown by 9:54am, $5 down to $3.90.
- **Terang R3 (Sun 3 Jan), opened Sat 2 Jan:** The Pallet Man fired 9:54:27, reached the bot 9:54:35, bet 9:54:56, on in full at $2.70 at 9:54:57 (30 seconds).
- **Seymour R1, R4 (Mon 4 Jan):** orders on two horses scratched on Friday (Mumbai Maharani, The Judge Ruled) were retried about 60 times each once the market opened ("The runner was scratched"). Ours to cancel first: Betwatch did not carry Seymour until it opened, so the scratching check could not see them.
- **Lismore R6 correction:** Whispering Rogue was bet at $6 and not accepted; the price fell to $3.90.
- **Terang R4, R5 (Sun 3 Jan), opened Sat 2 Jan:** Somebody Told Me reached the bot 9:57:05, first price $11 at 9:57:32 (opened $12, minimum $11.10). Sotomayor reached it 9:58:47, first price $5 at 9:58:57 (opened $5.50, minimum $5.27). World Action $12 at 9:58:57, bet 9:58:59, cut to $8 in those two seconds.
- **Hamilton R2 (Tue 5 Jan), opened Sat 2 Jan:** My Uncle Did It reached the bot 10:12:27, bet 10:12:31, $6 cut to $5 the same second, on for $118 at $5 at 10:12:32.
- **Alice Springs R1 (Sun 3 Jan), opened Sat 2 Jan:** Machine Man reached the bot 10:05:47, first price $7 at 10:06:15, on for $83 at 10:06:16 (Betwatch's first price was $5.50, 8 minutes late).
- **Hamilton R4 (Tue 5 Jan), opened Sat 2 Jan:** the order on Vanara Princess (scratched Fri 10:08pm) was retried from 10:14:25 to 10:15:08, 43 seconds, "The runner was scratched" each time, with the other orders of the race queued from 10:14:26. Worth asking in the next email: can the bot stop after the first "scratched" reply?
- **Hamilton R6, R7 (Tue 5 Jan), opened Sat 2 Jan:** Dobkins reached the bot 10:17:09, $8 at 10:17:13, on for $116 at $7 at 10:17:29 (the $31 step at $7 not accepted). Becauseyou're Mine reached it 10:19:03, first price 10:19:32, on for $148 at $3.70 at 10:19:33.
- **BetMatic's status ran minutes late (Sat 2 Jan):** both bets were on by 10:19:33, but at 10:21am the status still said "no placement yet" with no bot steps. It showed them at 10:24am.
- **Moruya R2 (Mon 4 Jan), opened Sat 2 Jan:** Rogue Nation reached the bot and was bet at 10:39:33, "odds changed to 6.5" at 10:39:34 (opened $8, minimum $6.66).
