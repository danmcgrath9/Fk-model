# Problems the routines hit

One dated line per problem a scheduled routine found in its environment: a workflow cancelled or failed, a key refused,
the database read-only, a script missing, a data source late. Never a key, a password or file contents. The next message
to the founder carries any new line. Started 9 Dec 2026 (routine audit, docs/ROUTINE_AUDIT_2026-12-09.md, H1).

- 2026-12-07 to 2026-12-08: the database was read-only (disk full after the weekly move); pulls failed until fk.entries was rebuilt on 8 Dec.
- 2026-12-08 4:18pm: fk-allstates joined the fk-daily-pull queue and GitHub cancelled the waiting Kyneton riders re-price; the retry finished after Kyneton's market opened. price_run.py now dispatches a cancelled run once more.
- 2026-12-10 overnight: the container was replaced; the Fk-model clone and the scratch folder were lost and rebuilt (rebuild_model.sh). The fresh clone was shallow, so waitexp.sh could not see the experiments branch (fixed by adding its refspec) and the trackers dated every model file to today and picked the wrong ones; deepened to 25 Sep and re-run before settling, so no wrong figure was committed.
- 2026-12-11 8:32am: the rebuilt single-branch clone could not see the pricing branch, so the morning run stopped ("success without pushing its pricing files"); refspec added and the run resumed from it (--inputs-run), done 8:41am.
- 2026-12-11 9am: Betwatch's Sportsbet 9am price sat 30%+ above every other bookie on 1 in 5 VIC runners (Geelong R9 Lantana $18 against $6.50-$7); all 14 of blend_9am_v2's horses rested on it, and without Sportsbet none qualified. No 9am bets.
- 2026-12-11 11:30am: the lost scratch folder held the other meetings' pages, so the 11:15 re-price rebuilt the Saturday and Sunday day pages with only Stawell and Moe; the Healesville, Pakenham Park and Bendigo pages were restored from their published copies and both day pages rebuilt in full before publishing.
- 2026-12-12 5:15am: Form King refused the live key (HTTP 401 Unauthorized) on every call since 2:49am; the 5:14 results pull for Cranbourne and Geelong (Fri 11) failed on both tracks, so nothing is settled yet.
- 2026-12-12 8:40am: Betwatch's Sportsbet 9am price again sat 30%+ above the other bookies on 1 in 7 VIC runners (Pakenham R10 Test Of Love $3.70 against $2.30 everywhere else); all 7 of blend_9am_v2's horses rested on it, and without Sportsbet none qualified. No 9am bets.
- 2026-12-14: Bendigo and Moe (Sun 13 Dec) prices files never got the open market (pricing paused from 12 Dec), so the open book has no Sunday bets; the cards settled on their own prices. Fri to Sun settled a day late, after the pause.
- 2026-12-14 10:07pm: Mornington (Wed 16 Dec) priced at 10pm, after its market opened at about 2:40pm (pricing routines still paused), so its sheet of record is empty and nothing counts in the open book; 3 horses would have filled at Form King's open (Winner Dragon, Luna Vega, Avenues).
- 2026-12-15: Seymour Thu 17 Dec, all 71 BetMatic orders failed at the open (4:10pm): TAB account balance $0.35, below the minimum stake. Also: fk-betmatic check and status printed session names into the public Actions logs; fixed in e968674f (old run logs still carry them).
- 2026-12-16 11:28: Cranbourne Fri 18 Dec send refused: the BetMatic bot signed out at 9:45pm Tue 15 Dec (0 bot machines connected, every session bot_running false). Also the check printed the bot's session nickname in the connect log (public Actions log); fixed in 7d125369.
- 2026-12-16 1:45pm: Sandown Sat 19 Dec market opened race by race from 1:22pm (R4 1:22, R8 1:23, R1 1:29, R9 1:34); BetMatic fired 18 orders and TAB skipped every one, balance below min stake. One was in range at the open (R9 Bel Mezyaan $6.50, $86).
- 2026-12-17 5:20am: Form King has no Betfair SP for Mornington Wed 16 Dec R6 (0.0 on every runner), so R6 is not settled in the back book or the rules. The open book is unaffected (its R6 horse, Avenues, was scratched).
