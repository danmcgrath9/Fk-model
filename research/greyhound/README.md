# Greyhound model: Phase 1, the data question (25 Oct 2026)

Brief: docs/GREYHOUND_MODEL_BRIEF.md. This file answers section 3.1: for each source, what it holds, how far back,
how it is accessed, what the terms allow, and what it costs. **No data has been downloaded and no model code written.**
The founder approves a source before anything is pulled.

## How this was researched, and what that means for the terms

This cloud session cannot open the racing sites directly: grv.org.au, topaz.grv.org.au, fasttrack.grv.org.au,
historicdata.betfair.com, developer.betfair.com, betfair.com.au/hub and betfair-datascientists.github.io all fail
(DNS or proxy refusal). Everything below comes from search-engine extracts of those pages, not from reading the pages
in full. That is good enough to say what each source is and who can get it. It is NOT good enough to say a source's
terms allow our use: no terms page was read end to end. **Before any download, the founder (or a session with those
hosts allowed) reads each terms page in full.** The pages to read are listed under each source.

## The answer in one table

| Source | What it holds | How far back | Access | Terms (as far as seen) | Cost |
|---|---|---|---|---|---|
| **Topaz** (GRV's data API, issued through Betfair AU) | Fields, form and results for every Australian state and NZ (jurisdiction codes VIC, NSW, QLD, SA, WA, TAS, NT, NZ); box, finishing position, start price; bulk pull by jurisdiction and month | January 2020 | API key on request: email automation@betfair.com.au (AU/NZ customers). Two older pages say api@betfair.com.au | Key needs: an active Betfair AU account, a deposit made, bets in **at least 100 markets**, and an intent to use the data **for wagering**. First **3 months** for model building; keeping it needs ongoing wagering. Read-only, non-wagering use goes to GRV instead | No price found; reads as free to eligible customers |
| **GRV direct** (Race Data page and API) | Isolynx tracking data: first, mid and home splits, 50m/300m/last-100m times, distance to rail, cumulative and section splits, at The Meadows, Sandown, Healesville, Traralgon (Cranbourne to follow) | Not stated | CSV/JSON on Google Drive **being discontinued** (GRV, June 2026); replacement is an API by email request to GRV | API is **"for personal use only"**. GRV warns these times can differ from the official FastTrack times (two timing systems) | Not stated |
| **FastTrack / state websites** (fasttrack.grv.org.au, thedogs.com.au and the like) | Fields, form, results, grading | Years | Website | thedogs.com.au (GRNSW): "personal, non-commercial use only", no copying, reproducing or republishing without written permission. **Not a source: no scraping** | Free to view |
| **Betfair Hub CSVs** (Betfair AU data science team) | One row per runner per race: BSP, pre-play and in-play weighted average price, max/min matched price and volume, `BEST_AVAIL_BACK_AT_SCHEDULED_OFF`; place BSP not confirmed | The listing shows yearly ANZ greyhound files 2020-2025 and monthly for 2026; another Hub page says January 2023. Settle by opening the listing | Free download, no login | Not seen | Free |
| **Betfair BSP files** (promo.betfair.com/betfairsp/prices) | BSP per runner, greyhounds from UK, Ireland and Australia | 28 May 2008 | Free CSVs | Not seen | Free |
| **Betfair Historic Data** (historicdata.betfair.com, Stream API format) | Every price change in the market: BASIC = last traded price each minute, no volume; ADVANCED = each second with volume; PRO = 50ms with volume | Many years (check per country) | Buy per month or year; AU/NZ customers are told to contact Betfair AU directly | Data licence on the site, not seen | BASIC free; greyhounds ADVANCED **£49/month or £499/year**, PRO **£150/month or £1,499/year** (from a support page about 16 months old; 12-month bulk discount on request) |
| **Bookmaker opening prices, historical** | Nothing found that sells timestamped bookmaker opens for Australian greyhounds. DynamicOdds shows fluc charts (consumer tool, no export or API found); TxODDS sells odds history "for back-testing" but does not say greyhounds; Sportbex and BetsAPI sell live odds | n/a | Quote on request | Not seen | Unknown |
| **Bookmaker opening prices, recorded forward** | TAB's own price at the open, read by our BetMatic bot session (the odds request already takes the code `"Greyhounds"`, betmatic/API_NOTES.md) | From the day we start | Already built for gallops | Ours | Already paid ($199/month BetMatic) |

## What this means for the brief

1. **Form, fields and results: Topaz is the source**, if the founder qualifies and accepts its terms. It is the only
   official, bulk, all-states route found, it goes back to January 2020 (nearly six years, against a target of twelve
   months), and it is issued for exactly what we do: building a model to bet with. Nothing else found comes close.
   GRV's own API adds sectionals at four Victorian tracks, but only for personal use.

2. **BSP and place BSP: free.** The Hub CSVs and the promo BSP files cover the brief's "results (BSP, place BSP)"
   need at no cost, subject to reading their terms and confirming place BSP is in the Hub file.

3. **The timestamped opening price is the gap, and it is the hard requirement.** No historical bookmaker open for
   dogs was found anywhere. Three ways round it, best first:
   - **Record TAB's open from now**, through BetMatic, for every Victorian greyhound race. This is the price we
     would actually bet at, so it is also the most honest. The gallops README already found that back-filled opens
     and live opens are not the same quantity (+41.9% back-filled against -11.6% live); a forward-recorded open
     avoids that trap. The cost is time: a usable holdout needs months.
   - **Buy the Betfair ADVANCED stream** (£499 a year for greyhounds, if the price still holds) and use the first
     exchange prices after the market forms as a proxy open. Caveat: early exchange markets on Australian dogs are
     thin, so the first exchange price is not a bookmaker's open and may be no market at all. It would measure
     whether early prices are softer than BSP, not whether TAB's open is.
   - **Ask TxODDS for a quote** on Australian greyhound odds history. Unknown whether it exists.

   Which bookmaker opens first for dogs, and when, was not found anywhere; it is a thing to measure by recording.
   One Racing Queensland document refers to greyhound and harness markets opening the day before meetings.

## Questions that are the founder's, before anything is pulled

1. **Topaz eligibility.** Does the founder hold a Betfair AU account, funded, with bets in 100+ markets? Keeping the
   key needs "ongoing wagering", and the brief's betting is at TAB through BetMatic; the BSP lay rule would be
   Betfair wagering. Ask Betfair whether wagering elsewhere counts.
2. **Publishing.** The gallops model posts tips and runs a members' list. Topaz is issued for wagering; GRV's API is
   personal use only; thedogs.com.au forbids republishing. Whether a price we derive from Topaz data may be posted is
   a question to put to Betfair and GRV in writing before any greyhound tip is published.
3. **Race-fields law.** Victoria's Gambling Regulation Act 2003 and NSW's Betting and Racing Act 1998 require
   approval to "use" or "publish" race fields, but they are written for wagering service providers. As a punter and
   tipster we are probably outside them; that is a reading, not advice, and worth one question to a lawyer before
   tips are published.
4. **Start recording TAB greyhound opens now?** It costs nothing extra and every week not recorded is a week of
   holdout lost. Needs a check that BetMatic's TAB bot answers greyhound odds requests.
5. **Buy ADVANCED stream data?** Not yet: only once Topaz is in hand, and only if the forward recording looks too slow.

## Pages to read in full before any download

- Topaz: https://betfair-datascientists.github.io/modelling/topazTutorial/ and the terms issued with the key
- GRV Race Data: https://www.grv.org.au/racedata/ and GRV's site terms
- thedogs.com.au terms: https://www.thedogs.com.au/terms-of-use ; GRNSW race fields: https://www.grnsw.com.au/policies/wagering/race-fields-information-use
- Betfair Hub CSV listing: https://betfair-datascientists.github.io/data/dataListing/ and https://betfair-datascientists.github.io/modelling/dataSources/
- Betfair Historic Data: https://historicdata.betfair.com/ (licence, current prices) and https://support.developer.betfair.com/hc/en-us/articles/360019984158-Are-bulk-purchase-discounts-available
- Betfair BSP files: https://promo.betfair.com/betfairsp/prices

## Not done, on purpose

No canonical tables, no download, no model code (brief section 0 and the founder's instruction). Harness was not
researched: the brief does harness only if greyhounds work. The other states' own data terms (QLD, SA, WA, TAS, NZ)
were not found individually; Topaz covers all of them, so they matter only if Topaz is refused.

## Topaz: chosen 25 Oct 2026 (founder: "Okay let's do topaz"), built and waiting for the key

- **The request, changed the same day (founder: "let's deal with them directly and not using it for betting purposes
  yet, but using it for modeling and potentially betting")**: the key is asked of GRV directly, not Betfair. The
  email was SENT 25 Oct 2026 (about 7pm Melbourne) to racedata@grv.org.au, the address the founder read off the Race Data
  page (masked in every copy reachable from here). It says it is research now and may become betting on the
  founder's own account later, and asks for the terms, whether personal-use access covers that later betting or it
  needs the Betfair-issued key, what data the access includes, and history depth and rate limit. No tips will be
  built on it (founder, 25 Oct 2026), so publishing was taken out of the email. The earlier Betfair draft (automation@betfair.com.au) is held,
  unsent: it is the route if GRV says betting needs it.
- **The code**: `greyhound/topaz.py` (client) and `greyhound/pull.py` (bulk runs, one gzipped JSON per state and
  month, resumable, current and previous month always re-pulled), tested in `tests/test_topaz.py` against a fake
  session (13 tests: key header, key never in a repr or error, 404 = no data, 429/5xx retried with Retry-After,
  401 not retried, budget, resume, atomic writes, the terms guard, probe prints column names and never a row).
- **Endpoints are from the unofficial Topaz-api wrapper** (PyPI 0.0.7, MIT): `/api/health`,
  `/api/bulk/runs/{STATE}/{year}/{month}`, header `X-API-Key`. The official docs (topaz.grv.org.au/docs) could not
  be opened from here, so the first run is `mode=probe`, which checks the server answers and lists one day's columns.
- **Two guards before any call**: the `TOPAZ_API_KEY` repository secret, and the repository variable
  `TOPAZ_TERMS_READ=yes`, which the founder sets only after reading the terms that come with the key.
- **Where the data lives**: the `greyhound-history` release, like AFL and NBL. Never in git (`greyhound/cache/` is
  ignored).

When the key arrives: add it as the secret, read the terms, set the variable, run **Actions > gh topaz** with
mode `probe`, then `pull` for VIC from 2020-01. The column list from the probe decides the canonical tables.

## The GRV Race Data page, as read by the founder (25 Oct 2026)

- The page publishes **Isolynx tracking data** for Victorian tracks with the system installed (Sandown, The Meadows,
  Healesville, Traralgon), per meeting, as CSV files and a data summary. The newest meetings listed in the founder's
  copy are 8 to 15 June, so the page may have stopped updating when GRV announced the change below.
- Measures: approximate beam positions; first, mid and home splits; 50m, 300m and last 100m; average distance to the
  rail; cumulative splits; speed in km/h.
- **GRV's own caveats**: the data can carry occasional errors (flagged where known); it varies between tracks and
  distances; Isolynx times can differ from the official FastTrack times because the tracking unit sits between the
  dog's back and neck; **Isolynx times are not official**. A model built on these has to treat them as a separate
  measure from the official split times, never mix the two in one column.
- **Access**: the PDFs and the Google Drive CSV/JSON copies are to be discontinued; the alternative is an API "for
  personal use only", requested from racedata@grv.org.au. Nothing has been downloaded from the page or the Drive.

## Recording opening prices ourselves (founder, 25 Oct 2026: "let's record it ourselves from now on")

No history of timestamped bookmaker opens exists for Australian dogs, so we build one from now. Built, not yet run.

- **How**: `betmatic/greyhound_opens.py` asks our own BetMatic bot for every bookmaker's price on each upcoming
  Victorian greyhound race (the same odds request the gallops watcher uses, code `Greyhounds`). Read-only: no bet is
  ever placed. Rules in `greyhound/opens.py`, 10 tests in `tests/test_greyhound_opens.py`; a dry run against a fake
  BetMatic exercised the loop end to end before commit.
- **The open is a window, not a guess**: a race is polled every 3 minutes until a bookmaker prices it; the open
  happened after the last answered poll without a price and at or before the first poll with one. Both times are
  kept. A bookmaker already priced the first time we looked is recorded with `open_known` False and must never be
  used as an open: the gallops lesson, back-filled opens +41.9% against live opens -11.6%. A poll BetMatic did not
  answer is never read as "closed", because no answer can mean the bot is off. After TAB opens, a race is polled
  every 20 minutes until the jump to see the price move.
- **One request at a time**: an odds answer does not name its race, and the gallops logs show answers arriving late
  (up to 37 seconds) or twice. So an answer is filed only if it arrives while that race's request is the only one
  open; anything else is logged as unattributed and never filed.
- **Only the next race per venue and number**: an odds request names venue and race number, and BetMatic answers for
  the NEXT such race, so tomorrow's R3 at a track racing today is not polled until today's R3 has run.
- **Output**: per race day `opens-YYYY-MM-DD.csv.gz` (date, venue, race, start, runner, bookie, open_known, closed_at,
  first_seen_at, first_price, last_seen_at, last_price), merged across runs so an open caught earlier is never replaced;
  and a raw log of every message per run. Kept on the `greyhound-history` release, never in git.
- **What the first run settles**: whether BetMatic's TAB bot answers greyhound requests at all; whether it answers
  for a race whose market is not up yet (if it does not, no open window can be caught and the method needs a rethink);
  whether BetMatic's startTime is Sydney time (the run prints a raw sample beside how it was read); when TAB opens
  dogs, and which bookmaker opens first.

### Where it runs: a founder decision

The bot only answers while the bot machine is on with its TAB session running, so recording needs that machine on
from early morning to about 11pm, every day. The recorder itself cannot live on GitHub day to day: a job stops at 6
hours, and recording all day would use roughly 40,000 Actions minutes a month against the 2,000 to 3,000 a private
repo gets free. Options: run the script on the bot machine itself (free; it is on anyway), or a small cloud server
(about $6-10 a month). The `gh greyhound opens` workflow (manual, up to 5.7 hours) is for the first test runs.

## Opening prices from BetMatic's Market Open trigger (founder, 25 Oct 2026: "With betmatic there's a feature to have a script waiting for market open")

The better route, and the one to test first, because it needs no machine kept on: short GitHub jobs send and collect.

- **How**: for every runner, a Market Open instruction to TAB that can never fill: minimum odds $1,000 AND maximum
  odds $1.01 (no price meets both), $1 stake, one attempt, one session, no boosts. When TAB opens the market,
  BetMatic's bot fires it, the odds check refuses it before anything reaches TAB, and BetMatic keeps the refusal with
  `current_odds` (TAB's price the bot saw) and `created_at` (when it fired).
- **Why we know the record shape**: our gallops history already holds 168 such refusals ("Current odds is less than
  the notification odds.", amount 0, submit_time null), and Geelong 21 Oct R5's are stamped 11:45:19, the minute the
  founder saw TAB open that race (2026-10-21-geelong-book-opens.md).
- **What a record is, honestly**: TAB's price when BetMatic fired, which is the open only when BetMatic fired on
  time. It has not always: at the same meeting R3 fired at 4:11pm and R1-R2 never fired (betmatic-book.md). A record
  fired within 2 minutes of our sending it means the market was already up and is marked `open_known` False. Before
  any record is trusted as an open, BetMatic's punctuality on dogs is checked against `betmatic/greyhound_opens.py`
  (our own odds requests) on test days.
- **Code**: `greyhound/open_probe.py` (rules, 7 tests in `tests/test_greyhound_open_probe.py`),
  `betmatic/greyhound_open_probe.py` (send / collect; DRY RUN by default; stops at the first refusal from BetMatic;
  collect stops loudly if any record shows money staked), workflow `gh greyhound probe`. Dry run, real-mode run
  and collect were exercised against a fake BetMatic before commit.
- **Open questions only a live test answers**: whether BetMatic accepts a maximum below the minimum (if it refuses,
  the fallback is the minimum alone, the guard the 168 gallops refusals already prove); whether the refusal message
  is the same for dogs; whether BetMatic objects to a few hundred refused instructions a day.
- **First live test, needs the founder's OK in chat**: one race (limit 8), the next Victorian meeting, then collect
  after it runs.

## Test 1: Betfair's free ANZ greyhound files (25 Oct 2026)

Run: `fk harness betfair` (run 40177722771) with the 15 greyhound files and the harness session's two scripts
unchanged (`research/harness/profile_betfair.py`, `research/harness/t_bsp_sharp.py`); they read the shared ANZ file
layout. Terms: the data listing page's only condition is its disclaimer (no warranty, own risk), read 25 Oct through
`fk read terms` by the harness session. Files downloaded fresh from Betfair inside the run; nothing stored or committed.

### What the files hold

- 2,453,636 runner rows, 2020-01-01 to 2026-09-30; 4,778 duplicate (market, selection) rows, because two monthly
  files overlap a day (2020-03 starts 29 Feb, 2020-08 starts 31 Jul). After removing them: 2,448,858 runners in
  338,996 win markets.
- Races by state: VIC 99,938, NSW 85,588, QLD 48,684, NZ 32,529, SA 32,071, WA 25,943, TAS 10,057, NT 4,186.
  Victoria alone is about 1,200 races a month: the brief's "12+ months of Victorian history" is there many times over.
- Per runner: win and place BSP and BSP volume; pre-play max, min, last and weighted average price (WAP) and volume;
  best back and lay at the scheduled off and the book percentages; win and place result; track, distance, grade
  (RACE_TYPE, 145 spellings that need mapping: Gr5, Mdn, Heat, "Gr4/5" ...), box (TAB_NUMBER), dog name, scheduled
  and actual off time.
- **Not in the files**: any opening price (the earliest price is the pre-play max/min/WAP, not a timestamped open);
  no form, times or splits. In-play columns are empty (no in-play betting on Australian dogs).
- **Gaps**: win BSP is missing on 11-17% of runners from Jan to Oct 2020 (except April), and 0-1% from Nov 2020 on.
  Place BSP is filled on 86% of rows overall.

### How sharp is BSP? (races with 4+ runners priced and exactly one winner)

305,093 Australian races, 2,202,864 runners. Median BSP book 1.003 (sum of 1/BSP per race).

| BSP band | runners | wins | expected (1/BSP) | A/E | back ROI at BSP, before commission |
|---|---|---|---|---|---|
| $1-$2 | 78,790 | 48,118 | 48,308.7 | 0.996 | -0.5% |
| $2-$3 | 147,342 | 59,550 | 59,374.8 | 1.003 | +0.4% |
| $3-$4 | 166,325 | 47,821 | 48,017.5 | 0.996 | -0.5% |
| $4-$6 | 269,919 | 55,191 | 55,558.2 | 0.993 | -0.7% |
| $6-$8 | 198,683 | 28,798 | 28,956.8 | 0.995 | -0.5% |
| $8-$11 | 207,012 | 22,243 | 22,306.4 | 0.997 | -0.2% |
| $11-$16 | 248,519 | 19,151 | 19,149.6 | 1.000 | +0.0% |
| $16-$21 | 151,082 | 8,394 | 8,359.6 | 1.004 | +0.6% |
| $21-$31 | 197,992 | 7,870 | 7,902.7 | 0.996 | -0.3% |
| $31-$51 | 188,706 | 4,752 | 4,857.9 | 0.978 | -2.4% |
| $51+ | 348,481 | 3,205 | 3,369.6 | 0.951 | -9.9% |
| all | 2,202,864 | 305,093 | 306,161.9 | 0.997 | -1.9% |

Winner log loss on the same 303,238 Australian races (lower is sharper): **BSP 1.5044, pre-play WAP 1.5067, best back
at the scheduled off 1.5070.** The two date halves agree (A/E 0.996 and 0.997; BSP log loss 1.5159 and 1.4926).
By state, longshots ($21+) are most over-bet in WA (A/E 0.901) and SA (0.963), and slightly under-bet in NSW (1.022).

### What it means

1. **BSP on Australian dogs is fair from $1 to $21**: A/E within 0.7% of 1.000 in every band, both halves, every year.
   Backing at BSP is the brief's "expect about zero", confirmed before commission and negative after it.
2. **The favourite-longshot bias is at the top end only**: runners over $31 win 2-5% less often than BSP says. A lay
   at BSP over $51 makes +9.9% of the backer's stake before commission; commission comes off every winning lay, so
   most of that goes, and it is a known effect, not a model's edge. Not an angle until a test with commission, in
   two halves, says so.
3. **The model's bar**: BSP's 1.5044. A model is informative where it beats the price it bets into; the open is not in
   these files, so that comparison waits for recorded opens (the BetMatic probe) or the brief's Phase 2.
4. **These files are the results-and-BSP half of the history** (box, grade, distance, track and result for 339,000
   races, free). Form, run times and first splits still need Topaz.

## The repository is public (checked 25 Oct 2026)

fk-model is a public repository, so its releases and Actions artifacts can be downloaded by anyone. Two corrections
follow. (1) The Actions-minutes figure in "Where it runs" above assumed a private repository; Actions are free on a
public one. (2) GRV's API is "for personal use only", so Topaz data must never be stored on a release here:
`gh topaz` now refuses to pull while the repository is public (the probe, which prints only column names and fill
rates, is still allowed). Private storage, or a private repository, has to be chosen before the key arrives.

## Plan: our own base ratings, Form King's job for dogs (founder, 25 Oct 2026: "Yeah nice")

There is no Form King for greyhounds, so the per-run benchmarks the gallops model leans on are built from raw results.
Needs Topaz runs carrying time, first split, margin and in-run positions (the probe confirms); nothing is built first.

| Form King (horses) | Ours (dogs) | Built from |
|---|---|---|
| Par per track, distance, class | Par per track, distance, grade | Winning times of EARLIER races only |
| Track speed on the day | Meeting variant | That meeting's times against par |
| Speed / vs-track rating | Run rating, in lengths | Time against par and the variant |
| Sectional / last-600 benchmarks | First-split rating | First split against the track-distance par (early speed decides most dog races) |
| vs-class rating | Class rating | Who beat whom, updated race by race |
| Peak and recent ratings | Best and recent ratings | The dog's own runs |
| (debut runners) | Trial ratings | Topaz trial results |

Rules carried from the gallops: point-in-time only (a par or variant uses nothing from the race day onward); reset
pars at a track change (resurface, rail move, new distance) rather than averaging across it; Isolynx times kept apart
from official times; stewards' comments used for interference if Topaz carries them. Judged only by whether a model on
these ratings beats the opening price and BSP (winner log loss 1.5044), by month, in both date halves.

## Test 2: box bias, and whether BSP already prices it (25 Oct 2026, `research/greyhound/t_box_bias.py`, run 40182088401)

305,093 Australian races, 2,202,864 runners, 260 track-distances. TAB numbers 9-10 (50,679 reserves who took a
scratched dog's box, real box unknown) stay in their races but out of the box rates.

| box | runners | win rate | field-size share | wins / share | A/E at BSP | A/E first half | A/E second half |
|---|---|---|---|---|---|---|---|
| 1 | 290,717 | 19.1% | 14.1% | 1.35 | 0.988 | 0.984 | 0.992 |
| 2 | 287,760 | 15.8% | 14.1% | 1.12 | 0.993 | 0.986 | 0.999 |
| 3 | 243,246 | 13.1% | 13.4% | 0.98 | 1.007 | 0.997 | 1.016 |
| 4 | 285,341 | 13.3% | 14.1% | 0.95 | 1.000 | 1.002 | 0.998 |
| 5 | 233,501 | 12.3% | 13.7% | 0.90 | 1.010 | 1.007 | 1.014 |
| 6 | 247,680 | 11.9% | 13.6% | 0.88 | 1.010 | 1.012 | 1.008 |
| 7 | 278,182 | 12.4% | 13.9% | 0.89 | 1.009 | 1.016 | 1.003 |
| 8 | 285,758 | 13.5% | 14.1% | 0.96 | 0.970 | 0.981 | 0.959 |

By track and distance (2,000+ races; box 1's wins against its field-size share): from 1.76 at Richmond 401m, 1.71
Albion Park 395m and 1.61 Sandown Park 515m down to 0.95 at Capalaba 366m, where box 8 is the strong box (1.38). The
full table is in the run log. A/E at BSP by box stays mostly within about 0.05-0.15 of 1 per track-distance, noisy at
these sample sizes.

Does a point-in-time box rate (that track and distance, earlier days only, shrunk 200 starts toward the national rate
for the box) add to BSP? Fit before 19 Jun 2023, scored on the 152,470 races after (12 races left out because a
runner's BSP chance was zero: bad BSP rows, e.g. at Capalaba):

| model | BSP weight | box weight | test log loss |
|---|---|---|---|
| BSP alone | 1.004 | - | 1.49255 |
| BSP + box rate | 1.005 | -0.005 | 1.49255 |

The box rate alone, with no prices, is 1.95243 against 1.96646 for equal chances.

**What it means**: the box is real and large (box 1 wins 35% more than its share, 76% more at Richmond 401m), and the
market has priced it completely: at BSP the box adds exactly nothing. Box 1 and box 8 are, if anything, slightly
over-bet at BSP (A/E 0.988 and 0.970, both halves). The box stays in the model as a feature, because the interaction
with a dog's early speed and its neighbours' is where any edge would be, but box on its own is not an angle.

## Test 3: Betfair's Iggy model against BSP (25 Oct 2026, `research/greyhound/t_iggy.py`, run 40181694455)

Iggy's daily results files (free, same data listing; V1 to Aug 2024, V2 since) joined to the ANZ files by market and
selection. Columns: Date, Track, Race Name, Race, MarketId, SelectionId, Rug, Dog, Rated Price, Early Speed,
WIN_RESULT, WIN_BSP, PLACE_RESULT, PLACE_BSP, WIN_VALUE. Kept: 278,526 Australian races (31 Mar 2020 to 30 Sep 2026)
where Iggy priced every runner with a BSP, 4+ runners, one winner. Iggy's rated prices renormalised per race.

Winner log loss on the same 277,455 races (lower is sharper):

| group | races | Iggy | BSP | pre-play WAP |
|---|---|---|---|---|
| all | 277,455 | 1.7023 | 1.5074 | 1.5095 |
| V1 (to Aug 2024) | 188,352 | 1.7260 | 1.5167 | 1.5184 |
| V2 (from Aug 2024) | 89,103 | 1.6524 | 1.4878 | 1.4907 |
| 2025 | 43,346 | 1.6565 | 1.4947 | 1.4965 |
| 2026 | 27,841 | 1.6329 | 1.4639 | 1.4687 |

Iggy's calibration (wins against its own chances): $1-$2 0.820, $2-$3 1.034, $3-$4 1.077, $4-$6 1.051, $6-$8 0.990,
$8-$11 0.938, $11-$16 0.913, $16-$21 0.900, $21-$31 0.887, $31-$51 0.886, $51+ 1.049. It is too sure of its short
favourites and too generous to $8-$51 runners.

Does Iggy add to BSP (fit before 7 Jul 2023, score the 139,186 races after)? BSP alone 1.49680; BSP + Iggy 1.49676,
Iggy's weight -0.028. **Nothing.** Backing at BSP where BSP is at least k times Iggy's fair price, flat 1 unit:

| k | half | bets | wins | A/E at BSP | ROI before commission | after 8% |
|---|---|---|---|---|---|---|
| 1.2 | first | 512,143 | 29,783 | 0.983 | -3.1% | -10.3% |
| 1.2 | second | 524,810 | 29,727 | 0.987 | -4.3% | -11.5% |
| 1.5 | first | 400,473 | 17,760 | 0.976 | -3.4% | -10.8% |
| 1.5 | second | 412,533 | 17,418 | 0.976 | -5.8% | -13.0% |
| 2.0 | first | 280,416 | 8,923 | 0.979 | -4.0% | -11.5% |
| 2.0 | second | 293,285 | 8,579 | 0.965 | -7.0% | -14.2% |

**What it means**: the best free Australian greyhound model is far behind BSP (1.70 against 1.51; V2 1.65 against
1.49), badly calibrated, adds nothing to BSP and loses where it disagrees with it. Iggy is not the bar; BSP is. One
thing in its files is worth keeping: an **Early Speed** rating on every runner since 2020, which no other free source
has. Whether it adds to BSP is a separate test, and it is a candidate feature for the first-bend layer until Topaz's
first splits arrive.

## Test 4: model v0, our own price from the free files only (25 Oct 2026, `research/greyhound/gbm_v0.py`, run 40182657412)

Founder: "we want to build our own model to be better than Iggy and we can bet early." v0 is what the free data can
do before Topaz: no run times, splits, margins or finishing positions (the Betfair files have only win/place results).
Inputs, all from earlier days: the dog's past BSPs, wins, places, results against the market (won minus 1/BSP), days
since its last run, last box, distance change, same track; the race's box, box rate (point-in-time), field size,
distance, track, state, grade; each also relative to the field. LightGBM, softmax within the race, trained on the BSP's
chances (the gallops recipe) and, as a check, on winners. Fit before 19 Jun 2023 (152,611 races), rounds and blend
chosen 19 Jun 2023 to 25 Jan 2025 (75,282), scored once from 25 Jan 2025 (77,200; 68,174 with every price present).

| price (last quarter, same 68,174 races) | log loss | first half | second half |
|---|---|---|---|
| v0, trained on BSP chances | 1.6743 | 1.6868 | 1.6619 |
| v0, trained on winners | 1.6841 | 1.6972 | 1.6713 |
| Iggy (V2 in this window) | 1.6460 | 1.6585 | 1.6338 |
| pre-play WAP | 1.4848 | 1.4991 | 1.4708 |
| BSP | 1.4818 | 1.4975 | 1.4664 |

Blended with the market (weights fitted on the middle quarter): v0 + WAP 1.4844 (+0.0004 on WAP alone), v0 + BSP
1.4817 (+0.0001), with v0's weight slightly negative both times. Every month of the 21 scored: v0 behind Iggy by
0.015 to 0.057, and both far behind BSP. Top inputs: the dog's last-5 average BSP against the field's (28%), place rate
against the field's (19%), win rate (9%), last BSP (7%).

**What it means**: from these files v0 is mostly a summary of the market's past opinion of each dog, and it neither
beats Iggy (1.674 against 1.646) nor adds anything to the market. That is the expected answer and the useful one: the
free files hold no running form, and running form (times, first splits, margins, in-run positions) is exactly what
Iggy uses and what Topaz supplies. Beating Iggy and finding something the early market misses waits on Topaz.

The "+ Iggy early speed" fit in this run is not a test: Iggy's files carry Early Speed only from January 2024 (the
2020-2023 files have no such column), so the training window above never saw it and the fit came out identical to
v0. Rerun on a window starting 1 Jan 2024 (Test 4b).

### Test 4b: the same, from January 2024, with Iggy's early speed (run 40183623864)

127,012 races from 1 Jan 2024 (dog histories still use every earlier run). Fit before 10 May 2025 (62,817), rounds
and blend 10 May 2025 to 13 Jan 2026 (31,745), scored from 13 Jan 2026 (32,450; 26,702 with every price present).
Leak check: the dog Iggy rates fastest early wins 22.4% against a BSP chance of 22.4% (A/E 1.000), so the rating does
not know the result, and the market already prices it exactly.

| price (same 26,702 races) | log loss | first half | second half |
|---|---|---|---|
| v0, BSP chances | 1.6588 | 1.6669 | 1.6507 |
| v0, winners | 1.6731 | 1.6806 | 1.6657 |
| v0 + Iggy early speed | 1.6542 | 1.6612 | 1.6472 |
| Iggy | 1.6346 | 1.6405 | 1.6287 |
| pre-play WAP | 1.4703 | 1.4772 | 1.4634 |
| BSP | 1.4654 | 1.4717 | 1.4593 |

Blends with the market: + WAP 1.4700 (+0.0003), + BSP 1.4653 (+0.0001). Early speed helps v0 a little (1.6588 to
1.6542, both halves) but v0 still trails Iggy in all 9 months and adds nothing to the market. Conclusion unchanged:
the free files cannot build a model worth betting; the next model waits on Topaz (founder, 25 Oct 2026: "V0 has no
data hahaha, let's wait for data").

## Test 5: the ratings engine, and v0 with a who-beat-whom rating (26 Oct 2026, runs 40262271801 and 40262278279)

**The engine** (`greyhound/ratings.py`, ready for Topaz; only `topaz_to_runs()`, the column mapping, waits for the
probe): point-in-time pars per track and distance (median winning time and first split of earlier races), a meeting
going variant (that meeting's winners against par, shrunk 2 pseudo-races toward 0), time and first-split ratings in
lengths (0.07 s a length), an Elo over finishing order (every pair a match; a day's changes land when the day ends),
and each dog's form as it stood at the end of the previous day, trials included. 9 tests in
`tests/test_greyhound_ratings.py`, hand-checked pieces plus a simulation where every dog's true speed is known: the
time ratings recover it at r > 0.85, the going variant beats no variant, split ratings recover early speed at r > 0.85,
and form and Elo rank dogs at r > 0.7 out of sample. That simulation caught a same-day leak (a dog racing twice in a
day saw its first run) in both the form and the Elo; both now use earlier days only.

**v0 + Elo**: the Elo built from the only finishing order the free files hold (winner first, placegetters tied second,
the rest tied behind), added to v0 and relative to the field.

| last quarter | races | v0 before (Test 4/4b) | v0 + Elo | Iggy | pre-play WAP | BSP |
|---|---|---|---|---|---|---|
| 2020-2026 window, scored from Jan 2025 | 68,174 | 1.6743 | **1.6419** | 1.6460 | 1.4848 | 1.4818 |
| first half / second half | | 1.6868 / 1.6619 | 1.6554 / 1.6285 | 1.6585 / 1.6338 | | 1.4975 / 1.4664 |
| 2024-2026 window, with early speed, scored from Jan 2026 | 26,702 | 1.6542 | **1.6228** | 1.6346 | 1.4703 | 1.4654 |
| first half / second half | | 1.6612 / 1.6472 | 1.6305 / 1.6152 | 1.6405 / 1.6287 | | 1.4717 / 1.4593 |

v0 + Elo now beats Iggy in both windows and both halves: by 0.004 over 2025-26 (ahead in 16 of 21 months, behind in
Jan-Mar and Oct-Nov 2025) and by 0.012 in 2026 with early speed (ahead in all 9 months). Blended with the
market it still adds nothing: + WAP +0.0003, + BSP +0.0001, our weight slightly negative. **What it means**: the first
real step beyond Iggy came from the strength rating, from finishing order alone; the market still prices everything v0
knows. The same Elo on Topaz's full finishing order and margins is the next step.

## Test 6: Benter's two stages on the free files (26 Oct 2026, `research/greyhound/gbm_benter.py`, runs 40262967267 and 40262973312)

Stage 1 is the fundamental model: form only (box, field, distance, the box rate, runs, win and place rates, last
start, last five, days since, distance change, same track, Elo), trained on WHO WON, no price of any kind. Beside it, a
model of the dog's market history alone (its past BSPs and how it ran against them) and, as a check, the gallops
recipe (everything, trained on BSP chances). Stage 2 is Benter's second logit: chance proportional to each input's
chance raised to a weight, weights fitted on the middle quarter, scored once on the last quarter.

**Stage 1 alone, winner log loss, last quarter:**

| | 2020-2026, 68,174 races from Jan 2025 (halves) | 2024-2026, 26,702 races from Jan 2026 (halves) |
|---|---|---|
| stage 1: form only | 1.6855 (1.6992 / 1.6721) | 1.6765 (1.6837 / 1.6693) |
| stage 1: form + early speed | not in this window | 1.6723 (1.6784 / 1.6663) |
| market history only | 1.7606 (1.7713 / 1.7500) | 1.7531 (1.7596 / 1.7467) |
| copy of BSP (check) | 1.6409 (1.6545 / 1.6276) | 1.6276 (1.6357 / 1.6196) |
| Iggy | 1.6460 (1.6585 / 1.6338) | 1.6346 (1.6405 / 1.6287) |
| pre-play WAP | 1.4848 | 1.4703 |
| BSP | 1.4818 | 1.4654 |

**Stage 2, gain over the market alone (positive = better):**

| blend | 2020-2026 + WAP / + BSP | 2024-2026 + WAP / + BSP |
|---|---|---|
| stage 1 + market | −0.0000 / −0.0002 | +0.0001 / −0.0000 |
| market history + market | +0.0003 / +0.0001 | +0.0004 / +0.0002 |
| stage 1 + market history + market | +0.0001 / −0.0001 | +0.0004 / +0.0002 |

The weights tell the same story: the market's weight is 1.01 to 1.07 and every model's is near zero or negative
(−0.075 at most), so the fitted blend sharpens the market slightly and gives our models nothing.

**What it means.** (1) Trained on winners, stage 1 is 0.045 worse than the same inputs trained on BSP chances
(1.6855 against 1.6409): with only win/place in the free files, the market's chances are a far less noisy label than
one winner per race, so the copy recipe is the better way to learn from this data, as it was for the gallops.
(2) Stage 2 finds nothing: the market already prices everything the free files hold, form, Elo and the dog's own price
history. Benter's edge came from fundamentals the public was underweighting; on win/place and box alone there is no
such gap at BSP. (3) The structure is right and stays: when Topaz's times, splits and full finishing order arrive,
stage 1 gets the inputs Benter's had, and when recorded opens exist the opening price replaces WAP/BSP as the
market in stage 2, which is the price BetMatic would actually take.

## Test 7: betting angles at BSP (26 Oct 2026, `research/greyhound/t_angles.py`, runs 40264014700 and 40264692031)

Founder: "find betting angles like our horse bets where we can send pre market slips to betmatic and get the best
odds". No greyhound opening-price history exists (TAB's or anyone's), so every angle is tested at BSP, the sharpest
price there is (Test 1): an angle that holds at BSP is a candidate for the open; one that fails at BSP needs a softer
open to work, and that test waits for recorded opens. Rules: positive after 8% commission in BOTH date halves, A/E
beside ROI, every angle printed. Structural angles over the whole period, 305,093 races, halves at the median date.
Model angles on the last quarter (77,200 races from 25 Jan 2025), models fitted before the median date. Lays are
given two ways: ROI per unit of backer's stake, and the return on the money actually at risk (the liability, BSP − 1).

**Structural angles:**

| angle | side | bets 1st / 2nd half | A/E | ROI after commission | return on money at risk | both halves |
|---|---|---|---|---|---|---|
| every runner | back | 1,101,282 / 1,101,582 | 0.996 / 0.997 | −8.3% / −9.0% | | no |
| favourites (BSP rank 1) | back | 153,121 / 153,025 | 0.998 / 1.003 | −4.9% / −4.1% | | no |
| box 1, strong box-1 track and distance (box rate ≥ 1.5×) | back | 23,955 / 29,081 | 0.993 / 1.016 | −7.5% / −6.9% | | no |
| top Elo in the race, BSP rank 3+ | back | 42,346 / 46,658 | 0.962 / 0.945 | −11.8% / −13.8% | | no |
| the same, under $11 | back | 27,307 / 28,457 | 0.969 / 0.958 | −10.4% / −10.8% | | no |
| first-up after 28+ days, under $6 | back | 23,440 / 24,624 | 1.020 / 0.990 | −3.4% / −6.5% | | no |
| distance up 100m+ | back | 63,822 / 57,730 | 1.014 / 1.005 | −6.9% / −10.0% | | no |
| distance down 100m+ | back | 66,238 / 61,224 | 1.011 / 0.990 | −6.7% / −7.2% | | no |
| first start in the files, under $6 | back | 13,306 / 8,512 | 0.988 / 0.992 | −6.7% / −7.1% | | no |
| lay every runner over $101 | lay | 84,266 / 100,026 | 0.872 / 0.881 | +7.6% / +10.1% | +0.04% / +0.00% | yes, worth nothing |
| lay every runner over $51 | lay | 168,290 / 180,173 | 0.953 / 0.950 | +0.9% / +2.9% | +0.01% / +0.00% | yes, worth nothing |
| lay $31-$51 | lay | 93,695 / 94,960 | 0.995 / 0.962 | −7.2% / −3.7% | −0.18% / −0.10% | no |
| lay $21-$31 | lay | 91,967 / 93,460 | 0.990 / 1.006 | −6.9% / −8.2% | −0.28% / −0.33% | no |
| lay box 8 at a weak box-8 track and distance (box rate ≤ 0.8×) | lay | 9,748 / 16,023 | 0.965 / 0.907 | +2.2% / +14.7% | +0.06% / +0.35% | yes, see below |
| the same, under $11 | lay | 4,073 / 6,444 | 0.974 / 0.934 | −3.7% / +0.6% | −0.79% / +0.13% | no |
| the same, $11-$51 | lay | 3,926 / 6,524 | 0.949 / 0.827 | −0.3% / +10.5% | −0.01% / +0.45% | no |
| the same, over $51 | lay | 1,749 / 3,055 | 0.713 / 0.483 | +21.6% / +53.3% | +0.17% / +0.33% | yes |
| box 8 anywhere, over $51 | lay | 20,573 / 22,645 | 0.958 / 0.891 | +2.2% / +9.6% | +0.02% / +0.00% | yes, worth nothing |
| lay the BSP favourite when its Elo ranks 5th or worse | lay | 13,383 / 14,235 | 0.992 / 1.025 | −4.5% / −8.1% | −2.03% / −3.78% | no |
| lay first-up after 28+ days, under $4 | lay | 13,513 / 14,523 | 1.018 / 0.992 | −6.7% / −4.0% | −3.77% / −2.29% | no |

**Model angles** (back where our chance × BSP is 1.2 or 1.5 and up, lay where it is 0.6 or 0.5 and down, in price
bands): all sixteen lose in both halves, for v0 + Elo and for stage 1 form only. The best back is form only, $2-$8,
edge ≥ 1.2: 18,129 / 18,169 bets, A/E 1.001 / 0.985, −6.7% / −8.1%. The best lay is form only, under $6, ≤ 0.6:
A/E 0.984 / 1.000, −3.4% / −5.5% per stake. Our models are 0.16 worse than BSP on log loss (Tests 5-6), so where they
disagree with BSP, BSP is usually right; the A/E of every "value" selection is below 1.

**What it means.** (1) Nothing backs at BSP: every back angle has A/E between 0.94 and 1.02, so before commission
they are at best level, and after 8% they lose. (2) The lays that pass are the favourite-longshot bias, which Test 1
already showed (BSP over $51 wins 5% less than it says): real, but the return on the money at risk is 0.00% to 0.04%,
because laying a $200 shot risks $199 to win 92c. Not worth a bank. The weak-box-8 longshot lay (+0.17% / +0.33% on
risk) rests on few winners (1,749 and 3,055 bets at over $51, where a $51 shot wins about one race in fifty, so a few dozen expected winners a half; the run does not print the counts); it is one cell among 31 tried, and
the box-8-under-$51 cells beside it fail, so it is noise until a third period says otherwise. (3) BetMatic sends to
the TAB, which takes back bets only, so no lay angle could go on a slip anyway. **For BetMatic slips, the only
possible edge left is the price itself: a TAB open above the dog's fair price.** That is the horse approach (a minimum
price on every slip), and it needs two things we do not have yet: recorded TAB opens to measure how often an open
beats BSP, and by how much, and a fair price good enough to trust when it disagrees with the open. On the second,
BSP is the fair price after the fact; the question for the open is whether a TAB open above our pre-race estimate of
BSP (the copy recipe, 1.6409, the best pre-race estimate we have) wins more than its price says. That test is
`t_angles.py`'s model section rerun at the recorded open, and it is the first thing to run once a few weeks of opens
exist.

## Betwatch: a possible source of TAB opening prices (26 Oct 2026, founder: "could you check betwatch")

Betwatch Pty Ltd (betwatch.com, betwatch.com.au redirects there) is an Australian odds-comparison site for
thoroughbreds, harness and greyhounds across 50+ Australian bookmakers; the website is free to sign up. Its API is
GraphQL at api.betwatch.com (key in an `X-Api-Key` header; keys by request to api@betwatch.com; no pricing page).
What the public SDK (github.com/betwatch/betwatch-sdk-python, read 26 Oct) says the API holds: races by date range
and type (`Greyhound` is one), every runner's fixed win and place price per bookmaker (`Tab` is one) with its
**flucs**, the list of price changes each with a timestamp, so the first fluc is that bookmaker's open; and the
runner's Betfair SP and back/lay. NOT known: whether past races can be queried with their flucs, and how far back.
The SDK's examples only ask for the last 2 to 7 days.

Terms (betwatch.com/terms, read through fk read terms, run 40265276223): API data "may not be used for any commercial
purpose without prior consent"; no software or service that competes with Betwatch; high-frequency or abusive use can
be cut off; the data carries no licence for third-party race fields or results. They also offer a browser extension
that fills bookmaker bet slips.

Emailed api@betwatch.com from the founder's Gmail, 26 Oct 2026 (founder: "Yep sounds good to me"), asking how far
back greyhound flucs go (TAB especially), what a key costs and its limits, and whether modelling for his own betting
is fine under the commercial-use clause. If the history goes back a few years, it replaces both BetMatic's $3,000
history and weeks of recording our own opens, and Test 7's model angles are rerun at the TAB open.

**Betwatch's answer (Jamie Watts, founder, 13 Nov 2026), and the key is on.** Price history for thoroughbreds,
greyhounds and harness goes back to November 2022 on the current API. Each bookmaker's flucs come with timestamps up
to the jump, TAB included. The first price held is the first one Betwatch picked up that day, "usually close to the
open but can miss sharp early moves", so it is not a guaranteed opening price. $99 a month after a free trial, one key
for all three codes. Rate limits are dynamic, so big pulls need pacing. "Using the data for your own models, not
shared or resold, is fine." A beta platform (free, better opening prices) has no history yet.

The founder added the key as the Actions secret `BETWATCH_API_KEY`. `greyhound/betwatch.py` with the `gh betwatch`
workflow:
- **probe** prints counts only for sample days: races, runners, TAB coverage, flucs per runner, and how long before
  the jump TAB's first price lands.
- **pull** writes month files of every Victorian greyhound race with TAB, Sportsbet and Ladbrokes flucs (the last
  price only for other bookmakers) into the repository's Actions cache, paced at a call a second. It is resumable.

Nothing is printed but counts, and nothing is stored anywhere public.

## The first open probe: Geelong R1, Tuesday 27 Oct 2026 (runs 40452957805 collect, 40453167880 diagnose)

Eight instructions, one per runner in Geelong R1 (2:42pm AEDT), sent 25 Oct 08:36-08:37 UTC, each min $1,000 /
max stake $1.01, $1, TAB, one attempt, so that BetMatic would refuse it at TAB's open and keep the price and time.

**What happened:**

- **BetMatic did fire at the open.** Every instruction carries `triggered_at` 2026-10-27 07:22:34-35 AEDT, about
  7h20m before the race and two days after it was sent (25 Oct 19:36 AEDT), so this is a genuine market-open trigger
  rather than a fire on sending. TAB opened Geelong R1's market on race morning around 7:22am.
- **The bot then skipped every one before reaching TAB.** The bot's log for each, at 07:22:40-41: "Skipped - Account
  balance is below Min Stake ($) (1)", then "Checked availability — no sessions available for this notification".
  The TAB account held less than $1, so the bot dropped the instruction before checking the price. That is why
  there is no refusal record, no TAB price and no time of fire in the bet records: `collect` reads 8 pending,
  0 usable as an open.
- **Nothing was staked.** No bet record exists for any of the eight.
- Runner 2 was scratched (the race's runner list is 1, 3-8). Result 1/4/3/6. BetMatic's stored race carries the
  Betfair SP of every runner and the tote, but no TAB fixed price.

**What it means.** The mechanism works up to the bot: BetMatic linked all eight to the right race and fired them at
TAB's open. The probe cannot record a price while the TAB account is below the $1 minimum stake, because the bot
filters on balance first. The account needs at least $1 in it, which is the founder's call because it is the same
account the gallops bets use, and the bot's TAB session must be running at the open (about 7:20am on race day for
Victorian dogs). The safety does not change: the instruction still cannot fill (min $1,000, max $1.01). The bot's
log line names the TAB account holder and this repository's Actions logs are public, so `bot_logs` now redacts the
name before printing (`redact_account`, tests in `tests/test_betmatic_redact.py`).

## GRV's answer on Topaz access (30 Oct 2026)

GRV replied on 30 Oct from Jason Adams (Fan Development & Content Lead, Customer & Commercial Development) after a
follow-up on 29 Oct to racedata@grv.org.au, with comments@grv.org.au (the Feedback Office) copied. racedata@ is the
only address on grv.org.au/racedata, so the request went to the right place. His answers, against the four questions:

1. **Terms:** "We have terms of use/agreements in development." Access is currently given to "personal users who bet
   on Victorian greyhound races"; commercial users are "a completely different conversation".
2. **Modelling now, own betting later:** "Yes, personal use for that purpose is fine."
3. **Data:** "everything seen in our results/form guides", plus Isolynx tracking at the handful of tracks with it.
4. **History and pace:** form "goes back a long way", Isolynx only recent years; rate limit "I believe ... 80 per minute".
   `greyhound/pull.py` pauses 2 seconds between calls (30 a minute) by default.

No key yet. The founder's reply (30 Oct) asks for a key, whether access covers other states, and whether a one-off
history pull at under 80 a minute is fine. When the key comes: the founder adds it as the `TOPAZ_API_KEY` Actions
secret (never in chat or a file), reads whatever terms exist and sets `TOPAZ_TERMS_READ=yes`. The data is personal use,
so it cannot sit on this public repository's releases (the pull refuses while the repo is public); private storage
(a separate private repository is the simplest) is the founder's call before the first pull.

## Topaz storage: a private data repository (founder, 3 Nov 2026: "We are keeping it public", then "go ahead with the private repo")

Fk-model stays public: code, workflows and the write-ups (our own results, not GRV's data). The raw Topaz files go to
a separate PRIVATE repository, **danmcgrath9/fk-greyhound-data**, on its `topaz-history` release, and nowhere else.
Cost: nothing (unlimited free private repositories; no workflow runs inside it, so its Actions minutes are unused).

`gh-topaz.yml` mode=pull writes there with the `GREYHOUND_DATA_TOKEN` secret and refuses unless the token is set,
the target is not Fk-model itself, and GitHub reports the target as PRIVATE. The variable `GREYHOUND_DATA_REPO`
overrides the default name. mode=probe (column names and fill rates only) needs none of this. The open-price files
(our own recordings through BetMatic) stay on Fk-model's `greyhound-history` release.

Founder setup, once (this session cannot create repositories: GitHub answered 403):
1. Create the repository `fk-greyhound-data`, **Private**, ticking "Add a README file" (a release needs one commit).
2. Create a fine-grained personal access token: Repository access "Only select repositories" = fk-greyhound-data;
   Permissions: Contents read and write. Nothing else.
3. Add it to Fk-model as the Actions secret `GREYHOUND_DATA_TOKEN`.
4. With `TOPAZ_API_KEY` and the variable `TOPAZ_TERMS_READ=yes` also set: probe first, then pull VIC
   (founder, 3 Nov: "I'm happy with Vic to just test for now").

## The Topaz mapping, written from GRV's published API description (4 Nov 2026)

topaz.grv.org.au/docs/ is a Swagger page over a public description, `/docs/swagger.json` (Topaz API 1.8.1, 79
endpoints, read through fk read terms, run 41746182491). What it settles:

- Our client is already right: `GET /api/bulk/runs/{authority}/{year}/{month}` (and `/{day}`), key in `X-API-Key`.
  Authorities: ACT, NSW, NT, QLD, SA, TAS, VIC, WA, NZ (VIC only for us so far). **Years from 2013**, so the history
  is about 13 years, against six in Betfair's free files.
- Each bulk row (`BulkRunOutput`, 70 fields) holds the race (raceId, meetingId, meetingDate, trackCode,
  distanceInMetres, raceType, grades), the dog (dogId, dogName, sex, whelped, sire, dam, trainer, owner, weight), the
  run (boxNumber, rugNumber, place, resultTime, resultMargin, first to fourth split times and positions, pir, jump and
  run-line codes, comment, abnormalResult, scratched) and **startPrice**.
- Also there: Isolynx splits and positions per race and per dog, trial results (`/trialresult`), fields with late
  scratchings, records, and per-dog form.

`greyhound/ratings.py` `topaz_to_runs()` now maps those fields to the canonical runs table and `load_topaz()` reads the
pull's files; three tests in `tests/test_greyhound_ratings.py` replace the "waits for the probe" placeholder. Three
meanings the spec does not state are handled defensively and are what the first probe has to confirm: resultMargin is
lengths behind the winner (the winner's is set to 0 whatever it holds), resultTime is the dog's own time (win_time is
the winner's), and a trial is a race whose raceType or raceTypeCode says "trial".

The founder submitted the Topaz sign-up on 4 Nov with Jason's email thread attached. Support: topazhelpdesk@grv.org.au.

## First Topaz probe with the founder's key (4 Nov 2026, runs 41758947572 and 41759363894)

GRV approved VIC on 4 Nov (Available Data: VIC ticked) and the founder added `TOPAZ_API_KEY` and
`TOPAZ_TERMS_READ=yes`. Health answered; VIC 28 Oct 2026 returned 372 runs in 51 races (353 ran, 19 scratched),
with exactly the 70 BulkRunOutput fields. Fill: place, resultTime and resultMargin on 345 of 372 (every runner that
finished), first split on 348, second split on 33, third on 3, fourth and startPaceCode on none, startPrice on all 372.

The counts-only mapping check settled the three open meanings:

| question | answer on 51 races | mapping |
|---|---|---|
| winner's resultMargin | 0 of 51 winners hold 0: it is the margin over second | winner's margin set to 0 |
| resultTime | differs between runners in 51 of 51 races: each dog's own time; winner fastest in 51 of 51 | used as is |
| resultMargin unit | r = 1.000 against the time gap, at 0.07 of its size in lengths: **seconds**, not lengths | divided by 0.07 into lengths |
| trials | none of the 15 race types (Grade 5, Rank Limit, Maiden, Mixed, Restricted Win, Free For All, heats, finals) | the "trial" flag stays as a safety net |

The third row was the one wrong assumption: the first cut of `topaz_to_runs` read the margin as lengths, so a dog
0.25 s behind would have been 0.25 lengths behind instead of 3.6. It is fixed and the tests are in seconds now.

## Test 8: the full Victorian history, profiled (4 Nov 2026, gh topaz run 41776231001)

The pull (runs 41762509963 and 41776231001; day by day, 8 at a time under 72 a minute, cached in this repository's
Actions cache, never published) holds **197,101 races and 1,616,034 runners, 52,183 dogs, 15 tracks, 2 Jan 2013 to
3 Nov 2026**, about 1,200 meetings and 14,000 races a year. A runner's own time is filled on 86-93%, the first split
on 81-94% and the starting price on 85-95% (rising year by year). Fields averaged 8.6-8.8 runners to 2018 and 7.7-8.1
since.

GRV's **startPrice is a bookmaker SP** with a median book of 1.187 (19% margin). On 103,799 races priced throughout
with one winner its winner log loss is 1.5570. Book-adjusted it is close to calibrated to $13 (A/E 1.036 at $1-$2 to
0.972 at $8-$13) and then overstates the longshots: A/E 0.908 at $13-$21, 0.697 at $21-$51, 0.489 above $51.

Our point-in-time ratings, later half (102,710 races from Nov 2019; a random runner wins 12.8%): the runner ranked
first by the mean time rating of its last 5 wins 25.4%, best of last 5 25.5%, the Elo 23.8%, the mean of last 5
finishes 21.4%, the first-split rating 19.4%; the SP favourite wins 27.5%.

## Test 9: the theories against GRV's SP and against BSP (4 Nov 2026, same run, `topaz_theories.py`)

Fit before 3 Oct 2021, rounds and blends chosen to 3 Jun 2024, scored once on 25,639 races from 3 Jun 2024 (halves
split 13 Aug 2025). BSP from Betfair's free files matched by date and dog name on 482,662 runners; 22,841 of the scored
races fully matched. On those: **BSP 1.4839, GRV SP 1.5527**.

| theory | features | trained on | log loss | gap to SP | 1st half | 2nd half | gap to BSP |
|---|---|---|---|---|---|---|---|
| T1 ratings engine + race card | 35 | SP chances | 1.6795 | +0.0843 | +0.0707 | +0.0973 | +0.1654 |
| T2 + run style and map | 54 | SP chances | 1.6758 | +0.0805 | +0.0659 | +0.0946 | +0.1618 |
| T3 + dog/trainer/sire/dam windows | 77 | SP chances | 1.6711 | +0.0759 | +0.0621 | +0.0891 | +0.1569 |
| T4 + vacant boxes | 82 | SP chances | 1.6700 | +0.0747 | +0.0610 | +0.0879 | +0.1557 |
| T5 + GRV fields that pass the leak check | 85 | SP chances | 1.6714 | +0.0762 | +0.0621 | +0.0897 | +0.1566 |
| T6 + market history | 90 | SP chances | 1.6700 | +0.0747 | +0.0605 | +0.0883 | +0.1554 |
| T7 the same, trained on BSP chances | 90 | BSP chances | 1.6640 | +0.0688 | +0.0544 | +0.0826 | +0.1497 |
| T7 the same | 90 | winners | 1.6553 | +0.0600 | +0.0402 | +0.0790 | +0.1559 |

Leak checks: GRV's `rating`, `totalFormCount` and `careerPrizeMoney` were NOT shown to be pre-race and were left out;
`last5` was (its first digit is the previous run's place 61% of the time, this run's 15%) and was used.

Benter stage 2: the best row blended with the SP (weights 0.224 / 0.904) beats the SP by 0.022 (halves 0.027 /
0.017); blended with the **BSP** (0.036 / 0.967) it adds **nothing** (-0.0000). Top inputs: Elo, trainer strike rate,
best time rating, track, mean time rating, the dog's past SPs.

**What it means.** Every theory moved the right way and in both halves, 0.016 in all from T1 to T7, but the start is
far off: +0.150 behind BSP at best, about where v0 sat on the free files (+0.160) with no times or splits at all. That
is the suspicious part, and the next round looks at why before trusting it: the fit uses only 2013-2021 (2021-2024
goes to choosing rounds), the learner is set cautiously (min 300 rows a leaf, rounds in steps of 100), and the
ratings are fed as values where a rank within the field may carry more. GRV's SP is beatable (the blend gains 0.022
on it, and it is itself 0.069 behind BSP); BSP is not, yet.

## Test 10: round 2 against BSP (4 Nov 2026, gh topaz run 41779996340, `topaz_round2.py`)

Same features (T7) and the same scored races as Test 9: 22,841 races from 3 Jun 2024 that Betfair fully priced, BSP
1.4839 (halves 1.5020 / 1.4677), GRV SP 1.5527. Test 9 fitted on 51,722 races to Oct 2021; R1 to R4 fit on 73,290
races to 2 Dec 2023, rounds chosen by early stopping on 4,870 races to 2 Jun 2024.

| row | features | learner | target | rounds | log loss | gap to BSP | 1st half | 2nd half | gap to GRV SP |
|---|---|---|---|---|---|---|---|---|---|
| R1 all history before the quarter | 90 | small | BSP chances | 3000 | 1.6208 | +0.1370 | +0.1286 | +0.1444 | +0.0682 |
| R2 + ranks and gaps in the field | 120 | small | BSP chances | 2992 | 1.6213 | +0.1375 | +0.1304 | +0.1438 | +0.0687 |
| R3 + a bigger learner | 120 | big | BSP chances | 3966 | 1.6214 | +0.1376 | +0.1299 | +0.1444 | +0.0688 |
| R4 half BSP chance, half winner | 120 | big | mixed | 924 | 1.6257 | +0.1419 | +0.1346 | +0.1484 | +0.0731 |

Blended with BSP (weights from the early-stopping months) R1 takes a weight of -0.034: it adds nothing to BSP. Top
inputs: Elo, the dog's past SPs, best and mean time ratings, trainer strike rate.

**What it means.** The longer training window was worth 0.013 (Test 9's +0.150 to +0.137), in both halves. Ranks in
the field, a bigger learner and a mixed target gave nothing: the model is at the limit of what these features hold,
and more capacity will not move it. For scale, Betfair's own published Iggy model is 0.169 behind BSP over the 2026
months it covers (Test 4b), so we are 0.03 closer than Betfair's model on the same yardstick, and three quarters of
the way from a random pick to BSP. The rest has to come from new information, not tuning: better ratings (check the
time rating against the dog's next run; track-specific seconds per length; a class and grade scale), interactions the
map should carry (run style by box by track), and Isolynx at the four tracks that have it.

## Test 11: round 3, closer to BSP, then staking and ROI (4 Nov 2026, gh topaz run 41783392368, `topaz_round3.py`)

**Part 1, the ratings check** (later half, the correlation of each pre-race rating with the dog's own time rating in
the race): recency-weighted time rating +0.413, mean of last 5 +0.408, best of last 5 +0.386, last run +0.310, Elo
+0.352, mean finish of last 5 -0.270 (lower is better, so the sign is right); first-split ratings only +0.12 to +0.15
against the run time (they measure early pace, not the whole run). Seconds per length measured from Topaz's two
margins: **0.0671 overall** (59 track-distances, 0.0609 to 0.0675), not the 0.07 assumed; re-scaling by track changed
nothing (the correlation is unchanged because the scale is near constant within a track and distance).

**Part 2** (the same 22,841 scored races Betfair fully priced, BSP 1.4839; chosen on 4,870 early-stopping races):

| row | features | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| B0 round 2's R1 | 90 | 3000 | 1.6383 | 1.6208 | +0.1370 | +0.1286 | +0.1444 |
| B1 + track lengths, recent form, class, prize, interactions | 107 | 2997 | 1.6299 | 1.6122 | +0.1283 | +0.1208 | +0.1350 |
| B2 B1 with recent years weighted more | 107 | 2970 | 1.6264 | 1.6105 | **+0.1267** | +0.1195 | +0.1331 |
| B2w the same, trained on winners | 107 | 385 | 1.6411 | 1.6279 | +0.1441 | +0.1355 | +0.1517 |
| B3 ensemble of B2 and B2w (0.63 / 0.46) | | | 1.6252 | 1.6112 | +0.1273 | +0.1194 | +0.1343 |

The new information was worth 0.009 and recency 0.002, in both halves: **0.150 (Test 9) to 0.137 (Test 10) to 0.127**.
B3 was chosen on the early-stopping months (1.6252, the lowest there) and is what the staking uses.

**Part 3, staking the chosen model** on the scored races, odds to $21, flat 1 unit, both halves:

| price | edge at least | bets 1st / 2nd | winners 1st / 2nd | A/E 1st / 2nd | flat ROI 1st / 2nd |
|---|---|---|---|---|---|
| BSP, 8% commission | 5% | 22,531 / 22,710 | 3,099 / 3,097 | 1.024 / 1.000 | -4.0% / -7.3% |
| BSP, 8% commission | 10% | 20,360 / 20,584 | 2,644 / 2,718 | 1.009 / 1.010 | -5.3% / -6.7% |
| BSP, 8% commission | 20% | 16,616 / 16,883 | 2,013 / 2,060 | 1.016 / 1.008 | -4.1% / -6.7% |
| GRV SP, no commission | 5% | 22,142 / 22,396 | 3,507 / 3,387 | 1.080 / 1.029 | +5.9% / +1.2% |
| GRV SP, no commission | 10% | 19,899 / 20,205 | 3,099 / 3,013 | 1.093 / 1.046 | +7.6% / +2.7% |
| GRV SP, no commission | 20% | 16,116 / 16,441 | 2,466 / 2,356 | 1.139 / 1.071 | **+10.9% / +5.2%** |

Quarter-Kelly on the model's own chances went to zero at BSP and swung wildly at the SP (drawdowns of 89-100%): with
the model 0.127 behind BSP its chances are not calibrated enough to size bets, so the flat column is the measure.

**What it means.** At BSP the model's selections win about as often as BSP says (A/E 1.00 to 1.02) and lose the 8%
commission: BSP is not beaten. At GRV's SP, a bookmaker price 0.069 behind BSP, the same selections win 3 to 14% more
than the price says and **profit in both halves at every edge**, most at the 20% edge (+10.9% and +5.2% on about
16,000 bets a half; at an average price near $8 one half's standard error is about 2.3%, so both halves are clear of
zero, the first by about 4.7 errors and the second by about 2.3). The second half is weaker than the first at every
edge, which has to be watched. This is the founder's thesis in miniature: the model does not beat the sharpest price,
it beats a weaker one, and the TAB open is weaker again. Both prices here are set at the jump, so these are not bets
we could place; the bet we can place is at the open, which is the test the recorded opens are for.

## Test 12: staking rules chosen out of sample (4 Nov 2026, gh topaz run 41790052101, `topaz_round4.py`)

Model: round 3's B2 + B2w ensemble (scored log loss 1.6112, BSP 1.4839). The calibration power fitted on the
early-stopping months was **1.00**: the model's chances are already calibrated, so Test 11's Kelly blow-ups came from
sizing, not from miscalibration. Rules searched on the early-stopping months (Dec 2023 to Jun 2024, at least 300 bets):
one bet a race or not, six price bands, edges of 10/20/30/50%; the best there was then scored once on Jun 2024 to Nov
2026, in two halves.

**At GRV's SP** the best rule on the early-stopping months was **every runner at $8-$13 with an edge of 50% or more**
(+34.9% there on 1,127 bets; next best the same with one a race, +32.9%, then $5-$8 rules at +24-25%). Scored:

| sizing | half | bets | winners | A/E | flat ROI | bank x | worst drawdown | longest losing run |
|---|---|---|---|---|---|---|---|---|
| 1% of bank | 1st | 3,124 | 389 | 1.243 | **+24.7%** | 419.76 | 56% | 39 |
| 1% of bank | 2nd | 3,082 | 355 | 1.153 | **+14.0%** | 16.94 | 80% | 70 |
| 0.1 Kelly | 1st | 3,124 | 389 | 1.243 | +24.7% | 15876.23 | 51% | 39 |
| 0.1 Kelly | 2nd | 3,082 | 355 | 1.153 | +14.0% | 286.17 | 72% | 70 |
| 0.25 Kelly | 1st | 3,124 | 389 | 1.243 | +24.7% | 12775.72 | 81% | 39 |
| 0.25 Kelly | 2nd | 3,082 | 355 | 1.153 | +14.0% | 27.56 | 96% | 70 |

22 of 30 months in profit (flat). By month: Jun 2024 +5%, Jul +36%, Aug -8%, Sep +7%, Oct +25%, Nov +18%, Dec +28%,
Jan 2025 +19%, Feb +35%, Mar +32%, Apr +3%, May +62%, Jun +20%, Jul +34%, Aug +37%, Sep -4%, Oct -10%, Nov +39%, Dec
+34%, Jan 2026 +40%, Feb +28%, Mar +10%, Apr -15%, May +28%, Jun +51%, Jul +36%, **Aug -1%, Sep -19%, Oct -33%, Nov (16
bets) -38%**.

**At BSP** (8% commission) the same rule was best on the early-stopping months (+4.1%) and lost on the scored quarter:
-7.4% / -4.9%, A/E 0.996 / 1.020, 12 of 29 months in profit.

**What it means.**
- At GRV's SP the edge is real by every test the brief asks for: the rule was chosen on months the scoring never saw,
  it profits in both halves (+24.7% and +14.0%; at about $10 a bet one half's standard error is near 6%, so 4.2 and 2.4
  errors clear of zero), A/E 1.24 and 1.15, 22 months of 30. It sits at $8-$13, where the SP alone runs slightly
  short (Test 8: book-adjusted A/E 0.972), so this is the model picking the right $8-$13 dogs, not a price-band bias.
- At BSP it does not exist: BSP prices those dogs correctly.
- **The last three months lost** (Aug to Oct 2026). The model was trained to Dec 2023, so it is nearly three years
  stale by then; the next test retrains as it goes (walk-forward) to see whether a fresh model holds the edge.
- **Sizing**: even 1% of the bank a bet at $8-$13 drew down 56% and 80%, with losing runs of 39 and 70. A live stake
  should be well under 1% (0.25-0.5%), and the Kelly columns are not usable at this price range.
- **Placeable?** GRV's startPrice is the on-course bookmakers' SP. The TAB's own fixed price near the jump should sit
  close to it, and BetMatic can bet the TAB near the jump with a minimum price; that link has to be measured before it
  is relied on (the open-price probe records TAB's price at the moment it fires).

## Test 13: comments, trials and recent box bias (4 Nov 2026, gh topaz run 41796342169, `topaz_round5.py`)

The run pulled 13 years of VIC trials through `/api/trialresult` (79 minutes, every month, cached beside the runs).
Same scored races as Tests 9-12 (22,841, BSP 1.4839):

| row | features | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| C0 round 3's B2 | 107 | 2970 | 1.6264 | 1.6105 | +0.1267 | +0.1195 | +0.1331 |
| C1 + comments | 187 | 1781 | 1.6295 | 1.6119 | +0.1280 | +0.1198 | +0.1354 |
| C2 + trials | 195 | 2907 | 1.6289 | 1.6101 | +0.1263 | +0.1183 | +0.1335 |
| C3 + recent box bias | 197 | 2826 | 1.6271 | 1.6108 | +0.1269 | +0.1192 | +0.1339 |

None helps; C0 is chosen on the early-stopping months. Two things the run found that matter more than the table:

1. **The `comment` field is not the stewards' report.** Its commonest words are TO, HERE, CAN, PLACE, EARLY, DANGER,
   DRAW, SAFE, KEEP, NEEDS, THREAT, SPEED, BEST, LUCK, PREFER, LEAD: it is GRV's form-guide preview of the race ("needs
   luck from the draw", "place danger"), written BEFORE the race. As "the last run's comment" it carries nothing, as
   the table shows. As THIS race's preview it is an expert's pre-race opinion, which is legitimate if it is written
   before the race; that needs its own test, with a check that it is not updated afterwards.
2. **The trials feed returned only 14,238 trial runs in 13 years** (a trial before the race for 12% of runners). VIC
   runs thousands of trials a year, so `/trialresult` is giving a small part of them (by access, type or paging);
   worth one question to GRV before building on it.

Staking C0 as Test 12 (rules chosen on the early-stopping months): **at GRV's SP**, one bet a race at $5-$8 with an
edge of 50% or more (552 bets there, +30.5%) scored **+21.7% and +17.7%** (1,373 and 1,490 bets, A/E 1.219 and 1.173,
worst drawdown at 0.5% a bet 16% and 37%, 19 of 30 months in profit). **At BSP** the chosen rule ($8-$13, 50%) lost
-7.0% and -2.8%. Both rules at the SP lose in the most recent months (here Jul to Oct 2026: -38%, -5%, -23%, -6%; Test
12's rule Aug to Oct). A model trained to Dec 2023 is going stale, or the SP has changed; retraining as it goes
(walk-forward) is the test that decides which.

## Test 14: walk-forward, a fresh model every month (4 Nov 2026, gh topaz run 41812672532, `topaz_walk.py`)

Founder: "Retrain every months, find a way to be profitable." Tests 11 to 13 priced every race from June 2024 with a
model frozen at December 2023 and lost in the latest months. This run refits round 3's B2 (the ratings engine, run
style and map, the dog/trainer/sire/dam windows, vacant boxes, last5, market history, class, recent form; recent years
weighted more, half-life 3 years; 3,000 rounds on BSP chances and a twin of 400 rounds on winners, the counts early
stopping chose in Tests 10 and 11) **every month from December 2023 to November 2026, on every race before that
month**, so no race is priced by a model that has seen it or anything after it. 36 refits, 73,238 to 103,730 training
races, 207 minutes. BSP matched on 482,662 runners, 65,285 races fully matched (94% of races since 2020). The preview
(Test 15) and the ratings upgrades (Test 16) were built while this ran and are NOT in it.

### Log loss by month, every race priced by a model refitted before that month

| month | races | model | ensemble | GRV SP | BSP (races matched) | model gap to SP | gap to BSP |
|---|---|---|---|---|---|---|---|
| 2023-12 | 834 | 1.6500 | 1.6414 | 1.5940 | 1.5184 (754) | +0.0561 | +0.1133 |
| 2024-01 | 835 | 1.6522 | 1.6383 | 1.6075 | 1.4931 (723) | +0.0447 | +0.1330 |
| 2024-02 | 715 | 1.6625 | 1.6649 | 1.5765 | 1.5269 (664) | +0.0859 | +0.1258 |
| 2024-03 | 810 | 1.6554 | 1.6432 | 1.6308 | 1.4925 (683) | +0.0246 | +0.1296 |
| 2024-04 | 809 | 1.6737 | 1.6616 | 1.6111 | 1.4883 (705) | +0.0626 | +0.1525 |
| 2024-05 | 882 | 1.6401 | 1.6249 | 1.6492 | 1.5002 (718) | -0.0091 | +0.0926 |
| 2024-06 | 822 | 1.6904 | 1.6634 | 1.6596 | 1.5126 (640) | +0.0308 | +0.1216 |
| 2024-07 | 881 | 1.6847 | 1.6670 | 1.6876 | 1.5288 (723) | -0.0029 | +0.1094 |
| 2024-08 | 900 | 1.6844 | 1.6544 | 1.6499 | 1.4912 (705) | +0.0345 | +0.1232 |
| 2024-09 | 817 | 1.6721 | 1.6549 | 1.6379 | 1.4997 (697) | +0.0342 | +0.1297 |
| 2024-10 | 950 | 1.6342 | 1.6190 | 1.6172 | 1.4742 (835) | +0.0170 | +0.1224 |
| 2024-11 | 876 | 1.6517 | 1.6361 | 1.6091 | 1.5103 (744) | +0.0426 | +0.1000 |
| 2024-12 | 785 | 1.6936 | 1.6713 | 1.6790 | 1.5480 (616) | +0.0145 | +0.0816 |
| 2025-01 | 928 | 1.6329 | 1.6237 | 1.6159 | 1.4845 (831) | +0.0171 | +0.1057 |
| 2025-02 | 791 | 1.6652 | 1.6581 | 1.5999 | 1.5258 (749) | +0.0653 | +0.1213 |
| 2025-03 | 907 | 1.6524 | 1.6462 | 1.5737 | 1.4971 (842) | +0.0787 | +0.1304 |
| 2025-04 | 872 | 1.6418 | 1.6351 | 1.6231 | 1.4916 (774) | +0.0187 | +0.1172 |
| 2025-05 | 942 | 1.6947 | 1.6765 | 1.6700 | 1.5526 (787) | +0.0247 | +0.0970 |
| 2025-06 | 862 | 1.6129 | 1.5891 | 1.6204 | 1.4665 (747) | -0.0075 | +0.1059 |
| 2025-07 | 922 | 1.6408 | 1.6319 | 1.6292 | 1.5074 (815) | +0.0116 | +0.0965 |
| 2025-08 | 818 | 1.5710 | 1.5506 | 1.5227 | 1.4028 (723) | +0.0483 | +0.1297 |
| 2025-09 | 834 | 1.6370 | 1.6227 | 1.5933 | 1.4865 (721) | +0.0437 | +0.1143 |
| 2025-10 | 960 | 1.6396 | 1.6243 | 1.6347 | 1.4952 (821) | +0.0049 | +0.1130 |
| 2025-11 | 753 | 1.6213 | 1.6065 | 1.5705 | 1.4634 (666) | +0.0508 | +0.1249 |
| 2025-12 | 913 | 1.6060 | 1.5829 | 1.6146 | 1.4557 (786) | -0.0086 | +0.1057 |
| 2026-01 | 913 | 1.6425 | 1.6285 | 1.6056 | 1.4824 (824) | +0.0369 | +0.1309 |
| 2026-02 | 879 | 1.6251 | 1.6224 | 1.5675 | 1.4830 (828) | +0.0576 | +0.1186 |
| 2026-03 | 990 | 1.5963 | 1.5986 | 1.5360 | 1.4493 (963) | +0.0603 | +0.1383 |
| 2026-04 | 871 | 1.5650 | 1.5653 | 1.5089 | 1.4717 (860) | +0.0561 | +0.0931 |
| 2026-05 | 908 | 1.6646 | 1.6587 | 1.6255 | 1.5155 (821) | +0.0391 | +0.1181 |
| 2026-06 | 897 | 1.6388 | 1.6308 | 1.6411 | 1.4978 (814) | -0.0023 | +0.1169 |
| 2026-07 | 957 | 1.6172 | 1.6094 | 1.5671 | 1.4622 (886) | +0.0501 | +0.1405 |
| 2026-08 | 866 | 1.5999 | 1.6006 | 1.5156 | 1.4872 (856) | +0.0843 | +0.1101 |
| 2026-09 | 901 | 1.5622 | 1.5679 | 1.4641 | 1.4283 (900) | +0.0981 | +0.1338 |
| 2026-10 | 892 | 1.5353 | 1.5333 | 1.4322 | 1.4030 (892) | +0.1031 | +0.1323 |
| 2026-11 | 69 | 1.6379 | 1.6637 | 1.5317 | none matched | +0.1062 | |

Scored quarter as a whole (25,676 races, Jun 2024 to Nov 2026): model 1.6332, ensemble 1.6216, SP 1.5952; on the
22,866 BSP-matched races: model 1.6009, BSP 1.4838, **gap +0.1171** against the frozen model's +0.1267 (Test 11).
Refitting monthly is worth 0.010 against BSP on the same features. The gap to the SP is the number to watch: it was
near zero through 2024 and 2025 (five months where the model beat the SP outright) and has **widened to +0.08 to
+0.10 from August 2026**, while the gap to BSP has not moved. The SP got sharper, not the model worse: a fresh model
does not close it, so whatever the TAB changed in August it is in the SP and not in the form.

### Bets at GRV's SP, no commission, the rule chosen each month on the six months before it

The rule each month (the signal: the model, the ensemble of the two models, or Benter's blend of the model with the
market price; one bet a race or every qualifier; a price band; an edge) is the one with the best flat ROI over the
PREVIOUS six months of walk-forward predictions with at least 300 bets there. Chosen with nothing from the month it
is then applied to:

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, one a race, $8-$13, 10% (307, +58%) | 57 | 7 | 1.163 | +8.8% | +5 |
| 2024-07 | blend, all, $1.5-$21, 20% (678, +58%) | 131 | 31 | 1.303 | +55.3% | +78 |
| 2024-08 | blend, one a race, $1.5-$21, 30% (382, +68%) | 67 | 12 | 1.092 | -1.0% | +77 |
| 2024-09 | blend, all, $13-$21, 10% (315, +78%) | 54 | 8 | 2.301 | +117.6% | +140 |
| 2024-10 | blend, one a race, $13-$21, 10% (309, +96%) | 56 | 1 | 0.291 | -73.2% | +99 |
| 2024-11 | blend, one a race, $13-$21, 10% (365, +64%) | 72 | 4 | 0.877 | -15.7% | +88 |
| 2024-12 | blend, one a race, $13-$21, 10% (304, +52%) | 44 | 2 | 0.741 | -30.2% | +75 |
| 2025-01 | blend, one a race, $1.5-$21, 30% (556, +46%) | 138 | 39 | 1.502 | +52.5% | +147 |
| 2025-02 | blend, one a race, $1.5-$21, 30% (526, +45%) | 90 | 16 | 1.113 | +40.1% | +183 |
| 2025-03 | blend, all, $8-$13, 20% (304, +71%) | 33 | 8 | 2.412 | +153.6% | +234 |
| 2025-04 | blend, one a race, $8-$13, 10% (453, +66%) | 77 | 17 | 2.108 | +119.0% | +326 |
| 2025-05 | blend, one a race, $8-$13, 10% (447, +68%) | 75 | 21 | 2.724 | +178.5% | +459 |
| 2025-06 | blend, one a race, $8-$13, 10% (502, +82%) | 88 | 14 | 1.523 | +48.6% | +502 |
| 2025-07 | blend, one a race, $8-$13, 10% (525, +82%) | 87 | 16 | 1.824 | +91.4% | +582 |
| 2025-08 | blend, one a race, $8-$13, 10% (512, +92%) | 63 | 9 | 1.422 | +34.0% | +603 |
| 2025-09 | blend, one a race, $8-$13, 10% (487, +87%) | 75 | 8 | 1.032 | -4.5% | +600 |
| 2025-10 | blend, one a race, $8-$13, 20% (303, +99%) | 44 | 6 | 1.318 | +30.9% | +613 |
| 2025-11 | blend, all, $8-$13, 20% (321, +80%) | 55 | 12 | 2.152 | +116.0% | +677 |
| 2025-12 | blend, one a race, $1.5-$21, 30% (507, +78%) | 98 | 38 | 2.300 | +150.2% | +824 |
| 2026-01 | blend, one a race, $1.5-$21, 30% (511, +94%) | 93 | 26 | 1.633 | +61.2% | +881 |
| 2026-02 | blend, one a race, $1.5-$21, 30% (431, +89%) | 60 | 15 | 1.646 | +47.7% | +910 |
| 2026-03 | blend, one a race, $1.5-$21, 30% (399, +93%) | 86 | 19 | 1.277 | +32.0% | +937 |
| 2026-04 | blend, one a race, $1.5-$21, 30% (375, +85%) | 47 | 8 | 1.136 | +4.3% | +939 |
| 2026-05 | blend, one a race, $1.5-$21, 20% (559, +61%) | 106 | 23 | 1.338 | +47.2% | +989 |
| 2026-06 | blend, one a race, $1.5-$21, 20% (621, +52%) | 117 | 41 | 1.907 | +84.6% | +1,088 |
| 2026-07 | blend, all, $1.5-$21, 20% (654, +53%) | 108 | 23 | 1.318 | +20.8% | +1,111 |
| 2026-08 | blend, all, $1.5-$21, 20% (603, +46%) | 65 | 10 | 0.999 | -12.8% | +1,102 |
| 2026-09 | blend, all, $1.5-$21, 20% (459, +49%) | 59 | 9 | 1.098 | +41.7% | +1,127 |
| 2026-10 | blend, all, $1.5-$21, 20% (309, +42%) | 36 | 3 | 0.639 | -53.1% | +1,108 |
| 2026-11 | blend, all, $1.5-$21, 10% (686, +38%) | 6 | 1 | 1.169 | +66.7% | +1,112 |

- **Sequential rule**, 1st half: 1,091 bets, A/E 1.479, flat ROI **+53.7%**, bank x15.66 at 0.5% a bet, worst
  drawdown 36%, longest losing run 42. 2nd half: 1,096 bets, A/E 1.499, flat ROI **+48.0%**, bank x12.04, worst
  drawdown 14%, longest losing run 23. All: 2,187 bets, A/E 1.490, +50.8%, bank x188.59, drawdown 36%. Months in
  profit 23 of 30; the last six: Jun 2026 +85% (117 bets), Jul +21% (108), Aug -13% (65), Sep +42% (59), Oct -53%
  (36), Nov +67% (6).
- **Test 12's fixed rule** (all qualifiers, $8-$13, 50% edge): +29.7% and +19.0% (2,880 and 2,893 bets, A/E 1.302
  and 1.202, worst drawdown 25% and 43%, longest losing runs 43 and 45; all 5,773 bets +24.3%); 24 of 30 months in
  profit; last six +61%, +66%, -1%, +7%, -41%, +8%. The frozen model scored the same rule +24.7% and +14.0% (Test 16):
  refitting is worth five points of ROI on each half.
- **Test 13's fixed rule** (one a race, $5-$8, 50%): +20.7% and +14.3% (1,349 and 1,350 bets, A/E 1.217 and 1.144,
  drawdown 18% and 40%, losing runs 32 and 39; all 2,699 bets +17.5%); 20 of 30 months; last six +58%, -26%, -28%,
  -33%, +4%, -12%.

The chooser picked Benter's blend with the SP in all 30 months, never the model alone, and the edge it wanted
drifted from 10% to 30% and back to 20%. Two cautions before anyone reads +50% as the business. **The blend takes
the SP as an input, so these are bets struck at the SP** (the price at the jump), not at the TAB open we plan to bet
into; whether the open is better or worse than the SP for these dogs is exactly what the open recording (BetMatic
probe, waiting on $1 in the account) will say. And the latest months are thin and mixed: 36 bets in October at
-53%, and the SP itself has sharpened since August (the table above), so the edge against it is being measured on a
market that is changing under us.

### Bets at BSP, 8% commission on winnings, the rule chosen the same way

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, one a race, $8-$13, 30% (624, +20%) | 79 | 11 | 1.451 | +28.9% | +23 |
| 2024-07 | blend, one a race, $8-$13, 30% (594, +16%) | 98 | 8 | 0.858 | -15.3% | +8 |
| 2024-08 | blend, all, $1.5-$21, 50% (642, +21%) | 109 | 7 | 0.799 | -15.1% | -9 |
| 2024-09 | blend, all, $13-$21, 50% (413, +20%) | 66 | 7 | 1.733 | +66.4% | +35 |
| 2024-10 | blend, all, $13-$21, 50% (418, +27%) | 71 | 4 | 0.934 | -12.8% | +26 |
| 2024-11 | blend, one a race, $13-$21, 50% (393, +42%) | 75 | 3 | 0.657 | -38.3% | -3 |
| 2024-12 | blend, one a race, $13-$21, 50% (400, +14%) | 49 | 2 | 0.692 | -38.6% | -21 |
| 2025-01 | blend, one a race, $1.5-$21, 50% (569, +9%) | 105 | 7 | 0.874 | -27.0% | -50 |
| 2025-02 | model, one a race, $3-$5, 30% (327, +9%) | 78 | 15 | 0.788 | -25.2% | -69 |
| 2025-03 | blend, all, $5-$8, 20% (500, +7%) | 90 | 13 | 0.917 | -12.4% | -81 |
| 2025-04 | blend, one a race, $8-$13, 10% (1,509, +6%) | 261 | 19 | 0.739 | -32.7% | -166 |
| 2025-05 | blend, one a race, $8-$13, 10% (1,479, +1%) | 236 | 30 | 1.291 | +23.7% | -110 |
| 2025-06 | blend, one a race, $8-$13, 10% (1,448, +3%) | 244 | 18 | 0.752 | -30.5% | -185 |
| 2025-07 | ensemble, one a race, $1.5-$3, 2% (461, +4%) | 61 | 26 | 1.030 | -1.5% | -185 |
| 2025-08 | blend, all, $1.5-$21, 50% (719, +11%) | 91 | 8 | 1.151 | +13.0% | -174 |
| 2025-09 | blend, one a race, $1.5-$21, 50% (652, +19%) | 90 | 0 | 0.000 | -100.0% | -264 |
| 2025-10 | ensemble, one a race, $1.5-$3, 10% (319, +6%) | 60 | 25 | 0.975 | -2.8% | -265 |
| 2025-11 | ensemble, one a race, $1.5-$3, 10% (324, +7%) | 45 | 19 | 1.016 | -4.3% | -267 |
| 2025-12 | blend, one a race, $13-$21, 50% (396, +5%) | 60 | 4 | 1.116 | +0.3% | -267 |
| 2026-01 | blend, one a race, $8-$13, 20% (949, +7%) | 160 | 18 | 1.157 | +8.1% | -254 |
| 2026-02 | ensemble, one a race, $8-$13, 5% (2,047, +4%) | 333 | 39 | 1.196 | +10.6% | -219 |
| 2026-03 | ensemble, one a race, $8-$13, 2% (2,148, +3%) | 399 | 39 | 1.002 | -5.6% | -241 |
| 2026-04 | ensemble, one a race, $8-$13, 2% (2,194, +2%) | 358 | 40 | 1.138 | +8.3% | -211 |
| 2026-05 | blend, all, $3-$5, 10% (585, +3%) | 88 | 20 | 0.897 | -16.5% | -226 |
| 2026-06 | blend, one a race, $8-$13, 2% (2,021, +5%) | 349 | 37 | 1.079 | -0.9% | -229 |
| 2026-07 | ensemble, one a race, $8-$13, 20% (1,840, +8%) | 353 | 34 | 0.982 | -11.3% | -269 |
| 2026-08 | model, one a race, $1.5-$3, 5% (344, +7%) | 66 | 27 | 0.987 | -5.1% | -272 |
| 2026-09 | model, one a race, $3-$5, 30% (430, +13%) | 72 | 20 | 1.117 | +12.8% | -263 |
| 2026-10 | model, one a race, $3-$5, 30% (408, +18%) | 72 | 18 | 1.032 | +3.1% | -261 |

- Sequential rule: 1st half 2,102 bets, A/E 0.948, **-11.6%**, worst drawdown 84%, longest losing run 99; 2nd half
  2,116 bets, A/E 1.049, **-0.7%**, drawdown 50%, losing run 62; all 4,218 bets, A/E 0.999, -6.2%; 10 of 29 months
  in profit; last six -16%, -1%, -11%, -5%, +13%, +3%.
- Test 12's rule: -1.6% and -6.9% (2,694 and 2,701 bets, A/E 1.048 and 1.000; all 5,395 bets -4.2%); 13 of 29 months.
- Test 13's rule: -7.9% and -20.4% (1,195 and 1,195 bets, A/E 0.992 and 0.846; all 2,390 bets -14.1%); 8 of 29 months.

**Nothing works at BSP**, with the model fresh every month and the rule chosen every month: the best rule on any six
months rarely cleared +10% there and never held. The whole edge of the SP rules is the SP's own 19% book and its
longshot overpricing (Test 8); against the sharpest price the model's A/E is 1.00, which is exactly what a +0.117 gap
says. What the walk-forward settles: **a fresh model holds the edge at the SP** (the frozen one was fading, Tests 12
and 13), and it is the SP that moved in August, not the model. The next walk-forward carries the preview, the
ratings upgrades and, when they exist, Isolynx and GRV's rating (Tests 15 and 16 took the frozen gap from 0.127 to
0.1085), and the open prices decide whether a bet at the open keeps what a bet at the SP shows here.

## Test 15: GRV's pre-race preview of THIS race (4 Nov 2026, runs 41813400075 and 41813404980)

The per-runner `comment` is GRV's form-guide preview (Test 13), filled on 100% of runners; `isBestBet` is true on
2.8%. Added to round 3's B2 as this race's features (the 60 commonest comment words, the comment's length, isBestBet):

| row | features | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| P0 round 3's B2 | 107 | 2900 | 1.6269 | 1.6105 | +0.1266 | +0.1195 | +0.1329 |
| P1 + this race's preview | 169 | 2768 | 1.6067 | 1.6011 | **+0.1172** | +0.1106 | +0.1231 |

The preview is worth **0.009 against BSP**, in both halves and on the early-stopping months (0.020 there): the
largest single gain since the training window (Test 10). It takes 16.5% of the model's splits (isBestBet 7.1%, then
PLACE, DANGER, CLOSE, HARD, TESTED, LOOKS, PREFER, NEEDS). Against BSP alone it adds nothing (BSP-matched races,
trained on winners: BSP alone 1.4883, BSP plus the preview 1.4907): the market already holds what the analyst knows,
which is what a legitimate pre-race opinion looks like and not what a field written after the race would.

**The leak check** (greyhound/preview.py): at 21:19 Sydney on 4 Nov, 8 VIC races were still to run; their 56 runners
were snapshotted from `/race/upcoming` and `/race/{id}/runs/form` BEFORE they ran: comment filled on 56 of 56, rating
on 56, isBestBet true on 1, startPrice on 56 of 56 (a price exists before the race), race analystComment and tips on
8 of 8, results entered on none. The compare against the bulk feed runs the morning after (mode=preview-compare,
from=2026-11-04), and a fuller snapshot of a whole day's racing is scheduled for 10am on 5 Nov. If the comments come
back unchanged, the preview goes into the walk-forward model; the gain to BSP would then be 0.127 to 0.117.

**The timing check that matters** (founder, 4 Nov: "we want to bet before the preview and odds come out"): at 21:45
Sydney on 4 Nov, `/race/upcoming` for **5 Nov** already returned all 50 of the next day's VIC races and their 382
runners with the comment, rating and isBestBet filled on every one (isBestBet true on 13), the race analystComment
and tips on 50 of 50, and a `startPrice` on all 382 (run 41816219297). The preview is published the evening before,
about ten hours before the TAB opened the Geelong market (07:22 on race morning, 27 Oct), so it is available for an
open-price bet. The `startPrice` existing the night before is itself a finding: tomorrow's compare says whether the
bulk feed's `startPrice`, which Tests 12 and 13 bet against as the SP, is this early price or a price at the jump.

**The 4 Nov compare** (run 41931171614, the next morning): the 56 runners snapshotted at 21:19 Sydney on 4 Nov, before
their 8 races ran, against the bulk feed for that day:

| field | the same after the race |
|---|---|
| comment | 56 of 56 (none changed, none filled late) |
| GRV's rating | 56 of 56 |
| isBestBet | 56 of 56 |
| race analystComment | 8 of 8 |
| tips (tip1-4) | 8 of 8; all 32 tip values are box numbers |
| the pre-race `startPrice` against the bulk `startPrice` | **1 of 56**; correlation of log prices +0.775, median change 72%; the pre-race prices make a 123% book (8 races) |

Two things settled. **GRV's preview, tips and rating are written before the race and not touched after**, so the
preview (Test 15), the tips (Test 19) and **GRV's rating are legitimate inputs**: the rating is the D3 row of Test 16,
worth another 0.009 against BSP, and it goes into the next walk-forward (`WALK_GRV_RATING=yes`). Test 9's leak check
on the rating was reading something else (most likely the rating being set from the previous run's result, which is
allowed). **The `startPrice` GRV shows before the race is not the SP**: it is a separate price, a 122-123% book, that
moves to the bulk `startPrice` by a median 72%. Every staking test (12, 14, 16, 18, 20, 21) bet at the bulk
`startPrice`, the SP at the jump, so none of them is a test of the evening price; tonight's paper bets, picked against
it, are names to check at TAB's open, not bets the backtest stands behind. The 5 Nov snapshot (10:08 Sydney, run
41931175896: 50 races, 382 runners, comment, rating and price on all 382, isBestBet on 13, a 122% book, tips on 50 of
50, no results in) is compared tomorrow morning.

**The 5 Nov compare** (run 42127040392, 6 Nov): the snapshot of all 50 races and 382 runners, taken at 10:08 Sydney on
race day, against the bulk feed for that day. One snapshot file is kept per day, and the 10:08 read replaced the 21:45
read of the evening before.

| field | the same after the race |
|---|---|
| comment | 380 of 382 (2 changed, none filled late) |
| GRV's rating | 382 of 382 |
| isBestBet | 382 of 382 |
| race analystComment | 47 of 50 |
| tips (tip1-4) | filled before on 50 of 50, the same after on 46 of 50; 197 of the 200 tip values are box numbers |
| the pre-race `startPrice` against the bulk `startPrice` | **1 of 382**; correlation of log prices +0.685 on 347 runners, median change 76%; the pre-race prices make a 122% book (median of 50 races) |

The second day confirms the first on the two things that matter:
- **GRV's rating and isBestBet are never touched after the race** (382 of 382 each), so the rating in the weekly model
  stands
- **the bulk `startPrice` is the SP at the jump, not the price GRV shows beforehand** (1 of 382 equal), so every
  staking test bet at the real SP

The comments and tips are not quite frozen on a full day. Two runner comments, 3 race comments and the tips of 4 races
in 50 changed between 10:08 and the bulk feed. The likeliest cause is late scratchings, after which GRV re-tips a race
before it runs; nothing here can tell that from a post-race edit. At 4 races in 50 it cannot be most of what the tips
are worth, but the tips' value (Test 19, 0.001) is small enough that this does not matter either way.

## Test 16: the ratings engine upgrades, and GRV's rating (4 Nov 2026, gh topaz run 41820195552, `topaz_round6.py`)

Three upgrades to `greyhound/ratings.py`, each as at the end of the previous day and hand-tested: **shrinkage** (a
dog's mean time rating over its last 5 runs pulled toward its grade's prior by 3 pseudo-runs, so a two-run dog is
rated mostly by its grade), **context ability** (its mean rating in this race's distance band, sprint / middle /
staying, and at this track, with the run counts), and an **Elo over margins** (a nose defeat costs almost nothing, a
ten-length one the lot). Added to round 3's B2 plus the preview (Test 15), on the same 22,841 scored races:

| row | features | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| D0 B2 + preview, old ratings | 169 | 2901 | 1.6066 | 1.6012 | +0.1174 | +0.1108 | +0.1232 |
| D1 + ratings upgrades | 181 | 2997 | 1.6017 | 1.5923 | **+0.1085** | +0.1003 | +0.1158 |
| D3 + GRV's rating (valid only if the compare clears it) | 183 | 2997 | 1.6000 | 1.5834 | +0.0996 | +0.0912 | +0.1071 |

The upgrades are worth **0.009** against BSP, in both halves and on the early-stopping months, and take 30% of the
model's splits: ability in the distance band 14%, the margin Elo 9%, shrinkage 2.6%, ability at the track 2.4%.
GRV's own rating is worth another 0.009 on top, IF the 5 Nov compare shows the number unchanged after the race (it
failed Test 9's leak check, which may have been reading its revision history; the snapshot shows a rating on every
runner the evening before). The gap to BSP has gone 0.150 (Test 9) → 0.137 → 0.127 → 0.117 → **0.1085**, and would be
0.0996 with GRV's rating.

Staking D1 as Test 12 (rules chosen on the early-stopping months, scored once): **at GRV's SP**, one bet a race at
$8-$13 with an edge of 50% or more (748 bets there, +31.6%) scored **+34.9% and +23.7%** (2,056 and 2,215 bets, A/E
1.360 and 1.247, longest losing runs 34 and 58), against +24.7% / +14.0% for the Test 12 model. **At BSP** the chosen
rule ($5-$8, 50%) lost -11.2% / -17.9%. Not run with Isolynx yet (the pull was in progress); D2 waits for it.

**Isolynx, later the same day: the key is not allowed it.** The pull (run 41820190239) answered HTTP 401 on every one
of 14,129 dogs, and a one-race probe (run 41854102271, `greyhound.isolynx probe`) found all three shapes the API
offers refused with the same key: per race `/isolynx/{raceId}/splits` and `/positions` (the Topaz-api wrapper's
documented endpoints) and per dog `/isolynx/dog/{dogId}/splits`, while the bulk runs, the race records and the
pre-race form all answer. Isolynx tracking needs access GRV has not granted the VIC key; the question to Jason is
drafted in the founder's Gmail. D2 is off the table until it is. The pull itself now stops on the first 401 instead
of spending three hours collecting them (`TopazForbidden`).

## Test 17: the finishing order as the label (4 Nov 2026, gh topaz run 41843056879, `topaz_round7.py`)

The model learns from one dog a race: the market's chance of each dog (BSP chances, every row since Test 10) or the
winner. A race's finishing order holds more, in principle: second beat the six behind it. The exploded-logit
(Plackett-Luce) likelihood reads an n-dog race as successive choices, each a softmax over the dogs still standing;
truncated at K stages with stage weights, and a dog with no finish standing in every denominator and never chosen.
Gradient and hessian are checked against finite differences in `tests/test_pl_objective.py`. Round 6's D1 inputs
(B2 + preview + ratings upgrades), fitted on 73,290 races (fields 4 to 10, mean 7.1; a finish recorded on 98.2% of
runners), each row early stopped on the win log loss of the six months before the scored quarter, same 22,841 races:

| row | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|
| E0 D1 on BSP chances | 2961 | 1.6044 | 1.5926 | **+0.1087** | +0.1007 | +0.1159 |
| E1 Plackett-Luce depth 1 (the winner) | 417 | 1.6200 | 1.6096 | +0.1257 | +0.1175 | +0.1330 |
| E2 depth 3, equal weights | 648 | 1.6345 | 1.6269 | +0.1430 | +0.1329 | +0.1521 |
| E3 depth 3, weights 1, 0.5, 0.25 | 461 | 1.6195 | 1.6135 | +0.1296 | +0.1200 | +0.1382 |
| E4 the whole order | 2979 | 1.6560 | 1.6448 | +0.1609 | +0.1505 | +0.1702 |

| blend with E0 (weights fitted on the early-stopping months) | weights | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|
| E0 + E1 | 0.63, 0.43 | 1.6037 | 1.5931 | +0.1092 | +0.1010 | +0.1165 |
| E0 + E2 | 0.66, 0.51 | 1.6029 | 1.5929 | +0.1090 | +0.1001 | +0.1170 |
| E0 + E3 | 0.57, 0.56 | 1.6024 | 1.5937 | +0.1099 | +0.1012 | +0.1176 |
| E0 + E4 | 0.81, 0.33 | 1.6029 | 1.5915 | +0.1076 | +0.0987 | +0.1156 |

**The finishing order does not help, and the deeper it is read the worse it gets.** Second to fourth as labels
(E2) are 0.034 worse than the market's chances; the whole order (E4) 0.052 worse; even the winner alone (E1) is
0.017 behind BSP chances, which is the whole gain of the soft label measured on its own. Blending a finishing-order
model into E0 moves the gap by a thousandth either way (E0 + E4 at +0.1076 is within noise, and its early-stopping
score did not pick it: the months chose E0 + E3, which scores 0.001 WORSE than E0 alone). The reading is the same
as Test 10's: the learner is not where the gap is. Lower placings in a greyhound race are mostly interference and
luck from the draw, and a label that says "fifth beat sixth" teaches the model that noise. BSP chances stay the
label; the ensemble's winners twin stays as it is. Row C of MODELS_RESEARCH.md ("use the whole finishing order")
is answered: margins are already in the Elo, and the order beyond the winner is not information at this level.

Staking the chosen blend (E0 + E3) as Test 12 (rules chosen on the early-stopping months, scored once): **at GRV's
SP**, every qualifier at $8-$13 with an edge of 50% or more (820 bets there, +46.1%) scored **+40.0% and +21.2%**
(2,234 and 2,355 bets, A/E 1.406 and 1.227, longest losing runs 43 and 56); **at BSP** the chosen rule ($5-$8, 50%)
lost -11.3% / -18.5%. Same picture as Tests 12 to 16: the SP pays, BSP does not.

## Test 19: GRV's tips for this race, and the round cap (4 Nov 2026, gh topaz run 41854109531, `topaz_round8.py`)

GRV's analyst tips (tip1 to tip4) and the race's analyst comment live in the race record, not the bulk runs; the
Topaz-api wrapper's `get_races` is `GET /api/race?from&to&owningauthoritycode`, which lists race records for a date
range, and a month answers in one call: **199,205 VIC race records, 2013 to November 2026, pulled in five minutes**
(`mode=run races=yes`, cached beside the runs). Every scored runner has a tips record; 54% of runners are tipped
(up to four a race). Matched to runners by box number (what the compare of 5 Nov confirms; the loader also accepts
a dog id or a name). The leak check first, because a tip written after the race would show up here:

| year | races | with a tips record | runners tipped | tip 1 won | SP favourite won |
|---|---|---|---|---|---|
| 2013 | 3,507 | 100% | 51% | 34.2% (3,355) | 39.8% |
| 2014 | 3,320 | 100% | 50% | 34.7% (3,200) | 40.8% |
| 2015 | 5,733 | 100% | 49% | 33.6% (5,512) | 37.1% |
| 2016 | 4,136 | 100% | 50% | 33.4% (3,963) | 37.4% |
| 2017 | 4,536 | 100% | 52% | 35.8% (4,314) | 41.0% |
| 2018 | 5,212 | 100% | 52% | 36.2% (4,992) | 41.8% |
| 2019 | 8,250 | 100% | 55% | 37.1% (7,888) | 42.7% |
| 2020 | 8,866 | 100% | 54% | 35.8% (8,444) | 41.9% |
| 2021 | 10,742 | 100% | 56% | 36.6% (10,377) | 42.2% |
| 2022 | 10,292 | 100% | 56% | 35.8% (9,991) | 41.8% |
| 2023 | 9,478 | 100% | 56% | 34.7% (9,414) | 39.9% |
| 2024 | 10,082 | 100% | 52% | 32.7% (10,001) | 38.0% |
| 2025 | 10,502 | 100% | 54% | 33.7% (10,423) | 38.7% |
| 2026 | 9,143 | 100% | 56% | 33.2% (9,076) | 40.4% |

The first tip wins 33% to 37% of its races in every year, four to six points BELOW the SP favourite, with no year
out of line: an honest pre-race opinion, weaker than the market, which is what a legitimate tip looks like. Then
the model (round 6's D1 inputs, same fit and scoring as Tests 15 and 16, same 22,841 races):

| row | features | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| F0 D1 (B2 + preview + ratings upgrades) | 181 | 2883 | 1.6027 | 1.5911 | +0.1072 | +0.0989 | +0.1147 |
| F1 + GRV's tips for this race | 186 | 2971 | 1.5991 | 1.5900 | +0.1062 | +0.0988 | +0.1128 |
| F2 F1, round cap 6,000 | 186 | 4139 | 1.5985 | 1.5892 | **+0.1053** | +0.0981 | +0.1117 |

**The tips are worth 0.001, and the cap another 0.001**, each within the run-to-run noise of this split (D1 has
scored +0.1085, +0.1087 and +0.1072 on three fits today). The model takes to the tips hard, 45% of its splits
(tip_rank 25%, tip_top 20%), and gains almost nothing from them, which says the analyst's view was already in the
model through the preview's isBestBet and comment words (Test 15); the tips are the same opinion in another
column. The cap was binding in Test 16 (2,997 of 3,000) and is not at 6,000 (4,139 chosen), so the walk-forward
keeps its 3,000 for time and the standard split may use 6,000. Item 5 of MODELS_RESEARCH.md ("expert prices as
inputs ... small on top of the preview, since they overlap it") is confirmed, small. Both go into the final
walk-forward (`RACES_DIR` and the cap are switches on `topaz_walk.py`) because they are legitimate the evening
before and cost nothing; the 5 Nov compare says whether the tips are unchanged after the race.

Staking F2 as Test 12 (rules chosen on the early-stopping months, scored once): **at GRV's SP**, one bet a race at
$8-$13 with an edge of 50% or more (705 bets there, +36.8%) scored **+36.1% and +21.4%** (1,941 and 2,096 bets, A/E
1.376 and 1.229, longest losing runs 42 and 39). **At BSP** the chosen rule ($5-$8, 50%, every qualifier) lost
-7.6% / -18.4%.

## Test 18: the walk-forward with the preview and the ratings upgrades (4 Nov 2026, gh topaz run 41842337691, `topaz_walk.py`)

Test 14's walk-forward on round 3's B2, now with this race's GRV preview (Test 15) and the ratings upgrades (Test 16):
149 inputs plus 29 within-race relatives. The 181-input model does not fit 36 monthly refits inside the job, so it
refits **every second month** (`WALK_REFIT_EVERY=2`), 18 refits from December 2023, 73,238 to 102,838 training races,
about 8.5 minutes each, 155 minutes; a month between refits is priced by the previous refit, which still saw nothing
at or after its own month. Everything else as Test 14: 3,000 rounds on BSP chances and 400 on winners, recent years
weighted more, the rule each month chosen on the six months before it with at least 300 bets there.

### Log loss by month

| month | races | model | ensemble | GRV SP | BSP (races matched) | model gap to SP | gap to BSP |
|---|---|---|---|---|---|---|---|
| 2023-12 | 834 | 1.6300 | 1.6234 | 1.5940 | 1.5184 (754) | +0.0361 | +0.0903 |
| 2024-01 | 835 | 1.6246 | 1.6111 | 1.6075 | 1.4931 (723) | +0.0171 | +0.1091 |
| 2024-02 | 715 | 1.6432 | 1.6431 | 1.5765 | 1.5269 (664) | +0.0666 | +0.1088 |
| 2024-03 | 810 | 1.6304 | 1.6152 | 1.6308 | 1.4925 (683) | -0.0004 | +0.1027 |
| 2024-04 | 809 | 1.6289 | 1.6145 | 1.6111 | 1.4883 (705) | +0.0178 | +0.1051 |
| 2024-05 | 882 | 1.6264 | 1.6144 | 1.6492 | 1.5002 (718) | -0.0229 | +0.0765 |
| 2024-06 | 822 | 1.6760 | 1.6491 | 1.6596 | 1.5126 (640) | +0.0164 | +0.1009 |
| 2024-07 | 881 | 1.6672 | 1.6503 | 1.6876 | 1.5288 (723) | -0.0204 | +0.0922 |
| 2024-08 | 900 | 1.6619 | 1.6361 | 1.6499 | 1.4912 (705) | +0.0120 | +0.1044 |
| 2024-09 | 817 | 1.6524 | 1.6319 | 1.6379 | 1.4997 (697) | +0.0145 | +0.1177 |
| 2024-10 | 950 | 1.6152 | 1.6031 | 1.6172 | 1.4742 (835) | -0.0020 | +0.0984 |
| 2024-11 | 876 | 1.6217 | 1.6034 | 1.6091 | 1.5103 (744) | +0.0127 | +0.0742 |
| 2024-12 | 785 | 1.6758 | 1.6536 | 1.6790 | 1.5480 (616) | -0.0032 | +0.0700 |
| 2025-01 | 928 | 1.6233 | 1.6096 | 1.6159 | 1.4845 (831) | +0.0074 | +0.0996 |
| 2025-02 | 791 | 1.6255 | 1.6192 | 1.5999 | 1.5258 (749) | +0.0255 | +0.0851 |
| 2025-03 | 907 | 1.6355 | 1.6336 | 1.5737 | 1.4971 (842) | +0.0619 | +0.1134 |
| 2025-04 | 872 | 1.6239 | 1.6186 | 1.6231 | 1.4916 (774) | +0.0008 | +0.0995 |
| 2025-05 | 942 | 1.6645 | 1.6506 | 1.6700 | 1.5526 (787) | -0.0054 | +0.0645 |
| 2025-06 | 862 | 1.5971 | 1.5732 | 1.6204 | 1.4665 (747) | -0.0233 | +0.0869 |
| 2025-07 | 922 | 1.6254 | 1.6187 | 1.6292 | 1.5074 (815) | -0.0038 | +0.0818 |
| 2025-08 | 818 | 1.5389 | 1.5235 | 1.5227 | 1.4028 (723) | +0.0162 | +0.0973 |
| 2025-09 | 834 | 1.6078 | 1.5973 | 1.5933 | 1.4865 (721) | +0.0145 | +0.0824 |
| 2025-10 | 960 | 1.6286 | 1.6131 | 1.6347 | 1.4952 (821) | -0.0062 | +0.1006 |
| 2025-11 | 753 | 1.6015 | 1.5859 | 1.5705 | 1.4634 (666) | +0.0310 | +0.1060 |
| 2025-12 | 913 | 1.5881 | 1.5644 | 1.6146 | 1.4557 (786) | -0.0265 | +0.0895 |
| 2026-01 | 913 | 1.6305 | 1.6175 | 1.6056 | 1.4824 (824) | +0.0250 | +0.1190 |
| 2026-02 | 879 | 1.6148 | 1.6112 | 1.5675 | 1.4830 (828) | +0.0473 | +0.1078 |
| 2026-03 | 990 | 1.5813 | 1.5875 | 1.5360 | 1.4493 (963) | +0.0453 | +0.1219 |
| 2026-04 | 871 | 1.5526 | 1.5545 | 1.5089 | 1.4717 (860) | +0.0437 | +0.0813 |
| 2026-05 | 908 | 1.6421 | 1.6360 | 1.6255 | 1.5155 (821) | +0.0166 | +0.0954 |
| 2026-06 | 897 | 1.6263 | 1.6182 | 1.6411 | 1.4978 (814) | -0.0148 | +0.1028 |
| 2026-07 | 957 | 1.6051 | 1.6000 | 1.5671 | 1.4622 (886) | +0.0380 | +0.1284 |
| 2026-08 | 866 | 1.5784 | 1.5793 | 1.5156 | 1.4872 (856) | +0.0627 | +0.0880 |
| 2026-09 | 901 | 1.5394 | 1.5452 | 1.4641 | 1.4283 (900) | +0.0753 | +0.1106 |
| 2026-10 | 892 | 1.5252 | 1.5289 | 1.4322 | 1.4030 (892) | +0.0931 | +0.1222 |
| 2026-11 | 69 | 1.6248 | 1.6439 | 1.5317 | none matched | +0.0931 | |

Scored quarter as a whole (25,676 races): model 1.6145, ensemble 1.6040, SP 1.5952; on the 22,866 BSP-matched races
model 1.5824, BSP 1.4838, **gap +0.0987**, against Test 14's +0.1171 on B2 and the frozen +0.1267. The preview and
the ratings upgrades are worth 0.018 walk-forward, the same as their two 0.009s on the standard split, so those
gains are real and not an artefact of one split. **The model beat the SP outright in eleven of the 36 months**
(every negative gap above) and sits 0.019 behind it over the whole quarter; the August 2026 sharpening of the SP is
still there (+0.06 to +0.09 in the last three months) and the gap to BSP in those months is where it always was.

### Bets at GRV's SP, no commission, the rule chosen each month on the six months before it

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, one a race, $8-$13, 10% (319, +67%) | 60 | 7 | 1.135 | +7.3% | +4 |
| 2024-07 | blend, one a race, $8-$13, 10% (365, +66%) | 65 | 12 | 1.771 | +84.9% | +60 |
| 2024-08 | blend, all, $8-$13, 10% (476, +50%) | 81 | 8 | 0.964 | -2.7% | +57 |
| 2024-09 | blend, one a race, $13-$21, 5% (412, +74%) | 68 | 6 | 1.377 | +28.1% | +76 |
| 2024-10 | blend, one a race, $13-$21, 5% (417, +71%) | 82 | 2 | 0.387 | -60.7% | +27 |
| 2024-11 | blend, all, $8-$13, 20% (329, +62%) | 54 | 6 | 1.096 | +22.2% | +39 |
| 2024-12 | ensemble, all, $5-$8, 50% (567, +45%) | 77 | 18 | 1.464 | +45.1% | +73 |
| 2025-01 | blend, all, $1.5-$21, 30% (638, +50%) | 142 | 40 | 1.523 | +45.4% | +138 |
| 2025-02 | ensemble, one a race, $5-$8, 50% (544, +48%) | 84 | 19 | 1.439 | +45.0% | +176 |
| 2025-03 | ensemble, all, $5-$8, 50% (535, +48%) | 98 | 13 | 0.852 | -14.2% | +162 |
| 2025-04 | blend, one a race, $8-$13, 10% (439, +63%) | 81 | 13 | 1.562 | +57.0% | +208 |
| 2025-05 | blend, one a race, $8-$13, 10% (440, +54%) | 77 | 19 | 2.418 | +147.4% | +321 |
| 2025-06 | blend, one a race, $8-$13, 10% (526, +76%) | 81 | 12 | 1.397 | +37.9% | +352 |
| 2025-07 | blend, one a race, $8-$13, 10% (541, +72%) | 84 | 14 | 1.648 | +61.0% | +403 |
| 2025-08 | blend, all, $8-$13, 20% (309, +100%) | 38 | 9 | 2.324 | +134.2% | +454 |
| 2025-09 | blend, all, $8-$13, 10% (546, +86%) | 84 | 10 | 1.153 | +11.0% | +464 |
| 2025-10 | blend, all, $8-$13, 20% (355, +101%) | 62 | 10 | 1.572 | +54.4% | +497 |
| 2025-11 | blend, all, $8-$13, 20% (354, +97%) | 55 | 13 | 2.331 | +127.5% | +567 |
| 2025-12 | blend, one a race, $1.5-$21, 30% (535, +84%) | 104 | 41 | 2.119 | +115.9% | +688 |
| 2026-01 | blend, one a race, $1.5-$21, 30% (566, +83%) | 104 | 21 | 1.191 | +19.6% | +708 |
| 2026-02 | blend, one a race, $1.5-$21, 30% (466, +74%) | 67 | 15 | 1.462 | +26.7% | +726 |
| 2026-03 | blend, one a race, $1.5-$21, 30% (355, +70%) | 93 | 19 | 1.171 | +14.1% | +739 |
| 2026-04 | blend, one a race, $1.5-$21, 30% (306, +63%) | 35 | 5 | 1.047 | +40.9% | +753 |
| 2026-05 | blend, all, $5-$8, 10% (310, +51%) | 60 | 10 | 1.043 | -0.3% | +753 |
| 2026-06 | blend, one a race, $1.5-$21, 20% (560, +50%) | 111 | 36 | 1.759 | +99.2% | +863 |
| 2026-07 | blend, one a race, $1.5-$21, 20% (508, +46%) | 78 | 18 | 1.294 | +26.4% | +884 |
| 2026-08 | blend, one a race, $8-$13, 2% (624, +46%) | 94 | 10 | 1.042 | +7.1% | +891 |
| 2026-09 | blend, one a race, $1.5-$21, 20% (400, +42%) | 56 | 7 | 0.830 | +1.8% | +892 |
| 2026-10 | blend, one a race, $1.5-$21, 10% (933, +34%) | 123 | 22 | 1.096 | +15.0% | +910 |
| 2026-11 | blend, one a race, $8-$13, 2% (364, +34%) | 4 | 1 | 2.380 | +150.0% | +916 |

- **Sequential rule**, 1st half: 1,150 bets, A/E 1.383, flat ROI **+35.7%**, bank x6.69 at 0.5% a bet, worst
  drawdown 32%, longest losing run 57. 2nd half: 1,152 bets, A/E 1.411, **+43.9%**, bank x10.80, worst drawdown
  14%, longest losing run 29. All: 2,302 bets, A/E 1.398, +39.8%, bank x72.24. **Months in profit 26 of 30**, and
  the last six all positive: Jun 2026 +99% (111 bets), Jul +26% (78), Aug +7% (94), Sep +2% (56), Oct +15% (123),
  Nov +150% (4). Test 14's B2 model had 23 of 30, and lost 53% in October.
- **Test 12's fixed rule** (all qualifiers, $8-$13, 50%): **+40.8% and +23.6%** (2,132 and 2,137 bets, A/E 1.425 and
  1.257, worst drawdown 26% and 34%, longest losing runs 38 and 47; all 4,269 bets +32.2%); 25 of 30 months; last
  six +60%, +54%, -14%, +12%, -29%, -29% (14 bets). Test 14's B2 walk scored the same rule +29.7% / +19.0%.
- **Test 13's fixed rule** (one a race, $5-$8, 50%): +29.3% and +19.5% (1,052 and 1,053 bets, A/E 1.292 and 1.205,
  drawdown 17% and 30%, losing runs 24 and 26; all 2,105 bets +24.4%); 24 of 30 months; last six +57%, -26%, -2%,
  -18%, -12%, -100% (6 bets). Test 14: +20.7% / +14.3%.

The better model bets less and more evenly: the sequential rule's halves are closer together than Test 14's (+35.7
and +43.9 against +53.7 and +48.0) on about the same number of bets, its worst drawdowns are smaller, and both fixed
rules gained about ten points of ROI in each half. The chooser took the blend with the SP in 27 of 30 months and
the ensemble in three (the first time a non-blend signal has been picked at the SP). The two cautions of Test 14
stand unchanged: the blend bets at the SP, not at the open, and the SP has sharpened since August.

### Bets at BSP, 8% commission on winnings

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | ensemble, one a race, $5-$8, 50% (420, +14%) | 62 | 6 | 0.621 | -42.5% | -26 |
| 2024-07 | blend, one a race, $13-$21, 30% (700, +8%) | 125 | 8 | 1.052 | -4.2% | -32 |
| 2024-08 | blend, all, $13-$21, 30% (773, +6%) | 109 | 7 | 1.047 | -3.3% | -35 |
| 2024-09 | blend, all, $13-$21, 30% (750, +13%) | 118 | 8 | 1.114 | +10.1% | -23 |
| 2024-10 | blend, one a race, $13-$21, 30% (693, +16%) | 131 | 10 | 1.259 | +15.5% | -3 |
| 2024-11 | blend, one a race, $1.5-$21, 50% (388, +27%) | 92 | 9 | 1.241 | +29.9% | +25 |
| 2024-12 | blend, all, $1.5-$21, 50% (431, +22%) | 62 | 3 | 0.662 | -43.3% | -2 |
| 2025-01 | blend, one a race, $1.5-$21, 50% (410, +8%) | 71 | 3 | 0.566 | -42.7% | -33 |
| 2025-02 | model, one a race, $3-$5, 30% (338, +9%) | 73 | 15 | 0.830 | -22.5% | -49 |
| 2025-03 | ensemble, one a race, $3-$5, 30% (471, +7%) | 91 | 22 | 0.955 | -10.2% | -58 |
| 2025-04 | blend, one a race, $1.5-$21, 50% (431, +5%) | 71 | 4 | 0.703 | -47.6% | -92 |
| 2025-05 | blend, all, $8-$13, 30% (507, +3%) | 75 | 13 | 1.813 | +72.6% | -38 |
| 2025-06 | blend, all, $8-$13, 30% (479, +7%) | 84 | 3 | 0.372 | -66.3% | -93 |
| 2025-07 | ensemble, one a race, $8-$13, 2% (2,231, +0%) | 400 | 41 | 1.057 | -1.6% | -99 |
| 2025-08 | blend, one a race, $1.5-$21, 50% (434, +18%) | 55 | 4 | 0.975 | +11.0% | -93 |
| 2025-09 | blend, one a race, $1.5-$21, 50% (434, +19%) | 60 | 3 | 0.632 | -35.0% | -114 |
| 2025-10 | ensemble, one a race, $3-$5, 30% (466, +6%) | 88 | 18 | 0.829 | -20.2% | -132 |
| 2025-11 | blend, all, $1.5-$21, 50% (426, +16%) | 59 | 6 | 1.397 | +33.7% | -112 |
| 2025-12 | blend, all, $1.5-$21, 50% (403, +23%) | 73 | 5 | 0.862 | -27.9% | -133 |
| 2026-01 | blend, all, $1.5-$21, 50% (418, +14%) | 97 | 4 | 0.546 | -52.3% | -183 |
| 2026-02 | model, one a race, $1.5-$3, 2% (434, +3%) | 82 | 32 | 0.901 | -12.0% | -193 |
| 2026-03 | ensemble, one a race, $8-$13, 10% (1,840, +2%) | 356 | 35 | 1.000 | -6.3% | -216 |
| 2026-04 | blend, one a race, $8-$13, 20% (855, +4%) | 166 | 19 | 1.191 | +11.1% | -197 |
| 2026-05 | blend, one a race, $8-$13, 20% (893, +6%) | 164 | 16 | 1.005 | -8.4% | -211 |
| 2026-06 | ensemble, one a race, $8-$13, 5% (2,122, +3%) | 350 | 39 | 1.134 | +3.1% | -200 |
| 2026-07 | blend, one a race, $8-$13, 20% (955, +11%) | 198 | 14 | 0.736 | -33.4% | -266 |
| 2026-08 | blend, one a race, $8-$13, 10% (1,518, +3%) | 258 | 28 | 1.114 | +6.5% | -250 |
| 2026-09 | model, one a race, $3-$5, 30% (444, +9%) | 72 | 16 | 0.899 | -9.1% | -256 |
| 2026-10 | model, one a race, $3-$5, 30% (415, +7%) | 67 | 15 | 0.919 | -12.0% | -264 |

- Sequential rule: 1st half 1,854 bets, A/E 0.953, **-6.9%**, worst drawdown 64%, longest losing run 51; 2nd half
  1,855 bets, A/E 0.978, **-7.4%**, drawdown 65%, losing run 74; all 3,709 bets, A/E 0.967, -7.1%; 9 of 29 months
  in profit; last six -8%, +3%, -33%, +6%, -9%, -12%.
- Test 12's rule: -2.0% and -4.1% (2,275 and 2,279 bets, A/E 1.058 and 1.034; all 4,554 bets -3.0%); 14 of 29 months.
- Test 13's rule: -13.7% and -16.3% (981 and 988 bets, A/E 0.923 and 0.890; all 1,969 bets -15.0%); 7 of 29 months.

**Still nothing at BSP** with a model 0.018 closer to it. The best rule on any six months there sits at +3% to +27%
and does not hold the next month; the A/E against the sharpest price is 0.97. The next walk-forward adds GRV's tips
(Test 19, legitimate and worth 0.001) and lifts the BSP-chance rounds to 4,000 (`WALK_ROUNDS_A`, after Test 19's
early stopping chose 4,139 with the cap lifted), and GRV's rating goes in the one after if the 5 Nov compare clears
it. The open prices decide what any of this is worth at the price we can actually take.

## Test 20: the walk-forward with GRV's tips and 4,000 rounds (4 Nov 2026, gh topaz run 41875722363, `topaz_walk.py`)

Test 18's walk-forward (preview, ratings upgrades, refit every second month) plus GRV's tips for this race (Test 19,
154 inputs plus 29 relatives) and the BSP-chance model at 4,000 rounds instead of 3,000 (`WALK_ROUNDS_A`). 18 refits,
139 minutes (7.7 a refit, the same as Test 18's 3,000-round refits because the tips make the trees shallower).

| month | races | model | ensemble | GRV SP | BSP (races matched) | model gap to SP | gap to BSP |
|---|---|---|---|---|---|---|---|
| 2023-12 | 834 | 1.6310 | 1.6259 | 1.5940 | 1.5184 (754) | +0.0371 | +0.0912 |
| 2024-01 | 835 | 1.6283 | 1.6176 | 1.6075 | 1.4931 (723) | +0.0208 | +0.1109 |
| 2024-02 | 715 | 1.6412 | 1.6436 | 1.5765 | 1.5269 (664) | +0.0646 | +0.1068 |
| 2024-03 | 810 | 1.6251 | 1.6134 | 1.6308 | 1.4925 (683) | -0.0057 | +0.0977 |
| 2024-04 | 809 | 1.6197 | 1.6027 | 1.6111 | 1.4883 (705) | +0.0086 | +0.0936 |
| 2024-05 | 882 | 1.6287 | 1.6155 | 1.6492 | 1.5002 (718) | -0.0205 | +0.0814 |
| 2024-06 | 822 | 1.6759 | 1.6509 | 1.6596 | 1.5126 (640) | +0.0163 | +0.0993 |
| 2024-07 | 881 | 1.6645 | 1.6471 | 1.6876 | 1.5288 (723) | -0.0231 | +0.0866 |
| 2024-08 | 900 | 1.6542 | 1.6264 | 1.6499 | 1.4912 (705) | +0.0043 | +0.0935 |
| 2024-09 | 817 | 1.6468 | 1.6295 | 1.6379 | 1.4997 (697) | +0.0090 | +0.1090 |
| 2024-10 | 950 | 1.6215 | 1.6066 | 1.6172 | 1.4742 (835) | +0.0043 | +0.1041 |
| 2024-11 | 876 | 1.6234 | 1.6042 | 1.6091 | 1.5103 (744) | +0.0144 | +0.0733 |
| 2024-12 | 785 | 1.6781 | 1.6536 | 1.6790 | 1.5480 (616) | -0.0009 | +0.0736 |
| 2025-01 | 928 | 1.6212 | 1.6144 | 1.6159 | 1.4845 (831) | +0.0053 | +0.0961 |
| 2025-02 | 791 | 1.6264 | 1.6172 | 1.5999 | 1.5258 (749) | +0.0265 | +0.0849 |
| 2025-03 | 907 | 1.6333 | 1.6247 | 1.5737 | 1.4971 (842) | +0.0596 | +0.1126 |
| 2025-04 | 872 | 1.6201 | 1.6117 | 1.6231 | 1.4916 (774) | -0.0030 | +0.0961 |
| 2025-05 | 942 | 1.6656 | 1.6517 | 1.6700 | 1.5526 (787) | -0.0044 | +0.0669 |
| 2025-06 | 862 | 1.5908 | 1.5658 | 1.6204 | 1.4665 (747) | -0.0296 | +0.0791 |
| 2025-07 | 922 | 1.6193 | 1.6108 | 1.6292 | 1.5074 (815) | -0.0099 | +0.0790 |
| 2025-08 | 818 | 1.5442 | 1.5251 | 1.5227 | 1.4028 (723) | +0.0215 | +0.1010 |
| 2025-09 | 834 | 1.6001 | 1.5882 | 1.5933 | 1.4865 (721) | +0.0068 | +0.0785 |
| 2025-10 | 960 | 1.6264 | 1.6080 | 1.6347 | 1.4952 (821) | -0.0083 | +0.0974 |
| 2025-11 | 753 | 1.6011 | 1.5844 | 1.5705 | 1.4634 (666) | +0.0306 | +0.1050 |
| 2025-12 | 913 | 1.5839 | 1.5588 | 1.6146 | 1.4557 (786) | -0.0307 | +0.0865 |
| 2026-01 | 913 | 1.6241 | 1.6093 | 1.6056 | 1.4824 (824) | +0.0185 | +0.1113 |
| 2026-02 | 879 | 1.6051 | 1.6003 | 1.5675 | 1.4830 (828) | +0.0376 | +0.0988 |
| 2026-03 | 990 | 1.5806 | 1.5820 | 1.5360 | 1.4493 (963) | +0.0447 | +0.1214 |
| 2026-04 | 871 | 1.5509 | 1.5506 | 1.5089 | 1.4717 (860) | +0.0420 | +0.0799 |
| 2026-05 | 908 | 1.6371 | 1.6292 | 1.6255 | 1.5155 (821) | +0.0116 | +0.0905 |
| 2026-06 | 897 | 1.6267 | 1.6208 | 1.6411 | 1.4978 (814) | -0.0145 | +0.1035 |
| 2026-07 | 957 | 1.6085 | 1.6035 | 1.5671 | 1.4622 (886) | +0.0414 | +0.1299 |
| 2026-08 | 866 | 1.5808 | 1.5830 | 1.5156 | 1.4872 (856) | +0.0652 | +0.0905 |
| 2026-09 | 901 | 1.5323 | 1.5381 | 1.4641 | 1.4283 (900) | +0.0682 | +0.1031 |
| 2026-10 | 892 | 1.5147 | 1.5185 | 1.4322 | 1.4030 (892) | +0.0826 | +0.1117 |
| 2026-11 | 69 | 1.6178 | 1.6386 | 1.5317 | none matched | +0.0861 | |

Scored quarter as a whole (25,676 races): model 1.6122, ensemble 1.6006, SP 1.5952; on the 22,866 BSP-matched races
model 1.5797, BSP 1.4838, **gap +0.0959** against Test 18's +0.0987 and Test 14's +0.1171. The model beat the SP in
twelve of 36 months and sits 0.017 behind it on the quarter. The tips and the extra rounds are worth 0.003
walk-forward, the two 0.001s of Test 19 and a little more: real, small, and kept.

### Bets at GRV's SP, no commission

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, all, $8-$13, 10% (309, +58%) | 61 | 5 | 0.808 | -27.0% | -16 |
| 2024-07 | blend, one a race, $8-$13, 5% (485, +60%) | 84 | 16 | 1.801 | +92.0% | +61 |
| 2024-08 | blend, one a race, $13-$21, 5% (356, +61%) | 75 | 8 | 1.712 | +58.3% | +104 |
| 2024-09 | blend, one a race, $13-$21, 10% (314, +80%) | 58 | 5 | 1.334 | +28.1% | +121 |
| 2024-10 | blend, one a race, $13-$21, 10% (315, +78%) | 68 | 1 | 0.233 | -77.9% | +68 |
| 2024-11 | blend, all, $8-$13, 20% (307, +56%) | 49 | 4 | 0.798 | -15.1% | +60 |
| 2024-12 | ensemble, all, $5-$8, 50% (540, +43%) | 83 | 20 | 1.501 | +47.8% | +100 |
| 2025-01 | ensemble, one a race, $5-$8, 50% (528, +46%) | 97 | 18 | 1.163 | +17.1% | +117 |
| 2025-02 | blend, one a race, $1.5-$21, 30% (454, +45%) | 63 | 16 | 1.493 | +55.2% | +152 |
| 2025-03 | blend, one a race, $8-$13, 10% (467, +56%) | 75 | 15 | 1.958 | +106.9% | +232 |
| 2025-04 | blend, one a race, $8-$13, 5% (561, +64%) | 94 | 15 | 1.572 | +57.3% | +286 |
| 2025-05 | blend, one a race, $8-$13, 10% (414, +68%) | 63 | 12 | 1.899 | +91.9% | +344 |
| 2025-06 | blend, one a race, $8-$13, 10% (482, +83%) | 76 | 12 | 1.502 | +45.7% | +378 |
| 2025-07 | blend, one a race, $8-$13, 10% (501, +76%) | 84 | 20 | 2.390 | +140.2% | +496 |
| 2025-08 | blend, one a race, $8-$13, 10% (524, +95%) | 83 | 15 | 1.781 | +72.3% | +556 |
| 2025-09 | blend, all, $8-$13, 10% (519, +91%) | 69 | 9 | 1.288 | +25.2% | +573 |
| 2025-10 | blend, all, $8-$13, 20% (333, +103%) | 53 | 10 | 1.850 | +76.4% | +614 |
| 2025-11 | blend, all, $8-$13, 20% (323, +104%) | 47 | 15 | 3.111 | +207.9% | +712 |
| 2025-12 | blend, one a race, $8-$13, 10% (458, +82%) | 87 | 14 | 1.553 | +52.3% | +757 |
| 2026-01 | blend, one a race, $8-$13, 10% (475, +77%) | 101 | 16 | 1.535 | +48.1% | +806 |
| 2026-02 | blend, one a race, $8-$13, 10% (407, +71%) | 74 | 12 | 1.566 | +48.9% | +842 |
| 2026-03 | blend, one a race, $8-$13, 10% (422, +65%) | 94 | 7 | 0.734 | -26.3% | +817 |
| 2026-04 | blend, one a race, $1.5-$21, 30% (302, +76%) | 41 | 6 | 1.043 | +57.8% | +841 |
| 2026-05 | blend, one a race, $1.5-$21, 20% (449, +55%) | 90 | 20 | 1.295 | +36.8% | +874 |
| 2026-06 | blend, one a race, $1.5-$21, 20% (584, +44%) | 111 | 33 | 1.575 | +61.0% | +942 |
| 2026-07 | blend, one a race, $1.5-$21, 20% (500, +44%) | 82 | 15 | 1.073 | +1.1% | +943 |
| 2026-08 | blend, all, $1.5-$21, 20% (452, +54%) | 54 | 10 | 1.258 | +16.3% | +951 |
| 2026-09 | blend, all, $1.5-$21, 20% (341, +65%) | 45 | 5 | 0.835 | -24.7% | +940 |
| 2026-10 | model, one a race, $8-$13, 50% (842, +28%) | 138 | 10 | 0.740 | -28.1% | +902 |
| 2026-11 | blend, all, $1.5-$21, 10% (598, +28%) | 7 | 1 | 0.931 | +42.9% | +904 |

- **Sequential rule**: 1st half 1,102 bets, A/E 1.507, **+49.7%**, bank x13.02 at 0.5% a bet, worst drawdown 36%,
  longest losing run 48; 2nd half 1,104 bets, A/E 1.324, **+32.3%**, bank x5.13, drawdown 31%, losing run 33; all
  2,206 bets, A/E 1.409, +41.0%, bank x66.78. Months in profit 24 of 30; last six +61% (111), +1% (82), +16% (54),
  -25% (45), -28% (138), +43% (7).
- **Test 12's rule**: +44.0% and +22.0% (2,004 and 2,007 bets, A/E 1.453 and 1.232, drawdown 24% and 43%, losing runs
  42 and 45; all 4,011 bets +33.0%); 23 of 30 months; last six +56%, +61%, -10%, +15%, -31%, -23% (13).
- **Test 13's rule**: +23.3% and +16.3% (1,034 and 1,034 bets, A/E 1.225 and 1.175, drawdown 15% and 32%, losing runs
  17 and 28; all 2,068 bets +19.8%); 23 of 30 months; last six +23%, -52%, +2%, -2%, -17%, +23% (6).

The same money as Test 18 (+41.0% against +39.8% over all bets, Test 12's rule +33.0% against +32.2%) arranged less
evenly: 24 months in profit against 26, and September and October 2026 lost where Test 18's model made +2% and +15%.
October is the month the chooser picked the model alone for the first time at the SP (the blend's six months before
it had fallen to +28%), on 138 bets, and lost 28%. A gap 0.003 smaller did not buy a steadier bet.

### Bets at BSP, 8% commission on winnings

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, one a race, $5-$8, 20% (380, +19%) | 45 | 7 | 0.962 | -14.5% | -7 |
| 2024-07 | blend, one a race, $8-$13, 20% (762, +11%) | 141 | 13 | 0.962 | -5.7% | -14 |
| 2024-08 | model, one a race, $5-$8, 50% (361, +8%) | 48 | 4 | 0.517 | -52.3% | -40 |
| 2024-09 | blend, all, $1.5-$21, 50% (380, +19%) | 59 | 4 | 0.877 | -10.5% | -46 |
| 2024-10 | blend, one a race, $1.5-$21, 50% (346, +29%) | 62 | 3 | 0.678 | -41.7% | -72 |
| 2024-11 | blend, one a race, $1.5-$21, 50% (348, +35%) | 83 | 7 | 1.127 | +13.3% | -61 |
| 2024-12 | blend, one a race, $8-$13, 30% (451, +22%) | 49 | 5 | 1.060 | -7.5% | -64 |
| 2025-01 | blend, one a race, $8-$13, 30% (436, +18%) | 69 | 3 | 0.433 | -57.2% | -104 |
| 2025-02 | blend, one a race, $8-$13, 30% (422, +7%) | 74 | 11 | 1.574 | +51.7% | -65 |
| 2025-03 | blend, one a race, $8-$13, 30% (428, +12%) | 64 | 8 | 1.283 | +25.1% | -49 |
| 2025-04 | blend, one a race, $8-$13, 30% (430, +12%) | 94 | 9 | 0.987 | -5.3% | -54 |
| 2025-05 | blend, one a race, $8-$13, 30% (450, +14%) | 73 | 13 | 1.834 | +67.4% | -5 |
| 2025-06 | blend, one a race, $8-$13, 30% (423, +13%) | 75 | 5 | 0.687 | -35.0% | -31 |
| 2025-07 | blend, one a race, $8-$13, 30% (449, +7%) | 91 | 9 | 1.020 | -0.2% | -32 |
| 2025-08 | blend, one a race, $8-$13, 30% (471, +15%) | 68 | 9 | 1.359 | +22.7% | -16 |
| 2025-09 | blend, one a race, $1.5-$21, 50% (394, +19%) | 48 | 0 | 0.000 | -100.0% | -64 |
| 2025-10 | blend, one a race, $1.5-$3, 2% (348, +10%) | 68 | 31 | 1.074 | +3.2% | -62 |
| 2025-11 | blend, one a race, $1.5-$21, 50% (364, +16%) | 52 | 6 | 1.506 | +50.9% | -35 |
| 2025-12 | blend, all, $1.5-$21, 50% (366, +29%) | 69 | 5 | 0.928 | -30.5% | -56 |
| 2026-01 | blend, one a race, $1.5-$21, 50% (359, +17%) | 76 | 3 | 0.571 | -53.0% | -97 |
| 2026-02 | model, one a race, $8-$13, 5% (2,001, +4%) | 326 | 37 | 1.159 | +7.9% | -71 |
| 2026-03 | model, one a race, $8-$13, 5% (2,010, +3%) | 376 | 35 | 0.947 | -11.0% | -112 |
| 2026-04 | blend, one a race, $8-$13, 2% (1,769, +3%) | 327 | 33 | 1.029 | -3.4% | -124 |
| 2026-05 | blend, one a race, $8-$13, 2% (1,832, +1%) | 306 | 42 | 1.407 | +30.2% | -31 |
| 2026-06 | blend, one a race, $8-$13, 30% (539, +5%) | 90 | 13 | 1.481 | +31.9% | -2 |
| 2026-07 | blend, one a race, $8-$13, 30% (547, +15%) | 108 | 9 | 0.872 | -21.9% | -26 |
| 2026-08 | blend, one a race, $8-$13, 30% (582, +11%) | 104 | 13 | 1.301 | +27.0% | +2 |
| 2026-09 | blend, one a race, $8-$13, 30% (605, +16%) | 99 | 7 | 0.710 | -31.4% | -29 |
| 2026-10 | blend, one a race, $8-$13, 30% (600, +14%) | 102 | 9 | 0.887 | -12.6% | -42 |

- Sequential rule: 1st half 1,619 bets, A/E 1.042, **-2.7%**, worst drawdown 51%, longest losing run 73; 2nd half
  1,627 bets, A/E 1.068, **+0.1%**, drawdown 53%, losing run 35; all 3,246 bets, A/E 1.054, -1.3%; 11 of 29 months;
  last six +30% (306), +32% (90), -22% (108), +27% (104), -31% (99), -13% (102).
- Test 12's rule: +4.2% and -7.6% (2,217 and 2,232 bets, A/E 1.116 and 0.993; all 4,449 bets -1.7%); 12 of 29 months.
- Test 13's rule: -7.8% and -10.2% (1,006 and 1,006 bets, A/E 0.985 and 0.955; all 2,012 bets -9.0%); 9 of 29 months.

At BSP this is the first walk-forward that does not lose outright: the sequential rule's A/E is 1.05 and its second
half is level, and Test 12's rule shows a profit in its first half. It is still not a bet (a 51% drawdown for
nothing), but the direction is the direction. Both switches stay on for the production model.

## TAB's own racing feed (5 Nov 2026, run 41911907844)

The TAB app shows an "Open" price beside the current price for every greyhound runner (the founder's screenshots of
Sandown R1 at 7:47am: Kiwi Evoca open $1.95, $1.45 half an hour later; TAB opened the market between 6:45 and
7:16am, as it opened Geelong at 7:22 on 27 Oct, and in the founder's experience TAB goes up first and Sportsbet
copies). So TAB keeps the open and serves it to its app, and `greyhound/tab_api.py` reads the same public
tab-info-service with an honest client identity (field names first, the open per runner if it is there). From a
GitHub runner the service answers a plain script with an HTML page, not JSON (api.beta.tab.com.au; api.tab.com.au
does not resolve), and we do not dress a script up as a browser to get past that. It is TAB's feed to serve or not.
What this leaves: the recorder runs from Australia, where the founder is, as a one-line scheduled command on his
machine each morning after 7:30am (TAB keeps the open all day, so one read catches every race's open), or the
BetMatic routes in the sections above. The CSV it writes is the input `greyhound/opens_join.py` expects.

## Tonight's card is sealed in the public log (5 Nov 2026)

`topaz_price_upcoming.py` prices the day's VIC card before it runs. Its first run (41911162992) printed GRV's rating,
pre-race price and tip for two races' runners into the Actions log and the report artifact, and both are public on
this repository: the founder's rule is that Topaz data never sits anywhere public. The script now prints only counts,
field names and ciphertext: the card is gzip'd, encrypted with a fresh AES-256 key, and that key is encrypted to
`greyhound/keys/card_pub.pem` (`greyhound/sealed.py`, RSA-OAEP). The private key lives only where the card is read,
never in the repository. Each base64 line carries a CRC32 so a copied line can be checked on its own. The unsealed
card becomes the race page through `research/greyhound/card_page.py`, which is never committed and goes to a private
artifact. The first run's log and its report artifact still hold those two races' GRV values; deleting them is the
founder's call.

The key and the scripts that read the logs were kept in a cloud container's scratch folder and went with it on 24 Nov
and again overnight on 24 Dec. The scripts are now `scripts/gh_reader.py` (newkey, unseal, day, bets). The key still
stays out of the repository: when it is lost, make a new one with `newkey`, merge its public half and run the settles
again. The ledgers live in the Actions cache, so only the reading is lost, not the record.

## Test 21: the gallops value rule on the dogs, and early speed (5 Nov 2026, gh topaz run 41923647913, `topaz_round9.py`)

Round 8's F2 model (D1 + preview + tips; early stopping chose 4,559 rounds), fitted once on the standard split and
scored once on the races from 3 June 2024 (25,639 with GRV's SP, 22,841 with BSP on every runner).

### Early speed (founder, on Sandown R1: "box 1, he just leads and the race is over, so the early split should matter")

From each race's own in-running record, every race since 2013: **the dog first at the first point wins 52.7%**
(103,716 runs), 52.3% from box 1 and 53.8% from boxes 7-8. Leading early decides half of all races. Knowing who will
lead is the hard part: the fastest dog on the pre-race early-speed rating leads only 30.3% of the time (39.0% from
box 1). Does the model price the early-speed dogs right? Actual wins against each price's expected wins:

| dogs | runners | wins | win % | our model expected | A/E vs our model | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|---|---|
| fastest early, clear of the next, box 1 | 1,545 | 399 | 25.8% | 412 | 0.969 | 0.999 | 1.040 |
| fastest early, clear of the next, boxes 2-3 | 2,906 | 613 | 21.1% | 661 | 0.927 | 0.940 | 0.991 |
| fastest early, box 1 | 3,065 | 727 | 23.7% | 767 | 0.948 | 0.975 | 1.008 |
| fastest early, boxes 2-3 | 5,861 | 1,218 | 20.8% | 1,255 | 0.971 | 0.979 | 1.027 |
| fastest early, boxes 4-6 | 7,753 | 1,504 | 19.4% | 1,528 | 0.984 | 0.979 | 1.024 |
| fastest early, boxes 7-8 | 6,137 | 1,236 | 20.1% | 1,252 | 0.987 | 0.978 | 1.027 |
| second fastest early, box 1-3 | 8,845 | 1,772 | 20.0% | 1,715 | 1.033 | 1.039 | 1.073 |
| second fastest early, box 4-8 | 13,916 | 2,339 | 16.8% | 2,296 | 1.019 | 1.001 | 1.027 |
| third or slower early, box 1 | 15,132 | 2,487 | 16.4% | 2,433 | 1.022 | 1.020 | 1.032 |
| third or slower early, boxes 2-8 | 95,720 | 10,984 | 11.5% | 10,958 | 1.002 | 1.002 | 0.972 |

**The model does not under-price the early-speed dogs; it slightly over-prices them** (A/E 0.93-0.99 against our
model for every "fastest early" group, against BSP's 0.94-1.00), and the second-fastest early dogs drawn inside win a
little more often than both our model and BSP expect (1.03-1.04). The fastest early dog on a past-splits rating wins
20-26%, not the 52.7% a leader wins, because a third of the time it does not lead. The gain is in predicting the lead
better, not in weighting it more: the held-out-last-start inputs (Test 22) are the first try at that.

### The gallops value rule

As research/form_gbm/README.md writes it: a logit blend of our chance with the market's (Benter's stage 2, weights
fitted on the early-stopping months), a value bet when the market price is at least RATIO x the blended price, our
price $2-$15 (and any), staked Kelly x75 units on the chance halfway between the blend and the market, capped at 4.
1.3x is the founder's and the headline, decided before the run.

At **GRV's SP**, no commission (blend weights: ours 0.49, the SP 0.69, against about 0.2 for the model in Test 9):

| ratio | our price | half | bets | winners | A/E | flat ROI | Kelly x75 units staked | Kelly ROI | units won | worst drawdown (units) | longest losing run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **1.3x** | **$2-$15** | **1st** | **710** | **173** | **1.522** | **+55.3%** | **1,413 (avg 1.99)** | **+56.4%** | **+797** | **58** | **21** |
| **1.3x** | **$2-$15** | **2nd** | **708** | **153** | **1.461** | **+47.6%** | **1,203 (avg 1.70)** | **+59.2%** | **+712** | **43** | **23** |
| 1.3x | any | 1st | 884 | 197 | 1.484 | +35.8% | 1,600 (avg 1.81) | +54.0% | +864 | 59 | 25 |
| 1.3x | any | 2nd | 903 | 187 | 1.532 | +65.4% | 1,378 (avg 1.53) | +62.5% | +861 | 41 | 25 |
| 1.2x | $2-$15 | 1st | 1,676 | 405 | 1.375 | +36.7% | 2,333 (avg 1.39) | +46.2% | +1,077 | 66 | 22 |
| 1.2x | $2-$15 | 2nd | 1,721 | 374 | 1.325 | +35.1% | 2,011 (avg 1.17) | +45.0% | +904 | 67 | 24 |
| 1.2x | any | 1st | 2,045 | 463 | 1.353 | +25.9% | 2,671 (avg 1.31) | +44.0% | +1,177 | 72 | 28 |
| 1.2x | any | 2nd | 2,162 | 433 | 1.336 | +36.1% | 2,300 (avg 1.06) | +46.1% | +1,060 | 65 | 23 |
| 1.1x | $2-$15 | 1st | 2,574 | 611 | 1.277 | +31.6% | 2,719 (avg 1.06) | +41.3% | +1,122 | 67 | 26 |
| 1.1x | $2-$15 | 2nd | 2,598 | 539 | 1.192 | +21.8% | 2,317 (avg 0.89) | +38.6% | +894 | 72 | 30 |
| 1.1x | any | 1st | 3,100 | 696 | 1.255 | +22.2% | 3,144 (avg 1.01) | +39.5% | +1,242 | 70 | 29 |
| 1.1x | any | 2nd | 3,232 | 630 | 1.213 | +28.2% | 2,655 (avg 0.82) | +40.2% | +1,067 | 69 | 32 |

At **BSP**, 8% commission on winnings, the blend fitted on the early-stopping months puts **no weight on our model**
(ours -0.04, BSP 1.03), so the rule finds almost nothing: 5 bets in the first half at 1.3x, none in the second; at 1.1x
29 and 22 bets at -17.1% and -14.2% flat.

**The founder's rule is the best staking rule found on the dogs.** At GRV's SP the 1.3x line on $2-$15 dogs makes
+55.3% and +47.6% flat (A/E 1.52 and 1.46) on about 700 bets a half, and +56% to +59% on turnover with Kelly x75,
with worst drawdowns of 58 and 43 units. Test 12's fixed rule made +36% / +21% on the same kind of split. The wider
ratios make more units on more bets at a lower rate. At BSP there is nothing to bet, because Betfair's price already
holds everything our model knows. Both caveats from the gallops hold: these bets are struck at the SP, a 119% book that
overprices longshots, and not at the TAB open; and the gallops found a back-filled open much softer than a live one
(+41.9% against -11.6%). This is the rule the TAB opens will be scored on the day they exist.

## Test 22: held out last start by a quicker leader, fastest early today (5 Nov 2026, gh topaz run 41928002206, `topaz_round10.py`)

The founder's idea, on Sandown R1: "if it didn't lead or get held out because there was a faster leader in that race,
but this race now he's the fastest". Eight new inputs, all built from the dog's previous start only:

- whether it led at the first point
- its split rank in that race
- its gap to the leader's split
- its pre-race speed rank there and here
- whether its speed rank has gone up
- a flag for "held out": it did not lead, a quicker beginner did, and today it is the fastest early dog in the field

The flag is on for 4.4% of runners (32,715). The previous-start inputs are filled on 92%.

The setup was the same standard split as Test 21:
- trained before 3 June 2024
- scored on the 22,841 races after it with BSP on every runner
- BSP's log loss on those races is 1.4839

G0 is round 8's F2 again; G1 adds the eight inputs.

| row | inputs | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| G0 F2 (D1 + preview + tips) | 186 | 4,205 | 1.5985 | 1.5893 | +0.1054 | +0.0979 | +0.1121 |
| G1 + held out last start | 194 | 3,744 | 1.6000 | 1.5891 | +0.1052 | +0.0970 | +0.1126 |

The new inputs take 0.5% of the model's splits. The largest is speed_rank_up relative to the race, at 0.2%. The
held-out flag itself takes 0.0%.

Are the held-out dogs under-priced? This compares actual wins against expected wins on the scored races with BSP:

| dogs | runners | wins | win % | G0 expected | A/E vs G0 | A/E vs G1 | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|---|---|---|
| held out last start, fastest early today | 7,378 | 1,510 | 20.5% | 1,519 | 0.994 | 0.990 | 0.987 | 1.031 |
| ... and drawn box 1-2 | 2,025 | 454 | 22.4% | 480 | 0.945 | 0.940 | 0.964 | 1.002 |
| fastest early today, led last start | 6,839 | 1,535 | 22.4% | 1,619 | 0.948 | 0.954 | 0.980 | 1.021 |
| fastest early today, did not lead last start | 15,237 | 2,993 | 19.6% | 3,021 | 0.991 | 0.989 | 0.978 | 1.025 |
| all other runners | 137,895 | 18,156 | 13.2% | 18,039 | 1.007 | 1.006 | 1.006 | 0.994 |

**No gain.** The gap to BSP moves by 0.0002 (+0.1054 to +0.1052), which is noise; the first half got slightly worse
and the second slightly better.

The held-out dogs are not a hidden edge. They win 20.5%, against 20.6% expected by our model and 20.7% by BSP. The ones
drawn inside win less than both expect (A/E 0.945 and 0.964).

The model and Betfair already treat a dog that was beaten to the lead as a dog that may be beaten to it again. Only
GRV's SP under-rates the fastest early dogs, by 2-3%, and that is the overround on the favourites rather than a fact
about speed.

The one group the model over-prices is the fastest early dog that led last start (A/E 0.948). This is the same
over-pricing of early speed that Test 21 found. It suggests the model leans on the last lead a little too hard. It does
not suggest an input that is missing.

These inputs stay out of the model.

## Test 23: reliable beginners and box preference (5 Nov 2026, gh topaz run 41929274182, `topaz_round11.py`)

The founder: "What about reliable beginners versus not? Because they won't do the same every time as they miss it
sometimes ... and then what about like speed from certain boxes etc? Some dogs like being inside versus outside and vice
versa". Eight new inputs, every one from runs on earlier days only. Box groups: inside = boxes 1-3, middle = 4-5,
outside = 6-8.

Reliable beginners:

| input | what it measures | filled |
|---|---|---|
| split_sd10 | spread of its first-split rating over its last 10 runs (high = erratic) | 82% |
| split_worst5 | its worst first-split rating in its last 5 | 87% |
| missed_rate10 | share of its last 10 where it was 3+ places worse at the first point than its early-speed rank | 85% |
| early_sd10 | spread of its position at the first point over its last 10 | 82% |

Box preference:

| input | what it measures | filled |
|---|---|---|
| box_pref_time | its time rating from today's kind of box minus its overall rating, shrunk to 0 by 3 runs | 92% |
| box_pref_split | the same for its first-split rating | 92% |
| box_runs_here | how many runs it has had from today's kind of box | 99% |
| inside_vs_out | its shrunk inside rating minus its shrunk outside rating, signed by today's draw | 92% |

The setup was the same standard split as Tests 21 and 22:
- trained before 3 June 2024
- scored on the 22,841 races after it with BSP on every runner
- BSP's log loss on those races is 1.4839

H0 is round 8's F2 again.

| row | inputs | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| H0 F2 (D1 + preview + tips) | 186 | 4,205 | 1.5985 | 1.5893 | +0.1054 | +0.0979 | +0.1121 |
| H1 + reliable beginners | 192 | 5,173 | 1.5979 | 1.5883 | **+0.1044** | +0.0964 | +0.1116 |
| H2 + box preference | 192 | 2,848 | 1.6004 | 1.5889 | +0.1050 | +0.0971 | +0.1121 |
| H3 + both | 198 | 1,824 | 1.5991 | 1.5902 | +0.1063 | +0.0977 | +0.1140 |

Share of the model's splits taken by the new inputs:

| row | new inputs' share | largest |
|---|---|---|
| H1 | 1.0% | split_sd10, split_worst5, early_sd10, missed_rate10 relative to the race: 0.2% each |
| H2 | 0.7% | box_runs_here 0.2% |
| H3 | 1.2% | box_runs_here 0.2% |

Actual wins against expected wins, on the scored races with BSP:

| dogs | runners | wins | win % | H0 expected | A/E vs H0 | A/E vs H3 | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|---|---|---|
| fastest early, reliable beginner (steadiest quarter on split_sd10) | 4,579 | 874 | 19.1% | 931 | 0.939 | 0.935 | 0.944 | 0.984 |
| fastest early, erratic beginner (most erratic quarter) | 5,451 | 1,107 | 20.3% | 1,099 | 1.007 | 1.000 | 0.993 | 1.035 |
| missed the start in 30%+ of its last 10 | 24,868 | 3,407 | 13.7% | 3,370 | 1.011 | 1.017 | 1.017 | 1.008 |
| drawn in the kind of box it races best from (top quarter of box_pref_time) | 40,183 | 6,005 | 14.9% | 5,795 | 1.036 | 1.010 | 0.994 | 1.008 |
| drawn in the kind of box it races worst from (bottom quarter) | 40,183 | 5,394 | 13.4% | 5,481 | 0.984 | 0.997 | 1.011 | 0.996 |
| drawn on the side it races best from (top tenth of inside_vs_out) | 15,449 | 2,567 | 16.6% | 2,369 | 1.084 | 1.036 | 1.006 | 1.040 |
| drawn on the side it races worst from (bottom tenth) | 15,449 | 2,178 | 14.1% | 2,192 | 0.994 | 1.009 | 1.016 | 1.006 |

The test of whether an A/E is real is how far it sits from 1.000 in standard errors. One standard error is about
1/sqrt(wins): 0.034 on 874 wins, 0.020 on 2,567, 0.013 on 6,005.

**Reliable beginners: a 0.001 gain, at the edge of the noise.** H1 moves the gap from +0.1054 to +0.1044, and both
halves improve (by 0.0015 and 0.0005). The size matches the run-to-run noise of this split: D1 scored +0.1085, +0.1087
and +0.1072 on three fits.

The founder's guess on direction was half right. The steadiest fast beginners win LESS than expected:
- 19.1% from 4,579 runs
- A/E 0.939 against our model and 0.944 against BSP, about 1.7 standard errors below 1

So both the model and Betfair over-price them a little. The erratic fast beginners are priced right (1.007 and 0.993).
The over-pricing of early speed in Tests 21 and 22 sits in the steady dogs, not the erratic ones. One reading: the
market and the model both bank on a reliable dog leading, and when it does not, it has nothing else. At 1.7 standard
errors this is a lead, not a finding. It is worth watching in the walk-forward as a lay angle at BSP, not betting on.

**Box preference: our model was missing it, and Betfair was not.** A dog drawn on the side it races best from wins
16.6%:
- **A/E 1.084 against H0**, which is 4 standard errors and real
- 1.006 against BSP, so Betfair prices it right
- 1.040 against GRV's SP

Adding the inputs (H3) takes the model to 1.036, and the box-preference top quarter from 1.036 to 1.010. But it does not
move the log loss (H2 +0.1050). Those dogs are a tenth of the field, and the correction is a few per cent of their
chance, so the gain is under a thousandth.

H3 (both) is worse than either alone, +0.1063, with early stopping choosing only 1,824 rounds. That is the noise of
this split showing itself, not a reason to believe the two cancel.

**What goes forward.** The reliable-beginner inputs (H1) join the final walk-forward as a candidate. The walk-forward's
30 months judge a 0.001 better than one split can. The box-preference inputs stay out: they fix a pricing error Betfair
does not make and add nothing measurable.

The gap to BSP is still about 0.104, which is where Tests 19 to 22 left it. Form inputs built from the dog's own
history have stopped moving it. What remains is mostly:
- the lead, which needs tracking data (Isolynx, still 401)
- the market's own money, which needs the TAB opens

## Test 24: the old greyhound tales against Betfair, and where we are closest to BSP (5 Nov 2026, gh topaz run 41937604493, `topaz_round12.py`)

The founder: "Keep testing things like I said, the ole greyhound tales on how to back them and how we can get the model
closer, look for data things". Thirty tales a punter can apply before the race, each with:
- A/E (actual wins against expected) at BSP and at GRV's SP, both renormalised to a 100% book
- flat 1-unit ROI at BSP after 8% commission on winnings, and at GRV's SP as paid

The tales are scored on every race since 2020 where Betfair priced every runner: 65,285 races, in halves split at
9 May 2023. The favourite tales use GRV's SP favourite.

### Part 1: the tales, no model

| tale | runners | win % | A/E at BSP (1st / 2nd) | flat ROI at BSP, 8% comm (1st / 2nd) | A/E at GRV's SP (1st / 2nd) | flat ROI at GRV's SP (1st / 2nd) |
|---|---|---|---|---|---|---|
| box 1 | 62,326 | 18.4% | 1.006 / 1.003 | -6.8% / -9.5% | 0.992 / 1.021 | -22.6% / -19.8% |
| box 2 | 61,869 | 16.0% | 1.006 / 1.006 | -5.9% / -6.1% | 1.022 / 1.024 | -18.9% / -17.4% |
| box 8 | 61,397 | 14.5% | 0.971 / 0.982 | -10.8% / -8.9% | 0.968 / 0.996 | -25.7% / -22.6% |
| SP favourite | 66,868 | 40.6% | 0.996 / 0.998 | -5.2% / -5.9% | 1.012 / 1.035 | -14.9% / -13.6% |
| SP favourite in box 1 | 13,839 | 42.8% | 1.011 / 1.001 | -2.9% / -6.1% | 1.016 / 1.042 | -14.6% / -12.9% |
| SP favourite in box 7-8 | 16,857 | 40.3% | 1.002 / 0.998 | -4.7% / -6.3% | 1.017 / 1.039 | -14.5% / -13.4% |
| SP favourite, 6 or fewer runners | 19,117 | 45.0% | 0.980 / 0.977 | -7.1% / -7.6% | 1.000 / 1.015 | -16.7% / -14.4% |
| won last start | 62,978 | 19.7% | 0.987 / 1.012 | -11.7% / -8.1% | 0.998 / 1.026 | -22.8% / -20.0% |
| won its last two | 12,072 | 25.2% | 0.972 / 1.024 | -11.2% / -7.3% | 0.997 / 1.059 | -21.4% / -18.6% |
| beaten favourite last start | 37,700 | 22.0% | 0.991 / 0.985 | -10.0% / -6.9% | 1.018 / 1.030 | -17.9% / -15.2% |
| first up after 28+ days | 31,603 | 14.0% | 0.992 / 0.997 | -8.9% / -11.6% | 0.982 / 0.989 | -25.0% / -26.6% |
| second up after a 28+ day spell | 25,413 | 15.1% | 0.990 / 0.986 | -7.9% / -0.2% | 1.000 / 0.990 | -24.0% / -21.6% |
| **backing up within 4 days** | **77,416** | **13.7%** | **1.025 / 1.028** | **-6.6% / -5.9%** | **1.020 / 1.026** | **-22.2% / -20.6%** |
| dropping in grade | 69,264 | 15.4% | 1.015 / 0.994 | -5.9% / -9.1% | 1.023 / 1.014 | -19.8% / -21.0% |
| rising in grade | 92,872 | 14.2% | 0.986 / 1.016 | -12.6% / -6.0% | 0.981 / 1.003 | -26.5% / -24.3% |
| up 50m+ in trip | 76,499 | 13.2% | 1.009 / 1.005 | -10.9% / -9.2% | 0.997 / 0.993 | -25.7% / -25.0% |
| down 50m+ in trip | 63,989 | 14.8% | 1.015 / 1.001 | -4.6% / -9.0% | 1.021 / 1.017 | -20.3% / -22.7% |
| debut | 12,728 | 15.1% | 0.961 / 0.981 | -14.9% / -11.2% | 0.959 / 0.965 | -26.1% / -24.7% |
| first time at the track (not debut) | 85,410 | 16.7% | 1.014 / 1.009 | -4.9% / -5.5% | 1.023 / 1.030 | -19.1% / -19.2% |
| vacant box beside it | 108,507 | 15.9% | 1.000 / 1.001 | -8.4% / -9.2% | 1.003 / 0.998 | -22.0% / -22.6% |
| box 1, box 2 vacant | 3,253 | 20.8% | 0.995 / 0.991 | +2.7% / -14.2% | 0.965 / 0.975 | -19.8% / -24.8% |
| weight up 1kg+ since last start | 3,407 | 12.5% | 1.015 / 0.936 | +0.7% / +3.4% | 1.001 / 0.931 | -24.7% / -25.5% |
| weight down 1kg+ since last start | 2,684 | 11.3% | 0.948 / 0.962 | -5.1% / -9.8% | 0.931 / 0.920 | -22.5% / -25.9% |
| trainer has 2+ in the race | 50,378 | 12.9% | 1.009 / 0.995 | -11.3% / -11.6% | 1.004 / 0.974 | -23.6% / -24.3% |
| under 2 years old | 72,964 | 19.2% | 1.009 / 1.012 | -5.5% / -5.5% | 1.029 / 1.052 | -17.0% / -15.2% |
| over 4 years old | 36,227 | 8.7% | 0.976 / 1.019 | -15.8% / -19.1% | 0.915 / 0.912 | -33.8% / -36.9% |
| hot trainer (top tenth, 28-day strike rate) | 50,408 | 20.9% | 0.995 / 1.010 | -10.8% / -8.3% | 1.016 / 1.048 | -21.1% / -17.9% |
| sex recorded as Dog | 260,066 | 15.3% | 1.000 / 1.000 | -7.6% / -9.4% | 1.007 / 1.010 | -21.0% / -22.5% |
| sex recorded as Bitch | 195,932 | 13.0% | 1.000 / 0.999 | -8.1% / -9.4% | 0.989 / 0.986 | -24.0% / -24.0% |
| maiden race | 69,295 | 14.3% | 1.000 / 0.997 | -3.6% / -6.4% | 0.998 / 0.996 | -21.7% / -23.4% |
| night race (6pm on) | 84,824 | 14.2% | 1.000 / 1.000 | -8.1% / -9.4% | 1.000 / 1.000 | -24.3% / -23.9% |
| day race (before 6pm) | 371,174 | 14.3% | 1.000 / 1.000 | -7.8% / -9.4% | 1.000 / 1.000 | -21.7% / -22.9% |
| GRV's first tip | 63,948 | 34.9% | 0.980 / 0.974 | -8.0% / -9.8% | 1.019 / 1.037 | -14.6% / -14.3% |
| GRV's best bet | 16,201 | 46.5% | 0.996 / 1.001 | -4.6% / -5.2% | 1.053 / 1.092 | -11.0% / -8.4% |

The favourite-longshot question at BSP:

| BSP | runners | win % | A/E at BSP (1st / 2nd) | flat ROI at BSP, 8% comm (1st / 2nd) |
|---|---|---|---|---|
| $1-$2 | 17,459 | 60.7% | 0.995 / 1.000 | -4.5% / -3.8% |
| $2-$3 | 32,814 | 40.1% | 0.988 / 1.012 | -6.0% / -4.2% |
| $3-$5 | 67,382 | 25.7% | 1.004 / 0.985 | -5.7% / -7.8% |
| $5-$8 | 67,154 | 15.9% | 0.999 / 0.993 | -7.0% / -7.7% |
| $8-$13 | 66,334 | 10.0% | 0.996 / 1.033 | -7.9% / -4.8% |
| $13-$21 | 57,551 | 6.4% | 1.050 / 1.016 | -3.0% / -6.6% |
| $21-$51 | 78,352 | 3.3% | 1.009 / 0.985 | -7.8% / -10.5% |
| $51+ | 68,951 | 0.9% | 0.957 / 0.943 | -16.5% / -21.6% |

**No tale beats BSP after commission in both halves.** Betfair's price is within 3% of the truth on all thirty, in both
halves. Only two tales show a positive ROI at BSP, and neither holds up:
- box 1 with box 2 vacant: +2.7% in the first half, then -14.2%
- weight up 1kg+: +0.7% / +3.4% on 3,407 runners, from a few long-priced winners. Its second-half A/E is 0.936.

The steadiest tale is **backing up within 4 days**. BSP under-rates those dogs by 2.5% and 2.8%, the same in both halves,
on 77,416 runners. That is still -6% after the 8% commission. A market bias of 2-3% is smaller than the commission.
The same holds the other way: GRV's first tip is over-bet at BSP (A/E 0.980 / 0.974), but laying it at BSP still loses
after commission.

BSP's favourite-longshot bias is small next to a bookmaker's:
- $1 to $51 dogs are priced within 1-5%, and A/E is never consistently above 1
- $51+ dogs win 4-6% less than BSP says

**GRV's SP is where the tales live**, and it is a bookmaker price with a 19% margin:
- it under-rates GRV's own best bets (A/E 1.053 / 1.092), young dogs (1.029 / 1.052), hot trainers (1.016 / 1.048) and
  favourites (1.012 / 1.035)
- it over-rates dogs over 4 (0.915 / 0.912), debutants and big weight changes

Flat backing at the SP still loses 8-37% on every tale. The 1.3x rule earns at the SP (Test 21) because it bets only
where our price and the SP disagree by 30% or more.

### Part 2: our model (round 8's F2, 4,205 rounds), the 22,841 scored races with BSP from 3 June 2024

Our log loss on these races is 1.5893, against BSP's 1.4839.

| tale | runners | wins | A/E vs our model | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|
| box 1 | 21,856 | 4,006 | 1.003 | 1.009 | 1.029 |
| box 2 | 21,710 | 3,413 | 0.994 | 0.998 | 1.014 |
| box 8 | 21,563 | 3,187 | 1.002 | 0.987 | 1.006 |
| SP favourite | 23,466 | 9,302 | **1.159** | 0.998 | 1.036 |
| SP favourite in box 1 | 4,727 | 2,007 | 1.146 | 1.009 | 1.055 |
| SP favourite in box 7-8 | 5,956 | 2,382 | 1.207 | 1.005 | 1.053 |
| SP favourite, 6 or fewer runners | 6,325 | 2,793 | 1.129 | 0.982 | 1.021 |
| won last start | 21,669 | 4,204 | 0.981 | 1.011 | 1.025 |
| won its last two | 4,046 | 1,006 | 0.995 | 1.035 | 1.069 |
| beaten favourite last start | 13,404 | 2,874 | 1.006 | 0.993 | 1.041 |
| first up after 28+ days | 10,504 | 1,394 | 0.999 | 0.963 | 0.955 |
| second up after a 28+ day spell | 8,516 | 1,211 | 0.971 | 0.971 | 0.971 |
| backing up within 4 days | 25,743 | 3,522 | 1.025 | 1.022 | 1.020 |
| dropping in grade | 23,076 | 3,567 | 1.008 | 0.992 | 1.015 |
| rising in grade | 31,000 | 4,352 | 1.003 | 1.011 | 0.998 |
| up 50m+ in trip | 25,991 | 3,450 | 1.010 | 1.004 | 0.991 |
| down 50m+ in trip | 20,475 | 2,978 | 1.012 | 0.990 | 1.006 |
| **debut** | 3,796 | 562 | **0.929** | 0.969 | 0.955 |
| first time at the track (not debut) | 25,940 | 4,283 | 1.011 | 1.007 | 1.030 |
| vacant box beside it | 36,857 | 5,776 | 0.996 | 0.992 | 0.988 |
| box 1, box 2 vacant | 1,082 | 218 | 0.964 | 0.968 | 0.956 |
| weight up 1kg+ since last start | 1,156 | 127 | 0.934 | 0.881 | 0.879 |
| weight down 1kg+ since last start | 848 | 90 | 0.928 | 0.928 | 0.882 |
| **trainer has 2+ in the race** | 19,255 | 2,457 | **0.966** | 0.997 | 0.975 |
| under 2 years old | 23,025 | 4,498 | 1.034 | 1.018 | 1.064 |
| over 4 years old | 16,044 | 1,417 | 0.977 | 1.037 | 0.919 |
| hot trainer (top tenth, 28-day strike rate) | 15,855 | 3,326 | 1.024 | 1.017 | 1.057 |
| sex recorded as Dog | 90,684 | 13,628 | 1.000 | 0.997 | 1.006 |
| sex recorded as Bitch | 70,047 | 9,213 | 1.000 | 1.005 | 0.991 |
| maiden race | 22,148 | 3,129 | 0.995 | 0.996 | 0.994 |
| night race (6pm on) | 27,542 | 3,834 | 1.000 | 1.000 | 1.000 |
| day race (before 6pm) | 133,189 | 19,007 | 1.000 | 1.000 | 1.000 |
| **GRV's first tip** | 22,668 | 7,609 | **0.964** | 0.970 | 1.035 |
| GRV's best bet | 6,245 | 2,826 | 0.999 | 0.996 | 1.092 |

The gap to BSP by kind of race (winner log loss, ours less BSP's):

| Betfair BSP volume on the race (fifth boundaries 2,467 / 3,468 / 4,603 / 6,300) | races | our log loss | BSP | gap to BSP |
|---|---|---|---|---|
| thinnest fifth | 4,569 | 1.6243 | 1.5144 | +0.1100 |
| second fifth | 4,568 | 1.5961 | 1.4866 | +0.1095 |
| middle fifth | 4,568 | 1.6159 | 1.5027 | +0.1132 |
| fourth fifth | 4,568 | 1.5800 | 1.4800 | +0.1000 |
| deepest fifth | 4,568 | 1.5301 | 1.4357 | +0.0944 |

| track | races | our log loss | BSP | gap to BSP |
|---|---|---|---|---|
| BAL | 2,293 | 1.5945 | 1.4849 | +0.1096 |
| BEN | 2,159 | 1.6025 | 1.4869 | +0.1156 |
| GEL | 2,366 | 1.5693 | 1.4680 | +0.1013 |
| HOR | 1,321 | 1.5037 | 1.3991 | +0.1046 |
| HVL | 1,818 | 1.5819 | 1.4431 | +0.1388 |
| MEA | 844 | 1.6321 | 1.5686 | +0.0635 |
| MEP | 1,216 | 1.5499 | 1.4506 | +0.0993 |
| SAN | 1,041 | 1.5860 | 1.5135 | +0.0725 |
| SAP | 1,101 | 1.4689 | 1.3887 | +0.0802 |
| SHP | 1,962 | 1.6039 | 1.4992 | +0.1046 |
| SLE | 1,755 | 1.6529 | 1.5486 | +0.1043 |
| TRA | 426 | 1.6744 | 1.5625 | +0.1119 |
| WBL | 2,185 | 1.6386 | 1.5150 | +0.1235 |
| WGL | 2,354 | 1.5879 | 1.4889 | +0.0990 |

| race | races | our log loss | BSP | gap to BSP |
|---|---|---|---|---|
| day | 19,007 | 1.5844 | 1.4824 | +0.1020 |
| night (6pm on) | 3,834 | 1.6136 | 1.4910 | +0.1226 |
| maiden | 3,397 | 1.5872 | 1.4668 | +0.1203 |
| not maiden | 19,834 | 1.5896 | 1.4866 | +0.1031 |
| 6 or fewer runners | 6,163 | 1.4125 | 1.3182 | +0.0943 |
| 7 runners | 8,294 | 1.6008 | 1.4918 | +0.1091 |
| 8+ runners | 8,384 | 1.7078 | 1.5978 | +0.1100 |

The 1.3x rule (our price $2-$15, Kelly x75, cap 4, 8% commission) at three Betfair prices, each with its own Benter
blend fitted on the early-stopping months:

| price | blend weights (ours / market) | half | bets | winners | flat ROI |
|---|---|---|---|---|---|
| BSP | -0.04 / 1.03 | 1st / 2nd | 5 / 0 | 1 / 0 | +88.0% / none |
| best back price at the scheduled off | -0.03 / 1.04 | 1st / 2nd | 5 / 1 | 1 / 1 | +260.4% / +515.2% |
| pre-play weighted average price | -0.05 / 1.05 | 1st / 2nd | 0 / 0 | | |
| BSP, thinnest fifth of markets | -0.04 / 1.03 | 1st / 2nd | 5 / 0 | 1 / 0 | +88.0% / none |

### What it says

**Betfair already knows the old tales.** At any Betfair price (BSP, the best back price at the scheduled off, or the
pre-play average) the blend puts no weight on our model, so there is nothing to bet. The six bets above are
noise.

Our gap to BSP is not smaller in thin markets: the thinnest fifth is +0.1100 and the deepest +0.0944. It is smallest at
MEA and SAN (+0.06 to +0.07) and in small fields, and largest at HVL (Healesville's straight, +0.139), at WBL, at night
and in maidens.

*Correction (6 Nov 2026, Test 41): the day and night rows in this test are wrong. The start time was read as UTC, and a
Melbourne time with no zone came out 10 or 11 hours late, so "night (6pm on)" here is mostly late-morning races. The
parse is fixed; the day/night split will be rerun.*

**The tales our model misses are fixes for the model, not bets:**

| what the model gets wrong | A/E vs our model | A/E vs BSP |
|---|---|---|
| over-prices debutants | 0.929 | 0.969 |
| over-prices a trainer's second runner in the race | 0.966 | 0.997 |
| over-prices GRV's first tip | 0.964 | 0.970 |
| under-prices dogs under 2 | 1.034 | 1.018 |
| under-prices dogs backing up within 4 days | 1.025 | 1.022 |

The trainer one is the cleanest. BSP prices it right while our model is 3.4% out, which says Betfair reads which of a
trainer's dogs is the stable's elect and our model does not.

**The SP favourite wins 16% more often than our model says** (A/E 1.159), against BSP's 0.998. That is not a tale but the
size of what the market knows and we do not, concentrated where the money goes: on the dog it makes favourite. Only
market information (the TAB opens, Betfair's early prices) or information the market uses (the lead, Isolynx) can close
it.

The Betfair files carry more columns than we use: the highest, lowest and last price matched before the off, pre-play
volume, the best lay at the scheduled off, and the back and lay market percentages. The highest pre-play price matched
is the nearest thing in free history to an early price, and is the next test of the founder's "TAB opens first" idea on
Betfair's side.

## Test 25: the drift (5 Nov 2026, gh topaz run 41941247168, `topaz_round13.py`)

The founder, on Shepparton R2: "So Hot So Swifty $3.20 to $19 and runs last by 100 lengths ... our model is fkn no
where". A dog whose price blows out before the off is the market saying something no form guide holds. Betfair's free
files give, for every runner, the shortest and longest price matched before the off, so with BSP:
- **drift** = BSP over the shortest price matched before the off (So Hot Swifty: $19 / $3.20 = 5.9x)
- **firm** = the longest price matched over BSP

The drift is measured to the off, so it is known only as the jump approaches. A guard built on it is a rule for bets
struck late, or for a live price checked against its shortest; it is not available at the TAB open.

### Part 1: no model, 65,060 races from 2020 with BSP and a pre-play price on every dog, halves split at 13 May 2023

| BSP over the shortest price matched (drifted) | runners | win % | A/E at BSP (1st / 2nd) | flat ROI at BSP, 8% comm (1st / 2nd) | A/E at GRV's SP (1st / 2nd) |
|---|---|---|---|---|---|
| under 1.1x | 119,862 | 24.0% | 0.992 / 0.989 | -7.5% / -8.5% | 1.074 / 1.102 |
| 1.1-1.3x | 144,643 | 16.1% | 1.008 / 1.013 | -5.8% / -7.0% | 1.017 / 1.020 |
| 1.3-1.6x | 92,718 | 9.7% | 1.005 / 0.999 | -7.7% / -10.0% | 0.925 / 0.878 |
| 1.6-2.2x | 59,024 | 5.4% | 0.999 / 1.011 | -13.2% / -7.2% | 0.805 / 0.715 |
| 2.2-3.5x | 27,569 | 2.5% | 0.949 / 0.996 | -10.0% / -17.6% | 0.590 / 0.504 |
| 3.5x+ | 10,574 | 1.2% | 1.355 / 0.872 | -2.9% / -39.5% | 0.544 / 0.257 |

| the longest price matched over BSP (firmed) | runners | win % | A/E at BSP (1st / 2nd) | flat ROI at BSP, 8% comm (1st / 2nd) | A/E at GRV's SP (1st / 2nd) |
|---|---|---|---|---|---|
| under 1.1x | 121,549 | 14.8% | 1.004 / 1.013 | -6.3% / -7.3% | 0.941 / 0.975 |
| 1.1-1.3x | 162,880 | 16.6% | 1.000 / 1.005 | -5.7% / -8.1% | 1.014 / 1.030 |
| 1.3-1.6x | 102,216 | 13.8% | 0.996 / 0.978 | -9.1% / -10.4% | 1.032 / 1.001 |
| 1.6-2.2x | 48,112 | 10.1% | 0.998 / 0.986 | -9.2% / -14.2% | 1.030 / 0.979 |
| 2.2-3.5x | 15,333 | 6.0% | 1.018 / 0.978 | -19.3% / -14.7% | 1.008 / 0.873 |
| 3.5x+ | 4,301 | 3.1% | 0.988 / 0.803 | -39.2% / -30.7% | 0.918 / 0.608 |

### Part 2: our model (F2, 2,626 rounds), the 22,769 scored races with BSP from 5 June 2024

One more day of results was in the cache than for Test 24, so the split and the fit moved slightly.

| drift | runners | wins | A/E vs our model | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|
| under 1.1x | 42,834 | 9,986 | **1.179** | 0.986 | 1.106 |
| 1.1-1.3x | 52,447 | 8,463 | 1.024 | 1.016 | 1.026 |
| 1.3-1.6x | 32,208 | 3,075 | 0.810 | 1.010 | 0.884 |
| 1.6-2.2x | 19,527 | 986 | 0.613 | 1.001 | 0.697 |
| 2.2-3.5x | 9,176 | 207 | **0.426** | 0.955 | 0.469 |
| 3.5x+ | 3,913 | 33 | **0.264** | 0.848 | 0.242 |

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4; blend ours 0.49 / SP 0.70), split by the dog's drift on
Betfair:

| drift | half | bets | winners | A/E | flat ROI | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|
| under 1.1x | 1st | 221 | 75 | 1.776 | +95.7% | +81.5% | +439 |
| under 1.1x | 2nd | 150 | 57 | 2.134 | +168.8% | +156.3% | +505 |
| 1.1-1.3x | 1st | 222 | 54 | 1.480 | +43.7% | +53.1% | +237 |
| 1.1-1.3x | 2nd | 181 | 47 | 1.660 | +54.1% | +68.5% | +225 |
| 1.3-1.6x | 1st | 114 | 12 | 0.742 | -17.0% | -21.1% | -39 |
| 1.3-1.6x | 2nd | 153 | 19 | 0.883 | -13.9% | -6.5% | -15 |
| 1.6-2.2x | 1st | 57 | 5 | 0.795 | -21.2% | -33.3% | -21 |
| 1.6-2.2x | 2nd | 104 | 7 | 0.613 | -27.2% | -22.1% | -29 |
| 2.2-3.5x | 1st | 18 | 2 | 1.098 | +23.3% | +26.6% | +7 |
| 2.2-3.5x | 2nd | 40 | 3 | 0.748 | -26.8% | -40.6% | -20 |
| 3.5x+ | 2nd | 6 | 1 | 1.830 | +70.0% | +70.1% | +4 |
| no Betfair pre-play price | 1st | 6 | 1 | 1.355 | +66.7% | +186.1% | +26 |
| no Betfair pre-play price | 2nd | 11 | 1 | 0.661 | -9.1% | -57.7% | -11 |
| all bets | 1st | 638 | 149 | 1.437 | +44.7% | +50.9% | +649 |
| all bets | 2nd | 645 | 135 | 1.436 | +45.6% | +60.3% | +659 |

| guard: no bet when drift is at least | half | bets | winners | A/E | flat ROI | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|
| **1.3x** | **1st** | **449** | **130** | **1.636** | **+69.6%** | **+70.3%** | **+702** |
| **1.3x** | **2nd** | **342** | **105** | **1.857** | **+102.4%** | **+107.1%** | **+719** |
| 1.6x | 1st | 563 | 142 | 1.485 | +52.1% | +55.9% | +663 |
| 1.6x | 2nd | 495 | 124 | 1.589 | +66.4% | +77.7% | +704 |
| 2.2x | 1st | 620 | 147 | 1.443 | +45.3% | +51.4% | +642 |
| 2.2x | 2nd | 599 | 131 | 1.464 | +50.2% | +65.1% | +675 |
| 3.5x | 1st | 638 | 149 | 1.437 | +44.7% | +50.9% | +649 |
| 3.5x | 2nd | 639 | 134 | 1.433 | +45.4% | +60.3% | +655 |
| no guard | 1st | 638 | 149 | 1.437 | +44.7% | +50.9% | +649 |
| no guard | 2nd | 645 | 135 | 1.436 | +45.6% | +60.3% | +659 |

### What it says

**The drift is the biggest thing our model cannot see.** A dog that drifts to 2.2-3.5x its shortest price wins 43% of
what our model expects (A/E 0.426), and 3.5x+ drifters win 26%. Dogs that never drift win 18% more than we expect
(1.179). This is the SP-favourite gap of Test 24 (1.159) seen from the other side. The market's late money is most of
the 0.10 between us and BSP.

**BSP prices the drift:**
- A/E is 0.95-1.01 in every band with real numbers
- 3.5x+ in the first half is 1.355, on about 60 wins

**GRV's SP does not price the drift.** GRV's SP is a bookmaker price that lags the money:
- dogs that drift 2.2-3.5x on Betfair win half what GRV's SP says (0.590 / 0.504)
- 3.5x+ drifters win a quarter to a half of it (0.544 / 0.257)
- dogs that never drift win 7-10% more than it says (1.074 / 1.102)

**The 1.3x rule's profit is all in dogs that did not drift.** Every drift band under 1.3x makes +44% to +169% in both
halves. Every band from 1.3x to 2.2x loses in both halves (-14% to -27%). The rule was backing drifters: GRV's SP
leaves them looking long against our price, and they are long for a reason.

A guard of **no bet once the dog has drifted 1.3x from its shortest price**:
- cuts the bets from about 640 to 450 and 340 a half
- lifts flat ROI from +45% / +46% to **+70% / +102%**, and Kelly ROI from +51% / +60% to +70% / +107%
- makes more units in both halves (+702 and +719, against +649 and +659)

It is the best rule found on the dogs. It is chosen after seeing these numbers, so it needs the walk-forward before
anything is staked on it.

Two cautions:
- The drift here runs to the off, which flatters it. A live guard sees the drift up to the moment of the bet, a minute
  or two before the jump.
- These are still GRV's SP prices, and a live bet takes TAB's or Betfair's price.

The practical rule for the founder's TAB idea follows: take the open per the 1.3x rule, then **do not add to, or
re-take, a dog that drifts 30% from its shortest price before the jump**. The opens history will say what a bet at the
open does on dogs that later drift.

## Test 26: the lead model (5 Nov 2026, gh topaz run 41957830188, `topaz_round14.py`)

The founder, on Lemonade Lass: "Was it always going to lead". Test 21 found the dog that leads at the first point wins
52.7%, while the fastest early dog on our past splits leads only 30.3%.

The lead model:
- uses the same LightGBM race softmax and the same pre-race inputs as the win model
- uses the label "led at the first point", from GRV's in-running, on races with exactly one leader (93% of races)
- was fitted on 73,338 races to 5 Dec 2023, early-stopped to 5 June 2024 (300 rounds), and scored after

On the scored quarter's 22,443 one-leader races its log loss is **1.5404**, against 1.9362 for an equal chance each.

| rule | its pick leads | its pick wins |
|---|---|---|
| **the lead model's top pick** | **39.8%** of 22,443 races | **28.3%** |
| fastest early on past splits | 31.2% of 22,436 races | 20.5% |
| led most often (last 10) | 32.3% of 18,155 races | 20.8% |

It is calibrated (actual leads against its expected, by its own chance):

| lead chance | runners | led | lead model expected | won | win % |
|---|---|---|---|---|---|
| 0%-10% | 80,749 | 3,624 | 3,663 | 6,569 | 8.1% |
| 10%-20% | 36,982 | 5,646 | 5,317 | 5,907 | 16.0% |
| 20%-35% | 24,766 | 6,453 | 6,544 | 5,335 | 21.5% |
| 35%-50% | 9,913 | 4,037 | 4,102 | 2,922 | 29.5% |
| 50%-70% | 4,179 | 2,284 | 2,404 | 1,438 | 34.4% |
| 70%-100% | 546 | 399 | 412 | 272 | 49.8% |

Then the win model with the lead chance as an input. The training rows get it out of fold, from lead models fitted on
the other two date blocks (409, 296 and 186 rounds); the early-stopping and scored rows get it from the full fit. That
is the same standard split, the 22,769 scored races with BSP, where BSP's log loss is 1.4838.

| row | inputs | rounds | early-stopping log loss | scored log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| G0 F2 (D1 + preview + tips) | 186 | 2,626 | 1.5996 | 1.5901 | +0.1063 | +0.0992 | +0.1127 |
| **G1 + the lead chance** | 189 | 4,716 | 1.5978 | 1.5882 | **+0.1044** | **+0.0969** | **+0.1110** |
| G2 G1 + the trainer's runners | 192 | 3,707 | 1.5986 | 1.5889 | +0.1051 | +0.0980 | +0.1115 |

The new inputs' share of the model's splits:
- G1: 6.6% (p_lead relative to the race 4.9%, p_lead 1.3%, lead_rank 0.4%)
- G2: 6.9% (p_lead 3.0%, p_lead relative 3.0%, lead_rank 0.9%; trainer_runners, trainer_rank and stable_elect 0.0% each)

| dogs (scored quarter, races with BSP) | runners | wins | win % | A/E vs G0 | A/E vs G1 | A/E vs G2 | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|---|---|---|
| lead chance 50%+ | 4,727 | 1,715 | 36.3% | 0.988 | 0.987 | 0.987 | 0.979 | 1.073 |
| lead chance 35-50% | 10,029 | 2,951 | 29.4% | 1.036 | 1.032 | 1.031 | 1.017 | 1.101 |
| lead chance 20-35% | 25,090 | 5,400 | 21.5% | 0.998 | 0.996 | 0.996 | 0.979 | 1.035 |
| lead chance under 20% | 120,385 | 12,703 | 10.6% | 0.995 | 0.996 | 0.996 | 1.008 | 0.957 |
| lead model's top pick, box 1 | 5,352 | 1,618 | 30.2% | 1.002 | 1.002 | 1.003 | 0.998 | 1.068 |
| lead model's top pick, boxes 2-8 | 17,381 | 4,812 | 27.7% | 1.023 | 1.020 | 1.019 | 1.001 | 1.085 |
| trainer's second runner or lower | 9,695 | 957 | 9.9% | 0.955 | 0.958 | 0.972 | 0.996 | 0.940 |
| the stable's elect | 8,799 | 1,412 | 16.0% | 0.979 | 0.982 | 0.992 | 1.001 | 1.009 |

**The lead model picks the leader 39.8% of the time**, against 31.2% for the fastest early dog: right 28% more often,
in 8.6 more races in every hundred. Its top pick wins 28.3% against 20.5%. Its chances are honest: a dog it gives
50-70% leads 55%, one it gives 70%+ leads 73%.

**Feeding it in moves the win model 0.0019 closer to BSP** (+0.1063 to +0.1044), and **both halves improve**
(by 0.0023 and 0.0017). This is the largest single gain since the ratings upgrades of Test 16; the last five ideas were
worth 0.001 or less. The model leans on it, with 6.6% of its splits, the most any new input has taken since GRV's tips.
Run-to-run noise on this split is about 0.0015, so the walk-forward decides.

The trainer's runners add nothing (0.0% of splits; G2 is +0.1051, worse than G1). They do narrow the second runner's
over-pricing from A/E 0.955 to 0.972.

The market already prices the likely leader:
- BSP's A/E is 0.979-1.017 in every lead band
- our models' A/E is 0.987-1.036 in every lead band
- GRV's SP under-rates the likely leaders by 7-10% (1.073 and 1.101), which is part of why the 1.3x rule earns
  against it

**What goes forward:** the lead chance (G1) joins the reliable-beginner inputs (Test 23) for the final walk-forward. If
it holds there, the weekly train fits a lead model beside the win model, and the card prints each dog's chance of
leading.

## Test 27: the final walk-forward, everything that cleared (5 Nov 2026, gh topaz run 41967576028, `topaz_walk.py`)

The founder: "Run the final walk-forward with everything that cleared". The run, against Test 20's set-up:
- carried over: the preview, the ratings upgrades, GRV's tips and 4,000 rounds, refitted every second month on every
  race before that month
- added, three things at once: GRV's own rating (cleared by the 4 Nov compare; worth 0.009 on Test 16's one split, and
  in no walk-forward before this one), the reliable-beginner inputs (Test 23) and the lead chance (Test 26)
- the lead chance is forward-chained: 27 lead fits of 300 rounds, each half-year priced by a lead model that saw only
  earlier races
- the drift guard (Test 25) on the bets, with the drift filled on 100% of BSP runners
- 161 inputs plus 33 within-race relatives
- 18 refits, 221 minutes in all

| month | races | model | ensemble | GRV SP | BSP (races matched) | model gap to SP | gap to BSP |
|---|---|---|---|---|---|---|---|
| 2023-12 | 834 | 1.6251 | 1.6171 | 1.5940 | 1.5184 (754) | +0.0312 | +0.0858 |
| 2024-01 | 835 | 1.6253 | 1.6109 | 1.6075 | 1.4931 (723) | +0.0177 | +0.1077 |
| 2024-02 | 715 | 1.6394 | 1.6353 | 1.5765 | 1.5269 (664) | +0.0629 | +0.1042 |
| 2024-03 | 810 | 1.6235 | 1.6066 | 1.6308 | 1.4925 (683) | -0.0073 | +0.0939 |
| 2024-04 | 809 | 1.6168 | 1.5974 | 1.6111 | 1.4883 (705) | +0.0057 | +0.0898 |
| 2024-05 | 882 | 1.6230 | 1.6080 | 1.6492 | 1.5002 (718) | -0.0263 | +0.0742 |
| 2024-06 | 822 | 1.6664 | 1.6322 | 1.6596 | 1.5126 (640) | +0.0068 | +0.0886 |
| 2024-07 | 881 | 1.6565 | 1.6363 | 1.6876 | 1.5288 (723) | -0.0311 | +0.0771 |
| 2024-08 | 900 | 1.6465 | 1.6120 | 1.6499 | 1.4912 (705) | -0.0034 | +0.0863 |
| 2024-09 | 817 | 1.6448 | 1.6210 | 1.6379 | 1.4997 (697) | +0.0069 | +0.1063 |
| 2024-10 | 950 | 1.6176 | 1.6031 | 1.6172 | 1.4742 (835) | +0.0003 | +0.0999 |
| 2024-11 | 876 | 1.6150 | 1.5971 | 1.6091 | 1.5103 (744) | +0.0059 | +0.0668 |
| 2024-12 | 785 | 1.6669 | 1.6408 | 1.6790 | 1.5480 (616) | -0.0121 | +0.0642 |
| 2025-01 | 928 | 1.6160 | 1.6104 | 1.6159 | 1.4845 (831) | +0.0001 | +0.0928 |
| 2025-02 | 791 | 1.6289 | 1.6167 | 1.5999 | 1.5258 (749) | +0.0289 | +0.0873 |
| 2025-03 | 907 | 1.6267 | 1.6189 | 1.5737 | 1.4971 (842) | +0.0530 | +0.1049 |
| 2025-04 | 872 | 1.6063 | 1.5973 | 1.6231 | 1.4916 (774) | -0.0169 | +0.0794 |
| 2025-05 | 942 | 1.6623 | 1.6480 | 1.6700 | 1.5526 (787) | -0.0077 | +0.0616 |
| 2025-06 | 862 | 1.5797 | 1.5519 | 1.6204 | 1.4665 (747) | -0.0407 | +0.0664 |
| 2025-07 | 922 | 1.6179 | 1.6126 | 1.6292 | 1.5074 (815) | -0.0113 | +0.0770 |
| 2025-08 | 818 | 1.5297 | 1.5103 | 1.5227 | 1.4028 (723) | +0.0069 | +0.0871 |
| 2025-09 | 834 | 1.5931 | 1.5804 | 1.5933 | 1.4865 (721) | -0.0002 | +0.0719 |
| 2025-10 | 960 | 1.6156 | 1.6010 | 1.6347 | 1.4952 (821) | -0.0191 | +0.0852 |
| 2025-11 | 753 | 1.5926 | 1.5722 | 1.5705 | 1.4634 (666) | +0.0222 | +0.0976 |
| 2025-12 | 913 | 1.5789 | 1.5556 | 1.6146 | 1.4557 (786) | -0.0357 | +0.0788 |
| 2026-01 | 913 | 1.6209 | 1.6044 | 1.6056 | 1.4824 (824) | +0.0154 | +0.1088 |
| 2026-02 | 879 | 1.5956 | 1.5886 | 1.5675 | 1.4830 (828) | +0.0280 | +0.0893 |
| 2026-03 | 990 | 1.5736 | 1.5748 | 1.5360 | 1.4493 (963) | +0.0376 | +0.1150 |
| 2026-04 | 871 | 1.5469 | 1.5466 | 1.5089 | 1.4717 (860) | +0.0381 | +0.0752 |
| 2026-05 | 908 | 1.6377 | 1.6261 | 1.6255 | 1.5155 (821) | +0.0122 | +0.0920 |
| 2026-06 | 897 | 1.6204 | 1.6117 | 1.6411 | 1.4978 (814) | -0.0207 | +0.0955 |
| 2026-07 | 957 | 1.5930 | 1.5892 | 1.5671 | 1.4622 (886) | +0.0259 | +0.1125 |
| 2026-08 | 866 | 1.5717 | 1.5731 | 1.5156 | 1.4872 (856) | +0.0561 | +0.0821 |
| 2026-09 | 901 | 1.5289 | 1.5394 | 1.4641 | 1.4283 (900) | +0.0648 | +0.1001 |
| 2026-10 | 892 | 1.5070 | 1.5079 | 1.4322 | 1.4030 (892) | +0.0748 | +0.1040 |
| 2026-11 | 113 | 1.6212 | 1.6397 | 1.5436 | nan (0) | +0.0776 | +nan |

The scored quarter as a whole (25,720 races):
- model 1.6053, ensemble 1.5927, GRV's SP 1.5952
- on the 22,866 BSP-matched races, model 1.5725 against BSP's 1.4838

| walk-forward | gap to BSP |
|---|---|
| Test 14 (frozen inputs, fresh model monthly) | +0.1171 |
| Test 18 (+ preview, ratings upgrades) | +0.0987 |
| Test 20 (+ tips, 4,000 rounds) | +0.0959 |
| **Test 27 (+ GRV's rating, reliable beginners, the lead chance)** | **+0.0888** |

**Closer to BSP than Test 20 in 33 of the same 35 months.** The two exceptions are 2025-02 (+0.0873 against +0.0849)
and 2026-05 (+0.0920 against +0.0905). The 0.0071 gain is the largest of any walk-forward step since the preview and
ratings upgrades.

It belongs to three inputs added together, and this run cannot split it between them. On one split, GRV's rating was
worth 0.009 (Test 16), the lead chance 0.0019 (Test 26) and the reliable beginners 0.001 (Test 23), so GRV's rating
is probably most of it. A walk-forward with GRV's rating alone (`WALK_GRV_RATING=yes` and nothing else new) says how
much the other two add. The ensemble with the winners twin beats GRV's SP over the quarter (1.5927 against 1.5952).

### Bets at GRV's SP, no commission

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, all, $8-$13, 10% (341, +56%) | 56 | 6 | 1.033 | -8.0% | -4 |
| 2024-07 | blend, one a race, $8-$13, 10% (371, +51%) | 61 | 11 | 1.712 | +81.8% | +45 |
| 2024-08 | blend, one a race, $13-$21, 5% (355, +77%) | 72 | 7 | 1.558 | +44.3% | +77 |
| 2024-09 | blend, one a race, $13-$21, 10% (327, +87%) | 61 | 6 | 1.535 | +44.8% | +105 |
| 2024-10 | blend, one a race, $13-$21, 10% (336, +85%) | 65 | 1 | 0.248 | -76.9% | +55 |
| 2024-11 | blend, one a race, $13-$21, 10% (353, +61%) | 64 | 4 | 0.981 | -7.3% | +50 |
| 2024-12 | blend, one a race, $13-$21, 10% (305, +50%) | 35 | 0 | 0.000 | -100.0% | +15 |
| 2025-01 | blend, all, $8-$13, 20% (327, +51%) | 72 | 11 | 1.459 | +38.2% | +42 |
| 2025-02 | ensemble, one a race, $8-$13, 50% (798, +48%) | 118 | 17 | 1.452 | +43.6% | +94 |
| 2025-03 | blend, all, $1.5-$21, 30% (486, +63%) | 64 | 13 | 1.152 | +33.0% | +115 |
| 2025-04 | blend, all, $1.5-$21, 30% (331, +69%) | 66 | 24 | 2.077 | +112.0% | +189 |
| 2025-05 | blend, all, $1.5-$21, 30% (374, +91%) | 58 | 15 | 1.512 | +95.7% | +244 |
| 2025-06 | blend, all, $1.5-$21, 30% (421, +82%) | 85 | 27 | 1.959 | +101.4% | +331 |
| 2025-07 | blend, all, $1.5-$21, 30% (534, +81%) | 77 | 24 | 1.826 | +65.6% | +381 |
| 2025-08 | blend, all, $8-$13, 20% (315, +99%) | 40 | 10 | 2.431 | +146.5% | +440 |
| 2025-09 | blend, all, $8-$13, 20% (306, +104%) | 40 | 5 | 1.229 | +12.5% | +445 |
| 2025-10 | blend, one a race, $8-$13, 20% (366, +91%) | 66 | 10 | 1.465 | +43.8% | +474 |
| 2025-11 | blend, one a race, $8-$13, 20% (367, +85%) | 43 | 10 | 2.300 | +126.7% | +528 |
| 2025-12 | blend, one a race, $8-$13, 20% (301, +95%) | 71 | 14 | 1.899 | +86.6% | +590 |
| 2026-01 | blend, one a race, $8-$13, 20% (314, +96%) | 67 | 8 | 1.170 | +16.9% | +601 |
| 2026-02 | blend, one a race, $1.5-$21, 30% (522, +80%) | 95 | 26 | 1.795 | +95.4% | +691 |
| 2026-03 | blend, one a race, $1.5-$21, 30% (493, +86%) | 98 | 26 | 1.489 | +40.4% | +731 |
| 2026-04 | blend, one a race, $1.5-$21, 30% (381, +89%) | 57 | 7 | 0.944 | -1.6% | +730 |
| 2026-05 | blend, one a race, $1.5-$21, 20% (551, +67%) | 104 | 26 | 1.582 | +58.7% | +791 |
| 2026-06 | blend, one a race, $1.5-$21, 20% (652, +60%) | 128 | 41 | 1.649 | +98.2% | +917 |
| 2026-07 | blend, one a race, $1.5-$21, 20% (581, +68%) | 99 | 14 | 0.847 | -33.3% | +884 |
| 2026-08 | blend, one a race, $1.5-$21, 20% (547, +52%) | 77 | 11 | 1.009 | -27.0% | +863 |
| 2026-09 | blend, one a race, $1.5-$21, 20% (416, +44%) | 54 | 11 | 1.410 | +58.1% | +894 |
| 2026-10 | blend, all, $1.5-$21, 20% (329, +47%) | 29 | 5 | 1.204 | +1.7% | +895 |
| 2026-11 | blend, one a race, $8-$13, 2% (402, +32%) | 8 | 1 | 1.172 | +25.0% | +897 |

**Sequential rule**
- 1st half: 1,014 bets, A/E 1.536, flat ROI +43.2%, bank x7.65 at 0.5% a bet, worst drawdown 41%, longest losing run 58
- 2nd half: 1,016 bets, A/E 1.435, flat ROI +45.2%, bank x8.65 at 0.5% a bet, worst drawdown 27%, longest losing run 25
- all: 2,030 bets, A/E 1.480, flat ROI +44.2%, bank x66.13 at 0.5% a bet, worst drawdown 41%, longest losing run 58
- months in profit 23 of 30; last 6: 2026-06 +98% (128), 2026-07 -33% (99), 2026-08 -27% (77), 2026-09 +58% (54), 2026-10 +2% (29), 2026-11 +25% (8)

**Test 12 rule: all, $8-$13, 50%**
- 1st half: 1,927 bets, A/E 1.454, flat ROI +43.9%, bank x51.03 at 0.5% a bet, worst drawdown 22%, longest losing run 41
- 2nd half: 1,933 bets, A/E 1.246, flat ROI +23.7%, bank x7.59 at 0.5% a bet, worst drawdown 42%, longest losing run 51
- all: 3,860 bets, A/E 1.351, flat ROI +33.8%, bank x387.15 at 0.5% a bet, worst drawdown 42%, longest losing run 51
- months in profit 27 of 30; last 6: 2026-06 +63% (129), 2026-07 +65% (155), 2026-08 +8% (123), 2026-09 -17% (136), 2026-10 -33% (146), 2026-11 +12% (18)

**Test 13 rule: one a race, $5-$8, 50%**
- 1st half: 1,002 bets, A/E 1.351, flat ROI +34.6%, bank x5.20 at 0.5% a bet, worst drawdown 14%, longest losing run 23
- 2nd half: 1,004 bets, A/E 1.162, flat ROI +14.3%, bank x1.91 at 0.5% a bet, worst drawdown 27%, longest losing run 25
- all: 2,006 bets, A/E 1.256, flat ROI +24.5%, bank x9.92 at 0.5% a bet, worst drawdown 27%, longest losing run 25
- months in profit 25 of 30; last 6: 2026-06 +40% (81), 2026-07 -25% (61), 2026-08 -5% (71), 2026-09 -11% (84), 2026-10 -35% (79), 2026-11 +28% (12)

### Bets at BSP, 8% commission on winnings

| month | rule chosen on the 6 months before (bets, ROI there) | bets | winners | A/E | flat ROI | cumulative units |
|---|---|---|---|---|---|---|
| 2024-06 | blend, one a race, $5-$8, 20% (386, +9%) | 53 | 9 | 1.073 | -0.4% | -0 |
| 2024-07 | ensemble, all, $8-$13, 50% (876, +9%) | 168 | 19 | 1.173 | +12.6% | +21 |
| 2024-08 | ensemble, all, $8-$13, 50% (913, +10%) | 161 | 18 | 1.154 | +7.1% | +32 |
| 2024-09 | blend, all, $1.5-$21, 50% (333, +27%) | 45 | 5 | 1.558 | +53.2% | +56 |
| 2024-10 | blend, one a race, $1.5-$21, 50% (306, +45%) | 57 | 3 | 0.737 | -42.3% | +32 |
| 2024-11 | blend, all, $1.5-$21, 50% (330, +40%) | 80 | 6 | 1.008 | -4.8% | +28 |
| 2024-12 | blend, one a race, $8-$13, 30% (400, +31%) | 48 | 3 | 0.665 | -41.1% | +9 |
| 2025-01 | blend, one a race, $8-$13, 30% (398, +21%) | 57 | 5 | 0.883 | -17.0% | -1 |
| 2025-02 | blend, one a race, $3-$5, 10% (439, +11%) | 98 | 16 | 0.654 | -37.8% | -38 |
| 2025-03 | blend, one a race, $8-$13, 30% (383, +10%) | 71 | 10 | 1.452 | +41.9% | -8 |
| 2025-04 | blend, one a race, $8-$13, 30% (397, +20%) | 79 | 6 | 0.784 | -29.3% | -32 |
| 2025-05 | blend, one a race, $8-$13, 30% (407, +16%) | 67 | 12 | 1.855 | +70.7% | +16 |
| 2025-06 | blend, one a race, $8-$13, 30% (379, +13%) | 57 | 4 | 0.723 | -33.2% | -3 |
| 2025-07 | blend, one a race, $8-$13, 30% (388, +13%) | 76 | 9 | 1.240 | +17.0% | +10 |
| 2025-08 | blend, one a race, $8-$13, 30% (407, +18%) | 63 | 11 | 1.759 | +66.5% | +52 |
| 2025-09 | blend, one a race, $8-$13, 30% (413, +22%) | 50 | 1 | 0.208 | -80.5% | +11 |
| 2025-10 | blend, all, $1.5-$3, 2% (347, +12%) | 70 | 28 | 0.951 | -7.8% | +6 |
| 2025-11 | blend, all, $1.5-$21, 50% (323, +15%) | 34 | 5 | 1.888 | +69.9% | +30 |
| 2025-12 | blend, all, $1.5-$21, 50% (301, +22%) | 51 | 5 | 1.257 | +15.4% | +38 |
| 2026-01 | ensemble, all, $1.5-$3, 5% (549, +4%) | 105 | 39 | 0.858 | -19.4% | +17 |
| 2026-02 | model, one a race, $8-$13, 10% (1,866, +2%) | 296 | 28 | 0.969 | -9.1% | -10 |
| 2026-03 | blend, one a race, $1.5-$21, 50% (311, +4%) | 80 | 3 | 0.454 | -52.4% | -52 |
| 2026-04 | ensemble, one a race, $8-$13, 10% (1,903, +1%) | 307 | 35 | 1.158 | +9.4% | -23 |
| 2026-05 | ensemble, all, $3-$5, 20% (788, +2%) | 134 | 31 | 0.916 | -15.1% | -43 |
| 2026-06 | blend, one a race, $8-$13, 30% (486, +6%) | 81 | 14 | 1.777 | +58.2% | +4 |
| 2026-07 | blend, one a race, $8-$13, 30% (492, +20%) | 108 | 8 | 0.768 | -33.1% | -32 |
| 2026-08 | blend, one a race, $8-$13, 30% (531, +15%) | 94 | 8 | 0.894 | -14.2% | -45 |
| 2026-09 | blend, one a race, $8-$13, 30% (558, +8%) | 101 | 5 | 0.500 | -57.7% | -103 |
| 2026-10 | model, all, $8-$13, 50% (1,017, +9%) | 178 | 16 | 0.896 | -14.2% | -128 |

**Sequential rule**
- 1st half: 1,432 bets, A/E 1.013, flat ROI +1.9%, bank x0.99 at 0.5% a bet, worst drawdown 43%, longest losing run 49
- 2nd half: 1,437 bets, A/E 0.947, flat ROI -10.9%, bank x0.40 at 0.5% a bet, worst drawdown 63%, longest losing run 60
- all: 2,869 bets, A/E 0.981, flat ROI -4.5%, bank x0.40 at 0.5% a bet, worst drawdown 69%, longest losing run 60
- months in profit 11 of 29; last 6: 2026-05 -15% (134), 2026-06 +58% (81), 2026-07 -33% (108), 2026-08 -14% (94), 2026-09 -58% (101), 2026-10 -14% (178)

**Test 12 rule: all, $8-$13, 50%**
- 1st half: 2,118 bets, A/E 1.126, flat ROI +4.5%, bank x1.27 at 0.5% a bet, worst drawdown 42%, longest losing run 49
- 2nd half: 2,132 bets, A/E 1.029, flat ROI -3.8%, bank x0.54 at 0.5% a bet, worst drawdown 62%, longest losing run 53
- all: 4,250 bets, A/E 1.077, flat ROI +0.4%, bank x0.68 at 0.5% a bet, worst drawdown 70%, longest losing run 53
- months in profit 14 of 29; last 6: 2026-05 +49% (179), 2026-06 +29% (160), 2026-07 -44% (183), 2026-08 +36% (163), 2026-09 -14% (174), 2026-10 -14% (178)

**Test 13 rule: one a race, $5-$8, 50%**
- 1st half: 941 bets, A/E 0.919, flat ROI -13.4%, bank x0.50 at 0.5% a bet, worst drawdown 57%, longest losing run 50
- 2nd half: 941 bets, A/E 0.934, flat ROI -13.1%, bank x0.51 at 0.5% a bet, worst drawdown 57%, longest losing run 26
- all: 1,882 bets, A/E 0.926, flat ROI -13.3%, bank x0.26 at 0.5% a bet, worst drawdown 77%, longest losing run 50
- months in profit 10 of 29; last 6: 2026-05 -0% (81), 2026-06 +8% (74), 2026-07 +9% (66), 2026-08 -51% (75), 2026-09 +9% (80), 2026-10 -53% (95)

### The 1.3x rule, month by month (our price $2-$15, Kelly x75 cap 4, the blend refitted each month on the six before)

At GRV's SP, no commission. Blend weights refitted each month: ours 0.38 to 0.64, the SP 0.55 to 0.77.

| rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won | worst drawdown (units) | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|
| no guard | 1st | 1,147 | 262 | 1.454 | +50.5% | 2,317 | +59.1% | +1,368 | 51 | 13 of 13 |
| no guard | 2nd | 1,149 | 281 | 1.629 | +66.3% | 2,096 | +81.7% | +1,712 | 49 | 14 of 16 |
| no guard | all | 2,296 | 543 | 1.539 | +58.4% | 4,413 | +69.8% | +3,080 | 51 | 27 of 29 |
| **drift guard 1.3x** | **1st** | **760** | **201** | **1.554** | **+64.5%** | **1,695** | **+71.0%** | **+1,204** | **43** | **13 of 13** |
| **drift guard 1.3x** | **2nd** | **769** | **237** | **1.882** | **+103.5%** | **1,549** | **+112.3%** | **+1,739** | **29** | **14 of 17** |
| drift guard 1.3x | all | 1,529 | 438 | 1.716 | +84.1% | 3,244 | +90.7% | +2,943 | 43 | 26 of 29 |

(A month split by the halves' dividing date counts in both halves.)

At BSP, 8% commission: the blend weights refitted each month are ours -0.10 to 0.08 and BSP 0.94 to 1.08. The rule
finds 5 bets in 29 months, and none with the guard.

### What it says

**Everything together moved the model 0.0071 closer to BSP**, to +0.0888, and it was closer than Test 20 in 33 of 35
months. GRV's rating is probably most of that; the ablation run will say.

**The 1.3x rule holds when every month's model and blend are fitted only on the past.** Without the guard:
- +50.5% and +66.3% flat, and +59.1% and +81.7% on Kelly
- 2,296 bets, +3,080 units
- 27 of 29 months in profit

**The drift guard holds up out of sample** and is the best rule on the dogs:
- +64.5% and +103.5% flat, and +71.0% and +112.3% on Kelly
- 1,529 bets, +2,943 units
- a worst drawdown of 43 and 29 units
- 26 of 29 months in profit
- a third fewer bets for nearly the same units, so each unit staked works harder and the drawdowns are smaller

Both caveats stand:
- **The prices are GRV's SP**, a bookmaker price with a 19% margin, not TAB's open.
- **The drift runs to the off.** A live bet sees the drift only up to the moment it is struck.

At Betfair's price the model still adds nothing: the sequential rule and Tests 12 and 13 all lose or break even at
BSP after commission, and the 1.3x rule finds no bets there. The gap to BSP is smaller, but there is still a gap.

**What goes into production:** the reliable-beginner inputs and the lead chance join the weekly train (the lead model
fitted and saved beside the win model), and the card prints each dog's chance of leading. The TAB opens are the test
that remains.

## Test 28: the ablation, GRV's rating alone (5 Nov 2026, gh topaz run 41992943091, `topaz_walk.py`)

Test 27 added three inputs to the walk-forward at once. This run takes the same set-up, with the same months and the
same refits, and adds only GRV's rating, without the reliable beginners or the lead chance: 155 inputs plus 30
relatives. The drift guard is still on for the bets.

| month | races | model | ensemble | GRV SP | BSP (races matched) | model gap to SP | gap to BSP |
|---|---|---|---|---|---|---|---|
| 2023-12 | 834 | 1.6260 | 1.6193 | 1.5940 | 1.5184 (754) | +0.0320 | +0.0866 |
| 2024-01 | 835 | 1.6233 | 1.6133 | 1.6075 | 1.4931 (723) | +0.0158 | +0.1059 |
| 2024-02 | 715 | 1.6408 | 1.6403 | 1.5765 | 1.5269 (664) | +0.0643 | +0.1061 |
| 2024-03 | 810 | 1.6242 | 1.6078 | 1.6308 | 1.4925 (683) | -0.0067 | +0.0957 |
| 2024-04 | 809 | 1.6154 | 1.5966 | 1.6111 | 1.4883 (705) | +0.0042 | +0.0889 |
| 2024-05 | 882 | 1.6222 | 1.6092 | 1.6492 | 1.5002 (718) | -0.0270 | +0.0773 |
| 2024-06 | 822 | 1.6653 | 1.6364 | 1.6596 | 1.5126 (640) | +0.0057 | +0.0861 |
| 2024-07 | 881 | 1.6581 | 1.6359 | 1.6876 | 1.5288 (723) | -0.0295 | +0.0790 |
| 2024-08 | 900 | 1.6477 | 1.6153 | 1.6499 | 1.4912 (705) | -0.0022 | +0.0883 |
| 2024-09 | 817 | 1.6400 | 1.6223 | 1.6379 | 1.4997 (697) | +0.0022 | +0.1018 |
| 2024-10 | 950 | 1.6152 | 1.5983 | 1.6172 | 1.4742 (835) | -0.0020 | +0.0985 |
| 2024-11 | 876 | 1.6156 | 1.5962 | 1.6091 | 1.5103 (744) | +0.0066 | +0.0683 |
| 2024-12 | 785 | 1.6689 | 1.6473 | 1.6790 | 1.5480 (616) | -0.0101 | +0.0658 |
| 2025-01 | 928 | 1.6155 | 1.6083 | 1.6159 | 1.4845 (831) | -0.0004 | +0.0935 |
| 2025-02 | 791 | 1.6273 | 1.6159 | 1.5999 | 1.5258 (749) | +0.0274 | +0.0853 |
| 2025-03 | 907 | 1.6284 | 1.6204 | 1.5737 | 1.4971 (842) | +0.0547 | +0.1079 |
| 2025-04 | 872 | 1.6058 | 1.5981 | 1.6231 | 1.4916 (774) | -0.0173 | +0.0814 |
| 2025-05 | 942 | 1.6614 | 1.6445 | 1.6700 | 1.5526 (787) | -0.0086 | +0.0620 |
| 2025-06 | 862 | 1.5840 | 1.5573 | 1.6204 | 1.4665 (747) | -0.0364 | +0.0715 |
| 2025-07 | 922 | 1.6174 | 1.6130 | 1.6292 | 1.5074 (815) | -0.0118 | +0.0756 |
| 2025-08 | 818 | 1.5345 | 1.5146 | 1.5227 | 1.4028 (723) | +0.0117 | +0.0919 |
| 2025-09 | 834 | 1.5928 | 1.5829 | 1.5933 | 1.4865 (721) | -0.0005 | +0.0712 |
| 2025-10 | 960 | 1.6162 | 1.5997 | 1.6347 | 1.4952 (821) | -0.0185 | +0.0855 |
| 2025-11 | 753 | 1.5905 | 1.5688 | 1.5705 | 1.4634 (666) | +0.0200 | +0.0947 |
| 2025-12 | 913 | 1.5805 | 1.5535 | 1.6146 | 1.4557 (786) | -0.0341 | +0.0806 |
| 2026-01 | 913 | 1.6203 | 1.6031 | 1.6056 | 1.4824 (824) | +0.0148 | +0.1080 |
| 2026-02 | 879 | 1.5996 | 1.5935 | 1.5675 | 1.4830 (828) | +0.0321 | +0.0932 |
| 2026-03 | 990 | 1.5758 | 1.5749 | 1.5360 | 1.4493 (963) | +0.0398 | +0.1166 |
| 2026-04 | 871 | 1.5454 | 1.5446 | 1.5089 | 1.4717 (860) | +0.0365 | +0.0743 |
| 2026-05 | 908 | 1.6343 | 1.6231 | 1.6255 | 1.5155 (821) | +0.0088 | +0.0869 |
| 2026-06 | 897 | 1.6182 | 1.6056 | 1.6411 | 1.4978 (814) | -0.0229 | +0.0941 |
| 2026-07 | 957 | 1.5954 | 1.5874 | 1.5671 | 1.4622 (886) | +0.0283 | +0.1137 |
| 2026-08 | 866 | 1.5752 | 1.5739 | 1.5156 | 1.4872 (856) | +0.0595 | +0.0857 |
| 2026-09 | 901 | 1.5276 | 1.5331 | 1.4641 | 1.4283 (900) | +0.0635 | +0.0986 |
| 2026-10 | 892 | 1.5066 | 1.5042 | 1.4322 | 1.4030 (892) | +0.0745 | +0.1036 |
| 2026-11 | 113 | 1.6230 | 1.6378 | 1.5436 | nan (0) | +0.0793 | +nan |

| walk-forward | gap to BSP |
|---|---|
| Test 20 (no GRV rating) | +0.0959 |
| **Test 28 (+ GRV's rating)** | **+0.0891** |
| Test 27 (+ GRV's rating, reliable beginners, the lead chance) | +0.0888 |

The scored quarter as a whole (25,720 races): model 1.6056, ensemble 1.5924, GRV's SP 1.5952. On the 22,866
BSP-matched races, model 1.5729 against BSP's 1.4838.

**GRV's rating is 0.0068 of Test 27's 0.0071.** The reliable beginners and the lead chance add 0.0003 on top:
- Test 27 is closer to BSP than Test 28 in 20 of the 35 months
- by 0.0004 a month on average

That is noise-sized. The lead model's 0.0019 on one split (Test 26) mostly does not survive the walk-forward, where GRV's
rating already carries much of what it knew. GRV's rating is GRV's own pre-race view of the dog, and a dog that leads is
part of what it rates.

The bets, the same rules on both runs:

| rule | Test 28 (GRV's rating) | Test 27 (+ reliable + lead) |
|---|---|---|
| 1.3x rule at GRV's SP, no guard | 2,257 bets, +59.0% flat, Kelly +63.3%, **+2,764** units, 25 of 29 months | 2,296 bets, +58.4% flat, Kelly +69.8%, **+3,080** units, 27 of 29 months |
| 1.3x rule at GRV's SP, drift guard | 1,494 bets, +82.3% flat, Kelly +82.2%, **+2,639** units, 25 of 29 months | 1,529 bets, +84.1% flat, Kelly +90.7%, **+2,943** units, 26 of 29 months |
| Sequential rule at GRV's SP | 2,126 bets, +41.9% flat, 24 of 30 months | 2,030 bets, +44.2% flat, 23 of 30 months |
| Test 12 rule at GRV's SP | 3,826 bets, +32.8% flat, 23 of 30 months | 3,860 bets, +33.8% flat, 27 of 30 months |
| Test 13 rule at GRV's SP | 1,998 bets, +20.4% flat, 25 of 30 months | 2,006 bets, +24.5% flat, 25 of 30 months |
| Sequential rule at BSP | 3,517 bets, -3.2% flat | 2,869 bets, -4.5% flat |
| 1.3x rule at BSP | 5 bets | 5 bets |

The 1.3x rule at GRV's SP in Test 28, by half (blend weights ours 0.38 to 0.64, SP 0.55 to 0.77):

| rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won | worst drawdown (units) | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|
| no guard | 1st | 1,125 | 253 | 1.437 | +50.7% | 2,272 | +51.8% | +1,178 | 58 | 12 of 13 |
| no guard | 2nd | 1,132 | 278 | 1.615 | +67.2% | 2,096 | +75.7% | +1,587 | 44 | 14 of 17 |
| no guard | all | 2,257 | 531 | 1.525 | +59.0% | 4,368 | +63.3% | +2,764 | 58 | 25 of 29 |
| drift guard 1.3x | 1st | 747 | 194 | 1.534 | +63.3% | 1,677 | +64.0% | +1,074 | 53 | 12 of 13 |
| drift guard 1.3x | 2nd | 747 | 228 | 1.830 | +101.4% | 1,535 | +102.0% | +1,565 | 32 | 14 of 17 |
| drift guard 1.3x | all | 1,494 | 422 | 1.681 | +82.3% | 3,212 | +82.2% | +2,639 | 53 | 25 of 29 |

The other Test 28 summaries:

| rule | 1st half | 2nd half | all |
|---|---|---|---|
| Sequential, GRV's SP | 1,062 bets, A/E 1.392, +39.4% | 1,064, 1.435, +44.4% | 2,126, 1.417, +41.9% (worst drawdown 36%) |
| Test 12 rule, GRV's SP | 1,911, 1.384, +37.5% | 1,915, 1.292, +28.0% | 3,826, 1.338, +32.8% |
| Test 13 rule, GRV's SP | 998, 1.284, +28.0% | 1,000, 1.144, +12.8% | 1,998, 1.214, +20.4% |
| Sequential, BSP | 1,756, 0.967, -9.2% | 1,761, 1.122, +2.9% | 3,517, 1.034, -3.2% |
| Test 12 rule, BSP | 2,098, 1.183, +10.4% | 2,103, 1.041, -2.8% | 4,201, 1.112, +3.8% |
| Test 13 rule, BSP | 921, 0.952, -10.2% | 928, 0.938, -11.6% | 1,849, 0.945, -10.9% |

**The log loss barely moves, but the betting does.** With the lead chance and the reliable beginners:
- the 1.3x rule's Kelly ROI rises by 6.5 points (no guard) and 8.5 points (drift guard)
- it makes about 300 more units either way
- it has two more months in profit without the guard (27 against 25)
- the Test 12 and 13 rules and the sequential rule also earn a little more at GRV's SP

The gain lands where the rule bets, among dogs the blend and the SP disagree on. One walk-forward on one set of months
cannot prove that, but every rule at GRV's SP points the same way, and none points the other.

**Decision:** GRV's rating is already in the weekly train (`WALK_GRV_RATING=yes`). The reliable beginners and the lead
chance go in too, on the betting evidence. The lead model is fitted in the weekly train and saved beside the win model,
so the nightly price run loads it rather than fitting 27 lead models a night.

## Test 29: sharpen the price, and the place market (6 Nov 2026, gh topaz run 42139071416, `topaz_round15.py`)

**Set-up.**
- The production inputs, the weekly train's:
  - 161 inputs with GRV's rating, the reliable beginners and the lead chance
  - the lead chance forward-chained by half-year, 27 lead fits
- The standard split: early stopping took 2,878 rounds, and the last quarter is scored.
- Scored: 22,747 races with BSP; BSP's log loss on them is 1.4839.

### Part A: is the model too flat?

Test 24 found the SP favourite wins 16% more than our model says. If the whole price were too flat (favourites too
long, outsiders too short), a power on the race softmax would fix it: p ~ p_model ^ a, with a > 1 sharpening. The
power was chosen on the early-stopping months, from 0.80 to 1.60 in steps of 0.02.

The early-stopping months chose a = **1.02**. Their log loss was 1.5955 at 1.00 and 1.5953 at 1.02.

| price | log loss | gap to BSP | 1st half | 2nd half | SP favourite A/E |
|---|---|---|---|---|---|
| the model as fitted | 1.5816 | +0.0977 | +0.0907 | +0.1039 | 1.149 |
| sharpened, power 1.02 | 1.5814 | +0.0975 | +0.0905 | +0.1037 | 1.136 |

**The model is not too flat.** Sharpening gains 0.0002 and brings the favourite's A/E from 1.149 to 1.136. A power big
enough to close the favourite's gap would cost more on every other dog than it gains on the favourite, which is why the
early-stopping months stopped at 1.02. The favourite is a bias of its own, not a scale on the whole price.
**Decision:** no change to production.

### Part B: the place market

Betfair's place result sets each race's places: 2 in 61% of the 22,492 scored races with a place BSP on every runner,
3 in the rest. The three place chances compared:
- **ours**: Harville's, from our win chances
- **the market's**: 1 / place BSP, rescaled so the race adds to the places paid
- **the blend**: a logit blend of the two, fitted on the early-stopping months

The fitted blend is logit(blend) = **-0.02** x ours + **1.03** x market + 0.01.

| place chance | binary log loss | 1st half | 2nd half | A/E |
|---|---|---|---|---|
| ours (Harville from our win chances) | 0.5608 | 0.5618 | 0.5598 | 1.000 |
| place BSP | 0.5290 | 0.5304 | 0.5276 | 1.000 |
| the blend | 0.5288 | 0.5303 | 0.5274 | 1.000 |

| our place price | runners | placed | A/E vs ours | A/E vs place BSP |
|---|---|---|---|---|
| $1-$1.5 | 18,367 | 12,584 | 0.869 | 0.994 |
| $1.5-$2 | 20,974 | 11,093 | 0.916 | 0.999 |
| $2-$3 | 30,071 | 12,446 | 1.005 | 1.003 |
| $3-$5 | 33,215 | 9,790 | 1.117 | 1.003 |
| $5-$10 | 30,689 | 5,871 | 1.282 | 1.009 |
| $10-$1000 | 25,174 | 2,029 | 1.357 | 0.984 |

**Our place price adds nothing to place BSP.**
- Place BSP beats ours in both halves.
- The blend's weight on ours is nil (-0.02).
- Ours shows Harville's known bias:
  - our shortest dogs placed 13% less often than ours said
  - dogs over $10 placed 36% more often
- Place BSP is within 2% of the truth in every band.

Harville gives a favourite too much chance of filling second and third. Changing that would be a better place
formula, not a better model, and against place BSP there is no room for it.

The value rule at place BSP (8% commission, our place price $1.20-$10, Kelly x75 on halfway between the blend and the
market, cap 4):

| rule | half | bets | placed | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|
| 1.1x | 1st | 163 | 64 | +41.7% | 530 | +40.6% | +215 |
| 1.1x | 2nd | 327 | 131 | +30.5% | 1,021 | +38.4% | +392 |
| 1.2x | 1st | 102 | 40 | +49.9% | 382 | +50.5% | +193 |
| 1.2x | 2nd | 137 | 59 | +75.5% | 512 | +75.6% | +387 |
| 1.3x | 1st | 83 | 34 | +65.0% | 315 | +64.0% | +202 |
| 1.3x | 2nd | 96 | 43 | +92.0% | 374 | +90.4% | +338 |

**These profits are not a bet anyone can make, and they are not our model's.**
- The blend is the market (weights -0.02 / 1.03 / +0.01), so "place BSP at least 1.3 times the blended price" reads,
  near enough, as "place BSP at least 1.3 times the market's own rescaled price". That happens only in races whose
  place BSPs add up to well under the places paid: the places divided by the sum of 1 / place BSP is at least 1.3, so
  the place book is under about 77% of fair.
- This is inferred from the blend's weights. The run did not print each bet's place book; round 16 measures it.
- The condition reads every runner's final place BSP, which nobody knows until the off.

What it does say is that some Victorian place markets settle under-round at BSP, by enough to have paid +30% to +92% in
both halves. Whether that is any use depends on two things round 16 checks:
- Can it be seen before the off, from the last place price traded?
- Does the money in those markets carry a stake? In a thin market, a backer's own BSP stake pulls the BSP in.

The run logged a divide warning on the Kelly stake. Runners whose stake came out undefined fail the stake test, so they
are in no count above; the cause has not been checked.

**Decision:** nothing from Part B goes to the card. Our model does not price the place market better than place BSP.

## Test 30: the place book (6 Nov 2026, gh topaz runs 42144999948 and 42146524811, `topaz_round16.py`)

Test 29's place rule made its money in races whose place BSPs added up to well under the places paid. This test needs
no model, only Betfair's free files. It takes every race since 2020 with a place BSP on every runner that ran and 2 or
3 places paid:
  place book = (sum over the runners of 1 / place BSP) / places paid      (1 = fair; under 1 = under-round)

### How often the place book settles under-round at BSP

VIC: 95,811 races from 2 Jan 2020, with halves split at 19 Jul 2023 and 2 places paid in 41% of races. The place book
at BSP has a median of 1.007, a 10th percentile of 0.987 and a 90th of 1.030. The win book in the same races has a
median of 1.003.

The table backs every runner at place BSP, with 8% commission:

| place book at BSP | races | share | runners | placed | flat ROI (1st / 2nd) | median place BSP money per race | median win book |
|---|---|---|---|---|---|---|---|
| under 0.77 | 114 | 0.1% | 749 | 337 | +143.2% / +inf | $1,190 | 1.011 |
| 0.77-0.85 | 28 | 0.0% | 197 | 74 | +30.0% / +307.2% | $134 | 0.999 |
| 0.85-0.95 | 537 | 0.6% | 3,846 | 1,349 | +3.4% / +7.8% | $733 | 1.001 |
| 0.95-1.05 | 92,714 | 96.8% | 678,818 | 240,273 | -7.7% / -6.6% | $2,350 | 1.003 |
| 1.05 and over | 2,418 | 2.5% | 17,384 | 6,009 | -15.3% / -10.7% | $694 | 1.006 |

All of Australia gives the same picture: 290,926 races, a median place book of 1.006, and under 0.77 in 362 races
(0.1%).

**Under-round place markets are rare:**
- 0.7% of Victorian races settle under 0.95, and 0.1% under 0.77.
- In 96.8% of races the book is within 5% of fair, and backing the whole field loses 7%.
- The "+inf" means a runner that placed carries an infinite place BSP in Betfair's files, a glitch in the file. A
  glitch like that also drops a race into the under-0.77 band, because 1 / infinity adds nothing to the book. So part
  of that band is bad data, not a real price.

### Do the prices traded before the off know the result?

| place chance from (VIC) | races where every runner traded | binary log loss | the same runners at place BSP | A/E |
|---|---|---|---|---|
| last price traded | 82,948 | 0.5464 | 0.5458 | 1.000 |
| weighted average traded | 82,948 | 0.5471 | 0.5458 | 1.000 |

No. Both score just behind place BSP, which is how a price traded before the jump behaves. A price traded after the
jump would score far below BSP. Greyhound place markets are not turned in-play, so the last price traded is a pre-off
price. All of Australia agrees: 0.5441 and 0.5447 against 0.5435.

The book from the last price traded tracks the book at BSP only loosely (correlation 0.58 in VIC, 0.53 for the
weighted average). But 94% of the VIC races that settled under 0.77 at BSP were already under 0.85 on the last price
traded (91% across Australia).

### The bet anyone could make: back every runner at place BSP when the book before the off is under a cap

The selection reads only prices traded before the off. The bet is struck at BSP, which nobody needs to know in
advance. Commission is 8%.

VIC, book on the last price traded:

| under | half | races | bets | placed | flat ROI | median place BSP money per race |
|---|---|---|---|---|---|---|
| 0.80 | 1st | 44 | 280 | 131 | +51.5% | $3,897 |
| 0.80 | 2nd | 39 | 258 | 115 | +50.3% | $897 |
| 0.85 | 1st | 49 | 316 | 145 | +46.9% | $3,924 |
| 0.85 | 2nd | 49 | 332 | 141 | +45.2% | $758 |
| 0.90 | 1st | 82 | 540 | 225 | +21.9% | $3,412 |
| 0.90 | 2nd | 87 | 615 | 244 | +22.6% | $461 |
| 0.95 | 1st | 555 | 3,901 | 1,390 | -1.5% | $1,161 |
| 0.95 | 2nd | 431 | 3,093 | 1,107 | +1.6% | $503 |

VIC, book on the weighted average traded:

| under | half | races | bets | placed | flat ROI | median place BSP money per race |
|---|---|---|---|---|---|---|
| 0.80 | 1st | 51 | 328 | 148 | +42.1% | $3,623 |
| 0.80 | 2nd | 33 | 212 | 99 | +62.3% | $1,098 |
| 0.85 | 1st | 54 | 346 | 156 | +39.2% | $3,616 |
| 0.85 | 2nd | 38 | 249 | 112 | +54.7% | $947 |
| 0.90 | 1st | 68 | 451 | 194 | +33.2% | $3,706 |
| 0.90 | 2nd | 51 | 345 | 146 | +39.0% | $866 |
| 0.95 | 1st | 293 | 2,078 | 763 | +1.4% | $4,607 |
| 0.95 | 2nd | 316 | 2,281 | 837 | +0.8% | $1,308 |

All of Australia, book on the last price traded:

| under | half | races | bets | placed | flat ROI | median place BSP money per race |
|---|---|---|---|---|---|---|
| 0.80 | 1st | 120 | 762 | 358 | +58.2% | $3,795 |
| 0.80 | 2nd | 150 | 1,007 | 428 | +43.1% | $541 |
| 0.85 | 1st | 139 | 901 | 410 | +50.2% | $3,777 |
| 0.85 | 2nd | 206 | 1,407 | 572 | +69.7% | $404 |
| 0.90 | 1st | 247 | 1,657 | 679 | +26.0% | $3,074 |
| 0.90 | 2nd | 364 | 2,544 | 977 | +37.4% | $336 |
| 0.95 | 1st | 1,875 | 13,227 | 4,777 | +2.1% | $1,180 |
| 0.95 | 2nd | 1,714 | 12,013 | 4,303 | +7.9% | $463 |

(All of Australia, weighted average: under 0.85 made +48.5% on 136 races and +107.9% on 137; under 0.90, +32.8% on
195 and +63.1% on 226.)

### Is the rule carried by a few big prices? (run 42146524811)

Book on the last price traded:

| under | scope | bets | flat ROI | place BSP capped at $20 | without the 5 biggest returns | biggest place BSP that placed |
|---|---|---|---|---|---|---|
| 0.85 | VIC | 648 | +46.0% | +45.6% | +35.4% | $23.00 |
| 0.90 | VIC | 1,155 | +22.3% | +22.0% | +16.2% | $23.00 |
| 0.85 | all of Australia | 2,308 | +62.1% | +37.9% | +34.4% | $593.68 |
| 0.90 | all of Australia | 4,201 | +32.9% | +19.4% | +17.6% | $593.68 |

Year by year, book on the last price traded under 0.90:

| year | VIC races | VIC bets | VIC flat ROI | VIC median place BSP money per race | Australia races | Australia flat ROI | Australia median money |
|---|---|---|---|---|---|---|---|
| 2020 | 35 | 232 | +5.0% | $553 | 115 | +13.7% | $650 |
| 2021 | 24 | 155 | +19.0% | $3,986 | 64 | +19.5% | $3,934 |
| 2022 | 15 | 97 | +44.2% | $4,325 | 48 | +45.7% | $4,097 |
| 2023 | 13 | 86 | +59.0% | $4,967 | 40 | +45.8% | $5,320 |
| 2024 | 13 | 86 | +44.6% | $1,198 | 42 | +74.5% | $1,043 |
| 2025 | 49 | 359 | +3.6% | $305 | 217 | +39.5% | $223 |
| 2026 (to October) | 20 | 140 | +51.1% | $588 | 85 | +19.0% | $348 |

**The edge is real, small and thin.**
- **Big prices do not carry it in Victoria.** Capping place BSP at $20 changes nothing, the biggest place BSP that
  placed was $23, and taking out the five biggest returns still leaves +35% (under 0.85) and +16% (under 0.90). Across
  Australia a few long prices do more of the work: +62% falls to +38% capped.
- **It makes money in both halves and in every year**, in Victoria and across Australia.
- **It is rare.** Victoria had 98 races under 0.85 in nearly seven years (about 14 a year), and 13 to 49 a year under
  0.90. Across Australia: 345 races under 0.85, about 50 a year.
- **The money is thin.** In 2025-26 the median place BSP money in these races was $223 to $588 a race, across the
  whole field. A backer's own BSP stake is matched against the lay money at BSP, so in a market that size a stake of
  $10 a runner moves the price it is paid at. These ROIs are what a bet too small to move the BSP would have made.
- **"The last price traded" is the last trade before the market closed.** Anyone betting acts a little before that,
  on a book that can still move.

Rough size, before the stake moves the price: $10 a runner on about 7 runners is $70 a race. About 14 Victorian races
a year at +46% is about $450 a year. About 50 Australian races a year at +60% is about $2,000 a year, at most.

**Decision:** nothing goes to the card; the card is TAB win bets. A Betfair place sideline would need four things,
and none of it happens without the founder's OK:
- a Betfair API key to read the place books live
- a watch a few minutes before each jump
- a paper run first: record the live book, then compare it with the BSP and the result
- a measure of how far our own stake moves the BSP in a market this thin

The win market shows nothing like this: its book at BSP sits at 1.003 in the same races, and Test 28's 1.3x rule at
BSP found 5 bets.

**Parked** (founder, 6 Nov 2026: "park the Betfair place thing"). Nothing is built for it. If it is picked up, the
first step is still a paper run on live place books.

## Test 31: the winners twin against BSP (6 Nov 2026, gh topaz run 42155433985, `topaz_round17.py`)

Every walk-forward since Test 14 has scored an "ensemble" beside the card's model. In Test 28, for example, the model
scored 1.6056, the ensemble 1.5924 and GRV's SP 1.5952. The two models:
- **A**: fitted on the BSP's chances. This is the model the card prices with.
- **B**: a twin fitted on the winners.

The gap to BSP had only ever been measured on A. This run uses the production inputs (161, with the drift on for the
guard) and the standard split:
- A: early stopping took 2,878 rounds.
- B: the same inputs and recency weights; early stopping took 319 rounds.
- The ensemble: 0.50 x A plus 0.56 x B, fitted on the early-stopping months.

Scored: 22,747 races with BSP (BSP 1.4839; 1st half 1.5010, 2nd 1.4686) and 25,630 races with GRV's SP (SP 1.5951).

| price | log loss, BSP races | gap to BSP | 1st half | 2nd half | log loss, SP races | gap to GRV's SP |
|---|---|---|---|---|---|---|
| A, the BSP-chance model (the card) | 1.5816 | +0.0977 | +0.0907 | +0.1039 | 1.6095 | +0.0144 |
| B, the winners twin | 1.5946 | +0.1107 | +0.1012 | +0.1192 | 1.6109 | +0.0157 |
| the ensemble of A and B | 1.5831 | +0.0992 | +0.0908 | +0.1068 | 1.6017 | +0.0066 |

| runners (scored races with BSP) | runners | wins | A/E vs A | A/E vs B | A/E vs the ensemble | A/E vs BSP |
|---|---|---|---|---|---|---|
| SP favourite | 23,368 | 9,255 | 1.149 | 1.156 | 1.115 | 0.997 |
| A's price $1-$2 | 3,665 | 2,165 | 1.003 | 1.018 | 0.969 | 0.984 |
| A's price $2-$3 | 10,789 | 4,339 | 1.006 | 1.018 | 0.974 | 1.001 |
| A's price $3-$5 | 24,304 | 6,254 | 1.005 | 1.011 | 0.989 | 0.992 |
| A's price $5-$10 | 42,889 | 6,314 | 1.024 | 1.022 | 1.039 | 1.009 |
| A's price $10-$20 | 37,205 | 2,685 | 0.981 | 0.964 | 1.030 | 1.008 |
| A's price $20-$1000 | 41,226 | 990 | 0.864 | 0.818 | 0.942 | 1.006 |

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4, no commission):

| ours | blend weights (ours / SP) | guard | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.50 / 0.69 | none | 1st | 699 | 188 | 1.666 | +71.7% | 1,413 | +71.1% | +1,004 |
| A | 0.50 / 0.69 | none | 2nd | 703 | 173 | 1.603 | +72.6% | 1,232 | +74.9% | +922 |
| A | 0.50 / 0.69 | none | all | 1,402 | 361 | 1.635 | +72.1% | 2,645 | +72.8% | +1,927 |
| A | 0.50 / 0.69 | drift under 1.3x | 1st | 481 | 152 | 1.808 | +91.1% | 1,084 | +87.5% | +949 |
| A | 0.50 / 0.69 | drift under 1.3x | 2nd | 407 | 133 | 1.904 | +116.1% | 812 | +109.3% | +888 |
| A | 0.50 / 0.69 | drift under 1.3x | all | 888 | 285 | 1.852 | +102.6% | 1,897 | +96.8% | +1,837 |
| the ensemble | 0.52 / 0.63 | none | 1st | 1,305 | 337 | 1.598 | +66.8% | 2,575 | +62.3% | +1,604 |
| the ensemble | 0.52 / 0.63 | none | 2nd | 1,310 | 260 | 1.342 | +36.1% | 2,274 | +51.0% | +1,159 |
| the ensemble | 0.52 / 0.63 | none | all | 2,615 | 597 | 1.476 | +51.4% | 4,849 | +57.0% | +2,763 |
| the ensemble | 0.52 / 0.63 | drift under 1.3x | 1st | 874 | 268 | 1.746 | +87.3% | 1,908 | +78.2% | +1,491 |
| the ensemble | 0.52 / 0.63 | drift under 1.3x | 2nd | 746 | 199 | 1.615 | +72.1% | 1,431 | +86.5% | +1,237 |
| the ensemble | 0.52 / 0.63 | drift under 1.3x | all | 1,620 | 467 | 1.688 | +80.3% | 3,338 | +81.7% | +2,728 |

**The ensemble does not close the gap to BSP.**
- On the races with BSP it is 0.0015 behind A (+0.0992 against +0.0977), level in the first half and behind in the
  second.
- It beats GRV's SP by more (+0.0066 against +0.0144), but the whole of that gain is in the races Betfair does not
  cover, so it is not a race the card can check against BSP. On the 2,883 SP races without a BSP winner, A scores about
  1.83 and the ensemble about 1.75 (worked from the totals above). A is trained on the BSP's chances where they exist
  and GRV's SP where they do not, and B learns those races from the result.
- The ensemble is the better-calibrated price on long dogs: A/E 0.942 over $20, against A's 0.864. But it gives some
  of that back in the middle: the ensemble undercounts its $2-$3 dogs (0.974) where A is at 1.006.

**In the 1.3x rule the ensemble bets more and earns less per bet.**
- It finds about 80-90% more bets.
- With the drift guard it wins more units in both halves: +1,491 against +949, and +1,237 against +888.
- Its ROI is lower: Kelly +81.7% against +96.8% with the guard, and +57.0% against +72.8% without.
- Without the guard its second half falls to +36.1% flat, against A's +72.6%.

This is a trade between turnover and edge, not a better price. More bets at a lower edge also means more TAB
accounts watched sooner.

**Decision:** A stays on the card. Whether the extra units are worth the extra bets is the founder's call, and a
walk-forward of the rule on the ensemble should come before any switch. The walk-forward's `horse_rule` uses A only
today.

## Test 32: the label (6 Nov 2026, gh topaz run 42164443982, `topaz_round19.py`)

The card's model learns the market's chances. It uses BSP's chance where Betfair's files have the dog (2020 on) and
GRV's SP where they do not: every race before 2020, plus the runners Betfair's files miss since. GRV's SP is a
bookmaker's price with a 19% margin and its own tilts (Test 24). The training rows were tried four ways, on the
production inputs and the standard split:
- 73,369 training races, 38,303 of them with a BSP on every runner (from 1 Jan 2020).
- GRV's SP corrected to BSP takes a power of 1.065: on the races with both, BSP is a little sharper than the SP.
- Scored: 22,747 races with BSP (BSP 1.4839) and 25,630 with GRV's SP (SP 1.5951).

| training label | races | rounds | log loss | gap to BSP | 1st half | 2nd half | gap to GRV's SP | SP favourite A/E |
|---|---|---|---|---|---|---|---|---|
| L0 BSP's chance, else GRV's SP's (the weekly train) | 73,369 | 2185 | 1.5823 | +0.0984 | +0.0915 | +0.1046 | +0.0149 | 1.151 |
| L1 only races with a BSP on every runner | 38,303 | 4529 | 1.5805 | +0.0966 | +0.0904 | +0.1021 | +0.0126 | 1.131 |
| **L2 the rest at half weight** | 73,369 | 4750 | **1.5797** | **+0.0958** | **+0.0890** | **+0.1019** | **+0.0121** | 1.142 |
| L3 the rest on GRV's SP corrected to BSP (power 1.06) | 73,369 | 4930 | 1.5809 | +0.0970 | +0.0901 | +0.1032 | +0.0134 | 1.139 |

**How big is the noise?** L0 is the same model as rounds 15 and 17. There it scored 1.5816 on 2,878 rounds; here it
scored 1.5823 on 2,185. The early stopping landed differently, and the run-to-run noise is about 0.0007.

**Every change to the label beats L0, and L2 beats it most.** Against this run's L0, L2 is 0.0026 better. Against the
same model in round 17 (+0.0977, halves +0.0907 / +0.1039), it is 0.0019 better, and better in both halves. Even L1,
on half the races, beats L0. So the SP-labelled races are not doing much for the model at full weight. Correcting the
SP to BSP (L3) helps less than simply weighting those races down. The SP favourite's A/E moves only a little (1.151 to
1.131-1.142). The favourite gap is not the label's doing either.

**Decision:** not yet in production. The gain is about three times the noise and in both halves, but it is one split.
`WALK_SP_WEIGHT=0.5` now sets the weight in the walk-forward (`topaz_walk.py`) and in the weekly train
(`topaz_price_upcoming.py`); the default of 1 leaves both as they were. A walk-forward with the weight at 0.5 goes
next, against Test 27's +0.0888. The weekly train takes it only if the walk-forward agrees.

## Test 33: track character (6 Nov 2026, gh topaz run 42177269716, `topaz_round20.py`)

The founder asked about track dimensions, then settled on measuring each track from its own results ("1 is fine now,
would just be a small amount of cases, a dog transferring for the first time"). Topaz carries no dimensions. Each
track and distance is measured from its races on earlier days (at least 30):
- the leader's win share
- wins from 4th or worse at the first point
- the mean winning margin
- boxes 1-2 against boxes 7-8

A **speed track** is one where the leader wins 51.2% or more (the training rows' median). Each dog then gets its
average beat-the-market (won less its market chance) at today's kind of track and at the other kind.

The leader's win share by track, latest distance: HVL 43%, BAL 44%, TRA 46%, SAP 46%, CRN 47%, HOR 47%, SAN 47%,
MEP 47%, BEN 48%, WGL 48%, MEA 48%, GEL 51%, SHP 52%, SLE 56%, WBL 62%.

The production inputs and the standard split. Scored: 22,747 races with BSP (BSP 1.4839). 22,794 runners were at the
track for the first time (not debut), in 11,271 of those races.

| row | inputs | rounds | log loss | gap to BSP | 1st half | 2nd half | gap, races with a first-timer |
|---|---|---|---|---|---|---|---|
| F0 the production model | 161 | 2185 | 1.5823 | +0.0984 | +0.0915 | +0.1046 | +0.0969 |
| F1 + track character and form by kind of track | 168 | 5955 | 1.5794 | +0.0955 | +0.0888 | +0.1014 | +0.0948 |

| runners (races with BSP) | runners | wins | A/E vs F0 | A/E vs F1 | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|---|
| first time at the track | 19,524 | 3,182 | 1.010 | 1.011 | 1.013 | 1.031 |
| first time, a speed track, form there good | 3,530 | 616 | 0.985 | 0.984 | 0.998 | 1.012 |
| first time, form at this kind of track poor | 9,574 | 1,423 | 1.000 | 1.002 | 1.003 | 1.015 |
| raced here before | 136,811 | 19,014 | 1.001 | 1.000 | 0.999 | 0.996 |

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4):

| row | guard | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|---|---|
| F0 | none | 1st | 693 | 188 | 1.649 | +70.2% | 1,418 | +69.1% | +980 |
| F0 | none | 2nd | 691 | 162 | 1.538 | +63.8% | 1,202 | +72.5% | +871 |
| F0 | none | all | 1,384 | 350 | 1.596 | +67.0% | 2,620 | +70.6% | +1,851 |
| F0 | drift under 1.3x | 1st | 484 | 152 | 1.765 | +88.8% | 1,099 | +83.9% | +922 |
| F0 | drift under 1.3x | 2nd | 401 | 126 | 1.818 | +106.4% | 800 | +105.1% | +842 |
| F0 | drift under 1.3x | all | 885 | 278 | 1.789 | +96.8% | 1,899 | +92.9% | +1,764 |
| F1 | none | 1st | 796 | 206 | 1.581 | +62.4% | 1,648 | +68.7% | +1,133 |
| F1 | none | 2nd | 794 | 195 | 1.614 | +68.6% | 1,406 | +78.4% | +1,103 |
| F1 | none | all | 1,590 | 401 | 1.597 | +65.5% | 3,054 | +73.2% | +2,236 |
| F1 | drift under 1.3x | 1st | 561 | 170 | 1.716 | +80.9% | 1,282 | +82.6% | +1,059 |
| F1 | drift under 1.3x | 2nd | 471 | 152 | 1.908 | +111.6% | 934 | +113.2% | +1,057 |
| F1 | drift under 1.3x | all | 1,032 | 322 | 1.802 | +94.9% | 2,216 | +95.5% | +2,116 |

**Dogs at a new track are not where the gap is.**
- Our model already prices them about right: they win 1.0% more than F0 says and 1.3% more than BSP says.
- GRV's SP is the price that under-rates them, by 3.1%.
- Dogs with good form at today's kind of track win slightly less than F0 says (0.985).

**Track character helps a little everywhere.**
- 0.0029 closer to BSP overall, and closer in both halves (0.0027 and 0.0032).
- With the drift guard, about 350 more units, more in both halves (+1,059 against +922, +1,057 against +842), at the
  same Kelly ROI.
- The gain is smaller on the races with a first-timer (0.0021), so it is not the first-timers that carry it.

One caution: F0 stopped early at 2,185 rounds here. The same model at 2,878 rounds scored 1.5816 in rounds 15 and 17,
and against that F1's gain is 0.0022. That is still about three times the noise (Test 32).

**Decision:** a walk-forward before production. `WALK_TRACK=yes` puts the inputs into `build_full`, with a speed track
fixed at the leader winning 50%, near the median, so no cut is fitted on the scored months.

## Test 34: the horse book's rules on the dogs (6 Nov 2026, gh topaz run 42180541333, `topaz_round21.py`)

The founder's brief for the horse book ("build a model and betting system like the Fk-model horse book"), tried rule
by rule on the dogs. Set-up: the production model (2,878 rounds) and the standard split, scored on the last quarter.
The dogs have no history of TAB's opens, so GRV's SP stands in for the open, which is the price the horse book bets.

### 1. Distance from BSP (KL divergence; 22,747 races with BSP and GRV's SP on every runner)

| price | KL from BSP | 1st half | 2nd half |
|---|---|---|---|
| our model | 0.0944 | 0.0900 | 0.0987 |
| GRV's SP | 0.0690 | 0.0744 | 0.0637 |

GRV's SP sits closer to BSP than our model does, and has moved closer in the second half (Test 14's August 2026
sharpening). Our model never sees a price, so this is the expected order.

### 2. The lay book at BSP (lay 1 unit; a loser +0.92, a winner -(BSP - 1); no first starters)

| rule | half | lays | winners | A/E vs BSP | return per lay | units laid | units won |
|---|---|---|---|---|---|---|---|
| BSP $15-$40, BSP 1.6x our price (the horse rule) | 1st | 7,965 | 306 | 0.923 | -1.1% | 7,965 | -88.8 |
| BSP $15-$40, BSP 1.6x our price (the horse rule) | 2nd | 8,513 | 331 | 0.936 | -3.8% | 8,513 | -321.0 |
| BSP $15-$40, BSP 1.6x our price (the horse rule) | all | 16,478 | 637 | 0.930 | -2.5% | 16,478 | -409.8 |
| BSP $15-$40, BSP 1.3x our price | 1st | 11,481 | 473 | 0.970 | -4.3% | 11,481 | -498.5 |
| BSP $15-$40, BSP 1.3x our price | 2nd | 11,779 | 475 | 0.953 | -4.6% | 11,779 | -543.6 |
| BSP $15-$40, BSP 1.3x our price | all | 23,260 | 948 | 0.961 | -4.5% | 23,260 | -1,042.1 |
| BSP $15-$40, BSP 2x our price | 1st | 4,530 | 161 | 0.882 | +2.6% | 4,530 | +115.8 |
| BSP $15-$40, BSP 2x our price | 2nd | 5,174 | 189 | 0.912 | -0.7% | 5,174 | -37.9 |
| BSP $15-$40, BSP 2x our price | all | 9,704 | 350 | 0.898 | +0.8% | 9,704 | +77.9 |
| BSP $8-$15, BSP 1.6x our price | 1st | 3,108 | 308 | 1.120 | -19.4% | 3,108 | -603.9 |
| BSP $8-$15, BSP 1.6x our price | 2nd | 3,519 | 319 | 1.019 | -9.4% | 3,519 | -331.6 |
| BSP $8-$15, BSP 1.6x our price | all | 6,627 | 627 | 1.066 | -14.1% | 6,627 | -935.6 |
| BSP $8-$15, BSP 1.3x our price | 1st | 5,948 | 582 | 1.088 | -17.0% | 5,948 | -1,009.8 |
| BSP $8-$15, BSP 1.3x our price | 2nd | 6,230 | 581 | 1.035 | -11.0% | 6,230 | -682.7 |
| BSP $8-$15, BSP 1.3x our price | all | 12,178 | 1,163 | 1.061 | -13.9% | 12,178 | -1,692.5 |

**The lay book does not carry over.**
- The long dogs we rate 1.6x longer than BSP do win less than BSP says (A/E 0.930), but not by enough to pay the
  commission: -2.5%, and a loss in both halves.
- At 2x it is break-even (+0.8%, and the second half loses).
- At $8-$15 the dogs we dislike win MORE than BSP says (1.066), so laying them loses 14%.
- BSP's favourite-longshot bias is small on the dogs (Test 24), and the horse lay book lives on that bias.

### 3. The back book at BSP (1 unit on the BSP favourite, 8% commission)

| rule | half | bets | winners | A/E vs BSP | flat ROI | units staked | units won |
|---|---|---|---|---|---|---|---|
| BSP favourite $4-$7, our price 1.6x BSP (the horse rule) | 1st | 193 | 52 | 1.183 | +11.2% | 193 | +21.6 |
| BSP favourite $4-$7, our price 1.6x BSP (the horse rule) | 2nd | 190 | 36 | 0.827 | -21.1% | 190 | -40.2 |
| BSP favourite $4-$7, our price 1.6x BSP (the horse rule) | all | 383 | 88 | 1.006 | -4.9% | 383 | -18.6 |
| BSP favourite $4-$7, our price 1.3x BSP | 1st | 334 | 87 | 1.140 | +7.4% | 334 | +24.6 |
| BSP favourite $4-$7, our price 1.3x BSP | 2nd | 317 | 64 | 0.882 | -16.1% | 317 | -50.9 |
| BSP favourite $4-$7, our price 1.3x BSP | all | 651 | 151 | 1.014 | -4.0% | 651 | -26.3 |
| BSP favourite $2-$4, our price 1.6x BSP | 1st | 2,163 | 803 | 1.016 | -4.4% | 2,163 | -96.1 |
| BSP favourite $2-$4, our price 1.6x BSP | 2nd | 2,108 | 816 | 1.053 | -0.5% | 2,108 | -11.5 |
| BSP favourite $2-$4, our price 1.6x BSP | all | 4,271 | 1,619 | 1.034 | -2.5% | 4,271 | -107.6 |
| BSP favourite $2-$4, our price 1.3x BSP | 1st | 4,009 | 1,479 | 1.003 | -5.4% | 4,009 | -215.5 |
| BSP favourite $2-$4, our price 1.3x BSP | 2nd | 3,942 | 1,541 | 1.055 | +0.0% | 3,942 | +1.5 |
| BSP favourite $2-$4, our price 1.3x BSP | all | 7,951 | 3,020 | 1.029 | -2.7% | 7,951 | -214.0 |
| BSP favourite $1-$2, our price 1.3x BSP | 1st | 1,376 | 808 | 0.992 | -3.8% | 1,376 | -52.9 |
| BSP favourite $1-$2, our price 1.3x BSP | 2nd | 1,614 | 950 | 0.970 | -6.1% | 1,614 | -98.1 |
| BSP favourite $1-$2, our price 1.3x BSP | all | 2,990 | 1,758 | 0.980 | -5.1% | 2,990 | -151.0 |

**The back book does not carry over either.**
- The $4-$7 favourites are rare on the dogs (383 in 20 months), and the rule's +11.2% first half turns into -21.1%.
- The $2-$4 favourites we rate 1.6x longer than BSP do win 3.4% more than BSP says. That is the same favourite
  under-rating Test 24 found (A/E 1.15 against our model). But 3% is smaller than the commission.

### 4. The order sheet at GRV's SP (blend 0.50 x ours, 0.69 x GRV's, fitted on the early-stopping months)

| rule | half | bets | winners | A/E vs the price | flat ROI | units staked | units won |
|---|---|---|---|---|---|---|---|
| the horse book's order sheet and stake | 1st | 1,889 | 547 | 1.357 | +45.6% | 12,572 | +6,158.3 |
| the horse book's order sheet and stake | 2nd | 1,857 | 460 | 1.227 | +19.1% | 12,791 | +3,359.5 |
| the horse book's order sheet and stake | all | 3,746 | 1,007 | 1.295 | +32.5% | 25,363 | +9,517.7 |
| Test 27's 1.3x rule (x75 Kelly, cap 4) | 1st | 699 | 188 | 1.666 | +71.7% | 1,413 | +1,004.4 |
| Test 27's 1.3x rule (x75 Kelly, cap 4) | 2nd | 703 | 173 | 1.603 | +72.6% | 1,232 | +922.3 |
| Test 27's 1.3x rule (x75 Kelly, cap 4) | all | 1,402 | 361 | 1.635 | +72.1% | 2,645 | +1,926.7 |
| the order sheet, Test 27's stake | 1st | 1,889 | 547 | 1.357 | +45.6% | 2,436 | +1,273.5 |
| the order sheet, Test 27's stake | 2nd | 1,857 | 460 | 1.227 | +19.1% | 1,915 | +834.0 |
| the order sheet, Test 27's stake | all | 3,746 | 1,007 | 1.295 | +32.5% | 4,351 | +2,107.5 |
| Test 27's bets, the horse book's stake | 1st | 699 | 188 | 1.666 | +71.7% | 5,804 | +4,196.9 |
| Test 27's bets, the horse book's stake | 2nd | 703 | 173 | 1.603 | +72.6% | 6,095 | +4,581.2 |
| Test 27's bets, the horse book's stake | all | 1,402 | 361 | 1.635 | +72.1% | 11,898 | +8,778.0 |
| the order sheet, drift guard 1.3x | 1st | 1,393 | 449 | 1.421 | +51.5% | 9,252 | +5,246.6 |
| the order sheet, drift guard 1.3x | 2nd | 1,170 | 368 | 1.397 | +46.0% | 8,064 | +4,461.2 |
| the order sheet, drift guard 1.3x | all | 2,563 | 817 | 1.410 | +49.0% | 17,316 | +9,707.9 |

**The order sheet's selection is looser than the dogs' rule.**
- The horse sheet bets when the blended chance x the price is at least 1.2 (1.15 under $4). The dogs' rule needs 1.3.
- So the sheet finds 2.7x the bets at half the edge: +32.5% flat, against +72.1%.
- Its second half drops to +19.1%; the 1.3x rule holds at +72.6%.
- With the drift guard the sheet holds better (+51.5% and +46.0%).

**The horse stake is the dogs' Kelly at a bigger size.**
- On the 1.3x rule's own bets it returns 73.8% on units staked, against 72.8% for the dogs' x75 Kelly.
- It stakes 4.5x as much (up to 10 units a bet against 4), and wins 4.5x as many units, +4,197 and +4,581 in the two
  halves.
- So the formula is not better or worse, only bigger. How big to bet is a bankroll decision, and it is the founder's.

### 5. Calibration by track (the brief's metro fix)

Our model's A/E over all runners at a track is 1.000 at every track. That is true by construction: each race's chances
add to 1 and each race has one winner, so it tells nothing. The order sheet's bets, track by track, do tell something:

| track | runners | order-sheet bets | their winners | their A/E vs GRV's SP |
|---|---|---|---|---|
| BAL | 19,953 | 422 | 127 | 1.477 |
| BEN | 17,935 | 374 | 107 | 1.451 |
| GEL | 19,055 | 399 | 119 | 1.412 |
| HOR | 9,934 | 241 | 84 | 1.484 |
| HVL | 16,513 | 408 | 90 | 1.171 |
| MEA | 6,697 | 65 | 16 | 1.028 |
| MEP | 8,602 | 144 | 39 | 1.175 |
| SAN | 7,546 | 102 | 20 | 0.836 |
| SAP | 7,624 | 125 | 39 | 1.409 |
| SHP | 18,135 | 324 | 85 | 1.236 |
| SLE | 14,303 | 289 | 70 | 1.198 |
| TRA | 3,438 | 73 | 21 | 1.602 |
| WBL | 17,250 | 399 | 109 | 1.309 |
| WGL | 19,912 | 381 | 81 | 1.061 |

**The metro fix may carry over, but less than it first looked.** Corrected after the track codes were read (run
42189617014): Sandown and The Meadows each race under two codes.
- Sandown is SAN (Sandown Park, since 2013) and SAP (Sandown, since Aug 2014).
- The Meadows is MEA (The Meadows) and MEP (Meadows).
- Cranbourne (CRN) last raced in Jan 2022.

The order sheet's bets by venue:
- **Sandown:** SAN 0.836 on 102 bets, but SAP 1.409 on 125. Together that is about 1.14 (59 winners against about
  52 expected).
- **The Meadows:** MEA 1.028 on 65, MEP 1.175 on 144. Together about 1.13 (55 against about 49).
- **The country tracks:** mostly 1.2 to 1.6, but Warragul is 1.061 and Healesville 1.171.

So the two metro venues sit at the low end, not in a class of their own, and the samples are small. The next step is
the 1.3x rule track by track over the walk-forward's 29 months, before any track gets the lean to the market.

**Decision:** the card keeps the 1.3x rule and its x75 Kelly stake.
- Not taken: the lay book, the back book and the 1.2 edge do not hold on the dogs.
- Still to test: the metro lean at Sandown and The Meadows (all four codes).
- The founder's call: the stake size.

## Test 35: Isolynx tracking, and the checks (6 Nov 2026, gh topaz run 42181292510, `topaz_round18.py`)

GRV switched the key on for Isolynx at 2:25pm on 6 Nov. The pull (run 42158318067) asked for 14,140 dogs and got
96,877 tracked runs of 9,787 dogs, from 20 Oct 2022 to 6 Nov 2026, with no failures. The tracked tracks are The
Meadows, Sandown, Healesville, Traralgon and Cranbourne.

The inputs come from each dog's earlier tracked runs, par-relative by track and distance (`topaz_round6.isolynx_features`,
15 inputs):
- the jump, 50 m, 100 m and last 100 m times
- rail distance, speed at 100 m and top speed

A tracked run before the race exists for 23% of all runners since 2013, and for 68% in the scored quarter.

**A check** (`greyhound.isolynx.trouble`) is a 50 m section 1 m/s slower than the two either side, or 2+ places lost
in one section, between the first and the last 100 m. The check inputs: checked in its last tracked run, the dip,
places lost, and the share checked in its last 5. 53% of tracked runs count as checked, so the threshold is loose
(see below).

The production inputs and the standard split; 22,747 scored races with BSP (BSP 1.4839).

| lead model | one-leader races | its top pick led | 1st half | 2nd half |
|---|---|---|---|---|
| without Isolynx | 22,463 | 40.4% | 40.1% | 40.7% |
| with Isolynx | 22,463 | 40.3% | 39.9% | 40.5% |

| row | inputs | rounds | log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|
| F0 the production model, no Isolynx | 161 | 2878 | 1.5816 | +0.0977 | +0.0907 | +0.1039 |
| **F1 + Isolynx in the win model** | 176 | 5499 | **1.5777** | **+0.0938** | **+0.0860** | **+0.1007** |
| F2 + Isolynx in the lead model too | 176 | 4040 | 1.5788 | +0.0949 | +0.0874 | +0.1016 |
| **F3 F2 + the checks** | 180 | 5984 | **1.5775** | **+0.0936** | **+0.0865** | **+0.1000** |

(The split by tracked and other tracks failed: the script matched track names against track codes. It is fixed for
the next run.)

| last tracked run | runners | wins | A/E vs F2 | A/E vs F3 | A/E vs BSP | A/E vs GRV's SP |
|---|---|---|---|---|---|---|
| checked | 50,749 | 7,363 | 1.027 | 1.023 | 1.008 | 1.016 |
| not checked | 58,963 | 8,262 | 0.959 | 0.961 | 1.000 | 0.997 |
| checked, 3+ places lost | 3,303 | 492 | 1.009 | 1.004 | 0.992 | 1.016 |
| no tracked run before | 50,366 | 7,122 | 1.023 | 1.025 | 0.993 | 0.988 |

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4):

| row | guard | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|---|---|
| F0 | none | 1st | 699 | 188 | 1.666 | +71.7% | 1,413 | +71.1% | +1,004 |
| F0 | none | 2nd | 703 | 173 | 1.603 | +72.6% | 1,232 | +74.9% | +922 |
| F0 | none | all | 1,402 | 361 | 1.635 | +72.1% | 2,645 | +72.8% | +1,927 |
| F0 | drift under 1.3x | 1st | 481 | 152 | 1.808 | +91.1% | 1,084 | +87.5% | +949 |
| F0 | drift under 1.3x | 2nd | 407 | 133 | 1.904 | +116.1% | 812 | +109.3% | +888 |
| F0 | drift under 1.3x | all | 888 | 285 | 1.852 | +102.6% | 1,897 | +96.8% | +1,837 |
| F1 | none | 1st | 984 | 247 | 1.573 | +63.3% | 1,963 | +66.6% | +1,307 |
| F1 | none | 2nd | 1,040 | 225 | 1.440 | +51.2% | 1,801 | +59.7% | +1,074 |
| F1 | none | all | 2,024 | 472 | 1.507 | +57.1% | 3,764 | +63.3% | +2,381 |
| F1 | drift under 1.3x | 1st | 680 | 205 | 1.760 | +88.4% | 1,489 | +84.6% | +1,259 |
| F1 | drift under 1.3x | 2nd | 620 | 172 | 1.656 | +88.1% | 1,195 | +85.3% | +1,019 |
| F1 | drift under 1.3x | all | 1,300 | 377 | 1.711 | +88.3% | 2,684 | +84.9% | +2,278 |
| F2 | none | 1st | 976 | 239 | 1.527 | +59.8% | 1,934 | +60.9% | +1,178 |
| F2 | none | 2nd | 1,027 | 216 | 1.411 | +48.6% | 1,769 | +59.3% | +1,049 |
| F2 | none | all | 2,003 | 455 | 1.469 | +54.0% | 3,703 | +60.1% | +2,227 |
| F2 | drift under 1.3x | 1st | 680 | 200 | 1.717 | +86.5% | 1,479 | +81.5% | +1,205 |
| F2 | drift under 1.3x | 2nd | 600 | 168 | 1.689 | +92.9% | 1,164 | +89.4% | +1,040 |
| F2 | drift under 1.3x | all | 1,280 | 368 | 1.704 | +89.5% | 2,643 | +85.0% | +2,246 |
| F3 | none | 1st | 1,028 | 261 | 1.597 | +66.6% | 2,013 | +68.0% | +1,368 |
| F3 | none | 2nd | 1,048 | 227 | 1.443 | +51.2% | 1,834 | +62.4% | +1,144 |
| F3 | none | all | 2,076 | 488 | 1.521 | +58.8% | 3,847 | +65.3% | +2,512 |
| F3 | drift under 1.3x | 1st | 717 | 216 | 1.751 | +90.2% | 1,542 | +84.5% | +1,304 |
| F3 | drift under 1.3x | 2nd | 626 | 175 | 1.681 | +88.1% | 1,219 | +90.9% | +1,108 |
| F3 | drift under 1.3x | all | 1,343 | 391 | 1.719 | +89.2% | 2,762 | +87.3% | +2,412 |

**Isolynx in the win model is the biggest single step since GRV's rating.**
- F1 is 0.0039 closer to BSP (+0.0938 against +0.0977), and closer in both halves (0.0047 and 0.0032). The F0 here
  is the same 2,878-round fit as rounds 15 and 17, so the comparison is clean, and the gain is about five times the
  noise.
- For scale, GRV's rating was worth 0.0068 in the walk-forward (Test 28).
- This is with tracking for only 23% of the training rows: tracking starts in Oct 2022 and the fit runs from 2013.

**Isolynx does not help the lead model.** Its top pick led 40.3% of the time, against 40.4% without, and putting
tracking into the lead model (F2) is worse than leaving it out (F1). The lead model already has the first-split
ratings, and the tracking's jump and 50 m times add nothing to who leads.

**The checks add a little more** (F3, 0.0013 on F2). They also show something the market prices and we did not:
- Dogs checked in their last tracked run win 2.7% more than our model says, and dogs with a clean last run win 4.1%
  less.
- BSP has both right (1.008 and 1.000).
- So the market knows a dog had trouble last start, and our model did not.
- F3 barely moves the A/E (1.023 / 0.961), most likely because the checks exist only from Oct 2022 and most of the fit
  is older.
- The threshold is too loose to be a "check" in the founder's sense: 53% of runs pass it, and the tighter "3+ places
  lost" group is close to right already (1.009). The A/E split is real either way.

**In the 1.3x rule, Isolynx brings more bets at a lower edge, and more units in both halves.**
- With the drift guard: F1 +1,259 and +1,019 against F0's +949 and +888, at a Kelly ROI of 84.9% against 96.8%.
- F3 makes the most: +2,412 units at 87.3%.
- This is the Test 31 pattern again: every gain in the price brings more disagreements with the SP, each a little
  smaller.

**Decision:** Isolynx goes into the win model and the checks with it (F3), not into the lead model. That needs:
1. a walk-forward with it, against Test 27's +0.0888
2. the nightly price run pulling each card dog's tracking first. That is a day's runners, about 600 calls at 72 a
   minute, about 9 minutes, and the weekly train re-pulling the dogs that ran that week.

Until both are built and the walk-forward agrees, the card runs as it is. Next for the checks: a stricter threshold,
and fitting only on 2022 on, where the checks exist.

## Test 36: five seeds, and the 1.3x rule track by track (6 Nov 2026, gh topaz run 42184462496, `topaz_round22.py`)

Two items from the founder's horse brief ("LightGBM, 5 seeds averaged"; "Metro fix"), on the production inputs and the
standard split, scored on 22,747 races with BSP (BSP 1.4839).

### 1. Five seeds (each early-stopped: 2,878, 3,396, 4,819, 4,804 and 5,058 rounds)

| model | log loss | gap to BSP | 1st half | 2nd half |
|---|---|---|---|---|
| seed 1 alone (the weekly train's seed) | 1.5816 | +0.0977 | +0.0907 | +0.1039 |
| seed 2 alone | 1.5803 | +0.0964 | +0.0902 | +0.1020 |
| seed 3 alone | 1.5802 | +0.0963 | +0.0898 | +0.1022 |
| seed 4 alone | 1.5800 | +0.0961 | +0.0889 | +0.1025 |
| seed 5 alone | 1.5799 | +0.0960 | +0.0890 | +0.1023 |
| **the five averaged** | **1.5791** | **+0.0952** | **+0.0884** | **+0.1013** |

**Five seeds help, and the spread of single seeds measures the noise.**
- The five averaged are 0.0013 better than a typical single seed (1.5804), and better in both halves.
- Seed 1, the one every test so far has used, is the worst of the five: it stopped earliest, at 2,878 rounds.
- So a single seed moves the score by up to 0.0017. That is the noise to hold every one-split result against.
- The tests that cleared it:
  - Isolynx's F1 (1.5777) beats the best single seed by 0.0022.
  - Track character's F1 (1.5794, Test 33) and the half-weight label's L2 (1.5797, Test 32) sit within the seed
    spread of the other seeds. Their gains over seed 1 may be partly seed luck.
  - The walk-forwards running now decide those two.

### 2. The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4)

| rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|---|
| one seed, every track (0.50 / 0.69) | 1st | 699 | 188 | 1.666 | +71.7% | 1,413 | +71.1% | +1,004 |
| one seed, every track (0.50 / 0.69) | 2nd | 703 | 173 | 1.603 | +72.6% | 1,232 | +74.9% | +922 |
| one seed, every track (0.50 / 0.69) | all | 1,402 | 361 | 1.635 | +72.1% | 2,645 | +72.8% | +1,927 |
| five seeds, every track (0.51 / 0.68) | 1st | 754 | 197 | 1.597 | +64.6% | 1,558 | +69.0% | +1,075 |
| five seeds, every track (0.51 / 0.68) | 2nd | 748 | 181 | 1.582 | +66.3% | 1,316 | +75.8% | +998 |
| five seeds, every track (0.51 / 0.68) | all | 1,502 | 378 | 1.590 | +65.5% | 2,873 | +72.1% | +2,072 |
| five seeds, SAN and MEA | 1st | 18 | 2 | 0.668 | -38.9% | 38 | -37.9% | -14 |
| five seeds, SAN and MEA | 2nd | 22 | 7 | 1.753 | +93.6% | 40 | +69.2% | +27 |
| five seeds, SAN and MEA | all | 40 | 9 | 1.288 | +34.0% | 77 | +16.8% | +13 |
| five seeds, every other track | 1st | 736 | 195 | 1.620 | +67.2% | 1,520 | +71.6% | +1,089 |
| five seeds, every other track | 2nd | 726 | 174 | 1.575 | +65.5% | 1,276 | +76.0% | +970 |
| five seeds, every other track | all | 1,462 | 369 | 1.599 | +66.3% | 2,796 | +73.7% | +2,059 |

This run's "metro" was SAN and MEA alone. It ran before the track codes showed that Sandown and The Meadows each race
under two codes, so SAP and MEP sit in "every other track"; the table below has all four.

| track (five seeds) | bets | winners | A/E | flat ROI | Kelly ROI | units won |
|---|---|---|---|---|---|---|
| GEL Geelong | 158 | 55 | 2.082 | +123.5% | +123.1% | +401 |
| HOR Horsham | 95 | 28 | 1.831 | +90.1% | +123.4% | +238 |
| BAL Ballarat | 194 | 53 | 1.736 | +84.2% | +94.2% | +367 |
| SLE Sale | 130 | 36 | 1.709 | +71.8% | +72.6% | +189 |
| BEN Bendigo | 144 | 36 | 1.704 | +91.0% | +74.0% | +187 |
| SAP Sandown | 49 | 13 | 1.770 | +73.1% | +101.5% | +86 |
| SHP Shepparton | 100 | 26 | 1.610 | +53.0% | +76.7% | +140 |
| MEP Meadows | 53 | 13 | 1.567 | +36.2% | +74.7% | +68 |
| WBL Warrnambool | 168 | 41 | 1.441 | +46.8% | +43.0% | +145 |
| WGL Warragul | 162 | 32 | 1.307 | +61.7% | +48.2% | +151 |
| TRA Traralgon | 35 | 6 | 1.291 | +37.7% | +14.3% | +8 |
| **HVL Healesville** | **174** | **30** | **1.111** | **+1.0%** | **+25.2%** | **+77** |
| SAN Sandown Park | 22 | 3 | 0.723 | -48.2% | -38.5% | -18 |
| MEA The Meadows | 18 | 6 | (fewer than 20 bets, not listed) | | | |

The metro lean (five seeds):

| rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|---|
| the blend refitted on SAN and MEA races (0.40 / 0.81) | 1st | 740 | 195 | 1.610 | +66.3% | 1,530 | +70.5% | +1,079 |
| the blend refitted on SAN and MEA races (0.40 / 0.81) | 2nd | 729 | 175 | 1.575 | +65.3% | 1,281 | +75.9% | +973 |
| the blend refitted on SAN and MEA races (0.40 / 0.81) | all | 1,469 | 370 | 1.593 | +65.8% | 2,811 | +73.0% | +2,052 |
| SAN and MEA left out | 1st | 736 | 195 | 1.620 | +67.2% | 1,520 | +71.6% | +1,089 |
| SAN and MEA left out | 2nd | 726 | 174 | 1.575 | +65.5% | 1,276 | +76.0% | +970 |
| SAN and MEA left out | all | 1,462 | 369 | 1.599 | +66.3% | 2,796 | +73.7% | +2,059 |

**The metro lean is not needed.**
- The rule bets rarely at the metro tracks: 142 of 1,502 bets across all four codes.
- The blend refitted on metro races does lean to the market (0.40 / 0.81 against 0.51 / 0.68), but it changes the
  units by 20 either way.
- Taken whole, Sandown (SAN and SAP: 71 bets, 16 winners) and The Meadows (MEA and MEP: 71 bets, 19 winners) both make
  money. Only SAN on its own (22 bets) loses, and 22 bets is too few to call.

**Healesville is the weak track.**
- It carries the second-most bets (174), with the lowest A/E of any track with real numbers (1.111). Flat ROI is
  +1.0% and Kelly ROI +25%, against 43-123% at the country tracks.
- It is the one Victorian track Test 33 found the leader wins least at (43%), and the order sheet's bets were lower
  there too (Test 34: 1.171).
- The founder asked about straight tracks: Healesville is where the dogs' racing shape is most different, and where our
  edge is thinnest.
- One split is not a rule. The walk-forward's 29 months by track decide whether Healesville gets a lean or is left off.

**Decision:**
- Five seeds go into the weekly train once the code saves and loads five boosters. Not tonight: tonight's card stays
  on the saved single model.
- No metro lean.
- Healesville goes to the walk-forward check.

## Test 37: the walk-forward, the 1.3x rule on the ensemble (6 Nov 2026, gh topaz run 42164447871, `topaz_walk.py`, `WALK_RULE_ENSEMBLE=yes`)

Test 31's open item: on the standard split, the ensemble (the BSP-chance model and its winners twin) made the 1.3x
rule bet 80-90% more often at a lower ROI. This is the same question month by month, with the rule's blend refitted on
the six months before each month, and the production inputs as Test 27.

**The run is short.** Five jobs shared the runners, and the walk-forward's time guard stopped refitting after June
2026. So it covers 25 months (June 2024 to June 2026), not Test 27's 29, and the four months the SP sharpened most
(July to October 2026) are not in it. Over those 25 months, on the 19,332 BSP-matched races, the gap to BSP is
+0.0862. That is not comparable with Test 27's +0.0888 over a different span. The model and the ensemble below are
scored over the same 25 months, so the comparison between them is fair.

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4, no commission):

| ours | rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won | worst drawdown | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| the model (the card) | no guard | 1st | 1,100 | 244 | 1.404 | +46.8% | 2,229 | +54.6% | +1,216 | 59 | 12 of 13 |
| the model (the card) | no guard | 2nd | 1,103 | 286 | 1.695 | +72.7% | 2,052 | +83.8% | +1,720 | 38 | 13 of 13 |
| the model (the card) | no guard | all | 2,203 | 530 | 1.547 | +59.8% | 4,281 | +68.6% | +2,936 | 59 | 24 of 25 |
| the model (the card) | drift guard 1.3x | 1st | 738 | 194 | 1.528 | +64.2% | 1,649 | +70.4% | +1,161 | 42 | 13 of 13 |
| the model (the card) | drift guard 1.3x | 2nd | 738 | 235 | 1.921 | +106.6% | 1,499 | +113.1% | +1,695 | 26 | 13 of 13 |
| the model (the card) | drift guard 1.3x | all | 1,476 | 429 | 1.721 | +85.4% | 3,148 | +90.7% | +2,856 | 42 | 25 of 25 |
| the ensemble | no guard | 1st | 1,867 | 392 | 1.428 | +49.0% | 3,481 | +54.4% | +1,894 | 65 | 12 of 12 |
| the ensemble | no guard | 2nd | 1,874 | 419 | 1.525 | +54.9% | 3,406 | +66.2% | +2,254 | 63 | 13 of 14 |
| the ensemble | no guard | all | 3,741 | 811 | 1.476 | +51.9% | 6,887 | +60.2% | +4,148 | 65 | 25 of 25 |
| the ensemble | drift guard 1.3x | 1st | 1,215 | 307 | 1.573 | +69.7% | 2,474 | +69.5% | +1,720 | 51 | 12 of 12 |
| the ensemble | drift guard 1.3x | 2nd | 1,217 | 343 | 1.766 | +86.8% | 2,396 | +95.2% | +2,281 | 42 | 13 of 14 |
| the ensemble | drift guard 1.3x | all | 2,432 | 650 | 1.669 | +78.2% | 4,871 | +82.2% | +4,001 | 51 | 25 of 25 |

Blend weights refitted each month: the model 0.48-0.64 with the SP 0.55-0.68; the ensemble 0.50-0.67 with the SP
0.49-0.64. On the whole scored span, the model scored 1.6138, the ensemble 1.5981 and GRV's SP 1.6118.

**The walk-forward confirms Test 31, month by month.** With the drift guard, the ensemble:
- bets 65% more often (2,432 against 1,476)
- wins 40% more units (+4,001 against +2,856)
- wins more in both halves (+1,720 against +1,161, and +2,281 against +1,695)
- is in profit in all 25 months
- does it at a lower Kelly ROI (82.2% against 90.7%) and a deeper worst drawdown (51 units against 42)

It is the same trade as before, more money at a slightly thinner edge, now holding in every month and both halves.
Over the whole span the ensemble also scores better than GRV's SP (1.5981 against 1.6118); the model alone does not
(1.6138).

**Decision:** the founder's call.
- The case for switching the card's rule to the ensemble is now as strong as the case for the drift guard was.
- What it needs: the weekly train fits and saves the winners twin beside the model, the nightly price run prices both,
  and the card's rule blends the ensemble with GRV's price.
- The cost: about 65% more bets a night at TAB, so more account attention.

## Test 38: the walk-forward, the half-weight label (6 Nov 2026, gh topaz run 42171022820, `topaz_walk.py`, `WALK_SP_WEIGHT=0.5`)

Test 32's open item: on one split, training the BSP-chance model with the races that lack a BSP on every runner (whose
label is GRV's SP chance in whole or part) at half weight beat the full label by 0.0026, in both halves. This is the
same question month by month, with everything else as Test 37 (the production inputs, the ensemble rule switched on).

The run stopped at the same place as Test 37 (the time guard, June 2026), so the two cover the same 25 months and
compare like for like.

| scored quarter | Test 37 (full weight) | half weight |
|---|---|---|
| all 21,991 races: the model | 1.6138 | **1.6111** |
| all 21,991 races: the ensemble | 1.5981 | **1.5970** |
| all 21,991 races: GRV's SP | 1.6118 | 1.6118 |
| the 19,332 BSP-matched races: the model | 1.5771 | **1.5755** |
| the 19,332 BSP-matched races: BSP | 1.4909 | 1.4909 |
| **gap to BSP** | +0.0862 | **+0.0846** |

Month by month, the half-weight gap is smaller in 21 of the 31 scored months. It is larger in 2023-12, 2024-05,
2024-08, 2024-11, 2025-03, 2025-04, 2025-09, 2026-03, 2026-04 and 2026-05.

With the half weight the model alone now scores better than GRV's SP on the whole span (1.6111 against 1.6118), which
at full weight it did not.

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4, no commission), the model as the card uses it. Blend
weights refitted each month: ours 0.49-0.65, the SP 0.53-0.67.

| label | rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won | worst drawdown | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full (Test 37) | no guard | 1st | 1,100 | 244 | 1.404 | +46.8% | 2,229 | +54.6% | +1,216 | 59 | 12 of 13 |
| full (Test 37) | no guard | 2nd | 1,103 | 286 | 1.695 | +72.7% | 2,052 | +83.8% | +1,720 | 38 | 13 of 13 |
| full (Test 37) | no guard | all | 2,203 | 530 | 1.547 | +59.8% | 4,281 | +68.6% | +2,936 | 59 | 24 of 25 |
| **half** | no guard | 1st | 1,208 | 272 | 1.445 | +50.7% | 2,401 | +55.4% | +1,329 | 64 | 13 of 13 |
| **half** | no guard | 2nd | 1,211 | 310 | 1.675 | +72.9% | 2,290 | +86.6% | +1,982 | 45 | 13 of 13 |
| **half** | no guard | all | 2,419 | 582 | 1.559 | +61.8% | 4,690 | +70.6% | +3,311 | 64 | 25 of 25 |
| full (Test 37) | drift guard 1.3x | 1st | 738 | 194 | 1.528 | +64.2% | 1,649 | +70.4% | +1,161 | 42 | 13 of 13 |
| full (Test 37) | drift guard 1.3x | 2nd | 738 | 235 | 1.921 | +106.6% | 1,499 | +113.1% | +1,695 | 26 | 13 of 13 |
| full (Test 37) | drift guard 1.3x | all | 1,476 | 429 | 1.721 | +85.4% | 3,148 | +90.7% | +2,856 | 42 | 25 of 25 |
| **half** | drift guard 1.3x | 1st | 816 | 216 | 1.551 | +66.2% | 1,798 | +68.1% | +1,224 | 60 | 12 of 13 |
| **half** | drift guard 1.3x | 2nd | 818 | 255 | 1.885 | +107.6% | 1,675 | +113.7% | +1,905 | 51 | 13 of 13 |
| **half** | drift guard 1.3x | all | 1,634 | 471 | 1.716 | +87.0% | 3,473 | +90.1% | +3,130 | 60 | 24 of 25 |

With the drift guard (the card's rule), the half weight:
- bets 11% more often (1,634 against 1,476)
- wins 10% more units (+3,130 against +2,856), and more in both halves (+1,224 against +1,161, +1,905 against +1,695)
- at the same edge: flat ROI +87.0% against +85.4%, Kelly ROI 90.1% against 90.7%, A/E 1.716 against 1.721
- with a deeper worst drawdown (60 units against 42) and one losing month (24 of 25 in profit against 25 of 25)

Without the guard it is better on every line except the drawdown (64 against 59).

The sequential rule at GRV's SP (each month's rule chosen on the six months before) did +63.9% flat on 1,713 bets, A/E
1.630, 24 of 25 months in profit (1st half +53.3%, 2nd +74.3%), against +49.0% at full weight.

At BSP with 8% commission there is still nothing. The blend gives our model a weight of -0.09 to 0.08 against BSP's
0.93 to 1.07, so the 1.3x rule at BSP made 5 bets in 25 months. The sequential rule at BSP lost 3.1% flat on 3,178 bets
(A/E 1.016, 12 of 25 months in profit; 1st half -9.0%, 2nd +2.6%). Beating BSP is the job of rounds 23, 24 and 25
(`topaz_round23.py` to `topaz_round25.py`), written up as they finish.

**The walk-forward confirms Test 32.** The half weight is closer to BSP over the whole span and in two months out of
three, and the card's rule bets a little more at the same edge. The deeper drawdown is the cost of the extra bets, and
18 extra units of drawdown against 274 extra units won is a fair trade.

**Decision:** in production. `WALK_SP_WEIGHT=0.5` goes into the weekly train (gh-topaz-nightly.yml). It takes effect at
Sunday's train; the nightly cards until then use the model saved last Sunday. The price run exports it too, so its
fallback fit (when no saved model is found) trains the same way.

## Test 39: can we beat BSP? The blend, with Isolynx and the checks (6 Nov 2026, gh topaz run 42200167984, `topaz_round23.py`)

The founder asked: "It would be nice to beat BSP, do we have any edges with that?" In every blend of our price with BSP
so far, ours has got a weight near zero, so once BSP is known the model adds nothing. Isolynx and the checks (Test 35)
are the first inputs BSP might not fully hold, so this blends both models with BSP. The blend is fitted on the
early-stopping months and scored on the last quarter's 22,747 races with a BSP on every runner. BSP alone scores 1.4839
(1st half 1.4981, 2nd 1.4699).

| model | rounds | weights (ours / BSP) | ours alone | blend with BSP | blend less BSP | 1st half | 2nd half |
|---|---|---|---|---|---|---|---|
| P the production model | 4,040 | -0.065 / 1.055 | 1.5809 | 1.4840 | +0.0001 | +0.0002 | -0.0001 |
| I + Isolynx and the checks | 2,352 | -0.050 / 1.044 | 1.5795 | 1.4840 | +0.0001 | +0.0003 | -0.0001 |

The rule at BSP (8% commission on winnings, our price $2-$15, Kelly x75 cap 4), back when BSP is at least r times the
blended price:

| model | r | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won |
|---|---|---|---|---|---|---|---|---|---|
| P | 1.1x | 1st | 42 | 9 | 1.349 | +16.4% | 47 | +70.1% | +33 |
| P | 1.1x | 2nd | 77 | 14 | 1.040 | -9.7% | 26 | -7.2% | -2 |
| P | 1.1x | all | 119 | 23 | 1.143 | -0.5% | 73 | +42.8% | +31 |
| P | 1.2x | 1st | 8 | 2 | 2.197 | +70.7% | 21 | +145.5% | +30 |
| P | 1.2x | 2nd | 1 | 0 | 0.000 | -100.0% | 1 | -100.0% | -1 |
| P | 1.2x | all | 9 | 2 | 1.938 | +51.7% | 21 | +136.2% | +29 |
| P | 1.3x | 1st | 4 | 1 | 3.041 | +135.0% | 12 | +189.8% | +22 |
| P | 1.3x | 2nd | 0 | | | | | | |
| P | 1.3x | all | 4 | 1 | 3.041 | +135.0% | 12 | +189.8% | +22 |
| I | 1.1x | 1st | 33 | 6 | 1.138 | -17.1% | 48 | +61.3% | +29 |
| I | 1.1x | 2nd | 35 | 6 | 1.141 | +1.4% | 12 | -8.3% | -1 |
| I | 1.1x | all | 68 | 12 | 1.139 | -7.6% | 60 | +47.1% | +28 |
| I | 1.2x | 1st | 9 | 2 | 1.648 | +51.7% | 25 | +109.0% | +27 |
| I | 1.2x | 2nd | 0 | | | | | | |
| I | 1.2x | all | 9 | 2 | 1.648 | +51.7% | 25 | +109.0% | +27 |
| I | 1.3x | 1st | 5 | 1 | 1.583 | +88.0% | 16 | +119.0% | +19 |
| I | 1.3x | 2nd | 0 | | | | | | |
| I | 1.3x | all | 5 | 1 | 1.583 | +88.0% | 16 | +119.0% | +19 |

**No.** Once BSP is in the blend, both models get a slightly negative weight, so BSP already holds everything they know,
the tracking and the checks included. The blend is 0.0001 worse than BSP alone. The rule finds almost nothing to bet:
119 bets in the quarter at 1.1x, and four at 1.3x, too few to read anything into.

On its own, I is 0.0014 better than P (1.5795 against 1.5809). That is in Test 35's direction but smaller than its
0.0039, and within one seed's noise (Test 36: 0.0017). On these races the gap to BSP is +0.0970 for P and +0.0956 for I.

**Decision:** nothing to bet at BSP. The win model's job is still the TAB prices before the off, where Tests 27 and 38
show the edge.

## Test 40: a rule search at BSP, chosen on old months (6 Nov 2026, gh topaz run 42200450285, `topaz_round24.py`)

The founder asked: "Surely we could find rules with our markets to beat BSP." Test 39 blended our price with BSP and
found nothing. This test asks the narrower question: is there a kind of runner where BSP is reliably wrong, in the
direction our model points?

A rule is three choices:
- a segment: all runners, backing up within 4 days, first time at the track, checked in the last tracked run, clean in
  the last tracked run, boxes 1-2, boxes 7-8, or first starters
- a BSP band: $1.50-$3, $3-$5, $5-$8, $8-$15 or $15-$30
- a side and an edge: back at BSP when BSP is at least r times our price, or lay at BSP when BSP is at most our price
  divided by r, with r = 1.1, 1.3 or 1.6

Stakes are flat, 1 unit, with 8% commission on winnings. The model is I from Test 39 (2,352 rounds, 180 inputs). Its
prices on the early-stopping months (6 Dec 2023 to 5 Jun 2024, never trained on) choose the rules. A rule is chosen
when it had at least 200 bets and a profit there. The scored quarter then tests each chosen rule once, in both halves.

137 rules had 200 or more bets on the early-stopping months, and 30 of them made a profit there. Those 30 on the scored
quarter:

| rule | early-stopping months: bets, ROI | 1st half: bets, ROI | 2nd half: bets, ROI | all: bets, winners, A/E vs BSP, ROI, units |
|---|---|---|---|---|
| back backing up within 4 days, BSP $15-$30, BSP >= 1.6x ours | 339, +41.7% | 850, +18.2% | 1,013, +4.5% | 1,863, 102, 1.145, +10.7%, +200 **both halves** |
| back backing up within 4 days, BSP $15-$30, BSP >= 1.3x ours | 485, +36.2% | 1,282, +13.6% | 1,410, +1.0% | 2,692, 143, 1.102, +7.0%, +188 **both halves** |
| back backing up within 4 days, BSP $15-$30, BSP >= 1.1x ours | 614, +26.0% | 1,634, +9.0% | 1,745, -4.6% | 3,379, 174, 1.059, +1.9%, +65 |
| back boxes 1-2, BSP $15-$30, BSP >= 1.6x ours | 534, +20.5% | 1,488, -20.9% | 1,643, -5.6% | 3,131, 142, 0.940, -12.8%, -402 |
| back checked last tracked run, BSP $5-$8, BSP >= 1.3x ours | 425, +17.9% | 758, -8.2% | 775, +4.6% | 1,533, 254, 1.054, -1.7%, -27 |
| lay clean last tracked run, BSP $5-$8, BSP <= ours / 1.3 | 344, +16.6% | 1,236, -13.7% | 1,452, -1.3% | 2,688, 435, 1.002, -7.0%, -188 |
| back boxes 1-2, BSP $15-$30, BSP >= 1.3x ours | 808, +16.4% | 2,158, -18.2% | 2,259, -11.4% | 4,417, 197, 0.916, -14.7%, -651 |
| lay all runners, BSP $15-$30, BSP <= ours / 1.6 | 300, +15.0% | 834, -3.7% | 743, -16.2% | 1,577, 85, 1.045, -9.6%, -151 |
| lay clean last tracked run, BSP $5-$8, BSP <= ours / 1.1 | 532, +14.6% | 1,934, -7.4% | 2,215, -5.4% | 4,149, 667, 0.995, -6.3%, -263 |
| back all runners, BSP $5-$8, BSP >= 1.6x ours | 367, +12.7% | 921, +0.9% | 1,180, -17.5% | 2,101, 318, 0.969, -9.4%, -198 |
| back boxes 7-8, BSP $15-$30, BSP >= 1.6x ours | 589, +10.7% | 1,376, +4.5% | 1,555, +3.6% | 2,931, 152, 1.092, +4.0%, +117 **both halves** |
| back boxes 1-2, BSP $15-$30, BSP >= 1.1x ours | 995, +10.2% | 2,645, -18.7% | 2,667, -10.3% | 5,312, 240, 0.924, -14.5%, -769 |
| back clean last tracked run, BSP $8-$15, BSP >= 1.6x ours | 274, +9.6% | 1,307, -10.8% | 1,589, -4.2% | 2,896, 257, 0.987, -7.2%, -208 |
| back backing up within 4 days, BSP $8-$15, BSP >= 1.6x ours | 211, +8.5% | 467, +16.9% | 570, -5.3% | 1,037, 104, 1.116, +4.7%, +49 |
| lay backing up within 4 days, BSP $1.5-$3, BSP <= ours / 1.1 | 347, +8.1% | 867, -4.2% | 925, -1.7% | 1,792, 803, 0.986, -2.9%, -52 |
| back boxes 7-8, BSP $5-$8, BSP >= 1.3x ours | 240, +7.8% | 543, -18.2% | 705, -16.1% | 1,248, 176, 0.891, -17.1%, -213 |
| back boxes 1-2, BSP $8-$15, BSP >= 1.6x ours | 386, +7.4% | 995, +5.6% | 1,095, +16.9% | 2,090, 225, 1.182, +11.5%, +241 **both halves** |
| back clean last tracked run, BSP $5-$8, BSP >= 1.3x ours | 228, +6.8% | 1,063, -4.1% | 1,222, -13.2% | 2,285, 346, 0.963, -9.0%, -205 |
| back boxes 7-8, BSP $15-$30, BSP >= 1.3x ours | 895, +6.1% | 2,091, +1.8% | 2,225, -2.1% | 4,316, 218, 1.051, -0.2%, -8 |
| lay backing up within 4 days, BSP $1.5-$3, BSP <= ours / 1.3 | 230, +6.1% | 586, +0.1% | 635, +1.5% | 1,221, 526, 0.951, +0.8%, +10 **both halves** |
| back checked last tracked run, BSP $5-$8, BSP >= 1.1x ours | 719, +5.9% | 1,337, -5.4% | 1,385, -3.2% | 2,722, 442, 1.023, -4.3%, -118 |
| back boxes 1-2, BSP $5-$8, BSP >= 1.3x ours | 348, +5.8% | 921, -8.0% | 973, -3.3% | 1,894, 301, 1.008, -5.6%, -105 |
| lay first time at the track, BSP $5-$8, BSP <= ours / 1.1 | 351, +5.7% | 732, -7.5% | 684, +4.6% | 1,416, 222, 0.969, -1.7%, -24 |
| back all runners, BSP $5-$8, BSP >= 1.3x ours | 1,012, +4.2% | 2,595, -4.7% | 2,791, -8.2% | 5,386, 847, 0.999, -6.5%, -350 |
| lay first time at the track, BSP $5-$8, BSP <= ours / 1.3 | 241, +3.1% | 503, -9.9% | 466, -1.2% | 969, 158, 1.007, -5.7%, -56 |
| lay boxes 1-2, BSP $5-$8, BSP <= ours / 1.3 | 416, +1.8% | 1,036, -24.5% | 1,007, +14.3% | 2,043, 329, 0.993, -5.4%, -110 |
| lay checked last tracked run, BSP $8-$15, BSP <= ours / 1.1 | 822, +1.5% | 1,942, -0.6% | 1,734, -22.3% | 3,676, 363, 1.039, -10.8%, -398 |
| back boxes 7-8, BSP $5-$8, BSP >= 1.1x ours | 412, +0.8% | 1,006, -19.4% | 1,218, -18.1% | 2,224, 311, 0.880, -18.7%, -416 |
| back backing up within 4 days, BSP $5-$8, BSP >= 1.1x ours | 261, +0.2% | 656, +1.7% | 765, -12.6% | 1,421, 227, 1.010, -6.0%, -85 |
| back boxes 7-8, BSP $15-$30, BSP >= 1.1x ours | 1,120, +0.2% | 2,638, +2.4% | 2,748, -5.3% | 5,386, 272, 1.043, -1.5%, -83 |

**5 of the 30 chosen rules made a profit in both halves of the scored quarter.** That is a little more than luck,
not enough to call an edge:
- Two of the five are the same rule at two edges (backing up within 4 days, $15-$30, at 1.6x and 1.3x), so there are
  four distinct results, and one of them (the favourite lay) made +0.8%.
- A rule with no edge before commission loses about 7% at BSP once commission is taken. At $15-$30, with about a
  thousand bets a half, a half's ROI moves by about 14% either way by chance alone. So a zero-edge longshot rule is in
  profit in both halves about one time in ten, and a $5-$8 rule about one time in 25. Ten of the 30 are $15-$30
  rules, four are $8-$15 and 16 are $5-$8 or shorter, so luck alone gives about two.
- The 30 as a whole lost: 23 of them lost over the quarter, some heavily. Back boxes 1-2 at $15-$30 lost 13% to 15%
  at all three edges, after making 10% to 20% on the early-stopping months.

Two rules are worth watching:
- **Back boxes 1-2 at BSP $8-$15 when BSP is at least 1.6x our price:** 2,090 bets, 225 winners against 190 BSP
  expected (A/E 1.182), +11.5% after commission, +241 units. The 1st half made +5.6% and the 2nd +16.9%. The winners
  excess is about 2.5 standard errors. It is the strongest out-of-sample result in the table, but it was one of 30
  scored, and its neighbour at $15-$30 lost in both halves.
- **Back a dog backing up within 4 days at BSP $15-$30 when BSP is at least 1.6x our price:** 1,863 bets, 102 winners
  against 89 expected (A/E 1.145), +10.7%, +200 units, but the 2nd half made only +4.5% (about 1.4 standard errors).

**Decision:** nothing proven at BSP. Neither rule goes on the card. The next step is a walk-forward of this search
(rules re-chosen each month on the months before, bet the month after), so the two rules have to survive being chosen
fresh every month. Until then they are paper only.

## Test 41: where is the gap to BSP? (6 Nov 2026, gh topaz run 42205482534, `topaz_round25.py`)

The founder asked: "Can we find all the ways to use the data to get closer to BSP, see where we differ most." The
model is Test 39's I: the production inputs plus Isolynx and the checks, 2,352 rounds, 180 inputs, on the standard
split. It is scored on 22,747 races from 6 Jun 2024 with a BSP on every runner. Our log loss is 1.5795 and BSP's
1.4839, a **gap of +0.0956** (1st half +0.0881, 2nd +0.1031).

For each race the gap is measured on its winner: the log of BSP's chance for the winner, less the log of ours. The
mean over races is the gap above. Each slice reports its races, its mean gap, and its share of the whole gap. A slice
whose share of the gap is bigger than its share of races is where we lose most to BSP.

**How to read the price slices.** Slices cut by the winner's BSP, by our price or by the two together are cut on
what BSP said, and BSP is the better forecaster. So they show where the gap lands, not what causes it. Test 29 found
the model is not too flat (sharpening gained 0.0002). The slices cut on the race or the dog are the ones that point at
something to fix.

### The race

| track | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| HVL | 1,818 | 8.0% | +0.1370 | 11.5% |
| WBL | 2,170 | 9.5% | +0.1145 | 11.4% |
| WGL | 2,350 | 10.3% | +0.0961 | 10.4% |
| BAL | 2,293 | 10.1% | +0.0982 | 10.4% |
| GEL | 2,354 | 10.3% | +0.0910 | 9.9% |
| BEN | 2,154 | 9.5% | +0.0967 | 9.6% |
| SHP | 1,951 | 8.6% | +0.0995 | 8.9% |
| SLE | 1,751 | 7.7% | +0.0926 | 7.5% |
| HOR | 1,310 | 5.8% | +0.0924 | 5.6% |
| MEP | 1,206 | 5.3% | +0.0858 | 4.8% |
| SAP | 1,091 | 4.8% | +0.0632 | 3.2% |
| SAN | 1,041 | 4.6% | +0.0645 | 3.1% |
| MEA | 844 | 3.7% | +0.0549 | 2.1% |
| TRA | 414 | 1.8% | +0.0964 | 1.8% |

| distance | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| 420-519 m | 9,604 | 42.2% | +0.0906 | 40.0% |
| 350-419 m | 8,068 | 35.5% | +0.1010 | 37.5% |
| under 350 m | 2,057 | 9.0% | +0.1331 | 12.6% |
| 520-619 m | 2,646 | 11.6% | +0.0721 | 8.8% |
| 620 m+ | 372 | 1.6% | +0.0659 | 1.1% |

| grade | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| 5 | 11,635 | 51.1% | +0.1038 | 55.5% |
| Maiden | 3,110 | 13.7% | +0.1121 | 16.0% |
| 7 | 2,934 | 12.9% | +0.0866 | 11.7% |
| 6 | 2,478 | 10.9% | +0.0874 | 10.0% |
| 4 | 1,780 | 7.8% | +0.0560 | 4.6% |
| 3 | 450 | 2.0% | +0.0467 | 1.0% |
| 1 | 208 | 0.9% | +0.0767 | 0.7% |
| 2 | 152 | 0.7% | +0.0696 | 0.5% |

| field size | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| 7 | 8,251 | 36.3% | +0.1004 | 38.1% |
| 8 | 8,075 | 35.5% | +0.1007 | 37.4% |
| 6 | 4,600 | 20.2% | +0.0834 | 17.6% |
| 5 | 1,355 | 6.0% | +0.0909 | 5.7% |
| 9 | 216 | 0.9% | +0.1021 | 1.0% |
| 4 | 183 | 0.8% | +0.0122 | 0.1% |

**The start-time slice is wrong and is left out.** The run printed 18,924 races before 3pm, 408 from 6 to 9pm, 3,415
from 9pm on, and none from 3 to 6pm. A Victorian racing day does not look like that. The code read every start time as
UTC (`topaz_round12.tale_columns`). If Topaz writes Melbourne's clock with no zone, that puts each race 10 or 11 hours
late, and the printed shape is what you would see. Test 24's day/night split used the same column and is wrong for the
same reason (see the note there). The parse is fixed: a time without a zone is now read as Melbourne's clock. The next
run prints how many start times carry a zone and the races by hour, so the fix can be checked before the slice is used.

### The winner

| the winner's BSP | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| $1-$2 | 3,644 | 16.0% | +0.2427 | 40.7% |
| $2-$3 | 4,610 | 20.3% | +0.2339 | 49.6% |
| $3-$5 | 6,051 | 26.6% | +0.1673 | 46.6% |
| $5-$8 | 3,716 | 16.3% | +0.0660 | 11.3% |
| $8-$15 | 2,860 | 12.6% | -0.1058 | -13.9% |
| $15+ | 1,866 | 8.2% | -0.3984 | -34.2% |

| the winner's price from us | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| $1-$2 | 2,185 | 9.6% | +0.0337 | 3.4% |
| $2-$3 | 4,333 | 19.0% | +0.0464 | 9.2% |
| $3-$5 | 6,286 | 27.6% | +0.0881 | 25.5% |
| $5-$8 | 4,657 | 20.5% | +0.1153 | 24.7% |
| $8-$15 | 3,518 | 15.5% | +0.1585 | 25.6% |
| $15+ | 1,768 | 7.8% | +0.1422 | 11.6% |

| the winner: BSP over our price | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| BSP under half our price | 1,544 | 6.8% | +0.9234 | 65.6% |
| BSP 0.5-0.8x ours | 6,777 | 29.8% | +0.4102 | 127.9% |
| within 25% | 10,027 | 44.1% | +0.0223 | 10.3% |
| BSP 1.25-2x ours | 3,542 | 15.6% | -0.4024 | -65.6% |
| BSP over 2x ours | 857 | 3.8% | -0.9682 | -38.2% |

| the winner's starts before | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| debut | 551 | 2.4% | +0.1625 | 4.1% |
| 1-3 starts | 1,850 | 8.1% | +0.1052 | 9.0% |
| 4-10 | 4,155 | 18.3% | +0.0979 | 18.7% |
| 11-30 | 7,536 | 33.1% | +0.0933 | 32.3% |
| 31+ | 8,655 | 38.0% | +0.0901 | 35.9% |

| days since the winner's last start | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| up to 4 days | 3,508 | 15.4% | +0.0980 | 15.8% |
| 5-8 | 12,088 | 53.1% | +0.0906 | 50.4% |
| 9-15 | 3,924 | 17.3% | +0.0885 | 16.0% |
| 16-29 | 1,442 | 6.3% | +0.1044 | 6.9% |
| 30-60 | 742 | 3.3% | +0.0975 | 3.3% |
| 61+ | 492 | 2.2% | +0.1529 | 3.5% |

| the winner's box | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| 8 | 3,173 | 13.9% | +0.1215 | 17.7% |
| 7 | 2,732 | 12.0% | +0.1370 | 17.2% |
| 1 | 3,992 | 17.5% | +0.0857 | 15.7% |
| 6 | 2,297 | 10.1% | +0.1149 | 12.1% |
| 4 | 2,850 | 12.5% | +0.0797 | 10.5% |
| 2 | 3,394 | 14.9% | +0.0663 | 10.3% |
| 3 | 2,462 | 10.8% | +0.0817 | 9.3% |
| 5 | 1,847 | 8.1% | +0.0839 | 7.1% |

| GRV's tip for the winner | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| not tipped | 4,581 | 20.1% | +0.1642 | 34.6% |
| 4 | 2,582 | 11.4% | +0.1538 | 18.3% |
| 1 | 7,576 | 33.3% | +0.0483 | 16.8% |
| 3 | 3,448 | 15.2% | +0.1038 | 16.5% |
| 2 | 4,560 | 20.0% | +0.0658 | 13.8% |

| tracking | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| a tracked run before | 15,625 | 68.7% | +0.0787 | 56.5% |
| no tracked run | 7,122 | 31.3% | +0.1326 | 43.5% |

| the winner's last tracked run | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| no tracked run | 7,122 | 31.3% | +0.1326 | 43.5% |
| checked last time | 7,363 | 32.4% | +0.0996 | 33.7% |
| clean last time | 8,262 | 36.3% | +0.0600 | 22.8% |

| the winner at this track | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| raced here before | 18,480 | 81.2% | +0.0973 | 82.7% |
| first time here | 4,267 | 18.8% | +0.0881 | 17.3% |

| how far the winner firmed before the off (longest price traded over BSP) | races | share of races | mean gap | share of the whole gap |
|---|---|---|---|---|
| firmed under 1.1x | 6,837 | 30.1% | -0.0065 | -2.1% |
| 1.1-1.3x | 9,412 | 41.4% | +0.1116 | 48.3% |
| 1.3-1.6x | 4,534 | 19.9% | +0.1724 | 36.0% |
| 1.6-2.2x | 1,577 | 6.9% | +0.2038 | 14.8% |
| firmed 2.2x+ | 368 | 1.6% | +0.1677 | 2.8% |

### Runner by runner: when we differ from BSP, who is right?

| runner: BSP over our price | runners | wins | A/E vs ours | A/E vs BSP |
|---|---|---|---|---|
| BSP under half our price | 7,017 | 1,544 | 2.513 | 1.020 |
| BSP 0.5-0.8x ours | 29,743 | 6,777 | 1.490 | 0.999 |
| within 25% | 52,910 | 10,027 | 1.008 | 0.994 |
| BSP 1.25-2x ours | 39,805 | 3,542 | 0.673 | 1.014 |
| BSP over 2x ours | 30,602 | 857 | 0.362 | 0.991 |

When we differ from BSP, BSP is right every time. Its A/E is 0.991 to 1.020 in every band, while ours runs from 0.36
to 2.51. This is Tests 39 and 40 again from the other side: there is no kind of runner where our price beats BSP's.

### What the map says, biggest first

Ranked by how far each slice's share of the gap runs above its share of races:

1. **The late money.** The winners that firmed by 10% or more before the off are 69.8% of races and carry all of the
   gap (101.9%). Where the winner did not firm (30.1% of races), we are level with BSP: -0.0065. The gap is not form
   we read wrongly. It is information that reaches the market in the last part of the betting, and none of our inputs
   carries it.
2. **Winners GRV did not tip:** 34.6% of the gap on 20.1% of races (+0.1642, against +0.0483 when GRV tipped the
   winner first). The market knows which untipped dogs are live, and we do not.
3. **No tracked run:** 43.5% of the gap on 31.3% of races (+0.1326 against +0.0787 with one). The gap is about 40% smaller
   where the winner had a tracked run (partly because tracking is at the bigger tracks).
4. **Wide boxes 6 to 8:** 47.0% of the gap on 36.0% of races (+0.1149 to +0.1370, against +0.0663 to +0.0857 in boxes
   1 to 5). The market knows more than we do about which wide dogs can win from there.
5. **Grade 5 and maidens:** 71.5% of the gap on 64.8% of races. The metro tracks (SAN, SAP, MEA, MEP) are the
   reverse: 13.2% of the gap on 18.4% of races.
6. **Healesville and the sprints:** HVL alone is 11.5% of the gap on 8.0% of races (+0.1370), and races under 350 m are
   12.6% on 9.0% (+0.1331). Healesville is a straight track. WBL is next (+0.1145).
7. **Checked last time** (+0.0996) against clean (+0.0600) among winners with a tracked run: our check inputs (Test 35)
   still under-credit a dog that was checked.
8. **Small slices:** debutants (+0.1625, 4.1% of the gap on 2.4% of races), and a return after 61+ days (+0.1529, 3.5%
   on 2.2%). First time at the track makes no difference (+0.0881 against +0.0973).

### The plan, in the order the gap is

1. **The late money is the gap, so the only cure is data that sees it before we bet.** Three sources:
   - a market price at bet time as an input: the TAB open, or an early Betfair price. The history is waiting on
     BetMatic, Betwatch or our own nightly snapshots.
   - trial results, which is where kennels show what they know. The email to Jason is drafted.
   - Isolynx in production (item 3).
   This is the biggest lever, and the one we cannot pull from the data we hold.
2. **The tip slice:** test whether the model leans on GRV's tips too hard. Refit without the tip inputs and compare the
   gap on untipped winners.
3. **Tracking:** Isolynx into the weekly train and the nightly card (already on the build list), and a count of which
   tracks and months it misses.
4. **Wide boxes, Healesville and the sprints:** box bias by track and distance from earlier days. Test 33's
   `trk_inside` is in the walk-forward still running (WALK_TRACK, run 42182824738). A per-box win rate by track and
   distance, and a straight-track input, come next.
5. **Checks:** a time-lost-to-the-check input (the Isolynx dip and positions lost, as a size, not a yes/no).

## Test 42: the rule search at BSP, re-chosen every month (6 Nov 2026, gh topaz run 42206655423, `topaz_round26.py`)

Test 40's next step: re-choose the rule search every month, so the two paper rules only count if the search keeps
finding them.
- One model (I, 2,352 rounds, 180 inputs) is fitted on races before 6 Dec 2023 and never refitted.
- For each month from June 2024 to October 2026 (29 months), the rules are chosen on the six months before it: Test
  40's segments x BSP bands x back or lay x 1.1, 1.3 or 1.6, with 200+ bets and a profit there.
- The month is then bet two ways. "Every chosen rule" bets each runner once per side, however many rules pick it.
  "The best rule alone" bets only the rule with the highest ROI in the window.
- Flat 1 unit at BSP, 8% commission on winnings (the founder's rate, confirmed 6 Nov).

| month | rules chosen | best rule (bets, ROI on the 6 months) | every rule: bets, ROI | best rule: bets, ROI | cumulative units, every / best |
|---|---|---|---|---|---|
| 2024-06 | 30 | back backing up within 4 days, $15-$30, 1.6x (336, +38%) | 1,277, +11.6% | 39, +52.4% | +149 / +20 |
| 2024-07 | 36 | back backing up within 4 days, $15-$30, 1.6x (337, +55%) | 1,762, -8.6% | 74, -42.4% | -4 / -11 |
| 2024-08 | 40 | back backing up within 4 days, $8-$15, 1.6x (211, +50%) | 2,171, -4.7% | 32, +16.8% | -106 / -6 |
| 2024-09 | 46 | back backing up within 4 days, $8-$15, 1.6x (200, +55%) | 2,205, -12.2% | 27, +11.3% | -374 / -2 |
| 2024-10 | 46 | back backing up within 4 days, $8-$15, 1.6x (200, +65%) | 2,397, -2.9% | 32, -100.0% | -443 / -34 |
| 2024-11 | 52 | back first time at the track, $15-$30, 1.6x (307, +31%) | 2,243, +13.4% | 59, -54.5% | -143 / -67 |
| 2024-12 | 45 | back checked last tracked run, $8-$15, 1.6x (403, +34%) | 1,839, +5.1% | 56, -16.2% | -50 / -76 |
| 2025-01 | 47 | lay checked last tracked run, $15-$30, 1.3x (269, +59%) | 2,233, +3.6% | 56, -10.1% | +31 / -81 |
| 2025-02 | 51 | back backing up within 4 days, $15-$30, 1.6x (325, +49%) | 1,732, -1.8% | 62, +109.6% | +0 / -13 |
| 2025-03 | 61 | back backing up within 4 days, $15-$30, 1.6x (322, +49%) | 2,618, -5.7% | 67, -7.0% | -150 / -18 |
| 2025-04 | 57 | back checked last tracked run, $15-$30, 1.6x (619, +68%) | 2,386, -11.3% | 91, -57.8% | -419 / -71 |
| 2025-05 | 56 | back checked last tracked run, $15-$30, 1.6x (615, +56%) | 2,496, -4.9% | 115, -70.3% | -541 / -152 |
| 2025-06 | 50 | back backing up within 4 days, $15-$30, 1.6x (352, +41%) | 1,971, -6.0% | 68, -76.9% | -659 / -204 |
| 2025-07 | 51 | lay clean last tracked run, $15-$30, 1.3x (250, +33%) | 2,331, -11.8% | 35, +42.1% | -936 / -189 |
| 2025-08 | 46 | lay clean last tracked run, $15-$30, 1.3x (247, +32%) | 1,864, -11.8% | 24, +12.8% | -1,156 / -186 |
| 2025-09 | 37 | back checked last tracked run, $8-$15, 1.6x (356, +35%) | 1,614, -10.5% | 50, +40.8% | -1,325 / -166 |
| 2025-10 | 43 | back checked last tracked run, $8-$15, 1.6x (349, +49%) | 1,953, -7.9% | 59, -18.5% | -1,480 / -177 |
| 2025-11 | 38 | back checked last tracked run, $8-$15, 1.6x (339, +39%) | 1,434, -10.1% | 35, -100.0% | -1,625 / -212 |
| 2025-12 | 32 | lay checked last tracked run, $8-$15, 1.6x (239, +24%) | 1,454, -3.8% | 43, +8.9% | -1,680 / -208 |
| 2026-01 | 32 | back backing up within 4 days, $15-$30, 1.6x (391, +46%) | 1,796, -17.1% | 62, +23.2% | -1,988 / -193 |
| 2026-02 | 24 | back backing up within 4 days, $15-$30, 1.6x (385, +50%) | 1,027, -27.8% | 67, -62.9% | -2,273 / -236 |
| 2026-03 | 21 | back backing up within 4 days, $15-$30, 1.6x (392, +38%) | 1,040, -10.9% | 66, -60.8% | -2,386 / -276 |
| 2026-04 | 20 | back first time at the track, $15-$30, 1.6x (266, +38%) | 890, -3.0% | 37, -62.5% | -2,413 / -299 |
| 2026-05 | 31 | lay boxes 7-8, $8-$15, 1.6x (201, +39%) | 1,477, -9.4% | 29, +29.0% | -2,551 / -290 |
| 2026-06 | 36 | back first time at the track, $15-$30, 1.6x (292, +25%) | 1,685, +4.4% | 64, -20.6% | -2,476 / -304 |
| 2026-07 | 39 | back boxes 1-2, $8-$15, 1.6x (471, +32%) | 2,025, -5.8% | 96, -5.0% | -2,594 / -308 |
| 2026-08 | 42 | back boxes 1-2, $8-$15, 1.6x (493, +36%) | 1,912, -9.4% | 71, +47.4% | -2,774 / -275 |
| 2026-09 | 44 | back boxes 1-2, $8-$15, 1.6x (489, +43%) | 2,100, -15.6% | 91, -12.6% | -3,101 / -286 |
| 2026-10 | 44 | back checked last tracked run, $8-$15, 1.6x (420, +45%) | 2,067, -7.8% | 80, +18.9% | -3,262 / -271 |

| bets | half | bets | back winners | A/E vs BSP (backs) | flat ROI | units | months in profit |
|---|---|---|---|---|---|---|---|
| every chosen rule | 1st | 26,905 (16,134 backs) | 1,596 | 1.043 | -2.2% | -601 | 4 of 13 |
| every chosen rule | 2nd | 27,094 (13,512 backs) | 1,566 | 0.988 | -9.8% | -2,661 | 1 of 17 |
| every chosen rule | all | 53,999 (29,646 backs) | 3,162 | 1.015 | -6.0% | -3,262 | 5 of 29 |
| the best rule alone | 1st | 843 (728 backs) | 30 | 0.731 | -22.8% | -192 | 6 of 16 |
| the best rule alone | 2nd | 844 (772 backs) | 56 | 0.967 | -9.4% | -79 | 6 of 14 |
| the best rule alone | all | 1,687 (1,500 backs) | 86 | 0.869 | -16.1% | -271 | 12 of 29 |

Test 40's two paper rules were among those chosen in most months: back boxes 1-2 at $8-$15 at 1.6x in 23 of 29, and
back a dog backing up within 4 days at $15-$30 at 1.6x in 22 of 29.

**The search loses when it is re-run every month.** Betting every rule it chooses lost 6.0% on 53,999 bets. It lost in
both halves (-2.2% and -9.8%), and 24 of 29 months lost. Betting only the best rule lost 16.1%. The backs it chooses
win about as often as BSP says (A/E 1.015), and commission takes the rest. In most months the best rule had made
+24% to +68% on the six months before, and it lost in 17 of the 29 months after.

**The two paper rules do not survive as an edge.** The search keeps finding them, but each month it chooses 20 to 61
rules, and most of the others that look as good lose. So "it made money on the months before" does not pick a winner. When the
backing-up rule was the single best rule (8 months), it lost in 5 of them. When boxes 1-2 at $8-$15 was (3 months), it
lost in 2.

This run gives the two rules no fresh evidence for or against. Over these 29 months they made Test 40's +11.5% and
+10.7%, on the same model and the same months, so the only fresh test left is months that have not happened yet.

**Decision:** stop searching for rules at BSP. Rounds 23, 24 and 26 (Tests 39, 40 and 42) all say the same thing: at
BSP, after 8% commission, the model has nothing to add. The two rules can be logged on paper from tonight at no cost
(about 70 bets a month each), and a year of that is about 800 bets each, enough to see a +10% edge only roughly. The
model's edge is at TAB before the late money arrives, and Test 41 says that late money is exactly where BSP beats us.

## Test 43: the walk-forward, track character (6 Nov 2026, gh topaz run 42182824738, `topaz_walk.py`, `WALK_TRACK=yes`)

Test 33's open item. On one split, track character and each dog's form at the same kind of track scored 1.5794, inside
one seed's noise. This is the same question month by month, with the production inputs as Test 37.

The added inputs:
- the track and distance's leader-win, closer-win, winning-margin and inside-box shares, from earlier days
- each dog's record against the market at speed tracks and at the rest, with a speed track fixed at the leader winning
  50% or more

The extra inputs slowed the refits, so the time guard stopped them after April 2026. The run scores 29 months (December
2023 to April 2026) and bets 23 (June 2024 to April 2026), against Test 37's 31 and 25. The log-loss comparison below
is over the months both runs have, which hold the same races and the same BSP-matched races month by month.

| months both runs score | months | races | BSP-matched | model, Test 37 | model, track character | gap to BSP, Test 37 | gap to BSP, track character |
|---|---|---|---|---|---|---|---|
| all, Dec 2023 to Apr 2026 | 29 | 25,071 | 21,944 | 1.6150 | **1.6131** | +0.0869 | **+0.0853** |
| 1st half, Dec 2023 to Jan 2025 | 14 | 11,844 | 10,038 | 1.6338 | **1.6326** | +0.0886 | **+0.0878** |
| 2nd half, Feb 2025 to Apr 2026 | 15 | 13,227 | 11,906 | 1.5982 | **1.5956** | +0.0855 | **+0.0833** |
| the bet months, Jun 2024 to Apr 2026 | 23 | 20,186 | 17,697 | 1.6126 | **1.6103** | +0.0856 | **+0.0836** |

The gap is smaller in 21 of the 29 months, larger in 7 and equal in one:
- larger: 2024-02, 2024-03, 2024-04, 2024-05, 2024-08, 2025-06 and 2026-04, each by 0.0002 to 0.0020
- the biggest gains: 2025-02 (-0.0088), 2024-12 (-0.0076), 2025-11 and 2026-01 (-0.0054 each)

Over its own scored span (20,186 races), the run scored model 1.6103, ensemble 1.5965 and GRV's SP 1.6099. On the 17,697
BSP-matched races: model 1.5730, BSP 1.4894, gap +0.0836.

The 1.3x rule at GRV's SP (our price $2-$15, Kelly x75 cap 4, no commission). Blend weights refitted each month: ours
0.50-0.64, the SP 0.54-0.68. The comparison with Test 37 is not like for like: this run's 23 months against Test 37's
25, which include May and June 2026.

| run | rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won | worst drawdown | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| track character (23 months) | no guard | 1st | 1,143 | 252 | 1.410 | +47.9% | 2,272 | +52.3% | +1,188 | 59 | 11 of 13 |
| track character (23 months) | no guard | 2nd | 1,151 | 284 | 1.614 | +64.4% | 2,155 | +75.4% | +1,626 | 48 | 11 of 11 |
| track character (23 months) | no guard | all | 2,294 | 536 | 1.511 | +56.2% | 4,427 | +63.6% | +2,813 | 59 | 22 of 23 |
| track character (23 months) | drift guard 1.3x | 1st | 763 | 200 | 1.547 | +65.9% | 1,667 | +69.6% | +1,161 | 53 | 11 of 12 |
| track character (23 months) | drift guard 1.3x | 2nd | 770 | 241 | 1.866 | +101.0% | 1,599 | +105.5% | +1,686 | 46 | 12 of 12 |
| track character (23 months) | drift guard 1.3x | all | 1,533 | 441 | 1.707 | +83.6% | 3,266 | +87.2% | +2,847 | 53 | 22 of 23 |
| Test 37 (25 months) | no guard | all | 2,203 | 530 | 1.547 | +59.8% | 4,281 | +68.6% | +2,936 | 59 | 24 of 25 |
| Test 37 (25 months) | drift guard 1.3x | all | 1,476 | 429 | 1.721 | +85.4% | 3,148 | +90.7% | +2,856 | 42 | 25 of 25 |

With the drift guard, track character made 67 bets a month (1,533 in 23 months) against Test 37's 59, and 124 units a
month against 114. Its flat ROI is +83.6% against +85.4% and its Kelly ROI 87.2% against 90.7%. It is the same edge,
bet a little more often.

The other rules over the 23 months:
- **sequential at GRV's SP:** +50.0% flat on 1,486 bets, A/E 1.480, 20 of 23 months in profit (1st half +35.3%, 2nd
  +64.6%)
- **Test 12's rule at the SP:** +41.1% on 2,948
- **Test 13's rule at the SP:** +35.2% on 1,524
- **at BSP with 8% commission:** still nothing. Our weight in the blend is -0.08 to 0.08, the 1.3x rule made 5 bets,
  and the sequential rule lost 9.5% on 2,129 bets (7 of 23 months in profit)

**The walk-forward confirms Test 33.** Track character is closer to BSP in both halves and in 21 of 29 months. The gain
(0.0016 to 0.0020) is the same size as the half-weight label's (Test 38: 0.0016). Over its own span the model alone
all but matches GRV's SP (1.6103 against 1.6099).

**Decision:** in production. `WALK_TRACK=yes` goes into the weekly train and the nightly price run.
- **Saturday's card is safe.** The price run's `align` drops any input the saved model never saw, so the old model
  prices exactly as before until Sunday's train fits the new one.
- **The price path is checked.** A smoke test built the inputs on a day with no results (synthetic data, the price
  run's `keep_unresulted` path): every track column filled, with no errors.
- **Not yet tested together.** The half weight (Test 38) and track character are separate changes, each walked forward
  on its own. A walk-forward with both is running, to read before Sunday's train.

## Test 44: the walk-forward, the half weight and track character together (7 Nov 2026, gh topaz run 42220952771, `topaz_walk.py`, `WALK_SP_WEIGHT=0.5 WALK_TRACK=yes`)

Tests 38 and 43 each walked one change forward on its own, and each moved the gap to BSP by about 0.0016. Both went
into production on 6 Nov, for Sunday's train. This run checks the two together, with everything else as Test 37.

It is the slowest run yet. The time guard stopped the refits after December 2025, so it scores 25 months (December 2023
to December 2025) and bets 19 (June 2024 to December 2025). All four runs below score those 25 months, on the same
races and the same BSP-matched races month by month. The comparison is over those months only.

| window | months | races | BSP-matched | gap, Test 37 | gap, half weight | gap, track | gap, both | both less Test 37 | both less half weight | both less track |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 25 | 21,418 | 18,469 | +0.0855 | +0.0841 | +0.0841 | **+0.0836** | -0.0019 | -0.0005 | -0.0005 |
| 1st half, Dec 2023 to Dec 2024 | 13 | 10,916 | 9,207 | +0.0882 | +0.0874 | +0.0876 | **+0.0866** | -0.0016 | -0.0008 | -0.0010 |
| 2nd half, Jan to Dec 2025 | 12 | 10,502 | 9,262 | +0.0829 | +0.0808 | +0.0806 | **+0.0806** | -0.0023 | -0.0002 | -0.0000 |
| the bet months, Jun 2024 to Dec 2025 | 19 | 16,533 | 14,222 | +0.0835 | +0.0818 | +0.0816 | **+0.0809** | -0.0026 | -0.0010 | -0.0007 |

| window | model, Test 37 | model, half weight | model, track | model, both | ensemble, Test 37 | ensemble, half weight | ensemble, track | ensemble, both |
|---|---|---|---|---|---|---|---|---|
| all 25 months | 1.6207 | 1.6183 | 1.6190 | **1.6176** | 1.6037 | **1.6027** | 1.6036 | 1.6032 |
| 1st half | 1.6354 | 1.6336 | 1.6342 | **1.6323** | 1.6172 | **1.6166** | 1.6174 | 1.6167 |
| 2nd half | 1.6055 | **1.6023** | 1.6032 | 1.6024 | 1.5897 | **1.5882** | 1.5893 | 1.5892 |
| the bet months | 1.6195 | 1.6166 | 1.6174 | **1.6157** | 1.6009 | **1.5997** | 1.6007 | 1.6002 |

Month by month, with both changes the gap is smaller than Test 37's in 18 of 25 months, than the half weight's in 16
(one tie), and than track character's in 12:

| month | Test 37 | half weight | track | both |
|---|---|---|---|---|
| 2023-12 | +0.0864 | +0.0873 | +0.0859 | +0.0870 |
| 2024-01 | +0.1086 | +0.1055 | +0.1061 | +0.1050 |
| 2024-02 | +0.1044 | +0.1038 | +0.1064 | +0.1068 |
| 2024-03 | +0.0912 | +0.0907 | +0.0920 | +0.0931 |
| 2024-04 | +0.0911 | +0.0883 | +0.0913 | +0.0919 |
| 2024-05 | +0.0731 | +0.0755 | +0.0750 | +0.0740 |
| 2024-06 | +0.0893 | +0.0874 | +0.0889 | +0.0874 |
| 2024-07 | +0.0788 | +0.0779 | +0.0774 | +0.0741 |
| 2024-08 | +0.0855 | +0.0879 | +0.0866 | +0.0798 |
| 2024-09 | +0.1030 | +0.1023 | +0.1012 | +0.1018 |
| 2024-10 | +0.1019 | +0.0988 | +0.1016 | +0.0984 |
| 2024-11 | +0.0630 | +0.0653 | +0.0630 | +0.0636 |
| 2024-12 | +0.0681 | +0.0632 | +0.0605 | +0.0609 |
| 2025-01 | +0.0924 | +0.0898 | +0.0899 | +0.0913 |
| 2025-02 | +0.0873 | +0.0852 | +0.0785 | +0.0813 |
| 2025-03 | +0.1060 | +0.1072 | +0.1052 | +0.1054 |
| 2025-04 | +0.0791 | +0.0793 | +0.0789 | +0.0763 |
| 2025-05 | +0.0619 | +0.0577 | +0.0616 | +0.0580 |
| 2025-06 | +0.0696 | +0.0690 | +0.0705 | +0.0684 |
| 2025-07 | +0.0743 | +0.0682 | +0.0700 | +0.0752 |
| 2025-08 | +0.0865 | +0.0841 | +0.0832 | +0.0851 |
| 2025-09 | +0.0712 | +0.0717 | +0.0708 | +0.0693 |
| 2025-10 | +0.0855 | +0.0831 | +0.0843 | +0.0828 |
| 2025-11 | +0.0978 | +0.0926 | +0.0924 | +0.0934 |
| 2025-12 | +0.0821 | +0.0805 | +0.0807 | +0.0793 |

Over its own scored span (16,533 races, June 2024 to December 2025), the run scored model 1.6157, ensemble 1.6002 and
GRV's SP 1.6221. On the 14,222 BSP-matched races: model 1.5749, BSP 1.4940, gap +0.0809.

The 1.3x rule at GRV's SP over its 19 bet months (our price $2-$15, Kelly x75 cap 4, no commission). The other runs bet
23 or 25 months that run into 2026, so this is not a like-for-like comparison of the rule.

| ours | rule | half | bets | winners | A/E | flat ROI | units staked | Kelly ROI | units won | worst drawdown | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| the model (0.50-0.65 / SP 0.54-0.67) | no guard | 1st | 978 | 200 | 1.325 | +36.8% | 1,954 | +47.0% | +919 | 62 | 9 of 9 |
| the model | no guard | 2nd | 981 | 254 | 1.674 | +71.3% | 1,892 | +77.8% | +1,472 | 68 | 10 of 11 |
| the model | no guard | all | 1,959 | 454 | 1.500 | +54.1% | 3,846 | +62.2% | +2,391 | 68 | 18 of 19 |
| the model | drift guard 1.3x | 1st | 665 | 158 | 1.430 | +55.1% | 1,455 | +60.5% | +880 | 34 | 9 of 9 |
| the model | drift guard 1.3x | 2nd | 670 | 207 | 1.857 | +102.0% | 1,407 | +99.5% | +1,400 | 52 | 10 of 11 |
| the model | drift guard 1.3x | all | 1,335 | 365 | 1.645 | +78.6% | 2,862 | +79.7% | +2,280 | 52 | 18 of 19 |
| the ensemble (0.52-0.67 / SP 0.49-0.63) | no guard | 1st | 1,504 | 302 | 1.360 | +41.8% | 2,888 | +45.5% | +1,313 | 63 | 9 of 9 |
| the ensemble | no guard | 2nd | 1,507 | 357 | 1.610 | +67.5% | 2,744 | +74.5% | +2,043 | 40 | 11 of 11 |
| the ensemble | no guard | all | 3,011 | 659 | 1.485 | +54.7% | 5,632 | +59.6% | +3,356 | 63 | 19 of 19 |
| the ensemble | drift guard 1.3x | 1st | 1,008 | 235 | 1.447 | +56.4% | 2,117 | +55.9% | +1,183 | 45 | 9 of 9 |
| the ensemble | drift guard 1.3x | 2nd | 1,009 | 286 | 1.799 | +98.7% | 1,953 | +99.1% | +1,935 | 41 | 11 of 11 |
| the ensemble | drift guard 1.3x | all | 2,017 | 521 | 1.621 | +77.5% | 4,070 | +76.6% | +3,118 | 45 | 19 of 19 |

The other rules over the 19 months:
- **sequential at GRV's SP:** +50.1% flat on 1,397 bets, A/E 1.479, 18 of 19 months in profit (1st half +19.7%, 2nd
  +80.4%)
- **sequential at BSP with 8% commission:** +3.5% on 1,321 bets, A/E 1.090, 11 of 19 months (1st half -5.9%, 2nd
  +12.8%). Tests 38, 42 and 43 all lost at BSP, so this is not an edge.
- **the 1.3x rule at BSP:** 5 bets, with our weight in the blend at -0.07 to 0.08

**Together is better than either alone, but only just.**
- With both changes the gap is the smallest in every window: -0.0019 against Test 37 over the 25 months, -0.0026 over
  the bet months.
- Against each change alone, the pair gains only 0.0005. Two changes worth about 0.0014 each are worth 0.0019 together,
  so they overlap.
- Month by month the pair beats track character alone in only 12 of 25. Most of what it adds over track character
  comes from four months: 2024-07, 2024-08, 2024-10 and 2025-05, worth 0.0026 to 0.0068 each.
- Neither change hurts the other. On the gap to BSP, the pair is at least as good as each alone in every window, and it
  ties track character in the 2nd half. On log loss, the half weight alone edges it in the 2nd half (1.6023 against
  1.6024) and on the ensemble (1.6027 against 1.6032 over the 25 months), by less than one seed's noise.

**Decision:** both stay in production as they are. Sunday's train fits the model with the half-weight label and track
character. Nothing in `gh-topaz-nightly.yml` changes.

**The next walk-forwards need fewer refits.** Each new input slows the monthly refits, and this run reached only
December 2025. Refitting every second month (`WALK_REFIT_EVERY=2`, as Test 27 did) would cover the whole of 2026.

## Test 45: lay the dogs the market dislikes, at BSP (7 Nov 2026, gh topaz run 42287437174, `topaz_round27.py`)

The founder: "when we rate a horse between $7-$15 and it starts $15-$40 with a 1.5x bigger price than us. The market
knows something we don't, it's right not us. So if we lay those horses we make money at bsp." Test 34 tried that rule
on the dogs at BSP $15-$40, with BSP at least 1.6x our price: A/E 0.930, -2.5% after commission, a loss in both halves.
This round looks for where the market's dislike is strongest:
- **BSP bands:** $8-$15, $15-$40, $40-$100.
- **How far BSP is above our price:** 1.6x, 2x, 2.5x, 3x.
- **Groups:**
  - all runners
  - no tracked run, and a tracked run before
  - not tipped by GRV
  - boxes 7-8
  - drifted 1.3x or more from its shortest pre-play price, and did not drift. Both are known only near the off.
- **The lay:** 1 unit at BSP, 8% commission. A loser keeps 0.92 and a winner costs BSP - 1. No first starters.

The model is the one from Tests 39 to 42, on the standard split: it prices the early-stopping months and the scored
quarter from 6 Jun 2024. A rule is "chosen" if it made 200+ lays and a profit on the early-stopping months. A lay pays
only when its A/E against BSP is under the break-even A/E, shown in brackets. Returns are per lay, per unit of the
backer's stake. A $40-$100 lay risks $39 to $99 to win 92c.

| lay at BSP | early-stopping: lays, A/E, return | 1st half: lays, A/E, return | 2nd half: lays, A/E, return | all: lays, winners, A/E (break-even), return, units |
|---|---|---|---|---|
| all runners, BSP $8-$15, BSP >= 1.6x ours | 1,155, 1.061, -13.8% | 2,999, 1.128, -20.4% | 3,372, 1.055, -14.8% | 6,371, 622, 1.089 (0.927), -17.5%, -1,112 |
| all runners, BSP $8-$15, BSP >= 2x ours | 433, 0.944, -2.6% | 1,138, 1.178, -25.6% | 1,403, 0.986, -9.2% | 2,541, 239, 1.072 (0.927), -16.5%, -420 |
| all runners, BSP $8-$15, BSP >= 2.5x ours | 129, 1.182, -24.5% | 317, 1.109, -18.7% | 467, 0.822, +10.6% | 784, 63, 0.937 (0.927), -1.3%, -10 |
| all runners, BSP $8-$15, BSP >= 3x ours | 22, 1.645, -77.5% | 87, 0.831, +15.8% | 148, 0.869, +5.7% | 235, 17, 0.855 (0.926), +9.5%, +22 **both halves** |
| all runners, BSP $15-$40, BSP >= 1.6x ours | 2,926, 0.952, -3.6% | 7,572, 0.949, -2.3% | 8,160, 0.973, -5.9% | 15,732, 635, 0.961 (0.923), -4.2%, -655 |
| all runners, BSP $15-$40, BSP >= 2x ours | 1,610, 0.904, -1.9% | 4,299, 0.972, -3.3% | 4,919, 0.856, +4.7% | 9,218, 343, 0.910 (0.923), +0.9%, +87 |
| all runners, BSP $15-$40, BSP >= 2.5x ours | 707, 0.925, -5.2% | 2,039, 1.037, -9.8% | 2,578, 1.025, -11.5% | 4,617, 187, 1.030 (0.923), -10.7%, -496 |
| all runners, BSP $15-$40, BSP >= 3x ours | 303, 0.603, +32.7% | 908, 1.175, -28.1% | 1,319, 1.139, -25.1% | 2,227, 97, 1.154 (0.923), -26.4%, -587 **chosen** |
| all runners, BSP $40-$100, BSP >= 1.6x ours | 2,046, 1.046, -11.1% | 5,692, 0.960, -4.8% | 6,715, 0.982, -7.6% | 12,407, 204, 0.972 (0.921), -6.3%, -784 |
| all runners, BSP $40-$100, BSP >= 2x ours | 1,460, 1.288, -33.1% | 4,147, 0.880, +5.5% | 5,163, 0.965, -5.7% | 9,310, 144, 0.927 (0.921), -0.7%, -64 |
| all runners, BSP $40-$100, BSP >= 2.5x ours | 903, 1.376, -40.8% | 2,719, 0.853, +8.9% | 3,516, 0.970, -4.9% | 6,235, 94, 0.919 (0.921), +1.2%, +72 |
| all runners, BSP $40-$100, BSP >= 3x ours | 554, 1.496, -51.0% | 1,734, 0.791, +11.8% | 2,301, 0.803, +13.3% | 4,035, 52, 0.798 (0.921), +12.6%, +510 **both halves** |
| no tracked run, BSP $8-$15, BSP >= 1.6x ours | 404, 1.004, -13.0% | 813, 1.159, -23.7% | 859, 1.003, -9.6% | 1,672, 161, 1.079 (0.927), -16.5%, -275 |
| no tracked run, BSP $8-$15, BSP >= 2x ours | 138, 0.827, +10.6% | 258, 1.289, -37.9% | 335, 0.993, -10.1% | 593, 58, 1.122 (0.927), -22.2%, -131 |
| no tracked run, BSP $8-$15, BSP >= 2.5x ours | 43, 1.644, -65.5% | 55, 1.477, -61.9% | 97, 1.098, -12.8% | 152, 16, 1.237 (0.927), -30.6%, -46 |
| no tracked run, BSP $15-$40, BSP >= 1.6x ours | 1,137, 1.122, -20.4% | 2,253, 0.995, -7.5% | 2,190, 1.106, -24.7% | 4,443, 195, 1.049 (0.923), -15.9%, -708 |
| no tracked run, BSP $15-$40, BSP >= 2x ours | 626, 1.203, -34.8% | 1,208, 0.908, +2.1% | 1,256, 0.973, -11.1% | 2,464, 94, 0.941 (0.923), -4.6%, -114 |
| no tracked run, BSP $15-$40, BSP >= 2.5x ours | 269, 1.022, -11.1% | 553, 1.160, -26.3% | 647, 1.237, -30.4% | 1,200, 56, 1.201 (0.923), -28.5%, -342 |
| no tracked run, BSP $15-$40, BSP >= 3x ours | 124, 0.630, +28.0% | 225, 1.317, -49.3% | 340, 1.587, -64.1% | 565, 31, 1.480 (0.923), -58.2%, -329 |
| no tracked run, BSP $40-$100, BSP >= 1.6x ours | 849, 0.983, -10.4% | 1,771, 0.765, +14.1% | 1,809, 1.393, -54.7% | 3,580, 65, 1.080 (0.921), -20.7%, -740 |
| no tracked run, BSP $40-$100, BSP >= 2x ours | 603, 1.111, -21.9% | 1,241, 0.679, +26.7% | 1,339, 1.497, -68.4% | 2,580, 47, 1.101 (0.921), -22.7%, -585 |
| no tracked run, BSP $40-$100, BSP >= 2.5x ours | 360, 1.216, -34.2% | 749, 0.660, +31.6% | 905, 1.502, -63.1% | 1,654, 30, 1.121 (0.921), -20.2%, -335 |
| no tracked run, BSP $40-$100, BSP >= 3x ours | 208, 1.547, -75.5% | 451, 0.425, +54.9% | 564, 1.114, -18.5% | 1,015, 13, 0.810 (0.921), +14.1%, +143 |
| a tracked run before, BSP $8-$15, BSP >= 1.6x ours | 751, 1.091, -14.3% | 2,186, 1.116, -19.2% | 2,513, 1.072, -16.6% | 4,699, 461, 1.092 (0.927), -17.8%, -837 |
| a tracked run before, BSP $8-$15, BSP >= 2x ours | 295, 0.999, -8.7% | 880, 1.146, -22.0% | 1,068, 0.983, -8.9% | 1,948, 181, 1.056 (0.927), -14.8%, -289 |
| a tracked run before, BSP $8-$15, BSP >= 2.5x ours | 86, 0.952, -4.0% | 262, 1.031, -9.6% | 370, 0.751, +16.7% | 632, 47, 0.866 (0.927), +5.8%, +36 |
| a tracked run before, BSP $8-$15, BSP >= 3x ours | 14, 0.851, +3.0% | 71, 0.683, +32.0% | 117, 0.789, +14.0% | 188, 12, 0.750 (0.926), +20.8%, +39 **both halves** |
| a tracked run before, BSP $15-$40, BSP >= 1.6x ours | 1,789, 0.844, +7.0% | 5,319, 0.929, -0.1% | 5,970, 0.925, +1.0% | 11,289, 440, 0.927 (0.923), +0.5%, +53 **chosen** |
| a tracked run before, BSP $15-$40, BSP >= 2x ours | 984, 0.714, +19.1% | 3,091, 0.997, -5.4% | 3,663, 0.816, +10.1% | 6,754, 249, 0.899 (0.923), +3.0%, +202 **chosen** |
| a tracked run before, BSP $15-$40, BSP >= 2.5x ours | 438, 0.865, -1.6% | 1,486, 0.991, -3.6% | 1,931, 0.955, -5.2% | 3,417, 131, 0.971 (0.923), -4.5%, -154 |
| a tracked run before, BSP $15-$40, BSP >= 3x ours | 179, 0.585, +36.0% | 683, 1.129, -21.2% | 979, 0.989, -11.6% | 1,662, 66, 1.046 (0.923), -15.5%, -258 |
| a tracked run before, BSP $40-$100, BSP >= 1.6x ours | 1,197, 1.090, -11.6% | 3,921, 1.048, -13.3% | 4,906, 0.832, +9.7% | 8,827, 139, 0.929 (0.921), -0.5%, -45 |
| a tracked run before, BSP $40-$100, BSP >= 2x ours | 857, 1.412, -41.0% | 2,906, 0.965, -3.5% | 3,824, 0.782, +16.3% | 6,730, 97, 0.861 (0.921), +7.7%, +521 |
| a tracked run before, BSP $40-$100, BSP >= 2.5x ours | 543, 1.482, -45.2% | 1,970, 0.925, +0.3% | 2,611, 0.789, +15.3% | 4,581, 64, 0.847 (0.921), +8.9%, +407 **both halves** |
| a tracked run before, BSP $40-$100, BSP >= 3x ours | 346, 1.466, -36.3% | 1,283, 0.915, -3.3% | 1,737, 0.705, +23.6% | 3,020, 39, 0.794 (0.921), +12.1%, +366 |
| GRV did not tip it, BSP $8-$15, BSP >= 1.6x ours | 181, 0.663, +25.5% | 517, 1.366, -43.6% | 541, 1.055, -14.9% | 1,058, 109, 1.206 (0.927), -28.9%, -306 |
| GRV did not tip it, BSP $8-$15, BSP >= 2x ours | 47, 0.256, +63.4% | 147, 1.476, -52.3% | 146, 0.896, -2.3% | 293, 29, 1.185 (0.926), -27.4%, -80 |
| GRV did not tip it, BSP $15-$40, BSP >= 1.6x ours | 1,371, 0.961, -7.2% | 3,402, 0.991, -4.3% | 3,415, 1.142, -22.1% | 6,817, 285, 1.066 (0.923), -13.2%, -901 |
| GRV did not tip it, BSP $15-$40, BSP >= 2x ours | 637, 0.950, -12.0% | 1,688, 1.001, -3.7% | 1,717, 1.114, -18.3% | 3,405, 136, 1.058 (0.923), -11.1%, -377 |
| GRV did not tip it, BSP $15-$40, BSP >= 2.5x ours | 251, 1.089, -23.9% | 664, 1.129, -10.1% | 725, 1.458, -51.7% | 1,389, 65, 1.300 (0.923), -31.8%, -442 |
| GRV did not tip it, BSP $15-$40, BSP >= 3x ours | 84, 1.065, -16.4% | 256, 1.377, -35.2% | 314, 1.577, -72.0% | 570, 29, 1.487 (0.923), -55.5%, -316 |
| GRV did not tip it, BSP $40-$100, BSP >= 1.6x ours | 1,582, 1.035, -8.6% | 4,261, 0.972, -7.0% | 4,664, 0.956, -5.7% | 8,925, 142, 0.964 (0.921), -6.3%, -562 |
| GRV did not tip it, BSP $40-$100, BSP >= 2x ours | 1,077, 1.326, -34.7% | 2,956, 0.832, +9.6% | 3,374, 0.922, -2.7% | 6,330, 90, 0.880 (0.921), +3.0%, +190 |
| GRV did not tip it, BSP $40-$100, BSP >= 2.5x ours | 616, 1.452, -40.9% | 1,788, 0.779, +17.3% | 2,105, 0.877, +3.6% | 3,893, 51, 0.832 (0.921), +9.8%, +383 **both halves** |
| GRV did not tip it, BSP $40-$100, BSP >= 3x ours | 348, 1.522, -51.9% | 1,063, 0.850, +7.4% | 1,262, 0.771, +22.0% | 2,325, 29, 0.807 (0.921), +15.3%, +357 **both halves** |
| boxes 7-8, BSP $8-$15, BSP >= 1.6x ours | 299, 0.943, -6.9% | 687, 1.132, -22.3% | 878, 0.907, +1.3% | 1,565, 140, 1.006 (0.927), -9.0%, -141 |
| boxes 7-8, BSP $8-$15, BSP >= 2x ours | 102, 0.682, +22.3% | 264, 1.311, -41.4% | 367, 0.900, -2.5% | 631, 59, 1.071 (0.927), -18.8%, -119 |
| boxes 7-8, BSP $8-$15, BSP >= 2.5x ours | 26, 1.823, -99.7% | 63, 1.781, -91.9% | 120, 0.580, +29.1% | 183, 16, 1.003 (0.927), -12.6%, -23 |
| boxes 7-8, BSP $15-$40, BSP >= 1.6x ours | 787, 1.062, -19.6% | 1,897, 1.018, -10.6% | 2,183, 1.060, -14.5% | 4,080, 177, 1.041 (0.923), -12.7%, -519 |
| boxes 7-8, BSP $15-$40, BSP >= 2x ours | 422, 0.803, +1.1% | 1,044, 0.970, -4.9% | 1,303, 0.992, -11.7% | 2,347, 94, 0.982 (0.923), -8.7%, -204 **chosen** |
| boxes 7-8, BSP $15-$40, BSP >= 2.5x ours | 190, 0.794, -1.3% | 500, 0.977, -4.1% | 677, 1.187, -30.7% | 1,177, 51, 1.099 (0.923), -19.4%, -228 |
| boxes 7-8, BSP $15-$40, BSP >= 3x ours | 84, 0.642, +21.6% | 228, 1.288, -38.3% | 335, 1.532, -70.4% | 563, 31, 1.435 (0.923), -57.4%, -323 |
| boxes 7-8, BSP $40-$100, BSP >= 1.6x ours | 485, 0.880, +4.9% | 1,444, 1.023, -5.1% | 1,841, 1.058, -13.1% | 3,285, 58, 1.043 (0.921), -9.6%, -316 **chosen** |
| boxes 7-8, BSP $40-$100, BSP >= 2x ours | 341, 0.923, -3.8% | 1,034, 0.868, +10.9% | 1,400, 0.892, +5.0% | 2,434, 36, 0.882 (0.921), +7.5%, +183 **both halves** |
| boxes 7-8, BSP $40-$100, BSP >= 2.5x ours | 210, 1.222, -32.8% | 676, 0.815, +19.8% | 956, 0.817, +5.2% | 1,632, 22, 0.816 (0.921), +11.3%, +184 **both halves** |
| boxes 7-8, BSP $40-$100, BSP >= 3x ours | 134, 1.900, -103.5% | 437, 0.428, +49.1% | 606, 0.604, +31.2% | 1,043, 9, 0.532 (0.921), +38.7%, +404 **both halves** |
| drifted 1.3x+ (near the off), BSP $8-$15, BSP >= 1.6x ours | 623, 1.023, -9.6% | 1,562, 1.147, -22.5% | 1,862, 1.127, -21.9% | 3,424, 348, 1.136 (0.927), -22.2%, -760 |
| drifted 1.3x+ (near the off), BSP $8-$15, BSP >= 2x ours | 267, 1.025, -11.1% | 668, 1.322, -39.9% | 877, 1.010, -11.4% | 1,545, 155, 1.144 (0.927), -23.7%, -366 |
| drifted 1.3x+ (near the off), BSP $8-$15, BSP >= 2.5x ours | 92, 1.157, -24.1% | 200, 1.182, -23.1% | 336, 0.903, +3.1% | 536, 46, 1.006 (0.927), -6.7%, -36 |
| drifted 1.3x+ (near the off), BSP $8-$15, BSP >= 3x ours | 16, 2.277, -141.1% | 65, 1.109, -9.9% | 114, 1.044, -8.4% | 179, 16, 1.068 (0.926), -9.0%, -16 |
| drifted 1.3x+ (near the off), BSP $15-$40, BSP >= 1.6x ours | 1,598, 0.845, +6.5% | 4,522, 0.992, -7.5% | 5,237, 0.916, -1.5% | 9,759, 382, 0.951 (0.923), -4.3%, -417 **chosen** |
| drifted 1.3x+ (near the off), BSP $15-$40, BSP >= 2x ours | 944, 0.771, +12.6% | 2,751, 0.970, -4.4% | 3,406, 0.772, +13.5% | 6,157, 213, 0.860 (0.923), +5.5%, +338 **chosen** |
| drifted 1.3x+ (near the off), BSP $15-$40, BSP >= 2.5x ours | 453, 0.826, +8.9% | 1,395, 1.022, -12.3% | 1,901, 0.930, -1.7% | 3,296, 124, 0.969 (0.923), -6.2%, -205 **chosen** |
| drifted 1.3x+ (near the off), BSP $15-$40, BSP >= 3x ours | 204, 0.762, +19.6% | 660, 1.307, -42.9% | 1,010, 1.017, -13.1% | 1,670, 71, 1.130 (0.923), -24.9%, -416 **chosen** |
| drifted 1.3x+ (near the off), BSP $40-$100, BSP >= 1.6x ours | 1,343, 1.253, -31.3% | 4,348, 1.011, -11.2% | 5,143, 0.986, -9.1% | 9,491, 159, 0.997 (0.921), -10.1%, -955 |
| drifted 1.3x+ (near the off), BSP $40-$100, BSP >= 2x ours | 978, 1.440, -48.4% | 3,248, 0.893, +3.2% | 4,051, 0.968, -6.5% | 7,299, 113, 0.934 (0.921), -2.2%, -159 |
| drifted 1.3x+ (near the off), BSP $40-$100, BSP >= 2.5x ours | 618, 1.627, -61.9% | 2,203, 0.866, +8.1% | 2,839, 1.075, -15.8% | 5,042, 81, 0.984 (0.921), -5.4%, -272 |
| drifted 1.3x+ (near the off), BSP $40-$100, BSP >= 3x ours | 408, 1.566, -51.9% | 1,428, 0.748, +15.8% | 1,907, 0.907, +2.5% | 3,335, 45, 0.839 (0.921), +8.2%, +273 **both halves** |
| did not drift 1.3x, BSP $8-$15, BSP >= 1.6x ours | 532, 1.105, -18.8% | 1,436, 1.107, -18.2% | 1,504, 0.970, -6.5% | 2,940, 274, 1.036 (0.927), -12.2%, -359 |
| did not drift 1.3x, BSP $8-$15, BSP >= 2x ours | 166, 0.816, +11.2% | 469, 0.976, -5.5% | 523, 0.952, -6.1% | 992, 84, 0.963 (0.927), -5.9%, -58 |
| did not drift 1.3x, BSP $8-$15, BSP >= 2.5x ours | 37, 1.241, -25.7% | 117, 0.988, -11.1% | 130, 0.622, +29.2% | 247, 17, 0.795 (0.927), +10.1%, +25 |
| did not drift 1.3x, BSP $15-$40, BSP >= 1.6x ours | 1,328, 1.079, -15.8% | 3,043, 0.891, +5.2% | 2,920, 1.072, -13.9% | 5,963, 253, 0.979 (0.923), -4.2%, -248 |
| did not drift 1.3x, BSP $15-$40, BSP >= 2x ours | 666, 1.092, -22.3% | 1,546, 0.977, -1.6% | 1,511, 1.038, -15.2% | 3,057, 130, 1.007 (0.923), -8.3%, -255 |
| did not drift 1.3x, BSP $15-$40, BSP >= 2.5x ours | 254, 1.104, -30.4% | 644, 1.066, -4.3% | 676, 1.282, -39.1% | 1,320, 63, 1.176 (0.923), -22.1%, -292 |
| did not drift 1.3x, BSP $15-$40, BSP >= 3x ours | 99, 0.268, +59.8% | 248, 0.838, +11.1% | 308, 1.543, -64.8% | 556, 26, 1.226 (0.923), -30.9%, -172 |
| did not drift 1.3x, BSP $40-$100, BSP >= 1.6x ours | 702, 0.663, +27.4% | 1,341, 0.764, +20.3% | 1,572, 0.968, -2.9% | 2,913, 44, 0.873 (0.921), +7.8%, +226 **chosen** |
| did not drift 1.3x, BSP $40-$100, BSP >= 2x ours | 481, 0.991, -2.2% | 897, 0.838, +13.6% | 1,112, 0.956, -2.6% | 2,009, 31, 0.902 (0.921), +4.6%, +93 |
| did not drift 1.3x, BSP $40-$100, BSP >= 2.5x ours | 284, 0.856, +4.6% | 515, 0.804, +12.5% | 677, 0.533, +41.2% | 1,192, 13, 0.651 (0.921), +28.8%, +344 **chosen** **both halves** |
| did not drift 1.3x, BSP $40-$100, BSP >= 3x ours | 145, 1.315, -49.6% | 305, 0.987, -7.3% | 394, 0.309, +65.4% | 699, 7, 0.607 (0.921), +33.7%, +235 |

79 rules had 100+ lays in the scored quarter. 11 were chosen on the early-stopping months, and 1 of those made a profit
in both scored halves: the did-not-drift lays at $40-$100, 2.5x our price, 1,192 lays, 13 winners. That is no better
than luck. A $40-$100 lay rule turns on a handful of winners, so a zero-edge rule is in profit in both halves of a
quarter about one time in five, and two of the 11 would get there by chance.

**The horse rule does not pay on the dogs.**
- **$15-$40 at 1.6x our price, the founder's rule:** A/E 0.961 against a break-even of 0.923. It loses -4.2% on
  15,732 lays, in both halves (-2.3% and -5.9%). This is Test 34's answer again: these dogs do win less than BSP says,
  just not enough to pay 8%.
- **At 2x:** +0.9% on 9,218 lays. The 1st half lost (-3.3%) and the 2nd half won (+4.7%).
- **Where the market's dislike should be strongest, the lays get no better:**
  - **No tracked run or not tipped:** worse. At $15-$40 these dogs mostly win more than BSP says (A/E 0.94 to 1.49).
  - **Drifted late:** +5.5% at 2x on 6,157 lays, but the 1st half lost.
- **At $8-$15 it is the other way round.** The dogs BSP rates 1.6x or more longer than we do win more than BSP says,
  at A/E 1.06-1.14. Laying them loses 12-22%.

**The only lays that won are the very long ones, and they cannot be trusted:**
- At $40-$100 with BSP 2x to 3x our price, nine rules made a profit in both scored halves, at A/E 0.53 to 0.88. All
  runners at 3x made +12.6% on 4,035 lays: 52 winners against 65 BSP expected, about 1.6 standard errors.
- **On the early-stopping months seven of the same nine lost heavily:** -33% to -104%, at A/E 1.22 to 1.90. Over both
  periods together, the all-runners 3x lay has 65 winners against about 74 expected (A/E about 0.88), one standard
  error.
- **The risk is lopsided.** Each lay risks $39 to $99 to win 92c, so "+12.6% per lay" is about +0.2% on the money put
  at risk. Test 1 found the same: BSP's longshot bias on the dogs is real but small, and "laying a $200 shot risks $199
  to win 92c".

**Decision:** no lay book at BSP for the dogs. The very long lays ($40-$100, BSP 3x our price) can be logged on paper
at no cost. They would need a year of fresh months before they meant anything.


## Test 46: does the market over-rate box 8? Lay it at BSP (7 Nov 2026, gh topaz run 42294768850, `topaz_round28.py`)

The founder: "Maybe it's the other way that the market over rates from box 8 or something". The earlier evidence said
yes, a little:
- Test 2 (every Australian race) found box 8 the one box BSP over-rates: A/E 0.970, in both halves.
- Test 24 found the same in Victoria from 2020: 0.971 / 0.982.

A lay at BSP needs about 0.92 to 0.95 to pay 8% commission. This test is Victoria only, on the standard split, with
the model from Tests 39 to 45 (2,352 rounds, 180 inputs), scored from 6 Jun 2024 to 31 Oct 2026 and split into halves
at 16 Aug 2025.

Each rule lays 1 unit at BSP and never a first starter. The rules cover:
- box 8, with box 1 as the control
- where that box is weak at this track and distance (`box_ratio`, its win rate over its field-size share from earlier
  days, 0.8 or under), middling, or strong (1.1 or over), or anywhere
- BSP $1.50-$4, $4-$8, $8-$15, $15-$40, $40-$100
- our view: any, the market likes the dog more than we do (BSP at or under our price / 1.2), or less (BSP 1.3x ours or
  more)

A rule is "chosen" with 200+ lays and a profit on the early-stopping months. The break-even A/E is in brackets.

| lay at BSP | early-stopping: lays, A/E, return | 1st half: lays, A/E, return | 2nd half: lays, A/E, return | all: lays, winners, A/E (break-even), return, units |
|---|---|---|---|---|
| box 8, anywhere, any view, BSP $1.5-$4 | 868, 0.960, -3.4% | 2,350, 0.946, +0.3% | 2,268, 0.988, -2.5% | 4,618, 1,703, 0.967 (0.951), -1.1%, -50 |
| box 8, anywhere, any view, BSP $4-$8 | 978, 0.885, +5.3% | 2,512, 0.862, +7.6% | 2,568, 1.000, -6.4% | 5,080, 860, 0.932 (0.934), +0.6%, +28 **chosen** |
| box 8, anywhere, any view, BSP $8-$15 | 857, 1.038, -11.0% | 2,115, 1.037, -10.5% | 2,117, 1.061, -12.5% | 4,232, 414, 1.049 (0.927), -11.5%, -486 |
| box 8, anywhere, any view, BSP $15-$40 | 956, 1.323, -43.8% | 2,497, 0.932, -1.5% | 2,500, 1.004, -10.3% | 4,997, 215, 0.968 (0.924), -5.9%, -295 |
| box 8, anywhere, any view, BSP $40-$100 | 396, 1.186, -12.1% | 1,115, 1.079, -9.1% | 1,334, 1.249, -33.7% | 2,449, 50, 1.171 (0.921), -22.5%, -552 |
| box 8, anywhere, market likes it more (BSP <= ours / 1.2), BSP $1.5-$4 | 477, 1.029, -11.8% | 1,361, 0.946, +0.5% | 1,239, 0.986, -2.5% | 2,600, 981, 0.966 (0.952), -0.9%, -23 |
| box 8, anywhere, market likes it more (BSP <= ours / 1.2), BSP $4-$8 | 422, 0.927, +1.7% | 1,073, 0.908, +3.6% | 991, 1.084, -15.7% | 2,064, 381, 0.993 (0.934), -5.7%, -117 **chosen** |
| box 8, anywhere, market likes it more (BSP <= ours / 1.2), BSP $8-$15 | 201, 1.445, -45.3% | 587, 1.016, -5.6% | 522, 1.235, -28.4% | 1,109, 119, 1.119 (0.927), -16.3%, -181 |
| box 8, anywhere, market likes it more (BSP <= ours / 1.2), BSP $15-$40 | 130, 1.651, -57.7% | 364, 0.943, +1.5% | 295, 1.124, -21.9% | 659, 32, 1.026 (0.924), -9.0%, -59 |
| box 8, anywhere, market likes it more (BSP <= ours / 1.2), BSP $40-$100 | 28, 0.000, +92.0% | 74, 1.414, -63.2% | 74, 2.228, -139.1% | 148, 5, 1.811 (0.921), -101.1%, -150 |
| box 8, anywhere, market likes it less (BSP >= 1.3x ours), BSP $1.5-$4 | 31, 0.749, +20.0% | 94, 0.755, +17.6% | 122, 1.086, -12.2% | 216, 63, 0.942 (0.944), +0.8%, +2 |
| box 8, anywhere, market likes it less (BSP >= 1.3x ours), BSP $4-$8 | 153, 0.843, +3.4% | 397, 0.895, +5.3% | 507, 0.966, -1.4% | 904, 146, 0.935 (0.933), +1.5%, +14 |
| box 8, anywhere, market likes it less (BSP >= 1.3x ours), BSP $8-$15 | 302, 0.990, -13.6% | 704, 1.004, -7.5% | 846, 1.065, -15.0% | 1,550, 146, 1.038 (0.927), -11.6%, -180 |
| box 8, anywhere, market likes it less (BSP >= 1.3x ours), BSP $15-$40 | 551, 1.354, -53.7% | 1,365, 1.075, -19.0% | 1,535, 0.928, -3.0% | 2,900, 124, 0.997 (0.923), -10.5%, -306 |
| box 8, anywhere, market likes it less (BSP >= 1.3x ours), BSP $40-$100 | 285, 1.254, -23.3% | 820, 0.927, +9.2% | 1,073, 1.301, -39.8% | 1,893, 37, 1.140 (0.921), -18.6%, -352 |
| box 8, weak here (0.8 or under), any view, BSP $1.5-$4 | 36, 1.116, -15.5% | 115, 0.935, +7.7% | 84, 0.968, -8.0% | 199, 68, 0.949 (0.950), +1.1%, +2 |
| box 8, weak here (0.8 or under), any view, BSP $4-$8 | 60, 1.026, -3.1% | 169, 1.066, -15.4% | 156, 1.047, -16.2% | 325, 61, 1.057 (0.934), -15.8%, -51 |
| box 8, weak here (0.8 or under), any view, BSP $8-$15 | 63, 0.507, +35.8% | 181, 0.844, +12.0% | 142, 1.216, -30.4% | 323, 30, 1.008 (0.927), -6.6%, -21 |
| box 8, weak here (0.8 or under), any view, BSP $15-$40 | 79, 2.198, -122.6% | 249, 0.632, +31.1% | 213, 1.262, -30.2% | 462, 19, 0.923 (0.924), +2.8%, +13 |
| box 8, weak here (0.8 or under), any view, BSP $40-$100 | 47, 0.000, +92.0% | 105, 1.059, +8.4% | 139, 2.823, -219.2% | 244, 9, 2.061 (0.921), -121.2%, -296 |
| box 8, weak here (0.8 or under), market likes it more (BSP <= ours / 1.2), BSP $4-$8 | 23, 1.198, -12.2% | 73, 0.766, +7.7% | 64, 0.931, -3.6% | 137, 21, 0.845 (0.934), +2.4%, +3 |
| box 8, weak here (0.8 or under), market likes it less (BSP >= 1.3x ours), BSP $15-$40 | 34, 2.420, -176.3% | 115, 0.619, +25.3% | 123, 0.951, -3.7% | 238, 8, 0.792 (0.923), +10.3%, +24 |
| box 8, weak here (0.8 or under), market likes it less (BSP >= 1.3x ours), BSP $40-$100 | 34, 0.000, +92.0% | 79, 1.400, -19.1% | 108, 3.172, -271.5% | 187, 8, 2.409 (0.921), -164.9%, -308 |
| box 8, middling here, any view, BSP $1.5-$4 | 287, 1.053, -13.9% | 420, 0.896, +2.8% | 426, 0.982, -1.8% | 846, 302, 0.940 (0.951), +0.5%, +4 |
| box 8, middling here, any view, BSP $4-$8 | 367, 0.978, -6.2% | 514, 0.932, -0.7% | 494, 1.127, -18.4% | 1,008, 187, 1.028 (0.934), -9.4%, -94 |
| box 8, middling here, any view, BSP $8-$15 | 297, 1.013, -4.9% | 445, 1.186, -27.0% | 471, 1.048, -13.0% | 916, 96, 1.115 (0.927), -19.8%, -182 |
| box 8, middling here, any view, BSP $15-$40 | 332, 1.425, -60.2% | 592, 0.834, +3.4% | 641, 1.163, -27.7% | 1,233, 55, 1.004 (0.924), -12.7%, -157 |
| box 8, middling here, any view, BSP $40-$100 | 147, 0.794, +26.8% | 308, 0.758, +17.9% | 335, 0.852, +12.4% | 643, 9, 0.807 (0.921), +15.0%, +97 **both halves** |
| box 8, middling here, market likes it more (BSP <= ours / 1.2), BSP $1.5-$4 | 163, 1.153, -24.0% | 221, 0.858, +7.4% | 217, 0.981, -1.3% | 438, 154, 0.919 (0.952), +3.1%, +14 |
| box 8, middling here, market likes it more (BSP <= ours / 1.2), BSP $4-$8 | 163, 1.055, -16.5% | 230, 0.954, -1.1% | 185, 1.139, -20.2% | 415, 80, 1.039 (0.934), -9.6%, -40 |
| box 8, middling here, market likes it more (BSP <= ours / 1.2), BSP $8-$15 | 79, 1.574, -53.0% | 130, 1.250, -25.0% | 108, 1.069, -18.6% | 238, 27, 1.170 (0.927), -22.1%, -53 |
| box 8, middling here, market likes it more (BSP <= ours / 1.2), BSP $15-$40 | 43, 1.929, -94.8% | 101, 0.853, +22.4% | 86, 1.187, -28.2% | 187, 9, 1.011 (0.924), -0.9%, -2 |
| box 8, middling here, market likes it less (BSP >= 1.3x ours), BSP $4-$8 | 54, 0.880, -2.6% | 81, 0.938, +0.5% | 87, 1.243, -24.5% | 168, 32, 1.098 (0.933), -12.5%, -21 |
| box 8, middling here, market likes it less (BSP >= 1.3x ours), BSP $8-$15 | 93, 0.830, +8.0% | 128, 0.945, -6.4% | 190, 0.864, +2.8% | 318, 26, 0.897 (0.927), -0.9%, -3 |
| box 8, middling here, market likes it less (BSP >= 1.3x ours), BSP $15-$40 | 201, 1.404, -66.8% | 307, 1.223, -40.4% | 378, 1.108, -27.9% | 685, 34, 1.160 (0.923), -33.5%, -230 |
| box 8, middling here, market likes it less (BSP >= 1.3x ours), BSP $40-$100 | 102, 1.147, -1.9% | 209, 0.857, +13.5% | 269, 0.430, +60.1% | 478, 5, 0.613 (0.921), +39.7%, +190 **both halves** |
| box 8, strong here (1.1 or over), any view, BSP $1.5-$4 | 543, 0.902, +3.1% | 1,812, 0.957, -0.6% | 1,751, 0.987, -2.0% | 3,563, 1,326, 0.972 (0.951), -1.3%, -46 **chosen** |
| box 8, strong here (1.1 or over), any view, BSP $4-$8 | 549, 0.812, +13.6% | 1,829, 0.824, +12.1% | 1,908, 0.959, -2.1% | 3,737, 609, 0.893 (0.934), +4.9%, +182 **chosen** |
| box 8, strong here (1.1 or over), any view, BSP $8-$15 | 495, 1.104, -18.8% | 1,487, 1.008, -7.5% | 1,493, 1.059, -11.4% | 2,980, 287, 1.033 (0.927), -9.5%, -283 |
| box 8, strong here (1.1 or over), any view, BSP $15-$40 | 541, 1.154, -23.2% | 1,646, 1.005, -7.9% | 1,633, 0.887, +0.7% | 3,279, 138, 0.947 (0.924), -3.6%, -119 |
| box 8, strong here (1.1 or over), any view, BSP $40-$100 | 200, 1.758, -66.3% | 702, 1.220, -23.6% | 854, 1.150, -22.5% | 1,556, 32, 1.182 (0.921), -23.0%, -358 |
| box 8, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $1.5-$4 | 296, 0.952, -3.6% | 1,081, 0.969, -1.6% | 982, 0.986, -2.3% | 2,063, 794, 0.977 (0.952), -1.9%, -39 |
| box 8, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $4-$8 | 235, 0.817, +15.3% | 770, 0.907, +4.6% | 738, 1.072, -14.5% | 1,508, 278, 0.988 (0.934), -4.7%, -71 **chosen** |
| box 8, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $8-$15 | 99, 1.462, -47.3% | 393, 0.990, -2.4% | 378, 1.287, -31.2% | 771, 84, 1.137 (0.927), -16.5%, -127 |
| box 8, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $15-$40 | 72, 1.210, -14.7% | 222, 0.964, -6.4% | 188, 1.109, -21.1% | 410, 20, 1.031 (0.924), -13.1%, -54 |
| box 8, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $1.5-$4 | 19, 0.710, +26.4% | 69, 0.785, +14.8% | 97, 1.040, -7.3% | 166, 48, 0.933 (0.944), +1.9%, +3 |
| box 8, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $4-$8 | 89, 0.852, +5.4% | 285, 0.921, +2.5% | 381, 0.860, +8.1% | 666, 102, 0.887 (0.933), +5.7%, +38 **both halves** |
| box 8, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $8-$15 | 189, 1.116, -29.7% | 527, 0.965, -4.7% | 604, 1.057, -13.8% | 1,131, 104, 1.014 (0.927), -9.6%, -108 |
| box 8, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $15-$40 | 314, 1.233, -33.0% | 940, 1.060, -16.1% | 1,025, 0.822, +9.1% | 1,965, 79, 0.936 (0.923), -3.0%, -58 |
| box 8, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $40-$100 | 148, 1.618, -65.2% | 532, 0.880, +11.7% | 692, 1.352, -43.3% | 1,224, 24, 1.147 (0.921), -19.4%, -237 |
| box 1, anywhere, any view, BSP $1.5-$4 | 1,122, 1.003, -5.2% | 2,869, 0.993, -3.9% | 2,980, 1.020, -6.8% | 5,849, 2,305, 1.007 (0.952), -5.4%, -316 |
| box 1, anywhere, any view, BSP $4-$8 | 1,177, 1.025, -9.5% | 2,896, 0.989, -6.8% | 2,800, 1.026, -10.4% | 5,696, 1,046, 1.007 (0.934), -8.6%, -489 |
| box 1, anywhere, any view, BSP $8-$15 | 783, 0.975, -4.1% | 2,048, 1.092, -16.3% | 2,076, 1.054, -14.4% | 4,124, 417, 1.073 (0.927), -15.3%, -632 |
| box 1, anywhere, any view, BSP $15-$40 | 823, 1.091, -9.3% | 2,195, 0.909, +0.9% | 2,138, 0.945, -2.1% | 4,333, 179, 0.927 (0.924), -0.6%, -25 |
| box 1, anywhere, any view, BSP $40-$100 | 306, 0.944, -5.9% | 840, 0.956, -0.1% | 1,056, 1.041, -10.8% | 1,896, 33, 1.003 (0.921), -6.1%, -115 |
| box 1, anywhere, market likes it more (BSP <= ours / 1.2), BSP $1.5-$4 | 541, 0.988, -2.1% | 1,416, 0.994, -2.6% | 1,411, 1.024, -7.8% | 2,827, 1,147, 1.009 (0.953), -5.2%, -146 |
| box 1, anywhere, market likes it more (BSP <= ours / 1.2), BSP $4-$8 | 405, 1.068, -13.7% | 987, 1.108, -18.9% | 964, 0.975, -4.1% | 1,951, 380, 1.042 (0.935), -11.6%, -226 |
| box 1, anywhere, market likes it more (BSP <= ours / 1.2), BSP $8-$15 | 156, 1.145, -27.8% | 403, 1.040, -8.7% | 390, 1.357, -44.1% | 793, 91, 1.196 (0.927), -26.1%, -207 |
| box 1, anywhere, market likes it more (BSP <= ours / 1.2), BSP $15-$40 | 94, 0.908, -14.7% | 242, 1.466, -63.1% | 199, 1.129, -20.5% | 441, 28, 1.312 (0.924), -43.9%, -193 |
| box 1, anywhere, market likes it less (BSP >= 1.3x ours), BSP $1.5-$4 | 57, 0.944, -3.2% | 189, 0.967, -1.0% | 192, 1.045, -9.7% | 381, 121, 1.007 (0.945), -5.4%, -20 |
| box 1, anywhere, market likes it less (BSP >= 1.3x ours), BSP $4-$8 | 266, 1.055, -18.4% | 647, 0.932, +0.8% | 695, 1.024, -9.4% | 1,342, 228, 0.979 (0.933), -4.5%, -60 |
| box 1, anywhere, market likes it less (BSP >= 1.3x ours), BSP $8-$15 | 335, 0.805, +14.8% | 880, 1.141, -23.6% | 958, 0.993, -11.2% | 1,838, 180, 1.064 (0.927), -17.1%, -315 **chosen** |
| box 1, anywhere, market likes it less (BSP >= 1.3x ours), BSP $15-$40 | 496, 1.301, -23.2% | 1,442, 0.829, +8.6% | 1,487, 0.903, +3.2% | 2,929, 110, 0.866 (0.923), +5.9%, +173 **both halves** |
| box 1, anywhere, market likes it less (BSP >= 1.3x ours), BSP $40-$100 | 238, 0.747, +27.0% | 688, 0.683, +21.3% | 906, 1.035, -14.3% | 1,594, 24, 0.883 (0.921), +1.0%, +16 **chosen** |
| box 1, strong here (1.1 or over), any view, BSP $1.5-$4 | 1,099, 1.000, -5.0% | 2,849, 0.992, -3.8% | 2,957, 1.020, -6.8% | 5,806, 2,285, 1.006 (0.952), -5.3%, -308 |
| box 1, strong here (1.1 or over), any view, BSP $4-$8 | 1,156, 1.022, -8.8% | 2,880, 0.985, -6.3% | 2,781, 1.019, -9.7% | 5,661, 1,034, 1.002 (0.934), -8.0%, -451 |
| box 1, strong here (1.1 or over), any view, BSP $8-$15 | 765, 0.971, -3.5% | 2,034, 1.089, -15.8% | 2,062, 1.056, -14.7% | 4,096, 414, 1.073 (0.927), -15.3%, -625 |
| box 1, strong here (1.1 or over), any view, BSP $15-$40 | 793, 1.105, -11.1% | 2,185, 0.913, +0.5% | 2,128, 0.949, -2.5% | 4,313, 179, 0.931 (0.924), -1.0%, -43 |
| box 1, strong here (1.1 or over), any view, BSP $40-$100 | 292, 0.996, -10.6% | 834, 0.962, -0.8% | 1,053, 1.044, -11.1% | 1,887, 33, 1.008 (0.921), -6.5%, -123 |
| box 1, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $1.5-$4 | 524, 0.985, -1.9% | 1,409, 0.994, -2.5% | 1,395, 1.025, -7.9% | 2,804, 1,137, 1.009 (0.953), -5.2%, -146 |
| box 1, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $4-$8 | 400, 1.083, -15.0% | 981, 1.103, -18.1% | 954, 0.969, -3.4% | 1,935, 375, 1.037 (0.935), -10.9%, -210 |
| box 1, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $8-$15 | 149, 1.129, -24.1% | 397, 1.028, -6.7% | 386, 1.344, -43.4% | 783, 89, 1.184 (0.927), -24.8%, -194 |
| box 1, strong here (1.1 or over), market likes it more (BSP <= ours / 1.2), BSP $15-$40 | 89, 0.953, -20.7% | 239, 1.484, -65.0% | 199, 1.129, -20.5% | 438, 28, 1.321 (0.924), -44.8%, -196 |
| box 1, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $1.5-$4 | 55, 0.922, -1.5% | 186, 0.965, -0.8% | 192, 1.045, -9.7% | 378, 120, 1.006 (0.945), -5.3%, -20 |
| box 1, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $4-$8 | 262, 1.050, -17.2% | 645, 0.935, +0.5% | 694, 1.017, -8.6% | 1,339, 227, 0.977 (0.933), -4.2%, -57 |
| box 1, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $8-$15 | 333, 0.809, +14.4% | 874, 1.149, -24.4% | 953, 0.998, -11.8% | 1,827, 180, 1.070 (0.927), -17.8%, -325 **chosen** |
| box 1, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $15-$40 | 480, 1.298, -23.7% | 1,439, 0.830, +8.5% | 1,482, 0.906, +2.9% | 2,921, 110, 0.869 (0.923), +5.7%, +166 **both halves** |
| box 1, strong here (1.1 or over), market likes it less (BSP >= 1.3x ours), BSP $40-$100 | 233, 0.762, +25.6% | 683, 0.688, +20.7% | 905, 1.035, -14.4% | 1,588, 24, 0.886 (0.921), +0.7%, +11 **chosen** |

78 rules had 100+ lays in the scored quarter. 9 were chosen on the early-stopping months, and none of the 9 made a
profit in both scored halves. Luck alone would give about one: most of the 9 are short-priced lays, which a
zero-edge rule makes a profit on in both halves only a few times in a hundred.

**Box 8 is no longer over-rated.** Over the five "anywhere, any view" bands, laid box 8 runners won at a lay-weighted
A/E of 0.999 against BSP, and box 1's at 1.003 (21,376 and 21,898 lays). By band, box 8 ran:

| BSP band | A/E | break-even | return per lay |
|---|---|---|---|
| $1.50-$4 | 0.967 | 0.951 | -1.1% |
| $4-$8 | 0.932 | 0.934 | +0.6% |
| $8-$15 | 1.049 | 0.927 | -11.5% |
| $15-$40 | 0.968 | 0.924 | -5.9% |
| $40-$100 | 1.171 | 0.921 | -22.5% |

The 2020-2023 lean against box 8 (Tests 2 and 24) is gone or nearly gone in the scored years.

**Where box 8 is strong at the track, at $4-$8, it came closest:** A/E 0.893, +4.9% on 3,737 lays, chosen.
- It made +12.1% in the 1st half and lost 2.1% in the 2nd.
- The market-likes-it-less slice of the same cell made +5.7% in both halves, but on only 666 lays, and it had too few
  lays on the early-stopping months (89) to be chosen.

The other "both halves" rows are longshots with 5 to 9 winners, or box 1 rules that lost 23% on the early-stopping
months.

**Decision:** no box 8 lay at BSP. The box is priced right now, and every cell that looks good either failed a half or
rests on a handful of winners.


## Test 47: the bench, market angles one at a time (7 Nov 2026, gh topaz run 42299569375, `topaz_round29.py`)

The founder: "There would be lots of different things you could test". The bench uses no model: the market against
itself, on every Victorian race since 2020 that has a BSP on every runner. A rule is one segment, in one price band
($1.50-$3, $3-$5, $5-$8, $8-$15, $15-$40, $40-$100), with one bet: back at BSP, lay at BSP (8% commission), or back at
GRV's SP. The segments are:
- the race: box (each of 1 to 8), track, distance, grade, field size, Betfair's scheduled start (before or after 6pm)
- the dog's form: starts before, days since the last start, won last start, SP favourite last start, first time at
  the track
- outside information: GRV's tip, tracking and checks, the trainer's second runner in the race
- the market: the late move (Betfair's last pre-play price against its pre-play average) and how much money traded

The price band for a BSP bet is set by Betfair's last pre-play price, which is known before the off, unlike BSP itself.
For an SP bet it is set by GRV's SP. A rule is:
- chosen on the first 60% of race days (300+ bets and a profit)
- scored once on the last 40%, split into halves, with z = return over its standard error. With no edge, about 2.3%
  of chosen rules reach z >= 2 by luck.
- re-chosen every month on the 12 months before, then bet (a runner once per bet, however many rules pick it), as
  Test 42 did

65,285 races, 455,998 runners with a BSP on every runner and GRV's SP: choosing on 2020-01-01 to 2024-02-05 (39,749 races), scored once on 2024-02-06 to 2026-10-31 (25,536 races), halves split at 2025-07-11. Betfair's pre-play prices on 100% of runners.

Races by Betfair's scheduled hour (a check that it is Melbourne's clock): 8h 90, 9h 315, 10h 481, 11h 1,733, 12h 2,208, 13h 2,195, 14h 2,730, 15h 3,010, 16h 2,975, 17h 3,294, 18h 3,409, 19h 3,826, 20h 3,748, 21h 3,110, 22h 1,999, 23h 19

| bet | rules with 300+ bets on the choosing years | chosen (a profit there) | chosen, profit in the scored years | chosen, profit in both halves | chosen, z >= 2 on the scored years | z >= 2 expected by luck |
|---|---|---|---|---|---|---|
| back at BSP | 393 | 20 | 4 | 1 | 0 | 0.5 |
| lay at BSP | 393 | 39 | 9 | 4 | 0 | 0.9 |
| back at GRV's SP | 389 | 0 | 0 | 0 | 0 | 0.0 |

All bets: 1,175 rules tried, 59 chosen.

Every chosen rule with z >= 1.5 on the scored years, best first:

| rule | choosing years: bets, return, z | scored 1st half: bets, return | 2nd half: bets, return | scored: bets, A/E vs the price paid, return, z |
|---|---|---|---|---|
| lay at BSP: grade 4, $40-$100 | 2,503, +19.8%, +1.5 | 750, +17.3% | 927, +36.7% | 1,677, 0.617, +28.0%, +1.7 **both halves** |

### Re-chosen every month on the 12 months before (150+ bets and a profit there), then bet

| bet | rules chosen a month | half | bets | winners | A/E vs the price paid | return | units | months in profit |
|---|---|---|---|---|---|---|---|---|
| back at BSP | 50-89 | 1st | 51,466 | 6,043 | 1.000 | -7.1% | -3,664 | 2 of 18 |
| back at BSP | 50-89 | 2nd | 50,352 | 5,617 | 1.015 | -7.3% | -3,657 | 4 of 16 |
| back at BSP | 50-89 | all | 101,818 | 11,660 | 1.007 | -7.2% | -7,321 | 5 of 33 |
| lay at BSP | 57-96 | 1st | 57,911 | 7,615 | 0.991 | -6.5% | -3,752 | 2 of 18 |
| lay at BSP | 57-96 | 2nd | 54,833 | 7,100 | 0.989 | -5.3% | -2,912 | 4 of 16 |
| lay at BSP | 57-96 | all | 112,744 | 14,715 | 0.990 | -5.9% | -6,664 | 6 of 33 |
| back at GRV's SP | 2-10 | 1st | 3,060 | 314 | 0.892 | -16.0% | -489 | 4 of 18 |
| back at GRV's SP | 2-10 | 2nd | 3,399 | 318 | 0.808 | -25.1% | -852 | 3 of 16 |
| back at GRV's SP | 2-10 | all | 6,459 | 632 | 0.847 | -20.8% | -1,341 | 7 of 33 |

**Nothing beats luck.**
- 1,175 rules were tried and 59 chosen. None reached z >= 2 on the scored years, where luck alone would give 1.4. The
  best was a lay of grade 4 runners at $40-$100: +28.0% on 1,677 lays, z 1.7.
- Re-chosen every month, every bet loses:
  - **back at BSP:** -7.2% on 101,818 bets, A/E 1.007
  - **lay at BSP:** -5.9% on 112,744, A/E 0.990
  - **back at GRV's SP:** -20.8% on 6,459, A/E 0.847
- What the market's prices say on their own: at BSP every slice of the market is priced to within a percent or two,
  and commission takes the rest. GRV's SP is a much worse price, at A/E about 0.85.

**Betfair's own start times read as Melbourne's clock.** Races run from 8am to 11pm and peak at 7-8pm. That confirms
Test 41's finding that the Topaz start times had been read 10 or 11 hours late.

## Test 48: the bench, box x early speed and the draw (7 Nov 2026, gh topaz run 42301552708, `topaz_round29.py`, `BENCH_PAIRS=yes`)

The founder: "we know there are more boxes than 1 and 8 and then there's dogs that are fast and not fast". Test 47's
bench, plus:
- early speed on its own (fastest, 2nd-3rd or 4th+ in the field on past splits, and led early in half its runs)
- every box x early-speed rank
- every box x whether a quicker beginner is drawn inside it
- every early-speed rank x track

65,285 races, 455,998 runners with a BSP on every runner and GRV's SP: choosing on 2020-01-01 to 2024-02-05 (39,749 races), scored once on 2024-02-06 to 2026-10-31 (25,536 races), halves split at 2025-07-11. Betfair's pre-play prices on 100% of runners.

Races by Betfair's scheduled hour (a check that it is Melbourne's clock): 8h 90, 9h 315, 10h 481, 11h 1,733, 12h 2,208, 13h 2,195, 14h 2,730, 15h 3,010, 16h 2,975, 17h 3,294, 18h 3,409, 19h 3,826, 20h 3,748, 21h 3,110, 22h 1,999, 23h 19

Segments: 155 (with box x early speed, box x a quicker beginner inside, early speed x track)

| bet | rules with 300+ bets on the choosing years | chosen (a profit there) | chosen, profit in the scored years | chosen, profit in both halves | chosen, z >= 2 on the scored years | z >= 2 expected by luck |
|---|---|---|---|---|---|---|
| back at BSP | 877 | 108 | 28 | 9 | 0 | 2.5 |
| lay at BSP | 877 | 137 | 38 | 16 | 1 | 3.2 |
| back at GRV's SP | 867 | 10 | 2 | 0 | 0 | 0.2 |

All bets: 2,621 rules tried, 255 chosen.

Every chosen rule with z >= 1.5 on the scored years, best first:

| rule | choosing years: bets, return, z | scored 1st half: bets, return | 2nd half: bets, return | scored: bets, A/E vs the price paid, return, z |
|---|---|---|---|---|
| lay at BSP: box 4, no quicker beginner inside it, $40-$100 | 714, +1.9%, +0.1 | 231, +53.9% | 234, +75.8% | 465, 0.357, +64.9%, +4.1 **both halves** |
| back at BSP: box 5, a quicker beginner drawn inside it, $8-$15 | 3,478, +0.8%, +0.2 | 1,202, +16.5% | 1,096, +8.4% | 2,298, 1.227, +12.7%, +1.9 **both halves** |
| lay at BSP: grade 4, $40-$100 | 2,503, +19.8%, +1.5 | 750, +17.3% | 927, +36.7% | 1,677, 0.617, +28.0%, +1.7 **both halves** |
| lay at BSP: track GEL, fastest early, $8-$15 | 678, +11.1%, +1.0 | 195, +23.1% | 212, +20.0% | 407, 0.756, +21.5%, +1.7 **both halves** |
| back at BSP: box 2, 4th+ fastest early, $8-$15 | 3,743, +2.0%, +0.4 | 1,248, +6.9% | 1,249, +13.5% | 2,497, 1.184, +10.2%, +1.6 **both halves** |

### Re-chosen every month on the 12 months before (150+ bets and a profit there), then bet

| bet | rules chosen a month | half | bets | winners | A/E vs the price paid | return | units | months in profit |
|---|---|---|---|---|---|---|---|---|
| back at BSP | 151-199 | 1st | 61,758 | 8,010 | 1.001 | -7.0% | -4,310 | 2 of 18 |
| back at BSP | 151-199 | 2nd | 60,725 | 7,892 | 1.008 | -7.5% | -4,553 | 3 of 16 |
| back at BSP | 151-199 | all | 122,483 | 15,902 | 1.004 | -7.2% | -8,863 | 4 of 33 |
| lay at BSP | 190-223 | 1st | 66,621 | 9,347 | 0.995 | -6.5% | -4,355 | 1 of 18 |
| lay at BSP | 190-223 | 2nd | 64,479 | 8,958 | 0.991 | -5.8% | -3,760 | 3 of 16 |
| lay at BSP | 190-223 | all | 131,100 | 18,305 | 0.993 | -6.2% | -8,116 | 4 of 33 |
| back at GRV's SP | 22-43 | 1st | 12,108 | 1,504 | 0.840 | -19.2% | -2,322 | 0 of 18 |
| back at GRV's SP | 22-43 | 2nd | 10,499 | 1,262 | 0.815 | -25.6% | -2,687 | 1 of 16 |
| back at GRV's SP | 22-43 | all | 22,607 | 2,766 | 0.828 | -22.2% | -5,009 | 1 of 33 |

**Nothing beats luck here either.**
- 2,621 rules were tried and 255 chosen. One reached z >= 2, where luck alone would give 5.9.
  - The one is a lay of box 4 runners with no quicker beginner inside them, at $40-$100: 465 lays, +64.9%, z 4.1.
  - On the choosing years the same lay made +1.9% (z 0.1), and with about three winners in the scored years its z is
    far less than it looks. A lay that rarely loses has a small spread until the loss comes.
- The five rules with z >= 1.5 all made a profit in both halves. Two of them are backs at BSP $8-$15 about the draw
  and early speed, the kind of thing a price might miss:
  - **box 5 with a quicker beginner drawn inside it:** 2,298 bets, A/E 1.227, +12.7%. That is +16.5% in the 1st half
    and +8.4% in the 2nd, after +0.8% on the choosing years.
  - **box 2 and 4th+ fastest early:** 2,497 bets, A/E 1.184, +10.2%. That is +6.9% and +13.5%, after +2.0%.
- Luck alone would put about 17 of the 255 at z >= 1.5 (6.7%), and here there are 5, so even these two are inside what
  luck makes.
- Re-chosen every month, every bet loses:
  - **back at BSP:** -7.2% on 122,483 bets
  - **lay at BSP:** -6.2% on 131,100
  - **back at GRV's SP:** -22.2% on 22,607

**Decision:** no market-only rule at BSP or GRV's SP. The two $8-$15 backs (box 5 with a quicker beginner inside it,
box 2 when slow away) can be logged on paper at no cost.

Across Tests 39 to 48, everything at BSP gives the same answer. The market alone does not pay: BSP is priced right in
every slice we can cut, and GRV's SP is far worse. The edge the card has, the 1.3x rule at GRV's SP (Tests 27, 37, 38,
43, 44), comes from the model's price, and the price it is bet at matters as much as the model. Hence the TAB opens.

## Test 49: the 1.3x rule at TAB's own prices, from Betwatch (13 Nov 2026, gh topaz run 43396526317, `topaz_round30.py`)

Founder, 13 Nov 2026: "we will win long term on opening ... Just have to get that data and then get a strategy".

> **Correction, the same night (Test 50).** The +44.7% below is not an edge at the open. 88% of the bets (930 of
> 1,051) were in races where a dog was scratched after TAB's market opened, against 27.5% of all races. Our model
> priced the field that ran, so it saw value in every dog left in once a strong one came out. TAB takes that back as
> a deduction, and after the deduction the rule LOST 10.5% flat (-335 Kelly units, 13 of 30 months in profit). The
> 78% of bets that shortened by BSP is mostly the same thing: a scratching shortens every dog left in.

**The data.** The `gh betwatch` pull (run 43380037426, 132 minutes) fetched every Victorian greyhound race from November
2022 to 12 November 2026. It holds 49 month files, all complete. A month is about 1,200-1,300 races and 8,500-9,600
runners, and TAB has price changes on 99-100% of runners in every month. Joined by date and dog name, round 30 reads
437,489 runners from 7 Nov 2022 to 12 Nov 2026.

**The test.** This is the production model (the weekly train's inputs, the half-weight label, 3,784 rounds by early
stopping, 168 inputs) on the standard split, scored on the last quarter. The 1.3x rule runs at three prices:
- GRV's SP, as before;
- TAB's first recorded price of the day;
- TAB's last recorded price before the jump.

For each price:
- **Blend:** ours is blended with that price's own book (normalised per race), fitted on the early-stopping months.
- **When it bets:** when the price is at least 1.3 times the blended price, with our blended price $2-$15.
- **Staking:** Kelly x75 on the chance halfway between the blend and that price's chance, cap 4, no commission.

| scored quarter | runners | races | TAB's first price on | races with it on every runner | hours from TAB's first price to the jump (median) | TAB's first book (median) | GRV's SP book (median) |
|---|---|---|---|---|---|---|---|
| 10 Jun 2024 to 12 Nov 2026 | 187,531 | 25,731 | 97.6% | 23,072 | 10.0 | 133% | 119% |

The first TAB price is a morning price: about 10 hours before a typical race. The book at that hour is loose, at 133%.

| price (blend: ours / that book) | half | bets | winners | A/E vs that price | flat ROI | units staked | Kelly ROI | units won | worst drawdown | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|
| GRV's SP (0.50 / 0.68) | 1st | 785 | 205 | 1.575 | +63.4% | 1,617 | +63.6% | +1,029 | 49 | 15 of 15 |
| GRV's SP (0.50 / 0.68) | 2nd | 774 | 189 | 1.646 | +72.8% | 1,326 | +80.9% | +1,072 | 37 | 14 of 16 |
| GRV's SP (0.50 / 0.68) | all | 1,559 | 394 | 1.608 | +68.1% | 2,944 | +71.4% | **+2,101** | 49 | 28 of 30 |
| TAB's first price (0.55 / 0.67) | 1st | 386 | 103 | 1.498 | +53.2% | 1,142 | +71.5% | +816 | 53 | 13 of 15 |
| TAB's first price (0.55 / 0.67) | 2nd | 665 | 166 | 1.420 | +39.7% | 2,143 | +45.1% | +967 | 54 | 15 of 16 |
| TAB's first price (0.55 / 0.67) | all | 1,051 | 269 | 1.449 | **+44.7%** | 3,285 | +54.3% | **+1,784** | 54 | 28 of 30 |
| TAB's last price before the jump (0.01 / 1.12) | all | 0 | | | | | | | | |

With the drift guard (no dog that drifted 1.3x or more from its shortest Betfair price before the off):
- **GRV's SP:** 1,001 bets, A/E 1.811, +99.6% flat, +2,005 units.
- **TAB's first price:** 808 bets, A/E 1.568, +59.3% flat, +1,731 units, 26 of 30 months in profit.

**The guard cannot be used at the open.** It reads the dog's drift up to the off, which is many hours after a bet at
TAB's first price.

At TAB's last price the blend gives ours a weight of 0.01 against TAB's 1.12, so the rule never bets. By the jump TAB's
price is as sharp as BSP, where our weight was -0.10 to 0.08 (Test 27) and -0.07 to 0.08 (Test 44).

**Closing-line value.** For the rule's bets, BSP is compared with the price taken:

| bets at | half | bets with a BSP | BSP shorter than the price taken | mean log(price taken / BSP) | A/E vs BSP |
|---|---|---|---|---|---|
| GRV's SP | 1st | 782 | 73.3% | +0.390 | 0.963 |
| GRV's SP | 2nd | 745 | 58.8% | +0.242 | 1.113 |
| GRV's SP | all | 1,527 | 66.2% | +0.318 | 1.029 |
| TAB's first price | 1st | 386 | 78.2% | +0.325 | 1.030 |
| TAB's first price | 2nd | 640 | 78.0% | +0.290 | 1.004 |
| TAB's first price | all | 1,026 | 78.1% | +0.304 | 1.014 |

**What it means.**
- **The rule pays at TAB's first price in both halves, on a price that could be bet.** The return is +44.7% flat on
  1,051 bets and +1,784 Kelly units over 30 months, 28 of them in profit.
- **The market comes to us.** Four bets in five shorten by the jump, and the price taken is on average about 35% above
  BSP (exp 0.304). At BSP the same dogs are about fair (A/E 1.014).
- **This fits Test 41.** The gap between our price and BSP is the late money, and at the open we are ahead of it.

**Not yet known, and each could shrink it:**
1. **Scratchings after the bet.** At 10 hours out the field is not final. A dog scratched later brings a fixed-odds
   deduction. Our model also priced the race knowing who actually ran and which boxes were vacant.
2. **Whether the first price stood.** Betwatch's first price is the first it saw, and TAB may have corrected it within
   minutes.
3. **TAB's limits.** Early fixed-odds markets carry small limits, and winning accounts are restricted. No data here
   can test that.

Round 32 tests the first two.

## Test 50: can TAB's first price be had? Scratchings and deductions (13 Nov 2026, gh topaz runs 43405429255 and 43414156636, `topaz_round32.py`)

Founder, the same night: "Did you apply 6c to every bet?" Test 49 had taken nothing off.

This uses Test 49's model and rule. The rule's 1,051 bets at TAB's first price were checked three ways.

**Scratchings.** In 27.5% of the scored races a runner was scratched after TAB's market opened. Every one of those
scratched dogs had a TAB price to deduct by.

**1. How long the first price stood**, for the 1,051 bets (minutes to TAB's next change of price):

| under 1 | under 5 | under 30 | under 60 | median | next change shorter |
|---|---|---|---|---|---|
| 4.9% | 21.8% | 43.7% | 50.3% | 59 min | 76.7% |

**2. Scratchings after the bet, and the deductions.** All bets are at TAB's first price, with Kelly stakes as struck.

TAB's deduction is read off the founder's own TAB records (data/live_bets). It is 100c over the scratched dog's price
at the scratching, rounded down, and at most 75c a race. That rule matches five of the six records ($12 8c, $14 7c,
$16 6c, $26 3c, $34 2c). It gives $17 5c where the record says 6c.

| bets | half | bets | winners | A/E vs the price | flat ROI | units staked | Kelly ROI | units won | months in profit |
|---|---|---|---|---|---|---|---|---|---|
| Test 49 as it was, nothing off | all | 1,051 | 269 | 1.449 | +44.7% | 3,285 | +54.3% | +1,784 | 28 of 30 |
| races with no runner scratched after the open | 1st | 65 | 15 | 1.266 | +5.8% | 70 | +47.5% | +33 | 7 of 15 |
| races with no runner scratched after the open | 2nd | 56 | 17 | 1.777 | +63.8% | 67 | +51.4% | +35 | 9 of 15 |
| races with no runner scratched after the open | all | 121 | 32 | 1.494 | +32.6% | 138 | +49.4% | +68 | 16 of 30 |
| races with one or more scratched after the open | all | 930 | 237 | 1.443 | +46.2% | 3,148 | +54.5% | +1,716 | 27 of 30 |
| 6c in the dollar off every bet's winnings | 1st | 386 | 103 | 1.498 | +45.6% | 1,142 | +63.0% | +720 | 13 of 15 |
| 6c in the dollar off every bet's winnings | 2nd | 665 | 166 | 1.420 | +32.8% | 2,143 | +38.0% | +815 | 13 of 16 |
| 6c in the dollar off every bet's winnings | all | 1,051 | 269 | 1.449 | +37.5% | 3,285 | +46.7% | +1,535 | 26 of 30 |
| the scratched dogs' share of TAB's opening book off the winnings | all | 1,051 | 269 | 1.449 | +1.8% | 3,285 | +4.0% | +131 | 17 of 30 |
| **TAB's deduction (100c over the scratched dog's price)** | 1st | 386 | 103 | 1.498 | -3.6% | 1,142 | +1.6% | +18 | 11 of 15 |
| **TAB's deduction** | 2nd | 665 | 166 | 1.420 | -14.5% | 2,143 | -16.5% | -353 | 3 of 16 |
| **TAB's deduction** | all | 1,051 | 269 | 1.449 | **-10.5%** | 3,285 | **-10.2%** | **-335** | 13 of 30 |

**3. Did BSP come in under the price?** BSP is compared with the price taken and with the price paid after TAB's
deduction:

| races | half | bets with a BSP | BSP under the price taken | BSP under the price paid | mean log(price taken / BSP) | mean log(price paid / BSP) | A/E vs BSP |
|---|---|---|---|---|---|---|---|
| every race | all | 1,026 | 801 (78.1%) | 339 (33.0%) | +0.304 | -0.181 | 1.014 |
| no scratching after the open | 1st | 65 | 42 (64.6%) | 42 (64.6%) | +0.220 | +0.220 | 0.927 |
| no scratching after the open | 2nd | 55 | 31 (56.4%) | 31 (56.4%) | +0.100 | +0.100 | 1.385 |
| no scratching after the open | all | 120 | 73 (60.8%) | 73 (60.8%) | +0.165 | +0.165 | 1.117 |
| a scratching after the open | all | 906 | 728 (80.4%) | 266 (29.4%) | +0.322 | -0.227 | 1.001 |

**What it means.**
- **The bets cluster where TAB's market changed.** The rule put 88% of its bets into races where a dog was scratched
  after the open, against 27.5% of races overall. Our model prices the field that ran. When a strong dog is scratched,
  every dog left in looks overpriced at TAB's opening price.
- **TAB's deduction takes it back, and more.** Paid as TAB pays, the rule lost 10.5% flat and 335 Kelly units, with
  the second half at -14.5%. A flat 6c on every bet (+37.5%) understates the deductions badly. These bets sit in races
  where a favourite came out, and that is where the deductions are biggest.
- **Most of the 78% is the scratching too.** Against the price paid, BSP came in under it on only 33% of bets.
- **What is left is too small to call.** In races with no scratching after the open, 121 bets made +32.6% flat, with
  A/E vs BSP 1.117 and BSP under the price on 61% of them. But only 16 of 30 months were in profit, and the first half
  was +5.8%.
- **About the first price itself.** It stood a median of 59 minutes. On 22% of bets it changed within 5 minutes, and
  when it changed it shortened three times in four.

**What next.** Round 33 rebuilds each race as it stood at the bet:
- each dog scratched later goes back in at TAB's chance for it;
- our chances for the rest are scaled to make room;
- every bet is paid after TAB's deduction.

That is what the live card already does, because it prices the declared field the night before. Round 31 (every
rule at TAB's prices) was re-run with TAB's deduction on every return.

## Test 51: the rule on the field as it stood when the bet was struck (13 Nov 2026, gh topaz run 43416687768, `topaz_round33.py`)

Founder: "Well keep testing and get better".

The model prices the field that ran. A bettor at TAB's open bets into the field in the market then, which includes dogs
scratched later. That bettor is paid after TAB's deduction for them. Three versions of the 1.3x rule run side by side,
on Test 49's model and split:
- **A:** the field that ran, nothing deducted (Test 49 as it was).
- **B:** the field that ran, paid after TAB's deduction (Test 50's table).
- **C:** the field at the bet, paid after TAB's deduction:
  - each dog scratched later goes back in at TAB's chance for it;
  - ours for the dogs that ran is scaled by (1 - that chance);
  - the blend is fitted on early-stopping races with no scratching after the bet, then applied over the whole field at
    the bet.

C assumes we would have rated a scratched dog as TAB did, since we have no price of our own for a dog that did not run.

| bet time | version | half | bets | winners | A/E vs the price | flat ROI | units staked | Kelly ROI | units won | months in profit |
|---|---|---|---|---|---|---|---|---|---|---|
| TAB's first price | A (0.54 / 0.66) | all | 1,047 | 266 | 1.454 | +44.4% | 3,263 | +53.9% | +1,760 | 28 of 30 |
| TAB's first price | B | all | 1,047 | 266 | 1.454 | -10.7% | 3,263 | -10.4% | -340 | 13 of 30 |
| TAB's first price | **C (0.54 / 0.67)** | 1st | 65 | 16 | 1.356 | +9.6% | 72 | +49.8% | +36 | 6 of 14 |
| TAB's first price | **C** | 2nd | 66 | 17 | 1.560 | +36.1% | 74 | +43.6% | +32 | 9 of 15 |
| TAB's first price | **C** | all | 131 | 33 | 1.454 | **+23.0%** | 146 | +46.6% | **+68** | 15 of 29 |
| TAB's first price | C, no scratching after the bet | all | 110 | 29 | 1.529 | +33.6% | 123 | +49.7% | +61 | 15 of 29 |
| TAB's first price | C, a scratching after the bet | all | 21 | 4 | 1.074 | -33.0% | 23 | +30.3% | +7 | 4 of 11 |
| TAB's first price | C at 1.1x | all | 241 | 62 | 1.326 | +21.7% | 186 | +44.0% | +82 | 17 of 30 |
| TAB's first price | C at 1.2x | all | 239 | 62 | 1.333 | +22.8% | 183 | +45.9% | +84 | 17 of 30 |
| TAB's first price | C at 1.5x | all | 14 | 3 | 1.442 | +42.9% | 33 | +38.5% | +13 | 3 of 10 |
| 30 minutes after the open | A (0.29 / 0.97) | all | 493 | 149 | 1.599 | +71.4% | 1,891 | +68.1% | +1,288 | 23 of 28 |
| 30 minutes after the open | B | all | 493 | 149 | 1.599 | -12.9% | 1,891 | -14.3% | -271 | 8 of 28 |
| 30 minutes after the open | C (0.28 / 0.99) | all | 4 | 3 | 3.166 | +175.0% | 15 | +185.7% | +29 | 3 of 3 |
| 60 minutes after the open | A (0.27 / 1.00) | all | 445 | 137 | 1.625 | +76.8% | 1,712 | +73.3% | +1,254 | 23 of 28 |
| 60 minutes after the open | B | all | 445 | 137 | 1.625 | -5.2% | 1,712 | -6.3% | -109 | 11 of 28 |
| 60 minutes after the open | C (0.25 / 1.02) | all | 30 | 11 | 1.980 | +95.7% | 118 | +99.7% | +117 | 10 of 10 |

In version C at 1.3x, BSP is compared with the price paid after TAB's deduction:

| bet time | half | bets with a BSP | BSP under the price paid | mean log(price paid / BSP) | A/E vs BSP |
|---|---|---|---|---|---|
| TAB's first price | 1st | 65 | 43 (66.2%) | +0.272 | 0.915 |
| TAB's first price | 2nd | 65 | 37 (56.9%) | +0.092 | 1.163 |
| TAB's first price | all | 130 | 80 (61.5%) | +0.182 | 1.024 |
| 60 minutes after the open | all | 28 | 24 (85.7%) | +0.321 | 1.286 |

**What it means.**
- **Priced as a bettor at the open would have priced it, the rule still profits, but on few bets.** It made 131 bets in
  30 months (about four a month), at +23.0% flat. The Kelly stakes are small, so +46.6% Kelly is only +68 units. Only
  15 of 29 months were in profit, and the first half was +9.6%. At about one standard error from zero, that is not
  enough to call an edge.
- **Nearly all of Test 49 came from the field changing after the open.** A made 1,047 bets and C made 131. TAB's
  opening book runs at about 133%. Once the field is priced as it stood, TAB rarely opens a dog at 1.3x our price.
- **The bets C makes do beat BSP.** BSP was under the price paid on 61.5% of them, and the price paid averaged about
  20% above BSP (exp 0.182).
- **Waiting does not help.** By 30 to 60 minutes after the open, ours has a blend weight of only 0.25-0.28, and C makes
  4 and 30 bets. That is too few to read.
- **Next.**
  - **The live card** already prices the declared field the night before, so its bets at TAB's open are the honest
    test going forward.
  - **More prices at the open.** One bookmaker at a 133% book rarely leaves 1.3x. Round 31 (every rule at TAB's,
    Sportsbet's and Ladbrokes' first prices, after deductions) prices the field that ran. Its market-only rules are
    fair as they stand, and its model rules need the field at the bet (round 34).

## Test 52: every rule at TAB's prices, paid after TAB's deduction (13 Nov 2026, gh topaz run 43414576249, `topaz_round31.py`)

Founder: "Well try all rules", then "Did you apply 6c to every bet?"

**The test.**
- **The model:** the production model, refitted every 6 months from November 2022 on every race before. Every price is
  out of sample: nine refits, the last fitted on 103,730 races.
- **The bench:** 32,981 races with TAB's first and last price on every runner.
  - Rules are chosen on 1 May 2023 to 12 Jun 2025 (18,979 races).
  - They are scored once on 13 Jun 2025 to 12 Nov 2026 (14,002 races), with the halves split at 11 Mar 2026.
- **The prices:** three, all paid after TAB's deduction for the dogs scratched after the price was struck (Test 50's
  table):
  - TAB's first price;
  - TAB's last price before the jump;
  - the best first price of TAB, Sportsbet and Ladbrokes.
- **The rules:** 143 segments x price bands x bets, 24,024 rules in all.
  - The bets are every runner, our top pick, and the price at 1.0, 1.1, 1.2, 1.3, 1.5 or 2.0 times our blended price.
  - Our blended price is ours blended each month with that price's own book, fitted on the 6 months before.

**What is fair here and what is not.**
- **The every-runner rules are fair.** They use no model, so the field does not matter.
- **The rules that use ours are not fair.** Ours priced the field that ran, not the field at the bet. Test 51 shows how
  far that moves the 1.3x rule: 1,047 bets at -10.7% on the field that ran, against 131 bets at +23.0% on the field at
  the bet. Round 34 re-runs every rule on the field at the bet.

In 22.1% of bench races a runner was scratched after TAB's open. TAB's deduction in those races was a median 13c in the
dollar.

**Log loss on the 32,452 bench races where every book prices every runner** (lower is better; ours knew the final field,
which flatters it):

| book | log loss | less TAB's first book |
|---|---|---|
| ours | 1.5761 | -0.0037 |
| ours blended with TAB's first book | 1.5496 | -0.0302 |
| ours blended with TAB's last book | 1.4973 | -0.0824 |
| TAB's first book | 1.5797 | 0 |
| TAB's last book | 1.5014 | -0.0784 |
| GRV's SP | 1.5493 | -0.0304 |
| BSP | 1.4868 | -0.0930 |

**Every runner, $1.50-$100, by bet** (returns after TAB's deduction):

| price | bet | choosing: bets, return | scored 1st half: bets, return | 2nd half: bets, return | scored: bets, A/E vs the price taken, return, z |
|---|---|---|---|---|---|
| TAB's first price | every runner | 132,886, -34.0% | 48,076, -36.8% | 48,229, -37.4% | 96,305, 0.770, -37.1%, -54.2 |
| TAB's first price | our top pick | 17,908, -9.4% | 6,563, -12.2% | 6,665, -12.4% | 13,228, 0.916, -12.3%, -12.3 |
| TAB's first price | price 1x ours or more | 11,332, +6.3% | 2,603, -12.4% | 2,213, -8.7% | 4,816, 1.109, -10.7%, -5.0 |
| TAB's first price | price 1.1x ours or more | 5,398, +18.0% | 1,171, -17.8% | 948, -11.9% | 2,119, 1.217, -15.1%, -4.8 |
| TAB's first price | price 1.2x ours or more | 2,710, +26.9% | 606, -14.1% | 513, -16.7% | 1,119, 1.337, -15.3%, -3.5 |
| TAB's first price | price 1.3x ours or more | 1,459, +36.5% | 350, -16.9% | 295, -18.5% | 645, 1.479, -17.6%, -3.3 |
| TAB's first price | price 1.5x ours or more | 519, +62.6% | 138, -8.5% | 114, -38.8% | 252, 1.584, -22.2%, -2.8 |
| TAB's first price | price 2x ours or more | 69, +149.6% | 22, -16.9% | 14, +22.5% | 36, 2.469, -1.6%, -0.1 |
| TAB's last price before the jump | every runner | 130,153, -27.3% | 47,159, -28.0% | 47,377, -29.4% | 94,536, 0.802, -28.7%, -31.3 |
| TAB's last price before the jump | our top pick | 16,970, -14.3% | 6,097, -13.7% | 6,186, -13.3% | 12,283, 0.870, -13.5%, -13.4 |
| TAB's last price before the jump | price 1x ours or more | 3, +76.2% | 0 | 0 | 0 |
| best first price of the three | every runner | 132,941, -30.3% | 48,025, -34.2% | 48,185, -34.7% | 96,210, 0.801, -34.5%, -47.4 |
| best first price of the three | our top pick | 18,147, -5.2% | 6,625, -9.7% | 6,723, -10.0% | 13,348, 0.944, -9.8%, -9.6 |
| best first price of the three | price 1x ours or more | 16,990, +0.8% | 3,660, -11.6% | 3,262, -11.4% | 6,922, 1.052, -11.6%, -4.2 |
| best first price of the three | price 1.1x ours or more | 8,643, +10.7% | 1,606, -12.9% | 1,356, -8.0% | 2,962, 1.155, -10.7%, -2.0 |
| best first price of the three | price 1.2x ours or more | 4,454, +22.2% | 816, -19.3% | 711, -8.4% | 1,527, 1.263, -14.2%, -2.3 |
| best first price of the three | price 1.3x ours or more | 2,454, +34.6% | 460, -16.7% | 411, -5.2% | 871, 1.402, -11.3%, -1.2 |
| best first price of the three | price 1.5x ours or more | 924, +53.1% | 182, +6.5% | 154, -22.1% | 336, 1.646, -6.6%, -0.5 |
| best first price of the three | price 2x ours or more | 159, +155.6% | 34, +5.7% | 23, +57.2% | 57, 2.528, +26.5%, +0.6 |

At TAB's last price the 1.1x to 2x rules made no bets at all, in any year. By the jump our blend is TAB's book, so
TAB's price is never above our price.

**Chosen on the first years, scored once on the rest.** A rule is chosen when it had 300 or more bets and a profit in
the choosing years:

| price | rules with 300+ bets | chosen | chosen, profit in the scored years | chosen, profit in both halves | chosen, z >= 2 in the scored years | z >= 2 expected by luck |
|---|---|---|---|---|---|---|
| TAB's first price | 1,579 | 353 | 36 | 11 | 0 | 8.1 |
| TAB's last price before the jump | 1,162 | 1 | 0 | 0 | 0 | 0.0 |
| best first price of the three | 1,810 | 496 | 64 | 19 | 0 | 11.4 |

**Re-chosen every month** on the 12 months before (150 or more bets and a profit there), then bet:

| price | rules chosen a month | half | bets | winners | A/E vs the price taken | return | units | months in profit |
|---|---|---|---|---|---|---|---|---|
| TAB's first price | 22-69 | 1st | 3,214 | 1,055 | 0.999 | -15.7% | -505 | 1 of 10 |
| TAB's first price | 22-69 | 2nd | 2,698 | 979 | 1.022 | -6.7% | -181 | 2 of 9 |
| TAB's first price | 22-69 | all | 5,912 | 2,034 | 1.010 | -11.6% | -686 | 3 of 18 |
| TAB's last price before the jump | 10-22 | all | 4,531 | 884 | 0.855 | -27.1% | -1,227 | 1 of 18 |
| best first price of the three | 62-206 | 1st | 6,444 | 1,999 | 0.969 | -13.5% | -871 | 1 of 10 |
| best first price of the three | 62-206 | 2nd | 5,161 | 1,605 | 0.944 | -15.2% | -786 | 0 of 9 |
| best first price of the three | 62-206 | all | 11,605 | 3,604 | 0.958 | -14.3% | -1,657 | 1 of 18 |

**What it means.**
- **Backing at the open costs about 35c in the dollar.** Every runner at TAB's first price returned -37.1% after the
  deduction, and the best of three bookmakers -34.5%. TAB's last price costs less, at -28.7%. That is the price of
  betting blind at the open, and every rule has to beat it.
- **No rule survives choosing and scoring.** Of the 849 rules chosen at the open (353 at TAB's first price, 496 at the
  best of three), none reached z 2 in the scored years. Luck alone would give about 19, so the profits in the choosing
  years were noise.
- **Re-choosing every month loses too.** It lost 11.6% at TAB's first price and 14.3% at the best of three, with 3 and
  1 of 18 months in profit.
- **The model rules here lose, but they are not the honest test.** At 1.3x the choosing years made +36.5% and the
  scored years -17.6%. These bets sit in races where a dog came out later (Test 50). Round 34 prices the field as it
  stood at the bet.
- **A/E above 1 with a loss is the deduction.** The 1.3x rule's winners came in 48% more often than TAB's first price
  said (A/E 1.479). TAB's deduction then took more than that edge back.
- **On log loss ours beat TAB's opening book, but only just.** Ours scored 1.5761 against 1.5797, and that is with ours
  knowing the final field. Blended, the two scored 1.5496, about level with GRV's SP (1.5493). BSP (1.4868) and TAB's
  last book (1.5014) are well ahead of both. The market learns a lot between the morning and the jump.

## Test 53: every rule on the field at the bet, and the shape of Betwatch's open (13 Nov 2026, gh topaz runs 43422534285 and 43447282313, `topaz_round34.py` and `topaz_round35.py`)

Founder: "Well keep testing and get better".

**The test (round 34).** This is Test 52's walk-forward, refitted every 6 months from November 2022. Each race is rebuilt
as it stood at TAB's first price, the way Test 51's version C does it:
- each dog scratched later goes back in at TAB's chance for it, and ours for the rest is scaled to make room;
- the blend with TAB's book is refitted each month on the 6 months before, on races with nothing scratched after the
  open;
- every return is after TAB's deduction.

That covers 32,548 races from 1 May 2023 to 12 Nov 2026. In 21.7% of them a dog was scratched after the open, and the
deduction there was a median 13c.

**Log loss on the 25,130 races with nothing scratched after the open** (there the field at the bet is the field that
ran):

| book | log loss | less TAB's first book |
|---|---|---|
| ours | 1.5985 | -0.0030 |
| ours blended with TAB's first book | 1.5719 | -0.0296 |
| TAB's first book | 1.6016 | 0 |
| GRV's SP | 1.5671 | -0.0345 |
| BSP | 1.5061 | -0.0954 |

**The card's rule** (1.3x, our blended price $2-$15, Kelly x75 cap 4), after TAB's deduction. The halves split at 3 Mar
2025:

| price | half | bets | winners | A/E vs the price taken | flat ROI | units staked | Kelly ROI | units won | months in profit |
|---|---|---|---|---|---|---|---|---|---|
| TAB's first price | 1st | 723 | 137 | 1.310 | +53.0% | 944 | +69.9% | +659 | 13 of 19 |
| TAB's first price | 2nd | 10 | 3 | 1.580 | +15.1% | 15 | +67.5% | +10 | 3 of 9 |
| TAB's first price | all | 733 | 140 | 1.314 | +52.5% | 959 | +69.8% | +669 | 16 of 28 |
| best first price of TAB, Sportsbet and Ladbrokes | 1st | 1,269 | 246 | 1.349 | +52.4% | 2,528 | +63.6% | +1,608 | 20 of 22 |
| best first price of TAB, Sportsbet and Ladbrokes | 2nd | 158 | 20 | 1.026 | +10.9% | 502 | +13.4% | +67 | 9 of 20 |
| best first price of TAB, Sportsbet and Ladbrokes | all | 1,427 | 266 | 1.318 | +47.8% | 3,031 | +55.3% | +1,675 | 29 of 42 |

**Every rule, on the field at the bet.** Rules were chosen on 1 May 2023 to 12 Jun 2025 (18,719 races) and scored once
on 13 Jun 2025 to 12 Nov 2026 (13,829 races), with the halves split at 12 Mar 2026. All returns are after TAB's
deduction:

| price | bet | choosing: bets, return | scored 1st half: bets, return | 2nd half: bets, return | scored: bets, A/E vs the price taken, return, z |
|---|---|---|---|---|---|
| TAB's first price | every runner | 130,601, -33.9% | 47,052, -36.6% | 47,714, -37.4% | 94,766, 0.771, -37.0%, -53.8 |
| TAB's first price | our top pick | 17,396, -9.2% | 6,247, -12.2% | 6,396, -12.2% | 12,643, 0.908, -12.2%, -12.0 |
| TAB's first price | price 1x ours or more | 8,862, +12.0% | 907, +1.1% | 457, +11.7% | 1,364, 1.054, +4.7%, +1.1 |
| TAB's first price | price 1.1x ours or more | 3,800, +30.4% | 148, -24.2% | 37, +90.7% | 185, 1.019, -1.2%, -0.1 |
| TAB's first price | price 1.2x ours or more | 1,793, +40.4% | 24, +14.4% | 8, -6.2% | 32, 1.158, +9.2%, +0.3 |
| TAB's first price | price 1.3x ours or more | 883, +61.3% | 3, +26.9% | 4, -12.5% | 7, 1.302, +4.4%, +0.1 |
| TAB's first price | price 1.5x ours or more | 277, +134.5% | 1, -100.0% | 1, -100.0% | 2, 0.000, -100.0%, 0.0 |
| best first price of the three | every runner | 130,661, -30.1% | 47,003, -33.9% | 47,672, -34.7% | 94,675, 0.802, -34.3%, -47.0 |
| best first price of the three | our top pick | 17,635, -4.9% | 6,308, -9.7% | 6,454, -9.7% | 12,762, 0.936, -9.7%, -9.3 |
| best first price of the three | price 1x ours or more | 14,116, +4.4% | 1,818, -4.4% | 1,310, -3.7% | 3,128, 0.992, -4.1%, -0.8 |
| best first price of the three | price 1.1x ours or more | 6,638, +17.6% | 467, -4.8% | 354, +17.9% | 821, 0.962, +5.0%, +0.3 |
| best first price of the three | price 1.2x ours or more | 3,195, +31.7% | 165, -30.6% | 164, +10.5% | 329, 0.869, -10.1%, -0.4 |
| best first price of the three | price 1.3x ours or more | 1,664, +51.2% | 72, -12.9% | 100, -12.5% | 172, 1.020, -12.6%, -0.5 |
| best first price of the three | price 1.5x ours or more | 584, +88.9% | 27, +21.2% | 38, +15.8% | 65, 1.478, +18.0%, +0.4 |
| best first price of the three | price 2x ours or more | 94, +242.5% | 6, -100.0% | 7, +171.4% | 13, 1.977, +46.2%, +0.3 |

| price | rules with 300+ bets | chosen | chosen, profit in the scored years | chosen, profit in both halves | chosen, z >= 2 in the scored years | z >= 2 expected by luck |
|---|---|---|---|---|---|---|
| TAB's first price | 1,446 | 288 | 148 | 74 | 2 | 6.6 |
| best first price of the three | 1,670 | 466 | 131 | 40 | 0 | 10.7 |

The two that reached z 2 are both at TAB's first price at 1x ours: grade 5 at $5-$8 (73 bets, +72.6%, z 2.4) and GRV's
top tip at $3-$5 (361 bets, +18.2%, z 2.0). Two against 6.6 by luck is noise.

Re-chosen every month on the 12 months before, the rules lost at both prices:
- TAB's first price: 3,842 bets, A/E 0.955, -7.2%, 5 of 18 months in profit.
- Best of the three: 9,586 bets, A/E 0.931, -12.4%, 1 of 18 months in profit.

**Why the bets stopped: Betwatch's open has three shapes (round 35).** Round 35 is a model-free audit. It checks every
runner in the field at TAB's first price, month by month, against Topaz's record of who ran:

| period | months | races | TAB's first price, hours before the jump (median) | runners with a TAB price | races with a scratching after the open | deduction there (median) | TAB's opening book (median) | runners at the open with no scratching time that did not run |
|---|---|---|---|---|---|---|---|---|
| Nov 2022 to Aug 2023 | 10 | 12,475 | 22.1 | 95.0% | 40.9% | 16c | 131.9% | 0.17 a race (6.6% of the book) |
| Sep 2023 to Jan 2025 | 17 | 21,076 | 9.3 | 88.8% | 9.3% | 12c | 134.2% | 0.13 a race (6.3% of the book) |
| Feb 2025 on | 22 | 26,234 | 10.5 | 97.2% | 44.7% | 13c | 135.3% | 0.10 a race (5.6% of the book) |

- **Uncounted non-runners were the first suspect, and they are not the cause.** A dog in TAB's opening book with no
  scratching time that did not run steals a share of the book and brings no deduction. It happens in 6-10% of races,
  takes about 6% of the book, and is steady across all three periods. Of the field-at-open runners with no scratching
  time, 97-99% ran in every year.
- **What changes is when Betwatch first sees TAB's price.**
  - **Sep 2023 to Jan 2025:** the first price comes about 9 hours out, after most scratchings. Only 9.3% of races have
    one later, and 11% of listed runners have no TAB price at all (the dogs already scratched). The field at the open is
    nearly the field that ran.
  - **Since Feb 2025:** TAB's first price is captured before the scratchings, with 44.7% of races having one later and
    97% of runners priced.
  - **Emergencies:** none appear before January 2024; since then about 0.7 a race.
- **The bets follow the periods.** Round 34's first half (May 2023 to Mar 2025) is mostly the 9-hour period. Its second
  half is the period since February 2025, in which the rule made 10 bets at TAB's first price in 20 months.

**What it means.**
- **At TAB's open now, the 1.3x rule almost never fires.** On the field as it stands at the bet, since February 2025, it
  made 10 bets at TAB's first price and 158 at the best of three (+10.9% flat, 9 of 20 months in profit).
- **The +53% in the first half is not yet an edge.** Most of it sits in a period when Betwatch's first price was
  struck after the scratchings. Either the market then really was that loose, or the shape of the data flatters it.
- **No other rule survives at the open either.** Two chosen rules reached z 2 against 6.6 by luck, and re-choosing
  every month lost at both prices.
- **Next: round 36.** It splits the card's rule by the three periods and prints each month's blend weights. It also
  holds the weights at Test 51's 0.54 / 0.67, which separates "TAB's opening prices moved" from "the monthly blend
  stopped trusting ours".

## Test 54: the card's rule at TAB's open by period, with the blend refitted and held (13 Nov 2026, gh topaz run 43448927681, `topaz_round36.py`)

Founder: "Well keep testing and get better".

**The question.** Round 34 made 723 of the card's bets at TAB's first price from May 2023 to March 2025 and 10 in the
20 months since. Round 35 found that Betwatch's open has three shapes. Did the bets stop because TAB's opening prices
moved, or because the blend, refitted each month, stopped trusting ours?

**The test.** This is round 34's walk-forward and field at the bet (32,548 races, 1 May 2023 to 12 Nov 2026, every
return after TAB's deduction). The card's rule runs two ways:
- **refitted monthly:** the blend with TAB's book is fitted each month on the 6 months before, as round 34 did;
- **held:** the blend is held at Test 51's weights, 0.54 ours and 0.67 TAB. Test 51 fitted them on Dec 2023 to Jun
  2024, so they are out of sample for the period since February 2025 and partly in sample before it. The live card's
  weights (0.51 / 0.66 with GRV's pre-race price, Test 27) are close to them.

This run also saved the walk-forward prices to the repository's Actions cache, so the next round reads them instead of
refitting for two hours.

**Month by month, at TAB's first price.** One month in each quarter is shown here; the run log has every month.

| month | races with a scratching after the open | blend weights refitted (ours / TAB) | TAB's first price 1.3x ours alone | 1.3x the refitted blend | card's bets |
|---|---|---|---|---|---|
| 2023-05 | 27.0% | 0.68 / 0.37 | 7.78% | 2.59% | 110 |
| 2023-08 | 25.9% | 0.69 / 0.43 | 7.75% | 1.82% | 89 |
| 2023-11 | 8.1% | 0.63 / 0.54 | 6.73% | 0.76% | 33 |
| 2024-02 | 6.0% | 0.62 / 0.53 | 8.10% | 0.71% | 27 |
| 2024-05 | 6.7% | 0.54 / 0.65 | 8.82% | 0.41% | 16 |
| 2024-08 | 5.4% | 0.51 / 0.72 | 4.32% | 0.06% | 3 |
| 2024-11 | 6.8% | 0.48 / 0.78 | 5.05% | 0.00% | 0 |
| 2025-02 | 24.4% | 0.46 / 0.78 | 4.78% | 0.02% | 1 |
| 2025-05 | 28.7% | 0.43 / 0.79 | 5.02% | 0.00% | 0 |
| 2025-08 | 32.2% | 0.39 / 0.83 | 4.42% | 0.00% | 0 |
| 2025-11 | 34.0% | 0.45 / 0.79 | 5.38% | 0.00% | 0 |
| 2026-02 | 36.2% | 0.41 / 0.85 | 4.71% | 0.00% | 0 |
| 2026-05 | 28.6% | 0.34 / 0.90 | 4.90% | 0.02% | 1 |
| 2026-08 | 26.2% | 0.34 / 0.88 | 5.17% | 0.00% | 0 |
| 2026-10 | 27.8% | 0.42 / 0.80 | 4.09% | 0.02% | 1 |

**The card's rule by period, after TAB's deduction, on every race:**

| period | price | blend | bets | winners | A/E vs the price taken | flat ROI | Kelly ROI | units won | months in profit |
|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 (open ~22 h out) | TAB's first price | refitted monthly | 446 | 78 | 1.280 | +48.6% | +73.6% | +433 | 4 of 4 |
| to Aug 2023 (open ~22 h out) | TAB's first price | held at 0.54 / 0.67 | 78 | 17 | 1.250 | +59.9% | +57.3% | +53 | 4 of 4 |
| to Aug 2023 (open ~22 h out) | best first price of three | refitted monthly | 628 | 107 | 1.288 | +46.3% | +61.6% | +657 | 4 of 4 |
| to Aug 2023 (open ~22 h out) | best first price of three | held at 0.54 / 0.67 | 184 | 42 | 1.393 | +68.5% | +85.3% | +344 | 3 of 4 |
| Sep 2023 to Jan 2025 (open ~9 h out) | TAB's first price | refitted monthly | 284 | 54 | 1.214 | +35.4% | +58.3% | +211 | 9 of 15 |
| Sep 2023 to Jan 2025 (open ~9 h out) | TAB's first price | held at 0.54 / 0.67 | 133 | 30 | 1.332 | +45.2% | +69.7% | +117 | 10 of 17 |
| Sep 2023 to Jan 2025 (open ~9 h out) | best first price of three | refitted monthly | 622 | 125 | 1.306 | +43.7% | +60.5% | +844 | 15 of 17 |
| Sep 2023 to Jan 2025 (open ~9 h out) | best first price of three | held at 0.54 / 0.67 | 423 | 94 | 1.409 | +59.0% | +64.6% | +697 | 14 of 17 |
| Feb 2025 on (open ~10.5 h out) | TAB's first price | refitted monthly | 13 | 5 | 1.910 | +79.9% | +89.6% | +14 | 5 of 10 |
| Feb 2025 on (open ~10.5 h out) | TAB's first price | held at 0.54 / 0.67 | 99 | 31 | 1.609 | +40.9% | +63.1% | +84 | 16 of 22 |
| Feb 2025 on (open ~10.5 h out) | best first price of three | refitted monthly | 176 | 23 | 1.022 | +16.1% | +14.9% | +84 | 10 of 21 |
| Feb 2025 on (open ~10.5 h out) | best first price of three | held at 0.54 / 0.67 | 331 | 62 | 1.208 | +11.8% | +15.0% | +125 | 11 of 22 |

**The same on races with nothing scratched after the open** (there the field at the bet is the field that ran):

| period | price | blend | bets | winners | A/E vs the price taken | flat ROI | Kelly ROI | units won | months in profit |
|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | TAB's first price | refitted monthly | 360 | 61 | 1.221 | +55.0% | +77.7% | +374 | 4 of 4 |
| to Aug 2023 | TAB's first price | held | 65 | 12 | 1.012 | +46.6% | +48.7% | +37 | 3 of 4 |
| to Aug 2023 | best of three | refitted monthly | 510 | 85 | 1.248 | +55.4% | +67.6% | +593 | 4 of 4 |
| to Aug 2023 | best of three | held | 149 | 30 | 1.199 | +56.9% | +71.5% | +230 | 3 of 4 |
| Sep 2023 to Jan 2025 | TAB's first price | refitted monthly | 259 | 48 | 1.191 | +36.6% | +63.4% | +208 | 9 of 15 |
| Sep 2023 to Jan 2025 | TAB's first price | held | 124 | 29 | 1.372 | +50.3% | +76.6% | +122 | 10 of 17 |
| Sep 2023 to Jan 2025 | best of three | refitted monthly | 570 | 112 | 1.274 | +43.6% | +63.1% | +808 | 14 of 17 |
| Sep 2023 to Jan 2025 | best of three | held | 393 | 88 | 1.406 | +60.3% | +66.7% | +668 | 14 of 17 |
| Feb 2025 on | TAB's first price | refitted monthly | 10 | 3 | 1.431 | +62.0% | +62.9% | +8 | 3 of 9 |
| Feb 2025 on | TAB's first price | held | 79 | 24 | 1.554 | +44.2% | +65.1% | +67 | 13 of 22 |
| Feb 2025 on | best of three | refitted monthly | 147 | 15 | 0.799 | -8.0% | -6.6% | -31 | 7 of 21 |
| Feb 2025 on | best of three | held | 272 | 45 | 1.080 | -2.6% | -2.0% | -14 | 8 of 22 |

**BSP against the price paid after TAB's deduction** (the card's rule at TAB's first price, blend refitted monthly):

| period | bets with a BSP | BSP under the price paid | mean log(price paid / BSP) | A/E vs BSP |
|---|---|---|---|---|
| to Aug 2023 | 446 | 344 (77.1%) | +0.335 | 0.835 |
| Sep 2023 to Jan 2025 | 282 | 234 (83.0%) | +0.368 | 0.810 |
| Feb 2025 on | 12 | 9 (75.0%) | +0.623 | 0.854 |

**What it shows.**
- **The bets stopped mostly because the blend moved, not the prices.** Refitted each month, the blend's weight on ours
  fell from 0.68 to about 0.35 and its weight on TAB's opening book rose from 0.37 to about 0.88. TAB's first price
  sits 1.3x ours alone about a third less often than in 2023 (about 5% of runners against about 7.8%). It sits 1.3x
  the refitted blend about a hundred times less often (0.02% against 2.6%).
- **Held at the card's weights, the rule still bets at TAB's open since February 2025, and won.** At TAB's first
  price it made 99 bets in 22 months, 31 winners against 19.3 expected at the prices taken (A/E 1.61). That is about 3
  standard deviations, +40.9% flat and +63.1% Kelly after the deduction, with 16 of 22 months in profit. On races with
  nothing scratched after the open it is 79 bets, A/E 1.55 and +44.2%, so the field-at-bet construction is not what
  makes it.
- **This is the honest test for the live card.** The card holds its weights (0.51 / 0.66) and does not refit them
  monthly. Round 34's "10 bets in 20 months" was the refitted blend, not the card.
- **The extra bets at the best of three lost.** When the weights are held, the best of three adds 232 bets that only
  Sportsbet or Ladbrokes priced at 1.3x. Those bets won 31 times and came out about break-even at best (the best-of-three
  bets include TAB's). A long opening price at TAB carried information that a long opening price at the other two did
  not.
- **The prices taken beat BSP by a wide margin.** BSP came in under the price paid on 75-83% of bets, by a mean of 0.34
  to 0.62 in log terms (prices about 40-85% longer than BSP). That is the closing-line value the opening strategy
  needs.

**What it means.**
- **Which blend to trust is now the question.** The refitted blend is the better forecaster over the whole field: it is
  fitted to log loss, and it says TAB's opening book has become more informative than ours. The held blend's bets are
  the dogs where ours disagrees with TAB, and they won at A/E 1.6. Both can be true: ours may be worse on average and
  better on the dogs where the two disagree most. It may also be luck, since 99 bets is a small sample.
- **Not yet a basis for a stake change.** This is one cell of twelve, picked because it answered the question. It is
  about 3 standard deviations, on 99 bets.
- **Next: round 37.** It checks whether the held blend's bets are real, reading the saved walk:
  - which blend has the lower log loss since February 2025;
  - what each book said those dogs' chances were against how often they won;
  - the ratio from 1.1 to 1.5 at both blends (a real edge should grow with the ratio);
  - closing-line value at the held blend;
  - how sensitive the result is to the two weights.

## Test 55: are the held blend's bets at TAB's open real? (13 Nov 2026, gh topaz run 43471804382, `topaz_round37.py`)

Test 54 found the card's rule, with the blend held at Test 51's weights (0.54 ours, 0.67 TAB), still bets at TAB's first
price since February 2025 and won; refitted each month the blend moved to about 0.35 ours / 0.88 TAB and stopped
betting. Five checks on the same field at the bet (32,548 races, 228,695 runners that ran, May 2023 to 12 Nov 2026).
The saved walk was not read: the data hash had changed since round 36 (a late correction to a day before `WALK_TO`
changes it), so the walk was refitted (161 minutes) and saved again as `47fecb2b5fac8c3c`. Its bets differ from Test 54's
by one (98 since February 2025, against 99).

**1. Log loss**, races with nothing scratched after the open where every book prices every runner (lower is better):

| period | races | ours alone | TAB's first book | blend refitted monthly | blend held at 0.54 / 0.67 | BSP |
|---|---|---|---|---|---|---|
| to Aug 2023 (open ~22 h out) | 2,386 | 1.5897 | 1.6154 | 1.5729 | 1.5701 | 1.4934 |
| Sep 2023 to Jan 2025 (open ~9 h out) | 11,151 | 1.5996 | 1.6093 | 1.5762 | 1.5763 | 1.5085 |
| Feb 2025 on (open ~10.5 h out) | 11,593 | 1.5992 | 1.5913 | 1.5676 | 1.5686 | 1.5065 |

**2. The card's bets (1.3x, TAB's first price): winners against each book's expected winners** (the sum of its chances
for those dogs; BSP's on the bets that have one):

| period | blend | bets | winners | the price taken | TAB's first book | ours alone | blend refitted | blend held | BSP |
|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | refitted | 424 | 80 | 56.8 | 43.3 | 110.1 | 83.2 | 69.2 | 87.3 |
| to Aug 2023 | held | 86 | 21 | 14.6 | 11.1 | 31.3 | 23.6 | 20.0 | 24.8 |
| Sep 2023 to Jan 2025 | refitted | 292 | 51 | 45.3 | 34.7 | 93.5 | 64.5 | 59.2 | 67.5 (on 290) |
| Sep 2023 to Jan 2025 | held | 142 | 32 | 24.3 | 19.1 | 53.1 | 35.6 | 33.8 | 38.6 |
| Feb 2025 on | refitted | 10 | 3 | 1.9 | 1.5 | 4.9 | 2.7 | 3.1 | 3.6 (on 9) |
| Feb 2025 on | held | 98 | 32 | 19.2 | 14.5 | 41.3 | 23.0 | 26.7 | 27.2 (on 96) |

**3. The ratio, at TAB's first price after TAB's deduction, every race** (the clean-race table is in the run log and
reads the same way):

| period | blend | ratio | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | held | 1.1 | 150 | 35 | 1.229 | +1.4 | +55.8% | +84.4% | +97 | 4 of 4 | 86.7% | +0.425 |
| to Aug 2023 | held | 1.2 | 149 | 35 | 1.247 | +1.5 | +56.8% | +85.2% | +98 | 4 of 4 | 86.6% | +0.427 |
| to Aug 2023 | held | 1.3 | 86 | 21 | 1.440 | +1.9 | +104.0% | +106.3% | +101 | 4 of 4 | 91.9% | +0.495 |
| to Aug 2023 | held | 1.5 | 10 | 4 | 4.243 | +3.4 | +634.3% | +477.9% | +72 | 3 of 3 | 90.0% | +0.732 |
| Sep 2023 to Jan 2025 | held | 1.1 | 246 | 58 | 1.236 | +1.8 | +39.3% | +61.4% | +124 | 11 of 17 | 83.2% | +0.369 |
| Sep 2023 to Jan 2025 | held | 1.2 | 242 | 57 | 1.235 | +1.8 | +38.5% | +57.3% | +113 | 11 of 17 | 83.3% | +0.372 |
| Sep 2023 to Jan 2025 | held | 1.3 | 142 | 32 | 1.316 | +1.7 | +40.0% | +64.6% | +111 | 10 of 17 | 85.9% | +0.441 |
| Sep 2023 to Jan 2025 | held | 1.5 | 17 | 5 | 2.555 | +2.4 | +208.8% | +199.6% | +86 | 5 of 8 | 100.0% | +0.952 |
| Feb 2025 on | held | 1.1 | 178 | 44 | 1.192 | +1.3 | +4.6% | +43.9% | +67 | 14 of 22 | 58.3% | +0.135 |
| Feb 2025 on | held | 1.2 | 176 | 44 | 1.205 | +1.4 | +5.8% | +45.2% | +69 | 14 of 22 | 58.6% | +0.137 |
| Feb 2025 on | held | 1.3 | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 67.7% | +0.255 |
| Feb 2025 on | held | 1.5 | 14 | 2 | 0.969 | -0.0 | -12.1% | -21.8% | -7 | 2 of 10 | 78.6% | +0.555 |
| to Aug 2023 | refitted | 1.3 | 424 | 80 | 1.409 | +3.4 | +64.1% | +78.2% | +445 | 4 of 4 | 76.9% | +0.333 |
| Sep 2023 to Jan 2025 | refitted | 1.3 | 292 | 51 | 1.126 | +0.9 | +27.3% | +54.8% | +200 | 9 of 15 | 82.8% | +0.359 |
| Feb 2025 on | refitted | 1.3 | 10 | 3 | 1.580 | +0.9 | +15.1% | +68.2% | +10 | 3 of 9 | 88.9% | +0.760 |

**4. Since February 2025, the held blend's bets (1.3x) month by month**: 98 bets, 32 winners against 19.2 expected at
the price taken, +47.1% flat, +82.6 Kelly units. Kelly units won by month, Feb 2025 to Nov 2026: +12.0, +2.6, +21.9,
+0.9, -1.8, +5.3, -4.9, +0.5, +6.1, -2.6, +5.6, -2.0, -5.7, +5.2, +15.4, +0.2, +0.7, +3.5, +10.4, +3.2, -7.5, +13.8
(16 of 22 in profit; the best month, April 2025, is 21.9 of the 82.6). Three to nine bets a month.

**5. Since February 2025, the rule over the two weights** (bets, A/E vs the price taken, flat ROI after the deduction;
a sensitivity, not a choice):

| ours \ TAB | 0.53 | 0.60 | 0.67 | 0.74 | 0.81 |
|---|---|---|---|---|---|
| 0.40 | 119, 1.11, +15% | 40, 0.99, -30% | 20, 1.40, +19% | 13, 1.41, +22% | 8, 1.26, -9% |
| 0.47 | 147, 1.35, +41% | 70, 1.09, -20% | 42, 1.72, +50% | 32, 1.72, +67% | 27, 1.83, +80% |
| 0.54 | 225, 1.39, +29% | 135, 1.45, +8% | 98, 1.67, +47% | 89, 1.69, +65% | 85, 1.88, +85% |
| 0.61 | 314, 1.23, +21% | 238, 1.23, +5% | 197, 1.36, +21% | 198, 1.42, +33% | 208, 1.39, +36% |
| 0.68 | 473, 1.17, +12% | 412, 1.18, +10% | 367, 1.15, +4% | 363, 1.15, +10% | 386, 1.11, +10% |

What it shows:

- **Neither blend is the better forecaster.** Since February 2025 the refitted blend's log loss is 1.5676 and the held
  blend's 1.5686; before that they tie or the held one is ahead. So the refit did not stop betting because the held
  weights forecast worse: both forecast about equally well over the whole field, and the refit's weight on TAB simply
  leaves no dog 1.3x long. (TAB's first book now beats ours alone, 1.5913 against 1.5992; in both earlier periods ours
  alone was ahead. Blended, both beat the better of the two alone by 0.017 to 0.024.)
- **The closing market agrees with the held bets.** On the 96 held bets since February 2025 with a BSP, BSP's own
  chances add to 27.2 winners where the prices taken add to 19.2: by the closing price these dogs were about 40% likelier
  to win than TAB's open said. 32 won. The same holds earlier, more strongly (BSP 38.6 against 24.3 taken; 24.8 against
  14.6), though there fewer won than BSP expected (32 of 38.6, 21 of 24.8). The held blend's own chances (26.7, 33.8,
  20.0) sit close to BSP's in every period, while ours alone runs far too high on the dogs it picks (41.3, 53.1, 31.3):
  the blend, not ours alone, is what is calibrated here.
- **The edge grows with the ratio where the luck cannot reach it.** BSP's lead over the price paid rises with the
  ratio in every period and at both blends (Feb 2025 on, held: mean log(price paid / BSP) +0.135, +0.137, +0.255,
  +0.555; BSP under the price paid on 58%, 59%, 68%, 79%). Winners rise with the ratio in both earlier periods; since
  February 2025 the 1.5x step (14 bets, 2 winners) does not, which 14 bets cannot settle.
- **It is not one month and not one pair of weights.** 16 of 22 months in profit, the best month a quarter of the total.
  24 of the 25 weight pairs beat the price taken (A/E 0.99 to 1.88) and 22 are in profit; the weak column is TAB at
  0.60, and the strongest results sit at ours 0.47 to 0.54 with TAB at 0.67 or more. The refit's own weights (about
  0.35 / 0.88) sit beyond the grid's corner at ours 0.40 / TAB 0.81, where the bets run out (8).

What it means: the held blend's bets at TAB's open since February 2025 look real by the measure that does not depend
on who won: the closing market priced them about 40% likelier than the price taken, and that gap widens with the
ratio. The winners came in above even BSP's expectation since February 2025 (32 against 27.2) and below it before,
so the profit to expect is the price gap, not the 47% that the last 22 months returned. It bets about once a week.
The live tracker (below) now records it against TAB's open every day. Next: hold `WALK_TO` a week back so a late
correction to recent days does not throw the saved walk away; and the card's own list, which is picked against GRV's
evening price, should give way to a TAB-open threshold for each dog (the tracker's first eight nights, below).

## Test 56: can the blend at TAB's open get better? The other books (15 Nov 2026, gh topaz run 43774607199, `topaz_round38.py`)

Founder, 15 Nov: "Well keep testing and lets get a fucking good model". Test 55's blend uses two inputs, ours and TAB's
first book. This gives it everything the field at the bet holds: the walk's winners twin (fitted on wins), and
Sportsbet's and Ladbrokes' first books (97% and 98% of the runners). Every blend is fitted on Test 51's window (Dec 2023
to Jun 2024, races with nothing scratched after the open) and held, so February 2025 on is out of sample; and the
two-input blend is also refitted each month on up to 6, 12 and 24 months. The walk was read from round 37's saved walk
(`WALK_CACHE_USE=47fecb2b5fac8c3c`, 297,345 of 297,345 runners), so the round took 29 minutes.

| blend | weights, fitted on Dec 2023 to Jun 2024 and held |
|---|---|
| A. ours + TAB | ours 0.55, TAB 0.65 |
| B. ours + twin + TAB | ours 0.41, twin 0.14, TAB 0.65 |
| C. ours + TAB + Sportsbet + Ladbrokes | ours 0.44, TAB -0.47, Sportsbet -0.14, Ladbrokes 1.39 |
| D. all five | ours 0.31, twin 0.14, TAB -0.47, Sportsbet -0.14, Ladbrokes 1.39 |

Log loss, races with nothing scratched after the open (lower is better):

| period | races | A | B | C | D | A refitted, 6 months | 12 months | 24 months | BSP |
|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | 2,386 | 1.5700 | 1.5694 | 1.5494 | 1.5489 | 1.5729 | 1.5727 | 1.5727 | 1.4934 |
| Sep 2023 to Jan 2025 | 11,151 | 1.5763 | 1.5759 | 1.5682 | 1.5677 | 1.5762 | 1.5765 | 1.5773 | 1.5085 |
| Feb 2025 on | 11,593 | 1.5688 | 1.5691 | 1.5595 | 1.5596 | 1.5676 | 1.5674 | 1.5678 | 1.5065 |

The card's rule at 1.3x at TAB's first price after TAB's deduction, every race (the clean-race table is in the log):

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | A | 95 | 22 | 1.422 | +1.9 | +89.5% | +106.8% | +113 | 4 of 4 | 91.6% | +0.513 |
| to Aug 2023 | B | 109 | 22 | 1.262 | +1.2 | +92.9% | +81.3% | +97 | 4 of 4 | 89.9% | +0.497 |
| to Aug 2023 | C | 1,014 | 224 | 1.457 | +6.3 | +58.6% | +67.7% | +1,473 | 4 of 4 | 89.1% | +0.404 |
| to Aug 2023 | D | 1,021 | 228 | 1.491 | +6.8 | +60.5% | +67.9% | +1,479 | 4 of 4 | 88.5% | +0.398 |
| to Aug 2023 | A refitted, 6 / 12 / 24 months | 424 / 411 / 411 | 80 / 79 / 79 | 1.409 / 1.439 / 1.439 | | +64.1% / +67.3% / +67.3% | | | | | |
| Sep 2023 to Jan 2025 | A | 157 | 36 | 1.373 | +2.1 | +51.2% | +64.9% | +125 | 10 of 17 | 86.5% | +0.443 |
| Sep 2023 to Jan 2025 | B | 174 | 40 | 1.343 | +2.1 | +43.0% | +69.3% | +145 | 12 of 17 | 85.5% | +0.422 |
| Sep 2023 to Jan 2025 | C | 1,250 | 259 | 1.408 | +6.2 | +45.4% | +58.4% | +1,280 | 15 of 17 | 84.2% | +0.332 |
| Sep 2023 to Jan 2025 | D | 1,257 | 260 | 1.396 | +6.0 | +43.5% | +61.2% | +1,351 | 15 of 17 | 84.5% | +0.331 |
| Sep 2023 to Jan 2025 | A refitted, 6 / 12 / 24 months | 292 / 406 / 484 | 51 / 67 / 81 | 1.126 / 1.116 / 1.147 | | +27.3% / +27.6% / +26.6% | | | | | |
| Feb 2025 on | A | 116 | 32 | 1.455 | +2.4 | +24.2% | +55.4% | +81 | 16 of 22 | 66.7% | +0.217 |
| Feb 2025 on | B | 120 | 34 | 1.514 | +2.8 | +36.6% | +64.6% | +97 | 16 of 22 | 61.9% | +0.190 |
| Feb 2025 on | C | 1,022 | 244 | 1.436 | +6.4 | +36.0% | +51.0% | +951 | 16 of 22 | 77.1% | +0.242 |
| Feb 2025 on | D | 1,024 | 241 | 1.409 | +6.0 | +34.0% | +53.5% | +999 | 18 of 22 | 76.2% | +0.233 |
| Feb 2025 on | A refitted, 6 / 12 / 24 months | 10 / 19 / 52 | 3 / 7 / 16 | 1.580 / 1.876 / 1.567 | | +15.1% / +65.2% / +28.3% | | | | | |

What it shows:

- **The winners twin adds almost nothing** (log loss 0.0004 better at best, worse since February 2025).
- **The other books look like a big step**: C's log loss is 0.009 to 0.021 better than A's in every period, and at
  1.3x it bets about ten times as often (1,022 bets since February 2025) at much the same A/E (1.44), z +6.4, 16 of 22
  months in profit, BSP under the price paid on 77%.
- **But its weights say what it is reading** (and Test 57 confirmed it was a look ahead; C and D are withdrawn):
  Ladbrokes +1.39, TAB -0.47, Sportsbet -0.14. That is "bet where Ladbrokes
  rates a dog above TAB's opening price", which is exactly what a blend would learn if Ladbrokes' first price comes
  later and knows more. Round 38 took each book's first price whenever Betwatch recorded it, not the price standing
  when TAB's first price was there to take. Until that is checked, **C and D are not a result**: round 39 measures when
  each book opens against TAB, and refits C with only the prices standing at TAB's first price, and at the moment all
  three are open.
- **A longer refit window keeps more bets but not the edge**: refitted monthly on up to 24 months the two-input blend made
  52 bets since February 2025 (A/E 1.57) against the held weights' 116; in September 2023 to January 2025 the refits'
  A/E was 1.12 to 1.15 against 1.37 held. Held weights stay the better choice.
- A's weights refitted on the window came out 0.55 / 0.65 (Test 51: 0.54 / 0.67, on slightly different data) and make
  116 bets since February 2025 against Test 55's 98: the result is sensitive to the TAB weight, as Test 55's grid showed.

## Test 57: the other books were a look ahead (16 Nov 2026, gh topaz run 43777833516, `topaz_round39.py`)

Test 56's other-books blend took each book's first price whenever Betwatch recorded it. Here each race is rebuilt at
the moment of the bet: at TAB's first price with the other books' prices standing then (a book not open yet gives no
price, and TAB's chance stands in), and at the moment all three books are open, with TAB's price, the other books'
prices and the field all as they stood then, and TAB's deduction for the dogs scratched after it. Every blend fitted on
Test 51's window and held, as in Test 56. Read from the same saved walk; 21 minutes.

**When each book opens**, race by race (the first price each book shows on any runner, against TAB's):

| period | races | Sportsbet open, hours after TAB's (median) | Ladbrokes | Sportsbet at or before TAB | Ladbrokes at or before TAB | all three open, hours after TAB's (median) | all three open before the jump | TAB's field priced by Sportsbet at TAB's open | by Ladbrokes |
|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | 12,450 | +0.2 | +0.3 | 10% | 8% | 0.3 | 100% | 10% | 7% |
| Sep 2023 to Jan 2025 | 21,063 | +0.0 | +0.0 | 14% | 13% | 0.0 | 98% | 14% | 12% |
| Feb 2025 on | 26,300 | +1.6 | +1.6 | 5% | 8% | 1.7 | 95% | 4% | 7% |

| blend | weights, fitted on Dec 2023 to Jun 2024 and held |
|---|---|
| at TAB's open, the other books' first prices whenever (Test 56's C) | ours 0.44, TAB -0.47, Sportsbet -0.14, Ladbrokes 1.39 |
| at TAB's open, prices standing then: A. ours + TAB | ours 0.55, TAB 0.65 |
| at TAB's open, prices standing then: C. ours + TAB + Sportsbet + Ladbrokes | ours 0.54, TAB -0.47, Sportsbet 0.49, Ladbrokes 0.64 |
| once all three are open: A | ours 0.48, TAB 0.74 |
| once all three are open: C | ours 0.45, TAB -0.40, Sportsbet -0.06, Ladbrokes 1.24 |

Log loss, races with nothing scratched after the bet (the two bet times are different race sets, so compare within one):

| period | at TAB's open: C, first prices whenever | A | C, prices standing then | BSP | once all three are open: A | C | BSP |
|---|---|---|---|---|---|---|---|
| to Aug 2023 | 1.5783 | 1.5999 | 1.6000 | 1.5296 | 1.5728 | 1.5712 | 1.5218 |
| Sep 2023 to Jan 2025 | 1.5681 | 1.5763 | 1.5763 | 1.5085 | 1.5691 | 1.5678 | 1.5070 |
| Feb 2025 on | 1.5594 | 1.5688 | 1.5686 | 1.5065 | 1.5274 | 1.5263 | 1.4739 |

The card's rule at 1.3x on TAB's price at the bet, after TAB's deduction, every race:

| period | bet | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| to Aug 2023 | TAB's first price | C, first prices whenever | 2,047 | 484 | 1.563 | +11.0 | +63.4% | +71.5% | +3,108 | 9 of 10 | 90.4% | +0.404 |
| to Aug 2023 | TAB's first price | A | 224 | 64 | 1.653 | +4.6 | +82.3% | +83.4% | +228 | 8 of 10 | 92.4% | +0.500 |
| to Aug 2023 | TAB's first price | C, prices standing then | 237 | 66 | 1.613 | +4.4 | +79.9% | +82.8% | +241 | 9 of 10 | 90.7% | +0.471 |
| to Aug 2023 | all three open | A | 33 | 8 | 1.127 | +0.4 | +48.5% | +13.2% | +7 | 6 of 10 | 93.9% | +0.371 |
| to Aug 2023 | all three open | C | 107 | 22 | 1.248 | +1.2 | +32.7% | +28.0% | +49 | 7 of 10 | 92.5% | +0.338 |
| Sep 2023 to Jan 2025 | TAB's first price | C, first prices whenever | 1,256 | 263 | 1.418 | +6.3 | +46.1% | +58.9% | +1,295 | 15 of 17 | 84.3% | +0.332 |
| Sep 2023 to Jan 2025 | TAB's first price | A | 157 | 36 | 1.373 | +2.1 | +51.2% | +64.9% | +125 | 10 of 17 | 86.5% | +0.443 |
| Sep 2023 to Jan 2025 | TAB's first price | C, prices standing then | 172 | 37 | 1.285 | +1.7 | +30.6% | +45.8% | +98 | 9 of 17 | 85.4% | +0.422 |
| Sep 2023 to Jan 2025 | all three open | A | 25 | 8 | 1.785 | +1.9 | +105.6% | +125.7% | +34 | 6 of 10 | 84.0% | +0.492 |
| Sep 2023 to Jan 2025 | all three open | C | 150 | 32 | 1.470 | +2.4 | +43.2% | +59.7% | +136 | 10 of 17 | 77.3% | +0.288 |
| Feb 2025 on | TAB's first price | C, first prices whenever | 1,025 | 243 | 1.431 | +6.3 | +35.6% | +50.8% | +956 | 16 of 22 | 76.8% | +0.240 |
| Feb 2025 on | TAB's first price | A | 116 | 32 | 1.455 | +2.4 | +24.2% | +55.4% | +81 | 16 of 22 | 66.7% | +0.217 |
| Feb 2025 on | TAB's first price | C, prices standing then | 125 | 34 | 1.523 | +2.8 | +25.2% | +58.3% | +89 | 15 of 22 | 61.5% | +0.161 |
| Feb 2025 on | all three open | A | 33 | 9 | 1.532 | +1.4 | +33.9% | +42.0% | +21 | 7 of 15 | 63.6% | +0.163 |
| Feb 2025 on | all three open | C | 107 | 23 | 1.388 | +1.8 | +19.9% | +47.2% | +74 | 12 of 22 | 68.9% | +0.154 |

(The first block's "to Aug 2023" rows differ from Test 56's because this rebuild keeps every race Betwatch has from May
2023, where Test 56 kept only the races its monthly refit priced. In the later periods A matches Test 56 to the bet;
the first-prices C differs by a few bets, because here the other books' first prices also cover dogs scratched later.)

What it shows:

- **Test 56's gain was a look ahead.** At TAB's first price Sportsbet and Ladbrokes have priced only 4% to 14% of the
  field; since February 2025 they open a median 1.6 hours after TAB. With only the prices standing at the bet, the
  four-book blend is the two-book blend (log loss 1.5686 against 1.5688, 125 bets against 116). The tenfold bets and the
  0.009 log loss came from prices that did not exist when TAB's first price could be taken.
- **Waiting for the other books does not pay.** Once all three are open (a median 1.7 hours after TAB's open since
  February 2025, 9.7 hours from the jump), TAB has already moved toward them: the two-book blend makes 33 bets there
  and the four-book blend 107 (A/E 1.39, +19.9% flat, 12 of 22 months), both weaker than the two-book blend at TAB's
  first price (116 bets, A/E 1.46, +24.2% flat, +55.4% Kelly, 16 of 22 months).
- **So the bet stays where it was: ours + TAB at TAB's first price, held weights.** The edge is TAB's opening price
  before the market forms, which is the founder's thesis ("we will win long term on opening"), and the other books do
  not add to it at that moment.

What it means: Test 56's C and D are withdrawn. The blend to improve is ours + TAB, and the way to improve it is ours:
since February 2025 TAB's first book beats ours alone (Test 55: 1.5913 against 1.5992). Next: does refitting ours more
often help (the live model retrains weekly; every walk so far refits every six months)?

## Test 58: does refitting ours more often help at TAB's open? (16 Nov 2026, gh topaz run 43780552370, `topaz_round40.py`)

Every walk so far refits ours every six months; the live model retrains every week. Two walks over the same races from
November 2024: ours refitted every six months (the saved walk 47fecb2b5fac8c3c, refits at 2024-11, 2025-05, 2025-11,
2026-05) and ours refitted every two months (13 refits, 2024-11 to 2026-11, each fitted on every race before it; saved
as walk 4b3fdaa839bc5953). Each is blended with TAB's first book at Test 51's held weights (0.54 ours, 0.67 TAB), and the
card's rule at 1.3x is run at TAB's first price after TAB's deduction. 19,371 races and 135,124 runners that ran, from
November 2024; 202 minutes. The six-month rows reproduce Test 55 to the bet (98 bets, 32 winners, A/E 1.670) and to the
fourth decimal of log loss, so the two columns are the same races and the same rule.

Log loss on races with nothing scratched after the open (lower is better):

| period | races | ours, every six months | ours, every two months | TAB's first book | blend, six | blend, two | BSP |
|---|---|---|---|---|---|---|---|
| Nov 2024 to Jan 2025 | 2,002 | 1.5897 | 1.5881 | 1.5958 | 1.5665 | 1.5659 | 1.5120 |
| Feb 2025 to Jan 2026 | 6,083 | 1.5975 | 1.5943 | 1.5901 | 1.5666 | 1.5652 | 1.5108 |
| Feb 2026 on | 5,510 | 1.6011 | 1.5988 | 1.5926 | 1.5708 | 1.5698 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5992 | 1.5964 | 1.5913 | 1.5686 | 1.5673 | 1.5065 |

The card's rule at 1.3x, TAB's first price, after TAB's deduction, every race:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nov 2024 to Jan 2025 | ours every six months | 9 | 1 | 0.871 | -0.1 | -27.8% | -54.2% | -4 | 0 of 3 | 66.7% | +0.252 |
| Nov 2024 to Jan 2025 | ours every two months | 9 | 1 | 0.825 | -0.2 | -48.9% | -33.1% | -3 | 1 of 3 | 66.7% | +0.358 |
| Feb 2025 to Jan 2026 | ours every six months | 57 | 18 | 1.620 | +2.4 | +33.5% | +62.0% | +44 | 8 of 12 | 68.4% | +0.322 |
| Feb 2025 to Jan 2026 | ours every two months | 56 | 17 | 1.564 | +2.1 | +28.5% | +65.2% | +49 | 7 of 12 | 66.1% | +0.327 |
| Feb 2026 on | ours every six months | 41 | 14 | 1.740 | +2.4 | +65.9% | +66.3% | +39 | 8 of 10 | 66.7% | +0.157 |
| Feb 2026 on | ours every two months | 47 | 13 | 1.466 | +1.6 | +38.6% | +42.6% | +23 | 5 of 10 | 64.4% | +0.175 |
| Feb 2025 on | ours every six months | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 67.7% | +0.255 |
| Feb 2025 on | ours every two months | 103 | 30 | 1.520 | +2.6 | +33.1% | +55.8% | +72 | 12 of 22 | 65.3% | +0.259 |

Races with nothing scratched after the open:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nov 2024 to Jan 2025 | ours every six months | 9 | 1 | 0.871 | -0.1 | -27.8% | -54.2% | -4 | 0 of 3 | 66.7% | +0.252 |
| Nov 2024 to Jan 2025 | ours every two months | 9 | 1 | 0.825 | -0.2 | -48.9% | -33.1% | -3 | 1 of 3 | 66.7% | +0.358 |
| Feb 2025 to Jan 2026 | ours every six months | 43 | 13 | 1.554 | +1.8 | +36.5% | +60.8% | +31 | 7 of 12 | 65.1% | +0.245 |
| Feb 2025 to Jan 2026 | ours every two months | 42 | 13 | 1.586 | +1.9 | +39.8% | +63.9% | +34 | 6 of 12 | 61.9% | +0.236 |
| Feb 2026 on | ours every six months | 35 | 12 | 1.759 | +2.2 | +70.9% | +69.6% | +33 | 8 of 10 | 63.6% | +0.156 |
| Feb 2026 on | ours every two months | 42 | 12 | 1.528 | +1.7 | +46.4% | +56.9% | +26 | 6 of 10 | 62.5% | +0.179 |
| Feb 2025 on | ours every six months | 78 | 25 | 1.646 | +2.9 | +51.9% | +65.1% | +65 | 15 of 22 | 64.5% | +0.207 |
| Feb 2025 on | ours every two months | 84 | 25 | 1.558 | +2.5 | +43.1% | +60.7% | +60 | 12 of 22 | 62.2% | +0.208 |

Since February 2025 the two make 98 and 103 bets, 82 of them the same dog: 16 bets only the six-month blend makes and
21 only the two-month blend makes.

What it shows:

- **Refitting more often makes ours a better forecaster, in every period.** Since February 2025 ours alone goes from
  1.5992 to 1.5964 and the blend from 1.5686 to 1.5673. That is about a third of the gap to TAB's first book (0.0079
  down to 0.0051), so ours still does not beat TAB's first book alone, and two thirds of the gap is not staleness.
- **The bets barely move, and the rule does not get better.** 82 of about 100 bets are the same dog. The two-month
  blend makes 103 bets at A/E 1.52 (+33.1% flat, +55.8% Kelly, +72 units, 12 of 22 months) against the six-month
  blend's 98 at A/E 1.67 (+47.1%, +64.0%, +83 units, 16 of 22 months). The whole difference sits in the 16 and 21 bets
  the two do not share, which is about two winners; that is well inside chance for bets at these prices, so this does
  not say the six-month model bets better either. The closing market agrees with both about equally (BSP under the
  price paid on 67.7% and 65.3% of bets; mean log(price paid / BSP) +0.255 and +0.259).
- **A better forecast over the whole field is not the same as better bets at 1.3x.** The rule fires on about 100 races
  in 22 months, where ours disagrees with TAB most; a small gain in log loss spread over 135,000 runners can leave those
  extremes unchanged, and here it did.

What it means: the live model retrains weekly, so it already has the small forecasting gain refitting buys; the card's
rule needs no change for it. The rest of the gap to TAB's first book is in what ours knows, not in how fresh it is.
Next: what does TAB's opening book get wrong that ours could learn, fitted with TAB's opening book as its starting
point?

## Test 59: a correction fitted on top of the held blend (16 Nov 2026, gh topaz run 43801600977, `topaz_round41.py`)

Test 58 left the gap to TAB's first book in what ours knows. Every blend so far is two numbers, a weight on ours and a
weight on TAB's first book, the same in every race. Here a second model starts FROM the held blend (ours 0.54, TAB's
first book 0.67) and learns only where the blend is wrong. It is a gradient-boosted race softmax with the blend as its
starting point, over every input ours has plus ours and TAB's first book themselves, the gap between them, TAB's
opening book (its overround), the share of the field scratched after the open and the field size at the bet. It was
fitted twice, on two labels:

- **on the winners**: where the blend is wrong about who wins
- **on BSP**: where the market closes against the blend (races with a BSP on every runner that ran)

Walked forward, refitted every two months from November 2024 on the races at TAB's first price before the refit month
(Betwatch from April 2023). The number of rounds is chosen on the three months before each refit: the correction is
fitted on the months before those and scored on the winners' log loss there, with zero rounds, which is the blend
itself, if nothing beats it. It is then refitted on every race before the refit month with that many rounds, so
nothing it prices has been seen. It moves only the share of the runners that ran, so a dog scratched after the open
keeps the blend's chance. 19,371 races and 135,124 runners that ran from November 2024; 61 minutes.

The refits (rounds chosen, then the winners' log loss in the three months before: the blend, then the correction):

| refit | on the winners: rounds | blend to correction | on BSP: rounds | blend to correction | races fitted on |
|---|---|---|---|---|---|
| 2024-11 | 175 | 1.5497 to 1.5485 | 1,150 | 1.5497 to 1.5458 | 13,914 |
| 2025-01 | 125 | 1.5455 to 1.5418 | 725 | 1.5455 to 1.5406 | 15,260 |
| 2025-03 | 100 | 1.5719 to 1.5692 | 1,000 | 1.5719 to 1.5656 | 16,810 |
| 2025-05 | 100 | 1.5621 to 1.5589 | 1,200 | 1.5621 to 1.5572 | 18,398 |
| 2025-07 | 350 | 1.5492 to 1.5429 | 1,200 | 1.5492 to 1.5434 | 19,897 |
| 2025-09 | 250 | 1.5000 to 1.4983 | 1,200 | 1.5000 to 1.4972 | 21,412 |
| 2025-11 | 50 | 1.5106 to 1.5101 | 1,200 | 1.5106 to 1.5047 | 22,937 |
| 2026-01 | 325 | 1.5232 to 1.5212 | 1,200 | 1.5232 to 1.5159 | 24,368 |
| 2026-03 | 400 | 1.5215 to 1.5185 | 1,200 | 1.5215 to 1.5169 | 25,976 |
| 2026-05 | 450 | 1.5277 to 1.5241 | 1,200 | 1.5277 to 1.5236 | 27,777 |
| 2026-07 | 750 | 1.5483 to 1.5423 | 1,200 | 1.5483 to 1.5421 | 29,391 |
| 2026-09 | 275 | 1.5481 to 1.5441 | 1,200 | 1.5481 to 1.5416 | 31,131 |
| 2026-11 | 425 | 1.5111 to 1.5035 | 1,150 | 1.5111 to 1.5022 | 32,923 |

(The BSP correction fits on slightly fewer races than the winners' correction, 13,825 to 32,759, because it needs a
BSP on every runner. The races fitted on are the winners' correction's.)

What each correction leans on, by mean share of its gain over the refits (the top twelve; the rest is spread thin):

- **on the winners**: `track` 5%, `mkt_lsp_mean5_rel` 3%, ours 3%, `mkt_lsp_mean5` 2%, `map_left_speed` 2%,
  `last5_mean_rel` 2%, `weight_change` 2%, `mkt_prev_lsp_rel` 2%, `finish_mean5_rel` 2%, `style_gain_rel` 2%,
  `age_days` 2%, `dam_id_place_365D` 1%
- **on BSP**: the gap between ours and TAB's first book 6%, ours 6%, `track` 4%, `last5_mean_rel` 4%, `grade_prior` 4%,
  TAB's first book 3%, `mkt_lsp_mean5_rel` 3%, `box` 3%, `tip_rank` 3%, `trainer_rate` 2%, `mkt_prev_lsp_rel` 2%,
  `age_days` 2%

(`mkt_lsp_mean5` and `mkt_prev_lsp` are built from the dog's starting prices in its earlier runs; `_rel` is against
the field.)

Log loss on races with nothing scratched after the open, winners only, races with a BSP on every runner (lower is
better):

| period | races | TAB's first book | blend, held | correction on the winners | correction on BSP | BSP |
|---|---|---|---|---|---|---|
| Nov 2024 to Jan 2025 | 2,002 | 1.5958 | 1.5665 | 1.5641 | 1.5618 | 1.5120 |
| Feb 2025 to Jan 2026 | 6,083 | 1.5901 | 1.5666 | 1.5648 | 1.5617 | 1.5108 |
| Feb 2026 on | 5,510 | 1.5926 | 1.5708 | 1.5667 | 1.5643 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5913 | 1.5686 | 1.5657 | 1.5629 | 1.5065 |

The card's rule at 1.3x, TAB's first price, after TAB's deduction, every race:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nov 2024 to Jan 2025 | blend, held | 9 | 1 | 0.871 | -0.1 | -27.8% | -54.2% | -4 | 0 of 3 | 66.7% | +0.252 |
| Nov 2024 to Jan 2025 | correction on the winners | 30 | 7 | 1.607 | +1.4 | +56.1% | +72.1% | +26 | 3 of 3 | 66.7% | +0.205 |
| Nov 2024 to Jan 2025 | correction on BSP | 48 | 9 | 1.606 | +1.6 | +17.4% | +22.6% | +14 | 2 of 3 | 79.2% | +0.305 |
| Feb 2025 to Jan 2026 | blend, held | 57 | 18 | 1.620 | +2.4 | +33.5% | +62.0% | +44 | 8 of 12 | 68.4% | +0.322 |
| Feb 2025 to Jan 2026 | correction on the winners | 106 | 19 | 1.051 | +0.2 | -2.3% | +1.7% | +2 | 5 of 12 | 57.5% | +0.114 |
| Feb 2025 to Jan 2026 | correction on BSP | 169 | 30 | 1.232 | +1.3 | +7.6% | +14.0% | +29 | 6 of 12 | 60.1% | +0.111 |
| Feb 2026 on | blend, held | 41 | 14 | 1.740 | +2.4 | +65.9% | +66.3% | +39 | 8 of 10 | 66.7% | +0.157 |
| Feb 2026 on | correction on the winners | 95 | 21 | 1.423 | +1.8 | +20.7% | +20.9% | +21 | 6 of 10 | 61.1% | +0.101 |
| Feb 2026 on | correction on BSP | 109 | 19 | 1.192 | +0.8 | +8.6% | +1.0% | +1 | 4 of 10 | 61.9% | +0.143 |
| Feb 2025 on | blend, held | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 67.7% | +0.255 |
| Feb 2025 on | correction on the winners | 201 | 40 | 1.218 | +1.4 | +8.5% | +10.5% | +23 | 11 of 22 | 59.2% | +0.108 |
| Feb 2025 on | correction on BSP | 278 | 49 | 1.216 | +1.5 | +8.0% | +8.8% | +30 | 10 of 22 | 60.8% | +0.123 |

Races with nothing scratched after the open:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nov 2024 to Jan 2025 | blend, held | 9 | 1 | 0.871 | -0.1 | -27.8% | -54.2% | -4 | 0 of 3 | 66.7% | +0.252 |
| Nov 2024 to Jan 2025 | correction on the winners | 29 | 6 | 1.424 | +1.0 | +41.7% | +59.4% | +21 | 3 of 3 | 69.0% | +0.223 |
| Nov 2024 to Jan 2025 | correction on BSP | 42 | 7 | 1.359 | +0.9 | -3.3% | +4.2% | +2 | 2 of 3 | 78.6% | +0.255 |
| Feb 2025 to Jan 2026 | blend, held | 43 | 13 | 1.554 | +1.8 | +36.5% | +60.8% | +31 | 7 of 12 | 65.1% | +0.245 |
| Feb 2025 to Jan 2026 | correction on the winners | 85 | 15 | 1.019 | +0.1 | +3.6% | +1.3% | +1 | 5 of 12 | 56.5% | +0.062 |
| Feb 2025 to Jan 2026 | correction on BSP | 122 | 22 | 1.258 | +1.2 | +23.1% | +22.8% | +34 | 5 of 12 | 61.5% | +0.087 |
| Feb 2026 on | blend, held | 35 | 12 | 1.759 | +2.2 | +70.9% | +69.6% | +33 | 8 of 10 | 63.6% | +0.156 |
| Feb 2026 on | correction on the winners | 75 | 17 | 1.440 | +1.7 | +26.7% | +24.9% | +20 | 5 of 10 | 60.0% | +0.108 |
| Feb 2026 on | correction on BSP | 82 | 14 | 1.147 | +0.6 | +19.6% | +0.6% | +1 | 4 of 10 | 60.8% | +0.124 |
| Feb 2025 on | blend, held | 78 | 25 | 1.646 | +2.9 | +51.9% | +65.1% | +65 | 15 of 22 | 64.5% | +0.207 |
| Feb 2025 on | correction on the winners | 160 | 32 | 1.206 | +1.2 | +14.4% | +12.3% | +21 | 10 of 22 | 58.1% | +0.083 |
| Feb 2025 on | correction on BSP | 204 | 36 | 1.212 | +1.3 | +21.7% | +13.4% | +34 | 9 of 22 | 61.2% | +0.101 |

Since February 2025 the held blend makes 98 bets. The correction on the winners makes 201, 64 of them the same dog (34
bets only the held blend makes, 137 only the correction makes). The correction on BSP makes 278, 83 of them the same
dog (15 only the held blend, 195 only the correction).

What it shows:

- **Both corrections forecast better than the held blend in every period, and the one fitted on BSP is the better of
  the two.** Since February 2025 the blend's 1.5686 goes to 1.5657 on the winners and 1.5629 on BSP. The BSP
  correction's gain, 0.0057, is about four times what refitting every two months bought in Test 58 (0.0013), and
  about a quarter more on top of what the blend itself gained over TAB's first book (1.5913 to 1.5686, 0.0227). It
  closes about a tenth of the blend's gap to BSP (0.0621). The table above is the honest measure, because every race
  in it was priced before the correction saw it. All 13 refits' three-month checks show a gain as well, between 0.0005
  and 0.0076 on the winners and between 0.0028 and 0.0089 on BSP. Those checks are the ones the rounds were chosen on,
  so they flatter, but they point the same way in every refit.
- **What it learns is not one thing.** The top twelve inputs carry about 28% of the winners' correction's gain and
  about 42% of the BSP correction's, so the rest is spread thinly over the other inputs. The BSP correction's biggest
  inputs are the disagreement itself (the gap between ours and TAB's first book, and each of them), which suggests the
  fixed weights are wrong by different amounts in different races. Track sits near the top of both, which suggests
  the right mix differs by track.
- **The BSP correction was still improving when it stopped.** It ran to the 1,200-round cap in 9 of 13 refits, so a
  higher cap may gain a little more. The winners' correction chose 50 to 750 rounds and never reached the cap.
- **But both make the card's rule worse, not better.** At 1.3x they make two to three times the bets (201 and 278
  since February 2025, against 98) at a much lower A/E (1.218 and 1.216, against 1.670), and they win fewer units
  (+23 and +30 Kelly units, against +83) in fewer months (11 and 10 of 22, against 16). The closing market agrees: it
  shortens below the price paid on 59 to 61% of their bets, against 68% of the held blend's, and the mean
  log(price paid / BSP) roughly halves (+0.108 and +0.123, against +0.255). A correction that lowers the log loss
  over 135,000 runners also finds many more dogs 30% over TAB's first price, and taken together those bets are far
  weaker. The one period the corrections win is the first three months (30 and 48 bets at +56.1% and +17.4% flat,
  against the held blend's 9 at -27.8%), which is the smallest period and too few bets to count.
- **A better log loss over the field is again not better bets at 1.3x.** This is the second test running where a
  better forecaster bets worse or no better. The 1.3x threshold was set long before either correction existed, and
  the 0.54 / 0.67 weights were fitted for the held blend. A correction that spreads its chances differently is not
  being met at its own threshold, so this does not yet say whether its best bets are better or worse than the held
  blend's.

What it means: the card stays on the held blend. The correction is the best forecaster we have at TAB's open, and the
rule is the bottleneck. Next: rank each model's candidate bets by how far TAB's first price sits over its chance, and
check whether the profit rises with that edge. That tells us whether a model knows where its edge is, without choosing
a threshold for it. Also split the bets the held blend and the BSP correction share from the ones only one of them
makes.

## Test 60: does the correction know where its edge is? (16 Nov 2026, gh topaz run 43808984875, `topaz_round42.py`)

Test 59's corrections, recomputed the same way (the refit logs match Test 59 line for line) and now saved to the walk
cache, so later rounds read them back instead of refitting. Three checks that do not choose a threshold for any model.
They use every race from February 2025 at TAB's first price: 17,205 races and 119,763 runners that ran, all three
models priced; 37 minutes.

- **the edge ladder**: every candidate in the card's band (our odds 2 to 15), by how far TAB's first price sits over
  the model's chance (price x chance), flat at the price paid after TAB's deduction. "A/E it claims" is the model's
  own chances over TAB's (sum of its chances / sum of 1 / price), so a model that knows its edge gets about what it
  claims, and a model whose edge is real does better the higher the ladder goes.
- **the top bets**: each model's 100, 200 and 400 biggest edges, so all three are compared on as many bets.
- **the split**: at the card's 1.3x rule, the bets the held blend and each correction share, and the ones only one of
  them makes.

The edge ladder:

| model | edge (TAB's first price x its chance) | bets | winners | A/E it claims | A/E it got | z | flat ROI | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|
| blend, held | under 0.9 | 57,952 | 10,567 | 0.715 | 0.767 | -32.5 | -28.5% | 13.5% | -0.426 |
| blend, held | 0.9 to 1.0 | 7,571 | 2,076 | 0.944 | 0.930 | -4.1 | -11.0% | 31.4% | -0.161 |
| blend, held | 1.0 to 1.1 | 2,888 | 782 | 1.039 | 0.989 | -0.4 | -5.4% | 40.9% | -0.083 |
| blend, held | 1.1 to 1.2 | 827 | 221 | 1.139 | 1.092 | +1.5 | +6.7% | 48.2% | -0.022 |
| blend, held | 1.2 to 1.3 | 219 | 49 | 1.240 | 1.004 | +0.0 | -7.2% | 56.7% | +0.059 |
| blend, held | 1.3 to 1.5 | 84 | 30 | 1.365 | 1.755 | +3.6 | +56.9% | 65.9% | +0.204 |
| blend, held | 1.5 and over | 14 | 2 | 1.634 | 0.969 | -0.0 | -12.1% | 78.6% | +0.555 |
| correction on the winners | under 0.9 | 58,238 | 10,679 | 0.718 | 0.765 | -33.0 | -28.7% | 13.4% | -0.426 |
| correction on the winners | 0.9 to 1.0 | 7,649 | 2,026 | 0.943 | 0.941 | -3.4 | -11.1% | 31.1% | -0.162 |
| correction on the winners | 1.0 to 1.1 | 3,000 | 781 | 1.040 | 1.019 | +0.6 | -1.7% | 39.6% | -0.100 |
| correction on the winners | 1.1 to 1.2 | 1,033 | 229 | 1.140 | 0.989 | -0.2 | -5.3% | 46.5% | -0.028 |
| correction on the winners | 1.2 to 1.3 | 330 | 81 | 1.240 | 1.255 | +2.3 | +11.1% | 51.8% | +0.012 |
| correction on the winners | 1.3 to 1.5 | 163 | 35 | 1.363 | 1.278 | +1.6 | +16.4% | 55.3% | +0.035 |
| correction on the winners | 1.5 and over | 39 | 5 | 1.594 | 0.904 | -0.2 | -26.9% | 73.7% | +0.400 |
| correction on BSP | under 0.9 | 58,066 | 10,655 | 0.723 | 0.766 | -32.8 | -28.2% | 13.2% | -0.422 |
| correction on BSP | 0.9 to 1.0 | 7,473 | 2,102 | 0.942 | 0.958 | -2.4 | -9.1% | 33.5% | -0.133 |
| correction on BSP | 1.0 to 1.1 | 2,526 | 693 | 1.039 | 1.028 | +0.9 | -0.9% | 44.5% | -0.059 |
| correction on BSP | 1.1 to 1.2 | 787 | 201 | 1.141 | 1.104 | +1.7 | +7.0% | 54.1% | +0.024 |
| correction on BSP | 1.2 to 1.3 | 326 | 68 | 1.242 | 1.093 | +0.8 | +3.7% | 54.3% | +0.028 |
| correction on BSP | 1.3 to 1.5 | 208 | 38 | 1.377 | 1.219 | +1.4 | +6.2% | 60.0% | +0.069 |
| correction on BSP | 1.5 and over | 73 | 11 | 1.685 | 1.158 | +0.5 | +8.6% | 64.8% | +0.290 |

Each model's biggest edges, as many bets each:

| model | top bets | smallest edge among them | bets | winners | A/E it claims | A/E it got | z | flat ROI | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|
| blend, held | 100 | 1.30 | 100 | 32 | 1.392 | 1.633 | +3.2 | +44.1% | 68.4% | +0.261 |
| correction on the winners | 100 | 1.38 | 100 | 17 | 1.490 | 1.149 | +0.6 | -0.4% | 64.9% | +0.207 |
| correction on BSP | 100 | 1.45 | 100 | 14 | 1.624 | 1.053 | +0.2 | -3.2% | 61.2% | +0.242 |
| blend, held | 200 | 1.24 | 200 | 51 | 1.325 | 1.229 | +1.7 | +7.5% | 59.9% | +0.152 |
| correction on the winners | 200 | 1.30 | 200 | 38 | 1.403 | 1.168 | +1.1 | +4.0% | 59.0% | +0.105 |
| correction on BSP | 200 | 1.35 | 200 | 38 | 1.498 | 1.307 | +1.8 | +18.8% | 62.2% | +0.160 |
| blend, held | 400 | 1.18 | 400 | 102 | 1.263 | 1.171 | +1.8 | +11.2% | 60.7% | +0.111 |
| correction on the winners | 400 | 1.23 | 400 | 86 | 1.325 | 1.218 | +2.1 | +7.3% | 55.7% | +0.060 |
| correction on BSP | 400 | 1.25 | 400 | 71 | 1.386 | 1.123 | +1.1 | +2.2% | 58.2% | +0.097 |

The card's rule at 1.3x, the bets the held blend and each correction share (flat, so a shared dog counts once at one
price):

| bets made by | bets | winners | A/E it claims | A/E it got | z | flat ROI | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|
| held blend and the correction on the winners | 64 | 20 | 1.430 | 1.729 | +2.8 | +48.8% | 71.0% | +0.357 |
| only the held blend | 34 | 12 | 1.341 | 1.581 | +1.8 | +43.8% | 61.8% | +0.068 |
| only the correction on the winners | 137 | 20 | 1.385 | 0.940 | -0.3 | -10.2% | 53.7% | -0.007 |
| held blend and the correction on BSP | 83 | 25 | 1.407 | 1.620 | +2.7 | +38.9% | 69.1% | +0.284 |
| only the held blend | 15 | 7 | 1.343 | 1.880 | +2.0 | +92.0% | 60.0% | +0.100 |
| only the correction on BSP | 195 | 24 | 1.411 | 0.966 | -0.2 | -5.1% | 57.3% | +0.056 |

Pooled from the rungs above (worked here, bets-weighted from the printed rates, so to about a tenth of a point):

| model | edge 1.1 and over: bets, flat ROI | edge 1.1 to 1.3: bets, flat ROI |
|---|---|---|
| blend, held | 1,144, +7.5% | 1,046, +3.8% |
| correction on the winners | 1,565, -0.1% | 1,363, -1.3% |
| correction on BSP | 1,394, +6.2% | 1,113, +6.0% |

What it shows:

- **The card's +47% sits on one rung that beat even what the held blend claimed for it.** Its 84 bets at 1.3 to 1.5
  claimed A/E 1.365 and got 1.755 (+56.9% flat), about 1.6 standard deviations above what the model itself expected
  (30 winners where it expected about 23). The rung just below, 219 bets at 1.2 to 1.3, claimed 1.240 and got 1.004
  (-7.2% flat), about 1.7 below (49 winners where it expected about 60). Taken together, 1.2 to 1.5 is close to
  what the model claims (79 winners where it expected about 84). So the 1.3x line happens to split an unlucky
  patch from a lucky one. The held blend does have an edge: from 1.1 up it makes about +7.5% flat over 1,144 bets.
  But the card's backtest figure is very likely higher than its true edge. That fits the live tracker's first 55
  settled bets (A/E 0.96), though those are far too few to judge on their own.
- **The BSP correction knows the direction of its edge, and overclaims the top.** Its A/E rises rung by rung from 0.9
  up (0.958, 1.028, 1.104, 1.093, 1.219, 1.158) and gets close to its claim through 1.2. At the top it claims 1.377
  and 1.685 and gets 1.219 and 1.158, so its biggest disagreements with TAB's first book are partly its own errors.
  Its top 100 edges lose (-3.2% flat, 14 winners), and so do the winners' correction's (-0.4%, 17 winners).
- **Below the card's threshold the BSP correction ranks bets at least as well as the held blend.** From 1.1 to 1.3
  it makes about +6.0% flat over 1,113 bets, against the held blend's +3.8% over 1,046. From 1.1 up the two are about
  level (+6.2% and +7.5%), and both make about +86 flat units. That is the same as or more than the card's
  98 bets at 1.3x (+46 flat units), over twelve to fourteen times the bets. The winners' correction is about breakeven
  from 1.1 up. The top-200 and top-400 rows change order with the count (BSP best at 200, held blend best at 400),
  which says those comparisons are mostly noise.
- **At 1.3x the corrections neither add good bets nor drop bad ones.** The bets they share with the held blend are as
  good as the held blend's (64 at +48.8%, 83 at +38.9%), the bets only a correction makes lose (137 at -10.2%, 195 at
  -5.1%), and the held blend's own extra bets still win (34 at +43.8%, 15 at +92.0%).

What it means: no correction is promoted, and the card stays as it is. Two cautions, both honest: the card's +47%
backtest is flattered by one lucky rung, and a model's biggest disagreements with TAB's first book are where it is
most often wrong. The lead worth testing is a lower threshold: from 1.1 up, both the held blend and the BSP correction
make as many flat units as the card from twelve to fourteen times the bets. But 1.1 was read off this ladder, so it is a lead, not a
result. Next: the rule at 1.1x, 1.2x and 1.3x by period for the held blend and the BSP correction, with Kelly units,
months in profit and the worst drawdown. Then the one pre-stated fix for the overclaiming: the BSP correction shrunk
halfway back to the held blend.

## Test 61: the rule at 1.1x, 1.2x and 1.3x, and the BSP correction shrunk halfway (16 Nov 2026, gh topaz run 43813987482, `topaz_round43.py`)

Test 60 found the card's +47% sitting on one lucky rung, and a lead: from an edge of 1.1 up, flat, both the held blend
and the BSP correction make as many units as the card from twelve to fourteen times the bets. 1.1 was read off that
ladder. Stated before this run, on every race from February 2025 at TAB's first price after TAB's deduction (17,205
races, 119,763 runners that ran; corrections read back from the walk cache, 17 minutes):

- **A.** the card's rule as it is (our odds 2 to 15, Kelly on half the model's chance and half TAB's book) at 1.1x,
  1.2x and 1.3x, by period, with the worst drawdown and the longest losing run
- **B.** flat, one unit on every candidate in the band whose edge (TAB's first price x the model's chance) is at the
  ratio or over
- **C.** the one fix for the correction overclaiming its biggest edges, stated before the run: the BSP correction
  shrunk halfway back to the held blend (the geometric mean of the two over the runners that ran, a dog scratched
  after the open keeping the blend's chance), with its edge ladder

A. The card's rule:

| period | model | ratio | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | Kelly units | months in profit | worst drawdown, Kelly units | longest losing run | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | blend, held | 1.1x | 97 | 22 | 1.051 | +0.3 | -8.7% | +38.8% | +33 | 7 of 12 | 11 | 14 | 59.8% | +0.187 |
| Feb 2025 to Jan 2026 | blend, held | 1.2x | 97 | 22 | 1.051 | +0.3 | -8.7% | +38.8% | +33 | 7 of 12 | 11 | 14 | 59.8% | +0.187 |
| Feb 2025 to Jan 2026 | blend, held | 1.3x | 57 | 18 | 1.620 | +2.4 | +33.5% | +62.0% | +44 | 8 of 12 | 9 | 7 | 68.4% | +0.322 |
| Feb 2025 to Jan 2026 | correction on BSP | 1.1x | 240 | 38 | 0.997 | -0.0 | -7.5% | +8.3% | +19 | 6 of 12 | 45 | 20 | 55.0% | +0.065 |
| Feb 2025 to Jan 2026 | correction on BSP | 1.2x | 240 | 38 | 0.997 | -0.0 | -7.5% | +8.3% | +19 | 6 of 12 | 45 | 20 | 55.0% | +0.065 |
| Feb 2025 to Jan 2026 | correction on BSP | 1.3x | 169 | 30 | 1.232 | +1.3 | +7.6% | +14.0% | +29 | 6 of 12 | 41 | 19 | 60.1% | +0.111 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway to the held blend | 1.1x | 134 | 25 | 1.021 | +0.1 | -15.2% | +15.5% | +21 | 5 of 12 | 28 | 13 | 61.7% | +0.179 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway to the held blend | 1.2x | 134 | 25 | 1.021 | +0.1 | -15.2% | +15.5% | +21 | 5 of 12 | 28 | 13 | 61.7% | +0.179 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway to the held blend | 1.3x | 89 | 19 | 1.263 | +1.1 | -2.9% | +24.9% | +29 | 5 of 12 | 27 | 13 | 65.2% | +0.245 |
| Feb 2026 on | blend, held | 1.1x | 81 | 22 | 1.377 | +1.7 | +20.5% | +50.4% | +34 | 7 of 10 | 13 | 10 | 56.4% | +0.070 |
| Feb 2026 on | blend, held | 1.2x | 79 | 22 | 1.411 | +1.8 | +23.6% | +53.4% | +36 | 7 of 10 | 13 | 10 | 57.1% | +0.074 |
| Feb 2026 on | blend, held | 1.3x | 41 | 14 | 1.740 | +2.4 | +65.9% | +66.3% | +39 | 8 of 10 | 12 | 6 | 66.7% | +0.157 |
| Feb 2026 on | correction on BSP | 1.1x | 156 | 31 | 1.240 | +1.3 | +10.6% | +2.4% | +4 | 5 of 10 | 34 | 16 | 60.7% | +0.106 |
| Feb 2026 on | correction on BSP | 1.2x | 156 | 31 | 1.240 | +1.3 | +10.6% | +2.4% | +4 | 5 of 10 | 34 | 16 | 60.7% | +0.106 |
| Feb 2026 on | correction on BSP | 1.3x | 109 | 19 | 1.192 | +0.8 | +8.6% | +1.0% | +1 | 4 of 10 | 33 | 14 | 61.9% | +0.143 |
| Feb 2026 on | correction on BSP, halfway to the held blend | 1.1x | 99 | 19 | 1.145 | +0.7 | +0.0% | +21.1% | +19 | 5 of 10 | 18 | 15 | 64.6% | +0.136 |
| Feb 2026 on | correction on BSP, halfway to the held blend | 1.2x | 99 | 19 | 1.145 | +0.7 | +0.0% | +21.1% | +19 | 5 of 10 | 18 | 15 | 64.6% | +0.136 |
| Feb 2026 on | correction on BSP, halfway to the held blend | 1.3x | 64 | 14 | 1.325 | +1.2 | +6.9% | +24.1% | +20 | 6 of 10 | 18 | 10 | 63.9% | +0.165 |
| Feb 2025 on | blend, held | 1.1x | 178 | 44 | 1.192 | +1.3 | +4.6% | +43.9% | +67 | 14 of 22 | 14 | 16 | 58.3% | +0.135 |
| Feb 2025 on | blend, held | 1.2x | 176 | 44 | 1.205 | +1.4 | +5.8% | +45.2% | +69 | 14 of 22 | 14 | 16 | 58.6% | +0.137 |
| Feb 2025 on | blend, held | 1.3x | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 12 | 7 | 67.7% | +0.255 |
| Feb 2025 on | correction on BSP | 1.1x | 396 | 69 | 1.093 | +0.8 | -0.4% | +5.9% | +22 | 11 of 22 | 56 | 20 | 57.2% | +0.081 |
| Feb 2025 on | correction on BSP | 1.2x | 396 | 69 | 1.093 | +0.8 | -0.4% | +5.9% | +22 | 11 of 22 | 56 | 20 | 57.2% | +0.081 |
| Feb 2025 on | correction on BSP | 1.3x | 278 | 49 | 1.216 | +1.5 | +8.0% | +8.8% | +30 | 10 of 22 | 47 | 19 | 60.8% | +0.123 |
| Feb 2025 on | correction on BSP, halfway to the held blend | 1.1x | 233 | 44 | 1.071 | +0.5 | -8.8% | +17.8% | +40 | 10 of 22 | 37 | 20 | 62.9% | +0.161 |
| Feb 2025 on | correction on BSP, halfway to the held blend | 1.2x | 233 | 44 | 1.071 | +0.5 | -8.8% | +17.8% | +40 | 10 of 22 | 37 | 20 | 62.9% | +0.161 |
| Feb 2025 on | correction on BSP, halfway to the held blend | 1.3x | 153 | 33 | 1.289 | +1.6 | +1.2% | +24.6% | +49 | 11 of 22 | 32 | 13 | 64.7% | +0.212 |

B. Flat, every candidate in the band with an edge at the ratio or over:

| period | model | ratio | bets | winners | A/E vs the price taken | z | flat ROI | flat units | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | blend, held | 1.1x | 629 | 161 | 1.072 | +1.0 | +2.6% | +16 | 7 of 12 | 52.2% | +0.039 |
| Feb 2025 to Jan 2026 | blend, held | 1.2x | 178 | 42 | 1.070 | +0.5 | +2.8% | +5 | 5 of 12 | 59.7% | +0.146 |
| Feb 2025 to Jan 2026 | blend, held | 1.3x | 57 | 18 | 1.620 | +2.4 | +33.5% | +19 | 7 of 12 | 68.4% | +0.322 |
| Feb 2025 to Jan 2026 | correction on BSP | 1.1x | 811 | 184 | 1.084 | +1.3 | +1.6% | +13 | 6 of 12 | 54.2% | +0.040 |
| Feb 2025 to Jan 2026 | correction on BSP | 1.2x | 358 | 68 | 1.077 | +0.7 | +0.5% | +2 | 5 of 12 | 55.1% | +0.056 |
| Feb 2025 to Jan 2026 | correction on BSP | 1.3x | 171 | 30 | 1.216 | +1.2 | +6.4% | +11 | 7 of 12 | 60.6% | +0.116 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway to the held blend | 1.1x | 698 | 175 | 1.121 | +1.8 | +7.8% | +54 | 8 of 12 | 56.1% | +0.060 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway to the held blend | 1.2x | 229 | 44 | 0.999 | -0.0 | -5.7% | -13 | 5 of 12 | 58.2% | +0.113 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway to the held blend | 1.3x | 90 | 20 | 1.320 | +1.4 | +0.9% | +1 | 4 of 12 | 64.4% | +0.240 |
| Feb 2026 on | blend, held | 1.1x | 515 | 141 | 1.173 | +2.2 | +13.5% | +70 | 8 of 10 | 50.7% | -0.010 |
| Feb 2026 on | blend, held | 1.2x | 139 | 39 | 1.357 | +2.2 | +18.3% | +25 | 6 of 10 | 60.7% | +0.086 |
| Feb 2026 on | blend, held | 1.3x | 41 | 14 | 1.740 | +2.4 | +65.9% | +27 | 8 of 10 | 66.7% | +0.157 |
| Feb 2026 on | correction on BSP | 1.1x | 583 | 134 | 1.164 | +2.0 | +12.6% | +73 | 7 of 10 | 57.4% | +0.053 |
| Feb 2026 on | correction on BSP | 1.2x | 249 | 49 | 1.232 | +1.6 | +12.0% | +30 | 5 of 10 | 61.1% | +0.100 |
| Feb 2026 on | correction on BSP | 1.3x | 110 | 19 | 1.186 | +0.8 | +7.7% | +8 | 5 of 10 | 62.3% | +0.142 |
| Feb 2026 on | correction on BSP, halfway to the held blend | 1.1x | 521 | 136 | 1.216 | +2.7 | +16.9% | +88 | 7 of 10 | 55.0% | +0.036 |
| Feb 2026 on | correction on BSP, halfway to the held blend | 1.2x | 160 | 34 | 1.179 | +1.1 | -2.7% | -4 | 5 of 10 | 61.0% | +0.089 |
| Feb 2026 on | correction on BSP, halfway to the held blend | 1.3x | 64 | 14 | 1.325 | +1.2 | +6.9% | +4 | 6 of 10 | 63.9% | +0.165 |
| Feb 2025 on | blend, held | 1.1x | 1,144 | 302 | 1.117 | +2.3 | +7.5% | +86 | 15 of 22 | 51.5% | +0.017 |
| Feb 2025 on | blend, held | 1.2x | 317 | 81 | 1.192 | +1.8 | +9.6% | +30 | 11 of 22 | 60.1% | +0.120 |
| Feb 2025 on | blend, held | 1.3x | 98 | 32 | 1.670 | +3.3 | +47.1% | +46 | 15 of 22 | 67.7% | +0.255 |
| Feb 2025 on | correction on BSP | 1.1x | 1,394 | 318 | 1.116 | +2.3 | +6.2% | +87 | 13 of 22 | 55.6% | +0.045 |
| Feb 2025 on | correction on BSP | 1.2x | 607 | 117 | 1.137 | +1.6 | +5.2% | +31 | 10 of 22 | 57.5% | +0.074 |
| Feb 2025 on | correction on BSP | 1.3x | 281 | 49 | 1.204 | +1.4 | +6.9% | +19 | 12 of 22 | 61.2% | +0.126 |
| Feb 2025 on | correction on BSP, halfway to the held blend | 1.1x | 1,219 | 311 | 1.161 | +3.1 | +11.7% | +142 | 15 of 22 | 55.7% | +0.050 |
| Feb 2025 on | correction on BSP, halfway to the held blend | 1.2x | 389 | 78 | 1.070 | +0.7 | -4.4% | -17 | 10 of 22 | 59.4% | +0.103 |
| Feb 2025 on | correction on BSP, halfway to the held blend | 1.3x | 154 | 34 | 1.322 | +1.8 | +3.4% | +5 | 10 of 22 | 64.2% | +0.209 |

C. The edge ladder for the BSP correction shrunk halfway, February 2025 on:

| model | edge (TAB's first price x its chance) | bets | winners | A/E it claims | A/E it got | z | flat ROI | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|
| correction on BSP, halfway to the held blend | under 0.9 | 58,397 | 10,665 | 0.721 | 0.766 | -32.8 | -28.4% | 13.4% | -0.424 |
| correction on BSP, halfway to the held blend | 0.9 to 1.0 | 7,469 | 2,110 | 0.943 | 0.952 | -2.8 | -8.7% | 32.9% | -0.139 |
| correction on BSP, halfway to the held blend | 1.0 to 1.1 | 2,473 | 676 | 1.039 | 1.010 | +0.3 | -4.2% | 43.8% | -0.061 |
| correction on BSP, halfway to the held blend | 1.1 to 1.2 | 830 | 233 | 1.140 | 1.195 | +3.2 | +19.2% | 53.9% | +0.025 |
| correction on BSP, halfway to the held blend | 1.2 to 1.3 | 235 | 44 | 1.241 | 0.933 | -0.5 | -9.6% | 56.1% | +0.032 |
| correction on BSP, halfway to the held blend | 1.3 to 1.5 | 119 | 29 | 1.371 | 1.417 | +2.1 | +9.9% | 60.3% | +0.119 |
| correction on BSP, halfway to the held blend | 1.5 and over | 35 | 5 | 1.623 | 0.953 | -0.1 | -18.6% | 77.1% | +0.510 |

What it shows:

- **The card's own stake already sets a floor near 1.2x, so lowering its ratio changes little and costs a little.**
  Kelly on half the model and half TAB's book is zero for most dogs under about 1.2x after the deduction, so the
  card's rule at 1.1x and at 1.2x is the same 176 to 178 bets. Those are the 98 at 1.3x plus about 80 more, and the 80
  lose Kelly units. Since February 2025 the card at 1.1x makes +43.9% Kelly and +67 units in 14 of 22 months, with a
  longest losing run of 16. At 1.3x it makes +64.0% and +83 units in 16 of 22, with a longest losing run of 7. On the
  card's own staking, 1.3x stays the best of the three for the held blend, and the held blend stays ahead of both
  corrections.
- **Flat on every candidate from 1.1 up, all three models make money in both halves, and the shrunk correction makes
  the most.** The held blend makes +7.5% over 1,144 bets (+2.6% to January 2026, +13.5% since). The BSP correction
  makes +6.2% over 1,394 (+1.6%, +12.6%). The shrunk correction makes +11.7% over 1,219 (+7.8%, +16.9%), which is
  +142 flat units at z +3.1, in profit in 15 of 22 months. The shrink was stated before the run; the 1.1 line came
  from Test 60's ladder of the other two models.
- **But no model's ladder rises smoothly, so the realised results cannot rank them.** The shrunk correction's profit
  at 1.1x sits in its 1.1 to 1.2 rung (+19.2% on 830 bets). Its next rung loses (-9.6% on 235), and above 1.2 it is
  about breakeven or worse (-4.4% flat from 1.2x, +3.4% from 1.3x). Every model shows swings like this from rung to
  rung. At these prices the flat ROI of a rung of 830 bets has a standard error of roughly 7 points, a rung of 235
  roughly 13 and a rung of 84 roughly 26 (worked from each rung's winners and prices), so swings this size are what
  noise looks like at this sample size. 22 months of results cannot tell a +5% model from a +12% one.
- **The closing line is the one smooth signal.** In every ladder, every model's mean log(price paid / BSP) rises rung
  by rung, with no exception: below zero under 1.1, about -0.03 to +0.06 at 1.1 to 1.3, +0.04 to +0.20 at 1.3 to
  1.5, and +0.29 to +0.56 above (Tests 60 and 61).
  BSP is the best forecaster in every test (log loss 1.5065 since February 2025, against the held blend's 1.5686). So
  the price paid against BSP's chance is a far less noisy measure of each bet's worth than whether it won.

What it means: the card stays as it is. Lowering its ratio would add bets that lose on its own staking, and nothing
here beats the held blend at 1.3x on the card's terms. The shrunk correction at 1.1x flat is the best lead so far,
but the per-rung swings say not to trust a realised figure at this sample size. Next: judge every model, rung and
rule by the return BSP's chance implies, price paid x BSP's chance - 1. That has a fraction of the noise of the
results. First check that BSP is a fair judge out here, with its expected winners against the actual winners in each
rung.

## Test 62: the closing line as the judge (16 Nov 2026, gh topaz run 43816637822, `topaz_round44.py`)

Test 61 found that 22 months of results cannot rank the models, because every model's ladder swings by about its own
standard error from rung to rung. So each bet is judged here by what BSP says it was worth: the price paid after TAB's
deduction x BSP's chance - 1. That is a figure for every bet, winner or not, and it has a fraction of the noise of the
result. It is only a fair judge if BSP's chances are right for the dogs we pick, so that was checked first. In every
rung, BSP's expected winners (the sum of its chances) are set against the actual winners. Every race from February
2025 at TAB's first price: 17,205 races, 119,763 runners that ran, 116,848 of them with a BSP; corrections read back
from the walk cache; 25 minutes.

The edge ladder judged by BSP, February 2025 on (flat at the price paid after TAB's deduction):

| model | edge | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|
| blend, held | under 0.9 | 56,553 | 10,297 | 10,274.6 | +0.3 | -28.7% | -29.1% | 0.1% | -16,451.9 |
| blend, held | 0.9 to 1.0 | 7,401 | 2,037 | 2,035.1 | +0.1 | -10.5% | -10.6% | 0.3% | -784.1 |
| blend, held | 1.0 to 1.1 | 2,831 | 767 | 777.4 | -0.5 | -5.6% | -2.5% | 0.6% | -72.1 |
| blend, held | 1.1 to 1.2 | 809 | 219 | 213.4 | +0.5 | +8.2% | +4.1% | 1.3% | +33.5 |
| blend, held | 1.2 to 1.3 | 215 | 46 | 56.3 | -1.7 | -14.0% | +14.2% | 3.2% | +30.6 |
| blend, held | 1.3 to 1.5 | 82 | 28 | 22.8 | +1.4 | +51.6% | +34.8% | 6.7% | +28.6 |
| blend, held | 1.5 and over | 14 | 2 | 4.4 | -1.5 | -12.1% | +112.3% | 43.4% | +15.7 |
| correction on the winners | under 0.9 | 56,836 | 10,403 | 10,419.9 | -0.2 | -28.9% | -29.1% | 0.1% | -16,562.4 |
| correction on the winners | 0.9 to 1.0 | 7,470 | 1,983 | 1,969.1 | +0.4 | -10.9% | -10.7% | 0.3% | -800.2 |
| correction on the winners | 1.0 to 1.1 | 2,927 | 768 | 745.9 | +1.0 | -1.1% | -4.3% | 0.6% | -125.6 |
| correction on the winners | 1.1 to 1.2 | 1,015 | 224 | 243.3 | -1.5 | -6.4% | +4.7% | 1.3% | +47.3 |
| correction on the winners | 1.2 to 1.3 | 326 | 80 | 73.9 | +0.9 | +11.5% | +9.8% | 2.5% | +32.0 |
| correction on the winners | 1.3 to 1.5 | 159 | 32 | 32.6 | -0.1 | +12.8% | +16.9% | 4.6% | +26.9 |
| correction on the winners | 1.5 and over | 38 | 5 | 9.5 | -1.8 | -25.0% | +74.2% | 18.8% | +28.2 |
| correction on BSP | under 0.9 | 56,661 | 10,373 | 10,358.9 | +0.2 | -28.4% | -29.0% | 0.1% | -16,452.3 |
| correction on BSP | 0.9 to 1.0 | 7,308 | 2,066 | 2,044.9 | +0.6 | -8.7% | -8.4% | 0.3% | -612.9 |
| correction on BSP | 1.0 to 1.1 | 2,481 | 683 | 680.4 | +0.1 | -0.6% | -0.7% | 0.7% | -16.2 |
| correction on BSP | 1.1 to 1.2 | 771 | 197 | 201.6 | -0.4 | +7.2% | +9.5% | 1.5% | +73.6 |
| correction on BSP | 1.2 to 1.3 | 317 | 65 | 71.8 | -1.0 | -2.3% | +13.9% | 3.2% | +44.0 |
| correction on BSP | 1.3 to 1.5 | 205 | 37 | 38.9 | -0.4 | +6.1% | +19.9% | 3.9% | +40.8 |
| correction on BSP | 1.5 and over | 71 | 10 | 16.3 | -1.9 | +6.0% | +61.8% | 12.1% | +43.9 |
| correction on BSP, halfway | under 0.9 | 56,983 | 10,383 | 10,370.2 | +0.1 | -28.6% | -29.1% | 0.1% | -16,562.3 |
| correction on BSP, halfway | 0.9 to 1.0 | 7,307 | 2,076 | 2,054.3 | +0.6 | -8.1% | -8.9% | 0.3% | -651.2 |
| correction on BSP, halfway | 1.0 to 1.1 | 2,423 | 664 | 671.1 | -0.3 | -4.0% | -0.6% | 0.7% | -14.9 |
| correction on BSP, halfway | 1.1 to 1.2 | 814 | 230 | 215.0 | +1.3 | +18.8% | +10.0% | 1.5% | +81.4 |
| correction on BSP, halfway | 1.2 to 1.3 | 228 | 40 | 54.1 | -2.3 | -16.1% | +12.8% | 3.2% | +29.2 |
| correction on BSP, halfway | 1.3 to 1.5 | 116 | 27 | 26.1 | +0.2 | +6.3% | +23.6% | 5.1% | +27.3 |
| correction on BSP, halfway | 1.5 and over | 35 | 5 | 10.2 | -2.1 | -18.6% | +94.1% | 20.0% | +32.9 |

Actual winners against BSP's expected winners, pooled over the rungs (worked here from the ladder above):

| model | edge 1.1 and over | edge 1.1 to 1.5 | edge 1.3 and over |
|---|---|---|---|
| blend, held | 295 against 296.9 (0.99) | 293 against 292.5 (1.00) | 30 against 27.2 (1.10) |
| correction on the winners | 341 against 359.3 (0.95) | 336 against 349.8 (0.96) | 37 against 42.1 (0.88) |
| correction on BSP | 309 against 328.6 (0.94) | 299 against 312.3 (0.96) | 47 against 55.2 (0.85) |
| correction on BSP, halfway | 302 against 305.4 (0.99) | 297 against 295.2 (1.01) | 32 against 36.3 (0.88) |

The rules judged by BSP, by period:

| period | model | rule | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | blend, held | flat, 1.0x | 2,141 | 570 | 583.9 | -0.7 | -2.1% | +1.5% | 0.8% | +32.4 |
| Feb 2025 to Jan 2026 | blend, held | flat, 1.1x | 617 | 158 | 167.5 | -0.9 | +1.7% | +11.8% | 2.0% | +72.8 |
| Feb 2025 to Jan 2026 | blend, held | flat, 1.2x | 176 | 40 | 49.5 | -1.7 | -3.8% | +27.6% | 5.3% | +48.6 |
| Feb 2025 to Jan 2026 | blend, held | flat, 1.3x | 57 | 18 | 17.6 | +0.1 | +33.5% | +59.0% | 13.4% | +33.6 |
| Feb 2025 to Jan 2026 | correction on BSP | flat, 1.0x | 2,214 | 562 | 570.7 | -0.4 | +1.1% | +3.6% | 0.9% | +79.5 |
| Feb 2025 to Jan 2026 | correction on BSP | flat, 1.1x | 800 | 180 | 196.9 | -1.5 | +0.4% | +14.0% | 1.9% | +111.9 |
| Feb 2025 to Jan 2026 | correction on BSP | flat, 1.2x | 354 | 67 | 78.3 | -1.6 | -1.4% | +19.7% | 3.5% | +69.9 |
| Feb 2025 to Jan 2026 | correction on BSP | flat, 1.3x | 170 | 30 | 34.5 | -0.9 | +7.0% | +30.9% | 6.0% | +52.5 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | flat, 1.0x | 2,008 | 527 | 536.9 | -0.5 | -0.0% | +4.0% | 0.9% | +80.9 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | flat, 1.1x | 688 | 171 | 180.5 | -0.9 | +6.3% | +15.0% | 1.9% | +102.9 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | flat, 1.2x | 225 | 42 | 55.8 | -2.3 | -10.1% | +25.4% | 4.6% | +57.0 |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | flat, 1.3x | 90 | 20 | 22.9 | -0.8 | +0.9% | +45.8% | 9.5% | +41.2 |
| Feb 2026 on | blend, held | flat, 1.0x | 1,810 | 492 | 490.4 | +0.1 | -2.1% | +0.2% | 0.9% | +3.9 |
| Feb 2026 on | blend, held | flat, 1.1x | 503 | 137 | 129.5 | +0.8 | +13.2% | +7.1% | 2.0% | +35.5 |
| Feb 2026 on | blend, held | flat, 1.2x | 135 | 36 | 34.0 | +0.4 | +12.7% | +19.4% | 4.7% | +26.2 |
| Feb 2026 on | blend, held | flat, 1.3x | 39 | 12 | 9.7 | +0.9 | +55.2% | +27.4% | 8.7% | +10.7 |
| Feb 2026 on | correction on BSP | flat, 1.0x | 1,631 | 430 | 438.2 | -0.5 | +1.6% | +6.5% | 1.0% | +106.6 |
| Feb 2026 on | correction on BSP | flat, 1.1x | 564 | 129 | 131.7 | -0.3 | +11.0% | +16.0% | 2.3% | +90.4 |
| Feb 2026 on | correction on BSP | flat, 1.2x | 239 | 45 | 48.6 | -0.6 | +6.1% | +24.6% | 4.2% | +58.9 |
| Feb 2026 on | correction on BSP | flat, 1.3x | 106 | 17 | 20.6 | -0.9 | +4.6% | +30.5% | 6.3% | +32.3 |
| Feb 2026 on | correction on BSP, halfway | flat, 1.0x | 1,608 | 439 | 439.8 | -0.0 | +1.3% | +4.7% | 1.0% | +75.0 |
| Feb 2026 on | correction on BSP, halfway | flat, 1.1x | 505 | 131 | 125.0 | +0.7 | +14.7% | +13.4% | 2.3% | +67.9 |
| Feb 2026 on | correction on BSP, halfway | flat, 1.2x | 154 | 30 | 34.7 | -1.0 | -8.7% | +21.0% | 4.6% | +32.4 |
| Feb 2026 on | correction on BSP, halfway | flat, 1.3x | 61 | 12 | 13.5 | -0.5 | -0.1% | +31.2% | 7.8% | +19.0 |
| Feb 2025 on | blend, held | flat, 1.0x | 3,951 | 1,062 | 1,074.4 | -0.5 | -2.1% | +0.9% | 0.6% | +36.3 |
| Feb 2025 on | blend, held | flat, 1.1x | 1,120 | 295 | 297.0 | -0.1 | +6.9% | +9.7% | 1.4% | +108.3 |
| Feb 2025 on | blend, held | flat, 1.2x | 311 | 76 | 83.5 | -1.0 | +3.4% | +24.1% | 3.6% | +74.9 |
| Feb 2025 on | blend, held | flat, 1.3x | 96 | 30 | 27.2 | +0.7 | +42.3% | +46.1% | 8.8% | +44.3 |
| Feb 2025 on | correction on BSP | flat, 1.0x | 3,845 | 992 | 1,008.9 | -0.7 | +1.3% | +4.8% | 0.7% | +186.2 |
| Feb 2025 on | correction on BSP | flat, 1.1x | 1,364 | 309 | 328.5 | -1.3 | +4.8% | +14.8% | 1.4% | +202.3 |
| Feb 2025 on | correction on BSP | flat, 1.2x | 593 | 112 | 126.9 | -1.6 | +1.6% | +21.7% | 2.7% | +128.8 |
| Feb 2025 on | correction on BSP | flat, 1.3x | 276 | 47 | 55.1 | -1.3 | +6.1% | +30.7% | 4.4% | +84.7 |
| Feb 2025 on | correction on BSP, halfway | flat, 1.0x | 3,616 | 966 | 976.7 | -0.4 | +0.6% | +4.3% | 0.7% | +155.9 |
| Feb 2025 on | correction on BSP, halfway | flat, 1.1x | 1,193 | 302 | 305.5 | -0.2 | +9.8% | +14.3% | 1.5% | +170.8 |
| Feb 2025 on | correction on BSP, halfway | flat, 1.2x | 379 | 72 | 90.5 | -2.4 | -9.5% | +23.6% | 3.3% | +89.4 |
| Feb 2025 on | correction on BSP, halfway | flat, 1.3x | 151 | 32 | 36.4 | -0.9 | +0.5% | +39.9% | 6.5% | +60.3 |

The card's rule at 1.3x, on its own Kelly stakes:

| period | model | bets with a BSP | Kelly units staked | realised Kelly units | BSP's return, Kelly units | BSP's return per unit staked |
|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | blend, held | 57 | 70 | +43.6 | +48.8 | +69.5% |
| Feb 2025 to Jan 2026 | correction on BSP | 168 | 205 | +29.7 | +116.3 | +56.7% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | 89 | 116 | +28.9 | +80.2 | +69.0% |
| Feb 2026 on | blend, held | 39 | 54 | +25.3 | +22.4 | +41.7% |
| Feb 2026 on | correction on BSP | 105 | 130 | -17.1 | +54.3 | +41.6% |
| Feb 2026 on | correction on BSP, halfway | 61 | 77 | +3.4 | +34.9 | +45.3% |
| Feb 2025 on | blend, held | 96 | 124 | +68.9 | +71.2 | +57.5% |
| Feb 2025 on | correction on BSP | 273 | 335 | +12.7 | +170.5 | +50.8% |
| Feb 2025 on | correction on BSP, halfway | 150 | 193 | +32.3 | +115.1 | +59.6% |

What it shows:

- **BSP is a fair judge of the held blend's bets and the shrunk correction's, and flatters the corrections fitted to
  it.** Below an edge of 1.1 it is right in every model (z between -0.5 and +1.0 in every rung). From 1.1
  to 1.5 it is right for the held blend (293 winners against 292.5 expected) and for the shrunk correction (297
  against 295.2). For the two corrections it expects about 4% more winners than came (299 against 312.3, 336
  against 349.8). That is what judging a model fitted to predict BSP by BSP should do: the correction picks the dogs BSP will
  like, so BSP's misses on those dogs are picked with them. Above 1.5 BSP expects too many winners for every model (2
  against 4.4 for the held blend, 10 against 16.3 for the BSP correction), so BSP's returns there (+62% to +112% a
  bet) are not to be believed.
- **Judged by BSP, the held blend's edge rises smoothly, and the card sits where it is largest.** The held blend
  returns -2.5% a bet at 1.0 to 1.1, then +4.1% (plus or minus 1.3) at 1.1 to 1.2, +14.2% (3.2) at 1.2 to 1.3 and
  +34.8% (6.7) at 1.3 to 1.5. Test 60's lumpy ladder is luck on top of this curve: BSP says the 1.2 to 1.3 rung was
  worth +14.2% and it returned -14.0% (46 winners where BSP expected 56.3), and the 1.3 to 1.5 rung was worth +34.8%
  and returned +51.6% (28 where BSP expected 22.8). So the card's bets at 1.3 to 1.5 are worth about +35% a bet, not
  the +52% they returned. That is still a large edge, and it is the clearest number on the card's worth we have.
- **On the card's own staking, BSP agrees with the result.** The card at 1.3x staked 124 Kelly units on its 96 bets
  with a BSP and returned +68.9 units; BSP says they were worth +71.2 (+57.5% a unit staked). That includes the 14
  bets above 1.5, where BSP is too generous (it values them at +112% a bet), so the 1.3 to 1.5 rung's +34.8% a bet
  is the better figure for what the card's bets are worth.
- **The shrunk correction is worth at least as much as the held blend on every rule, and makes more units.** Judged
  by BSP, flat from 1.1x it returns +14.3% a bet (1.5) over 1,193 bets, +171 units, against the held blend's +9.7%
  (1.4) over 1,120, +108 units. On the card's rule at 1.3x it returns +59.6% a unit staked over 193 units, +115,
  against the held blend's +57.5% over 124, +71. BSP is fair to both from 1.1 to 1.5, so this is not the flattery
  the full corrections get. Above 1.3, where BSP expects 4 more winners than came for the shrunk correction and 3 fewer
  for the held blend, the comparison is too thin to call. The realised results say the opposite on the card's rule
  (+32.3 Kelly units for the shrunk correction against +68.9), which is the noise of Test 61, but it is the money
  that would have been made.
- **Flat from 1.1x, BSP puts the shrunk correction ahead of the held blend in both halves.** The shrunk correction
  is worth +15.0% a bet (1.9) to January 2026 and +13.4% (2.3) since; the held blend +11.8% (2.0) and +7.1% (2.0).

What it means: the held blend's edge is real and smooth, about +35% a bet where the card bets, and the card's backtest
+47% is that plus luck. The shrunk correction looks a little better than the held blend by the fairer judge, and worse
by the results. Neither difference is big enough to change the card on, and using it live needs TAB's first book,
which the evening card does not have, so it would mean a second pricing run when TAB opens. Next, on the card's own
staking and judged both ways: the card's rule at 1.2x for the held blend, where BSP says the 1.2 to 1.3 rung is worth
+14% a bet and its Kelly stake is small.

## Test 63: the card's rule at 1.2x and its stakes, judged two ways (16 Nov 2026, gh topaz run 43820334720, `topaz_round45.py`)

Test 62 found the held blend's edge, judged by BSP, at about +14% a bet at 1.2 to 1.3 and +35% at 1.3 to 1.5. The
card bets from 1.3x, and its Kelly stake, on half the model's chance and half TAB's book, puts little on anything
under about 1.2x. Stated before the run, for the held blend and the BSP correction shrunk halfway, the test covers:

- the card's rule at 1.3x and at 1.2x, and the bets 1.2x adds on their own
- two stakes: the card's own, and Kelly on the model's own chance, with the card's multiplier (75) and cap (4 units),
  both sized on TAB's price before any deduction because a later scratching is not known when the bet is struck

Each is realised and judged by BSP. Every race from February 2025 at TAB's first price, 17,205 races; 18 minutes.

| period | model | stake | bets | bets with a BSP | winners | BSP's expected winners | units staked | realised units | realised per unit | BSP's units | BSP's return per unit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | blend, held | the card's stake, 1.3x | 57 | 57 | 18 | 17.6 | 70 | +43.6 | +62.0% | +48.8 | +69.5% |
| Feb 2025 to Jan 2026 | blend, held | the card's stake, 1.2x | 97 | 97 | 22 | 28.3 | 85 | +33.0 | +38.8% | +51.0 | +59.8% |
| Feb 2025 to Jan 2026 | blend, held | the card's stake, 1.2x, not 1.3x | 40 | 40 | 4 | 10.7 | 15 | -10.5 | -70.3% | +2.1 | +14.2% |
| Feb 2025 to Jan 2026 | blend, held | Kelly on the model, 1.3x | 57 | 57 | 18 | 17.6 | 219 | +85.8 | +39.2% | +127.8 | +58.5% |
| Feb 2025 to Jan 2026 | blend, held | Kelly on the model, 1.2x | 178 | 176 | 40 | 49.5 | 643 | -20.0 | -3.1% | +179.4 | +27.9% |
| Feb 2025 to Jan 2026 | blend, held | Kelly on the model, 1.2x, not 1.3x | 121 | 119 | 22 | 32.0 | 424 | -105.7 | -24.9% | +51.6 | +12.2% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | the card's stake, 1.3x | 89 | 89 | 19 | 22.7 | 116 | +28.9 | +24.9% | +80.2 | +69.0% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | the card's stake, 1.2x | 134 | 133 | 25 | 33.7 | 132 | +20.7 | +15.6% | +83.2 | +62.9% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | the card's stake, 1.2x, not 1.3x | 45 | 44 | 6 | 10.9 | 16 | -8.2 | -51.7% | +2.9 | +18.4% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | Kelly on the model, 1.3x | 90 | 90 | 20 | 22.9 | 329 | +18.7 | +5.7% | +157.8 | +48.0% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | Kelly on the model, 1.2x | 229 | 225 | 42 | 55.8 | 781 | -81.6 | -10.4% | +219.7 | +28.1% |
| Feb 2025 to Jan 2026 | correction on BSP, halfway | Kelly on the model, 1.2x, not 1.3x | 139 | 135 | 22 | 32.9 | 452 | -100.3 | -22.2% | +61.9 | +13.7% |
| Feb 2026 on | blend, held | the card's stake, 1.3x | 41 | 39 | 12 | 9.7 | 54 | +25.3 | +47.1% | +22.4 | +41.7% |
| Feb 2026 on | blend, held | the card's stake, 1.2x | 79 | 77 | 20 | 18.1 | 61 | +21.7 | +35.5% | +23.5 | +38.4% |
| Feb 2026 on | blend, held | the card's stake, 1.2x, not 1.3x | 38 | 38 | 8 | 8.4 | 8 | -3.6 | -47.3% | +1.1 | +15.0% |
| Feb 2026 on | blend, held | Kelly on the model, 1.3x | 41 | 39 | 12 | 9.7 | 146 | +95.6 | +65.3% | +38.6 | +26.3% |
| Feb 2026 on | blend, held | Kelly on the model, 1.2x | 139 | 135 | 36 | 34.0 | 475 | +101.9 | +21.5% | +92.1 | +19.4% |
| Feb 2026 on | blend, held | Kelly on the model, 1.2x, not 1.3x | 98 | 96 | 24 | 24.3 | 328 | +6.2 | +1.9% | +53.6 | +16.3% |
| Feb 2026 on | correction on BSP, halfway | the card's stake, 1.3x | 64 | 61 | 12 | 13.5 | 77 | +3.4 | +4.5% | +34.9 | +45.3% |
| Feb 2026 on | correction on BSP, halfway | the card's stake, 1.2x | 99 | 96 | 17 | 21.3 | 84 | +2.4 | +2.8% | +36.4 | +43.4% |
| Feb 2026 on | correction on BSP, halfway | the card's stake, 1.2x, not 1.3x | 35 | 35 | 5 | 7.8 | 7 | -1.1 | -15.4% | +1.5 | +21.7% |
| Feb 2026 on | correction on BSP, halfway | Kelly on the model, 1.3x | 64 | 61 | 12 | 13.5 | 221 | +23.0 | +10.4% | +69.7 | +31.6% |
| Feb 2026 on | correction on BSP, halfway | Kelly on the model, 1.2x | 160 | 154 | 30 | 34.7 | 516 | +4.6 | +0.9% | +123.4 | +23.9% |
| Feb 2026 on | correction on BSP, halfway | Kelly on the model, 1.2x, not 1.3x | 96 | 93 | 18 | 21.2 | 295 | -18.4 | -6.2% | +53.7 | +18.2% |
| Feb 2025 on | blend, held | the card's stake, 1.3x | 98 | 96 | 30 | 27.2 | 124 | +68.9 | +55.5% | +71.2 | +57.5% |
| Feb 2025 on | blend, held | the card's stake, 1.2x | 176 | 174 | 42 | 46.4 | 146 | +54.8 | +37.4% | +74.5 | +50.9% |
| Feb 2025 on | blend, held | the card's stake, 1.2x, not 1.3x | 78 | 78 | 12 | 19.2 | 22 | -14.1 | -62.6% | +3.3 | +14.5% |
| Feb 2025 on | blend, held | Kelly on the model, 1.3x | 98 | 96 | 30 | 27.2 | 365 | +181.4 | +49.7% | +166.4 | +45.6% |
| Feb 2025 on | blend, held | Kelly on the model, 1.2x | 317 | 311 | 76 | 83.5 | 1,117 | +81.9 | +7.3% | +271.6 | +24.3% |
| Feb 2025 on | blend, held | Kelly on the model, 1.2x, not 1.3x | 219 | 215 | 46 | 56.3 | 752 | -99.5 | -13.2% | +105.2 | +14.0% |
| Feb 2025 on | correction on BSP, halfway | the card's stake, 1.3x | 153 | 150 | 31 | 36.2 | 193 | +32.3 | +16.7% | +115.1 | +59.6% |
| Feb 2025 on | correction on BSP, halfway | the card's stake, 1.2x | 233 | 229 | 42 | 54.9 | 216 | +23.0 | +10.7% | +119.5 | +55.3% |
| Feb 2025 on | correction on BSP, halfway | the card's stake, 1.2x, not 1.3x | 80 | 79 | 11 | 18.7 | 23 | -9.3 | -40.7% | +4.4 | +19.4% |
| Feb 2025 on | correction on BSP, halfway | Kelly on the model, 1.3x | 154 | 151 | 32 | 36.4 | 549 | +41.7 | +7.6% | +227.4 | +41.4% |
| Feb 2025 on | correction on BSP, halfway | Kelly on the model, 1.2x | 389 | 379 | 72 | 90.5 | 1,297 | -77.0 | -5.9% | +343.1 | +26.4% |
| Feb 2025 on | correction on BSP, halfway | Kelly on the model, 1.2x, not 1.3x | 235 | 228 | 40 | 54.1 | 748 | -118.7 | -15.9% | +115.6 | +15.5% |

What it shows:

- **Moving the card to 1.2x adds almost nothing on its own stakes.** Its 78 extra bets carry 22 units of stake against
  124 on the card's 98, because the card's stake is small where its edge is small. They lost 14.1 units (12 winners
  where BSP expected 19.2). BSP values them at +3.3 units (+14.5% a unit), so the loss is the unlucky 1.2 to 1.3 rung
  of Test 62. Either way the card's units barely move: +54.8 realised and +74.5 by BSP at 1.2x, against +68.9 and
  +71.2 at 1.3x.
- **The stake is the bigger lever, not the threshold.** At 1.3x, Kelly on the held blend's own chance stakes 365 units
  on the same 98 bets, three times the card's 124. It returned +181.4 units (+49.7% a unit), and BSP values it at
  +166.4 (+45.6%). That is about two and a half times the card's +68.9 and +71.2, for 6 points less a unit staked
  realised and 12 less by BSP. Each extra unit it stakes over the card's is worth about +40% by BSP and +47% realised. Judged both ways, the
  card's stake leaves money on the bets it already makes. It does so for the reason it was designed: it shrinks the
  model halfway to TAB's book, which Test 60 found is right for a model that overclaims its biggest edges.
- **But the gain is in one half, and its risk is not measured yet.** Since February 2026, Kelly on the model at 1.3x
  is worth +26.3% a unit by BSP, against the card's +41.7%. It did better realised (+95.6 units on 146) because its
  12 winners came in where BSP expected 9.7. To January 2026 it is worth +58.5% against the card's +69.5%. Staking
  three times as much roughly triples the swings, and the worst drawdown is not in this run.
- **At 1.2x, Kelly on the model's chance loses realised and is worth +14% a unit by BSP on the bets it adds.** Those
  are 219 bets and 752 units, -99.5 realised (46 winners where BSP expected 56.3, as in Test 62's 1.2 to 1.3 rung)
  against +105.2 by BSP. That is the rung's luck again: to January 2026 those bets landed 22 winners where BSP
  expected 32.0, and since February 2026, 24 where it expected 24.3.
- **The shrunk correction gains nothing from either change.** On the card's stake at 1.3x it returned +32.3 units and
  is worth +115.1 by BSP. Kelly on its own chance stakes 549 units for +41.7 realised and +227.4 by BSP, the same
  split between the two judges as before.

What it means: the threshold stays at 1.3x. The stake is the founder's call on risk, not a model question, and it
needs the drawdown first. Next: the stake sizes at 1.3x on the held blend, with what each would have cost at its
worst. That is the card's stake, Kelly on the model, the same at half size, and one unit flat. The measures are the
worst drawdown as a share of a 75-unit bank, the longest losing run, months in profit and the worst month.

## Test 64: what each stake would have cost at its worst (16 Nov 2026, gh topaz run 43823743198, `topaz_round46.py`)

Test 63: at the card's 1.3x, Kelly on the held blend's own chance stakes three times the card's units on the same 98
bets and makes about two and a half times the units. How much to stake is the founder's call on risk. These are the
risks, on the held blend at 1.3x, every race from February 2025 at TAB's first price after TAB's deduction (17,205
races; 25 minutes), for three stakes:

- **the card's stake**: Kelly on half the model's chance and half TAB's book, x75, capped at 4 units
- **Kelly on the model's own chance**: x75, capped at 4
- **one unit flat**

The "x75" makes a unit 1/75 of the bank, so the card's stake is full Kelly on the shrunk chance and the 4-unit cap is
5.3% of the bank. Half of any stake halves every unit figure here. The units in section 1 count all 98 bets. Test 63
counted the 96 with a BSP, which is why the card reads +82.6 here against +68.9 there: the two bets with no BSP won
13.7 units.

1. As it happened:

| period | stake | bets | units staked | biggest stake | units won | per unit staked | BSP's units | worst drawdown, units | as a share of a 75-unit bank | longest losing run | months in profit | worst month, units |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | the card's stake | 57 | 70 | 3.6 | +43.6 | +62.0% | +48.8 | 8.6 | 11% | 7 | 8 of 12 | -4.9 |
| Feb 2025 to Jan 2026 | Kelly on the model | 57 | 219 | 4.0 | +85.8 | +39.2% | +127.8 | 38.5 | 51% | 7 | 7 of 12 | -16.0 |
| Feb 2025 to Jan 2026 | one unit flat | 57 | 57 | 1.0 | +19.1 | +33.5% | +33.6 | 10.3 | 14% | 7 | 7 of 12 | -4.0 |
| Feb 2026 on | the card's stake | 41 | 59 | 4.0 | +39.1 | +66.3% | +22.4 | 11.7 | 16% | 6 | 8 of 10 | -7.5 |
| Feb 2026 on | Kelly on the model | 41 | 154 | 4.0 | +117.6 | +76.2% | +38.6 | 21.3 | 28% | 6 | 8 of 10 | -13.8 |
| Feb 2026 on | one unit flat | 41 | 41 | 1.0 | +27.0 | +65.9% | +10.7 | 6.0 | 8% | 6 | 8 of 10 | -4.0 |
| Feb 2025 on | the card's stake | 98 | 129 | 4.0 | +82.6 | +64.0% | +71.2 | 11.7 | 16% | 7 | 16 of 22 | -7.5 |
| Feb 2025 on | Kelly on the model | 98 | 373 | 4.0 | +203.4 | +54.5% | +166.4 | 42.7 | 57% | 7 | 15 of 22 | -16.0 |
| Feb 2025 on | one unit flat | 98 | 98 | 1.0 | +46.1 | +47.1% | +44.3 | 11.7 | 16% | 7 | 15 of 22 | -4.0 |

2. What BSP says could have happened: 10,000 replays of the same 96 bets with a BSP, at the same prices and stakes,
each dog winning with BSP's chance (Test 62: BSP is fair to the held blend's bets from 1.1 to 1.5, though too generous
above 1.5):

| stake | bets with a BSP | median units won | 5th percentile | 95th percentile | chance of being behind | median worst drawdown | 95th percentile worst drawdown | as a share of a 75-unit bank |
|---|---|---|---|---|---|---|---|---|
| the card's stake | 96 | +71.2 | +16.7 | +128.6 | 1.6% | 16.7 | 32.8 | 44% |
| Kelly on the model | 96 | +166.2 | +22.4 | +318.3 | 2.7% | 50.6 | 97.5 | 130% |
| one unit flat | 96 | +43.7 | +4.6 | +86.3 | 3.2% | 13.6 | 25.9 | 35% |

What it shows:

- **The card's stake is the best of the three for the risk it takes.** In the replays its median is +71.2 units with
  a 95th-percentile worst drawdown of 32.8, which is 2.2 units of profit for every unit of bad-case drawdown. Kelly on
  the model makes +166.2 for 97.5 (1.7), and one unit flat +43.7 for 25.9 (1.7). The card's stake is shrunk halfway
  to TAB's book, so it puts its money where the edge is surest and less on the biggest claimed edges.
- **Kelly on the model's own chance is too big for a 75-unit bank.** Its 95th-percentile worst drawdown is 97.5
  units, 130% of the bank. Staked this way on fixed units, a bad 22 months goes through the whole bank. As it
  happened its worst drawdown was 42.7 units (57%) against the card's 11.7 (16%), and its worst month was -16.0 units
  against -7.5. At half size (half of every figure) it would make a median +83 units for a bad-case drawdown of
  49 (65% of the bank). That is 17% more than the card's +71 for half as much drawdown again (the card's is 33,
  44%). The card's own stake made more for less.
- **Every stake is very likely ahead after 22 months, if BSP's chances are right.** The chance of being behind is
  1.6% for the card's stake, 2.7% for Kelly on the model and 3.2% flat. The card's 5th percentile is +16.7 units.
  These replays take BSP as the truth, and above an edge of 1.5 BSP has been too generous (Test 62). Kelly on the
  model stakes its most there, so its replays flatter it most.
- **Even the card's stake is full Kelly, and full Kelly is a rough ride.** Its 95th-percentile worst drawdown is 44%
  of a 75-unit bank and its median 22% (16.7 units). As it happened it was 16%. A unit of 1/150 of the bank (half
  Kelly) halves those to 22% and 11% for half the profit.

What it means: no change to the shape of the card's stake. It is the most efficient of the three, and Kelly on the
model's own chance is not worth its drawdowns. How big a unit is against the bank is the founder's call: at 1/75 of
the bank the card has a 1-in-20 chance of a drawdown of more than 44% over 22 months, and at 1/150 the same chance of
more than 22%.

## Test 65: where does the card's edge live? Judged by BSP (16 Nov 2026, gh topaz run 43827401358, `topaz_round47.py`)

Tests 62 to 64: BSP judges the held blend's bets fairly from an edge of 1.1 to 1.5, with a fraction of the noise of the
results. So the edge can be mapped slice by slice where 22 months of results could not. This covers the held blend
from February 2025 at TAB's first price after TAB's deduction, every candidate in the card's band (our odds 2 to 15),
flat, with an edge of 1.1 or over (1,120 bets with a BSP, worth +9.7% a bet by BSP, Test 62) and of 1.3 or over (96).
Each slice gets BSP's return per bet with its standard error and in each half, the realised flat ROI, and the winners
against BSP's expected winners. That last column says whether BSP is a fair judge in that slice. TAB's first price
time was known for every race. 26 minutes. It is a map, not a rule.

| slice | value | edge 1.1+: bets with a BSP | BSP's return per bet | its standard error | to Jan 2026 | since Feb 2026 | realised flat ROI | winners | BSP's expected winners | edge 1.3+: bets with a BSP | BSP's return per bet | realised flat ROI |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| track | WGL | 103 | +6.9% | 4.3% | +10.5% | +2.0% | -9.1% | 22 | 27.4 | 11 | +48.5% | +80.1% |
| track | GEL | 103 | +8.9% | 3.7% | +11.6% | +5.0% | +5.1% | 29 | 28.6 | 5 | +43.9% | -34.9% |
| track | BAL | 102 | +8.8% | 4.6% | +8.3% | +9.8% | +13.9% | 31 | 28.0 | 9 | +24.4% | -16.4% |
| track | WBL | 110 | +8.4% | 2.9% | +6.9% | +10.9% | +9.0% | 30 | 28.6 | 7 | +7.7% | +30.6% |
| track | BEN | 119 | +9.1% | 3.6% | +11.0% | +7.2% | +4.8% | 30 | 30.1 | 5 | -9.6% | +0.0% |
| track | SHP | 86 | +14.0% | 5.2% | +14.4% | +13.2% | +1.9% | 23 | 23.7 | 6 | +114.3% | +25.0% |
| track | HVL | 135 | +4.0% | 3.7% | +3.5% | +4.6% | +7.2% | 36 | 32.7 | 15 | +34.4% | +26.7% |
| track | SLE | 79 | +6.4% | 5.0% | +7.0% | +5.9% | +16.3% | 19 | 19.1 | 7 | +54.3% | +28.6% |
| track | HOR | 58 | +11.1% | 5.8% | +16.2% | +5.6% | +21.4% | 19 | 15.8 | 10 | +29.3% | -22.9% |
| track | MEP | 66 | +17.0% | 10.5% | +21.2% | +11.2% | -10.6% | 16 | 18.9 | 6 | +134.3% | +35.0% |
| track | SAP | 48 | +13.1% | 5.6% | +12.3% | +14.2% | +28.2% | 14 | 14.9 | 6 | +30.8% | +165.0% |
| track | SAN | 38 | +34.2% | 9.7% | +41.5% | +20.3% | -27.3% | 8 | 12.2 | 2 | +165.2% | -100.0% |
| track | other tracks | 73 | +4.8% | 6.3% | +18.1% | +0.5% | +25.3% | 18 | 16.9 | 7 | +36.2% | +252.5% |
| distance | under 350 m | 68 | +5.5% | 5.0% | +5.8% | +5.2% | +35.1% | 21 | 17.1 | 5 | +55.2% | +68.0% |
| distance | 350 to 449 m | 580 | +7.7% | 1.8% | +10.2% | +5.0% | +6.1% | 147 | 147.7 | 50 | +38.2% | +54.1% |
| distance | 450 to 549 m | 421 | +12.7% | 2.6% | +14.0% | +11.0% | +3.1% | 114 | 117.4 | 34 | +58.2% | +3.7% |
| distance | 550 m and over | 51 | +12.1% | 5.1% | +17.4% | +4.6% | +9.1% | 13 | 14.9 | 7 | +37.6% | +127.1% |
| class | grade 4 or better | 182 | +8.2% | 3.2% | +12.4% | +5.5% | -7.3% | 46 | 49.9 | 19 | +32.8% | +48.9% |
| class | grade 5 | 556 | +3.6% | 1.6% | +3.7% | +3.5% | +13.9% | 149 | 138.8 | 36 | +26.1% | +71.7% |
| class | grade 6, 7, novice | 187 | +6.8% | 2.8% | +6.3% | +7.5% | +17.1% | 54 | 50.4 | 18 | +34.9% | +82.4% |
| class | maiden | 132 | +31.0% | 6.6% | +38.4% | +16.4% | -20.5% | 27 | 38.3 | 16 | +103.1% | -38.4% |
| class | unknown | 63 | +31.8% | 6.8% | +28.0% | +39.5% | +13.1% | 19 | 19.6 | 7 | +83.6% | -45.6% |
| box | 1 | 127 | +11.7% | 6.1% | +16.2% | +5.6% | +2.9% | 36 | 37.3 | 11 | +131.0% | +55.5% |
| box | 2 | 162 | +3.7% | 3.0% | +3.5% | +4.0% | +13.5% | 43 | 43.0 | 17 | +17.2% | +61.8% |
| box | 3 | 92 | +5.2% | 4.4% | +11.1% | -1.5% | +20.3% | 29 | 24.0 | 9 | +22.7% | +19.5% |
| box | 4 | 155 | +9.6% | 3.9% | +6.7% | +14.3% | -29.6% | 29 | 38.4 | 13 | +27.8% | +34.1% |
| box | 5 | 112 | +11.9% | 4.4% | +18.1% | +3.4% | +16.7% | 33 | 31.2 | 11 | +38.3% | +43.8% |
| box | 6 | 137 | +10.2% | 3.5% | +9.4% | +11.2% | -4.9% | 28 | 33.8 | 9 | +68.0% | -21.1% |
| box | 7 | 132 | +13.9% | 3.7% | +19.2% | +9.6% | +21.0% | 38 | 35.9 | 10 | +69.1% | +89.3% |
| box | 8 | 203 | +10.8% | 3.1% | +15.0% | +6.2% | +19.2% | 59 | 53.3 | 16 | +25.3% | +37.3% |
| our odds | 2 to 3 | 371 | +10.7% | 1.7% | +12.6% | +8.3% | +11.8% | 145 | 143.4 | 27 | +47.9% | +67.3% |
| our odds | 3 to 5 | 449 | +9.7% | 2.0% | +8.9% | +10.8% | +10.4% | 115 | 113.8 | 44 | +31.5% | +53.2% |
| our odds | 5 to 8 | 195 | +9.9% | 4.8% | +15.4% | +4.3% | -18.4% | 23 | 29.5 | 18 | +59.1% | +33.3% |
| our odds | 8 to 15 | 105 | +5.3% | 5.7% | +16.1% | -5.6% | +21.4% | 12 | 10.3 | 7 | +98.3% | -100.0% |
| field at the bet | 6 or fewer | 219 | +15.0% | 4.0% | +16.6% | +13.6% | +16.1% | 66 | 65.9 | 20 | +75.1% | +75.7% |
| field at the bet | 7 | 363 | +7.8% | 2.2% | +8.5% | +7.1% | +7.4% | 98 | 95.9 | 35 | +31.2% | +25.8% |
| field at the bet | 8 | 538 | +8.7% | 1.9% | +12.3% | +4.0% | +2.8% | 131 | 135.2 | 41 | +44.7% | +40.1% |
| scratched after the open | none | 863 | +8.1% | 1.6% | +9.6% | +6.5% | +11.3% | 228 | 223.1 | 76 | +39.5% | +46.1% |
| scratched after the open | one or more | 257 | +14.8% | 3.1% | +18.6% | +9.3% | -7.9% | 67 | 73.9 | 20 | +71.2% | +28.0% |
| TAB's book at its first price | 115 to 125% | 16 | +21.1% | 14.9% | +18.4% | +24.5% | -21.2% | 4 | 5.3 | 3 | +95.5% | +26.9% |
| TAB's book at its first price | 125 to 135% | 695 | +10.4% | 1.9% | +10.9% | +9.8% | +14.5% | 189 | 187.2 | 64 | +50.9% | +58.6% |
| TAB's book at its first price | 135% and over | 409 | +7.9% | 2.1% | +13.1% | +2.1% | -5.0% | 102 | 104.5 | 29 | +30.5% | +7.9% |
| hours from TAB's first price to the jump | under 6 | 170 | +6.3% | 3.5% | +6.4% | +6.2% | -7.7% | 41 | 42.3 | 11 | +32.9% | -46.4% |
| hours from TAB's first price to the jump | 6 to 12 | 576 | +8.5% | 2.1% | +11.8% | +4.6% | +9.5% | 154 | 148.8 | 56 | +49.2% | +30.6% |
| hours from TAB's first price to the jump | 12 to 24 | 330 | +7.8% | 2.1% | +8.4% | +7.0% | +7.9% | 86 | 90.5 | 23 | +22.8% | +150.4% |
| hours from TAB's first price to the jump | 24 to 48 | 5 | +61.5% | 34.6% | +77.0% | +38.2% | -12.0% | 1 | 2.1 | 1 | +150.3% | -100.0% |
| hours from TAB's first price to the jump | 48 and over | 39 | +50.4% | 8.3% | +47.0% | +57.2% | +25.4% | 13 | 13.2 | 5 | +127.6% | -100.0% |
| Melbourne hour TAB first priced it | midnight to 6am | 6 | +4.8% | 16.1% | +28.4% | -7.1% | +60.0% | 2 | 1.2 | 0 |  |  |
| Melbourne hour TAB first priced it | 6am to noon | 1,074 | +8.3% | 1.4% | +10.2% | +5.9% | +5.4% | 279 | 282.1 | 91 | +43.5% | +45.1% |
| Melbourne hour TAB first priced it | noon to 6pm | 33 | +50.0% | 8.1% | +45.7% | +57.5% | +27.0% | 11 | 11.2 | 4 | +108.5% | -100.0% |
| Melbourne hour TAB first priced it | 6pm to midnight | 7 | +40.0% | 14.9% | +40.0% |  | +91.4% | 3 | 2.5 | 1 | +39.1% | +360.0% |
| Melbourne hour of the race | before 4pm | 411 | +8.6% | 2.3% | +9.2% | +7.9% | +0.3% | 102 | 104.3 | 38 | +40.6% | +36.6% |
| Melbourne hour of the race | 4pm to 7pm | 304 | +6.7% | 2.4% | +12.4% | +0.3% | +16.6% | 89 | 79.3 | 26 | +35.0% | +21.9% |
| Melbourne hour of the race | 7pm and later | 405 | +13.0% | 2.5% | +14.1% | +11.6% | +6.3% | 104 | 113.3 | 32 | +61.7% | +65.6% |

What it shows:

- **The edge is broad.** Every slice with more than a handful of bets is worth something by BSP. Tracks run +4.0%
  (HVL) to +17.0% (MEP), apart from SAN's 38 bets. Boxes run +3.7% (box 2) to +13.9% (box 7). Every distance, every
  field size and every price band is positive. The card does not live on one track, one box or one kind of race.
- **BSP is not a fair judge everywhere, so some of the biggest numbers are not to be believed.** BSP expected more
  winners than came for maidens (27 against 38.3, so +31.0% a bet by BSP and -20.5% realised), for races from 7pm
  (104 against 113.3), for box 4 (29 against 38.4), at SAN (8 against 12.2) and in races where a dog was scratched
  after the open (67 against 73.9). In those slices BSP's own price was too short, and its verdict on our bets is too
  kind.
- **Where both halves agree and BSP is fair, three leads stand out:**
  - **the earliest markets.** Races TAB first priced 48 hours or more before the jump are worth +50.4% a bet (8.3),
    +47.0% to January 2026 and +57.2% since. There were 13 winners where BSP expected 13.2, and the realised result
    was +25.4%. That is 39 bets in 22 months. The races TAB first priced between noon and 6pm look the same (+50.0%,
    33 bets) and are probably mostly the same races; this run did not check how far the two overlap. This is the founder's "we will win long term on opening" in its plainest form: the earlier
    TAB's first price is set, the softer it is.
  - **small fields.** Six or fewer runners at the bet: +15.0% (4.0), +16.6% and +13.6%, 66 winners against 65.9,
    +16.1% realised, 219 bets.
  - **450 to 549 m.** +12.7% (2.6), +14.0% and +11.0%, 114 winners against 117.4, +3.1% realised, 421 bets.
- **The weakest big slice is grade 5.** It is the most common class (556 bets) and is worth only +3.6% (1.6) by BSP,
  +3.7% and +3.5% in the halves. Realised it made +13.9%, with 149 winners where BSP expected 138.8, so there BSP was
  harsher than the result.
- **Fifty-odd slices make some false leads by chance**, about two or three at two standard errors. The halves check
  and the BSP check cut that down, but they do not remove it.

What it means: no rule from this goes on the card. But there is a clean way to test the leads: the Betwatch years
before February 2025, which no test of these slices has looked at (the held blend's two weights were fitted on
December 2023 to June 2024, inside them, but the slices never were). Next: the three leads (TAB's first price 24 hours
or more before the jump, six or fewer at the bet, 450 to 549 m), the weak slice (grade 5) and BSP's misses (maidens,
7pm and later), stated now, on May 2023 to January 2025.

## Test 66: the edge map's leads, on the Betwatch years before them (16 Nov 2026, gh topaz run 43831752302, `topaz_round48.py`)

Test 65 named three leads, one weak slice and two places where BSP's own price was too short, all from February 2025
on. Stated before this run, the same measures on the Betwatch years no slice test had looked at: April 2023 to January
2025, 16,080 races and 114,194 runners that ran at TAB's first price, TAB's first price time known for every race. The
held blend's two weights were fitted on December 2023 to June 2024, inside these years, but the slices never were. 17
minutes.

The slices Test 65 named, each against the rest:

| slice | value | edge 1.1+: bets with a BSP | BSP's return per bet | its standard error | May 2023 to Apr 2024 | May 2024 to Jan 2025 | realised flat ROI | winners | BSP's expected winners | edge 1.3+: bets with a BSP | BSP's return per bet | realised flat ROI |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| every candidate | all | 2,057 | +29.9% | 1.4% | +35.8% | +14.2% | +22.8% | 566 | 599.1 | 248 | +80.4% | +62.3% |
| TAB's first price to the jump | 24 hours or more | 296 | +41.7% | 3.1% | +42.4% | +28.6% | +40.3% | 86 | 90.7 | 49 | +72.8% | +49.8% |
| TAB's first price to the jump | under 24 hours | 1,761 | +28.0% | 1.5% | +34.3% | +13.8% | +19.9% | 480 | 508.4 | 199 | +82.3% | +65.4% |
| TAB's first price to the jump, 48 | 48 hours or more | 67 | +39.6% | 5.4% | +40.6% | +33.1% | +39.3% | 20 | 19.2 | 9 | +62.7% | -100.0% |
| TAB's first price to the jump, 48 | under 48 hours | 1,990 | +29.6% | 1.4% | +35.6% | +13.9% | +22.2% | 546 | 579.9 | 239 | +81.1% | +68.4% |
| field at the bet | 6 or fewer | 348 | +32.8% | 4.4% | +39.6% | +18.7% | +31.8% | 106 | 112.5 | 47 | +112.8% | +90.8% |
| field at the bet | 7 or 8 | 1,709 | +29.4% | 1.4% | +35.1% | +13.1% | +21.0% | 460 | 486.6 | 201 | +72.8% | +55.6% |
| distance | 450 to 549 m | 718 | +26.0% | 1.9% | +31.0% | +12.8% | +10.5% | 185 | 208.3 | 89 | +62.4% | +44.1% |
| distance | other distances | 1,339 | +32.0% | 1.9% | +38.4% | +14.9% | +29.4% | 381 | 390.7 | 159 | +90.5% | +72.5% |
| class | grade 5 | 878 | +29.9% | 1.9% | +35.7% | +13.2% | +18.6% | 234 | 247.1 | 106 | +73.9% | +51.8% |
| class | maiden | 348 | +35.5% | 5.0% | +40.8% | +23.9% | +47.2% | 106 | 100.2 | 54 | +111.0% | +94.4% |
| class | other classes | 831 | +27.7% | 1.7% | +34.0% | +10.3% | +17.1% | 226 | 251.8 | 88 | +69.5% | +55.2% |
| Melbourne hour of the race | 7pm and later | 674 | +29.9% | 2.2% | +36.9% | +12.6% | +23.8% | 181 | 199.9 | 86 | +68.1% | +54.7% |
| Melbourne hour of the race | before 7pm | 1,383 | +30.0% | 1.8% | +35.3% | +15.0% | +22.3% | 385 | 399.1 | 162 | +87.0% | +66.3% |

The whole map on the same years:

| slice | value | edge 1.1+: bets with a BSP | BSP's return per bet | its standard error | May 2023 to Apr 2024 | May 2024 to Jan 2025 | realised flat ROI | winners | BSP's expected winners | edge 1.3+: bets with a BSP | BSP's return per bet | realised flat ROI |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| track | GEL | 191 | +28.9% | 3.5% | +34.1% | +16.7% | +23.6% | 53 | 60.7 | 21 | +62.7% | +199.3% |
| track | WBL | 264 | +32.2% | 3.7% | +40.2% | +9.4% | +21.7% | 77 | 81.0 | 29 | +99.5% | +114.6% |
| track | WGL | 191 | +31.7% | 3.9% | +38.3% | +9.9% | +17.9% | 54 | 56.6 | 26 | +58.2% | -32.2% |
| track | BEN | 204 | +32.9% | 3.7% | +42.8% | +9.3% | +42.9% | 65 | 57.7 | 24 | +86.4% | +50.8% |
| track | BAL | 174 | +33.8% | 5.7% | +41.0% | +14.2% | +14.3% | 41 | 50.8 | 23 | +85.8% | +34.8% |
| track | HVL | 217 | +21.4% | 3.5% | +24.6% | +13.1% | +4.4% | 50 | 61.4 | 26 | +25.3% | +99.6% |
| track | TRA | 191 | +39.8% | 5.2% | +40.9% | +29.1% | +51.4% | 56 | 51.8 | 31 | +90.2% | +116.4% |
| track | SHP | 124 | +37.9% | 10.5% | +42.7% | +25.3% | +67.6% | 39 | 32.2 | 17 | +184.4% | +35.3% |
| track | HOR | 107 | +27.5% | 4.1% | +31.6% | +14.1% | +34.3% | 38 | 34.2 | 5 | +34.5% | +132.0% |
| track | SLE | 98 | +17.8% | 6.6% | +29.7% | +9.7% | -20.5% | 19 | 26.5 | 11 | +88.3% | -6.7% |
| track | MEP | 85 | +17.3% | 5.4% | +20.3% | +10.4% | -4.2% | 19 | 23.6 | 15 | +83.2% | +28.0% |
| track | SAP | 81 | +18.1% | 4.6% | +21.9% | +9.2% | -4.6% | 22 | 25.4 | 4 | +85.8% | -100.0% |
| track | other tracks | 130 | +33.5% | 4.0% | +34.6% | +30.7% | +14.9% | 33 | 37.1 | 16 | +53.6% | -40.6% |
| distance | under 350 m | 118 | +19.3% | 5.1% | +20.8% | +15.0% | +9.6% | 27 | 33.8 | 10 | +21.2% | +379.0% |
| distance | 350 to 449 m | 1,114 | +33.8% | 2.1% | +40.6% | +14.9% | +30.4% | 321 | 323.9 | 140 | +96.5% | +57.7% |
| distance | 450 to 549 m | 718 | +26.0% | 1.9% | +31.0% | +12.8% | +10.5% | 185 | 208.3 | 89 | +62.4% | +44.1% |
| distance | 550 m and over | 107 | +27.6% | 3.9% | +33.7% | +15.0% | +40.6% | 33 | 33.0 | 9 | +74.2% | -38.9% |
| class | grade 4 or better | 205 | +25.5% | 3.3% | +30.4% | +13.2% | +4.2% | 50 | 60.9 | 29 | +70.7% | -3.9% |
| class | grade 5 | 1,011 | +29.3% | 1.7% | +34.9% | +12.7% | +19.3% | 271 | 290.2 | 120 | +71.7% | +43.7% |
| class | grade 6, 7, novice | 408 | +27.9% | 2.7% | +35.1% | +9.7% | +23.3% | 117 | 121.9 | 35 | +73.6% | +158.4% |
| class | maiden | 348 | +35.5% | 5.0% | +40.8% | +23.9% | +47.2% | 106 | 100.2 | 54 | +111.0% | +94.4% |
| class | unknown | 85 | +36.2% | 5.6% | +42.5% | +7.1% | +6.8% | 22 | 25.9 | 10 | +71.9% | -32.4% |
| box | 1 | 376 | +24.1% | 2.6% | +27.6% | +12.9% | +7.4% | 104 | 115.2 | 46 | +67.3% | -6.6% |
| box | 2 | 355 | +32.8% | 3.3% | +38.6% | +13.3% | +33.5% | 104 | 105.5 | 39 | +74.0% | +54.0% |
| box | 3 | 223 | +37.8% | 6.5% | +45.5% | +11.9% | +15.6% | 55 | 65.2 | 32 | +103.0% | +102.4% |
| box | 4 | 259 | +27.5% | 3.2% | +32.4% | +14.5% | +19.9% | 70 | 74.5 | 29 | +58.4% | +38.2% |
| box | 5 | 158 | +33.4% | 5.2% | +43.8% | +8.8% | +64.2% | 51 | 44.6 | 15 | +102.5% | +150.0% |
| box | 6 | 190 | +32.4% | 5.1% | +39.5% | +18.6% | +9.4% | 45 | 54.0 | 24 | +102.3% | +78.1% |
| box | 7 | 212 | +28.2% | 3.7% | +33.8% | +13.8% | +20.6% | 59 | 59.2 | 31 | +73.3% | +119.0% |
| box | 8 | 284 | +27.8% | 3.2% | +33.1% | +17.2% | +25.5% | 78 | 80.8 | 32 | +84.6% | +45.3% |
| our odds | 2 to 3 | 673 | +17.7% | 1.2% | +22.1% | +7.4% | +12.0% | 265 | 275.4 | 54 | +48.9% | +27.2% |
| our odds | 3 to 5 | 814 | +21.1% | 1.4% | +23.8% | +13.8% | +8.5% | 203 | 224.9 | 90 | +46.7% | +12.8% |
| our odds | 5 to 8 | 336 | +50.7% | 5.0% | +61.0% | +23.0% | +43.3% | 67 | 67.5 | 59 | +113.0% | +35.6% |
| our odds | 8 to 15 | 234 | +66.1% | 7.0% | +76.7% | +27.0% | +74.0% | 31 | 31.3 | 45 | +143.0% | +238.2% |
| field at the bet | 6 or fewer | 348 | +32.8% | 4.4% | +39.6% | +18.7% | +31.8% | 106 | 112.5 | 47 | +112.8% | +90.8% |
| field at the bet | 7 | 655 | +25.8% | 2.3% | +31.3% | +11.9% | +16.0% | 179 | 192.2 | 76 | +73.4% | +86.5% |
| field at the bet | 8 | 1,054 | +31.6% | 1.7% | +37.3% | +13.9% | +24.0% | 281 | 294.3 | 125 | +72.5% | +36.8% |
| scratched after the open | none | 1,835 | +29.5% | 1.5% | +35.5% | +14.8% | +20.4% | 488 | 528.6 | 218 | +81.6% | +61.0% |
| scratched after the open | one or more | 222 | +33.9% | 3.9% | +37.8% | +1.6% | +42.8% | 78 | 70.5 | 30 | +71.9% | +71.6% |
| TAB's book at its first price | under 115% | 9 | +52.5% | 25.2% | +85.2% | +26.3% | +61.1% | 2 | 1.9 | 7 | +65.0% | +0.0% |
| TAB's book at its first price | 115 to 125% | 57 | +31.4% | 8.7% | +36.2% | +23.2% | +22.7% | 16 | 18.4 | 7 | +91.7% | -100.0% |
| TAB's book at its first price | 125 to 135% | 1,658 | +31.6% | 1.6% | +36.0% | +16.7% | +22.2% | 458 | 489.7 | 197 | +85.4% | +73.5% |
| TAB's book at its first price | 135% and over | 333 | +20.7% | 2.7% | +32.9% | +6.3% | +24.7% | 90 | 89.0 | 37 | +54.6% | +45.1% |
| hours from TAB's first price to the jump | under 6 | 301 | +28.0% | 4.1% | +34.0% | +17.2% | +36.6% | 84 | 82.3 | 35 | +87.7% | +44.3% |
| hours from TAB's first price to the jump | 6 to 12 | 776 | +23.0% | 2.4% | +32.0% | +12.9% | +11.7% | 211 | 223.1 | 83 | +83.4% | +38.9% |
| hours from TAB's first price to the jump | 12 to 24 | 684 | +33.6% | 2.2% | +35.9% | +12.9% | +21.8% | 185 | 202.9 | 81 | +78.9% | +101.6% |
| hours from TAB's first price to the jump | 24 to 48 | 229 | +42.3% | 3.6% | +42.9% | +22.8% | +40.6% | 66 | 71.5 | 40 | +75.0% | +83.4% |
| hours from TAB's first price to the jump | 48 and over | 67 | +39.6% | 5.4% | +40.6% | +33.1% | +39.3% | 20 | 19.2 | 9 | +62.7% | -100.0% |
| Melbourne hour TAB first priced it | midnight to 6am | 9 | +32.6% | 27.5% | +49.0% | +12.0% | +12.2% | 2 | 3.0 | 2 | +124.1% | +405.0% |
| Melbourne hour TAB first priced it | 6am to noon | 1,182 | +23.4% | 1.9% | +31.6% | +13.7% | +19.3% | 325 | 334.5 | 124 | +80.0% | +28.0% |
| Melbourne hour TAB first priced it | noon to 6pm | 43 | +42.3% | 7.9% | +45.9% | +19.9% | +38.1% | 14 | 13.0 | 7 | +87.7% | +0.0% |
| Melbourne hour TAB first priced it | 6pm to midnight | 823 | +38.6% | 2.0% | +38.6% | +43.1% | +27.1% | 225 | 248.6 | 115 | +79.7% | +97.1% |
| Melbourne hour of the race | before 4pm | 702 | +27.2% | 2.4% | +31.0% | +15.9% | +26.9% | 191 | 197.2 | 82 | +85.1% | +76.3% |
| Melbourne hour of the race | 4pm to 7pm | 681 | +32.9% | 2.6% | +39.9% | +14.3% | +17.6% | 194 | 201.9 | 80 | +88.9% | +56.1% |
| Melbourne hour of the race | 7pm and later | 674 | +29.9% | 2.2% | +36.9% | +12.6% | +23.8% | 181 | 199.9 | 86 | +68.1% | +54.7% |

What it shows:

- **One lead holds, and it is the earliest markets.** Races TAB first priced 24 hours or more before the jump are worth
  +41.7% a bet (3.1) by BSP, against +28.0% (1.5) for the rest. That is a gap of about four standard errors, in both
  halves (+42.4% and +28.6%, against +34.3% and +13.8%). BSP's fairness is the same on both sides (86 winners against
  90.7, 480 against 508.4), and the result agrees (+40.3% realised, against +19.9%). At 48 hours or more it is +39.6%
  (5.4) against +29.6%, with 20 winners where BSP expected 19.2. So in both windows, from April 2023 to November
  2026, the races TAB first prices a day or more before the jump are the ones most worth taking at TAB's first
  price. Under a day the bands do not rise in order (+28.0%, +23.0%, +33.6% here). That is the founder's "win long
  term on opening", now out of sample.
- **The other leads do not hold.** Six or fewer at the bet is +32.8% (4.4) against +29.4% (1.4), inside its standard
  error. 450 to 549 m reverses: +26.0% against +32.0% for the other distances, and +10.5% realised against +29.4%.
  Grade 5 is not weak here (+29.9%, against +27.7% for the other classes). BSP's miss on maidens reverses (106 winners
  where it expected 100.2). Only BSP's miss on races from 7pm repeats (181 against 199.9, 0.91 of what it expected,
  against 0.96 before 7pm). So Test 65's warning about false leads was right: of three leads, one survived.
- **The edge was much bigger before 2025, and it has shrunk every year.** Judged by BSP, flat from 1.1x, the held
  blend's candidates were worth +35.8% a bet from May 2023 to April 2024, then +14.2% from May 2024 to January 2025,
  then +11.8% to January 2026 and +7.1% since (Test 62). There were also fewer of them: 2,057 candidates with a BSP in
  the 22 months to January 2025, against 1,120 in the 22 months since. At 1.3x there were 248 against 96. Realised,
  the years before February 2025 made +22.8% flat from 1.1x and +62.3% from 1.3x. Here BSP expected a few more winners
  than came (566 against 599.1), so it flatters these years a little.
- **TAB's first price moved from the night before to the morning.** In these years 823 of the 2,057 candidates were
  races TAB first priced between 6pm and midnight, and they were worth +38.6% a bet (+38.6% and +43.1% in the
  halves), against +23.4% for morning first prices. Since February 2025 there are 7 such candidates, and 1,074 of
  1,120 are first priced between 6am and noon (Test 65). Over the same time TAB's book got bigger: 135% or more on 333
  of 2,057 candidates before, against 409 of 1,120 since. TAB now opens later and with more margin. The shrinking
  edge is partly that, but not only that: morning first prices themselves went from +23.4% to +8.3% a bet.
- **One thing this cannot separate**: "TAB's first price" is the first TAB price Betwatch recorded. If Betwatch began
  recording later in the day, that would look the same as TAB opening later. The live tracker reads the same feed,
  so the card is judged on the same clock either way.

What it means: the card's edge is real but shrinking, and it lives most in the markets TAB prices earliest. Next: the
edge quarter by quarter, to see whether it is still falling. For each quarter, the log loss of TAB's first book, ours
alone, the held blend and BSP, which shows whether TAB got sharper or ours got duller. Also TAB's book and how early it
priced, and the candidates and their worth.

## Test 67: the edge quarter by quarter (16 Nov 2026, gh topaz run 43835138428, `topaz_round49.py`)

Test 66 found the edge much bigger before 2025 and TAB's first price moved from the night before to the morning. Here
it is quarter by quarter from April 2023 at TAB's first price: 33,285 races and 233,957 runners that ran, 26 minutes.
Each quarter gets the log loss of each forecast on winners in races with nothing scratched after the open and a BSP on
every runner. The race mix changes from quarter to quarter, so each forecast's distance from BSP is the comparison,
not its level. Then TAB's market, and the held blend's candidates flat from 1.1x and 1.3x, judged by BSP and realised.

Log loss by quarter (lower is better):

| quarter | races | TAB's first book | ours alone | blend, held | BSP | TAB's first book minus BSP | ours minus BSP | blend minus BSP |
|---|---|---|---|---|---|---|---|---|
| 2023Q2 | 1,743 | 1.6494 | 1.6095 | 1.6002 | 1.5299 | +0.1194 | +0.0796 | +0.0702 |
| 2023Q3 | 1,809 | 1.6095 | 1.5868 | 1.5689 | 1.4918 | +0.1177 | +0.0951 | +0.0771 |
| 2023Q4 | 2,023 | 1.6344 | 1.6111 | 1.5947 | 1.5235 | +0.1109 | +0.0876 | +0.0712 |
| 2024Q1 | 1,902 | 1.6200 | 1.6134 | 1.5905 | 1.5080 | +0.1119 | +0.1054 | +0.0825 |
| 2024Q2 | 1,901 | 1.6016 | 1.5870 | 1.5624 | 1.5007 | +0.1009 | +0.0863 | +0.0617 |
| 2024Q3 | 1,957 | 1.5995 | 1.6004 | 1.5711 | 1.5028 | +0.0968 | +0.0977 | +0.0683 |
| 2024Q4 | 1,998 | 1.5814 | 1.5851 | 1.5519 | 1.5018 | +0.0796 | +0.0833 | +0.0500 |
| 2025Q1 | 1,824 | 1.6201 | 1.6253 | 1.6022 | 1.5299 | +0.0902 | +0.0954 | +0.0723 |
| 2025Q2 | 1,542 | 1.5940 | 1.5919 | 1.5640 | 1.5169 | +0.0771 | +0.0750 | +0.0472 |
| 2025Q3 | 1,535 | 1.5626 | 1.5636 | 1.5328 | 1.4778 | +0.0848 | +0.0858 | +0.0551 |
| 2025Q4 | 1,441 | 1.5881 | 1.5931 | 1.5628 | 1.5053 | +0.0828 | +0.0878 | +0.0575 |
| 2026Q1 | 1,693 | 1.5947 | 1.6247 | 1.5866 | 1.5116 | +0.0831 | +0.1132 | +0.0751 |
| 2026Q2 | 1,770 | 1.6104 | 1.6139 | 1.5864 | 1.5319 | +0.0785 | +0.0820 | +0.0545 |
| 2026Q3 | 1,908 | 1.5941 | 1.5990 | 1.5712 | 1.4990 | +0.0950 | +0.1000 | +0.0721 |
| 2026Q4 | 644 | 1.5331 | 1.5313 | 1.4956 | 1.4166 | +0.1164 | +0.1147 | +0.0790 |

TAB's market and the held blend's candidates by quarter:

| quarter | TAB's mean book | median hours from its first price to the jump | first priced 6pm to midnight | first priced a day or more ahead | from 1.1x: bets with a BSP | worth a bet by BSP | its standard error | realised flat ROI | from 1.3x: bets with a BSP | worth a bet by BSP | realised flat ROI |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023Q2 | 131.8% | 22.3 | 98% | 34% | 447 | +37.6% | 2.8% | +41.5% | 64 | +79.8% | +138.8% |
| 2023Q3 | 134.0% | 21.6 | 83% | 30% | 377 | +39.3% | 3.0% | +9.8% | 49 | +84.3% | +67.6% |
| 2023Q4 | 132.9% | 9.1 | 13% | 8% | 316 | +29.8% | 3.8% | +38.9% | 44 | +86.5% | +44.5% |
| 2024Q1 | 132.4% | 8.6 | 0% | 2% | 256 | +38.0% | 6.0% | +42.9% | 33 | +126.5% | +108.2% |
| 2024Q2 | 132.6% | 8.8 | 1% | 2% | 264 | +27.0% | 3.2% | +11.9% | 31 | +66.2% | -20.6% |
| 2024Q3 | 133.4% | 9.4 | 0% | 1% | 188 | +9.7% | 2.5% | -14.2% | 11 | +14.8% | -61.8% |
| 2024Q4 | 134.0% | 9.3 | 1% | 3% | 142 | +7.4% | 2.8% | -3.7% | 11 | +20.5% | -100.0% |
| 2025Q1 | 133.9% | 10.2 | 3% | 1% | 188 | +13.0% | 3.2% | +15.0% | 20 | +62.6% | +42.7% |
| 2025Q2 | 134.2% | 10.6 | 0% | 2% | 153 | +16.5% | 5.6% | +0.8% | 15 | +105.7% | +86.4% |
| 2025Q3 | 134.7% | 10.7 | 0% | 1% | 150 | +9.2% | 3.2% | +2.1% | 13 | +19.1% | +2.3% |
| 2025Q4 | 135.2% | 11.0 | 0% | 2% | 139 | +11.1% | 3.5% | -0.0% | 12 | +30.4% | +6.7% |
| 2026Q1 | 134.6% | 10.7 | 2% | 1% | 171 | +0.7% | 2.5% | -6.9% | 13 | +19.4% | -26.4% |
| 2026Q2 | 134.6% | 10.4 | 0% | 1% | 172 | +8.7% | 3.6% | +26.9% | 13 | +27.9% | +106.5% |
| 2026Q3 | 134.4% | 10.3 | 0% | 1% | 169 | +8.0% | 3.2% | +4.7% | 11 | +21.7% | +119.1% |
| 2026Q4 | 134.9% | 10.0 | 0% | 2% | 45 | +17.7% | 8.6% | +35.6% | 4 | +102.3% | -100.0% |

What it shows:

- **The edge fell in one step in mid-2024, not steadily, and it has held since.** Judged by BSP, the held blend's
  candidates from 1.1x were worth +27% to +39% a bet in every quarter from April 2023 to June 2024. From July 2024 on
  they are worth +0.7% to +17.7% (+9.7% and +7.4% in the two quarters after the step, then +13.0%, +16.5%, +9.2%,
  +11.1%, +0.7%, +8.7%, +8.0% and +17.7% on the part of this quarter so far). That is roughly flat at about +10%,
  with a standard error near 3 points a quarter. At 1.3x the card's bets fell from 31 to 64 a quarter to 11 to 20.
- **The step is TAB getting sharper, not ours getting worse.** TAB's first book was 0.11 to 0.12 worse than BSP
  from April 2023 to March 2024, then 0.101, 0.097 and 0.080 through the rest of 2024, and 0.077 to 0.095 since (0.116
  in the part of this quarter so far). Ours alone stayed 0.075 to 0.115 from BSP the whole time. From April 2023 to
  June 2024 ours beat TAB's first book by 0.040, 0.023, 0.023, 0.007 and 0.015 a quarter. From July 2024 on they are
  level, within about 0.005 either way in every quarter but one, 2026Q1, when ours was 0.030 worse. The edge was the
  gap between ours and TAB's first book, and TAB closed it.
- **It is not the move to the morning.** TAB's first price moved from the night before (98% of races in 2023Q2) to
  the morning (13% in 2023Q4, none from 2024Q1) a full half-year before the step. Through that half-year the edge held
  at +27% to +38% a bet. TAB's mean book has crept up from 132% to 135%.
- **The blend still beats TAB's first book alone in every quarter**, by 0.008 to 0.049 of log loss (0.02 to 0.03 in
  most quarters since mid-2024). So ours still adds to TAB's price. What it no longer does is beat it on its own.

What it means: the edge that pays now is about +10% a bet across the band, and about +35% where the card bets (Test
62). It has held for nine quarters. To widen it, ours has to know something TAB's opening price does not. The biggest
single step any test has found for ours, Isolynx tracking and the checks (Test 35, "the biggest single step since
GRV's rating"), was decided for the win model and has never been walked forward. That is next.

## Test 68: Isolynx in ours, walked forward, at TAB's open (16 Nov 2026, gh topaz run 43869881288, `topaz_round50.py`)

Test 67 found that since mid-2024 TAB's first book has caught up with ours, and the edge stepped down with it. To
widen the edge, ours has to know something TAB's opening price does not. Isolynx tracking and the checks (Test 35) were
the biggest single step any test had found for ours, 0.0039 closer to BSP. They were decided for the win model and had
never been walked forward.

**The data.** The first attempt, run 43839709337, found the Isolynx cache gone: GitHub evicts a cache nobody has read
for seven days. Run 43841334484 pulled it again: 9,836 dogs and 97,964 tracked runs, 20 Oct 2022 to 16 Nov 2026, none
failed. It is cached as topaz-isolynx-43841334484. This run used 97,851 tracked runs of 9,831 dogs. Across all the
history, a runner has a tracked run before its race 24% of the time.

**The test, stated before the run.** Ours was refitted every six months from November 2022, exactly as the saved walk
is, with Isolynx's 19 inputs added: 15 tracking and 4 checks. Nothing else changed. Both walks were then scored on the
same field at TAB's first price from May 2023: 32,548 races and 228,695 runners that ran, 96 minutes. Each version of
ours was blended with TAB's first book at the held weights (0.54 ours, 0.67 TAB). Those weights were fitted for the
walk without Isolynx, so if anything they favour it. The bets are judged on the card's rule at 1.3x, every return after
TAB's deduction, and by BSP. The new walk is saved as 3175ebcbfe9eb070 for later rounds.

Log loss on winners, in races with nothing scratched after the open and a BSP on every runner (lower is better):

| period | races | ours, no Isolynx | ours, with Isolynx | TAB's first book | blend, no Isolynx | blend, with Isolynx | BSP |
|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | 13,537 | 1.5979 | 1.5942 | 1.6104 | 1.5752 | 1.5731 | 1.5059 |
| Feb 2025 to Jan 2026 | 6,083 | 1.5975 | 1.5909 | 1.5901 | 1.5666 | 1.5636 | 1.5108 |
| Feb 2026 on | 5,510 | 1.6011 | 1.5964 | 1.5926 | 1.5708 | 1.5686 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5992 | 1.5935 | 1.5913 | 1.5686 | 1.5659 | 1.5065 |

The card's rule at 1.3x, at TAB's first price after TAB's deduction:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | no Isolynx | 228 | 53 | 1.362 | +2.5 | +64.2% | +79.4% | +212 | 14 of 21 | 88.2% | +0.461 |
| May 2023 to Jan 2025 | with Isolynx | 223 | 51 | 1.332 | +2.3 | +50.9% | +52.4% | +139 | 13 of 21 | 87.9% | +0.475 |
| Feb 2025 to Jan 2026 | no Isolynx | 57 | 18 | 1.620 | +2.4 | +33.5% | +62.0% | +44 | 8 of 12 | 68.4% | +0.322 |
| Feb 2025 to Jan 2026 | with Isolynx | 45 | 14 | 1.563 | +1.9 | +35.1% | +46.5% | +29 | 7 of 12 | 71.1% | +0.386 |
| Feb 2026 on | no Isolynx | 41 | 14 | 1.740 | +2.4 | +65.9% | +66.3% | +39 | 8 of 10 | 66.7% | +0.157 |
| Feb 2026 on | with Isolynx | 47 | 17 | 1.876 | +3.0 | +90.4% | +108.6% | +68 | 7 of 10 | 63.6% | +0.155 |
| Feb 2025 on | no Isolynx | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 67.7% | +0.255 |
| Feb 2025 on | with Isolynx | 92 | 31 | 1.721 | +3.5 | +63.3% | +78.0% | +97 | 14 of 22 | 67.4% | +0.272 |

BSP's verdict, flat (price paid x BSP's chance - 1):

| period | blend | rule | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | no Isolynx | 1.1x | 1,900 | 517 | 551.5 | -1.8 | +20.9% | +29.6% | 1.4% | +561.8 |
| May 2023 to Jan 2025 | with Isolynx | 1.1x | 1,913 | 547 | 559.9 | -0.7 | +26.0% | +32.0% | 1.4% | +612.1 |
| May 2023 to Jan 2025 | no Isolynx | 1.3x | 228 | 53 | 63.4 | -1.6 | +64.2% | +80.0% | 7.9% | +182.4 |
| May 2023 to Jan 2025 | with Isolynx | 1.3x | 223 | 51 | 63.8 | -2.0 | +50.9% | +82.0% | 7.9% | +182.9 |
| Feb 2025 to Jan 2026 | no Isolynx | 1.1x | 617 | 158 | 167.5 | -0.9 | +1.7% | +11.8% | 2.0% | +72.8 |
| Feb 2025 to Jan 2026 | with Isolynx | 1.1x | 601 | 160 | 167.3 | -0.7 | +6.3% | +12.6% | 2.0% | +75.6 |
| Feb 2025 to Jan 2026 | no Isolynx | 1.3x | 57 | 18 | 17.6 | +0.1 | +33.5% | +59.0% | 13.4% | +33.6 |
| Feb 2025 to Jan 2026 | with Isolynx | 1.3x | 45 | 14 | 14.6 | -0.2 | +35.1% | +69.5% | 16.1% | +31.3 |
| Feb 2026 on | no Isolynx | 1.1x | 503 | 137 | 129.5 | +0.8 | +13.2% | +7.1% | 2.0% | +35.5 |
| Feb 2026 on | with Isolynx | 1.1x | 539 | 149 | 145.1 | +0.4 | +6.5% | +9.4% | 1.8% | +50.7 |
| Feb 2026 on | no Isolynx | 1.3x | 39 | 12 | 9.7 | +0.9 | +55.2% | +27.4% | 8.7% | +10.7 |
| Feb 2026 on | with Isolynx | 1.3x | 44 | 14 | 10.7 | +1.2 | +79.9% | +27.6% | 8.2% | +12.1 |
| Feb 2025 on | no Isolynx | 1.1x | 1,120 | 295 | 297.0 | -0.1 | +6.9% | +9.7% | 1.4% | +108.3 |
| Feb 2025 on | with Isolynx | 1.1x | 1,140 | 309 | 312.4 | -0.2 | +6.4% | +11.1% | 1.4% | +126.3 |
| Feb 2025 on | no Isolynx | 1.3x | 96 | 30 | 27.2 | +0.7 | +42.3% | +46.1% | 8.8% | +44.3 |
| Feb 2025 on | with Isolynx | 1.3x | 89 | 28 | 25.3 | +0.7 | +57.3% | +48.8% | 9.3% | +43.4 |

The card's rule at 1.3x on its own Kelly stakes, by BSP:

| period | blend | bets with a BSP | Kelly units staked | realised Kelly units | BSP's return, Kelly units | BSP's return per unit staked |
|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | no Isolynx | 228 | 267 | +212.4 | +240.2 | +89.8% |
| May 2023 to Jan 2025 | with Isolynx | 223 | 265 | +138.9 | +240.4 | +90.7% |
| Feb 2025 to Jan 2026 | no Isolynx | 57 | 70 | +43.6 | +48.8 | +69.5% |
| Feb 2025 to Jan 2026 | with Isolynx | 45 | 61 | +28.6 | +40.2 | +65.5% |
| Feb 2026 on | no Isolynx | 39 | 54 | +25.3 | +22.4 | +41.7% |
| Feb 2026 on | with Isolynx | 44 | 56 | +50.6 | +22.1 | +39.4% |
| Feb 2025 on | no Isolynx | 96 | 124 | +68.9 | +71.2 | +57.5% |
| Feb 2025 on | with Isolynx | 89 | 117 | +79.1 | +62.3 | +53.1% |

Since February 2025, the two blends make 98 and 92 bets, and 63 of them are on the same dog.

What it shows:

- **Isolynx makes ours a better forecaster in every period.** Ours improves by 0.0037, 0.0066 and 0.0047 in the three
  periods (0.0057 since February 2025), and the blend by 0.0021, 0.0030 and 0.0022 (0.0027). That is in line with Test
  35's 0.0039 on the standard split, and in the same direction everywhere. The script printed no paired standard
  error, so the evidence is the consistency, not a z-score.
- **It closes most of the gap TAB opened.** Since February 2025, ours without Isolynx was 0.0079 behind TAB's first
  book (1.5992 against 1.5913). With Isolynx it is 0.0022 behind (1.5935). Before 2025, ours was already 0.0125
  ahead, and with Isolynx it is 0.0162 ahead. The blend's distance from BSP since February 2025 falls from 0.0621 to 0.0594.
- **The better forecaster does not yet buy better bets at the card's line.** Since February 2025, judged by BSP:
  - **From 1.1x:** worth +11.1% a bet against +9.7%, ahead in every period by 0.8 to 2.4 points. Each period's gap is
    inside one standard error.
  - **At the card's 1.3x, flat:** +48.8% against +46.1% a bet, the same within noise.
  - **On the card's own Kelly stakes:** BSP's return is 62.3 units against 71.2, on 117 units staked against 124.
  - **Realised:** better since February 2025 (+97 units against +83, A/E 1.721 against 1.670) and worse before it (+139
    against +212). Two years of results at about 90 bets is the noise Test 62 measured, so the realised gap is not
    evidence either way.

What it means: Isolynx is a real gain for ours, measured where it counts most for the long run: closer to BSP, and level
with TAB's first book instead of behind it. It does not show in the card's bets yet. One likely reason is stated here
and not yet tested. The blend's weights, 0.54 ours and 0.67 TAB, were fitted on December 2023 to June 2024 for ours
without Isolynx. A better ours deserves more weight, and the held weights never give it any.

**Next:** fit the blend's two weights for the Isolynx walk on the same window, December 2023 to June 2024. Hold them from
February 2025, and judge the card's rule and BSP's verdict again on the same races. The card does not change. Putting
Isolynx on the nightly card would also need a nightly Isolynx pull for the day's dogs, and that is the founder's call
once the bets show the gain.

## Test 69: the blend refitted for ours with Isolynx (16 Nov 2026, gh topaz run 43892090235, `topaz_round51.py`)

Test 68 found that Isolynx makes ours a better forecaster, but the card's bets came out the same by BSP. Those bets used
the held weights, 0.54 ours and 0.67 TAB, which Test 51 fitted for ours without Isolynx. The idea was that a better ours
deserves more weight. This round refits the weights.

**The test, stated before the run.** Both of round 50's saved walks were read by name, so the prices are round 50's
exactly: 32,548 races and 228,695 runners that ran from May 2023, in 17 minutes. Each version of ours was blended with
TAB's first book at weights fitted on Test 51's window, December 2023 to June 2024, on races with nothing scratched
after the open. The judges are the ones Test 68 used. The refit without Isolynx checks that the fit is the one Test 51
made. As a second test, the weights were fitted on February 2025 to January 2026 and judged on February 2026 on only.

The first attempt, run 43887079972, stopped at the log-loss table. Under pandas copy-on-write the mask was a read-only
array. The weights had already been fitted, and they match this run's.

The weights:

| blend | fitted on | ours | TAB |
|---|---|---|---|
| both | Test 51, held | 0.54 | 0.67 |
| no Isolynx | Dec 2023 to Jun 2024 | 0.55 | 0.65 |
| with Isolynx | Dec 2023 to Jun 2024 | 0.57 | 0.62 |
| no Isolynx | Feb 2025 to Jan 2026 | 0.40 | 0.84 |
| with Isolynx | Feb 2025 to Jan 2026 | 0.44 | 0.79 |

Log loss on winners, in races with nothing scratched after the open and a BSP on every runner (lower is better):

| period | races | TAB's first book | no Isolynx, 0.54 / 0.67 | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | BSP |
|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | 13,537 | 1.6104 | 1.5752 | 1.5731 | 1.5752 | 1.5731 | 1.5059 |
| Feb 2025 to Jan 2026 | 6,083 | 1.5901 | 1.5666 | 1.5636 | 1.5669 | 1.5641 | 1.5108 |
| Feb 2026 on | 5,510 | 1.5926 | 1.5708 | 1.5686 | 1.5710 | 1.5692 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5913 | 1.5686 | 1.5659 | 1.5688 | 1.5665 | 1.5065 |

The card's rule at 1.3x since February 2025, at TAB's first price after TAB's deduction (the run log has each period):

| blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit |
|---|---|---|---|---|---|---|---|---|
| no Isolynx, 0.54 / 0.67 (the card) | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 |
| with Isolynx, 0.54 / 0.67 | 92 | 31 | 1.721 | +3.5 | +63.3% | +78.0% | +97 | 14 of 22 |
| no Isolynx, refitted | 116 | 32 | 1.455 | +2.4 | +24.2% | +55.4% | +81 | 16 of 22 |
| with Isolynx, refitted | 148 | 39 | 1.424 | +2.5 | +24.6% | +63.5% | +119 | 14 of 22 |

BSP's verdict since February 2025 (price paid x BSP's chance - 1):

| blend | flat from 1.1x: bets | BSP's return per bet | its standard error | units | flat from 1.3x: bets | BSP's return per bet | its standard error | units | card's Kelly stakes: units staked | BSP's units | per unit staked |
|---|---|---|---|---|---|---|---|---|---|---|---|
| no Isolynx, 0.54 / 0.67 (the card) | 1,120 | +9.7% | 1.4% | +108.3 | 96 | +46.1% | 8.8% | +44.3 | 124 | +71.2 | +57.5% |
| with Isolynx, 0.54 / 0.67 | 1,140 | +11.1% | 1.4% | +126.3 | 89 | +48.8% | 9.3% | +43.4 | 117 | +62.3 | +53.1% |
| no Isolynx, refitted | 1,197 | +9.1% | 1.4% | +108.8 | 114 | +41.3% | 7.8% | +47.0 | 141 | +77.6 | +55.1% |
| with Isolynx, refitted | 1,453 | +9.2% | 1.2% | +134.2 | 143 | +36.5% | 6.8% | +52.2 | 179 | +83.6 | +46.8% |

The second fit, February 2025 to January 2026, judged on February 2026 on (5,510 races in the log loss):

| blend | log loss | 1.3x: bets | winners | realised flat ROI | BSP's return per bet | from 1.1x: bets with a BSP | BSP's return per bet | its standard error | BSP's units |
|---|---|---|---|---|---|---|---|---|---|
| no Isolynx, 0.54 / 0.67 | 1.5708 | 41 | 14 | +65.9% | +27.4% | 503 | +7.1% | 2.0% | +35.5 |
| with Isolynx, 0.54 / 0.67 | 1.5686 | 47 | 17 | +90.4% | +27.6% | 539 | +9.4% | 1.8% | +50.7 |
| no Isolynx, fitted Feb 2025 to Jan 2026 | 1.5692 | 5 | 1 | -30.0% | +72.3% | 94 | +18.5% | 4.1% | +17.4 |
| with Isolynx, fitted Feb 2025 to Jan 2026 | 1.5676 | 10 | 5 | +190.0% | +64.5% | 181 | +17.9% | 3.6% | +32.4 |

(In the 1.3x columns, BSP's return per bet is over the bets with a BSP: 39, 44, 4 and 9.)

What it shows:

- **The idea was wrong. A better ours does not earn much more weight.** Refitted on Test 51's window, ours with Isolynx
  gets 0.57 and TAB 0.62, against the held 0.54 and 0.67. The refit without Isolynx comes back at 0.55 and 0.65, close
  to Test 51's, so the fit is the same one.
- **The refit forecasts no better than the held weights.** Out of sample, from February 2025, it is 0.0006 worse with
  Isolynx (1.5665 against 1.5659) and 0.0002 worse without. Before 2025 the two are equal, as expected, because the fit
  window is inside that period.
- **The refit makes more bets, each worth less.** With Isolynx, refitted, the card's rule makes 148 bets since February
  2025 against the card's 98, with 73 dogs in common.
  - By BSP, on the card's own stakes, they are worth 83.6 units on 179 staked, against 71.2 on 124. That is more in
    total, but +46.8% a unit staked against +57.5%. Flat at 1.3x it is +36.5% a bet against +46.1%.
  - Realised, it won +119 Kelly units against +83, at an A/E of 1.424 against 1.670.
  - This is the stake-and-threshold question of Tests 63 and 64 again, not a better model. More weight on ours means
    more disagreement with TAB, so more dogs clear 1.3x.
- **The weights that forecast best are not the ones that bet best.** The fit on the last year puts much more weight on
  TAB: 0.79 to 0.84 against 0.67. It forecasts February 2026 on better than the held weights: 0.0016 better without
  Isolynx, 0.0010 better with. That is Test 67's sharper TAB showing up in the weights.
  - At the card's 1.3x, those weights make 5 and 10 bets in nine and a half months. The held weights make 41 and 47.
  - By BSP, the few bets are worth more each (+64% to +72%, on 4 and 9 bets) and less in total.
  - From 1.1x it is the same picture: 181 bets at +17.9% each with Isolynx (+32.4 units), against 539 at +9.4% at the
    held weights (+50.7 units).
- **Every blend's bets at 1.3x are still worth a lot by BSP**, +36% to +49% a bet flat since February 2025. Nothing here
  says the card is wrong. What it does not show is a way to make the card's bets better, rather than just more or
  fewer of them.

What it means: Test 68 still stands. Isolynx makes ours a better forecaster, and the held weights already suit it. No
refit helps. Each weighting and threshold picks a different point on one trade-off between the number of bets and the
value of each. Comparing blends by the bets each makes at 1.3x mixes that trade-off with how good the model is.

**Next:**
- Compare the blends at the same number of bets. For each, rank its candidates in the card's odds band by edge, and
  judge the best 50, 100, 200, 400 and 800 since February 2025 by BSP. A better model gives better bets at every count.
  The counts are set over the whole period, which looks ahead, but they are the same for every blend, so the comparison
  is fair.
- Split the same comparison by whether the race is at one of the five tracks Isolynx covers. The gain should be where
  the tracking is.

The card does not change.

## Test 70: the blends at the same number of bets, and where Isolynx's gain lands (16 Nov 2026, gh topaz run 43896513552, `topaz_round52.py`)

Test 69 showed that comparing blends by the bets each makes at 1.3x mixes two things: how many bets a blend makes, and
how good its model is. Here the four blends of Test 69 are compared at the same number of bets.

**The test, stated before the run.** The prices are round 50's, from both saved walks read by name, on 32,548 races
and 228,695 runners that ran from May 2023, in 17 minutes. 9,997 of the races are at a track Isolynx covers. A runner
has a tracked run before its race 64% of the time (85% at a tracked track).

- **The ranking.** For each blend, take every candidate in the card's band (our odds 2 to 15) that has a BSP, rank them
  by edge (TAB's first price x the blend's chance), and judge the best 50 to 1,600 since February 2025 by BSP, flat,
  after TAB's deduction.
- **The breakdowns.** The same in each half at half the counts, and split by the race and by the runner at 25 to 400.
- **The forecasts.** Log loss split the same two ways.
- **The caveat.** The counts are set over the whole period, which is a look ahead, but it is the same look ahead for
  every blend.

The tables give BSP's return per bet (price paid x BSP's chance - 1). The run log has the winners, BSP's expected
winners, z and the realised flat ROI for every row.

Since February 2025:

| best | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 50 | 1.37 | +61.5% | +51.5% | +59.8% | +71.2% | 10.2% to 15.0% |
| 100 | 1.30 | +46.8% | +46.8% | +43.7% | +46.4% | 8.5% to 8.6% |
| 200 | 1.24 | +29.5% | +28.8% | +30.8% | +30.5% | 5.0% to 5.3% |
| 400 | 1.18 | +21.4% | +21.1% | +20.4% | +20.1% | 2.9% to 3.0% |
| 800 | 1.13 | +13.4% | +15.0% | +12.4% | +14.9% | 1.7% to 1.8% |
| 1,600 | 1.07 | +7.2% | +8.4% | +6.8% | +8.7% | 1.1% |

In each half, at half the counts:

| best, Feb 2025 to Jan 2026 | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 25 | 1.38 | +88.2% | +72.3% | +91.1% | +100.9% | 15.6% to 26.6% |
| 50 | 1.31 | +66.1% | +64.8% | +65.6% | +64.1% | 14.7% to 15.0% |
| 100 | 1.25 | +38.5% | +36.3% | +39.6% | +38.9% | 8.4% to 8.5% |
| 200 | 1.19 | +26.1% | +26.4% | +24.6% | +24.0% | 4.7% to 4.8% |
| 400 | 1.14 | +16.0% | +18.9% | +15.7% | +17.4% | 2.7% to 2.8% |
| 800 | 1.08 | +10.4% | +10.5% | +10.4% | +10.5% | 1.6% to 1.7% |

| best, Feb 2026 on | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 25 | 1.34 | +30.3% | +32.7% | +35.3% | +37.8% | 11.2% to 12.5% |
| 50 | 1.29 | +24.6% | +29.6% | +24.0% | +27.9% | 7.6% to 8.1% |
| 100 | 1.23 | +22.6% | +22.9% | +22.1% | +22.2% | 5.7% to 6.0% |
| 200 | 1.17 | +17.3% | +16.0% | +15.9% | +16.7% | 3.4% to 3.6% |
| 400 | 1.12 | +10.1% | +11.1% | +10.0% | +11.4% | 2.2% to 2.3% |
| 800 | 1.06 | +3.7% | +6.1% | +3.8% | +6.7% | 1.4% to 1.5% |

Since February 2025, by the race:

| best, at a tracked track | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 25 | 1.33 | +73.4% | +69.4% | +72.8% | +64.7% | 25.6% to 26.3% |
| 50 | 1.27 | +40.4% | +47.0% | +40.8% | +49.3% | 14.1% to 15.2% |
| 100 | 1.20 | +31.1% | +31.3% | +30.8% | +31.1% | 8.3% to 8.4% |
| 200 | 1.15 | +19.1% | +21.0% | +17.5% | +18.5% | 4.6% to 4.8% |
| 400 | 1.09 | +9.4% | +11.1% | +8.9% | +11.6% | 2.7% to 2.8% |

| best, at the other tracks | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 25 | 1.38 | +49.7% | +61.0% | +55.0% | +67.5% | 14.8% to 15.6% |
| 50 | 1.31 | +44.1% | +43.1% | +45.5% | +48.1% | 9.8% to 10.1% |
| 100 | 1.26 | +28.2% | +28.4% | +28.2% | +29.4% | 5.9% to 6.2% |
| 200 | 1.21 | +20.2% | +20.4% | +19.2% | +19.5% | 3.7% |
| 400 | 1.15 | +14.6% | +15.6% | +14.1% | +15.4% | 2.3% |

Since February 2025, by the runner:

| best, runner with a tracked run before | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 25 | 1.39 | +70.7% | +45.3% | +79.4% | +68.0% | 13.8% to 26.7% |
| 50 | 1.32 | +46.6% | +50.5% | +46.6% | +49.1% | 14.4% to 14.7% |
| 100 | 1.26 | +28.4% | +31.4% | +27.2% | +32.2% | 7.9% to 8.5% |
| 200 | 1.20 | +19.1% | +20.2% | +17.6% | +20.5% | 4.6% to 4.8% |
| 400 | 1.15 | +12.9% | +15.2% | +12.0% | +14.8% | 2.7% |

| best, runner with none | edge of the last one in, the card | the card | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | standard error |
|---|---|---|---|---|---|---|
| 25 | 1.32 | +68.9% | +60.9% | +67.0% | +66.0% | 14.5% to 15.1% |
| 50 | 1.27 | +38.8% | +43.3% | +42.9% | +43.6% | 9.1% to 9.9% |
| 100 | 1.20 | +35.3% | +32.5% | +36.8% | +31.0% | 5.8% to 6.0% |
| 200 | 1.14 | +21.7% | +22.7% | +21.5% | +21.1% | 3.7% to 3.8% |
| 400 | 1.09 | +12.0% | +13.2% | +13.0% | +14.2% | 2.3% to 2.5% |

Log loss on the winners, split by the group the winner is in (lower is better):

| period | group | winners | TAB's first book | ours, no Isolynx | ours, with Isolynx | no Isolynx, 0.54 / 0.67 (the card) | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | BSP |
| May 2023 to Jan 2025 | at a tracked track | 4,571 | 1.5905 | 1.5817 | 1.5787 | 1.5576 | 1.5559 | 1.5576 | 1.5560 | 1.4930 |
| May 2023 to Jan 2025 | at the other tracks | 8,966 | 1.6205 | 1.6061 | 1.6021 | 1.5841 | 1.5819 | 1.5841 | 1.5818 | 1.5124 |
| May 2023 to Jan 2025 | runner with a tracked run before | 8,093 | 1.5994 | 1.5921 | 1.5625 | 1.5684 | 1.5526 | 1.5684 | 1.5519 | 1.4926 |
| May 2023 to Jan 2025 | runner with none | 5,444 | 1.6266 | 1.6064 | 1.6413 | 1.5853 | 1.6037 | 1.5853 | 1.6047 | 1.5257 |
| Feb 2025 on | at a tracked track | 3,469 | 1.5635 | 1.5772 | 1.5688 | 1.5437 | 1.5396 | 1.5439 | 1.5402 | 1.4779 |
| Feb 2025 on | at the other tracks | 8,124 | 1.6032 | 1.6086 | 1.6040 | 1.5792 | 1.5772 | 1.5795 | 1.5778 | 1.5186 |
| Feb 2025 on | runner with a tracked run before | 8,147 | 1.5870 | 1.6002 | 1.5842 | 1.5668 | 1.5588 | 1.5671 | 1.5592 | 1.4985 |
| Feb 2025 on | runner with none | 3,446 | 1.6013 | 1.5970 | 1.6155 | 1.5728 | 1.5829 | 1.5730 | 1.5839 | 1.5252 |

What it shows:

- **Where the card bets, the four blends' bets are worth the same.** The card bets from an edge of 1.3, which since
  February 2025 is about the best 100 candidates. There each blend's best 100 are worth +43.7% to +46.8% a bet by BSP,
  with standard errors of 8.5 to 8.6 points. The best 200 and 400 agree within two points. Isolynx and the refit
  change which dogs are picked (Test 69), not how good the picks are.
- **Isolynx shows only further down, where the edges are thin.**
  - At the best 800, with edges down to about 1.13: +15.0% and +14.9% a bet with Isolynx, against +13.4% and +12.4%
    without, with a standard error of 1.7 to 1.8.
  - At the best 1,600, with edges down to 1.07: +8.4% and +8.7%, against +7.2% and +6.8% (standard error 1.1).
  - Most of it is since February 2026: +6.1% and +6.7% against +3.7% and +3.8% at the best 800. In the year before,
    the best 800 are level at about +10.5%.
  - The same small lead shows at both kinds of track and for runners with and without a tracked run. At the best 400,
    Isolynx at 0.54 / 0.67 leads the card by 1.0 to 2.3 points, against standard errors of 2.3 to 2.8.
  - These are overlapping sets of bets, so the gaps are not independent. The script printed no paired error, so read
    them as a lean, not a finding.
- **The forecasting gain is concentrated, and partly paid back.**
  - When the winner had a tracked run before the race, ours with Isolynx gives it a much better chance: 0.0296 better
    from May 2023 to January 2025 and 0.0160 since.
  - When the winner had none, ours with Isolynx is worse: by 0.0349 and 0.0185. The blend follows at about half the
    size.
  - The net is Test 68's gain, because about 70% of the winners since February 2025 had a tracked run (8,147 of
    11,593).
  - By the race, the gain since February 2025 is 0.0084 at the tracked tracks and 0.0046 at the rest. Even with
    Isolynx, ours is still behind TAB's first book at the tracked tracks (1.5688 against 1.5635) and level at the rest
    (1.6040 against 1.6032).
- **The split by the winner's group cannot say whether the model is wrong about untracked runners.** A model that
  learns more about the tracked dogs moves chance toward the good ones and away from everyone else. That makes it look
  worse whenever an untracked dog wins, even if it is right on average. But if it has learned to mark a dog down just
  for having no tracking history, that is a fault, and a fixable one. The way to tell the two apart is calibration:
  winners against the chances given, for the runners with and without a tracked run.
- **One cell worth watching, not reading into.** Among runners with no tracked run, the best 400 by the Isolynx blend at
  0.54 / 0.67 won 96 races against BSP's 112.6 expected (z -2.0). The card's best 400 there won 102 against 106.7. This
  is one cell of many, so it may be chance.

What it means: at the card's line, nothing tested since Test 68 makes the card's bets better. Isolynx makes ours a
better forecaster, and the gain shows as a small lead in the thinner-edged bets below the card's line. Those are worth
+7% to +15% a bet by BSP. Whether to bet lower is the founder's threshold question (Tests 63 and 64). Ours still trails
TAB's first book at the very tracks Isolynx covers, so there is more to get from the tracking.

**Next:** calibration of ours with and without Isolynx. For each, winners against the chances given, for runners with
and without a tracked run before the race, by our-odds band. And log loss by race make-up: every runner tracked, some
tracked, none tracked. If ours with Isolynx marks dogs down just for having no tracking history, the fix (a correction
for that group, fitted on the early months and held) is walked forward next. The card does not change.

## Test 71: does ours with Isolynx mark a dog down for having no tracking history? (16 Nov 2026, gh topaz run 43900961431, `topaz_round53.py`)

Test 70 found that ours with Isolynx gives a winner with a tracked run before the race a much better chance than ours
without it, and a winner with none a worse one. That could mean the model has learned to mark a dog down just for
having no tracking history, which would be a fault. Calibration tells the two apart.

**The test, stated before the run.** Round 50's prices, on races with nothing scratched after the open and a BSP on
every runner from May 2023: 25,130 races and 180,489 runners, 21 minutes.

- **The races.** Every runner has a tracked run before the race in 27% of the races, some do in 67%, and none do in
  6%.
- **Calibration.** Winners against the chances given (A/E and z) for each forecast, in the mixed races, for the runners
  with and without a tracked run.
- **Two checks.** The same calibration for ours by its own odds, and log loss by race make-up.

In races where every runner is tracked, or none is, every forecast's chances sum to the winners by construction, so
those rows (all 1.000) are left out here. The run log has them.

Winners against the chances given, in the mixed races:

| period | race make-up | runners | model | runners | winners | expected | A/E | z |
|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | some tracked | a tracked run before | TAB's first book | 33,382 | 4,772 | 4,583.7 | 1.041 | +3.1 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | ours, no Isolynx | 33,382 | 4,772 | 4,587.1 | 1.040 | +3.2 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | ours, with Isolynx | 33,382 | 4,772 | 4,776.7 | 0.999 | -0.1 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | blend, no Isolynx (the card) | 33,382 | 4,772 | 4,585.3 | 1.041 | +3.2 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | blend, with Isolynx | 33,382 | 4,772 | 4,686.3 | 1.018 | +1.5 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | BSP | 33,382 | 4,772 | 4,709.4 | 1.013 | +1.1 |
| May 2023 to Jan 2025 | some tracked | none | TAB's first book | 32,133 | 4,240 | 4,428.3 | 0.957 | -3.2 |
| May 2023 to Jan 2025 | some tracked | none | ours, no Isolynx | 32,133 | 4,240 | 4,424.9 | 0.958 | -3.2 |
| May 2023 to Jan 2025 | some tracked | none | ours, with Isolynx | 32,133 | 4,240 | 4,235.3 | 1.001 | +0.1 |
| May 2023 to Jan 2025 | some tracked | none | blend, no Isolynx (the card) | 32,133 | 4,240 | 4,426.7 | 0.958 | -3.3 |
| May 2023 to Jan 2025 | some tracked | none | blend, with Isolynx | 32,133 | 4,240 | 4,325.7 | 0.980 | -1.5 |
| May 2023 to Jan 2025 | some tracked | none | BSP | 32,133 | 4,240 | 4,302.6 | 0.985 | -1.1 |
| Feb 2025 on | some tracked | a tracked run before | TAB's first book | 33,642 | 4,663 | 4,578.4 | 1.018 | +1.4 |
| Feb 2025 on | some tracked | a tracked run before | ours, no Isolynx | 33,642 | 4,663 | 4,540.9 | 1.027 | +2.1 |
| Feb 2025 on | some tracked | a tracked run before | ours, with Isolynx | 33,642 | 4,663 | 4,612.3 | 1.011 | +0.9 |
| Feb 2025 on | some tracked | a tracked run before | blend, no Isolynx (the card) | 33,642 | 4,663 | 4,554.2 | 1.024 | +1.9 |
| Feb 2025 on | some tracked | a tracked run before | blend, with Isolynx | 33,642 | 4,663 | 4,592.8 | 1.015 | +1.2 |
| Feb 2025 on | some tracked | a tracked run before | BSP | 33,642 | 4,663 | 4,627.7 | 1.008 | +0.6 |
| Feb 2025 on | some tracked | none | TAB's first book | 22,558 | 3,099 | 3,183.4 | 0.973 | -1.7 |
| Feb 2025 on | some tracked | none | ours, no Isolynx | 22,558 | 3,099 | 3,221.1 | 0.962 | -2.5 |
| Feb 2025 on | some tracked | none | ours, with Isolynx | 22,558 | 3,099 | 3,149.7 | 0.984 | -1.0 |
| Feb 2025 on | some tracked | none | blend, no Isolynx (the card) | 22,558 | 3,099 | 3,207.8 | 0.966 | -2.2 |
| Feb 2025 on | some tracked | none | blend, with Isolynx | 22,558 | 3,099 | 3,169.2 | 0.978 | -1.5 |
| Feb 2025 on | some tracked | none | BSP | 22,558 | 3,099 | 3,134.3 | 0.989 | -0.7 |

Ours by its own odds, in the mixed races (the run log has BSP's rows):

| period | runners | model | its odds | runners | winners | expected | A/E | z |
|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | a tracked run before | ours, no Isolynx | under 3 | 2,898 | 1,307 | 1,294.9 | 1.009 | +0.5 |
| May 2023 to Jan 2025 | a tracked run before | ours, no Isolynx | 3 to 6 | 7,188 | 1,754 | 1,678.1 | 1.045 | +2.1 |
| May 2023 to Jan 2025 | a tracked run before | ours, no Isolynx | 6 to 12 | 8,372 | 1,104 | 1,008.2 | 1.095 | +3.2 |
| May 2023 to Jan 2025 | a tracked run before | ours, no Isolynx | 12 and over | 14,924 | 607 | 606.0 | 1.002 | +0.0 |
| May 2023 to Jan 2025 | a tracked run before | ours, with Isolynx | under 3 | 3,211 | 1,420 | 1,445.1 | 0.983 | -0.9 |
| May 2023 to Jan 2025 | a tracked run before | ours, with Isolynx | 3 to 6 | 7,382 | 1,718 | 1,733.3 | 0.991 | -0.4 |
| May 2023 to Jan 2025 | a tracked run before | ours, with Isolynx | 6 to 12 | 8,414 | 1,089 | 1,015.4 | 1.072 | +2.5 |
| May 2023 to Jan 2025 | a tracked run before | ours, with Isolynx | 12 and over | 14,375 | 545 | 582.8 | 0.935 | -1.6 |
| May 2023 to Jan 2025 | none | ours, no Isolynx | under 3 | 2,728 | 1,164 | 1,222.1 | 0.952 | -2.3 |
| May 2023 to Jan 2025 | none | ours, no Isolynx | 3 to 6 | 6,868 | 1,564 | 1,596.3 | 0.980 | -0.9 |
| May 2023 to Jan 2025 | none | ours, no Isolynx | 6 to 12 | 8,548 | 991 | 1,028.9 | 0.963 | -1.3 |
| May 2023 to Jan 2025 | none | ours, no Isolynx | 12 and over | 13,989 | 521 | 577.5 | 0.902 | -2.4 |
| May 2023 to Jan 2025 | none | ours, with Isolynx | under 3 | 2,440 | 1,064 | 1,089.0 | 0.977 | -1.0 |
| May 2023 to Jan 2025 | none | ours, with Isolynx | 3 to 6 | 6,579 | 1,543 | 1,528.8 | 1.009 | +0.4 |
| May 2023 to Jan 2025 | none | ours, with Isolynx | 6 to 12 | 8,523 | 1,061 | 1,022.7 | 1.037 | +1.3 |
| May 2023 to Jan 2025 | none | ours, with Isolynx | 12 and over | 14,591 | 572 | 594.8 | 0.962 | -1.0 |
| Feb 2025 on | a tracked run before | ours, no Isolynx | under 3 | 2,740 | 1,239 | 1,218.4 | 1.017 | +0.8 |
| Feb 2025 on | a tracked run before | ours, no Isolynx | 3 to 6 | 7,144 | 1,733 | 1,666.4 | 1.040 | +1.9 |
| Feb 2025 on | a tracked run before | ours, no Isolynx | 6 to 12 | 8,620 | 1,049 | 1,039.6 | 1.009 | +0.3 |
| Feb 2025 on | a tracked run before | ours, no Isolynx | 12 and over | 15,138 | 642 | 616.5 | 1.041 | +1.1 |
| Feb 2025 on | a tracked run before | ours, with Isolynx | under 3 | 2,948 | 1,318 | 1,319.3 | 0.999 | -0.0 |
| Feb 2025 on | a tracked run before | ours, with Isolynx | 3 to 6 | 7,077 | 1,686 | 1,651.8 | 1.021 | +1.0 |
| Feb 2025 on | a tracked run before | ours, with Isolynx | 6 to 12 | 8,611 | 1,048 | 1,037.3 | 1.010 | +0.4 |
| Feb 2025 on | a tracked run before | ours, with Isolynx | 12 and over | 15,006 | 611 | 603.9 | 1.012 | +0.3 |
| Feb 2025 on | none | ours, no Isolynx | under 3 | 2,036 | 838 | 898.8 | 0.932 | -2.8 |
| Feb 2025 on | none | ours, no Isolynx | 3 to 6 | 5,108 | 1,165 | 1,197.8 | 0.973 | -1.1 |
| Feb 2025 on | none | ours, no Isolynx | 6 to 12 | 6,075 | 725 | 732.5 | 0.990 | -0.3 |
| Feb 2025 on | none | ours, no Isolynx | 12 and over | 9,339 | 371 | 392.0 | 0.946 | -1.1 |
| Feb 2025 on | none | ours, with Isolynx | under 3 | 1,943 | 819 | 853.7 | 0.959 | -1.6 |
| Feb 2025 on | none | ours, with Isolynx | 3 to 6 | 4,984 | 1,161 | 1,165.7 | 0.996 | -0.2 |
| Feb 2025 on | none | ours, with Isolynx | 6 to 12 | 6,029 | 730 | 727.5 | 1.003 | +0.1 |
| Feb 2025 on | none | ours, with Isolynx | 12 and over | 9,602 | 389 | 402.8 | 0.966 | -0.7 |

Log loss on the winners, by race make-up (lower is better):

| period | race make-up | races | TAB's first book | ours, no Isolynx | ours, with Isolynx | blend, no Isolynx (the card) | blend, with Isolynx | BSP |
|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | every runner tracked | 3,321 | 1.5625 | 1.5628 | 1.5554 | 1.5350 | 1.5312 | 1.4859 |
| May 2023 to Jan 2025 | some tracked | 9,012 | 1.6242 | 1.6073 | 1.6045 | 1.5866 | 1.5849 | 1.5116 |
| May 2023 to Jan 2025 | none tracked | 1,204 | 1.6385 | 1.6238 | 1.6240 | 1.6007 | 1.6011 | 1.5179 |
| Feb 2025 on | every runner tracked | 3,484 | 1.5540 | 1.5669 | 1.5582 | 1.5326 | 1.5285 | 1.4679 |
| Feb 2025 on | some tracked | 7,762 | 1.6086 | 1.6145 | 1.6099 | 1.5855 | 1.5835 | 1.5261 |
| Feb 2025 on | none tracked | 347 | 1.5787 | 1.5824 | 1.5815 | 1.5502 | 1.5498 | 1.4542 |

What it shows:

- **The fault is the other way round, and it is in TAB's book.** In the mixed races TAB's first price under-rates the
  dogs with a tracked run and over-rates the dogs without one.
  - May 2023 to January 2025: A/E 1.041 (z +3.1) for the tracked dogs and 0.957 (z -3.2) for the rest.
  - Since February 2025: 1.018 and 0.973, the same direction but smaller.
  - Ours without Isolynx has the same fault (1.040 and 0.958, then 1.027 and 0.962), and so does the card's blend
    (1.041 and 0.958, then 1.024 and 0.966).
  - Even BSP leans the same way, slightly: 1.013 and 0.985, then 1.008 and 0.989.
  - In a mixed race, a dog that has run at The Meadows, Sandown, Healesville, Traralgon or Cranbourne wins more often
    than the market's opening price says, and the dogs that have not win less.
- **Ours with Isolynx is the forecast without the fault.** It is at 0.999 and 1.001 before 2025, and 1.011 and 0.984
  since. That is closer to 1 than BSP before 2025, and about as close as BSP since. By its own odds it is within a few
  points of 1 in every band since February 2025. The one exception is the tracked dogs at 6 to 12 before 2025, at
  1.072 (z +2.5).
  - Test 70's split by the winner's group was this fault being corrected. Ours without Isolynx gave the untracked dogs
    too much, which happened to help its log loss on the races an untracked dog won.
- **The blend with Isolynx only half-corrects.** It is at 1.018 and 0.980, then 1.015 and 0.978. TAB carries 0.67 of
  the blend, so the blend keeps about half of TAB's lean before 2025 and most of it since.
- **The cleanest measure of what the tracking knows is the races where every runner is tracked**, because there
  nothing shifts between groups.
  - Ours is better there by 0.0074 before 2025 and 0.0087 since, and the blend by 0.0038 and 0.0041.
  - In the mixed races ours is better by 0.0028 and 0.0046. Where no runner is tracked there is no change (0.0002 worse,
    then 0.0009 better), as there should be.
  - Ours with Isolynx is still behind TAB's first book where every runner is tracked: 1.5582 against 1.5540 since
    February 2025.

What it means: the worry is ruled out. Isolynx is not marking untracked dogs down. It removes a lean that TAB's opening
price, the old ours and the card's blend all share. The blend keeps part of that lean because it gives TAB the larger
weight. That part can be fixed directly: add a term to the blend that shifts chance toward the tracked dogs in a mixed
race (it changes nothing in a race where every runner is tracked, or none is), fitted on Test 51's window and held.

**Next:** the blend with that term, for ours with and without Isolynx. It is judged by log loss, by calibration by
group, by the card's rule at 1.3x, by BSP's verdict, and at the same numbers of bets as Test 70. Because BSP leans the
same way slightly, BSP's verdict may under-credit the tracked dogs a little, so the realised results sit beside it. The
card does not change.

## Test 72: the blend with a term for the tracked dogs (16 Nov 2026, gh topaz run 43906295854, `topaz_round54.py`)

Test 71 found that in a mixed race TAB's first price under-rates the dogs with a tracked run, and the card's blend
shares the lean. This round adds a third input to the blend: 1 for a runner with a tracked run before the race, 0
without.

**The test, stated before the run.** The term only moves chance between the tracked and untracked dogs within a mixed
race; it changes nothing where every runner is tracked, or none is.

- **The fit.** The term is fitted with the other two weights on Test 51's window (December 2023 to June 2024) and held,
  for ours without and with Isolynx.
- **The prices.** Round 50's, on 32,548 races at TAB's first price, in 17 minutes.
- **The judges.** The same as Tests 69 to 71.

The weights:

| ours | blend | ours | TAB | the term | a tracked dog's chance in a mixed race, times |
|---|---|---|---|---|---|
| no Isolynx | refitted | 0.55 | 0.65 | | |
| no Isolynx | refitted with the term | 0.55 | 0.65 | +0.080 | 1.084 |
| with Isolynx | refitted | 0.57 | 0.62 | | |
| with Isolynx | refitted with the term | 0.57 | 0.62 | +0.003 | 1.003 |

Log loss on the winners, races with nothing scratched after the open and a BSP on every runner (lower is better):

| period | races | TAB's first book | no Isolynx, 0.54 / 0.67 (the card) | with Isolynx, 0.54 / 0.67 | no Isolynx, refitted | with Isolynx, refitted | no Isolynx, refitted with the term | with Isolynx, refitted with the term | BSP |
|---|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | 13,537 | 1.6104 | 1.5752 | 1.5731 | 1.5752 | 1.5731 | 1.5744 | 1.5731 | 1.5059 |
| Feb 2025 to Jan 2026 | 6,083 | 1.5901 | 1.5666 | 1.5636 | 1.5669 | 1.5641 | 1.5662 | 1.5641 | 1.5108 |
| Feb 2026 on | 5,510 | 1.5926 | 1.5708 | 1.5686 | 1.5710 | 1.5692 | 1.5709 | 1.5692 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5913 | 1.5686 | 1.5659 | 1.5688 | 1.5665 | 1.5684 | 1.5665 | 1.5065 |

Winners against the chances given, in the mixed races (the run log has every blend):

| period | race make-up | runners | model | runners | winners | expected | A/E | z |
|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | some tracked | a tracked run before | no Isolynx, 0.54 / 0.67 (the card) | 33,382 | 4,772 | 4,585.3 | 1.041 | +3.2 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | no Isolynx, refitted | 33,382 | 4,772 | 4,585.3 | 1.041 | +3.2 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | with Isolynx, refitted | 33,382 | 4,772 | 4,692.2 | 1.017 | +1.4 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | no Isolynx, refitted with the term | 33,382 | 4,772 | 4,700.8 | 1.015 | +1.2 |
| May 2023 to Jan 2025 | some tracked | a tracked run before | with Isolynx, refitted with the term | 33,382 | 4,772 | 4,695.9 | 1.016 | +1.3 |
| May 2023 to Jan 2025 | some tracked | none | no Isolynx, 0.54 / 0.67 (the card) | 32,133 | 4,240 | 4,426.7 | 0.958 | -3.3 |
| May 2023 to Jan 2025 | some tracked | none | no Isolynx, refitted | 32,133 | 4,240 | 4,426.7 | 0.958 | -3.3 |
| May 2023 to Jan 2025 | some tracked | none | with Isolynx, refitted | 32,133 | 4,240 | 4,319.8 | 0.982 | -1.4 |
| May 2023 to Jan 2025 | some tracked | none | no Isolynx, refitted with the term | 32,133 | 4,240 | 4,311.2 | 0.983 | -1.3 |
| May 2023 to Jan 2025 | some tracked | none | with Isolynx, refitted with the term | 32,133 | 4,240 | 4,316.1 | 0.982 | -1.3 |
| Feb 2025 on | some tracked | a tracked run before | no Isolynx, 0.54 / 0.67 (the card) | 33,642 | 4,663 | 4,554.2 | 1.024 | +1.9 |
| Feb 2025 on | some tracked | a tracked run before | no Isolynx, refitted | 33,642 | 4,663 | 4,554.1 | 1.024 | +1.9 |
| Feb 2025 on | some tracked | a tracked run before | with Isolynx, refitted | 33,642 | 4,663 | 4,594.0 | 1.015 | +1.2 |
| Feb 2025 on | some tracked | a tracked run before | no Isolynx, refitted with the term | 33,642 | 4,663 | 4,653.7 | 1.002 | +0.2 |
| Feb 2025 on | some tracked | a tracked run before | with Isolynx, refitted with the term | 33,642 | 4,663 | 4,597.3 | 1.014 | +1.1 |
| Feb 2025 on | some tracked | none | no Isolynx, 0.54 / 0.67 (the card) | 22,558 | 3,099 | 3,207.8 | 0.966 | -2.2 |
| Feb 2025 on | some tracked | none | no Isolynx, refitted | 22,558 | 3,099 | 3,207.9 | 0.966 | -2.2 |
| Feb 2025 on | some tracked | none | with Isolynx, refitted | 22,558 | 3,099 | 3,168.0 | 0.978 | -1.4 |
| Feb 2025 on | some tracked | none | no Isolynx, refitted with the term | 22,558 | 3,099 | 3,108.3 | 0.997 | -0.2 |
| Feb 2025 on | some tracked | none | with Isolynx, refitted with the term | 22,558 | 3,099 | 3,164.7 | 0.979 | -1.4 |

The card's rule at 1.3x since February 2025, at TAB's first price after TAB's deduction:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | no Isolynx, 0.54 / 0.67 (the card) | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 67.7% | +0.255 |
| Feb 2025 on | no Isolynx, refitted | 116 | 32 | 1.455 | +2.4 | +24.2% | +55.4% | +81 | 16 of 22 | 66.7% | +0.217 |
| Feb 2025 on | with Isolynx, refitted | 148 | 39 | 1.424 | +2.5 | +24.6% | +63.5% | +119 | 14 of 22 | 63.6% | +0.181 |
| Feb 2025 on | no Isolynx, refitted with the term | 123 | 30 | 1.315 | +1.7 | +9.8% | +45.4% | +70 | 13 of 22 | 63.6% | +0.168 |
| Feb 2025 on | with Isolynx, refitted with the term | 149 | 39 | 1.418 | +2.5 | +23.8% | +63.2% | +119 | 14 of 22 | 63.9% | +0.185 |

The same rule on the card's own Kelly stakes, by BSP, since February 2025:

| period | model | bets with a BSP | Kelly units staked | realised Kelly units | BSP's return, Kelly units | BSP's return per unit staked |
|---|---|---|---|---|---|---|
| Feb 2025 on | no Isolynx, 0.54 / 0.67 (the card) | 96 | 124 | +68.9 | +71.2 | +57.5% |
| Feb 2025 on | no Isolynx, refitted | 114 | 141 | +66.8 | +77.6 | +55.1% |
| Feb 2025 on | with Isolynx, refitted | 143 | 179 | +96.5 | +83.6 | +46.8% |
| Feb 2025 on | no Isolynx, refitted with the term | 121 | 148 | +54.2 | +76.6 | +51.8% |
| Feb 2025 on | with Isolynx, refitted with the term | 144 | 179 | +96.0 | +83.7 | +46.8% |

The best N candidates by edge since February 2025, BSP's return per bet, flat (the run log has the halves):

| best | the card | no Isolynx, refitted | no Isolynx, with the term | with Isolynx, refitted | with Isolynx, with the term | standard error |
|---|---|---|---|---|---|---|
| 50 | +61.5% | +59.8% | +63.0% | +71.2% | +71.2% | 14.8% to 15.2% |
| 100 | +46.8% | +43.7% | +45.0% | +46.4% | +46.4% | 8.5% to 8.8% |
| 200 | +29.5% | +30.8% | +25.9% | +30.5% | +30.6% | 5.0% to 5.3% |
| 400 | +21.4% | +20.4% | +20.5% | +20.1% | +20.2% | 3.0% |
| 800 | +13.4% | +12.4% | +14.4% | +14.9% | +14.7% | 1.8% |
| 1,600 | +7.2% | +6.8% | +7.3% | +8.7% | +8.9% | 1.1% |

What it shows:

- **For ours with Isolynx, the fit wants no term**: +0.003, a tracked dog's chance times 1.003. Its blend's lean was
  small on the fit window (1.018 and 0.980 across the whole of May 2023 to January 2025), and the term does not change
  any number in the tables beyond rounding.
- **For ours without Isolynx, the term does what it was built to do.** It is fitted at +0.080, a tracked dog's chance
  in a mixed race times 1.084.
  - It takes the blend's calibration since February 2025 from 1.024 and 0.966 to 1.002 and 0.997, which is closer to 1
    than BSP's 1.008 and 0.989.
  - Log loss improves by 0.0004 since February 2025 against the same blend without the term (1.5684 against 1.5688),
    and by 0.0002 against the card. That is still 0.0019 to 0.0025 behind the blends with Isolynx.
  - The term needs only whether a dog has a tracked run, which is close to whether it has raced at a tracked track
    since October 2022. That can be read from the race history, without a nightly Isolynx pull.
- **It does not make the card's bets better.**
  - At the card's 1.3x since February 2025 it makes 123 bets, against the card's 98, with an A/E of 1.315 and +70 Kelly
    units, against 1.670 and +83.
  - By BSP it is worth +36.3% a bet flat and 76.6 units on the card's stakes, against +46.1% and 71.2.
  - At the same number of bets it is level with the blend without the term, within a standard error, at every count:
    +45.0% against +43.7% at the best 100, +25.9% against +30.8% at the best 200, +14.4% against +12.4% at the best
    800.
  - A shift of a few per cent in the chance of whole groups moves few dogs across an edge of 1.3.

What it means: the lean is real and the term removes it, but the card's bets do not live there. Tests 68 to 72 close
the Isolynx question:

- **Isolynx makes ours a better forecaster.** It is closer to BSP in every period, level with TAB's first book, and
  calibrated across tracked and untracked dogs.
- **No version of it changes the value of the bets at the card's line.** Its lead is a small one in the thinner-edged
  bets below the card's line.
- **The card stays as it is.** Putting Isolynx on the nightly card would make the card's prices better without making
  its bets better. That is the founder's call, and it needs a nightly Isolynx pull.

**Next:** Test 71's method, turned on TAB's opening price itself. The tracked-dog lean was found by checking TAB's
calibration across a group. The same check across other groups is a direct search for where TAB's opening price is
wrong, which is where an edge at the open has to come from.
- **The groups.** Tips, box, first starters, class steps, days since the last run, and the trainer.
- **The rule, stated before the run.** A lean counts only if both halves (May 2023 to January 2025, and since
  February 2025) agree with |z| of 2 or more.

## Test 73: where is TAB's opening price wrong? A calibration scan by group (16 Nov 2026, gh topaz run 43911699143, `topaz_round55.py`)

Test 71 found a lean in TAB's first price by checking its calibration across one group. An edge at TAB's open has to
come from where its price is wrong, so this scans other groups the same way.

**The test, stated before the run.** Round 50's prices, on races with nothing scratched after the open and a BSP on
every runner from May 2023: 25,130 races and 180,489 runners, 26 minutes.

- **What it measures.** For each group value: winners against TAB's first-book chances (A/E and z) in each half, and,
  since February 2025, the same for ours with Isolynx, the card's blend, the blend with Isolynx and BSP.
- **The rule.** A lean counts only if TAB's first book has |z| of 2 or more in both halves, with the same sign.

The scan also took the field, distance and grade. Those are race-level: every runner in a race has the same value and
the chances sum to the one winner, so they are 1.000 by construction. They should not have been in it, and are left
out here (the run log has them). "Days since, unknown" is the same 4,465 runners as "first start" and is left out too.

Winners against the chances given, A/E (z):

| group | value | runners | winners | TAB's first book, May 2023 to Jan 2025 | TAB's first book, Feb 2025 on | ours, with Isolynx, Feb 2025 on | the card's blend, Feb 2025 on | blend with Isolynx, Feb 2025 on | BSP, Feb 2025 on | lean in both halves |
|---|---|---|---|---|---|---|---|---|---|---|
| GRV's tip | first tip | 25,089 | 8,297 | 1.145 (+11.3) | 1.175 (+12.2) | 0.957 (-3.5) | 0.962 (-3.1) | 0.961 (-3.2) | 0.963 (-3.1) | wins more than TAB says |
| GRV's tip | second to fourth tip | 74,956 | 11,721 | 1.006 (+0.5) | 1.001 (+0.1) | 1.016 (+1.3) | 1.015 (+1.2) | 1.016 (+1.3) | 1.020 (+1.7) |  |
| GRV's tip | not tipped | 80,444 | 5,112 | 0.814 (-11.3) | 0.811 (-11.1) | 1.037 (+1.9) | 1.030 (+1.5) | 1.030 (+1.6) | 1.016 (+0.8) | wins less than TAB says |
| GRV's best bet | best bet | 6,987 | 3,098 | 1.227 (+11.0) | 1.239 (+10.4) | 0.977 (-1.3) | 0.975 (-1.3) | 0.974 (-1.4) | 0.975 (-1.4) | wins more than TAB says |
| GRV's best bet | not | 173,502 | 22,032 | 0.974 (-3.2) | 0.974 (-3.0) | 1.003 (+0.4) | 1.004 (+0.4) | 1.004 (+0.4) | 1.004 (+0.4) | wins less than TAB says |
| box | 1 | 24,585 | 4,373 | 0.999 (-0.1) | 0.976 (-1.3) | 1.017 (+0.9) | 0.959 (-2.3) | 0.960 (-2.3) | 1.020 (+1.1) |  |
| box | 2 | 24,448 | 3,810 | 1.084 (+4.2) | 0.972 (-1.3) | 0.981 (-0.9) | 0.962 (-1.9) | 0.964 (-1.8) | 0.983 (-0.8) |  |
| box | 3 | 21,025 | 2,616 | 0.954 (-2.0) | 0.988 (-0.4) | 1.003 (+0.1) | 1.007 (+0.3) | 1.007 (+0.3) | 1.002 (+0.1) |  |
| box | 4 | 24,299 | 3,197 | 0.992 (-0.4) | 1.036 (+1.6) | 1.006 (+0.3) | 1.038 (+1.7) | 1.038 (+1.7) | 1.012 (+0.5) |  |
| box | 5 | 16,432 | 2,043 | 0.986 (-0.5) | 1.074 (+2.4) | 1.057 (+1.9) | 1.090 (+3.0) | 1.089 (+3.0) | 1.065 (+2.2) |  |
| box | 6 | 21,429 | 2,550 | 0.986 (-0.6) | 0.959 (-1.6) | 0.928 (-2.9) | 0.963 (-1.5) | 0.961 (-1.5) | 0.939 (-2.4) |  |
| box | 7 | 23,901 | 3,018 | 0.989 (-0.5) | 1.013 (+0.6) | 1.024 (+1.0) | 1.037 (+1.6) | 1.038 (+1.6) | 1.007 (+0.3) |  |
| box | 8 | 24,370 | 3,523 | 0.988 (-0.6) | 1.017 (+0.8) | 0.993 (-0.3) | 1.004 (+0.2) | 1.003 (+0.1) | 0.985 (-0.7) |  |
| starts before the race | first start | 4,465 | 631 | 0.871 (-3.0) | 0.976 (-0.4) | 0.948 (-1.0) | 0.969 (-0.6) | 0.970 (-0.6) | 0.936 (-1.3) |  |
| starts before the race | 1 to 3 | 12,151 | 2,122 | 1.049 (+2.0) | 1.044 (+1.5) | 0.998 (-0.1) | 0.994 (-0.2) | 0.997 (-0.1) | 0.984 (-0.6) |  |
| starts before the race | 4 to 10 | 25,903 | 4,771 | 1.083 (+4.8) | 1.079 (+4.0) | 1.024 (+1.3) | 1.019 (+1.0) | 1.019 (+1.0) | 1.021 (+1.1) | wins more than TAB says |
| starts before the race | 11 or more | 137,970 | 17,606 | 0.977 (-2.5) | 0.979 (-2.2) | 0.996 (-0.4) | 0.997 (-0.3) | 0.997 (-0.3) | 0.999 (-0.1) | wins less than TAB says |
| days since the last run | under 8 | 110,533 | 15,436 | 1.014 (+1.4) | 1.003 (+0.3) | 1.006 (+0.6) | 1.004 (+0.4) | 1.004 (+0.4) | 1.005 (+0.5) |  |
| days since the last run | 8 to 14 | 40,435 | 5,680 | 1.002 (+0.1) | 1.008 (+0.5) | 1.001 (+0.0) | 1.002 (+0.1) | 1.003 (+0.2) | 1.002 (+0.1) |  |
| days since the last run | 15 to 28 | 13,985 | 1,870 | 0.941 (-2.2) | 0.978 (-0.7) | 0.987 (-0.5) | 0.985 (-0.5) | 0.983 (-0.6) | 0.991 (-0.3) |  |
| days since the last run | 29 to 60 | 6,698 | 927 | 1.011 (+0.3) | 0.963 (-0.8) | 0.984 (-0.4) | 0.982 (-0.4) | 0.979 (-0.5) | 0.995 (-0.1) |  |
| days since the last run | 61 or more | 4,373 | 586 | 0.998 (-0.0) | 0.980 (-0.4) | 0.952 (-0.9) | 0.984 (-0.3) | 0.977 (-0.4) | 0.930 (-1.4) |  |
| class step | dropping in class | 25,853 | 3,925 | 1.032 (+1.6) | 1.023 (+1.1) | 1.000 (-0.0) | 1.001 (+0.1) | 1.000 (+0.0) | 0.997 (-0.1) |  |
| class step | same class | 100,815 | 13,347 | 0.999 (-0.1) | 0.972 (-2.6) | 0.985 (-1.4) | 0.982 (-1.7) | 0.982 (-1.7) | 0.987 (-1.3) |  |
| class step | rising in class | 35,803 | 4,989 | 0.983 (-1.0) | 1.041 (+2.2) | 1.035 (+1.9) | 1.042 (+2.3) | 1.042 (+2.3) | 1.035 (+2.0) |  |
| class step | unknown | 18,018 | 2,869 | 0.994 (-0.3) | 1.048 (+1.9) | 1.018 (+0.7) | 1.022 (+0.9) | 1.022 (+0.9) | 1.011 (+0.4) |  |
| the trainer's runs | under 50 | 3,914 | 477 | 0.940 (-1.2) | 0.930 (-1.1) | 0.907 (-1.5) | 0.927 (-1.2) | 0.926 (-1.2) | 0.894 (-1.8) |  |
| the trainer's runs | 50 to 299 | 21,227 | 2,709 | 0.949 (-2.4) | 1.010 (+0.4) | 1.024 (+0.9) | 1.027 (+1.0) | 1.024 (+0.9) | 1.016 (+0.6) |  |
| the trainer's runs | 300 to 999 | 55,585 | 7,263 | 0.980 (-1.5) | 0.979 (-1.3) | 0.990 (-0.6) | 0.993 (-0.4) | 0.992 (-0.5) | 0.990 (-0.6) |  |
| the trainer's runs | 1,000 or more | 99,763 | 14,681 | 1.027 (+2.6) | 1.009 (+0.9) | 1.003 (+0.3) | 1.001 (+0.1) | 1.002 (+0.2) | 1.005 (+0.5) |  |
| age | under 2 years | 25,909 | 4,912 | 1.072 (+4.2) | 1.080 (+4.2) | 1.031 (+1.7) | 1.020 (+1.1) | 1.021 (+1.2) | 1.021 (+1.2) | wins more than TAB says |
| age | 2 to 3 | 87,793 | 13,260 | 1.023 (+2.2) | 1.003 (+0.2) | 0.999 (-0.1) | 0.990 (-0.9) | 0.990 (-0.9) | 0.996 (-0.4) |  |
| age | 3 to 4 | 49,885 | 5,498 | 0.929 (-4.3) | 0.937 (-3.8) | 0.968 (-1.9) | 0.978 (-1.4) | 0.977 (-1.4) | 0.973 (-1.7) | wins less than TAB says |
| age | 4 and over | 16,902 | 1,460 | 0.815 (-5.6) | 1.009 (+0.3) | 1.041 (+1.3) | 1.107 (+3.3) | 1.103 (+3.2) | 1.074 (+2.3) |  |
| TAB's order | favourite | 25,130 | 9,797 | 1.151 (+12.7) | 1.166 (+13.1) | 1.115 (+9.6) | 1.013 (+1.1) | 1.008 (+0.8) | 1.003 (+0.3) | wins more than TAB says |
| TAB's order | second | 25,130 | 5,411 | 1.024 (+1.5) | 0.998 (-0.1) | 0.999 (-0.1) | 0.972 (-1.6) | 0.972 (-1.6) | 0.957 (-2.6) |  |
| TAB's order | third | 25,130 | 3,686 | 0.973 (-1.3) | 0.942 (-2.7) | 0.955 (-2.1) | 0.987 (-0.6) | 0.988 (-0.5) | 0.990 (-0.5) |  |
| TAB's order | fourth and longer | 105,099 | 6,236 | 0.829 (-11.4) | 0.839 (-9.8) | 0.879 (-7.3) | 1.013 (+0.7) | 1.019 (+1.1) | 1.042 (+2.3) | wins less than TAB says |

What it shows:

- **Ten leans meet the rule, and they are mostly one lean.**
  - TAB's first book, normalised to chances, has a strong favourite-longshot bias. Its favourites win 1.151 and 1.166
    times what it says (z +12.7, +13.1). Its fourth and longer win 0.829 and 0.839 times (z -11.4, -9.8). This is the
    standard pattern in a book whose overround is spread evenly over the field.
  - The other leans are groups that line up with TAB's order. GRV's first tip (1.145, 1.175) and best bet (1.227,
    1.239) are mostly favourites. The untipped dogs (0.814, 0.811) are mostly long. The dogs with 4 to 10 starts and
    those under two years win more, and the dogs with 11 or more starts and those 3 to 4 years old win less.
  - None of this was checked against TAB's order inside the group, so how much of each lean is TAB's order and how much
    is the group itself is not yet known.
- **The card's blend already corrects the favourite-longshot bias.** Since February 2025 its favourites are at 1.013 and
  its fourth and longer at 1.013. That is the first thing ours adds to TAB's price. It is not where the card's bets come
  from: the card bets where ours rates a dog well above TAB, and a bias spread evenly over the order does not make 30%
  edges.
- **After that correction, a few single-half leans remain since February 2025.** They are in the card's blend, and in
  BSP too:
  - GRV's first tip wins less than the blend says: 0.962 (z -3.1). BSP is at 0.963 (z -3.1) and ours alone at 0.957.
  - Box 5 wins more: 1.090 (z +3.0), with BSP at 1.065 (z +2.2). Box 1 wins less: 0.959 (z -2.3), with BSP at 1.020.
  - Dogs rising in class win more: 1.042 (z +2.3), with BSP at 1.035 (z +2.0).
  - Dogs 4 and over win more: 1.107 (z +3.3), with BSP at 1.074 (z +2.3).
  - These were looked at in one half only, among about 40 values. About 2 of 40 would pass |z| of 2 by chance.
  - Where BSP leans the same way, BSP's verdict cannot see an edge in them.

What it means: the scan as stated was the wrong test. TAB's first book has to be judged after its favourite-longshot
bias, because the blend already removes that bias and most of the leans come from it. The question worth answering is
what the card's blend gets wrong, in both halves.

**Next:** the same scan on the card's blend, the blend with Isolynx, ours with Isolynx, BSP, and TAB's first book after
its favourite-longshot bias. That last is TAB's chances alone, refitted with one power on Test 51's window. The scan
covers runner-level groups only, adds the weight change and early-speed order within the race, and uses the two-halves
rule on each forecast. A group the card's blend gets wrong in both halves, and BSP does not, is a lean the card can use.

## Test 74: what does the card's blend get wrong? The calibration scan, both halves (16 Nov 2026, gh topaz run 43917692305, `topaz_round56.py`)

Test 73 judged TAB's first book before its favourite-longshot bias was removed, and most of what it found was that
bias. This round judges five forecasts against the bias-free versions of each other.

**The test, stated before the run.** Round 50's prices, on 25,130 races and 180,489 runners with nothing scratched
after the open and a BSP on every runner, from May 2023, in 26 minutes.

- **The five forecasts.**
  - TAB's first book after its favourite-longshot bias: its chances to the power 1.226, renormalised, fitted on
    December 2023 to June 2024 and held.
  - The card's blend, and the blend with Isolynx, both at 0.54 / 0.67.
  - Ours with Isolynx.
  - BSP.
- **The groups.** Runner-level only. The weight change and the early-speed order within the race are new here.
- **The rule.** A lean counts only with |z| of 2 or more in both halves (May 2023 to January 2025, and since February
  2025) and the same sign.

"Days since, unknown" is the same runners as "first start" and is left out (the run log has it).

Winners against the chances given, A/E (z), May 2023 to January 2025 / since February 2025:

| group | value | runners | winners | TAB after its favourite bias | the card's blend | blend with Isolynx | ours with Isolynx | BSP | leans in both halves |
|---|---|---|---|---|---|---|---|---|---|
| GRV's tip | first tip | 25,089 | 8,297 | 1.031 (+2.7) / 1.066 (+5.0) | 0.943 (-5.2) / 0.962 (-3.1) | 0.944 (-5.1) / 0.961 (-3.2) | 0.963 (-3.3) / 0.957 (-3.5) | 0.965 (-3.2) / 0.963 (-3.1) | TAB after its favourite bias, the card's blend, blend with Isolynx, ours with Isolynx, BSP |
| GRV's tip | second to fourth tip | 74,956 | 11,721 | 1.013 (+1.2) / 1.005 (+0.4) | 1.023 (+2.1) / 1.015 (+1.2) | 1.024 (+2.1) / 1.016 (+1.3) | 1.020 (+1.8) / 1.016 (+1.3) | 1.024 (+2.2) / 1.020 (+1.7) |  |
| GRV's tip | not tipped | 80,444 | 5,112 | 0.924 (-4.4) / 0.904 (-5.4) | 1.050 (+2.7) / 1.030 (+1.5) | 1.048 (+2.6) / 1.030 (+1.6) | 1.019 (+1.0) / 1.037 (+1.9) | 1.005 (+0.3) / 1.016 (+0.8) | TAB after its favourite bias |
| GRV's best bet | best bet | 6,987 | 3,098 | 1.079 (+4.3) / 1.096 (+4.7) | 0.973 (-1.6) / 0.975 (-1.3) | 0.974 (-1.6) / 0.974 (-1.4) | 1.000 (-0.0) / 0.977 (-1.3) | 1.001 (+0.1) / 0.975 (-1.4) | TAB after its favourite bias |
| GRV's best bet | not | 173,502 | 22,032 | 0.990 (-1.3) / 0.988 (-1.4) | 1.004 (+0.5) / 1.004 (+0.4) | 1.004 (+0.5) / 1.004 (+0.4) | 1.000 (+0.0) / 1.003 (+0.4) | 1.000 (-0.0) / 1.004 (+0.4) |  |
| box | 1 | 24,585 | 4,373 | 0.964 (-2.1) / 0.938 (-3.5) | 0.955 (-2.7) / 0.959 (-2.3) | 0.954 (-2.8) / 0.960 (-2.3) | 0.977 (-1.3) / 1.017 (+0.9) | 0.979 (-1.2) / 1.020 (+1.1) | TAB after its favourite bias, the card's blend, blend with Isolynx |
| box | 2 | 24,448 | 3,810 | 1.074 (+3.8) / 0.959 (-2.0) | 1.057 (+3.0) / 0.962 (-1.9) | 1.056 (+2.9) / 0.964 (-1.8) | 1.049 (+2.5) / 0.981 (-0.9) | 1.045 (+2.4) / 0.983 (-0.8) |  |
| box | 3 | 21,025 | 2,616 | 0.964 (-1.6) / 1.000 (+0.0) | 0.970 (-1.3) / 1.007 (+0.3) | 0.969 (-1.4) / 1.007 (+0.3) | 0.964 (-1.6) / 1.003 (+0.1) | 0.976 (-1.1) / 1.002 (+0.1) |  |
| box | 4 | 24,299 | 3,197 | 1.003 (+0.1) / 1.056 (+2.4) | 1.003 (+0.2) / 1.038 (+1.7) | 1.003 (+0.1) / 1.038 (+1.7) | 0.992 (-0.4) / 1.006 (+0.3) | 0.997 (-0.1) / 1.012 (+0.5) |  |
| box | 5 | 16,432 | 2,043 | 1.006 (+0.2) / 1.099 (+3.3) | 1.013 (+0.5) / 1.090 (+3.0) | 1.014 (+0.5) / 1.089 (+3.0) | 1.002 (+0.1) / 1.057 (+1.9) | 1.013 (+0.5) / 1.065 (+2.2) |  |
| box | 6 | 21,429 | 2,550 | 1.004 (+0.2) / 0.980 (-0.8) | 1.013 (+0.6) / 0.963 (-1.5) | 1.016 (+0.7) / 0.961 (-1.5) | 1.006 (+0.2) / 0.928 (-2.9) | 1.008 (+0.4) / 0.939 (-2.4) |  |
| box | 7 | 23,901 | 3,018 | 1.006 (+0.3) / 1.032 (+1.4) | 1.021 (+1.0) / 1.037 (+1.6) | 1.023 (+1.0) / 1.038 (+1.6) | 1.021 (+1.0) / 1.024 (+1.0) | 1.013 (+0.6) / 1.007 (+0.3) |  |
| box | 8 | 24,370 | 3,523 | 0.983 (-0.8) / 1.015 (+0.7) | 0.982 (-0.9) / 1.004 (+0.2) | 0.983 (-0.8) / 1.003 (+0.1) | 0.990 (-0.5) / 0.993 (-0.3) | 0.974 (-1.3) / 0.985 (-0.7) |  |
| starts before the race | first start | 4,465 | 631 | 0.867 (-3.1) / 0.984 (-0.3) | 0.908 (-2.1) / 0.969 (-0.6) | 0.915 (-2.0) / 0.970 (-0.6) | 0.966 (-0.7) / 0.948 (-1.0) | 0.987 (-0.3) / 0.936 (-1.3) |  |
| starts before the race | 1 to 3 | 12,151 | 2,122 | 1.015 (+0.7) / 1.018 (+0.6) | 0.994 (-0.3) / 0.994 (-0.2) | 0.999 (-0.0) / 0.997 (-0.1) | 1.011 (+0.4) / 0.998 (-0.1) | 0.977 (-1.0) / 0.984 (-0.6) |  |
| starts before the race | 4 to 10 | 25,903 | 4,771 | 1.053 (+3.2) / 1.045 (+2.4) | 1.031 (+1.9) / 1.019 (+1.0) | 1.034 (+2.1) / 1.019 (+1.0) | 1.045 (+2.7) / 1.024 (+1.3) | 1.037 (+2.3) / 1.021 (+1.1) | TAB after its favourite bias |
| starts before the race | 11 or more | 137,970 | 17,606 | 0.989 (-1.2) / 0.988 (-1.2) | 0.996 (-0.4) / 0.997 (-0.3) | 0.994 (-0.6) / 0.997 (-0.3) | 0.987 (-1.4) / 0.996 (-0.4) | 0.993 (-0.8) / 0.999 (-0.1) |  |
| days since the last run | under 8 | 110,533 | 15,436 | 1.016 (+1.6) / 1.003 (+0.3) | 1.008 (+0.8) / 1.004 (+0.4) | 1.008 (+0.8) / 1.004 (+0.4) | 0.999 (-0.1) / 1.006 (+0.6) | 1.001 (+0.1) / 1.005 (+0.5) |  |
| days since the last run | 8 to 14 | 40,435 | 5,680 | 1.000 (+0.0) / 1.007 (+0.4) | 0.999 (-0.1) / 1.002 (+0.1) | 0.999 (-0.1) / 1.003 (+0.2) | 0.999 (-0.1) / 1.001 (+0.0) | 1.000 (-0.0) / 1.002 (+0.1) |  |
| days since the last run | 15 to 28 | 13,985 | 1,870 | 0.936 (-2.5) / 0.978 (-0.7) | 0.950 (-1.9) / 0.985 (-0.5) | 0.951 (-1.9) / 0.983 (-0.6) | 0.966 (-1.3) / 0.987 (-0.5) | 0.958 (-1.7) / 0.991 (-0.3) |  |
| days since the last run | 29 to 60 | 6,698 | 927 | 1.003 (+0.1) / 0.966 (-0.8) | 1.036 (+1.0) / 0.982 (-0.4) | 1.032 (+0.9) / 0.979 (-0.5) | 1.062 (+1.6) / 0.984 (-0.4) | 1.048 (+1.3) / 0.995 (-0.1) |  |
| days since the last run | 61 or more | 4,373 | 586 | 0.993 (-0.1) / 0.990 (-0.2) | 1.045 (+0.9) / 0.984 (-0.3) | 1.044 (+0.9) / 0.977 (-0.4) | 1.089 (+1.8) / 0.952 (-0.9) | 1.051 (+1.1) / 0.930 (-1.4) |  |
| class step | dropping in class | 25,853 | 3,925 | 1.024 (+1.3) / 1.012 (+0.6) | 1.010 (+0.5) / 1.001 (+0.1) | 1.009 (+0.5) / 1.000 (+0.0) | 1.002 (+0.1) / 1.000 (-0.0) | 0.996 (-0.2) / 0.997 (-0.1) |  |
| class step | same class | 100,815 | 13,347 | 1.005 (+0.5) / 0.975 (-2.3) | 1.006 (+0.6) / 0.982 (-1.7) | 1.006 (+0.5) / 0.982 (-1.7) | 1.001 (+0.1) / 0.985 (-1.4) | 1.003 (+0.3) / 0.987 (-1.3) |  |
| class step | rising in class | 35,803 | 4,989 | 0.983 (-1.0) / 1.045 (+2.4) | 0.992 (-0.5) / 1.042 (+2.3) | 0.993 (-0.4) / 1.042 (+2.3) | 1.001 (+0.1) / 1.035 (+1.9) | 1.008 (+0.5) / 1.035 (+2.0) |  |
| class step | unknown | 18,018 | 2,869 | 0.978 (-1.1) / 1.037 (+1.4) | 0.976 (-1.2) / 1.022 (+0.9) | 0.978 (-1.1) / 1.022 (+0.9) | 0.992 (-0.4) / 1.018 (+0.7) | 0.982 (-0.9) / 1.011 (+0.4) |  |
| the trainer's runs | under 50 | 3,914 | 477 | 0.952 (-1.0) / 0.933 (-1.1) | 0.967 (-0.7) / 0.927 (-1.2) | 0.968 (-0.6) / 0.926 (-1.2) | 0.966 (-0.7) / 0.907 (-1.5) | 0.966 (-0.7) / 0.894 (-1.8) |  |
| the trainer's runs | 50 to 299 | 21,227 | 2,709 | 0.959 (-1.9) / 1.016 (+0.6) | 0.972 (-1.3) / 1.027 (+1.0) | 0.970 (-1.4) / 1.024 (+0.9) | 0.967 (-1.6) / 1.024 (+0.9) | 0.968 (-1.5) / 1.016 (+0.6) |  |
| the trainer's runs | 300 to 999 | 55,585 | 7,263 | 0.987 (-1.0) / 0.986 (-0.9) | 0.993 (-0.6) / 0.993 (-0.4) | 0.992 (-0.6) / 0.992 (-0.5) | 0.990 (-0.7) / 0.990 (-0.6) | 0.991 (-0.7) / 0.990 (-0.6) |  |
| the trainer's runs | 1,000 or more | 99,763 | 14,681 | 1.020 (+1.9) / 1.005 (+0.5) | 1.012 (+1.2) / 1.001 (+0.1) | 1.013 (+1.3) / 1.002 (+0.2) | 1.015 (+1.5) / 1.003 (+0.3) | 1.014 (+1.5) / 1.005 (+0.5) |  |
| age | under 2 years | 25,909 | 4,912 | 1.040 (+2.5) / 1.044 (+2.4) | 1.011 (+0.7) / 1.020 (+1.1) | 1.014 (+0.9) / 1.021 (+1.2) | 1.019 (+1.2) / 1.031 (+1.7) | 1.009 (+0.6) / 1.021 (+1.2) | TAB after its favourite bias |
| age | 2 to 3 | 87,793 | 13,260 | 1.016 (+1.6) / 0.991 (-0.8) | 1.006 (+0.6) / 0.990 (-0.9) | 1.005 (+0.5) / 0.990 (-0.9) | 1.001 (+0.1) / 0.999 (-0.1) | 1.000 (-0.0) / 0.996 (-0.4) |  |
| age | 3 to 4 | 49,885 | 5,498 | 0.957 (-2.6) / 0.962 (-2.3) | 0.991 (-0.5) / 0.978 (-1.4) | 0.990 (-0.6) / 0.977 (-1.4) | 0.991 (-0.6) / 0.968 (-1.9) | 0.999 (-0.1) / 0.973 (-1.7) | TAB after its favourite bias |
| age | 4 and over | 16,902 | 1,460 | 0.858 (-4.2) / 1.088 (+2.7) | 0.929 (-2.0) / 1.107 (+3.3) | 0.929 (-2.0) / 1.103 (+3.2) | 0.946 (-1.5) / 1.041 (+1.3) | 0.970 (-0.8) / 1.074 (+2.3) |  |
| TAB's order | favourite | 25,130 | 9,797 | 1.016 (+1.5) / 1.027 (+2.4) | 0.992 (-0.8) / 1.013 (+1.1) | 0.990 (-0.9) / 1.008 (+0.8) | 1.090 (+8.1) / 1.115 (+9.6) | 0.998 (-0.2) / 1.003 (+0.3) | ours with Isolynx |
| TAB's order | second | 25,130 | 5,411 | 0.995 (-0.3) / 0.968 (-1.8) | 0.998 (-0.1) / 0.972 (-1.6) | 0.997 (-0.2) / 0.972 (-1.6) | 1.025 (+1.5) / 0.999 (-0.1) | 0.987 (-0.9) / 0.957 (-2.6) |  |
| TAB's order | third | 25,130 | 3,686 | 1.009 (+0.5) / 0.980 (-0.9) | 1.026 (+1.2) / 0.987 (-0.6) | 1.027 (+1.3) / 0.988 (-0.5) | 1.002 (+0.1) / 0.955 (-2.1) | 1.028 (+1.4) / 0.990 (-0.5) |  |
| TAB's order | fourth and longer | 105,099 | 6,236 | 0.975 (-1.5) / 0.998 (-0.1) | 0.999 (-0.0) / 1.013 (+0.7) | 1.002 (+0.1) / 1.019 (+1.1) | 0.870 (-8.6) / 0.879 (-7.3) | 0.999 (-0.1) / 1.042 (+2.3) | ours with Isolynx |
| the weight change | down 0.5 kg or more | 11,460 | 1,486 | 0.991 (-0.3) / 1.018 (+0.5) | 1.010 (+0.3) / 1.034 (+1.0) | 1.009 (+0.3) / 1.032 (+0.9) | 1.015 (+0.5) / 1.032 (+0.9) | 1.011 (+0.3) / 1.034 (+1.0) |  |
| the weight change | within 0.5 kg | 141,106 | 20,053 | 1.008 (+1.0) / 1.008 (+0.9) | 1.003 (+0.4) / 1.006 (+0.7) | 1.003 (+0.3) / 1.006 (+0.7) | 1.000 (+0.0) / 1.007 (+0.7) | 1.001 (+0.1) / 1.009 (+1.0) |  |
| the weight change | up 0.5 kg or more | 12,793 | 1,634 | 0.940 (-2.1) / 0.906 (-3.1) | 0.946 (-2.0) / 0.910 (-3.0) | 0.947 (-1.9) / 0.908 (-3.0) | 0.950 (-1.8) / 0.908 (-3.0) | 0.950 (-1.8) / 0.907 (-3.1) | TAB after its favourite bias |
| the weight change | unknown | 15,130 | 1,957 | 0.980 (-0.8) / 0.988 (-0.4) | 1.011 (+0.4) / 0.994 (-0.2) | 1.012 (+0.5) / 0.995 (-0.2) | 1.030 (+1.2) / 0.988 (-0.4) | 1.027 (+1.1) / 0.965 (-1.2) |  |
| the early-speed order | most early speed | 25,106 | 5,313 | 1.073 (+4.6) / 1.017 (+1.0) | 1.029 (+1.9) / 0.980 (-1.2) | 1.030 (+2.0) / 0.980 (-1.2) | 1.040 (+2.6) / 0.986 (-0.8) | 1.037 (+2.5) / 0.992 (-0.5) |  |
| the early-speed order | second | 25,000 | 4,203 | 0.989 (-0.6) / 1.001 (+0.0) | 0.969 (-1.8) / 0.988 (-0.6) | 0.969 (-1.8) / 0.988 (-0.6) | 0.969 (-1.7) / 0.997 (-0.1) | 0.967 (-1.9) / 0.988 (-0.7) |  |
| the early-speed order | third | 24,787 | 3,683 | 1.008 (+0.4) / 0.983 (-0.8) | 1.004 (+0.2) / 0.978 (-1.1) | 1.004 (+0.2) / 0.979 (-1.0) | 1.001 (+0.1) / 0.983 (-0.8) | 0.996 (-0.2) / 0.978 (-1.1) |  |
| the early-speed order | fourth and later | 98,444 | 10,868 | 0.977 (-1.9) / 0.997 (-0.3) | 1.005 (+0.4) / 1.022 (+1.8) | 1.004 (+0.3) / 1.022 (+1.7) | 0.997 (-0.3) / 1.015 (+1.2) | 1.001 (+0.1) / 1.019 (+1.5) |  |
| the early-speed order | unknown | 7,152 | 1,063 | 0.917 (-2.5) / 1.015 (+0.4) | 0.930 (-2.1) / 0.999 (-0.0) | 0.937 (-1.9) / 1.001 (+0.0) | 0.960 (-1.2) / 0.985 (-0.4) | 0.960 (-1.2) / 0.975 (-0.6) |  |

What it shows:

- **Once its favourite-longshot bias is removed, TAB's first book still leans in eight places in both halves.**
  - Wins more than TAB says:
    - GRV's first tip: 1.031 and 1.066.
    - GRV's best bet: 1.079 and 1.096.
    - Dogs with 4 to 10 starts: 1.053 and 1.045.
    - Dogs under two years old: 1.040 and 1.044.
  - Wins less than TAB says:
    - Untipped dogs: 0.924 and 0.904.
    - Box 1: 0.964 and 0.938.
    - Dogs 3 to 4 years old: 0.957 and 0.962.
    - Dogs up 0.5 kg or more: 0.940 and 0.906.
  - TAB's opening price follows the form a little less than it should, and it does not follow GRV's tips enough.
  - Ours, which reads the form and the tips, takes out most of this. The card's blend has none of these leans in both
    halves except two.
- **The card's blend has two leans in both halves.**
  - **GRV's first tip wins less than the blend says**: 0.943 (z -5.2) and 0.962 (z -3.1).
    - Ours with Isolynx shares it (0.963, 0.957), and so does BSP (0.965, 0.963, z -3.2 and -3.1).
    - TAB's first price is on the other side, slightly long on the first tip.
    - So the market over-bets GRV's first tip by the jump, ours over-rates it, and the blend over-rates it most.
    - Where the card bets a first tip because TAB is long on it, part of the edge is not there. BSP cannot show that,
      because BSP leans the same way, so BSP's verdict on those bets is a few points too kind. Only the results can
      judge them.
  - **Box 1 wins less than the blend says**: 0.955 (z -2.7) and 0.959 (z -2.3).
    - The blend with Isolynx shares it and TAB's first book has it (0.964, 0.938).
    - Ours with Isolynx does not (0.977, 1.017), and neither does BSP (0.979, 1.020).
    - The blend takes this lean from TAB's opening price, and BSP is fair on box 1. That is the kind of lean the card
      can use: a box-1 dog the card bets is a little less likely than it thinks, and BSP's verdict can see it.
- **Ours with Isolynx alone is too flat**: its favourites win 1.090 and 1.115 times what it says, and its fourth and
  longer 0.870 and 0.879. This is why the blend's two weights add to more than one (0.54 + 0.67). Nothing new.
- **Some single-half leans are shared by every forecast, BSP included.** Dogs up 0.5 kg or more win 0.906 to 0.910
  times what every forecast says since February 2025 (BSP z -3.1), and 0.940 to 0.950 before. Box 5 is at 1.057 to
  1.099 since February 2025 and level before. A lean the market's closing price shares can only be judged by the
  results.

What it means: two leans in the card's blend hold in both halves. The first tip is over-rated by the blend and by BSP.
Box 1 is over-rated by the blend, taken from TAB, and not by BSP. Both are small, 4 to 6%. Test 72 showed a lean of
that size moves few dogs across 1.3x. Both are worth checking on the card's bets directly before any change.

**Next:** the card's bets split by the leans:
- **The split.** First tip or not, box 1 or not, and up 0.5 kg or more or not.
- **The judges.** Realised results and BSP's verdict, in each half.
- **The fix.** The blend with a term for each lean, fitted on Test 51's window and held, judged as Test 72 was.

## Test 75: the card's bets by the blend's leans, and the blend with terms for them (16 Nov 2026, gh topaz run 43923568893, `topaz_round57.py`)

Test 74 found two leans in the card's blend that hold in both halves. GRV's first tip wins less than the blend says,
and so does box 1. A third lean, dogs up 0.5 kg or more, is shared by every forecast since February 2025.

**The test, stated before the run.** Round 50's prices, on 32,548 races at TAB's first price, in 17 minutes.

- **The split.** The card's bets at 1.3x and the candidates from 1.1x, split by each lean, realised and by BSP, in each
  half.
- **The fix.** The blend with a term for each lean, fitted with the two weights on Test 51's window and held, judged as
  Test 72 was.
- **The caveat.** BSP shares the first-tip lean, so its verdict on first tips is a few points too kind.

The weights, each term as the factor on a dog's chance:

| ours | blend | ours | TAB | first tip | box 1 | up 0.5 kg or more |
|---|---|---|---|---|---|---|
| no Isolynx | refitted | 0.55 | 0.65 | | | |
| no Isolynx | refitted with the terms | 0.58 | 0.66 | x0.907 | x0.987 | x0.936 |
| with Isolynx | refitted | 0.57 | 0.62 | | | |
| with Isolynx | refitted with the terms | 0.60 | 0.64 | x0.904 | x0.983 | x0.938 |

The card's bets (held blend, no Isolynx), split by first tip and by box 1 (the run log has the weight split):

| period | rule | group | in it | bets | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | 1.3x, the card's rule | first tip | yes | 114 | 114 | 29 | 35.8 | -1.4 | +14.0% | +59.8% | 10.8% | +68.1 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | first tip | no | 114 | 114 | 24 | 27.7 | -0.8 | +114.3% | +100.3% | 11.3% | +114.3 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | box 1 | yes | 43 | 43 | 8 | 13.9 | -2.0 | -12.9% | +67.6% | 9.3% | +29.1 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | box 1 | no | 185 | 185 | 45 | 49.5 | -0.8 | +82.1% | +82.9% | 9.5% | +153.4 |
| May 2023 to Jan 2025 | flat from 1.1x | first tip | yes | 1,078 | 1,074 | 322 | 353.4 | -2.1 | +2.5% | +20.1% | 1.6% | +216.2 |
| May 2023 to Jan 2025 | flat from 1.1x | first tip | no | 829 | 826 | 195 | 198.1 | -0.3 | +44.8% | +41.8% | 2.6% | +345.7 |
| May 2023 to Jan 2025 | flat from 1.1x | box 1 | yes | 343 | 343 | 97 | 104.3 | -0.9 | +9.0% | +24.3% | 2.7% | +83.4 |
| May 2023 to Jan 2025 | flat from 1.1x | box 1 | no | 1,564 | 1,557 | 420 | 447.3 | -1.6 | +23.6% | +30.7% | 1.7% | +478.5 |
| Feb 2025 on | 1.3x, the card's rule | first tip | yes | 85 | 83 | 27 | 24.9 | +0.5 | +44.0% | +47.6% | 9.9% | +39.5 |
| Feb 2025 on | 1.3x, the card's rule | first tip | no | 13 | 13 | 3 | 2.3 | +0.5 | +31.5% | +37.0% | 17.9% | +4.8 |
| Feb 2025 on | 1.3x, the card's rule | box 1 | yes | 11 | 11 | 4 | 3.7 | +0.2 | +55.5% | +131.0% | 51.0% | +14.4 |
| Feb 2025 on | 1.3x, the card's rule | box 1 | no | 87 | 85 | 26 | 23.5 | +0.7 | +40.6% | +35.1% | 6.9% | +29.9 |
| Feb 2025 on | flat from 1.1x | first tip | yes | 854 | 839 | 243 | 243.4 | -0.0 | +7.9% | +11.8% | 1.6% | +99.1 |
| Feb 2025 on | flat from 1.1x | first tip | no | 290 | 281 | 52 | 53.5 | -0.2 | +3.7% | +3.3% | 2.7% | +9.2 |
| Feb 2025 on | flat from 1.1x | box 1 | yes | 129 | 127 | 36 | 37.3 | -0.3 | +2.9% | +11.7% | 6.1% | +14.9 |
| Feb 2025 on | flat from 1.1x | box 1 | no | 1,015 | 993 | 259 | 259.7 | -0.0 | +7.4% | +9.4% | 1.4% | +93.5 |

Log loss on the winners (lower is better):

| period | races | TAB's first book | no Isolynx, 0.54 / 0.67 (the card) | no Isolynx, refitted | no Isolynx, refitted with the terms | with Isolynx, 0.54 / 0.67 | with Isolynx, refitted | with Isolynx, refitted with the terms | BSP |
|---|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | 13,537 | 1.6104 | 1.5752 | 1.5752 | 1.5737 | 1.5731 | 1.5731 | 1.5715 | 1.5059 |
| Feb 2025 to Jan 2026 | 6,083 | 1.5901 | 1.5666 | 1.5669 | 1.5664 | 1.5636 | 1.5641 | 1.5635 | 1.5108 |
| Feb 2026 on | 5,510 | 1.5926 | 1.5708 | 1.5710 | 1.5700 | 1.5686 | 1.5692 | 1.5681 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5913 | 1.5686 | 1.5688 | 1.5681 | 1.5659 | 1.5665 | 1.5657 | 1.5065 |

Calibration by the three leans, A/E (z), May 2023 to January 2025 / since February 2025:

| group | value | runners | winners | no Isolynx, 0.54 / 0.67 (the card) | no Isolynx, refitted | no Isolynx, refitted with the terms | with Isolynx, 0.54 / 0.67 | with Isolynx, refitted | with Isolynx, refitted with the terms | BSP | leans in both halves |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GRV's tip | first tip | 25,089 | 8,297 | 0.943 (-5.2) / 0.962 (-3.1) | 0.947 (-4.8) / 0.966 (-2.8) | 0.983 (-1.5) / 1.004 (+0.3) | 0.944 (-5.1) / 0.961 (-3.2) | 0.946 (-4.9) / 0.962 (-3.1) | 0.983 (-1.5) / 1.001 (+0.1) | 0.965 (-3.2) / 0.963 (-3.1) | no Isolynx, 0.54 / 0.67 (the card), no Isolynx, refitted, with Isolynx, 0.54 / 0.67, with Isolynx, refitted, BSP |
| box | 1 | 24,585 | 4,373 | 0.955 (-2.7) / 0.959 (-2.3) | 0.957 (-2.5) / 0.961 (-2.2) | 0.964 (-2.1) / 0.968 (-1.8) | 0.954 (-2.8) / 0.960 (-2.3) | 0.955 (-2.6) / 0.964 (-2.0) | 0.965 (-2.0) / 0.974 (-1.5) | 0.979 (-1.2) / 1.020 (+1.1) | no Isolynx, 0.54 / 0.67 (the card), no Isolynx, refitted, with Isolynx, 0.54 / 0.67, with Isolynx, refitted |
| the weight change | up 0.5 kg or more | 12,793 | 1,634 | 0.946 (-2.0) / 0.910 (-3.0) | 0.946 (-2.0) / 0.910 (-3.0) | 0.989 (-0.4) / 0.952 (-1.5) | 0.947 (-1.9) / 0.908 (-3.0) | 0.947 (-1.9) / 0.908 (-3.0) | 0.989 (-0.4) / 0.950 (-1.6) | 0.950 (-1.8) / 0.907 (-3.1) |  |

The card's rule at 1.3x since February 2025, at TAB's first price after TAB's deduction:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | no Isolynx, 0.54 / 0.67 (the card) | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 67.7% | +0.255 |
| Feb 2025 on | no Isolynx, refitted | 116 | 32 | 1.455 | +2.4 | +24.2% | +55.4% | +81 | 16 of 22 | 66.7% | +0.217 |
| Feb 2025 on | no Isolynx, refitted with the terms | 91 | 28 | 1.683 | +3.1 | +42.1% | +50.4% | +56 | 12 of 21 | 63.6% | +0.243 |
| Feb 2025 on | with Isolynx, 0.54 / 0.67 | 92 | 31 | 1.721 | +3.5 | +63.3% | +78.0% | +97 | 14 of 22 | 67.4% | +0.272 |
| Feb 2025 on | with Isolynx, refitted | 148 | 39 | 1.424 | +2.5 | +24.6% | +63.5% | +119 | 14 of 22 | 63.6% | +0.181 |
| Feb 2025 on | with Isolynx, refitted with the terms | 127 | 38 | 1.666 | +3.6 | +64.3% | +68.5% | +104 | 15 of 22 | 62.3% | +0.154 |

The card's rule on its own Kelly stakes, by BSP, since February 2025:

| period | model | bets with a BSP | Kelly units staked | realised Kelly units | BSP's return, Kelly units | BSP's return per unit staked |
|---|---|---|---|---|---|---|
| Feb 2025 on | no Isolynx, 0.54 / 0.67 (the card) | 96 | 124 | +68.9 | +71.2 | +57.5% |
| Feb 2025 on | no Isolynx, refitted | 114 | 141 | +66.8 | +77.6 | +55.1% |
| Feb 2025 on | no Isolynx, refitted with the terms | 88 | 107 | +42.5 | +57.8 | +54.2% |
| Feb 2025 on | with Isolynx, 0.54 / 0.67 | 89 | 117 | +79.1 | +62.3 | +53.1% |
| Feb 2025 on | with Isolynx, refitted | 143 | 179 | +96.5 | +83.6 | +46.8% |
| Feb 2025 on | with Isolynx, refitted with the terms | 122 | 144 | +84.0 | +60.0 | +41.6% |

The best N candidates by edge since February 2025, flat (BSP's return per bet / realised flat ROI):

| best | the card: by BSP / realised | no Isolynx, with the terms: by BSP / realised | with Isolynx, 0.54 / 0.67: by BSP / realised | with Isolynx, with the terms: by BSP / realised | standard error by BSP |
|---|---|---|---|---|---|
| 50 | +61.5% / +71.4% | +62.8% / +32.0% | +51.5% / +52.2% | +46.9% / +102.8% | 10.2% to 14.9% |
| 100 | +46.8% / +36.6% | +42.9% / +33.2% | +46.8% / +59.3% | +32.4% / +45.2% | 7.0% to 8.7% |
| 200 | +29.5% / +1.3% | +30.1% / +27.4% | +28.8% / +25.0% | +28.4% / +43.0% | 5.0% to 5.1% |
| 400 | +21.4% / +9.4% | +18.3% / +15.1% | +21.1% / +13.0% | +17.9% / +16.6% | 2.9% to 3.0% |
| 800 | +13.4% / +6.6% | +10.0% / +4.0% | +15.0% / +4.7% | +10.4% / +13.6% | 1.7% to 1.8% |
| 1,600 | +7.2% / +6.8% | +5.6% / +1.1% | +8.4% / +6.0% | +5.3% / +7.0% | 1.1% to 1.1% |

What it shows:

- **The card's edge is GRV's first tip, priced long at TAB's open.**
  - Since February 2025, 85 of the card's 98 bets were GRV's first tip, and 854 of the 1,144 candidates from 1.1x.
  - Before 2025 it was half: 114 of 228.
  - Test 74 found that TAB's first book under-rates the first tip even after its favourite-longshot bias (1.031, then
    1.066). The card is buying the dog GRV tips when TAB opens it long.
  - Since February 2025 those bets have worked: 27 winners against BSP's 24.9, +44.0% realised and +47.6% by BSP.
- **Before 2025 the first tips the card bet did worse than BSP said, and the rest did better.**
  - First tips: 29 winners against 35.8 at 1.3x (+14.0% realised against +59.8% by BSP). From 1.1x, 322 against 353.4
    (z -2.1), +2.5% realised against +20.1% by BSP.
  - The others: +114.3% realised at 1.3x and +44.8% from 1.1x, in line with BSP.
  - Since February 2025, the first tips the card bets win what BSP says (243 against 243.4 from 1.1x).
- **Box 1 matters little to the card.** Since February 2025 it is 11 of the 98 bets. Its term barely moves (x0.987 and
  x0.983) and leaves most of the lean in place (0.964, then 0.968).
- **The terms make the forecast better and the bets worse by BSP.**
  - The first-tip term comes out at x0.907 and x0.904 and the weight term at x0.936 and x0.938. Both remove their
    leans: the first tip goes to 0.983 and 1.004, and the weight to 0.989 and 0.952.
  - With Isolynx, the blend with the terms has the best log loss of any blend so far: 1.5657 since February 2025,
    against 1.5659 for the blend with Isolynx at 0.54 / 0.67 and 1.5686 for the card.
  - At the same number of bets, BSP rates the blend with Isolynx and the terms lower than the same blend without them
    at every count. The best 100 are worth +32.4% a bet against +46.8%, and the best 800 +10.4% against +15.0%.
  - Realised, they are better at most counts: +45.2% against +59.3% at the best 100, but +43.0% against +25.0% at 200,
    +16.6% against +13.0% at 400, and +13.6% against +4.7% at 800.
  - At the card's 1.3x they make 127 bets: +104 Kelly units against +97, with an A/E of 1.666 against 1.721.
- **The two judges disagree, and BSP is the one with a known bias here.** The terms move bets away from GRV's first tips,
  and BSP over-rates first tips (0.965, then 0.963). That alone makes BSP's verdict a few points kinder to the bets the
  terms drop. It cannot explain the whole gap at the best 100 (14 points), but it explains part of it. The realised
  results lean the other way, and two years of them carry the noise Test 62 measured.

What it means:

- **Where the card's edge comes from.** Since TAB sharpened in mid-2024 (Test 67), the edge has been GRV's first tip at
  TAB's open.
- **The fix is real, but its value to the bets is unproven.** Correcting the blend's over-rating of the first tip
  improves the forecast. Whether it improves the bets depends on a judge BSP cannot be for this group.
- **The card does not change.**

**Next:** a judge without the lean. BSP's chances corrected for its own first-tip lean, by a factor fitted on one half
and applied to the other, used to re-judge the card and the blends with the terms at 1.3x and at the same numbers of
bets.

## Test 76: a judge without the first-tip lean (16 Nov 2026, gh topaz run 43927796157, `topaz_round58.py`)

Test 75 found the card's edge since February 2025 is GRV's first tip priced long at TAB's open. It also found the blend
with terms for its leans forecasts better, while BSP rated its bets lower and the results mostly rated them higher. BSP
over-rates GRV's first tip and dogs up 0.5 kg or more, so it was a biased judge of the bets the terms move. This round
builds a judge without those leans.

**The test, stated before the run.** On round 57's field: 32,548 races at TAB's first price, in 23 minutes.

- **The corrected judge.** BSP's chances with a term for the first tip and one for a weight rise of 0.5 kg or more.
  The terms are fitted on one half, on races with nothing scratched after the open, and applied to the other half.
  98.5% of the runners get a corrected chance; races without a BSP on every runner get none.
- **What it re-judges.** The card's bets and round 57's six blends.

The correction, fitted on one half and applied to the other:

| fitted on | BSP's power | first tip | up 0.5 kg or more |
|---|---|---|---|
| May 2023 to Jan 2025 | 1.034 | x0.912 | x0.925 |
| Feb 2025 on | 1.013 | x0.927 | x0.863 |

Calibration out of the half each fit came from, A/E (z), May 2023 to January 2025 / since February 2025:

| group | value | runners | winners | BSP | BSP corrected | the card's blend | leans in both halves |
|---|---|---|---|---|---|---|---|
| GRV's tip | first tip | 25,089 | 8,297 | 0.965 (-3.2) / 0.963 (-3.1) | 1.002 (+0.2) / 0.998 (-0.1) | 0.943 (-5.2) / 0.962 (-3.1) | BSP, the card's blend |
| GRV's tip | second to fourth tip | 74,956 | 11,721 | 1.024 (+2.2) / 1.020 (+1.7) | 1.002 (+0.2) / 0.996 (-0.3) | 1.023 (+2.1) / 1.015 (+1.2) |  |
| GRV's tip | not tipped | 80,444 | 5,112 | 1.005 (+0.3) / 1.016 (+0.8) | 0.993 (-0.4) / 1.011 (+0.6) | 1.050 (+2.7) / 1.030 (+1.5) |  |
| the weight change | down 0.5 kg or more | 11,460 | 1,486 | 1.011 (+0.3) / 1.034 (+1.0) | 1.003 (+0.1) / 1.030 (+0.9) | 1.010 (+0.3) / 1.034 (+1.0) |  |
| the weight change | within 0.5 kg | 141,106 | 20,053 | 1.001 (+0.1) / 1.009 (+1.0) | 0.994 (-0.7) / 1.005 (+0.6) | 1.003 (+0.4) / 1.006 (+0.7) |  |
| the weight change | up 0.5 kg or more | 12,793 | 1,634 | 0.950 (-1.8) / 0.907 (-3.1) | 1.048 (+1.6) / 0.955 (-1.5) | 0.946 (-2.0) / 0.910 (-3.0) |  |
| the weight change | unknown | 15,130 | 1,957 | 1.027 (+1.1) / 0.965 (-1.2) | 1.018 (+0.7) / 0.960 (-1.4) | 1.011 (+0.4) / 0.994 (-0.2) |  |

The card's bets split by GRV's first tip, judged by the corrected BSP (Test 75 has the same split by BSP):

| period | rule | group | in it | bets | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| May 2023 to Jan 2025 | 1.3x, the card's rule | first tip | yes | 114 | 114 | 29 | 34.4 | -1.2 | +14.0% | +53.1% | 10.5% | +60.5 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | first tip | no | 114 | 114 | 24 | 28.2 | -1.0 | +114.3% | +103.7% | 11.4% | +118.3 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | box 1 | yes | 43 | 43 | 8 | 13.7 | -2.0 | -12.9% | +66.1% | 9.7% | +28.4 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | box 1 | no | 185 | 185 | 45 | 48.9 | -0.7 | +82.1% | +81.3% | 9.5% | +150.4 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | up 0.5 kg or more | yes | 14 | 14 | 3 | 3.7 | -0.4 | +180.4% | +95.1% | 45.0% | +13.3 |
| May 2023 to Jan 2025 | 1.3x, the card's rule | up 0.5 kg or more | no | 214 | 214 | 50 | 58.9 | -1.4 | +56.5% | +77.3% | 8.0% | +165.5 |
| May 2023 to Jan 2025 | flat from 1.1x | first tip | yes | 1,078 | 1,074 | 322 | 339.2 | -1.2 | +2.5% | +14.9% | 1.5% | +160.1 |
| May 2023 to Jan 2025 | flat from 1.1x | first tip | no | 829 | 826 | 195 | 202.2 | -0.6 | +44.8% | +44.5% | 2.6% | +368.0 |
| May 2023 to Jan 2025 | flat from 1.1x | box 1 | yes | 343 | 343 | 97 | 102.1 | -0.6 | +9.0% | +22.2% | 2.8% | +76.2 |
| May 2023 to Jan 2025 | flat from 1.1x | box 1 | no | 1,564 | 1,557 | 420 | 439.3 | -1.1 | +23.6% | +29.0% | 1.7% | +451.8 |
| May 2023 to Jan 2025 | flat from 1.1x | up 0.5 kg or more | yes | 139 | 139 | 29 | 32.9 | -0.8 | +7.2% | +16.3% | 6.0% | +22.7 |
| May 2023 to Jan 2025 | flat from 1.1x | up 0.5 kg or more | no | 1,768 | 1,761 | 488 | 508.5 | -1.1 | +22.0% | +28.7% | 1.5% | +505.3 |
| Feb 2025 on | 1.3x, the card's rule | first tip | yes | 85 | 83 | 27 | 23.9 | +0.8 | +44.0% | +40.8% | 9.8% | +33.9 |
| Feb 2025 on | 1.3x, the card's rule | first tip | no | 13 | 13 | 3 | 2.4 | +0.5 | +31.5% | +40.5% | 18.8% | +5.3 |
| Feb 2025 on | 1.3x, the card's rule | box 1 | yes | 11 | 11 | 4 | 3.6 | +0.3 | +55.5% | +126.8% | 50.6% | +13.9 |
| Feb 2025 on | 1.3x, the card's rule | box 1 | no | 87 | 85 | 26 | 22.7 | +0.9 | +40.6% | +29.7% | 6.8% | +25.2 |
| Feb 2025 on | 1.3x, the card's rule | up 0.5 kg or more | yes | 7 | 7 | 2 | 2.1 | -0.1 | -4.9% | +33.4% | 25.5% | +2.3 |
| Feb 2025 on | 1.3x, the card's rule | up 0.5 kg or more | no | 91 | 89 | 28 | 24.2 | +1.0 | +46.0% | +41.4% | 9.3% | +36.8 |
| Feb 2025 on | flat from 1.1x | first tip | yes | 854 | 839 | 243 | 232.4 | +0.9 | +7.9% | +6.0% | 1.6% | +50.6 |
| Feb 2025 on | flat from 1.1x | first tip | no | 290 | 281 | 52 | 54.9 | -0.5 | +3.7% | +5.3% | 2.9% | +14.9 |
| Feb 2025 on | flat from 1.1x | box 1 | yes | 129 | 127 | 36 | 36.0 | -0.0 | +2.9% | +7.8% | 6.1% | +9.9 |
| Feb 2025 on | flat from 1.1x | box 1 | no | 1,015 | 993 | 259 | 251.2 | +0.6 | +7.4% | +5.6% | 1.4% | +55.6 |
| Feb 2025 on | flat from 1.1x | up 0.5 kg or more | yes | 90 | 89 | 26 | 22.4 | +0.9 | +16.7% | +4.6% | 4.4% | +4.1 |
| Feb 2025 on | flat from 1.1x | up 0.5 kg or more | no | 1,054 | 1,031 | 269 | 264.9 | +0.3 | +6.0% | +6.0% | 1.5% | +61.4 |

BSP's verdict at 1.3x since February 2025, flat, by the corrected BSP (the realised results are Test 75's):

| period | blend | rule | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | no Isolynx, 0.54 / 0.67 (the card) | 1.3x | 96 | 30 | 26.3 | +0.9 | +42.3% | +40.8% | 8.8% | +39.2 |
| Feb 2025 on | no Isolynx, refitted | 1.3x | 114 | 30 | 29.7 | +0.1 | +19.8% | +36.2% | 7.7% | +41.3 |
| Feb 2025 on | no Isolynx, refitted with the terms | 1.3x | 88 | 25 | 22.5 | +0.6 | +33.0% | +43.9% | 9.6% | +38.6 |
| Feb 2025 on | with Isolynx, 0.54 / 0.67 | 1.3x | 89 | 28 | 24.5 | +0.9 | +57.3% | +43.6% | 9.3% | +38.8 |
| Feb 2025 on | with Isolynx, refitted | 1.3x | 143 | 35 | 34.9 | +0.0 | +18.7% | +31.5% | 6.8% | +45.0 |
| Feb 2025 on | with Isolynx, refitted with the terms | 1.3x | 123 | 34 | 29.3 | +1.1 | +57.4% | +29.7% | 5.9% | +36.5 |

The card's rule on its own Kelly stakes since February 2025, by the corrected BSP:

| period | model | bets with a BSP | Kelly units staked | realised Kelly units | BSP's return, Kelly units | BSP's return per unit staked |
|---|---|---|---|---|---|---|
| Feb 2025 on | no Isolynx, 0.54 / 0.67 (the card) | 96 | 124 | +68.9 | +65.0 | +52.4% |
| Feb 2025 on | no Isolynx, refitted | 114 | 141 | +66.8 | +70.5 | +50.1% |
| Feb 2025 on | no Isolynx, refitted with the terms | 88 | 107 | +42.5 | +55.1 | +51.7% |
| Feb 2025 on | with Isolynx, 0.54 / 0.67 | 89 | 117 | +79.1 | +56.1 | +47.8% |
| Feb 2025 on | with Isolynx, refitted | 143 | 179 | +96.5 | +74.5 | +41.7% |
| Feb 2025 on | with Isolynx, refitted with the terms | 122 | 144 | +84.0 | +56.2 | +38.9% |

The best N candidates by edge since February 2025, flat, by the corrected BSP (BSP's own figure from Test 75 in
brackets):

| best | the card: corrected (BSP) | no Isolynx, with the terms: corrected (BSP) | with Isolynx, 0.54 / 0.67: corrected (BSP) | with Isolynx, with the terms: corrected (BSP) | standard error |
|---|---|---|---|---|---|
| 50 | +55.5% (+61.5%) | +60.3% (+62.8%) | +45.7% (+51.5%) | +43.8% (+46.9%) | 10.2% to 14.7% |
| 100 | +41.6% (+46.8%) | +40.6% (+42.9%) | +41.7% (+46.8%) | +29.9% (+32.4%) | 7.0% to 8.6% |
| 200 | +24.5% (+29.5%) | +28.4% (+30.1%) | +24.1% (+28.8%) | +27.2% (+28.4%) | 5.0% to 5.1% |
| 400 | +17.0% (+21.4%) | +17.0% (+18.3%) | +17.1% (+21.1%) | +17.0% (+17.9%) | 3.0% to 3.0% |
| 800 | +9.4% (+13.4%) | +8.8% (+10.0%) | +11.3% (+15.0%) | +9.7% (+10.4%) | 1.8% to 1.8% |
| 1,600 | +3.8% (+7.2%) | +4.6% (+5.6%) | +5.0% (+8.4%) | +4.4% (+5.3%) | 1.1% to 1.1% |

What it shows:

- **The correction removes BSP's first-tip lean out of sample.**
  - The first tip goes from 0.965 and 0.963 to 1.002 and 0.998. The fitted factors are x0.912 and x0.927.
  - The weight-rise factor is less stable, x0.925 and x0.863. Applied across, it overshoots the first half (1.048) and
    undershoots the second (0.955).
- **By the corrected judge, the card's bets are still worth a great deal, a little less than BSP said.**
  - At 1.3x flat since February 2025, +40.8% a bet (standard error 8.8), against BSP's +46.1%.
  - On the card's own stakes, +52.4% a unit staked against +57.5%.
  - Its first tips: +40.8% a bet against +47.6%. From 1.1x: +6.0% a bet against +11.8%.
  - Before 2025 the corrected judge still finds the card's first-tip bets weaker than its others: +53.1% against +103.7%
    a bet at 1.3x, and +14.9% against +44.5% from 1.1x.
- **Most of the disagreement in Test 75 was the judge.**
  - At the best 200 the blends with the terms are now ahead: +28.4% against +24.5% without Isolynx, and +27.2% against
    +24.1% with it.
  - At the best 400 all four are at +17.0% to +17.1%.
  - At the best 800 and 1,600 they are within one standard error either way.
  - Only the best 100 with Isolynx is still clearly lower with the terms: +29.9% against +41.7%, a standard error of 7
    to 8.5. The realised results there point the other way (+45.2% against +59.3% for the same pair).
  - So the terms neither help nor hurt the bets by a margin these two years can show. Judged by the corrected BSP, they
    make the forecast better and leave the bets about the same.
- **The thin-edged bets below the card's line are worth less than BSP said.**
  - The best 800 by the card's blend are worth +9.4% a bet, not +13.4%. The best 1,600 are worth +3.8%, not +7.2%.
  - Most of the drop is the first tips, which make up most of those candidates.
  - That bears on the founder's threshold question. Test 63 valued the bets 1.2x adds at about +14% a bet by BSP, and
    that figure is likely too kind for the same reason.

What it means: for a card whose bets are mostly GRV's first tips, the corrected BSP is the fairer judge, and the card
holds up under it at about +41% a bet. The terms are worth keeping in mind as the better forecast, but nothing here
says the bets need them. The card does not change.

**Next:** the founder's pending decisions, the threshold (Test 63) and the stake (Test 64), re-judged by the corrected
BSP. Test 64's 10,000 replays drew each dog's win from BSP's chance, so they inherit the same lean.

## Test 77: the threshold and the stake, re-judged by the corrected BSP (16 Nov 2026, gh topaz run 43932710883, `topaz_round59.py`)

Two of the founder's open decisions rest on BSP's figures. The threshold question rests on Test 63, which valued the
bets 1.2x adds at +14% a unit. The stake question rests on Test 64, whose 10,000 replays drew each dog's win from
BSP's chance. Test 76 showed that BSP over-rates GRV's first tip, which is most of the card's bets. This round re-runs
both tests with Test 76's corrected BSP beside BSP.

**The test, stated before the run.** Round 58's field and corrected BSP, the held blend without Isolynx (the card), in 21
minutes.

- **Both judges see the same bets.** Every row is judged only on the bets that have a corrected chance, so BSP and the
  corrected BSP rate the same bets. A few figures move from Tests 63 and 64 because of this.
- **The stakes.** The card's stake, Kelly on the model's own chance (x75, cap 4), and in the replays one unit flat.

Test 63 again, both judges:

| period | stake | bets | bets judged | winners | BSP's expected | corrected expected | units staked | realised units | BSP's units | per unit | corrected units | per unit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | the card's stake, 1.3x | 57 | 57 | 18 | 17.6 | 17.0 | 70 | +43.6 | +48.8 | +69.5% | +45.2 | +64.4% |
| Feb 2025 to Jan 2026 | the card's stake, 1.2x | 97 | 97 | 22 | 28.3 | 27.4 | 85 | +33.0 | +51.0 | +59.8% | +46.8 | +54.9% |
| Feb 2025 to Jan 2026 | the card's stake, 1.2x, not 1.3x | 40 | 40 | 4 | 10.7 | 10.3 | 15 | -10.5 | +2.1 | +14.2% | +1.6 | +10.6% |
| Feb 2025 to Jan 2026 | Kelly on the model, 1.3x | 57 | 57 | 18 | 17.6 | 17.0 | 219 | +85.8 | +127.8 | +58.5% | +116.0 | +53.1% |
| Feb 2025 to Jan 2026 | Kelly on the model, 1.2x | 178 | 176 | 40 | 49.5 | 47.8 | 643 | -20.0 | +179.4 | +27.9% | +149.1 | +23.2% |
| Feb 2025 to Jan 2026 | Kelly on the model, 1.2x, not 1.3x | 121 | 119 | 22 | 32.0 | 30.7 | 424 | -105.7 | +51.6 | +12.2% | +33.1 | +7.8% |
| Feb 2026 on | the card's stake, 1.3x | 41 | 39 | 12 | 9.7 | 9.3 | 54 | +25.3 | +22.4 | +41.7% | +19.8 | +36.8% |
| Feb 2026 on | the card's stake, 1.2x | 79 | 77 | 20 | 18.1 | 17.4 | 61 | +21.7 | +23.5 | +38.4% | +20.6 | +33.6% |
| Feb 2026 on | the card's stake, 1.2x, not 1.3x | 38 | 38 | 8 | 8.4 | 8.1 | 8 | -3.6 | +1.1 | +15.0% | +0.8 | +11.3% |
| Feb 2026 on | Kelly on the model, 1.3x | 41 | 39 | 12 | 9.7 | 9.3 | 146 | +95.6 | +38.6 | +26.3% | +30.7 | +21.0% |
| Feb 2026 on | Kelly on the model, 1.2x | 139 | 135 | 36 | 34.0 | 32.8 | 475 | +101.9 | +92.1 | +19.4% | +71.1 | +15.0% |
| Feb 2026 on | Kelly on the model, 1.2x, not 1.3x | 98 | 96 | 24 | 24.3 | 23.5 | 328 | +6.2 | +53.6 | +16.3% | +40.4 | +12.3% |
| Feb 2025 on | the card's stake, 1.3x | 98 | 96 | 30 | 27.2 | 26.3 | 124 | +68.9 | +71.2 | +57.5% | +65.0 | +52.4% |
| Feb 2025 on | the card's stake, 1.2x | 176 | 174 | 42 | 46.4 | 44.8 | 146 | +54.8 | +74.5 | +50.9% | +67.4 | +46.0% |
| Feb 2025 on | the card's stake, 1.2x, not 1.3x | 78 | 78 | 12 | 19.2 | 18.5 | 22 | -14.1 | +3.3 | +14.5% | +2.4 | +10.9% |
| Feb 2025 on | Kelly on the model, 1.3x | 98 | 96 | 30 | 27.2 | 26.3 | 365 | +181.4 | +166.4 | +45.6% | +146.7 | +40.2% |
| Feb 2025 on | Kelly on the model, 1.2x | 317 | 311 | 76 | 83.5 | 80.6 | 1,117 | +81.9 | +271.6 | +24.3% | +220.2 | +19.7% |
| Feb 2025 on | Kelly on the model, 1.2x, not 1.3x | 219 | 215 | 46 | 56.3 | 54.3 | 752 | -99.5 | +105.2 | +14.0% | +73.5 | +9.8% |

Test 64 again, 10,000 replays of the same bets since February 2025, each dog winning with each judge's chance:

| stake | judge | bets | median units won | 5th percentile | 95th percentile | chance of being behind | median worst drawdown | 95th percentile worst drawdown | as a share of a 75-unit bank |
|---|---|---|---|---|---|---|---|---|---|
| the card's stake | BSP | 96 | +71.2 | +16.7 | +128.6 | 1.6% | 16.7 | 32.8 | 44% |
| the card's stake | BSP corrected | 96 | +64.7 | +11.0 | +122.0 | 2.4% | 17.5 | 34.7 | 46% |
| Kelly on the model | BSP | 96 | +166.2 | +22.4 | +318.3 | 2.7% | 50.6 | 97.5 | 130% |
| Kelly on the model | BSP corrected | 96 | +145.6 | +7.0 | +298.5 | 4.2% | 53.8 | 103.7 | 138% |
| one unit flat | BSP | 96 | +43.7 | +4.6 | +86.3 | 3.2% | 13.6 | 25.9 | 35% |
| one unit flat | BSP corrected | 96 | +38.5 | -0.0 | +81.5 | 5.0% | 14.3 | 27.6 | 37% |

What it shows:

- **The bets 1.2x adds are worth less than Test 63 said, and they have lost.** Since February 2025:
  - The corrected BSP rates them at +10.9% a unit on the card's stake and +9.8% on Kelly on the model. BSP said +14.5%
    and +14.0%.
  - Realised, they lost 14.1 units on the card's stake (12 winners against 18.5 expected by the corrected BSP), and
    99.5 units on Kelly on the model (46 against 54.3).
  - The shortfall is about 1.3 to 1.6 standard deviations, so it could be bad luck. But the corrected judge and the
    results both point the same way: the bets between 1.2x and 1.3x are thin.
  - On the card's stake those bets carry 22 of 146 units staked, because the card's Kelly gives them little. Moving to
    1.2x changes little on the card's stake either way.
- **The card at 1.3x holds up under the corrected judge.**
  - On its own stake: +65.0 units on 124 staked (+52.4% a unit), against BSP's +71.2 (+57.5%), and +68.9 realised.
  - Kelly on the model: +146.7 units on 365 staked (+40.2% a unit), against +166.4 (+45.6%), and +181.4 realised.
- **The replays move a little, and the stake question is unchanged.**
  - The card's stake: a median of +64.7 units over the 22 months, a 5th percentile of +11.0, and a 2.4% chance of being
    behind. Its 95th-percentile worst drawdown is 34.7 units, 46% of a 75-unit bank.
  - Kelly on the model: a median of +145.6 units, about two and a quarter times the card's. Its 5th percentile is +7.0
    and the chance of being behind is 4.2%. But its 95th-percentile worst drawdown is 103.7 units, 138% of a 75-unit
    bank. Ran at x75, it would lose the whole bank one time in twenty or more. If the founder wants more of Kelly on
    the model's growth, a smaller multiplier is the way to get it. Half the multiplier halves every unit figure.
  - One unit flat: a median of +38.5, a 5th percentile of 0.0, and a 5.0% chance of being behind.

What it means for the founder's two decisions:

- **The threshold.** Stay at 1.3x. By the corrected judge the bets 1.2x adds are worth about +10% a unit, against +52%
  for the card's own bets, and they have lost so far.
- **The stake.** The card's stake is the safe one: its worst likely drawdown is under half a 75-unit bank. Kelly on the
  model at the same multiplier is not safe at that bank size.
- **These are recommendations; the decisions are the founder's.** The card does not change.

## Test 78: where does the first-tip edge live? Mapped by the corrected BSP (16 Nov 2026, gh topaz run 43937688156, `topaz_round60.py`)

Tests 75 to 77 found that the card's edge since February 2025 is GRV's first tip priced long at TAB's open, and that
the fair judge of those bets is BSP corrected for its first-tip lean. This round maps that edge.

**The test, stated before the run.** The card's blend's 1,932 first-tip candidates from 1.1x, in the card's band, flat
at TAB's first price after TAB's deduction, on round 58's field, in 21 minutes.

- **The judge.** The corrected BSP's return per bet with its standard error in each half, beside the realised flat
  ROI.
- **The slices.** GRV's best bet, TAB's order, our odds, the edge, TAB's book, the hours from TAB's first price to the
  jump, track, box, grade, the field and the dog's starts.
- **The rule.** A slice is strong or weak only if it is two standard errors from all first-tip candidates in both
  halves. It is a map, not a rule.

| slice | value | candidates | corrected BSP per bet, to Jan 2025 | since Feb 2025 | realised flat ROI, to Jan 2025 | since Feb 2025 | the card's bets since Feb 2025 | verdict |
|---|---|---|---|---|---|---|---|---|
| all first tips | | 1,932 | +14.9% (1.5%) | +6.0% (1.6%) | +2.5% | +7.9% | 85 | |
| GRV's best bet | best bet | 668 | +9.5% (1.7%) | +7.0% (2.8%) | +11.3% | +15.8% | 40 |  |
| GRV's best bet | not | 1,264 | +17.4% (2.1%) | +5.5% (1.9%) | -1.6% | +3.2% | 45 |  |
| TAB's order | favourite | 614 | +14.3% (1.6%) | +8.0% (2.3%) | +25.2% | +4.4% | 9 |  |
| TAB's order | second | 554 | +11.5% (1.9%) | +7.0% (2.3%) | -9.7% | +15.0% | 18 |  |
| TAB's order | third or longer | 764 | +18.3% (3.8%) | +4.3% (2.9%) | -12.1% | +5.3% | 58 |  |
| our odds | 2 to 3 | 869 | +13.9% (1.4%) | +7.7% (1.8%) | +17.9% | +13.6% | 29 |  |
| our odds | 3 to 5 | 785 | +10.4% (1.7%) | +5.6% (2.4%) | -12.1% | +13.3% | 39 |  |
| our odds | 5 to 8 | 204 | +38.3% (13.3%) | +3.8% (7.0%) | +18.3% | -21.6% | 13 |  |
| our odds | 8 to 15 | 74 | +26.2% (13.6%) | +1.8% (9.7%) | -100.0% | -2.3% | 4 |  |
| the edge | 1.1 to 1.2 | 1,332 | +7.0% (1.2%) | +0.7% (1.5%) | -0.5% | +8.6% | 0 | weak |
| the edge | 1.2 to 1.3 | 401 | +21.1% (2.5%) | +7.7% (3.2%) | +6.5% | -12.4% | 0 |  |
| the edge | 1.3 to 1.5 | 173 | +35.4% (4.8%) | +28.5% (7.2%) | +7.9% | +53.1% | 72 | strong |
| the edge | 1.5 and over | 26 | +190.3% (76.8%) | +107.4% (46.2%) | +61.5% | -5.3% | 13 | strong |
| TAB's book at its first price | under 125% | 201 | +29.3% (6.2%) | +15.1% (5.3%) | +23.9% | +3.9% | 19 |  |
| TAB's book at its first price | 125 to 135% | 1,325 | +15.0% (1.8%) | +5.9% (2.1%) | -1.5% | +11.8% | 45 |  |
| TAB's book at its first price | 135 to 145% | 402 | +7.4% (2.8%) | +1.9% (2.7%) | +10.2% | +1.3% | 21 |  |
| TAB's book at its first price | 145% and over | 4 | -12.9% (19.2%) | -2.9% | -23.3% | -100.0% | 0 |  |
| hours from TAB's first price to the jump | under 6 | 270 | +9.6% (3.5%) | +2.5% (3.5%) | +7.8% | +4.3% | 10 |  |
| hours from TAB's first price to the jump | 6 to 12 | 916 | +12.6% (2.8%) | +5.6% (2.6%) | +4.8% | +12.1% | 50 |  |
| hours from TAB's first price to the jump | 12 to 24 | 589 | +16.9% (2.2%) | +4.1% (2.2%) | -7.2% | +5.1% | 20 |  |
| hours from TAB's first price to the jump | 24 and over | 157 | +25.4% (3.3%) | +39.3% (9.7%) | +11.9% | -8.5% | 5 | strong |
| track | GEL | 186 | +14.0% (3.1%) | +4.0% (4.1%) | -7.5% | +7.2% | 5 |  |
| track | WGL | 177 | +17.6% (3.7%) | +5.6% (5.1%) | +25.1% | -16.3% | 8 |  |
| track | WBL | 231 | +14.2% (2.8%) | +4.0% (3.4%) | +15.9% | +31.0% | 7 |  |
| track | BAL | 185 | +11.9% (3.6%) | +5.4% (5.1%) | -6.4% | +22.5% | 9 |  |
| track | BEN | 185 | +19.6% (4.5%) | +4.8% (4.2%) | +6.4% | +2.3% | 4 |  |
| track | HVL | 202 | +9.6% (3.5%) | +4.5% (4.4%) | -15.8% | +18.9% | 14 |  |
| track | SHP | 115 | +36.9% (21.2%) | +9.2% (6.3%) | -5.5% | +6.4% | 4 |  |
| track | SLE | 122 | -1.5% (3.2%) | +1.8% (5.8%) | -37.5% | -3.7% | 6 |  |
| track | HOR | 107 | +20.9% (4.3%) | +2.7% (6.0%) | +29.7% | +13.1% | 8 |  |
| track | MEP | 107 | +12.4% (7.7%) | +15.2% (11.6%) | +3.8% | -15.6% | 6 |  |
| track | other tracks | 315 | +14.7% (2.7%) | +8.6% (4.2%) | +6.0% | +9.4% | 14 |  |
| box | 1 | 319 | +12.6% (2.6%) | +7.2% (6.8%) | -7.3% | +11.8% | 9 |  |
| box | 2 | 293 | +18.4% (3.2%) | -0.4% (3.4%) | +18.6% | +32.7% | 15 |  |
| box | 3 | 171 | +24.7% (10.7%) | +1.6% (5.1%) | +0.1% | -2.8% | 7 |  |
| box | 4 | 255 | +9.8% (2.6%) | +5.3% (4.0%) | -2.7% | -24.6% | 9 |  |
| box | 5 | 167 | +12.6% (6.1%) | +11.4% (4.9%) | +10.3% | +8.3% | 10 |  |
| box | 6 | 208 | +16.4% (4.2%) | +6.3% (3.9%) | -7.8% | -19.5% | 8 |  |
| box | 7 | 219 | +14.3% (3.2%) | +10.5% (4.4%) | +18.2% | +29.6% | 11 |  |
| box | 8 | 300 | +13.0% (3.3%) | +6.4% (3.7%) | -3.4% | +18.6% | 16 |  |
| grade | grade 4 or better | 267 | +9.9% (3.1%) | +6.8% (3.5%) | -7.7% | -4.4% | 18 |  |
| grade | grade 5 | 924 | +13.7% (1.7%) | -1.4% (1.7%) | -2.9% | +11.0% | 32 |  |
| grade | grade 6, 7, novice | 375 | +10.9% (2.3%) | +4.1% (3.2%) | -0.9% | +23.1% | 19 |  |
| grade | maiden | 281 | +23.7% (6.5%) | +32.5% (8.8%) | +26.5% | -5.3% | 11 |  |
| grade | unknown | 85 | +26.4% (7.5%) | +23.6% (8.0%) | +10.8% | -1.7% | 5 |  |
| the field at the bet | 6 or fewer | 461 | +23.7% (5.4%) | +16.0% (3.9%) | +1.0% | +23.6% | 22 |  |
| the field at the bet | 7 | 711 | +10.8% (1.7%) | +1.0% (2.2%) | +2.5% | -1.2% | 32 | weak |
| the field at the bet | 8 | 760 | +14.0% (1.9%) | +3.6% (2.4%) | +3.3% | +5.7% | 31 |  |
| starts before the race | under 4 | 270 | +24.3% (7.9%) | +31.3% (7.4%) | +17.3% | +25.6% | 24 |  |
| starts before the race | 4 to 10 | 435 | +10.0% (2.1%) | +7.3% (2.9%) | +15.8% | -1.0% | 27 |  |
| starts before the race | 11 to 30 | 661 | +14.9% (2.1%) | +0.5% (2.2%) | -1.2% | +9.9% | 18 |  |
| starts before the race | 31 or more | 566 | +13.9% (2.0%) | -0.6% (2.2%) | -9.7% | +5.0% | 16 |  |

What it shows:

- **The only strong features in both halves are the edge itself and the races priced a day ahead.**
  - **The edge.** From 1.3 to 1.5 the first tips are worth +35.4% and +28.5% a bet by the corrected judge, and from 1.5
    up +190% and +107% (on 26 candidates). From 1.1 to 1.2 they are worth +7.0% and +0.7%, which is weak.
  - **Races priced a day ahead.** Races TAB first priced 24 hours or more before the jump are strong: +25.4% and
    +39.3% a bet. But they are 157 candidates in three and a half years and 5 of the card's bets since February 2025.
    Realised, they are +11.9% and -8.5%.
  - Both confirm what is known. The card's 1.3x line is where the first-tip value starts (Test 77), and the night-before
    market was the softest (Test 67), though it has almost gone.
- **One weak slice, probably chance.** First tips in a field of 7 are weak in both halves: +10.8% and +1.0%, against
  +14.9% and +6.0% for all. With about 50 slices in two halves, one weak pair by chance is no surprise. Fields of 6 or
  fewer lean the other way (+23.7% and +16.0%) without passing the rule.
- **Two leads that pass in one half only: young dogs and maidens.**
  - First tips with fewer than 4 starts are worth +24.3% and +31.3% a bet, and won +17.3% and +25.6% realised.
  - Maidens are worth +23.7% and +32.5%.
  - Both are strong since February 2025 and short of the bar before 2025. They are 24 and 11 of the card's bets since
    February 2025, so the card already takes them.
  - Test 74 points the same way: TAB's first book under-rates dogs with 4 to 10 starts and dogs under two years old.
- **Nothing else separates.** GRV's best bet or not, TAB's order, our odds, TAB's book, the track and the box are all
  within the noise in at least one half.

What it means: the card's first-tip bets are not hiding a sub-rule that does better. Their value rises with the edge,
and the card's 1.3x line already cuts at the right place. The young-dog and maiden lead is the one to watch on the
tracker, not one to bet on. The card does not change.

## Test 79: what does TAB's opening price get wrong? Every input, one at a time (17 Nov 2026, gh topaz run 43979155195, `topaz_round61.py`)

Founder: "We HAVE to be able to beat Victoria, I can guarantee you we have more knowlege than TAB", then "Do research,
you have all the information". Tests 71 to 74 checked TAB's calibration across a handful of groups. This round checks
it across every input ours has.

**The test, stated before the run.** Round 58's field: 25,130 races and 180,489 runners with nothing scratched after the
open and a BSP on every runner, from May 2023, in 18 minutes.

- **The cuts.** Each of the 117 inputs that vary within a race (of 188) is cut by the dog's order on it within its
  race and by the fifth of all runners it falls in. An input with five values or fewer is cut by its values.
  That makes 219 cuts and 1,100 cells.
- **The forecasts.** In each cell, the A/E and z in each half for four of them: TAB's first book after its
  favourite-longshot bias, the card's blend, the blend with Isolynx, and the corrected BSP.
- **The rule.** A cell counts for a forecast only with |z| of 2 or more in both halves and the same sign. About one per
  forecast would pass by chance.
- **The first tips.** The same scan inside GRV's first tips, each input still cut on the whole field.

**How many cells each forecast gets wrong in both halves:**

| forecast | every runner | inside GRV's first tips |
|---|---|---|
| TAB's first book after its favourite bias | 71 | 216 |
| the card's blend | 74 | 193 |
| the blend with Isolynx | 35 | 197 |
| BSP corrected | 3 | 2 |

Inside the first tips most cells pass simply because the group itself is mispriced: TAB under-rates every first tip by 3
to 7%, and the blends over-rate every first tip by 4 to 6%. The counts there say little; the tables below say more.

Some inputs, so the tables can be read:

- **Ratings and form:**
  - `grv_rating`: GRV's rating.
  - `elo` and `margin_elo`: our Elo ratings.
  - `time_rating_last`, `_mean5`, `_best5`, `_ewm` and `_shrunk`: time ratings at the last start, over the last 5,
    the best of the last 5, a weighted average, and shrunk toward the grade.
  - `form_trend`: the last time rating against its 5-run mean.
  - `finish_mean5` and `last5_mean`: average finishing place over the last 5; higher is worse.
- **The dog's earlier prices:** `mkt_lsp_mean5` and `mkt_prev_lsp`: its starting prices over its last 5 runs and its
  last run, as logs; lower is a shorter price.
- **Isolynx tracking:**
  - `iso_max_speed_last`, `iso_last100_last`, `iso_v100_last` and `iso_t100/t50_*`: speeds and section times from its
    tracked runs, the last one or the mean of three.
  - `chk_*`: checks, meaning interference in a run.
- **Early speed:** `p_lead` and `lead_rank`: our chance of the dog leading, and its order on that.
- **Breeding and the trainer:** `dam_id_*` and `sire_id_*`: the dam's and sire's other runners' records.
  `trainer_id_*`: the trainer's win and place rates.
- **GRV's tip:** `tip_rank`: 0 untipped, 1 the first tip.

**Where TAB's first price is wrong, every runner** (the first 25 by the smaller |z|; A/E (z), May 2023 to January 2025 /
since February 2025; over 1 wins more than it says. A cell where every forecast has 0 winners, `weight` missing, is
108 dogs with no weigh-in that never won, which is a data point and not a lean, and is left out of all the tables):

| input | cut | value | runners | TAB after its favourite bias | the card's blend | blend with Isolynx | BSP corrected |
|---|---|---|---|---|---|---|---|
| tip_rank | value | 0 | 80,444 | 0.924 (-4.4) / 0.904 (-5.4) | 1.050 (+2.7) / 1.030 (+1.5) | 1.048 (+2.6) / 1.030 (+1.6) | 0.993 (-0.4) / 1.011 (+0.6) |
| iso_max_speed_last | order in the race | highest in the race | 23,648 | 1.079 (+4.5) / 1.067 (+3.8) | 1.056 (+3.3) / 1.050 (+2.9) | 1.025 (+1.5) / 1.029 (+1.7) | 1.025 (+1.5) / 1.020 (+1.2) |
| iso_last100_last | fifth of all runners | fifth 5 | 22,608 | 1.076 (+3.8) / 1.068 (+3.4) | 1.069 (+3.5) / 1.057 (+3.0) | 1.044 (+2.3) / 1.041 (+2.2) | 1.039 (+2.1) / 1.031 (+1.7) |
| dam_id_won_365D | order in the race | highest in the race | 25,920 | 1.049 (+3.3) / 1.056 (+3.5) | 1.003 (+0.2) / 1.015 (+0.9) | 1.004 (+0.3) / 1.015 (+0.9) | 1.011 (+0.8) / 1.014 (+0.9) |
| form_trend | order in the race | highest in the race | 25,448 | 1.058 (+3.2) / 1.080 (+4.1) | 1.033 (+1.9) / 1.051 (+2.7) | 1.033 (+1.9) / 1.051 (+2.7) | 1.028 (+1.6) / 1.041 (+2.2) |
| time_rating_last | order in the race | highest in the race | 25,134 | 1.046 (+3.1) / 1.057 (+3.5) | 0.990 (-0.7) / 1.000 (+0.0) | 0.989 (-0.8) / 1.000 (-0.0) | 1.007 (+0.5) / 1.011 (+0.7) |
| time_rating_last_trk | order in the race | highest in the race | 25,134 | 1.046 (+3.1) / 1.057 (+3.5) | 0.990 (-0.7) / 1.000 (+0.0) | 0.989 (-0.8) / 1.000 (-0.0) | 1.007 (+0.5) / 1.011 (+0.7) |
| iso_last100_last | order in the race | highest in the race | 24,301 | 1.075 (+4.0) / 1.060 (+3.1) | 1.069 (+3.7) / 1.050 (+2.6) | 1.034 (+1.8) / 1.032 (+1.7) | 1.030 (+1.6) / 1.019 (+1.0) |
| grv_rating | order in the race | highest in the race | 28,523 | 1.048 (+3.7) / 1.041 (+3.0) | 0.978 (-1.8) / 0.992 (-0.6) | 0.977 (-1.9) / 0.990 (-0.8) | 0.986 (-1.1) / 1.015 (+1.2) |
| dog_type_surprise | order in the race | highest in the race | 24,963 | 1.062 (+3.4) / 1.059 (+3.0) | 1.043 (+2.4) / 1.025 (+1.3) | 1.043 (+2.4) / 1.025 (+1.3) | 1.044 (+2.5) / 1.020 (+1.1) |
| margin_elo | order in the race | 4th or lower | 103,795 | 0.958 (-3.4) / 0.960 (-3.0) | 1.025 (+2.0) / 1.017 (+1.2) | 1.026 (+2.1) / 1.018 (+1.3) | 1.026 (+2.1) / 1.010 (+0.8) |
| age_days | fifth of all runners | fifth 1 | 36,125 | 1.057 (+4.1) / 1.046 (+2.9) | 1.029 (+2.2) / 1.024 (+1.6) | 1.032 (+2.4) / 1.025 (+1.6) | 1.026 (+1.9) / 1.023 (+1.5) |
| iso_max_speed_m3 | order in the race | highest in the race | 23,595 | 1.080 (+4.8) / 1.049 (+2.9) | 1.055 (+3.4) / 1.030 (+1.8) | 1.021 (+1.3) / 1.007 (+0.4) | 1.024 (+1.5) / 1.002 (+0.1) |
| elo | order in the race | 4th or lower | 103,771 | 0.958 (-3.5) / 0.963 (-2.8) | 1.022 (+1.7) / 1.019 (+1.4) | 1.023 (+1.8) / 1.020 (+1.5) | 1.023 (+1.9) / 1.012 (+0.9) |
| trainer_id_place_28D | fifth of all runners | fifth 5 | 34,833 | 0.921 (-3.9) / 0.934 (-2.8) | 0.970 (-1.5) / 0.986 (-0.6) | 0.968 (-1.5) / 0.985 (-0.6) | 0.967 (-1.6) / 0.987 (-0.6) |
| dam_id_won_91D | fifth of all runners | fifth 5 | 35,592 | 1.037 (+2.8) / 1.055 (+3.6) | 1.007 (+0.6) / 1.024 (+1.6) | 1.008 (+0.6) / 1.024 (+1.6) | 1.018 (+1.4) / 1.023 (+1.6) |
| lead_rank | fifth of all runners | fifth 5 | 30,797 | 0.873 (-4.4) / 0.911 (-2.8) | 0.990 (-0.3) / 1.005 (+0.2) | 0.993 (-0.2) / 1.011 (+0.3) | 1.006 (+0.2) / 1.022 (+0.6) |
| iso_v100_last | order in the race | highest in the race | 23,643 | 1.068 (+3.9) / 1.049 (+2.8) | 1.047 (+2.8) / 1.034 (+1.9) | 1.019 (+1.1) / 1.013 (+0.8) | 1.022 (+1.3) / 1.003 (+0.2) |
| dam_id_won_91D | order in the race | highest in the race | 26,634 | 1.041 (+2.7) / 1.061 (+3.6) | 1.006 (+0.4) / 1.024 (+1.5) | 1.007 (+0.4) / 1.024 (+1.5) | 1.018 (+1.3) / 1.020 (+1.2) |
| iso_t100_m3 | order in the race | highest in the race | 23,778 | 1.115 (+6.8) / 1.047 (+2.7) | 1.092 (+5.5) / 1.032 (+1.8) | 1.056 (+3.5) / 1.007 (+0.4) | 1.052 (+3.2) / 1.002 (+0.1) |
| elo | fifth of all runners | fifth 1 | 36,098 | 0.921 (-3.2) / 0.933 (-2.7) | 1.031 (+1.2) / 1.020 (+0.7) | 1.031 (+1.2) / 1.022 (+0.8) | 1.043 (+1.7) / 1.018 (+0.7) |
| tip_rank | value | 1 | 25,089 | 1.031 (+2.7) / 1.066 (+5.0) | 0.943 (-5.2) / 0.962 (-3.1) | 0.944 (-5.1) / 0.961 (-3.2) | 1.002 (+0.2) / 0.998 (-0.1) |
| tip_top | value | 1 | 25,089 | 1.031 (+2.7) / 1.066 (+5.0) | 0.943 (-5.2) / 0.962 (-3.1) | 0.944 (-5.1) / 0.961 (-3.2) | 1.002 (+0.2) / 0.998 (-0.1) |
| lead_rank | fifth of all runners | fifth 4 | 24,103 | 0.854 (-5.3) / 0.924 (-2.5) | 0.933 (-2.3) / 0.992 (-0.3) | 0.934 (-2.3) / 0.994 (-0.2) | 0.928 (-2.5) / 0.978 (-0.7) |
| chk_rate5 | fifth of all runners | fifth 3 | 42,415 | 1.048 (+3.4) / 1.045 (+2.5) | 1.049 (+3.4) / 1.056 (+3.2) | 1.035 (+2.5) / 1.043 (+2.5) | 1.022 (+1.6) / 1.030 (+1.7) |

**Where the card's blend is wrong, every runner** (the first 25):

| input | cut | value | runners | TAB after its favourite bias | the card's blend | blend with Isolynx | BSP corrected |
|---|---|---|---|---|---|---|---|
| mkt_lsp_mean5 | fifth of all runners | fifth 1 | 34,684 | 0.998 (-0.1) / 0.983 (-1.3) | 0.961 (-3.3) / 0.955 (-3.4) | 0.962 (-3.2) / 0.955 (-3.4) | 0.984 (-1.3) / 0.980 (-1.5) |
| finish_mean5 | order in the race | highest in the race | 27,717 | 1.032 (+1.2) / 1.013 (+0.5) | 1.101 (+3.8) / 1.087 (+3.3) | 1.101 (+3.8) / 1.087 (+3.3) | 1.031 (+1.2) / 1.057 (+2.2) |
| chk_rate5 | fifth of all runners | fifth 3 | 42,415 | 1.048 (+3.4) / 1.045 (+2.5) | 1.049 (+3.4) / 1.056 (+3.2) | 1.035 (+2.5) / 1.043 (+2.5) | 1.022 (+1.6) / 1.030 (+1.7) |
| time_rating_shrunk | order in the race | highest in the race | 25,635 | 1.016 (+1.1) / 1.006 (+0.4) | 0.955 (-3.4) / 0.956 (-3.1) | 0.954 (-3.5) / 0.955 (-3.2) | 0.975 (-1.9) / 0.981 (-1.3) |
| tip_rank | value | 1 | 25,089 | 1.031 (+2.7) / 1.066 (+5.0) | 0.943 (-5.2) / 0.962 (-3.1) | 0.944 (-5.1) / 0.961 (-3.2) | 1.002 (+0.2) / 0.998 (-0.1) |
| tip_top | value | 1 | 25,089 | 1.031 (+2.7) / 1.066 (+5.0) | 0.943 (-5.2) / 0.962 (-3.1) | 0.944 (-5.1) / 0.961 (-3.2) | 1.002 (+0.2) / 0.998 (-0.1) |
| last5_mean | fifth of all runners | fifth 5 | 32,552 | 1.037 (+1.7) / 1.021 (+0.9) | 1.086 (+3.8) / 1.075 (+3.1) | 1.085 (+3.7) / 1.076 (+3.1) | 1.023 (+1.0) / 1.048 (+2.0) |
| mkt_prev_lsp | fifth of all runners | fifth 4 | 35,872 | 1.037 (+1.8) / 1.056 (+2.7) | 1.061 (+3.1) / 1.082 (+3.9) | 1.060 (+3.0) / 1.081 (+3.8) | 1.033 (+1.7) / 1.057 (+2.8) |
| mkt_prev_lsp | order in the race | 2nd | 25,455 | 1.039 (+1.6) / 1.054 (+2.1) | 1.075 (+3.0) / 1.093 (+3.5) | 1.073 (+2.9) / 1.090 (+3.4) | 1.040 (+1.7) / 1.061 (+2.3) |
| iso_last100_last | fifth of all runners | fifth 5 | 22,608 | 1.076 (+3.8) / 1.068 (+3.4) | 1.069 (+3.5) / 1.057 (+3.0) | 1.044 (+2.3) / 1.041 (+2.2) | 1.039 (+2.1) / 1.031 (+1.7) |
| mkt_lsp_mean5 | order in the race | 2nd | 25,009 | 1.034 (+1.3) / 1.037 (+1.3) | 1.090 (+3.3) / 1.084 (+2.9) | 1.087 (+3.2) / 1.083 (+2.9) | 1.054 (+2.1) / 1.042 (+1.5) |
| iso_max_speed_last | order in the race | highest in the race | 23,648 | 1.079 (+4.5) / 1.067 (+3.8) | 1.056 (+3.3) / 1.050 (+2.9) | 1.025 (+1.5) / 1.029 (+1.7) | 1.025 (+1.5) / 1.020 (+1.2) |
| finish_mean5 | fifth of all runners | fifth 5 | 33,758 | 1.021 (+1.0) / 1.008 (+0.3) | 1.074 (+3.3) / 1.068 (+2.8) | 1.074 (+3.3) / 1.069 (+2.8) | 1.018 (+0.8) / 1.047 (+2.0) |
| time_rating_shrunk | order in the race | 4th or lower | 103,708 | 0.984 (-1.4) / 1.005 (+0.3) | 1.035 (+2.8) / 1.047 (+3.6) | 1.036 (+2.9) / 1.048 (+3.6) | 1.013 (+1.1) / 1.025 (+1.9) |
| time_rating_mean5 | order in the race | highest in the race | 25,125 | 1.018 (+1.3) / 1.013 (+0.8) | 0.959 (-3.1) / 0.960 (-2.8) | 0.958 (-3.2) / 0.959 (-2.9) | 0.978 (-1.7) / 0.987 (-0.9) |
| time_rating_mean5_trk | order in the race | highest in the race | 25,125 | 1.018 (+1.3) / 1.013 (+0.8) | 0.959 (-3.1) / 0.960 (-2.8) | 0.958 (-3.2) / 0.959 (-2.9) | 0.978 (-1.7) / 0.987 (-0.9) |
| style_late | fifth of all runners | fifth 5 | 34,668 | 1.019 (+0.9) / 1.012 (+0.5) | 1.082 (+3.7) / 1.065 (+2.7) | 1.080 (+3.6) / 1.062 (+2.6) | 1.065 (+3.0) / 1.037 (+1.6) |
| time_rating_mean5_trk | order in the race | 4th or lower | 100,649 | 0.985 (-1.2) / 0.993 (-0.5) | 1.035 (+2.8) / 1.036 (+2.7) | 1.037 (+2.9) / 1.037 (+2.8) | 1.014 (+1.2) / 1.015 (+1.2) |
| time_rating_mean5 | order in the race | 4th or lower | 100,649 | 0.985 (-1.2) / 0.993 (-0.5) | 1.035 (+2.8) / 1.036 (+2.7) | 1.037 (+2.9) / 1.037 (+2.8) | 1.014 (+1.2) / 1.015 (+1.2) |
| last5_mean | order in the race | highest in the race | 28,608 | 1.040 (+1.6) / 1.008 (+0.3) | 1.101 (+3.9) / 1.069 (+2.7) | 1.099 (+3.8) / 1.068 (+2.6) | 1.026 (+1.1) / 1.035 (+1.4) |
| iso_last100_last | order in the race | highest in the race | 24,301 | 1.075 (+4.0) / 1.060 (+3.1) | 1.069 (+3.7) / 1.050 (+2.6) | 1.034 (+1.8) / 1.032 (+1.7) | 1.030 (+1.6) / 1.019 (+1.0) |
| time_rating_mean5 | fifth of all runners | fifth 1 | 35,162 | 0.998 (-0.1) / 1.012 (+0.5) | 1.054 (+2.5) / 1.063 (+2.6) | 1.056 (+2.6) / 1.064 (+2.6) | 1.025 (+1.2) / 1.036 (+1.6) |
| time_rating_mean5_trk | fifth of all runners | fifth 1 | 35,162 | 0.998 (-0.1) / 1.009 (+0.4) | 1.054 (+2.5) / 1.061 (+2.5) | 1.056 (+2.6) / 1.061 (+2.5) | 1.025 (+1.2) / 1.034 (+1.5) |
| mkt_lsp_mean5 | order in the race | 4th or lower | 98,491 | 0.995 (-0.6) / 0.992 (-0.9) | 0.975 (-2.9) / 0.977 (-2.5) | 0.975 (-2.9) / 0.978 (-2.4) | 0.986 (-1.6) / 0.990 (-1.1) |
| time_rating_band | order in the race | highest in the race | 25,113 | 1.041 (+3.1) / 1.022 (+1.5) | 0.970 (-2.3) / 0.966 (-2.5) | 0.970 (-2.4) / 0.965 (-2.6) | 0.982 (-1.4) / 0.992 (-0.6) |

**Where both are wrong the same way, every runner:**

| input | cut | value | runners | TAB after its favourite bias | the card's blend | blend with Isolynx | BSP corrected |
|---|---|---|---|---|---|---|---|
| chk_rate5 | fifth of all runners | fifth 3 | 42,415 | 1.048 (+3.4) / 1.045 (+2.5) | 1.049 (+3.4) / 1.056 (+3.2) | 1.035 (+2.5) / 1.043 (+2.5) | 1.022 (+1.6) / 1.030 (+1.7) |
| iso_last100_last | fifth of all runners | fifth 5 | 22,608 | 1.076 (+3.8) / 1.068 (+3.4) | 1.069 (+3.5) / 1.057 (+3.0) | 1.044 (+2.3) / 1.041 (+2.2) | 1.039 (+2.1) / 1.031 (+1.7) |
| iso_max_speed_last | order in the race | highest in the race | 23,648 | 1.079 (+4.5) / 1.067 (+3.8) | 1.056 (+3.3) / 1.050 (+2.9) | 1.025 (+1.5) / 1.029 (+1.7) | 1.025 (+1.5) / 1.020 (+1.2) |
| iso_last100_last | order in the race | highest in the race | 24,301 | 1.075 (+4.0) / 1.060 (+3.1) | 1.069 (+3.7) / 1.050 (+2.6) | 1.034 (+1.8) / 1.032 (+1.7) | 1.030 (+1.6) / 1.019 (+1.0) |
| iso_max_speed_m3 | order in the race | 2nd | 21,503 | 1.050 (+2.5) / 1.045 (+2.2) | 1.047 (+2.3) / 1.042 (+2.1) | 1.026 (+1.3) / 1.028 (+1.4) | 1.024 (+1.2) / 1.022 (+1.1) |

**Inside GRV's first tips: where TAB is wrong** (the first 15):

| input | cut | value | runners | TAB after its favourite bias | the card's blend | blend with Isolynx | BSP corrected |
|---|---|---|---|---|---|---|---|
| iso_v100_last | order in the race | highest in the race | 5,111 | 1.108 (+4.4) / 1.108 (+4.2) | 1.015 (+0.7) / 1.008 (+0.3) | 0.997 (-0.2) / 0.992 (-0.3) | 1.051 (+2.2) / 1.009 (+0.4) |
| lead_rank | fifth of all runners | fifth 1 | 15,632 | 1.061 (+4.4) / 1.063 (+4.1) | 0.963 (-2.9) / 0.959 (-2.9) | 0.963 (-2.9) / 0.957 (-3.1) | 1.014 (+1.1) / 0.990 (-0.7) |
| dam_id_place_91D | fifth of all runners | fifth 1 | 7,853 | 1.073 (+4.0) / 1.122 (+5.7) | 0.976 (-1.5) / 1.011 (+0.5) | 0.975 (-1.5) / 1.009 (+0.5) | 1.030 (+1.7) / 1.036 (+1.8) |
| iso_max_speed_last | order in the race | highest in the race | 5,215 | 1.096 (+4.0) / 1.125 (+5.0) | 1.003 (+0.1) / 1.024 (+1.0) | 0.984 (-0.7) / 1.009 (+0.4) | 1.037 (+1.6) / 1.028 (+1.2) |
| iso_max_speed_m3 | order in the race | highest in the race | 5,669 | 1.088 (+3.9) / 1.099 (+4.2) | 0.999 (-0.1) / 1.003 (+0.1) | 0.978 (-1.1) / 0.987 (-0.6) | 1.026 (+1.2) / 1.010 (+0.5) |
| iso_t100_m3 | order in the race | highest in the race | 5,421 | 1.119 (+5.0) / 1.095 (+3.8) | 1.027 (+1.2) / 0.996 (-0.2) | 1.006 (+0.3) / 0.978 (-1.0) | 1.056 (+2.5) / 1.005 (+0.2) |
| iso_t100_last | fifth of all runners | fifth 5 | 5,000 | 1.091 (+3.8) / 1.115 (+4.5) | 1.000 (+0.0) / 1.015 (+0.6) | 0.986 (-0.6) / 1.001 (+0.1) | 1.041 (+1.8) / 1.029 (+1.2) |
| time_rating_last | fifth of all runners | fifth 5 | 8,157 | 1.069 (+3.8) / 1.121 (+5.8) | 0.968 (-1.9) / 1.005 (+0.2) | 0.968 (-1.9) / 1.004 (+0.2) | 1.021 (+1.2) / 1.040 (+2.1) |
| time_rating_last_trk | fifth of all runners | fifth 5 | 8,157 | 1.069 (+3.8) / 1.121 (+5.8) | 0.968 (-1.9) / 1.005 (+0.2) | 0.968 (-1.9) / 1.004 (+0.2) | 1.021 (+1.2) / 1.040 (+2.1) |
| trainer_id_place_91D | order in the race | 4th or lower | 18,234 | 1.049 (+3.7) / 1.072 (+4.9) | 0.955 (-3.7) / 0.966 (-2.5) | 0.956 (-3.6) / 0.965 (-2.5) | 1.014 (+1.1) / 1.001 (+0.1) |
| time_rating_best5 | fifth of all runners | fifth 5 | 9,310 | 1.062 (+3.7) / 1.097 (+5.0) | 0.971 (-1.8) / 0.986 (-0.8) | 0.970 (-2.0) / 0.984 (-0.9) | 1.027 (+1.7) / 1.017 (+1.0) |
| grv_rating | fifth of all runners | fifth 5 | 11,062 | 1.057 (+3.6) / 1.074 (+4.3) | 0.954 (-3.2) / 0.971 (-1.8) | 0.953 (-3.3) / 0.969 (-2.0) | 1.002 (+0.1) / 1.015 (+0.9) |
| time_rating_ewm | order in the race | highest in the race | 9,089 | 1.076 (+4.5) / 1.068 (+3.6) | 0.972 (-1.8) / 0.961 (-2.2) | 0.972 (-1.8) / 0.960 (-2.3) | 1.024 (+1.5) / 1.000 (-0.0) |
| map_speed_rank | fifth of all runners | fifth 1 | 10,676 | 1.063 (+3.7) / 1.067 (+3.6) | 0.968 (-2.0) / 0.964 (-2.1) | 0.968 (-2.0) / 0.963 (-2.2) | 1.020 (+1.2) / 1.004 (+0.2) |
| time_rating_best5_trk | fifth of all runners | fifth 5 | 9,308 | 1.061 (+3.6) / 1.097 (+5.0) | 0.970 (-1.9) / 0.986 (-0.8) | 0.968 (-2.0) / 0.985 (-0.8) | 1.026 (+1.6) / 1.018 (+1.0) |

**Inside GRV's first tips: where the card's blend is wrong** (the first 12. The 9,176 first tips with no tracked run
appear in about 30 cells, one per Isolynx input; one is shown):

| input | cut | value | runners | TAB after its favourite bias | the card's blend | blend with Isolynx | BSP corrected |
|---|---|---|---|---|---|---|---|
| iso_t100_last | fifth of all runners | missing | 9,176 | 0.998 (-0.1) / 1.018 (+0.8) | 0.912 (-5.1) / 0.916 (-3.8) | 0.925 (-4.3) / 0.923 (-3.4) | 0.988 (-0.7) / 0.966 (-1.5) |
| form_trend | order in the race | 4th or lower | 11,409 | 1.006 (+0.3) / 1.031 (+1.6) | 0.927 (-4.4) / 0.932 (-3.7) | 0.927 (-4.4) / 0.931 (-3.8) | 0.988 (-0.7) / 0.977 (-1.3) |
| mkt_lsp_mean5 | order in the race | 4th or lower | 19,216 | 1.025 (+2.0) / 1.050 (+3.5) | 0.938 (-5.1) / 0.951 (-3.7) | 0.939 (-5.1) / 0.950 (-3.8) | 1.000 (-0.0) / 0.994 (-0.5) |
| mkt_prev_lsp | order in the race | 4th or lower | 18,304 | 1.019 (+1.4) / 1.050 (+3.3) | 0.933 (-5.4) / 0.950 (-3.6) | 0.934 (-5.4) / 0.949 (-3.7) | 0.995 (-0.4) / 0.993 (-0.5) |
| runs_track | order in the race | 4th or lower | 15,577 | 1.029 (+2.0) / 1.051 (+3.1) | 0.941 (-4.3) / 0.947 (-3.6) | 0.942 (-4.3) / 0.946 (-3.6) | 1.002 (+0.1) / 0.984 (-1.1) |
| pv_HERE | value | 0 | 20,120 | 1.027 (+2.1) / 1.054 (+3.7) | 0.940 (-5.0) / 0.952 (-3.6) | 0.940 (-4.9) / 0.950 (-3.7) | 0.999 (-0.0) / 0.988 (-0.8) |
| pv_LAST | value | 0 | 20,241 | 1.021 (+1.6) / 1.054 (+3.6) | 0.935 (-5.4) / 0.952 (-3.5) | 0.935 (-5.4) / 0.951 (-3.6) | 0.995 (-0.4) / 0.991 (-0.6) |
| jump_Medium | order in the race | 4th or lower | 12,602 | 1.033 (+2.0) / 1.020 (+1.1) | 0.946 (-3.5) / 0.923 (-4.5) | 0.947 (-3.4) / 0.922 (-4.6) | 1.005 (+0.3) / 0.962 (-2.2) |
| split_rating_last | fifth of all runners | fifth 1 | 3,097 | 0.953 (-1.4) / 0.957 (-1.0) | 0.886 (-3.6) / 0.863 (-3.5) | 0.885 (-3.6) / 0.864 (-3.4) | 0.950 (-1.5) / 0.902 (-2.5) |
| last5_mean | order in the race | 4th or lower | 17,946 | 1.032 (+2.4) / 1.054 (+3.5) | 0.943 (-4.6) / 0.951 (-3.5) | 0.943 (-4.5) / 0.950 (-3.5) | 1.007 (+0.5) / 0.994 (-0.4) |

What it shows:

- **The founder is right: ours knows more than TAB's opening price, and the card already uses most of it.**
  - TAB's first price is wrong in 71 cells in both halves. The card's blend shares only five, and all five are Isolynx
    inputs (four speeds and a check rate); the blend with Isolynx halves those.
  - It under-rates GRV's top-rated dog (1.048, 1.041), the dog with the best last time rating (1.046, 1.057), the
    dog whose form is improving most (1.058, 1.080), the youngest fifth (1.057, 1.046), the dog with the best record
    among its dam's other runners (1.049, 1.056), and the dog with the best Isolynx top speed (1.079, 1.067).
  - It over-rates untipped dogs (0.924, 0.904), dogs low in the Elo order (0.958, 0.960), dogs our lead model gives
    little chance of leading (0.850, 0.930 for the lowest fifth), and the trainers placing most in the last 28 days
    (0.921, 0.934).
  - On almost every one of these the card's blend is within a few points of 1.
  - Inside GRV's first tips, TAB's misses are larger: 1.07 to 1.13 for a first tip that also has the best Isolynx
    speed, the best last time rating or the best dam's record. The card's blend is about right on those (0.97 to
    1.02).
  - This is the card's edge: TAB's opening price leaves out public form, and GRV's first tip is where several of its
    misses stack on one dog.
- **The card's blend has as many errors of its own, in places where TAB is right.** It is wrong in 74 cells:
  - **Too much faith in a dog's recent ratings and past market support.** The dog with the best shrunk time rating wins
    0.955 and 0.956 of what the blend says. The best 5-run time rating wins 0.959 and 0.960. The shortest earlier
    starting prices (the lowest fifth of `mkt_lsp_mean5`) win 0.961 and 0.955. TAB is at 0.98 to 1.02 on all three.
  - **Too little for dogs with poor recent finishes and late runners.** The worst average finish wins 1.101 and 1.087 of
    what it says. The worst `last5_mean` wins 1.086 and 1.075, and the late runners' top fifth 1.082 and 1.065. TAB is at
    1.01 to 1.04.
  - **Inside the first tips, the biggest error is the 9,176 first tips with no tracked run.** The blend gives them 9%
    too much (0.912, 0.916, z -5.1 and -3.8), and TAB is right on them (0.998, 1.018). The same holds for first tips
    whose earlier prices were longer than their rivals' (0.938, 0.951), those whose form is falling (0.927, 0.932), and
    those with few runs at the track (0.941, 0.947).
  - Each of these is a false edge. When the card bets, it cannot tell a dog TAB has wrong from one ours has wrong.
- **BSP corrected is right almost everywhere:** 3 cells of 1,100, which is chance. The closing market knows all of
  this. The card does not need to know more than the closing market, only more than TAB's opening price, which it does.

What it means: we know more than TAB's opening price, and the card's bets are made of that knowledge. What keeps the
card to four or five bets a month at +40% is ours' own errors, which are as many as TAB's.
- **Why those errors matter.** They put dogs over the 1.3x line that should not be there, and they make the card
  demand a large edge before it trusts one.
- **The fix.** Remove ours' errors, so a real disagreement with TAB can be trusted at a smaller size.
- **The tool for it** is Test 59's correction, a model that learns only where the blend is wrong, now started from the
  blend with Isolynx and judged by the corrected BSP.

**Next:** that correction, on the winners and on the corrected BSP, walked forward from November 2024. It is judged by
how many of these cells it still gets wrong, by the card's rule, and at the same numbers of bets (round 62, running).

## Test 80: the blend corrected for its own mistakes (17 Nov 2026, gh topaz run 43982699119, `topaz_round62.py`)

Founder: "All I care about is winning", then "find more winning bets - mate need way more than this for amount of bets".

Test 79 found the card's blend wrong in 74 cells where TAB's first price is right. Those errors put false edges on the
card, so it has to wait for a 30% gap before it trusts one. This round takes Test 59's correction, a race softmax that
starts from a blend and learns only where that blend is wrong, and starts it from the blend with Isolynx.

**The test, stated before the run.**

- **The two labels.**
  - The winners.
  - BSP corrected for its first-tip and weight leans. The correction's factors are fitted on May 2023 to January 2025:
    power 1.034, first tip x0.912, up 0.5 kg or more x0.925.
- **Walked forward exactly as Test 59.** Refitted every two months from November 2024 on the races before. The number
  of rounds is chosen on the three months before each refit, so nothing it prices has been seen.
- **The judges, from February 2025.** Log loss; how many of Test 79's cells each forecast still gets wrong in both halves
  (here February 2025 to January 2026, and since February 2026); the card's rule; BSP's verdict by the corrected BSP;
  and the same numbers of bets.

The corrections took 56 minutes (the run log has every refit). On BSP corrected they kept 725 to 1,200 rounds at each
of the 13 refits, and on the winners 75 to 625. The inputs each leaned on most:

- track 4.2%, mkt_lsp_mean5_rel 3.0%, lp_ours 2.8%, mkt_lsp_mean5 2.3%, chk_dip_last 1.9%, weight_change 1.8%, map_left_speed 1.7%, p_lead_rel 1.5%, mkt_prev_lsp 1.5%, mkt_prev_lsp_rel 1.5%, finish_mean5_rel 1.4%, age_days 1.4% (on the winners)
- lp_ours 7.1%, gap 5.8%, tip_top 4.7%, lp_tab 3.7%, tip_rank 3.6%, track 3.5%, last5_mean_rel 2.9%, grade_prior 2.8%, mkt_lsp_mean5_rel 2.4%, box 2.4%, weight_change 1.6%, trainer_rate 1.5% (on BSP corrected)

Log loss on the winners (lower is better):

| period | races | TAB's first book | the card's blend | blend with Isolynx | with Isolynx, corrected on the winners | with Isolynx, corrected on BSP corrected | BSP |
|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | 6,083 | 1.5901 | 1.5666 | 1.5636 | 1.5610 | 1.5586 | 1.5108 |
| Feb 2026 on | 5,510 | 1.5926 | 1.5708 | 1.5686 | 1.5642 | 1.5615 | 1.5017 |
| Feb 2025 on | 11,593 | 1.5913 | 1.5686 | 1.5659 | 1.5625 | 1.5600 | 1.5065 |

**How many of the 1,100 cells of every input each still gets wrong in both halves, since February 2025:** TAB after its
favourite bias 14, the card's blend 7, the blend with Isolynx 5, either correction 0, and BSP corrected 0.

The card's rule at 1.3x, at TAB's first price after TAB's deduction:

| period | blend | bets | winners | A/E vs the price taken | z | flat ROI | Kelly ROI | units won | months in profit | BSP under the price paid | mean log(price paid / BSP) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | the card's blend | 57 | 18 | 1.620 | +2.4 | +33.5% | +62.0% | +44 | 8 of 12 | 64.9% | +0.278 |
| Feb 2025 to Jan 2026 | blend with Isolynx | 45 | 14 | 1.563 | +1.9 | +35.1% | +46.5% | +29 | 7 of 12 | 68.9% | +0.348 |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on the winners | 110 | 28 | 1.416 | +2.1 | +41.5% | +13.9% | +18 | 7 of 12 | 51.8% | +0.109 |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on BSP corrected | 157 | 27 | 1.181 | +1.0 | +18.6% | +22.2% | +44 | 7 of 12 | 57.4% | +0.111 |
| Feb 2026 on | the card's blend | 41 | 14 | 1.740 | +2.4 | +65.9% | +66.3% | +39 | 8 of 10 | 56.4% | +0.102 |
| Feb 2026 on | blend with Isolynx | 47 | 17 | 1.876 | +3.0 | +90.4% | +108.6% | +68 | 7 of 10 | 61.4% | +0.102 |
| Feb 2026 on | with Isolynx, corrected on the winners | 90 | 27 | 1.794 | +3.4 | +61.3% | +66.0% | +68 | 8 of 10 | 56.0% | +0.088 |
| Feb 2026 on | with Isolynx, corrected on BSP corrected | 118 | 24 | 1.426 | +1.9 | +13.2% | +49.0% | +68 | 5 of 10 | 54.5% | +0.102 |
| Feb 2025 on | the card's blend | 98 | 32 | 1.670 | +3.3 | +47.1% | +64.0% | +83 | 16 of 22 | 61.5% | +0.207 |
| Feb 2025 on | blend with Isolynx | 92 | 31 | 1.721 | +3.5 | +63.3% | +78.0% | +97 | 14 of 22 | 65.2% | +0.226 |
| Feb 2025 on | with Isolynx, corrected on the winners | 200 | 55 | 1.579 | +3.8 | +50.4% | +36.7% | +86 | 15 of 22 | 53.6% | +0.100 |
| Feb 2025 on | with Isolynx, corrected on BSP corrected | 275 | 51 | 1.285 | +2.0 | +16.3% | +33.3% | +112 | 12 of 22 | 56.2% | +0.107 |

BSP's verdict, flat, by the corrected BSP:

| period | blend | rule | bets with a BSP | winners | BSP's expected winners | z | realised flat ROI | BSP's return per bet | its standard error | BSP's return, units |
|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | the card's blend | 1.1x | 617 | 158 | 162.1 | -0.4 | +1.7% | +7.9% | 2.0% | +48.6 |
| Feb 2025 to Jan 2026 | the card's blend | 1.3x | 57 | 18 | 17.0 | +0.3 | +33.5% | +53.5% | 13.3% | +30.5 |
| Feb 2025 to Jan 2026 | blend with Isolynx | 1.1x | 601 | 160 | 162.4 | -0.2 | +6.3% | +9.0% | 2.0% | +54.0 |
| Feb 2025 to Jan 2026 | blend with Isolynx | 1.3x | 45 | 14 | 14.2 | -0.1 | +35.1% | +64.3% | 15.9% | +28.9 |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on the winners | 1.1x | 923 | 221 | 218.2 | +0.2 | +10.4% | +6.6% | 1.6% | +60.7 |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on the winners | 1.3x | 110 | 28 | 26.5 | +0.4 | +41.5% | +29.2% | 8.0% | +32.1 |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on BSP corrected | 1.1x | 794 | 201 | 192.5 | +0.7 | +20.6% | +12.3% | 1.9% | +97.3 |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on BSP corrected | 1.3x | 155 | 27 | 31.4 | -1.0 | +20.1% | +31.5% | 6.7% | +48.8 |
| Feb 2026 on | the card's blend | 1.1x | 503 | 137 | 125.2 | +1.3 | +13.2% | +3.4% | 2.0% | +16.9 |
| Feb 2026 on | the card's blend | 1.3x | 39 | 12 | 9.3 | +1.1 | +55.2% | +22.3% | 9.1% | +8.7 |
| Feb 2026 on | blend with Isolynx | 1.1x | 539 | 149 | 140.9 | +0.8 | +6.5% | +6.1% | 1.8% | +32.6 |
| Feb 2026 on | blend with Isolynx | 1.3x | 44 | 14 | 10.3 | +1.4 | +79.9% | +22.4% | 8.3% | +9.8 |
| Feb 2026 on | with Isolynx, corrected on the winners | 1.1x | 699 | 174 | 167.3 | +0.6 | +8.4% | +8.7% | 1.8% | +61.1 |
| Feb 2026 on | with Isolynx, corrected on the winners | 1.3x | 84 | 24 | 17.7 | +1.8 | +58.2% | +22.0% | 6.5% | +18.5 |
| Feb 2026 on | with Isolynx, corrected on BSP corrected | 1.1x | 553 | 128 | 131.4 | -0.4 | +5.0% | +15.6% | 2.2% | +86.0 |
| Feb 2026 on | with Isolynx, corrected on BSP corrected | 1.3x | 110 | 20 | 20.2 | -0.0 | +7.7% | +26.4% | 6.5% | +29.1 |
| Feb 2025 on | the card's blend | 1.1x | 1,120 | 295 | 287.3 | +0.6 | +6.9% | +5.8% | 1.4% | +65.5 |
| Feb 2025 on | the card's blend | 1.3x | 96 | 30 | 26.3 | +0.9 | +42.3% | +40.8% | 8.8% | +39.2 |
| Feb 2025 on | blend with Isolynx | 1.1x | 1,140 | 309 | 303.3 | +0.4 | +6.4% | +7.6% | 1.4% | +86.6 |
| Feb 2025 on | blend with Isolynx | 1.3x | 89 | 28 | 24.5 | +0.9 | +57.3% | +43.6% | 9.3% | +38.8 |
| Feb 2025 on | with Isolynx, corrected on the winners | 1.1x | 1,622 | 395 | 385.5 | +0.6 | +9.6% | +7.5% | 1.2% | +121.8 |
| Feb 2025 on | with Isolynx, corrected on the winners | 1.3x | 194 | 52 | 44.2 | +1.4 | +48.8% | +26.1% | 5.3% | +50.6 |
| Feb 2025 on | with Isolynx, corrected on BSP corrected | 1.1x | 1,347 | 329 | 323.9 | +0.3 | +14.2% | +13.6% | 1.4% | +183.3 |
| Feb 2025 on | with Isolynx, corrected on BSP corrected | 1.3x | 265 | 47 | 51.6 | -0.8 | +15.0% | +29.4% | 4.7% | +77.9 |

The card's rule on its own Kelly stakes, by the corrected BSP:

| period | model | bets with a BSP | Kelly units staked | realised Kelly units | BSP's return, Kelly units | BSP's return per unit staked |
|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | the card's blend | 57 | 70 | +43.6 | +45.2 | +64.4% |
| Feb 2025 to Jan 2026 | blend with Isolynx | 45 | 61 | +28.6 | +36.8 | +60.0% |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on the winners | 110 | 132 | +18.4 | +50.7 | +38.3% |
| Feb 2025 to Jan 2026 | with Isolynx, corrected on BSP corrected | 155 | 197 | +45.0 | +97.4 | +49.5% |
| Feb 2026 on | the card's blend | 39 | 54 | +25.3 | +19.8 | +36.8% |
| Feb 2026 on | blend with Isolynx | 44 | 56 | +50.6 | +19.3 | +34.5% |
| Feb 2026 on | with Isolynx, corrected on the winners | 84 | 94 | +50.8 | +34.6 | +36.8% |
| Feb 2026 on | with Isolynx, corrected on BSP corrected | 110 | 127 | +47.5 | +47.5 | +37.4% |
| Feb 2025 on | the card's blend | 96 | 124 | +68.9 | +65.0 | +52.4% |
| Feb 2025 on | blend with Isolynx | 89 | 117 | +79.1 | +56.1 | +47.8% |
| Feb 2025 on | with Isolynx, corrected on the winners | 194 | 226 | +69.2 | +85.3 | +37.7% |
| Feb 2025 on | with Isolynx, corrected on BSP corrected | 265 | 324 | +92.5 | +144.9 | +44.8% |

The best N candidates by edge, flat (the corrected BSP's return per bet / the realised flat ROI). Since February 2025:

| best | the card: corrected BSP / realised | with Isolynx: corrected BSP / realised | corrected on the winners: corrected BSP / realised | corrected on BSP corrected: corrected BSP / realised |
|---|---|---|---|---|
| 50 | +55.5% / +71.4% | +45.7% / +52.2% | +51.3% / -2.0% | +62.2% / +88.4% |
| 100 | +41.6% / +36.6% | +41.7% / +59.3% | +32.2% / +7.1% | +48.4% / +30.7% |
| 200 | +24.5% / +1.3% | +24.1% / +25.0% | +24.6% / +51.7% | +34.3% / +27.5% |
| 400 | +17.0% / +9.4% | +17.1% / +13.0% | +16.2% / +28.1% | +25.3% / +22.1% |
| 800 | +9.4% / +6.6% | +11.3% / +4.7% | +12.2% / +17.7% | +18.9% / +13.6% |
| 1,600 | +3.8% / +6.8% | +5.0% / +6.0% | +7.5% / +9.8% | +11.2% / +13.3% |

February 2025 to January 2026, at half the counts:

| best | the card: corrected BSP / realised | with Isolynx: corrected BSP / realised | corrected on the winners: corrected BSP / realised | corrected on BSP corrected: corrected BSP / realised |
|---|---|---|---|---|
| 25 | +82.3% / +27.1% | +65.7% / +1.5% | +60.8% / -49.3% | +78.1% / +77.2% |
| 50 | +60.4% / +34.7% | +59.9% / +42.8% | +36.8% / -9.6% | +51.8% / +69.4% |
| 100 | +33.9% / -7.0% | +31.7% / +18.3% | +30.6% / +32.9% | +40.6% / +24.8% |
| 200 | +21.3% / -9.0% | +22.3% / +5.7% | +18.2% / +31.2% | +27.6% / +7.9% |
| 400 | +11.7% / -4.3% | +15.1% / +4.2% | +12.6% / +15.3% | +19.1% / +18.8% |
| 800 | +6.8% / +0.2% | +7.0% / +7.7% | +7.0% / +9.8% | +12.1% / +20.2% |

Since February 2026, at half the counts:

| best | the card: corrected BSP / realised | with Isolynx: corrected BSP / realised | corrected on the winners: corrected BSP / realised | corrected on BSP corrected: corrected BSP / realised |
|---|---|---|---|---|
| 25 | +24.7% / +108.4% | +27.7% / +102.8% | +38.7% / +45.2% | +42.9% / +24.0% |
| 50 | +19.9% / +28.6% | +24.5% / +75.7% | +26.7% / +14.8% | +37.4% / +1.1% |
| 100 | +17.9% / +9.8% | +17.9% / +40.5% | +20.5% / +48.0% | +30.0% / +8.8% |
| 200 | +13.4% / +39.1% | +12.2% / +22.2% | +17.4% / +28.3% | +24.0% / +11.5% |
| 400 | +6.2% / +15.5% | +7.6% / +4.1% | +12.1% / +14.1% | +18.6% / +3.5% |
| 800 | +0.4% / +7.2% | +2.8% / +2.2% | +7.1% / +5.9% | +11.7% / +6.6% |

What it shows:

- **This is the best forecaster we have, by a distance.**
  - Corrected on the corrected BSP, the blend with Isolynx has a log loss of 1.5600 since February 2025. That is
    against 1.5659 for the blend with Isolynx and 1.5686 for the card, and it is better in both halves.
  - It gets none of the 1,100 cells wrong in both halves, where the card's blend gets 7 wrong over the same split.
  - The correction on the winners is second, at 1.5625.
- **It makes far more bets that win.** Flat from 1.1x since February 2025, against the card's blend:
  - **Bets.** The corrected blend makes 1,347 bets: 63 a month, about 15 a week. The card's blend makes 1,120.
  - **Value per bet.** +13.6% a bet by the corrected BSP (standard error 1.4) and +14.2% realised, with 329 winners
    against the corrected BSP's 323.9. The card's blend is at +5.8% and +6.9%.
  - **Units.** +183 by the corrected BSP and about +191 realised. The card's blend makes +65 and +77.
  - **Both halves win, both ways.** February 2025 to January 2026: 794 bets, +12.3% by the corrected BSP and +20.6%
    realised. Since February 2026: 553 bets, +15.6% and +5.0%.
- **At every count from the best 200 down, the corrected blend's bets are worth more.**
  - Since February 2025, by the corrected BSP: +34.3% against +24.5% at the best 200, +25.3% against +17.0% at 400,
    +18.9% against +9.4% at 800, and +11.2% against +3.8% at 1,600.
  - Realised, the corrected blend is ahead at 200, 400, 800 and 1,600: +27.5% against +1.3%, +22.1% against +9.4%,
    +13.6% against +6.6%, and +13.3% against +6.8%.
  - Each half shows the same from the best 100 to 800 by the corrected BSP. Realised, the first half agrees. In the
    second half the card is ahead at the best 200 and 400 (+39.1% and +15.5% against +11.5% and +3.5%), and the two are
    level at 800 (+7.2% against +6.6%).
- **At the card's own 1.3x it makes 275 bets instead of 98.**
  - +112 Kelly units against +83, and 12 of 22 months in profit against 16.
  - The corrected BSP rates them +29.4% a bet against +40.8%. The realised flat ROI is +16.3% (A/E 1.285) against
    +47.1%.
  - At 1.3x it is more bets of a lower edge each. The corrected blend's strength is lower down, where its bets are
    worth two to three times the card's.
- **The judge.** This correction learns BSP, and BSP judges it, which could flatter it. The results say it does not:
  - At every count and in both halves, its winners are close to what the corrected BSP expected: z between -1.8 and
    +0.7, and within one standard error at 15 of the 18 counts.
  - Its realised returns are positive in both halves.

What it means:

- **The model that finds more winning bets exists.** The blend with Isolynx, corrected for its own mistakes, bet flat
  from 1.1x at TAB's first price, made about 15 bets a week since February 2025, worth about +14% each, for about +190
  flat units, both realised and by the corrected BSP. The card made about one bet a week for about +46 flat units.
- **Putting it on the card is the founder's decision.** It needs two things built into the nightly run:
  - the Isolynx pull for the day's dogs;
  - the correction, trained weekly beside ours.
- **It should be paper-tracked before any money goes on it.**

**Next:** round 63 (running) puts the same bets at every bookmaker's first price.

## Test 81: more winning bets, at every bookmaker's first price (17 Nov 2026, gh topaz run 43990967502, `topaz_round63.py`)

Founder: "find more winning bets - mate need way more than this for amount of bets".

Test 80's corrected blend makes about 15 bets a week at TAB's first price. The other bookmakers open later and price
separately, so their first prices are further chances to bet. Test 53 found the best first price of the three made
many more bets than TAB's alone, on a blend the card no longer uses.

**The test, stated before the run.** Round 58's field, 32,548 races, in 21 minutes.

- **The books.** Every bookmaker in the Betwatch files, each with its first price before the jump.
- **The rule.** The card's rule flat at 1.1x to 1.5x, after TAB's deduction, at each book's first price and at the best
  of the bookmakers' first prices.
- **The blends.** The card's blend, the blend with Isolynx, and Test 80's corrected blend.
- **The judges.** Realised, and the corrected BSP.
- **The caveat.** The best first price needs an account with every book and a bet placed as each opens, and bookmakers
  limit winning accounts.

Here every bet is counted in the realised columns, including the few with no BSP. That is why Test 80's 1,347 bets at
1.1x are 1,380 here, at +16.2% realised rather than +14.2%.

The books, since February 2025:

| book | runners it priced | median hours after TAB's first price |
|---|---|---|
| Ladbrokes | 97% | 1.6 |
| Sportsbet | 95% | 1.6 |

The card's rule at every price since February 2025, flat:

| period | price | blend | ratio | bets | bets a month | winners | corrected BSP's expected winners | realised flat ROI | realised units | corrected BSP per bet | its standard error | corrected BSP units |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | TAB's first price | the card's blend | 1.1x | 1,144 | 52.0 | 302 | 287.3 | +7.5% | +86.0 | +5.8% | 1.4% | +65.5 |
| Feb 2025 on | TAB's first price | the card's blend | 1.2x | 317 | 14.4 | 81 | 80.6 | +9.6% | +30.4 | +19.5% | 3.6% | +60.7 |
| Feb 2025 on | TAB's first price | the card's blend | 1.3x | 98 | 4.5 | 32 | 26.3 | +47.1% | +46.1 | +40.8% | 8.8% | +39.2 |
| Feb 2025 on | TAB's first price | the card's blend | 1.5x | 14 | 0.6 | 2 | 4.3 | -12.1% | -1.7 | +105.5% | 42.8% | +14.8 |
| Feb 2025 on | TAB's first price | blend with Isolynx | 1.1x | 1,167 | 53.0 | 320 | 303.3 | +8.9% | +104.3 | +7.6% | 1.4% | +86.6 |
| Feb 2025 on | TAB's first price | blend with Isolynx | 1.2x | 297 | 13.5 | 81 | 73.4 | +24.4% | +72.6 | +19.1% | 3.8% | +55.4 |
| Feb 2025 on | TAB's first price | blend with Isolynx | 1.3x | 92 | 4.2 | 31 | 24.5 | +63.3% | +58.3 | +43.6% | 9.3% | +38.8 |
| Feb 2025 on | TAB's first price | blend with Isolynx | 1.5x | 16 | 0.7 | 7 | 4.5 | +131.3% | +21.0 | +65.2% | 19.0% | +9.8 |
| Feb 2025 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.1x | 1,380 | 62.7 | 340 | 323.9 | +16.2% | +223.1 | +13.6% | 1.4% | +183.3 |
| Feb 2025 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.2x | 550 | 25.0 | 116 | 113.0 | +23.7% | +130.6 | +23.0% | 2.9% | +122.8 |
| Feb 2025 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.3x | 275 | 12.5 | 51 | 51.6 | +16.3% | +44.8 | +29.4% | 4.7% | +77.9 |
| Feb 2025 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.5x | 86 | 3.9 | 15 | 17.9 | +34.5% | +29.7 | +46.7% | 10.1% | +39.7 |
| Feb 2025 on | Ladbrokes's first price | the card's blend | 1.1x | 1,175 | 53.4 | 262 | 245.5 | -5.7% | -67.5 | -7.5% | 1.2% | -86.2 |
| Feb 2025 on | Ladbrokes's first price | the card's blend | 1.2x | 380 | 17.3 | 75 | 69.6 | +0.2% | +0.9 | -3.1% | 2.7% | -11.4 |
| Feb 2025 on | Ladbrokes's first price | the card's blend | 1.3x | 146 | 6.6 | 25 | 23.6 | +17.1% | +25.0 | +5.1% | 5.7% | +7.3 |
| Feb 2025 on | Ladbrokes's first price | the card's blend | 1.5x | 38 | 1.7 | 5 | 5.2 | +80.9% | +30.7 | +33.3% | 17.9% | +12.7 |
| Feb 2025 on | Ladbrokes's first price | blend with Isolynx | 1.1x | 1,194 | 54.3 | 269 | 259.6 | -6.0% | -72.0 | -5.9% | 1.2% | -69.0 |
| Feb 2025 on | Ladbrokes's first price | blend with Isolynx | 1.2x | 366 | 16.6 | 86 | 68.1 | +22.5% | +82.2 | -0.2% | 2.8% | -0.7 |
| Feb 2025 on | Ladbrokes's first price | blend with Isolynx | 1.3x | 133 | 6.0 | 26 | 20.5 | +36.2% | +48.1 | +2.6% | 4.6% | +3.3 |
| Feb 2025 on | Ladbrokes's first price | blend with Isolynx | 1.5x | 33 | 1.5 | 6 | 4.2 | +123.5% | +40.7 | +14.2% | 13.2% | +4.5 |
| Feb 2025 on | Ladbrokes's first price | with Isolynx, corrected on BSP corrected | 1.1x | 1,554 | 70.6 | 315 | 313.3 | +4.8% | +75.4 | -1.9% | 1.1% | -29.2 |
| Feb 2025 on | Ladbrokes's first price | with Isolynx, corrected on BSP corrected | 1.2x | 616 | 28.0 | 107 | 104.6 | +19.4% | +119.7 | +2.8% | 2.1% | +17.1 |
| Feb 2025 on | Ladbrokes's first price | with Isolynx, corrected on BSP corrected | 1.3x | 285 | 13.0 | 45 | 42.1 | +56.5% | +161.0 | +6.5% | 3.7% | +17.9 |
| Feb 2025 on | Ladbrokes's first price | with Isolynx, corrected on BSP corrected | 1.5x | 92 | 4.2 | 11 | 11.8 | +145.9% | +134.3 | +20.4% | 8.7% | +18.7 |
| Feb 2025 on | Sportsbet's first price | the card's blend | 1.1x | 1,086 | 49.4 | 226 | 228.6 | -14.4% | -156.1 | -6.3% | 1.2% | -67.0 |
| Feb 2025 on | Sportsbet's first price | the card's blend | 1.2x | 377 | 17.1 | 64 | 70.1 | -7.6% | -28.8 | -0.1% | 2.4% | -0.3 |
| Feb 2025 on | Sportsbet's first price | the card's blend | 1.3x | 165 | 7.5 | 23 | 25.8 | +3.4% | +5.7 | +4.6% | 4.3% | +7.6 |
| Feb 2025 on | Sportsbet's first price | the card's blend | 1.5x | 59 | 2.7 | 7 | 6.7 | +59.7% | +35.2 | +5.6% | 7.6% | +3.3 |
| Feb 2025 on | Sportsbet's first price | blend with Isolynx | 1.1x | 1,079 | 49.0 | 243 | 235.9 | -5.6% | -60.5 | -5.4% | 1.2% | -56.7 |
| Feb 2025 on | Sportsbet's first price | blend with Isolynx | 1.2x | 369 | 16.8 | 70 | 70.1 | +1.7% | +6.4 | +1.4% | 2.4% | +5.0 |
| Feb 2025 on | Sportsbet's first price | blend with Isolynx | 1.3x | 150 | 6.8 | 22 | 23.3 | +17.3% | +25.9 | +5.4% | 4.4% | +8.1 |
| Feb 2025 on | Sportsbet's first price | blend with Isolynx | 1.5x | 52 | 2.4 | 8 | 6.4 | +74.1% | +38.5 | +6.2% | 8.2% | +3.1 |
| Feb 2025 on | Sportsbet's first price | with Isolynx, corrected on BSP corrected | 1.1x | 1,469 | 66.8 | 308 | 307.4 | +4.3% | +63.0 | -2.1% | 1.0% | -30.4 |
| Feb 2025 on | Sportsbet's first price | with Isolynx, corrected on BSP corrected | 1.2x | 623 | 28.3 | 106 | 113.0 | +15.7% | +98.0 | +1.9% | 1.8% | +11.8 |
| Feb 2025 on | Sportsbet's first price | with Isolynx, corrected on BSP corrected | 1.3x | 303 | 13.8 | 46 | 47.5 | +42.0% | +127.2 | +8.2% | 2.9% | +24.3 |
| Feb 2025 on | Sportsbet's first price | with Isolynx, corrected on BSP corrected | 1.5x | 103 | 4.7 | 15 | 13.0 | +149.4% | +153.9 | +12.0% | 5.8% | +12.4 |
| Feb 2025 on | the best first price of the bookmakers | the card's blend | 1.1x | 2,090 | 95.0 | 492 | 470.5 | -0.7% | -15.1 | +1.3% | 1.0% | +26.3 |
| Feb 2025 on | the best first price of the bookmakers | the card's blend | 1.2x | 739 | 33.6 | 154 | 153.2 | -0.6% | -4.7 | +7.5% | 2.1% | +54.4 |
| Feb 2025 on | the best first price of the bookmakers | the card's blend | 1.3x | 305 | 13.9 | 61 | 58.7 | +13.3% | +40.6 | +16.5% | 3.9% | +49.6 |
| Feb 2025 on | the best first price of the bookmakers | the card's blend | 1.5x | 85 | 3.9 | 10 | 12.3 | +32.4% | +27.5 | +28.9% | 10.2% | +24.6 |
| Feb 2025 on | the best first price of the bookmakers | blend with Isolynx | 1.1x | 2,097 | 95.3 | 515 | 495.8 | +1.4% | +30.2 | +2.9% | 1.0% | +60.2 |
| Feb 2025 on | the best first price of the bookmakers | blend with Isolynx | 1.2x | 706 | 32.1 | 164 | 149.8 | +16.7% | +117.8 | +10.3% | 2.1% | +71.1 |
| Feb 2025 on | the best first price of the bookmakers | blend with Isolynx | 1.3x | 275 | 12.5 | 57 | 52.5 | +26.1% | +71.8 | +19.3% | 4.3% | +52.2 |
| Feb 2025 on | the best first price of the bookmakers | blend with Isolynx | 1.5x | 78 | 3.5 | 14 | 11.8 | +57.8% | +45.0 | +24.7% | 8.4% | +18.8 |
| Feb 2025 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.1x | 2,517 | 114.4 | 578 | 556.8 | +13.3% | +335.2 | +7.6% | 1.0% | +187.0 |
| Feb 2025 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.2x | 1,083 | 49.2 | 214 | 214.9 | +22.1% | +239.6 | +14.4% | 1.8% | +153.3 |
| Feb 2025 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.3x | 538 | 24.5 | 93 | 95.2 | +36.6% | +196.9 | +20.7% | 2.9% | +109.1 |
| Feb 2025 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.5x | 186 | 8.5 | 28 | 30.1 | +103.7% | +192.8 | +32.6% | 5.7% | +60.3 |

TAB's and the best first price in each half, for the card's blend and the corrected blend (the run log has the blend
with Isolynx):

| period | price | blend | ratio | bets | bets a month | winners | corrected BSP's expected winners | realised flat ROI | realised units | corrected BSP per bet | its standard error | corrected BSP units |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | TAB's first price | the card's blend | 1.1x | 629 | 52.4 | 161 | 162.1 | +2.6% | +16.4 | +7.9% | 2.0% | +48.6 |
| Feb 2025 to Jan 2026 | TAB's first price | the card's blend | 1.2x | 178 | 14.8 | 42 | 47.8 | +2.8% | +4.9 | +22.9% | 5.2% | +40.3 |
| Feb 2025 to Jan 2026 | TAB's first price | the card's blend | 1.3x | 57 | 4.8 | 18 | 17.0 | +33.5% | +19.1 | +53.5% | 13.3% | +30.5 |
| Feb 2025 to Jan 2026 | TAB's first price | the card's blend | 1.5x | 8 | 0.7 | 2 | 2.1 | +53.8% | +4.3 | +138.0% | 71.8% | +11.0 |
| Feb 2025 to Jan 2026 | TAB's first price | with Isolynx, corrected on BSP corrected | 1.1x | 801 | 66.8 | 204 | 192.5 | +21.7% | +173.9 | +12.3% | 1.9% | +97.3 |
| Feb 2025 to Jan 2026 | TAB's first price | with Isolynx, corrected on BSP corrected | 1.2x | 320 | 26.7 | 69 | 70.6 | +27.6% | +88.2 | +22.5% | 3.8% | +71.5 |
| Feb 2025 to Jan 2026 | TAB's first price | with Isolynx, corrected on BSP corrected | 1.3x | 157 | 13.1 | 27 | 31.4 | +18.6% | +29.2 | +31.5% | 6.7% | +48.8 |
| Feb 2025 to Jan 2026 | TAB's first price | with Isolynx, corrected on BSP corrected | 1.5x | 54 | 4.5 | 10 | 11.0 | +56.8% | +30.7 | +48.9% | 14.6% | +26.4 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | the card's blend | 1.1x | 1,194 | 99.5 | 287 | 280.3 | +0.3% | +3.7 | +4.4% | 1.4% | +51.6 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | the card's blend | 1.2x | 432 | 36.0 | 98 | 96.9 | +7.8% | +33.9 | +12.3% | 2.8% | +52.5 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | the card's blend | 1.3x | 183 | 15.2 | 38 | 39.4 | +19.8% | +36.2 | +23.9% | 5.5% | +43.8 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | the card's blend | 1.5x | 52 | 4.3 | 7 | 7.6 | +57.8% | +30.0 | +32.4% | 14.7% | +16.9 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.1x | 1,549 | 129.1 | 373 | 354.9 | +20.3% | +315.1 | +7.5% | 1.2% | +115.8 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.2x | 663 | 55.2 | 143 | 140.0 | +36.9% | +244.6 | +15.0% | 2.3% | +99.1 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.3x | 333 | 27.8 | 57 | 63.5 | +56.9% | +189.6 | +23.6% | 3.8% | +78.0 |
| Feb 2025 to Jan 2026 | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.5x | 124 | 10.3 | 20 | 19.7 | +151.1% | +187.3 | +32.7% | 7.4% | +40.5 |
| Feb 2026 on | TAB's first price | the card's blend | 1.1x | 515 | 51.5 | 141 | 125.2 | +13.5% | +69.6 | +3.4% | 2.0% | +16.9 |
| Feb 2026 on | TAB's first price | the card's blend | 1.2x | 139 | 13.9 | 39 | 32.8 | +18.3% | +25.4 | +15.1% | 4.8% | +20.4 |
| Feb 2026 on | TAB's first price | the card's blend | 1.3x | 41 | 4.1 | 14 | 9.3 | +65.9% | +27.0 | +22.3% | 9.1% | +8.7 |
| Feb 2026 on | TAB's first price | the card's blend | 1.5x | 6 | 0.6 | 0 | 2.2 | -100.0% | -6.0 | +62.1% | 29.1% | +3.7 |
| Feb 2026 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.1x | 579 | 57.9 | 136 | 131.4 | +8.5% | +49.2 | +15.6% | 2.2% | +86.0 |
| Feb 2026 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.2x | 230 | 23.0 | 47 | 42.5 | +18.4% | +42.4 | +23.7% | 4.6% | +51.3 |
| Feb 2026 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.3x | 118 | 11.8 | 24 | 20.2 | +13.2% | +15.5 | +26.4% | 6.5% | +29.1 |
| Feb 2026 on | TAB's first price | with Isolynx, corrected on BSP corrected | 1.5x | 32 | 3.2 | 5 | 6.9 | -3.1% | -1.0 | +43.0% | 11.2% | +13.3 |
| Feb 2026 on | the best first price of the bookmakers | the card's blend | 1.1x | 896 | 89.6 | 205 | 190.1 | -2.1% | -18.8 | -2.9% | 1.4% | -25.3 |
| Feb 2026 on | the best first price of the bookmakers | the card's blend | 1.2x | 307 | 30.7 | 56 | 56.2 | -12.6% | -38.6 | +0.6% | 3.0% | +1.9 |
| Feb 2026 on | the best first price of the bookmakers | the card's blend | 1.3x | 122 | 12.2 | 23 | 19.3 | +3.6% | +4.4 | +4.9% | 5.2% | +5.8 |
| Feb 2026 on | the best first price of the bookmakers | the card's blend | 1.5x | 33 | 3.3 | 3 | 4.7 | -7.6% | -2.5 | +23.4% | 12.9% | +7.7 |
| Feb 2026 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.1x | 968 | 96.8 | 205 | 201.9 | +2.1% | +20.0 | +7.7% | 1.6% | +71.2 |
| Feb 2026 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.2x | 420 | 42.0 | 71 | 74.9 | -1.2% | -5.1 | +13.5% | 2.9% | +54.2 |
| Feb 2026 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.3x | 205 | 20.5 | 36 | 31.6 | +3.5% | +7.2 | +16.0% | 4.6% | +31.1 |
| Feb 2026 on | the best first price of the bookmakers | with Isolynx, corrected on BSP corrected | 1.5x | 62 | 6.2 | 8 | 10.5 | +8.9% | +5.5 | +32.5% | 8.9% | +19.8 |

What it shows:

- **The money is in the corrected blend at TAB's first price.** Since February 2025:

  | bet | bets | a week | realised | corrected BSP |
  |---|---|---|---|---|
  | at 1.1x | 1,380 | about 15 | +16.2%, +223 units | +13.6% a bet, +183 units |
  | at 1.2x | 550 | about 6 | +23.7%, +131 units | +23.0% a bet, +123 units |
  | the card | 98 | about 1 | +46 units | +39 units |

  - Both halves are positive both ways at 1.1x and 1.2x.
- **Sportsbet's and Ladbrokes' first prices on their own add little, by the corrected judge.** They open a median 1.6
  hours after TAB, after the market has moved.
  - For the corrected blend, the corrected BSP rates them at -1.9% and -2.1% a bet at 1.1x.
  - At 1.3x they rate +6.5% and +8.2%, where TAB's own first price is +29.4%.
  - Realised, they look far better at 1.3x and 1.5x (+42% to +149%), but on a few hundred bets that is a handful of
    long-priced winners. Their winners are close to what the corrected BSP expected (45 against 42.1, and 46 against
    47.5, at 1.3x).
- **The best first price of the bookmakers doubles the bets and adds little value.**
  - For the corrected blend at 1.1x it makes 2,517 bets, about 27 a week. That is +13.3% realised (+335 units), but
    only +7.6% a bet by the corrected BSP, +187 units.
  - The 1,137 bets it adds to TAB's own are worth about +4 units by the corrected BSP.
  - Since February 2026 the realised result is +2.1% at 1.1x and -1.2% at 1.2x, against +8.5% and +18.4% at TAB's
    first price.
  - At 1.3x and 1.5x the best price adds about +30 and +20 units by the corrected BSP over TAB's alone.
- **The card's blend at the other books loses.** At 1.1x Ladbrokes is -5.7% realised and -7.5% by the corrected BSP,
  and Sportsbet is -14.4% and -6.3%. Only the corrected blend finds value there, and only at the higher ratios.

What it means: the way to many more winning bets is Test 80's corrected blend at TAB's first price, from 1.1x (about 15
bets a week, +14% to +16% each) or from 1.2x (about 6 a week, +23% each). The other bookmakers' first prices are not
worth chasing at the low ratios. At 1.3x and over they add a few bets a week of modest value, which may be worth it
later. Which ratio, and whether to add the other books, are the founder's calls. Nothing changes the card until he
says so, and the corrected blend is paper-tracked first.

## Test 82: what takes TAB's opening price to BSP? Every data set, one at a time (17 Nov 2026, gh topaz run 44016104575, `topaz_round64.py`)

Founder: "MATE WE HAVE SO MUCH DATA WE CAN ABSOLUTELY BEAT THAT, just find out the data sets that are key in going
towards BSP".

Every winning bet so far is TAB's open priced longer than the dog's true chance, and BSP is the best estimate of that
chance we have. So the question is which of our data sets tell us, at the open, where BSP will close.

**The test, stated before the run.** Round 62's field: 32,548 races and 228,695 runners that ran at TAB's first price,
from May 2023, in 48 minutes.

- **The label.** BSP corrected for its first-tip and weight leans, the factors fitted on May 2023 to January 2025 (Test
  80's label).
- **The distance to BSP.** For each race, the sum of BSP's chance x log(BSP's chance / the forecast's chance), averaged
  over races, in thousandths. TAB's opening book is the start, and each forecast is scored by the share of that
  distance it closes. Scored on the 11,593 races from February 2025 with a BSP on every runner and nothing scratched
  after the open.
- **The data sets.** Our inputs grouped by where they come from, plus one new set: **the market's moves on earlier
  runs**. For each runner, how far BSP moved from TAB's opening book on the dog's last run and its last five
  (`dog_mv_last`, `dog_mv_mean5`, `dog_mv_n`), and on its trainer's earlier runners, shrunk toward none
  (`trainer_mv`, `trainer_mv_n`). Earlier days only. The dog's moves cover 96% of the scored runners.
- **One model per row.** Test 59's race-softmax correction, started from TAB's opening book alone and learning only
  where it is wrong. Fitted on the races before February 2025, with the rounds chosen on November 2024 to January 2025
  by the distance to BSP. TAB's book is in every row (its chances over the runners that ran, its overround and the
  field). Each data set is added alone; then everything; then everything but each one. The share scratched after the
  open is in no row, because it is not known at the bet.
- **Then everything, walked forward** exactly as Test 80's corrections, from TAB's book, and its bets beside the card's
  blend, the blend with Isolynx and Test 80's corrected blend. Also shown on races with nothing scratched after the
  open only. Test 80's correction saw the share scratched after the open, and every forecast here is normalised over
  the runners that ran, which the bettor at the open does not know.

**The data sets** (inputs named; "everything else" is 140 inputs, among them the box, distance, weight, age, class, the
dog's style and split ratings, the track's character, and the words of GRV's analyst comment):

| data set | inputs | closes alone, over TAB's book alone | lost when left out of everything |
|---|---|---|---|
| our model's forecast (`lp_ours`, `gap`) | 2 | +12.4% | +3.4% |
| **the market's moves on earlier runs (new)** | 5 | +2.1% | **+2.7%** |
| the dog's past prices (`mkt_*`) | 5 | -0.9% | +1.4% |
| everything else (the race, the box, the dog) | 140 | +5.2% | +1.0% |
| early speed and the map | 10 | +2.2% | +0.0% |
| time ratings, Elo and finishes | 28 | -0.2% | +0.1% |
| Isolynx tracking | 26 | +1.1% | -0.1% |
| the trainer's record | 10 | +0.5% | -0.1% |
| GRV's rating and tips | 4 | -0.5% | -0.2% |
| breeding | 8 | +0.1% | -0.2% |

All as shares of TAB's distance to BSP. The forecasts themselves:

| forecast | distance to BSP (thousandths) | share of TAB's distance closed | winners' log loss |
|---|---|---|---|
| TAB's opening book, as it is | 86.70 | 0% | 1.5913 |
| TAB's book with its favourite bias learnt | 71.03 | +18.1% | 1.5785 |
| TAB's book + our model's forecast | 60.32 | +30.4% | 1.5662 |
| the blend with Isolynx (0.54 / 0.67) | 60.68 | +30.0% | 1.5659 |
| everything, fitted once | 55.55 | +35.9% | 1.5614 |
| Test 80's corrected blend | 54.64 | +37.0% | 1.5600 |
| **everything, walked forward from TAB's book** | **52.80** | **+39.1%** | **1.5583** |
| BSP corrected | 0 | +100% | 1.5058 |

In the model fitted once on everything, our model's forecast carries 57.4% of the gain. Next come everything else
(12.9%), the time ratings (7.6%), TAB's book (5.0%) and the market's moves on earlier runs (3.2%). By input: `gap`
34.4%, `lp_ours` 23.0%, `lp_tab` 4.7%, `margin_elo_rel` 1.5%, `track` 1.3%, `dog_mv_mean5` 1.1%, `dog_mv_last` 1.1%. The
walked model kept 1,100 to 1,200 rounds at every refit, the cap, so it may want more.

**The bets at TAB's first price, flat, after TAB's deduction** (A/E is the winners over the corrected BSP's expected
winners):

| period | model | ratio | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | Test 80's corrected blend | 1.1x | 1,380 | 62.7 | 1.050 | +16.2% | +223.1 | +13.6% (1.4%) | +183.3 |
| Feb 2025 on | everything, from TAB's open | 1.1x | 1,389 | 63.1 | 1.003 | +14.5% | +202.0 | +14.5% (1.4%) | +197.1 |
| Feb 2025 on | Test 80's corrected blend | 1.2x | 550 | 25.0 | 1.027 | +23.7% | +130.6 | +23.0% (2.9%) | +122.8 |
| Feb 2025 on | everything, from TAB's open | 1.2x | 556 | 25.3 | 1.096 | +35.7% | +198.5 | +23.4% (2.9%) | +127.0 |
| Feb 2025 on | Test 80's corrected blend | 1.3x | 275 | 12.5 | 0.988 | +16.3% | +44.8 | +29.4% (4.7%) | +77.9 |
| Feb 2025 on | everything, from TAB's open | 1.3x | 296 | 13.5 | 1.057 | +37.7% | +111.6 | +26.7% (4.4%) | +76.9 |
| Feb 2025 on | the card's blend | 1.3x | 98 | 4.5 | 1.217 | +47.1% | +46.1 | +40.8% (8.8%) | +39.2 |
| Feb 2025 to Jan 2026 | everything, from TAB's open | 1.1x | 822 | 68.5 | 1.006 | +21.7% | +178.6 | +14.1% (1.9%) | +114.8 |
| Feb 2026 on | everything, from TAB's open | 1.1x | 567 | 56.7 | 1.000 | +4.1% | +23.4 | +15.1% (2.2%) | +82.3 |
| Feb 2025 to Jan 2026 | everything, from TAB's open | 1.2x | 322 | 26.8 | 1.037 | +36.6% | +117.9 | +22.1% (3.9%) | +70.4 |
| Feb 2026 on | everything, from TAB's open | 1.2x | 234 | 23.4 | 1.179 | +34.5% | +80.7 | +25.3% (4.3%) | +56.6 |

**On races with nothing scratched after the open**, from February 2025: Test 80's corrected blend at 1.1x makes 1,069
bets, +11.8% a bet by the corrected BSP (SE 1.6) and +22.1% realised. Everything, from TAB's open, makes 1,074, +13.3%
and +19.7%. At 1.2x the two are +20.1% and +20.7% by the corrected BSP (418 and 425 bets). The card's blend falls by
about as much on these races (+5.8% to +4.2% at 1.1x), so the drop is the races, not the corrected blend seeing the
scratchings.

What it shows:

- **Our model is the data set that takes TAB's open to BSP.** On its own it closes 12.4% of the distance beyond TAB's
  own favourite bias, and it carries 57% of everything's gain.
  - GRV's ratings and tips, Isolynx, the time ratings, early speed, the trainer's record and breeding add nothing on
    top of it: between -0.2% and +0.1% each when left out.
  - That is not because they do not matter. They are already inside our model, which is built from them.
- **The new set is the biggest new information we have found.** How the market moved on the dog's earlier runs closes
  2.7% of the distance that nothing else closes, more than any data set but our model.
  - How the market moved on a dog's earlier runs says something about how it will move today, and TAB's open does
    not price it. This test does not show which way; the next one should.
  - The dog's own moves count; its trainer's count for little (`trainer_mv` 0.4% of the gain).
- **The dog's past starting prices add 1.4%**, and everything else (the race, the box, the analyst's words) 1.0%.
- **Everything walked from TAB's book is the best forecast we have**: 39.1% of the distance closed, against 37.0% for
  Test 80's corrected blend. Its log loss is 1.5583, against 1.5600.
- **Its bets are about as good as the corrected blend's, a little better by the fair judge.** By the corrected BSP it
  makes +197 units at 1.1x against +183, and +127 at 1.2x against +123.
  - Its realised 1.2x and 1.3x results (+35.7% and +37.7%) are above what the corrected BSP expected (A/E 1.096 and
    1.057). Expect nearer +23% to +27%.
  - Both halves are positive at every ratio by both judges. The weak one is 1.1x since February 2026: +4.1% realised,
    with exactly the expected winners (127 against 127.0) and +15.1% by the corrected BSP.
- **61% of the distance to BSP is still unexplained.** That is what the market learns after the open: the money, late
  mail, scratchings, the dogs on the day. None of our data sets holds it at the open.

What it means: the key to getting nearer BSP is not another form input. It is our model's opinion against TAB's, plus
the market's own history: which dogs it backs. The new set is worth building on: the dog's moves at each price change
rather than open to BSP, the moves of its kennel, and when a backed dog is first up. Nothing changes the card, and the
paper tracker keeps Test 80's corrected blend; whether to move the paper to this model is the founder's call.

## Test 83: the market's history, built out, and which way it points (17 Nov 2026, gh topaz run 44024534013, `topaz_round65.py`)

Founder: "Build the market history next, find more winning bets".

Test 82 found that how the market moved on a dog's earlier runs closes 2.7% of TAB's distance to BSP that nothing
else closes, and left two questions: which way it points, and whether more of the market's history closes more.

**The test, stated before the run.** Test 82's field, label, judge and scoring (11,593 races from February 2025), with
four new parts of the market's history beside Test 82's five inputs. All from earlier days only: every run on the same
day sees the history as it stood the night before.

- **TAB's own moves** on the dog's last run and its last five: TAB's opening price against its last (`mh_tab_*`),
  against its first change (`mh_first_*`), and how many prices TAB showed (`mh_nfl_*`). From Betwatch.
- **The other books' opening prices** against TAB's, last run and last five (`mh_books_*`): the geometric mean of the
  first prices of every book that is neither TAB nor an exchange.
- **The backed and drifted rates** over the dog's last five: the share of runs where BSP closed 25% or more shorter
  than TAB's open (backed, 19.3% of runs) or longer (drifted, 48.3%).
- **The trainer's last 90 days**: the mean BSP move, the backed rate and the runners, the day itself left out.

The parts cover 93% to 100% of the scored runners. Then the same ranking as Test 82, a walk forward of everything with
the history from TAB's open, and its bets. The walk was allowed 2,000 rounds a refit, against Test 82's 1,200,
because Test 82's walk hit its cap at every refit.

**Which way each points**, from February 2025, by fifths of each input (fifth 1 the lowest). "Winners / TAB" is the
winners over what TAB's opening book expects after its favourite bias is learnt; "winners / BSP" the same against the
corrected BSP:

| input | fifth 1 | fifth 5 | today's mean move to BSP, fifth 1 / fifth 5 | winners / TAB, fifth 1 / fifth 5 | winners / BSP, fifth 1 / fifth 5 |
|---|---|---|---|---|---|
| the dog's move to BSP last run (`dog_mv_last`) | drifted most | backed most | -46.5% / -14.8% | 0.931 / 1.042 | 0.999 / 0.993 |
| TAB's own move last run (`mh_tab_last`) | lengthened most | shortened most | -42.1% / -21.2% | 0.942 / 1.067 | 1.008 / 1.023 |
| the backed rate, last five (`mh_steam5`) | least | most | -37.4% / -14.8% | 0.984 / 1.031 | 1.032 / 0.985 |
| the drifted rate, last five (`mh_drift5`) | least | most | -11.9% / -45.0% | 1.030 / 0.974 | 0.994 / 1.035 |
| the trainer's last 90 days (`mh_tr90_mv`) | drifted most | backed most | -43.4% / -13.7% | 0.948 / 1.033 | 1.013 / 0.993 |
| the other books' open, last five (`mh_books_mean5`) | they opened longest | they opened shortest | -31.6% / -30.6% | 0.987 / 1.067 | 1.011 / 1.039 |

A move is the log of BSP's chance over TAB's opening chance, so the average runner's is negative: TAB's open is a
book over 100%, and its longshots drift hardest. Each fifth holds about 16,000 runners and, on average, 2,300 winners,
so a ratio is good to about 2%.

**How much of TAB's distance to BSP each closes**, from February 2025:

| forecast | distance to BSP (thousandths) | share of TAB's distance closed | winners' log loss |
|---|---|---|---|
| TAB's book with its favourite bias learnt | 71.03 | +18.1% | 1.5785 |
| TAB's book + all the market history | 68.24 | +21.3% | 1.5768 |
| everything without any market history | 57.85 | +33.3% | 1.5636 |
| Test 82's everything | 55.55 | +35.9% | 1.5614 |
| everything + all the market history | 55.47 | +36.0% | 1.5613 |
| ... but Test 82's five history inputs | 56.08 | +35.3% | 1.5620 |
| ... but TAB's own moves | 55.26 | +36.3% | 1.5613 |
| ... but the other books' opening prices | 55.40 | +36.1% | 1.5612 |
| ... but the backed and drifted rates | 55.42 | +36.1% | 1.5610 |
| ... but the trainer's last 90 days | 55.45 | +36.0% | 1.5613 |
| Test 82's walk (1,200 rounds) | 52.80 | +39.1% | 1.5583 |
| **everything + all the market history, walked (2,000 rounds)** | **52.04** | **+40.0%** | **1.5577** |

All the market history carries 5.2% of the model's gain. By input: `dog_mv_last` 0.8%, `mh_tab_mean5` 0.7%,
`dog_mv_mean5` 0.6%, `mh_tab_last` 0.4%, and every other history input 0.3% or less. The walked model kept 1,750 to
2,000 rounds, at the cap in 10 of 13 refits.

**The bets at TAB's first price, flat, after TAB's deduction**, from February 2025 (22 months):

| model | ratio | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| the card's blend | 1.1x | 1,144 | 52.0 | 1.051 | +7.5% | +86.0 | +5.8% (1.4%) | +65.5 |
| Test 80's corrected blend | 1.1x | 1,380 | 62.7 | 1.050 | +16.2% | +223.1 | +13.6% (1.4%) | +183.3 |
| Test 82's model | 1.1x | 1,389 | 63.1 | 1.003 | +14.5% | +202.0 | +14.5% (1.4%) | +197.1 |
| **with the market history** | **1.1x** | **1,466** | **66.6** | **1.002** | **+17.8%** | **+261.1** | **+15.5% (1.4%)** | **+222.1** |
| the card's blend | 1.2x | 317 | 14.4 | 1.005 | +9.6% | +30.4 | +19.5% (3.6%) | +60.7 |
| Test 80's corrected blend | 1.2x | 550 | 25.0 | 1.027 | +23.7% | +130.6 | +23.0% (2.9%) | +122.8 |
| Test 82's model | 1.2x | 556 | 25.3 | 1.096 | +35.7% | +198.5 | +23.4% (2.9%) | +127.0 |
| **with the market history** | **1.2x** | **615** | **28.0** | **1.057** | **+36.2%** | **+222.6** | **+25.3% (2.7%)** | **+151.5** |
| the card's blend | 1.3x | 98 | 4.5 | 1.217 | +47.1% | +46.1 | +40.8% (8.8%) | +39.2 |
| Test 80's corrected blend | 1.3x | 275 | 12.5 | 0.988 | +16.3% | +44.8 | +29.4% (4.7%) | +77.9 |
| Test 82's model | 1.3x | 296 | 13.5 | 1.057 | +37.7% | +111.6 | +26.7% (4.4%) | +76.9 |
| **with the market history** | **1.3x** | **307** | **14.0** | **0.980** | **+28.0%** | **+86.0** | **+28.6% (4.4%)** | **+85.3** |
| Test 82's model | 1.5x | 84 | 3.8 | 0.904 | +50.8% | +42.6 | +55.8% (10.5%) | +46.8 |
| **with the market history** | **1.5x** | **99** | **4.5** | **0.985** | **+51.9%** | **+51.3** | **+51.4% (9.3%)** | **+49.8** |

By half, with the market history:

| period | ratio | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| Feb 2025 to Jan 2026 | 1.1x | 853 | 71.1 | 1.000 | +25.6% | +218.3 | +14.7% (1.8%) | +124.8 |
| Feb 2026 on | 1.1x | 613 | 61.3 | 1.005 | +7.0% | +42.9 | +16.5% (2.1%) | +97.3 |
| Feb 2025 to Jan 2026 | 1.2x | 352 | 29.3 | 1.053 | +47.1% | +165.7 | +23.5% (3.6%) | +82.0 |
| Feb 2026 on | 1.2x | 263 | 26.3 | 1.062 | +21.6% | +56.9 | +27.8% (4.0%) | +69.5 |
| Feb 2025 to Jan 2026 | 1.3x | 182 | 15.2 | 0.877 | +21.5% | +39.2 | +27.5% (5.8%) | +49.4 |
| Feb 2026 on | 1.3x | 125 | 12.5 | 1.136 | +37.5% | +46.9 | +30.4% (6.6%) | +35.9 |

**On races with nothing scratched after the open**, from February 2025, the market-history model makes 1,127 bets at
1.1x, +14.4% a bet by the corrected BSP (SE 1.6%) and +22.3% realised (A/E 1.033); Test 82's model makes 1,074, +13.3%;
Test 80's corrected blend 1,069, +11.8%. At 1.2x: 476 bets, +23.5% (SE 3.0%), against 425 at +20.7% and 418 at +20.1%.
So the gain holds where the scratchings cannot help it.

What it shows:

- **Now we know which way it points: the market repeats itself, and TAB's open does not see it coming.**
  - A dog the market drifted on its last run drifts again: the fifth that drifted most last time moves -46.5% today,
    the fifth backed most -14.8%. The same holds for the trainer's runners over 90 days.
  - TAB's open misses it. Dogs in the most-drifted fifth win 7% less than TAB's open expects (0.931), and dogs in the
    most-backed fifth win 4% more (1.042). The same split shows on TAB's own moves (0.942 against 1.067).
  - BSP gets it right: the same fifths win 0.999 and 0.993 of what the corrected BSP expects.
  - So the edge is to bet the dogs the market has backed before, and not the ones it drifts, at TAB's open. That is
    what the model learns from these inputs.
  - One fifth looks short even at BSP: dogs whose other books opened shortest against TAB over their last five win
    1.039 of the corrected BSP's expected winners. That is under two standard errors and the other fifths of the same
    input do not line up behind it, so it is not a finding yet.
- **The four new parts add almost nothing beyond Test 82's five inputs.** Together they move the distance closed from
  35.9% to 36.0%. Leaving out Test 82's five costs 0.7 points. Leaving out any new part costs nothing: each
  forecast is as good or better without it, by 0.3 points without TAB's own moves. The market's memory of a dog is mostly in one number: how far BSP moved from TAB's
  open last time.
- **The walked model is the best forecast yet**: 40.0% of the distance closed, against 39.1% for Test 82's walk, and
  log loss 1.5577 against 1.5583. Most of that gain is probably the longer fit (2,000 rounds against 1,200), not the
  new parts, since they add 0.1 points in the fixed fit. It was at the 2,000-round cap in 10 of 13 refits, so it may
  still want more.
- **It makes more winning bets than anything before it, by the fair judge.**
  - At 1.1x: 1,466 bets in 22 months (67 a month), +15.5% a bet by the corrected BSP. That is +222 units, against
    +197 for Test 82's model and +183 for Test 80's corrected blend.
  - At 1.2x: 615 bets (28 a month), +25.3% a bet, +152 units, against +127 and +123.
  - A/E is 1.002 at 1.1x: the winners came in exactly as the corrected BSP expected. The realised +17.8% is near the
    fair +15.5%.
  - At 1.2x the realised +36.2% sits above what was expected (A/E 1.057). Expect nearer +25%.
- **Both halves are positive at every ratio by both judges.** The weak spot is the same as Test 82's: 1.1x since
  February 2026 is +7.0% realised, with the expected winners (140 against 139.3) and +16.5% by the corrected BSP. The
  winners that came in were shorter-priced than usual; the bets were not worse.
- **In units a month** (one unit a bet): about +10 at 1.1x and +7 at 1.2x by the corrected BSP. The units scale with
  the stake, and what TAB lets us put on at its open is the limit, not the model.

What it means: the market's history is worth one number, not a family of them, and the walk with more rounds is a
better model than Test 82's. Nothing changes the card, and the paper tracker keeps Test 80's corrected blend. The next
step is round 66: the same model given a second look at each race 60 and 120 minutes after TAB opens, with the
morning's moves, to find bets the open did not offer.

## Test 84: a second look at each race, 60 and 120 minutes after TAB opens (17 Nov 2026, gh topaz run 44036120233, `topaz_round66.py`)

Founder: "Keep going, find more winning bets".

Every bet so far is taken at TAB's opening price. TAB's price moves after the open, toward BSP, and the other books
open. A second look later in the morning could find value the open did not offer, on dogs the open did not bet.

**The test, stated before the run.** For each race, TAB's price and the other books' prices as they stood 60 and 120
minutes after TAB's first price (from Betwatch). At each time:

- **The morning's moves**, known at that moment: TAB's move since its open (`td_tab`), the price then against TAB's
  open (`td_price`), the other books' opening prices against TAB's open (`td_books`, the books open by then) and how
  many books had opened (`td_nbooks`).
- **The same model as Test 83** (everything + the market's history), started from TAB's book at that moment instead
  of its open, with and without the morning's moves, ranked by the distance to BSP, then walked forward from
  November 2024 at up to 2,000 rounds.
- **Its bets at TAB's price at that moment**, after TAB's deduction, beside the card's blend at the same price.
- **The two looks together**: Test 83's model at TAB's open, plus this look's bets on runners the open did not bet,
  so no dog is bet twice.

Other books had opened by 60 minutes for 34% of the scored runners, and by 120 minutes for 87%. Scored on the 12,300
races (60 minutes) and 15,792 races (120 minutes) from February 2025 with TAB's price at that moment.

**TAB's price moves a long way toward BSP in the first two hours.** On the same races, TAB's open is 14.6% farther from
BSP than its price 60 minutes later, and 19.4% farther than at 120 minutes.

| forecast, distance to BSP from Feb 2025 | 60 minutes | 120 minutes |
|---|---|---|
| TAB's book then, as it is | 75.24 (0%) | 71.40 (0%) |
| TAB's book then, its favourite bias learnt | 58.97 (+21.6%) | 55.81 (+21.8%) |
| TAB's book then + the morning's moves | 58.28 (+22.5%) | 55.01 (+23.0%) |
| everything + the market's history | 46.66 (+38.0%) | 44.24 (+38.0%) |
| everything + the market's history + the morning's moves | 46.41 (+38.3%) | 43.90 (+38.5%) |
| **the same, walked forward** | **44.11 (+41.4%)** | **41.85 (+41.4%)** |

In thousandths, with the share of TAB's distance at that moment closed. In the walked model the morning's moves carry
about 7% of the gain (`td_tab` 3.7%, `td_price` 2.7%, `td_books` 0.8% at 60 minutes).

**The bets at TAB's price at that moment, flat, after TAB's deduction**, from February 2025 (22 months):

| look | model | ratio | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|---|
| 60 minutes | the card's blend | 1.1x | 1,088 | 49.5 | 1.106 | +0.3% | +2.8 | -3.7% (1.2%) | -39.3 |
| 60 minutes | the card's blend | 1.2x | 308 | 14.0 | 1.033 | -1.5% | -4.5 | +10.3% (2.8%) | +30.9 |
| 60 minutes | the card's blend | 1.3x | 115 | 5.2 | 1.234 | +21.6% | +24.8 | +24.3% (5.4%) | +27.3 |
| 60 minutes | **with the morning's moves** | 1.1x | 272 | 12.4 | 1.032 | +27.0% | +73.3 | +22.6% (2.7%) | +59.3 |
| 60 minutes | **with the morning's moves** | 1.2x | 94 | 4.3 | 1.005 | +33.3% | +31.3 | +36.7% (5.6%) | +33.4 |
| 60 minutes | **with the morning's moves** | 1.3x | 42 | 1.9 | 1.262 | +70.8% | +29.7 | +53.9% (9.2%) | +22.1 |
| 120 minutes | the card's blend | 1.1x | 1,067 | 48.5 | 1.103 | -0.7% | -7.7 | -6.6% (1.1%) | -69.1 |
| 120 minutes | the card's blend | 1.2x | 274 | 12.5 | 1.075 | -5.2% | -14.3 | -0.5% (2.6%) | -1.3 |
| 120 minutes | **with the morning's moves** | 1.1x | 175 | 8.0 | 0.909 | +13.0% | +22.7 | +19.5% (3.4%) | +33.5 |
| 120 minutes | **with the morning's moves** | 1.2x | 41 | 1.9 | 0.680 | -13.6% | -5.6 | +38.8% (8.0%) | +15.9 |

By half, the 60-minute look at 1.1x: February 2025 to January 2026, 137 bets, +19.8% a bet by the corrected BSP (SE
3.9%) and +5.6% realised (A/E 0.806); February 2026 on, 135 bets, +25.5% (SE 3.9%) and +48.6% realised (A/E 1.272).

**The two looks together**, Test 83's model at TAB's open plus the later look's bets on runners the open did not bet,
from February 2025:

| looks | ratio | bets | of them, the later look's | a week | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units | over the open alone (Test 83) |
|---|---|---|---|---|---|---|---|---|---|
| open + 60 minutes | 1.1x | 1,564 | 98 | 16.9 | +18.0% | +280.8 | +16.4% (1.3%) | +251.3 | +29.2 |
| open + 60 minutes | 1.2x | 674 | 59 | 7.3 | +37.4% | +252.4 | +26.2% (2.5%) | +171.4 | +19.9 |
| open + 60 minutes | 1.3x | 339 | 32 | 3.7 | +36.2% | +122.7 | +30.5% (4.1%) | +100.2 | +14.9 |
| open + 60 minutes | 1.5x | 110 | 11 | 1.2 | +47.6% | +52.3 | +51.8% (8.6%) | +56.0 | +6.2 |
| open + 120 minutes | 1.1x | 1,516 | 50 | 16.4 | +18.0% | +272.4 | +15.9% (1.4%) | +235.5 | +13.4 |
| open + 120 minutes | 1.2x | 630 | 15 | 6.8 | +34.8% | +219.4 | +25.7% (2.6%) | +157.6 | +6.1 |

The last column is the corrected BSP units over Test 83's open-only bets at the same ratio (+222.1, +151.5, +85.3 and
+49.8).

What it shows:

- **The card's edge is at the open, and only there.** The card's blend at TAB's price 60 minutes later loses 3.7% a bet
  at 1.1x by the corrected BSP, and 6.6% at 120 minutes, against +5.8% at the open (Test 83). TAB's price closes most
  of the gap within the first hour. This is the founder's "we will win long term on opening", measured.
- **A second look at 60 minutes adds bets the open missed, and they are good ones.** The model at that moment makes
  272 bets at 1.1x, +22.6% a bet by the corrected BSP. Most are dogs the open had already bet; 98 are new.
  - Together with the open, that is +251 units by the corrected BSP at 1.1x over 22 months, against +222 for the open
    alone: about +29 units, or 1.3 a month. At 1.2x, +20 units.
  - That is a real gain and a small one: four or five extra bets a month.
- **The 120-minute look adds less**: 50 new bets at 1.1x and +13 units, because by then TAB has moved further toward
  BSP and the books have opened. Its 1.2x bets came in well short of expectation (7 winners against 10.3).
- **The morning's moves themselves add little to the forecast.** They close 0.3 to 0.5 points more of the distance in
  the fixed fit. Most of what the second look knows is what it knew at the open; it is TAB's moved price, not new
  information, that leaves fewer bets.
- **The caveat on the halves.** The 60-minute look's realised results swing between the halves (A/E 0.806, then
  1.272) on about 135 bets each. The corrected BSP's +20% and +26% a bet are the figures to trust; the realised ones
  are noise around them.

What it means: the open is where the money is, and the card should keep taking it there. A second look at 60 minutes
is worth about four extra bets a month at +20% to +30% each. Running it live would need TAB's price an hour after each
race opens, which the card does not fetch today, so it is the founder's call whether that is worth building. Nothing
changes the card, and the paper tracker keeps Test 80's corrected blend.

## Test 85: more bets from the best model, by its own expected value, every price, and staked by the edge (17 Nov 2026, gh topaz run 44055677055, `topaz_round67.py`)

Founder: "Keep going, find more winning bets".

Test 84 found the edge is at TAB's open, so more bets have to come from the open. Test 83's model bets only inside the
card's fair-price band ($2 to $15) and by the card's ratio rule. This test looks at everything else it would bet.

**The test, stated before the run.**

- **The model's own expected value** at TAB's first price, after TAB's deduction: price paid x the model's chance - 1,
  with the model's chance over the runners that ran (Test 83's model, read from the walk cache).
- **Its bets by that expected value** (0%, 5%, 10%, 15%, 20%, 30% and over), in four bands of its own fair price:
  under $2, $2 to $15 (the card's band), $15 to $30, and $30 and over. Flat, realised and by the corrected BSP, from
  February 2025 and by half.
- **Staking**: the same bets staked by a quarter of Kelly on the model's chance (capped at 5% of the bank before
  scaling), scaled so the mean stake is one unit, beside flat.
- **A longer fit**: Test 83's inputs walked forward again with up to 4,000 rounds a refit (Test 83's walk sat at its
  2,000 cap at 10 of 13 refits).

In the card's band, an expected value of 10% or more is close to the card's 1.1x rule: 1,458 bets and +222.0 units, against
1.1x's 1,466 and +222.1.

**By expected value, each slice on its own**, Test 83's model, February 2025 on (22 months):

| fair price | expected value | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| under $2 | 0% to 5% | 556 | 25.3 | 0.992 | +1.3% | +7.2 | +1.9% (0.6%) | +10.2 |
| under $2 | 5% to 10% | 274 | 12.5 | 1.001 | +5.8% | +15.8 | +4.8% (1.0%) | +12.9 |
| under $2 | 10% to 15% | 133 | 6.0 | 0.938 | +1.6% | +2.2 | +10.1% (1.6%) | +12.8 |
| under $2 | 15% to 20% | 42 | 1.9 | 1.002 | +18.9% | +7.9 | +17.2% (3.8%) | +6.9 |
| under $2 | 20% to 30% | 33 | 1.5 | 1.121 | +46.4% | +15.3 | +29.6% (3.7%) | +9.5 |
| under $2 | 30% and over | 12 | 0.5 | 1.049 | +84.1% | +10.1 | +59.5% (13.1%) | +7.1 |
| $2 to $15 | 0% to 5% | 1,722 | 78.3 | 1.048 | +1.6% | +27.7 | -1.8% (0.7%) | -30.0 |
| $2 to $15 | 5% to 10% | 1,017 | 46.2 | 0.951 | -5.5% | -55.7 | +1.0% (1.0%) | +9.7 |
| $2 to $15 | 10% to 15% | 531 | 24.1 | 0.928 | +3.1% | +16.6 | +7.9% (1.6%) | +41.2 |
| $2 to $15 | 15% to 20% | 307 | 14.0 | 1.026 | +2.7% | +8.2 | +8.4% (2.6%) | +25.2 |
| $2 to $15 | 20% to 30% | 312 | 14.2 | 1.154 | +49.5% | +154.5 | +22.4% (3.0%) | +68.2 |
| $2 to $15 | 30% and over | 308 | 14.0 | 0.891 | +27.4% | +84.5 | +29.1% (4.3%) | +87.4 |
| $15 to $30 | 0% and over | 168 | 7.6 | | | -28.7 | | +16.5 |
| $30 and over | 0% and over | 44 | 2.0 | 0.000 | -100.0% | -44.0 | | +3.2 |

The last two rows add up their six slices: 168 bets from $15 to $30 at a corrected BSP standard error of 9 to 23
points a slice, and 44 bets at $30 and over with no winner.

**The favourites under $2, by threshold and by half** (any price less the $2-and-over rows, Test 83's model):

| expected value | period | bets | a month | realised units | corrected BSP units | corrected BSP per bet |
|---|---|---|---|---|---|---|
| 0% or more | Feb 2025 on | 1,050 | 47.7 | +58.5 | +59.3 (SE about 5.4) | +5.6% |
| 0% or more | Feb 2025 to Jan 2026 | 544 | 45.3 | +36.0 | +21.4 | +3.9% |
| 0% or more | Feb 2026 on | 506 | 50.6 | +22.5 | +37.9 | +7.5% |
| 5% or more | Feb 2025 on | 494 | 22.5 | +51.3 | +49.2 (SE about 4.3) | +10.0% |
| 5% or more | Feb 2025 to Jan 2026 | 264 | 22.0 | +28.8 | +22.4 | +8.5% |
| 5% or more | Feb 2026 on | 230 | 23.0 | +22.5 | +26.8 | +11.7% |
| 10% or more | Feb 2025 on | 220 | 10.0 | +35.5 | +36.2 (SE about 3.3) | +16.5% |

The per-bet figure here is the units over the bets, so it counts the few bets with no BSP as nothing.

**Staked by a quarter of Kelly**, the card's band, February 2025 on. The mean stake is one unit, so the units staked
equal the bets and the return per unit staked is the units over the bets:

| expected value | bets | flat: realised | flat: corrected BSP | quarter Kelly: realised | quarter Kelly: corrected BSP | largest stake |
|---|---|---|---|---|---|---|
| 0% or more | 4,197 | +235.9 (+5.6%) | +201.8 (+4.8%) | +528.4 (+12.6%) | +585.1 (+13.9%) | 6.7 units |
| 5% or more | 2,475 | +208.2 (+8.4%) | +231.8 (+9.4%) | +338.1 (+13.7%) | +397.8 (+16.1%) | 4.5 units |
| 10% or more | 1,458 | +263.9 (+18.1%) | +222.0 (+15.2%) | +281.0 (+19.3%) | +300.3 (+20.6%) | 3.6 units |
| 20% or more | 620 | +239.0 (+38.5%) | +155.6 (+25.1%) | +186.5 (+30.1%) | +182.5 (+29.4%) | 2.9 units |

**The longer fit is a little better.** Walked at up to 4,000 rounds, the refits stopped at 3,650 to 4,000 rounds (three
at the cap, ten within 100 of it). On the same clean races from February 2025, 51.31 thousandths from BSP (+40.8% of
TAB's distance closed) and a winners' log loss of 1.5568, against Test 83's 52.04 (+40.0%) and 1.5577. Its inputs by
share of gain: our model's chance 26.3%, the gap between ours and TAB's 25.6%, TAB's chance 5.5%, the tip rank 2.1%,
the track 1.5%.

**The card's ratio rule at TAB's first price, flat, both models**, February 2025 on:

| model | ratio | bets | a month | winners | corrected BSP's expected winners | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|---|
| Test 83's model | 1.1x | 1,466 | 66.6 | 341 | 340.4 | +17.8% | +261.1 | +15.5% (1.4%) | +222.1 |
| Test 83's model | 1.2x | 615 | 28.0 | 134 | 126.8 | +36.2% | +222.6 | +25.3% (2.7%) | +151.5 |
| Test 83's model | 1.3x | 307 | 14.0 | 55 | 56.1 | +28.0% | +86.0 | +28.6% (4.4%) | +85.3 |
| Test 83's model | 1.5x | 99 | 4.5 | 20 | 20.3 | +51.9% | +51.3 | +51.4% (9.3%) | +49.8 |
| **up to 4,000 rounds** | 1.1x | 1,573 | 71.5 | 371 | 365.4 | +17.2% | +271.2 | +15.2% (1.3%) | **+233.8** |
| **up to 4,000 rounds** | 1.2x | 651 | 29.6 | 147 | 133.5 | +39.7% | +258.6 | +25.4% (2.6%) | **+160.8** |
| **up to 4,000 rounds** | 1.3x | 336 | 15.3 | 64 | 63.8 | +37.9% | +127.3 | +31.5% (4.2%) | **+103.1** |
| **up to 4,000 rounds** | 1.5x | 103 | 4.7 | 20 | 21.1 | +56.6% | +58.3 | +53.9% (9.3%) | **+54.4** |

By half, corrected BSP units, Test 83's model against the longer fit: 1.1x +124.8 and +121.5 (February 2025 to January
2026), +97.3 and +112.4 (February 2026 on); 1.2x +82.0 and +91.7, then +69.5 and +69.1; 1.3x +49.4 and +61.0, then
+35.9 and +42.1.

In races with nothing scratched after TAB's open, the card's band at 10% or more: Test 83's model 1,127 bets, +14.4% a
bet (SE 1.6%), +159.4 units; the longer fit 1,212 bets, +14.2% (SE 1.5%), +168.1 units.

What it shows:

- **The favourites the card has always skipped make money at TAB's open.** Under $2 by the model's price, every
  expected-value slice is positive by the corrected BSP, and their winners came in where BSP said they would (A/E 0.94
  to 1.12). From 0% expected value, 1,050 bets in 22 months (48 a month), +59 units by the corrected BSP and +58
  realised. From 5%, 494 bets (22 a month), +49 and +51. Both halves are positive at every threshold.
  - They are small edges on short prices: +5.6% a bet from 0%, +10% from 5%. They need bigger stakes to matter, and
    TAB's limits on a short favourite at the open are unknown.
- **On the favourites the model's expected value is close to what it gets.** A 0% to 5% slice gets +1.9%, 10% to 15%
  gets +10.1%, 20% to 30% gets +29.6%.
- **From $2 to $15 it gets about seven points less than it expects.** Its 0% to 5% slice loses 1.8% a bet and its 5% to
  10% slice is level. The same error in the model's chance moves the expected value much more on an $8 dog than on a
  $1.80 one. So below 10% in the card's band there are more bets and no more money: 5% or more adds 1,017 bets and
  +9.8 units over 10% or more.
- **Over $15 is too few and too noisy to bet.** 168 bets from $15 to $30 are +16.5 units by the corrected BSP and -28.7
  realised. Two of the six slices had no winner. At $30 and over, 44 bets and no winner.
- **Staking by the edge earns more for each unit staked.** At 10% or more, a quarter of Kelly returns +20.6% a unit by
  the corrected BSP against +15.2% flat, on the same 1,458 bets, with stakes from a fraction of a unit to 3.6 units. From 0%,
  Kelly's +585 units against flat's +202 is mostly Kelly staking the high-edge bets harder; per unit staked it is
  +13.9%, a little under flat at 10% or more.
  - The Kelly table has no halves and no standard error, so how steady it is has not been measured yet.
- **The longer fit is better at every ratio over the 22 months**: +11.7 units at 1.1x, +9.3 at 1.2x and +17.8 at 1.3x
  by the corrected BSP, with 7% more bets. By half it is behind twice, by 3.3 units (1.1x, first half) and 0.4 (1.2x,
  second half). It sits at its 4,000-round cap too, so a faster learning rate or more rounds may help again,
  by less.

What it means: the clearest new bets are the favourites. Adding the model's favourites under $2 at 5% expected value or
more to the card's 1.1x bets would be about 22 more bets a month and about +49 units over 22 months by the corrected
BSP, a fifth more than the +222 the card's band makes alone. That is the next test, with the longer fit, the halves
and the Kelly standard errors measured. Nothing changes the card, and the paper tracker keeps Test 80's corrected blend.

## Test 86: the card with its favourites, one margin rule for every price, and Kelly by half (17 Nov 2026, gh topaz run 44070280405, `topaz_round68.py`)

Founder: "Keep going, find more winning bets".

Test 85 found the favourites the card has always skipped make money at TAB's open, and that from $2 to $15 the model
gets about seven points less than it expects, because the same error in its chance moves the expected value more on a
longer price. This test puts the favourites on the card and tries a rule built around that finding.

**The test, stated before the run.** Both saved models (Test 83's, and the longer fit of Test 85, its inputs walked at
up to 4,000 rounds), read from the walk cache; no new walk.

- **The favourites in detail**: the model's fair price under $1.50 and $1.50 to $2, by expected value (0%, 3%, 5%,
  10% and over), from February 2025 and by half.
- **One rule for every price**: bet when the model's chance is at least d points over the chance the price paid
  needs (1 / the price paid after TAB's deduction), d from 1 to 5 points, the model's fair price under $15. A fixed
  margin in chance asks a longer price for a bigger expected value: at 2 points, a $1.80 favourite needs about 4%, a
  $5 dog 10%, a $10 dog 20%.
- **The card with its favourites**: the card's ratio rule ($2 to $15) plus the favourites at 0% or 5% expected value.
  A dog is one bet whichever rule takes it.
- **Kelly by half**: a quarter of Kelly against flat, with a standard error, by half, by three months, the deepest
  fall from a high point (realised) and the losing months.
- **Clean races**: the same with nothing scratched after TAB's open.

Betfair has not published November, so November's bets have no corrected BSP. The flat tables count them in the bets
and the realised units; the staked tables and the three-month table leave them out.

**The favourites, the longer fit**, February 2025 on (22 months):

| fair price | expected value | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| under $1.50 | 0% or more | 236 | 10.7 | 0.999 | +7.9% | +18.8 | +5.9% (0.8%) | +13.2 |
| under $1.50 | 5% or more | 115 | 5.2 | 1.052 | +16.4% | +18.8 | +9.0% (1.2%) | +9.9 |
| $1.50 to $2 | 0% or more | 859 | 39.0 | 1.003 | +5.7% | +48.6 | +5.5% (0.7%) | +46.3 |
| $1.50 to $2 | 5% or more | 425 | 19.3 | 0.968 | +8.0% | +34.1 | +10.4% (1.1%) | +43.2 |
| under $2 | 0% or more | 1,095 | 49.8 | 1.002 | +6.2% | +67.4 | +5.6% (0.6%) | +59.5 |
| under $2 | 3% or more | 707 | 32.1 | 0.988 | +8.4% | +59.7 | +8.4% (0.8%) | +57.5 |
| under $2 | 5% or more | 540 | 24.5 | 0.990 | +9.8% | +52.9 | +10.1% (0.9%) | +53.1 |
| under $2 | 10% or more | 237 | 10.8 | 1.009 | +17.2% | +40.8 | +15.2% (1.6%) | +34.7 |

By half, under $2 from 5%: 289 bets, +8.5% a bet (SE 1.3%), +24.3 units (February 2025 to January 2026); 251 bets,
+12.1% (SE 1.2%), +28.8 units (February 2026 on). From 0%: +22.7 and +36.8. Test 83's model gives within a few units
of the same: from 5%, 494 bets and +49.2.

**One rule for every price, the longer fit**, the model's fair price under $15:

| period | margin | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | 1 point | 3,661 | 166.4 | 0.984 | +7.2% | +262.3 | +9.0% (0.7%) | +321.3 |
| Feb 2025 on | **2 points** | **2,430** | **110.5** | 0.988 | +14.2% | +346.3 | **+12.9% (0.8%)** | **+305.4** |
| Feb 2025 on | 3 points | 1,617 | 73.5 | 0.985 | +17.1% | +276.3 | +16.3% (1.1%) | +257.5 |
| Feb 2025 on | 4 points | 1,104 | 50.2 | 0.974 | +16.1% | +178.1 | +18.0% (1.3%) | +194.0 |
| Feb 2025 on | 5 points | 730 | 33.2 | 0.986 | +22.2% | +162.3 | +21.7% (1.7%) | +154.1 |
| Feb 2025 to Jan 2026 | 1 point | 2,043 | 170.2 | 0.999 | +9.0% | +183.7 | +6.9% (0.9%) | +140.8 |
| Feb 2025 to Jan 2026 | 2 points | 1,370 | 114.2 | 0.987 | +14.7% | +201.1 | +11.5% (1.1%) | +156.1 |
| Feb 2025 to Jan 2026 | 3 points | 913 | 76.1 | 0.974 | +16.2% | +147.5 | +15.4% (1.4%) | +139.5 |
| Feb 2026 on | 1 point | 1,618 | 161.8 | 0.966 | +4.9% | +78.6 | +11.7% (1.0%) | +180.5 |
| Feb 2026 on | 2 points | 1,060 | 106.0 | 0.989 | +13.7% | +145.1 | +14.8% (1.2%) | +149.3 |
| Feb 2026 on | 3 points | 704 | 70.4 | 0.998 | +18.3% | +128.8 | +17.6% (1.6%) | +118.0 |

Test 83's model at 2 points: 2,281 bets, +12.9% a bet (SE 0.9%), +287.7 units; by half +145.6 and +142.1.

**The card with its favourites, the longer fit, flat:**

| period | rule | of them favourites | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | 1.1x | 0 | 1,573 | 71.5 | 0.988 | +17.2% | +271.2 | +15.2% (1.3%) | +233.8 |
| Feb 2025 on | 1.1x + favourites from 0% | 1,081 | 2,654 | 120.6 | 0.995 | +12.4% | +328.8 | +11.1% (0.8%) | +288.4 |
| Feb 2025 on | 1.1x + favourites from 5% | 526 | 2,099 | 95.4 | 0.986 | +15.0% | +314.3 | +13.8% (1.0%) | +282.0 |
| Feb 2025 on | 1.2x | 0 | 651 | 29.6 | 1.049 | +39.7% | +258.6 | +25.4% (2.6%) | +160.8 |
| Feb 2025 on | 1.2x + favourites from 5% | 535 | 1,186 | 53.9 | 1.003 | +25.5% | +301.9 | +18.2% (1.5%) | +209.8 |
| Feb 2025 on | 1.3x + favourites from 5% | 537 | 873 | 39.7 | 0.980 | +19.9% | +173.4 | +18.1% (1.7%) | +153.4 |
| Feb 2025 to Jan 2026 | 1.1x | 0 | 907 | 75.6 | 0.994 | +21.9% | +199.0 | +13.5% (1.8%) | +121.5 |
| Feb 2025 to Jan 2026 | 1.1x + favourites from 5% | 281 | 1,188 | 99.0 | 0.993 | +18.3% | +216.9 | +12.0% (1.4%) | +142.1 |
| Feb 2026 on | 1.1x | 0 | 666 | 66.6 | 0.980 | +10.8% | +72.2 | +17.6% (2.0%) | +112.4 |
| Feb 2026 on | 1.1x + favourites from 5% | 245 | 911 | 91.1 | 0.978 | +10.7% | +97.5 | +16.1% (1.5%) | +139.9 |

Test 83's model, 1.1x + favourites from 5%: 1,946 bets, +13.9% (SE 1.1%), +264.8 units.

**By three months, the longer fit**, corrected BSP units / realised units:

| three months | 1.1x, flat | 1.1x + favourites from 5%, flat | 1.1x + favourites from 5%, quarter Kelly |
|---|---|---|---|
| Feb 2025 to Apr 2025 | +39.0 / +17.8 | +44.4 / +10.2 | +68.9 / +15.3 |
| May 2025 to Jul 2025 | +33.5 / +32.6 | +38.5 / +43.1 | +45.2 / +58.7 |
| Aug 2025 to Oct 2025 | +23.4 / +78.8 | +29.2 / +88.9 | +40.5 / +66.7 |
| Nov 2025 to Jan 2026 | +25.5 / +58.3 | +29.9 / +63.7 | +36.4 / +30.4 |
| Feb 2026 to Apr 2026 | +31.4 / -33.6 | +40.2 / -29.9 | +51.7 / -10.2 |
| May 2026 to Jul 2026 | +20.5 / +18.2 | +27.2 / +25.2 | +35.4 / +51.1 |
| Aug 2026 to Oct 2026 | +60.4 / +78.1 | +72.5 / +87.9 | +71.3 / +100.3 |

**Flat against a quarter of Kelly, the longer fit**, bets with a corrected BSP (stakes scaled to a mean of one unit
from February 2025, so the units staked are close to the bets):

| rule | period | staking | bets | corrected BSP per unit staked (SE) | corrected BSP units | realised units | luck in the realised units (SD) | largest stake | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1x | Feb 2025 on | flat | 1,539 | +15.2% (1.3%) | +233.8 | +250.2 | 94.9 | 1.0 | 47.5 | 6 of 22 |
| 1.1x | Feb 2025 on | quarter Kelly | 1,539 | +21.4% (1.6%) | +329.4 | +284.4 | 91.5 | 3.5 | 44.6 | 5 of 22 |
| 1.1x | Feb 2025 to Jan 2026 | flat | 901 | +13.5% (1.8%) | +121.5 | +187.5 | 71.9 | 1.0 | 44.6 | 3 of 12 |
| 1.1x | Feb 2025 to Jan 2026 | quarter Kelly | 901 | +20.8% (2.2%) | +190.6 | +153.5 | 70.6 | 3.5 | 44.6 | 2 of 12 |
| 1.1x | Feb 2026 on | flat | 638 | +17.6% (2.0%) | +112.4 | +62.7 | 62.0 | 1.0 | 47.5 | 3 of 10 |
| 1.1x | Feb 2026 on | quarter Kelly | 638 | +22.3% (2.3%) | +138.7 | +130.9 | 58.1 | 3.5 | 32.9 | 3 of 10 |
| 1.1x + favourites from 5% | Feb 2025 on | flat | 2,050 | +13.8% (1.0%) | +282.0 | +289.0 | 97.1 | 1.0 | 44.3 | 6 of 22 |
| 1.1x + favourites from 5% | Feb 2025 on | quarter Kelly | 2,050 | +17.1% (1.0%) | +349.4 | +312.4 | 78.9 | 2.7 | 38.7 | 3 of 22 |
| 1.1x + favourites from 5% | Feb 2025 to Jan 2026 | flat | 1,180 | +12.0% (1.4%) | +142.1 | +205.8 | 73.5 | 1.0 | 44.3 | 3 of 12 |
| 1.1x + favourites from 5% | Feb 2025 to Jan 2026 | quarter Kelly | 1,180 | +16.1% (1.5%) | +191.0 | +171.1 | 60.9 | 2.7 | 38.7 | 2 of 12 |
| 1.1x + favourites from 5% | Feb 2026 on | flat | 870 | +16.1% (1.5%) | +139.9 | +83.2 | 63.5 | 1.0 | 44.1 | 3 of 10 |
| 1.1x + favourites from 5% | Feb 2026 on | quarter Kelly | 870 | +18.5% (1.4%) | +158.4 | +141.2 | 50.2 | 2.7 | 27.4 | 1 of 10 |

"Luck" is how far the realised units would swing from luck alone if the corrected BSP's chances were the truth (one
standard deviation). The deepest fall runs within the period, in date order.

**Clean races** (nothing scratched after TAB's open), the longer fit, flat, February 2025 on: 1.1x, 1,212 bets, +14.2%
a bet (SE 1.5%), +168.1 units; 1.1x + favourites from 5%, 1,496 bets, +13.5% (SE 1.2%), +198.4 units.

What it shows:

- **The favourites hold with the longer fit**: from 5%, 540 bets (24 a month), +53.1 units by the corrected BSP and
  +52.9 realised, both halves positive (+24.3 and +28.8). Most of it is $1.50 to $2 (425 bets, +43.2). Under $1.50 is
  smaller (115 bets, +9.9).
- **Putting them on the card adds bets and units in both halves.** 1.1x + favourites from 5%: 2,099 bets (95 a month)
  and +282.0 units, against 1.1x alone, 1,573 bets and +233.8. That is 526 more bets and +48.2 units, +20.6 in the first
  half and +27.5 in the second. It holds in clean races (+30.3 units).
- **A fixed margin in chance is the best rule found.** At 2 points the longer fit makes 2,430 bets (110 a month, 54%
  more than the card's 1.1x), +12.9% a bet (SE 0.8%), +305.4 units by the corrected BSP and +346.3 realised.
  - That is +71.6 units over the card's 1.1x (+31%), and it is ahead in both halves: +156.1 against +121.5, and +149.3
    against +112.4.
  - It beats the card with its favourites by 331 bets and +23.4 units.
  - At 1 point it makes 3,661 bets (166 a month), but the 1,231 extra bets add only +15.9 units, about +1% each.
  - It works because it asks a long price for more, where the model's errors are biggest, and a short price for less,
    where they are small. That is Test 85's finding turned into a rule.
- **Every three months is positive by the corrected BSP**, on all three rules (+20.5 to +72.5 units a quarter for the
  flat rules). Realised, one quarter lost: February to April 2026, -33.6 units on the card's 1.1x against +31.4 expected.
  That is about two standard deviations of luck short (an estimate: the quarter's luck was not printed).
- **A quarter of Kelly is better in both halves**, per unit staked by the corrected BSP: 1.1x +20.8% and +22.3% against
  flat's +13.5% and +17.6%; with the favourites, +16.1% and +18.5% against +12.0% and +16.1%.
  - It is also steadier. With the favourites its luck is 78.9 units against flat's 97.1, its deepest fall 38.7 units
    against 44.3, and it lost 3 months of 22 against 6.
  - Realised, Kelly made less than flat in the first half (+171.1 against +205.8, with the favourites). That is inside
    the luck in either figure (60 to 74 units).
- **The longer fit gives a few more units than Test 83's** at each rule, the same as Test 85 found.

What it means: there are more winning bets at TAB's open than the card takes, and they are where Test 85 said: the
favourites, and a rule that asks long prices for more. The strongest card found so far is the longer fit at a 2-point
margin: about 110 bets a month, +13% a bet by the corrected BSP, both halves ahead of the card's 1.1x by about +35
units each. Staked by a quarter of Kelly it should do better again, but that combination has not been run yet.

All of these models read TAB's opening book, so they can only price a race once TAB opens. The card is priced the
night before, so taking these bets live means pricing each race again once TAB opens, which the card does not do
today. Building that, first on paper, is the founder's call. Nothing changes the card.

## Test 87: the 2-point margin rule, taken apart and staked (17 Nov 2026, gh topaz run 44075853820, `topaz_round69.py`)

Founder: "Keep going, find more winning bets".

Test 86 found the best rule so far: bet when the model's chance is at least 2 points over the chance TAB's first price
(after the deduction) needs. With the longer fit it made 2,430 bets in 22 months and +305.4 units by the corrected BSP.
This test takes it apart (where its bets sit, the margin and the price cap around it, and a margin that grows with the
price) and stakes it by a quarter of Kelly. Both saved models; no new walk.

**Where the 2-point margin's bets sit**, the longer fit, by its fair price, flat:

| period | fair price | bets | a month | A/E | realised flat ROI | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| Feb 2025 on | under $2 | 669 | 30.4 | 0.983 | +8.2% | +54.8 | +8.7% (0.8%) | +56.3 |
| Feb 2025 on | $2 to $4 | 1,189 | 54.0 | 0.969 | +8.9% | +105.5 | +11.6% (1.0%) | +135.0 |
| Feb 2025 on | $4 to $8 | 472 | 21.5 | 1.087 | +25.9% | +122.0 | +20.2% (2.8%) | +93.4 |
| Feb 2025 on | $8 to $15 | 100 | 4.5 | 1.160 | +63.9% | +63.9 | +21.6% (8.7%) | +20.7 |
| Feb 2025 to Jan 2026 | under $2 | 349 | 29.1 | 1.018 | +9.4% | +32.9 | +7.1% (1.1%) | +24.6 |
| Feb 2025 to Jan 2026 | $2 to $4 | 701 | 58.4 | 0.923 | +4.2% | +29.2 | +10.3% (1.3%) | +71.6 |
| Feb 2025 to Jan 2026 | $4 to $8 | 260 | 21.7 | 1.146 | +34.7% | +90.2 | +19.3% (3.8%) | +50.1 |
| Feb 2025 to Jan 2026 | $8 to $15 | 60 | 5.0 | 1.357 | +81.5% | +48.9 | +16.5% (10.9%) | +9.7 |
| Feb 2026 on | under $2 | 320 | 32.0 | 0.946 | +6.9% | +22.0 | +10.5% (1.1%) | +31.7 |
| Feb 2026 on | $2 to $4 | 488 | 48.8 | 1.034 | +15.6% | +76.3 | +13.6% (1.5%) | +63.4 |
| Feb 2026 on | $4 to $8 | 212 | 21.2 | 1.015 | +15.0% | +31.9 | +21.3% (4.0%) | +43.3 |
| Feb 2026 on | $8 to $15 | 40 | 4.0 | 0.866 | +37.5% | +15.0 | +29.7% (14.4%) | +11.0 |

**The margin and the price cap around 2 points**, flat, corrected BSP units (bets):

| rule | Feb 2025 on | Feb 2025 to Jan 2026 | Feb 2026 on | per bet, Feb 2025 on (SE) |
|---|---|---|---|---|
| the longer fit, 1.5 points | +320.4 (2,986) | +147.1 (1,658) | +173.2 (1,328) | +11.0% (0.7%) |
| the longer fit, **2 points** | **+305.4 (2,430)** | +156.1 (1,370) | +149.3 (1,060) | +12.9% (0.8%) |
| the longer fit, 2.5 points | +274.0 (1,997) | +139.9 (1,144) | +134.1 (853) | +14.0% (0.9%) |
| Test 83's model, 1.5 points | +301.6 (2,830) | +143.9 (1,589) | +157.6 (1,241) | +10.9% (0.8%) |
| Test 83's model, 2 points | +287.7 (2,281) | +145.6 (1,285) | +142.1 (996) | +12.9% (0.9%) |
| Test 83's model, 2.5 points | +254.8 (1,820) | +135.2 (1,048) | +119.7 (772) | +14.3% (1.0%) |
| the longer fit, 2 points, fair price under $10 | +300.6 (2,387) | +155.7 (1,346) | +144.9 (1,041) | +12.9% (0.8%) |
| the longer fit, 2 points, fair price under $20 | +307.8 (2,435) | +158.9 (1,374) | +148.8 (1,061) | +12.9% (0.8%) |

**A margin that grows with the price's own spread** (the model's chance at least k x sqrt(need x (1 - need)) over the
chance needed), the longer fit, under $15, flat:

| k | bets | a month | realised units | corrected BSP per bet (SE) | corrected BSP units | Feb 2025 to Jan 2026 | Feb 2026 on |
|---|---|---|---|---|---|---|---|
| 0.03 | 3,307 | 150.3 | +298.4 | +9.7% (0.7%) | +312.1 | +140.4 | +171.7 |
| 0.04 | 2,791 | 126.9 | +289.1 | +11.6% (0.8%) | +315.5 | +150.1 | +165.5 |
| 0.05 | 2,343 | 106.5 | +331.4 | +13.4% (0.9%) | +305.8 | +155.7 | +150.1 |
| 0.06 | 1,963 | 89.2 | +351.5 | +15.4% (1.0%) | +295.6 | +160.4 | +135.2 |
| 0.08 | 1,400 | 63.6 | +335.0 | +18.3% (1.3%) | +249.9 | +140.8 | +109.1 |

**Flat against a quarter of Kelly, the longer fit**, bets with a corrected BSP (February 2025 to October 2026, 21
months; November has none yet):

| rule | period | staking | bets | corrected BSP per unit staked (SE) | corrected BSP units | realised units | luck in the realised units (SD) | largest stake | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1x | Feb 2025 on | flat | 1,539 | +15.2% (1.3%) | +233.8 | +250.2 | 94.9 | 1.0 | 48.0 | 6 of 21 |
| 1.1x | Feb 2025 on | quarter Kelly | 1,539 | +21.4% (1.6%) | +329.4 | +284.4 | 91.5 | 3.5 | 44.6 | 5 of 21 |
| 1.1x + favourites from 5% | Feb 2025 on | flat | 2,050 | +13.8% (1.0%) | +282.0 | +289.0 | 97.1 | 1.0 | 47.7 | 6 of 21 |
| 1.1x + favourites from 5% | Feb 2025 on | quarter Kelly | 2,050 | +17.1% (1.0%) | +349.4 | +312.4 | 78.9 | 2.7 | 38.7 | 4 of 21 |
| **2 points** | Feb 2025 on | flat | 2,372 | +12.9% (0.8%) | +305.4 | +321.1 | 88.4 | 1.0 | 33.4 | 5 of 21 |
| **2 points** | Feb 2025 on | **quarter Kelly** | 2,372 | **+15.4% (0.9%)** | **+365.0** | +323.2 | 79.6 | 2.7 | 42.0 | 3 of 21 |
| 2 points | Feb 2025 to Jan 2026 | flat | 1,362 | +11.5% (1.1%) | +156.1 | +190.1 | 67.2 | 1.0 | 32.4 | 2 of 12 |
| 2 points | Feb 2025 to Jan 2026 | quarter Kelly | 1,362 | +14.5% (1.3%) | +197.6 | +170.9 | 61.5 | 2.7 | 42.0 | 2 of 12 |
| 2 points | Feb 2026 on | flat | 1,010 | +14.8% (1.2%) | +149.3 | +131.0 | 57.5 | 1.0 | 33.4 | 3 of 9 |
| 2 points | Feb 2026 on | quarter Kelly | 1,010 | +16.7% (1.2%) | +167.3 | +152.3 | 50.5 | 2.7 | 30.1 | 1 of 9 |

The deepest fall and the losing months here count only bets with a corrected BSP, so November is out. Test 86 counted
November's bets in both (6 of 22 losing months for 1.1x flat).

**By three months, the longer fit**, corrected BSP units / realised units:

| three months | 1.1x, flat | 2 points, flat | 2 points, quarter Kelly |
|---|---|---|---|
| Feb 2025 to Apr 2025 | +39.0 / +17.8 | +47.7 / +15.1 | +68.9 / +12.4 |
| May 2025 to Jul 2025 | +33.5 / +32.6 | +44.7 / +51.7 | +49.2 / +64.0 |
| Aug 2025 to Oct 2025 | +23.4 / +78.8 | +35.9 / +91.2 | +43.1 / +67.9 |
| Nov 2025 to Jan 2026 | +25.5 / +58.3 | +27.8 / +32.0 | +36.4 / +26.5 |
| Feb 2026 to Apr 2026 | +31.4 / -33.6 | +46.9 / +12.9 | +55.3 / +0.9 |
| May 2026 to Jul 2026 | +20.5 / +18.2 | +31.3 / +18.7 | +38.3 / +49.1 |
| Aug 2026 to Oct 2026 | +60.4 / +78.1 | +71.1 / +99.4 | +73.7 / +102.3 |

**Clean races** (nothing scratched after TAB's open), the longer fit, flat, February 2025 on: 1.1x, 1,212 bets, +14.2%
a bet (SE 1.5%), +168.1 units; 1.5 points, 2,091 bets, +10.4% (SE 0.9%), +212.8; 2 points, 1,693 bets, +12.2% (SE
1.0%), +201.5; 2.5 points, 1,371 bets, +13.5% (SE 1.2%), +180.5.

What it shows:

- **The 2-point margin wins at every price.** Every fair-price band is positive by the corrected BSP in both halves.
  - Three in four of its bets are under $4: 669 favourites under $2 (+56.3 units) and 1,189 from $2 to $4 (+135.0).
    The card's 1.1x rule has never bet a dog under $2, and its $2 to $4 bets need 10% expected value where the margin
    asks about 4% to 9%.
  - The $4 to $8 bets are the richest a bet (+20.2%). Above $8 the margin asks 20% or more, so only 100 bets pass.
- **2 points is the right margin.** 1.5 points adds 556 bets for +15.0 units (about +2.7% each) and is behind 2 points
  in the first half. 2.5 points drops 433 bets and 31.4 units. The price cap barely matters: under $10, +300.6; under
  $20, +307.8.
- **A margin that grows with the price gives the same as a fixed one.** At the same number of bets (k 0.05, 2,343
  bets) it makes +305.8 units against the fixed margin's +305.4. The simple rule stays.
- **Staked by a quarter of Kelly, the 2-point margin makes the most of anything tested**: +365.0 units by the
  corrected BSP over 21 months, +15.4% for each unit staked.
  - That is +59.6 over the same bets flat, ahead in both halves (+14.5% and +16.7% a unit against +11.5% and +14.8%).
  - It is +131.2 over the card's 1.1x flat (+233.8), 56% more.
  - Realised, it made +323.2 against flat's +321.1, with less luck in it (79.6 against 88.4), and 3 losing months of
    21 against 5. Its deepest fall was deeper, 42.0 units against 33.4.
- **The 2-point margin had no losing quarter in the seven measured, realised or by the corrected BSP.** Its worst was +12.9 realised
  (February to April 2026), the quarter the card's 1.1x lost 33.6.
- **It holds in clean races**: 1,693 bets and +201.5 units, against 1.1x's 1,212 and +168.1.

What it means: the best card found is the longer fit at a 2-point margin, staked by a quarter of Kelly. It makes about
113 bets a month (26 a week) and, by the corrected BSP, about +17 units a month. The card's 1.1x makes about 73 bets
and +11 units a month. Like every model since Test 80 it reads TAB's opening book, so it can only price a race once
TAB opens, which the card does not do today. Tracking it on paper first is the founder's call. Nothing changes the
card.

## Test 88: the longer fit, let run further (17 Nov 2026, gh topaz run 44080355910, `topaz_round70.py`)

Founder: "Keep going, find more winning bets".

Test 87's best card is the longer fit (Test 83's inputs walked at a learning rate of 0.02, up to 4,000 rounds a refit)
at a 2-point margin, staked by a quarter of Kelly. Its refits still stopped at or near the 4,000-round cap, so the fit
wanted more. Twice the rounds would double the time, so this walk doubles the learning rate instead (0.04, up to
4,000 rounds a refit), which reaches about as far as 8,000 rounds at 0.02. Same inputs, same refit dates, saved as
`corr_r70` in the walk cache (walk-44080355910).

**The walk.** Thirteen refits chose 1,600 to 4,000 rounds. Five stopped at the 4,000 cap and one at 3,975, so six of
thirteen still wanted more. Its inputs by share of gain lead with ours against TAB (lp_ours 23.3%, gap 22.2%,
lp_tab 5.1%), then the first tip's rank (2.2%) and the track (1.9%).

**Distance to BSP**, February 2025 on, clean races, the same races for both: the learning rate 0.04 fit 50.96
thousandths (it closes 41.2% of TAB's distance to BSP), winners' log loss 1.5562; the longer fit 51.31 (40.8%),
1.5568.

**The margin rule**, fair price under $15, flat, corrected BSP units (bets):

| rule | Feb 2025 on | Feb 2025 to Jan 2026 | Feb 2026 on | per bet, Feb 2025 on (SE) | realised units | A/E |
|---|---|---|---|---|---|---|
| the longer fit, 1.5 points | +320.4 (2,986) | +147.1 (1,658) | +173.2 (1,328) | +11.0% (0.7%) | +365.0 | 0.992 |
| the longer fit, 2 points | +305.4 (2,430) | +156.1 (1,370) | +149.3 (1,060) | +12.9% (0.8%) | +346.3 | 0.988 |
| the longer fit, 2.5 points | +274.0 (1,997) | +139.9 (1,144) | +134.1 (853) | +14.0% (0.9%) | +334.9 | 0.993 |
| learning rate 0.04, 1.5 points | +328.2 (3,243) | +152.1 (1,788) | +176.1 (1,455) | +10.4% (0.7%) | +325.5 | 0.988 |
| learning rate 0.04, **2 points** | **+325.4 (2,640)** | +163.5 (1,470) | +161.9 (1,170) | +12.6% (0.8%) | +372.9 | 0.999 |
| learning rate 0.04, 2.5 points | +291.8 (2,145) | +149.7 (1,183) | +142.0 (962) | +13.9% (0.9%) | +321.0 | 0.990 |

**The 2-point margin, flat against a quarter of Kelly**, bets with a corrected BSP (February 2025 to October 2026, 21
months):

| model | period | staking | bets | corrected BSP per unit staked (SE) | corrected BSP units | realised units | luck in the realised units (SD) | largest stake | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|---|---|
| the longer fit | Feb 2025 on | flat | 2,372 | +12.9% (0.8%) | +305.4 | +321.1 | 88.4 | 1.0 | 33.4 | 5 of 21 |
| the longer fit | Feb 2025 on | quarter Kelly | 2,372 | +15.4% (0.9%) | +365.0 | +323.2 | 79.6 | 2.7 | 42.0 | 3 of 21 |
| learning rate 0.04 | Feb 2025 on | flat | 2,580 | +12.6% (0.8%) | +325.4 | +350.5 | 93.0 | 1.0 | 41.5 | 5 of 21 |
| learning rate 0.04 | Feb 2025 on | **quarter Kelly** | 2,580 | **+15.1% (0.9%)** | **+388.8** | +351.4 | 83.5 | 2.7 | 39.7 | 3 of 21 |
| learning rate 0.04 | Feb 2025 to Jan 2026 | flat | 1,462 | +11.2% (1.1%) | +163.5 | +227.2 | 70.2 | 1.0 | 41.5 | 2 of 12 |
| learning rate 0.04 | Feb 2025 to Jan 2026 | quarter Kelly | 1,458 | +14.1% (1.2%) | +205.1 | +197.8 | 64.0 | 2.7 | 39.7 | 2 of 12 |
| learning rate 0.04 | Feb 2026 on | flat | 1,118 | +14.5% (1.1%) | +161.9 | +123.3 | 61.0 | 1.0 | 38.2 | 3 of 9 |
| learning rate 0.04 | Feb 2026 on | quarter Kelly | 1,118 | +16.4% (1.2%) | +183.6 | +153.6 | 53.6 | 2.7 | 29.8 | 1 of 9 |

The longer fit's halves are in Test 87 (quarter Kelly: +197.6 and +167.3).

**By three months, the 2-point margin, quarter Kelly**, corrected BSP units / realised units:

| three months | the longer fit | learning rate 0.04 |
|---|---|---|
| Feb 2025 to Apr 2025 | +68.9 / +12.4 | +73.3 / +25.0 |
| May 2025 to Jul 2025 | +49.2 / +64.0 | +50.1 / +59.5 |
| Aug 2025 to Oct 2025 | +43.1 / +67.9 | +41.3 / +74.3 |
| Nov 2025 to Jan 2026 | +36.4 / +26.5 | +40.4 / +39.0 |
| Feb 2026 to Apr 2026 | +55.3 / +0.9 | +59.0 / +11.5 |
| May 2026 to Jul 2026 | +38.3 / +49.1 | +45.0 / +49.2 |
| Aug 2026 to Oct 2026 | +73.7 / +102.3 | +79.6 / +93.0 |

What it shows:

- **Fitting further is a small, steady gain.** The learning rate 0.04 fit sits a little closer to BSP (50.96
  thousandths against 51.31) and makes more at the 2-point margin, in both halves.
  - Flat: +325.4 units against +305.4, from 2,640 bets against 2,430.
  - A quarter of Kelly: +388.8 against +365.0, about 6.5% more.
- **The gain is spread, not lumped.** By the corrected BSP the faster fit is ahead in six of the seven quarters. It is
  behind only from August to October 2025, by 1.8 units. Realised, it is ahead in five of seven.
- **The margin stays at 2 points.** At 1.5 points the faster fit adds 603 bets for +2.8 units by the corrected BSP, and
  realised it makes less (+325.5 against +372.9). At 2.5 points it drops 495 bets and 33.6 units.
- **The steps are not shrinking yet.** Flat at 2 points, Test 83's model made +287.7. The longer fit made +305.4
  (+17.7), and this fit makes +325.4 (+20.0). Six of its thirteen refits still stopped at or near the cap.
- **How sure:** the two models bet mostly the same dogs, so the gap between them is smaller than either total's
  standard error (about 23 units). Being ahead in both halves and six of seven quarters is the evidence it is real;
  a paired test was not run.
- **No losing quarter, again.** Both models made money in every three months, by the corrected BSP and realised. The
  faster fit's worst realised quarter was +11.5 (February to April 2026). It had 3 losing months of 21, and its
  deepest fall was 39.7 units.

What it means: the best card found is now the learning rate 0.04 fit at a 2-point margin, staked by a quarter of
Kelly. It makes about 123 bets a month (28 a week) and, by the corrected BSP, about +18.5 units a month. The card's
1.1x makes about 73 bets and +11 units a month. The step is small but has come out the same way twice, so the next
round fits further again. It still reads TAB's opening book, so live use still needs a race priced after TAB opens.
Nothing changes the card.

## Test 89: the fit pushed further two ways, and fits averaged (17 Nov 2026, gh topaz runs 44098015090 and 44098029602, `topaz_round71.py`)

Founder: "Keep going, find more winning bets".

Test 88 ended with six of its thirteen refits still stopping at or near the round cap, so the fit still wanted more.
This round runs two walks, side by side, against Test 88's fit. Both use the same inputs, refit dates and learning
rate (0.04):

- **Twice the rounds** (71a): up to 8,000 rounds a refit, 15 leaves. Saved as `corr_r71a` in walk-44098015090.
- **Bigger trees** (71b): 31 leaves, up to 4,000 rounds. Saved as `corr_r71b` in walk-44098029602.

Each walk is also averaged with Test 88's fit, chance by chance.

**The walks.**
- Twice the rounds: its refits chose 1,600 to 8,000 rounds. Two stopped at the 8,000 cap and one at 7,975, so the cap
  no longer binds most refits.
- Bigger trees: its refits chose 950 to 4,000 rounds. Two stopped at the cap and two more within 75 rounds of it.
- Both lead their inputs, by share of gain, the same way Test 88's fit does: ours against TAB (lp_ours 20 to 21%,
  gap 19 to 20%, lp_tab 4.7%), then the track and the first tip's rank (about 2% each).

**Distance to BSP**, February 2025 on, clean races, the same races for all:

| model | distance to BSP (thousandths) | of TAB's distance closed | winners' log loss |
|---|---|---|---|
| Test 88's fit | 50.96 | +41.2% | 1.5562 |
| twice the rounds | 50.77 | +41.4% | 1.5557 |
| bigger trees | 50.72 | +41.5% | 1.5558 |
| Test 88's fit and twice the rounds, averaged | 50.79 | +41.4% | 1.5559 |
| Test 88's fit and bigger trees, averaged | **50.61** | **+41.6%** | 1.5558 |

**The margin rule**, fair price under $15, flat, February 2025 on. Units are by the corrected BSP, with bets in
brackets:

| model | 1.5 points | 2 points | 2 points, Feb 2025 to Jan 2026 | 2 points, Feb 2026 on | 2 points, per bet (SE) | 2 points, realised units | A/E |
|---|---|---|---|---|---|---|---|
| Test 88's fit | +328.2 (3,243) | +325.4 (2,640) | +163.5 | +161.9 | +12.6% (0.8%) | +372.9 | 0.999 |
| twice the rounds | +335.6 (3,437) | +326.4 (2,846) | +162.1 | +164.3 | +11.8% (0.8%) | +299.4 | 0.987 |
| bigger trees | +321.5 (3,416) | +325.3 (2,777) | +156.7 | +168.6 | +12.0% (0.8%) | +330.4 | 0.993 |
| Test 88's fit and twice the rounds, averaged | +334.4 (3,310) | +324.7 (2,713) | +163.4 | +161.3 | +12.3% (0.8%) | +322.3 | 0.988 |
| Test 88's fit and bigger trees, averaged | +329.1 (3,243) | +326.5 (2,616) | +155.7 | +170.7 | +12.8% (0.8%) | +312.7 | 0.983 |

**The 2-point margin, a quarter of Kelly** (stakes scaled to a mean of one unit), bets with a corrected BSP,
February 2025 to October 2026, 21 months:

| model | bets | corrected BSP per unit staked (SE) | corrected BSP units | Feb 2025 to Jan 2026 | Feb 2026 on | realised units | luck in the realised units (SD) | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|---|
| Test 88's fit | 2,580 | +15.1% (0.9%) | +388.8 | +205.1 | +183.6 | **+351.4** | 83.5 | 39.7 | 3 of 21 |
| twice the rounds | 2,774 | +14.3% (0.8%) | +397.3 | +207.3 | +189.9 | +335.1 | 86.2 | 40.6 | 3 of 21 |
| bigger trees | 2,703 | +14.7% (0.8%) | **+397.8** | +205.9 | +191.9 | +338.5 | 84.5 | 48.1 | 4 of 21 |
| Test 88's fit and twice the rounds, averaged | 2,647 | +14.8% (0.8%) | +392.5 | +206.7 | +185.8 | +338.1 | 84.4 | 40.1 | 3 of 21 |
| Test 88's fit and bigger trees, averaged | 2,553 | +15.4% (0.9%) | +393.0 | +205.0 | +188.0 | +327.5 | 82.5 | 40.0 | 3 of 21 |

**By three months, the 2-point margin, quarter Kelly**, corrected BSP units / realised units:

| three months | Test 88's fit | twice the rounds | bigger trees |
|---|---|---|---|
| Feb 2025 to Apr 2025 | +73.3 / +25.0 | +72.4 / +20.2 | +71.5 / +12.2 |
| May 2025 to Jul 2025 | +50.1 / +59.5 | +47.5 / +58.1 | +46.8 / +55.7 |
| Aug 2025 to Oct 2025 | +41.3 / +74.3 | +45.1 / +74.2 | +45.5 / +81.1 |
| Nov 2025 to Jan 2026 | +40.4 / +39.0 | +42.4 / +35.9 | +42.1 / +42.9 |
| Feb 2026 to Apr 2026 | +59.0 / +11.5 | +60.9 / +6.5 | +58.9 / +0.2 |
| May 2026 to Jul 2026 | +45.0 / +49.2 | +47.3 / +47.5 | +49.5 / +43.1 |
| Aug 2026 to Oct 2026 | +79.6 / +93.0 | +81.7 / +92.8 | +83.6 / +103.2 |

What it shows:

- **Fitting further has stopped paying on bets.** Both new fits sit a little closer to BSP than Test 88's fit (50.77
  and 50.72 against 50.96), so the fit is still improving. On bets the results are level:
  - Flat at 2 points, all three are within 1.1 units of each other (+325.3 to +326.4).
  - At a quarter of Kelly, both new fits make about 9 units more by the corrected BSP (+397.3 and +397.8 against
    +388.8) and 13 to 16 units less realised (+335.1 and +338.5 against +351.4).
  - Every one of these gaps is well inside a total's standard error of about 23 units.
- **The new fits bet more dogs at the same total.** At 2 points, twice the rounds takes 206 more bets than Test 88's
  fit and bigger trees 137 more, for the same corrected BSP units, so each bet is worth a little less (+11.8% and
  +12.0% a bet against +12.6%).
- **Averaging gets the closest to BSP yet.** Test 88's fit and bigger trees, averaged, is 50.61 thousandths, the best
  of any model so far (+41.6% of TAB's distance closed). On bets it is level again: +326.5 flat and +393.0 at quarter
  Kelly. It bets the fewest dogs (2,616 at 2 points) at the highest rate per bet (+12.8%).
- **Twice the rounds and Test 88's fit average to nothing new** (50.79 against twice the rounds alone at 50.77). Those
  two are likely the same trees grown further, so they make the same mistakes. Bigger trees are a different shape, so
  their mistakes partly cancel.
- **A/E is under 1 for every new model** (0.983 to 0.993, against 0.999 for Test 88's fit): slightly fewer winners
  than the corrected BSP expected. At a quarter of Kelly the four new models' realised units sit 54 to 66 units below
  their corrected BSP units, against 37 for Test 88's fit. The luck SD is 82 to 86 units, so that gap is within luck,
  not a sign the new models are worse.
- **No losing quarter.** Every model made money in every three months by the corrected BSP, and realised too. The
  worst realised quarter was bigger trees from February to April 2026, at +0.2 units.

What it means: the card's best model stays Test 88's fit at a 2-point margin, staked by a quarter of Kelly. The two new
fits are not better on bets, and both cost more to fit. Pushing the same inputs further has now reached the point where
each step moves the result by less than its error. More winning bets will have to come from elsewhere: more data,
more bets at smaller edges, or other markets. Round 72 tests the first two cheaply. It averages all three fits, and
keeps the 2-point bets' stakes fixed while adding the dogs at lower margins at their own smaller stakes. Nothing changes
the card.

## Test 90: the fits averaged, and more bets at the same Kelly (17 Nov 2026, gh topaz run 44141851338, `topaz_round72.py`)

Founder: "Keep going, find more winning bets".

Test 89 left two cheap questions, both answered here from the three saved fits with no new walk:

- **Do all three fits averaged beat any one?** The fits are Test 88's fit, twice the rounds and bigger trees.
- **Does betting smaller edges add money?** A quarter of Kelly already stakes a small edge lightly. This test fixes the
  stake scale once, so the 2-point bets' mean stake is one unit, and lowers the margin to 1.5, 1, 0.5 and 0 points. The
  2-point bets keep exactly the stakes they had, and each extra dog adds its own smaller stake. Whatever the lower
  margins add is the extra dogs' own money. Bets are kept only where the quarter-Kelly stake is above zero.

The workflow can now read a second saved walk (`WALK_ALSO`), so the two walks run side by side in Test 89 were read
together.

**Distance to BSP**, February 2025 on, clean races (83,187 runners in 11,593 races; TAB's first price 86.70
thousandths):

| model | distance to BSP (thousandths) | of TAB's distance closed | winners' log loss |
|---|---|---|---|
| Test 88's fit | 50.96 | +41.2% | 1.5562 |
| twice the rounds | 50.77 | +41.4% | 1.5557 |
| bigger trees | 50.72 | +41.5% | 1.5558 |
| Test 88's fit and twice the rounds, averaged | 50.79 | +41.4% | 1.5559 |
| Test 88's fit and bigger trees, averaged | 50.61 | +41.6% | 1.5558 |
| twice the rounds and bigger trees, averaged | **50.52** | **+41.7%** | **1.5555** |
| all three averaged | 50.58 | +41.7% | 1.5557 |

**The margin rule, flat**, fair price under $15, February 2025 on, corrected BSP units (bets):

| model | margin | Feb 2025 on | Feb 2025 to Jan 2026 | Feb 2026 on | per bet (SE) | realised units | A/E |
|---|---|---|---|---|---|---|---|
| Test 88's fit | 2 points | +325.4 (2,640) | +163.5 | +161.9 | +12.6% (0.8%) | +372.9 | 0.999 |
| Test 88's fit | 1.5 points | +328.2 (3,243) | +152.1 | +176.1 | +10.4% (0.7%) | +325.5 | 0.988 |
| all three averaged | 2 points | +326.4 (2,683) | +157.2 | +169.2 | +12.5% (0.8%) | +312.5 | 0.980 |
| all three averaged | 1.5 points | +338.0 (3,287) | +160.9 | +177.0 | +10.5% (0.7%) | +282.8 | 0.979 |

**A quarter of Kelly at one scale**, the margin lowered, bets with a corrected BSP, February 2025 to October 2026 (21
months):

| model | margin, fair price cap | bets | units staked | corrected BSP per unit staked (SE) | corrected BSP units | Feb 2025 to Jan 2026 | Feb 2026 on | realised units | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|---|---|
| Test 88's fit | **2 points, under $15** | 2,580 | 2,576 | +15.1% (0.9%) | **+388.8** | +205.1 | +183.6 | **+351.4** | 39.7 | 3 of 21 |
| Test 88's fit | 1.5 points, under $15 | 3,170 | 2,790 | +14.0% (0.8%) | +390.5 | +201.9 | +188.6 | +336.7 | 43.9 | 3 of 21 |
| Test 88's fit | 1 point, under $15 | 3,838 | 2,956 | +13.3% (0.8%) | +392.5 | +200.3 | +192.2 | +320.9 | 44.5 | 5 of 21 |
| Test 88's fit | 0.5 points, under $15 | 4,722 | 3,088 | +12.7% (0.7%) | +391.5 | +198.0 | +193.5 | +320.5 | 47.3 | 5 of 21 |
| Test 88's fit | 0 points, under $15 | 5,767 | 3,136 | +12.4% (0.7%) | +390.4 | +196.6 | +193.8 | +323.2 | 47.1 | 3 of 21 |
| Test 88's fit | 1 point, under $40 | 3,880 | 2,966 | +13.3% (0.8%) | +394.7 | +201.5 | +193.1 | +321.3 | 45.3 | 4 of 21 |
| all three averaged | 2 points, under $15 | 2,620 | 2,615 | +15.1% (0.8%) | +395.8 | +206.6 | +189.3 | +330.5 | 34.9 | 3 of 21 |
| all three averaged | 1.5 points, under $15 | 3,204 | 2,825 | +14.2% (0.8%) | +400.2 | +207.6 | +192.6 | +325.9 | 46.2 | 4 of 21 |
| all three averaged | 1 point, under $15 | 3,916 | 3,005 | +13.3% (0.7%) | +400.3 | +204.5 | +195.7 | +328.5 | 46.4 | 5 of 21 |
| all three averaged | 0.5 points, under $15 | 4,770 | 3,134 | +12.7% (0.7%) | +398.4 | +201.5 | +197.0 | +326.0 | 47.3 | 3 of 21 |
| all three averaged | 0 points, under $15 | 5,849 | 3,184 | +12.5% (0.7%) | +398.0 | +200.7 | +197.3 | +327.0 | 46.7 | 3 of 21 |
| all three averaged | 1 point, under $40 | 3,964 | 3,016 | +13.3% (0.7%) | +402.5 | +205.5 | +196.9 | +327.5 | 47.4 | 4 of 21 |

The largest stake is 2.7 units in every row; the luck in the realised units is 84 to 86 units (SD) in every row.

**By three months, a quarter of Kelly at one scale**, corrected BSP units / realised units:

| three months | Test 88's fit, 2 points | Test 88's fit, 1 point | Test 88's fit, 0 points | all three averaged, 2 points | all three averaged, 1 point | all three averaged, 0 points |
|---|---|---|---|---|---|---|
| Feb 2025 to Apr 2025 | +73.3 / +25.0 | +71.5 / +18.7 | +70.0 / +18.7 | +72.1 / +26.7 | +71.9 / +16.5 | +70.4 / +17.0 |
| May 2025 to Jul 2025 | +50.1 / +59.5 | +49.2 / +56.4 | +48.1 / +58.6 | +48.5 / +47.7 | +48.5 / +55.0 | +47.1 / +56.7 |
| Aug 2025 to Oct 2025 | +41.3 / +74.3 | +41.3 / +74.0 | +40.5 / +69.8 | +44.3 / +77.3 | +43.7 / +74.4 | +43.2 / +74.7 |
| Nov 2025 to Jan 2026 | +40.4 / +39.0 | +38.4 / +33.0 | +38.0 / +30.8 | +41.7 / +33.5 | +40.5 / +37.6 | +40.0 / +34.1 |
| Feb 2026 to Apr 2026 | +59.0 / +11.5 | +63.0 / +1.7 | +63.4 / +5.3 | +60.0 / +1.8 | +61.6 / -2.0 | +62.4 / -0.3 |
| May 2026 to Jul 2026 | +45.0 / +49.2 | +44.5 / +38.4 | +45.2 / +41.0 | +48.0 / +46.4 | +48.0 / +41.7 | +48.0 / +43.7 |
| Aug 2026 to Oct 2026 | +79.6 / +93.0 | +84.7 / +98.7 | +85.2 / +99.2 | +81.2 / +97.1 | +86.2 / +105.2 | +86.9 / +101.0 |

What it shows:

- **Smaller edges add bets, not money.** For Test 88's fit, going from 2 points to 0 adds 3,187 bets (2,580 to 5,767)
  and 560 units staked, for +1.6 units by the corrected BSP. That is +0.3% on the extra stake. Going to 1 point adds
  1,258 bets and 380 units staked, for +3.7 units (+1.0%). In realised units the lower margins make 28 to 31 units
  less. By TAB's opening price, the dogs with an edge of 0 to 2 points are worth about nothing: their edge is
  about the size of the model's own error.
- **Lower margins lose in the first year and gain in the second**, for Test 88's fit at 0 points against 2:
  - February 2025 to January 2026: −8.5 units.
  - February 2026 on: +10.2 units, from +4.4 in February to April 2026 and +5.6 in August to October 2026.
  - That fits a model whose small edges get more real as later refits train on more data. It is a hint, not a
    finding: 10 units is well inside the noise.
- **All three fits averaged is level with Test 88's fit.**
  - It sits closer to BSP: 50.58 thousandths against 50.96.
  - At 2 points and a quarter of Kelly, by the corrected BSP: +395.8 against +388.8.
  - Realised: +330.5 against +351.4.
  - Flat at 2 points: +326.4 against +325.4.
  - Its best row is 1 point under $40, at +402.5 from 3,964 bets, and it realised +327.5.
  - None of these gaps is outside a total's standard error of about 23 units.
- **The closest to BSP of any model yet** is twice the rounds and bigger trees, averaged: 50.52 thousandths, 41.7% of
  TAB's distance to BSP closed. That distance has improved by about 0.8 thousandths across Tests 88 to 90 without
  changing the bets.
- **No model or margin lost money in any three months by the corrected BSP.** Realised, all three averaged lost 2.0
  units at 1 point and 0.3 at 0 points from February to April 2026, the only two losing quarters in the table.

What it means: the card's best stays Test 88's fit at a 2-point margin, under $15, staked by a quarter of Kelly. That
is about 123 bets a month for about +18.5 units a month by the corrected BSP. The bigger questions behind "more
winning bets" now have answers:

- Fitting harder does not add money (Test 89).
- Averaging fits does not add money (this test).
- Smaller edges at the same price do not add money (this test).

The 2-point margin already takes almost all the money there is in TAB's opening book, for this model. More money will
need more races, a second price per race, or new information the model does not yet have. Nothing changes the card.

## Test 91: the best model at every bookmaker's first price (18 Nov 2026, gh topaz run 44146374086, `topaz_round73.py`)

Founder: "Keep going, find more winning bets".

Tests 89 and 90 found no more money at TAB's open from fitting harder, averaging fits or betting smaller edges. The
other bookmakers price every race too, and each opens on its own, so their first prices are a second chance to bet.
Test 81 tried them on the card's blend, where they added little at its low ratios. They had never been tried on Test
88's fit or its margin rule.

**The test, stated before the run.** Test 88's fit, February 2025 on, bets with a corrected BSP, a quarter of Kelly at
one scale (TAB's 2-point bets' mean stake is one unit), and the deduction priced as at TAB.

- **One price at a time.** The 2-point margin, fair price under $15, at:
  - TAB's first price;
  - Ladbrokes' first price;
  - Sportsbet's first price;
  - the best first price of those two;
  - the best first price of all three.
- **A second chance.** TAB's open's 2-point bets as they are, plus, on dogs TAB's open did not bet, the best of
  Ladbrokes' and Sportsbet's first prices, where it clears 1.5, 2, 3 or 5 points. Each dog is bet once.

The model's chance is read from TAB's opening book. Ladbrokes and Sportsbet open a median 1.6 hours after TAB (97% and
95% of runners priced), so by then the market may have moved while the model has not. The corrected BSP judges whatever
that costs.

**One price at a time**, the 2-point margin, February 2025 to October 2026:

| price | bets | units staked | corrected BSP per unit staked (SE) | corrected BSP units | Feb 2025 to Jan 2026 | Feb 2026 on | realised units | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|---|
| **TAB's first price** | 2,580 | 2,576 | **+15.1% (0.9%)** | **+388.8** | +205.1 | +183.6 | +351.4 | 39.7 | 3 of 21 |
| Ladbrokes' first price | 2,524 | 2,364 | +4.6% (0.7%) | +108.9 | +55.6 | +53.3 | +200.1 | 49.0 | 8 of 21 |
| Sportsbet's first price | 2,508 | 2,483 | +5.3% (0.7%) | +131.3 | +88.0 | +43.2 | +163.2 | 79.4 | 11 of 21 |
| the best of Ladbrokes' and Sportsbet's | 3,177 | 3,087 | +6.8% (0.7%) | +209.2 | +136.1 | +73.1 | +254.0 | 83.1 | 10 of 21 |
| the best of all three | 4,157 | 4,162 | +12.1% (0.6%) | +502.7 | +291.1 | +211.6 | +522.4 | 49.1 | 3 of 21 |

The best of all three cannot really be bet. It takes TAB's price on some dogs and a later book's on others, chosen
knowing both prices. TAB's first price is usually gone by the time the others open, so this row is a ceiling, not a
plan.

**A second chance**, TAB's open's 2-point bets plus the best of Ladbrokes' and Sportsbet's first prices on dogs TAB's
open did not bet:

| second chance's margin | the extra bets | their units staked | their corrected BSP per unit staked (SE) | their corrected BSP units | their realised units | their losing months | the two together: corrected BSP units | the two together: realised units |
|---|---|---|---|---|---|---|---|---|
| 1.5 points | 2,118 | 1,475 | +2.0% (0.8%) | +29.4 | -74.6 | 13 of 21 | +418.2 | +276.9 |
| 2 points | 1,577 | 1,285 | +2.6% (1.0%) | +33.3 | -61.0 | 14 of 21 | +422.1 | +290.4 |
| 3 points | 909 | 959 | +4.6% (1.2%) | +44.3 | -38.2 | 14 of 21 | +433.1 | +313.2 |
| 5 points | 331 | 509 | +9.7% (2.1%) | +49.3 | -7.0 | 12 of 21 | +438.1 | +344.4 |

At every margin the extra bets did better by the corrected BSP in the first year than in the second:

| second chance's margin | Feb 2025 to Jan 2026 | Feb 2026 on |
|---|---|---|
| 2 points | +32.0 (+3.7% a unit) | +1.3 (+0.3%) |
| 5 points | +41.0 (+11.0%) | +8.3 (+6.1%) |

**By three months**, the 2-point margin, corrected BSP units / realised units:

| three months | TAB's open | the extra bets | the two together |
|---|---|---|---|
| Feb 2025 to Apr 2025 | +73.3 / +25.0 | +27.8 / +12.4 | +101.1 / +37.4 |
| May 2025 to Jul 2025 | +50.1 / +59.5 | +14.4 / +42.9 | +64.5 / +102.4 |
| Aug 2025 to Oct 2025 | +41.3 / +74.3 | -5.8 / -30.0 | +35.5 / +44.3 |
| Nov 2025 to Jan 2026 | +40.4 / +39.0 | -4.5 / -5.8 | +36.0 / +33.2 |
| Feb 2026 to Apr 2026 | +59.0 / +11.5 | -5.5 / -16.0 | +53.5 / -4.5 |
| May 2026 to Jul 2026 | +45.0 / +49.2 | -1.1 / -44.5 | +43.9 / +4.7 |
| Aug 2026 to Oct 2026 | +79.6 / +93.0 | +7.9 / -20.1 | +87.5 / +72.8 |

What it shows:

- **The edge lives at TAB's open.** The same model and the same rule earn +15.1% a unit at TAB's first price and
  +4.6% to +5.3% at Ladbrokes' and Sportsbet's, about a third as much. The other books open 1.6 hours later, after the
  market has moved, and their first prices already carry what the model was going to find.
- **The other books' first prices are still positive on their own**, about 7 standard errors above zero by the
  corrected BSP. They add little, though, and they are rough:
  - Sportsbet's first price had 11 losing months of 21 and a deepest fall of 79.4 units.
  - It realised -37.3 units from February 2026.
- **The second chance adds almost nothing.** At 2 points, the extra 1,577 bets made +33.3 units by the corrected BSP
  and lost 61.0 realised. At 5 points the extra 331 bets made +49.3 by the corrected BSP (+9.7% a unit, SE 2.1%) and
  lost 7.0 realised.
- **The second chance has faded.** At every margin, almost all of its corrected BSP units came in the first year:
  - At 2 points it has been -5.8 to +7.9 a quarter since August 2025.
  - Its realised units have been negative in five quarters running.
- **The best of all three is a ceiling, not a plan.** It would make +502.7 by the corrected BSP, against +388.8 for
  TAB's open alone. Getting it needs the choice between TAB's price and a later book's made knowing both, and TAB's
  first price has usually moved by the time the others open.

What it means: this confirms the founder's thesis, "we will win long term on opening". TAB's open is where the model's
edge is, about three times what it is at the other books' first prices. A second chance at the other books is worth at
most a few units a month by the corrected BSP, nothing realised, and it is fading, so it is not worth the accounts it
would need. The card's best stays Test 88's fit at TAB's first price, 2-point margin, under $15, a quarter of Kelly.
Nothing changes the card.

More money now needs more races. Topaz holds every state and Betfair's ANZ files carry their BSPs, but GRV approved
our Topaz key for Victoria only: no other state's Topaz data is pulled until GRV says yes (founder, 20 Dec 2026: "we
don't have permission yet"). Test 112 measured the other states' TAB opens with Betwatch and Betfair alone.

## Test 92: the edge TAB cannot limit, at midday (18 Nov 2026, gh topaz run 44201947355, `topaz_round74.py`)

Founder, on the edge at TAB's open: "they wont let big limits on that". Then: "Yep run it".

TAB limits accounts that win, and a bet at TAB's open is the one it protects itself against most. Greyhound Racing
Victoria's minimum bet limit makes an approved operator lay a fixed-odds win bet on a Victorian greyhound race up to
a set amount, once per runner per customer per race, however the account has done. GRV's wagering FAQ says the
conditions apply to bets placed after midday where the meeting's first race starts at 2pm or later.

Not confirmed here, because grv.org.au is outside this session's network:
- the amounts (one source gives $500 at country meetings, $1,000 at metropolitan meetings and $2,000 at Group 1);
- the rule for meetings that start before 2pm.

**The test, stated before the run.** Test 88's fit, February 2025 on, bets with a corrected BSP, a quarter of Kelly at
one scale (TAB's open's 2-point bets' mean stake is one unit). It reports:
- when TAB opens each race;
- where the open's 2-point bets fall against the midday rule;
- at meetings from 2pm, TAB's price at the first moment the limit applies. That is midday, or TAB's open when TAB
  opens after midday, with the deduction for dogs scratched after that moment. It is tested with the model as it
  stood at TAB's open, and with the model moved by TAB's own move since the open;
- what the bets would make staked to win $1,000 at a metropolitan meeting and $500 elsewhere.

The price history runs to 12 November, so nothing since the live tracker began is in it.

**When TAB opens**, races since February 2025 (17,205 with an opening and a start time; 76% at meetings whose first
race starts at 2pm or later):

| races | TAB opens, Melbourne clock (10th / 25th / median / 75th / 90th percentile) | hours before the race (median) | TAB opens after midday |
|---|---|---|---|
| all | 07:05 / 07:17 / 07:25 / 07:36 / 07:57 | 10.6 | 2% |
| meetings from 2pm | 07:06 / 07:17 / 07:25 / 07:35 / 07:57 | 11.7 | 1% |
| meetings before 2pm | 07:03 / 07:17 / 07:27 / 07:38 / 08:02 | 5.7 | 3% |

**Where TAB's open's 2-point bets fall**, February 2025 to October 2026:

| where | bets | corrected BSP per unit staked (SE) | corrected BSP units | realised units |
|---|---|---|---|---|
| meeting from 2pm, TAB opens after midday: the limit already applies | 45 | +31.4% (6.6%) | +13.0 | +4.6 |
| meeting from 2pm, TAB opens before midday | 1,879 | +14.5% (1.0%) | +271.9 | +238.1 |
| meeting before 2pm: rule not confirmed | 656 | +15.8% (1.5%) | +103.9 | +108.7 |

**At meetings from 2pm, the first moment the limit applies** (25,102 races), a quarter of Kelly at one scale:

| price | bets | corrected BSP per unit staked (SE) | corrected BSP units | Feb 2025 to Jan 2026 | Feb 2026 on | realised units | deepest fall, realised | losing months |
|---|---|---|---|---|---|---|---|---|
| **TAB's open, the same races** | 1,924 | **+14.8% (1.0%)** | **+284.9** | +149.3 | +135.5 | +242.7 | 35.8 | 5 of 21 |
| the limit's moment, the model at TAB's open | 2,220 | -0.2% (0.7%) | -3.4 | -23.4 | +20.0 | -56.7 | 144.2 | 10 of 21 |
| the limit's moment, the model moved by TAB's move | 1,751 | +1.0% (0.7%) | +15.9 | -6.8 | +22.7 | -31.0 | 79.7 | 9 of 21 |

**By three months**, corrected BSP units / realised units:

| three months | TAB's open, the same races | the limit's moment, the model at TAB's open | the limit's moment, the model moved by TAB's move |
|---|---|---|---|
| Feb 2025 to Apr 2025 | +54.9 / +4.0 | -6.1 / -79.4 | -0.0 / -61.3 |
| May 2025 to Jul 2025 | +34.6 / +32.2 | -1.1 / +7.2 | -2.1 / +3.4 |
| Aug 2025 to Oct 2025 | +29.3 / +55.7 | -14.4 / -30.6 | -6.3 / +5.7 |
| Nov 2025 to Jan 2026 | +30.6 / +29.4 | -1.9 / +35.9 | +1.7 / +7.4 |
| Feb 2026 to Apr 2026 | +40.7 / +7.4 | +8.7 / -60.3 | +12.6 / -27.7 |
| May 2026 to Jul 2026 | +35.2 / +47.9 | +9.7 / +45.5 | +4.1 / +20.0 |
| Aug 2026 to Oct 2026 | +59.6 / +66.1 | +1.6 / +25.0 | +6.0 / +21.5 |

**Staked to win the minimum**, $1,000 at a metropolitan meeting (Sandown on a Thursday night, The Meadows on a Saturday
night) and $500 elsewhere, meetings from 2pm, February 2025 on, a month:

| price | bets | dollars staked | expected dollars, corrected BSP | realised dollars | luck in the realised dollars (SD) |
|---|---|---|---|---|---|
| TAB's open, the same races | 1,924 | 30,261 | +2,487 | +1,928 | 858 |
| the limit's moment, the model at TAB's open | 2,220 | 28,022 | -596 | -1,128 | 816 |
| the limit's moment, the model moved by TAB's move | 1,751 | 26,139 | -90 | -417 | 797 |

What it shows:

- **TAB opens Victorian greyhounds at about 7:25am**, 10.6 hours before a median race, and 98% of races open before
  midday. So almost every bet at TAB's open is placed before the minimum bet limit applies, and TAB may limit it.
- **By midday the edge is gone.** At meetings from 2pm the same model makes +14.8% a unit at TAB's open and -0.2% at
  TAB's midday price (+1.0% when the model is moved by TAB's own move). Four and a half hours of TAB's market takes
  out what the model knew at 7:25am.
- **The bets the limit already protects are too few to matter.** Only 45 of the 2,580 2-point bets opened after midday
  at a meeting from 2pm. They made +13.0 units by the corrected BSP in 21 months.
- **The prize at the open is real money, if TAB lets it be taken.** Staked to win $500 a bet, or $1,000 at a metro
  meeting, the open's bets at meetings from 2pm stake about $30,000 a month. By the corrected BSP that is worth about
  +$2,500 a month, and it realised +$1,928. At midday, the same staking is worth about nothing (-$596 and -$90 by the
  corrected BSP).

What it means: the founder is right to worry about limits. The edge exists only at TAB's opening price, about 7:25am,
before the minimum bet limit applies, and it is gone by midday when the limit would protect a bet. The size that can
be taken at the open is TAB's to decide, account by account. A model fitted to TAB's midday book with the morning's
moves (as Test 84 did at 60 and 120 minutes) has not been tried. Test 84 found its second look worth about four bets
a month, so a midday model is unlikely to be worth much. Nothing changes the card.

## Test 93: how fast is fast enough at TAB's open (18 Nov 2026, gh topaz run 44206550780, `topaz_round75.py`)

Founder: "Wait so how would we bet this at the open".

Every bet so far is judged at TAB's first price. This test places the same bets later: the bet is decided at TAB's
open and placed 0, 5, 15, 30 or 60 minutes after the race's market opened. It is taken at TAB's price at that moment,
with TAB's deduction for the dogs scratched after it. February 2025 to October 2026, bets with a corrected BSP.

Three ways of betting:
- **Test 88's fit, placed only if it still clears.** The 2-point margin, a quarter of Kelly on one scale, the bet
  placed only if TAB's price then still clears 2 points, at the stake for that price.
- **Test 88's fit at whatever the price is.** The open's bets at the open's stakes, at TAB's price then.
- **The corrected blend.** 1.1x, flat, the bet placed only if TAB's price then is still at least 1.1x the fair price.

**What the edge is worth, by how late the bet goes on:**

| model and rule | minutes after TAB's open | bets | of the open's bets | units staked | corrected BSP per unit staked (SE) | corrected BSP units | realised units |
|---|---|---|---|---|---|---|---|
| Test 88's fit, only if it still clears | **0** | 2,580 | 100% | 2,576 | **+15.1% (0.9%)** | **+388.8** | +351.4 |
| Test 88's fit, only if it still clears | 5 | 2,190 | 85% | 2,224 | +10.8% (0.8%) | +241.2 | +236.0 |
| Test 88's fit, only if it still clears | 15 | 1,971 | 76% | 2,039 | +7.9% (0.8%) | +161.7 | +219.0 |
| Test 88's fit, only if it still clears | 30 | 1,923 | 75% | 1,997 | +7.6% (0.8%) | +152.5 | +199.0 |
| Test 88's fit, only if it still clears | 60 | 1,857 | 72% | 1,952 | +7.4% (0.8%) | +144.7 | +200.4 |
| Test 88's fit, at whatever the price is | 5 | 2,544 | 99% | 2,544 | +10.0% (0.7%) | +253.8 | +239.9 |
| Test 88's fit, at whatever the price is | 15 | 2,545 | 99% | 2,544 | +6.8% (0.7%) | +173.7 | +202.8 |
| Test 88's fit, at whatever the price is | 60 | 2,549 | 99% | 2,547 | +5.5% (0.6%) | +140.9 | +169.7 |
| the corrected blend, only if it still clears | **0** | 1,347 | 100% | 1,347 | **+13.6% (1.4%)** | **+183.3** | +191.1 |
| the corrected blend, only if it still clears | 5 | 1,112 | 83% | 1,112 | +7.5% (1.4%) | +83.1 | +97.8 |
| the corrected blend, only if it still clears | 15 | 985 | 73% | 985 | +3.9% (1.4%) | +38.4 | +86.8 |
| the corrected blend, only if it still clears | 60 | 919 | 68% | 919 | +2.6% (1.6%) | +23.8 | +78.4 |

**What became of TAB's first price on the open's bets:**

| minutes after TAB's open | bets | the same | shorter | longer | gone |
|---|---|---|---|---|---|
| 5 | Test 88's fit, 2 points | 76% | 17% | 6% | 1% |
| 5 | the corrected blend, 1.1x | 73% | 18% | 7% | 1% |
| 15 | Test 88's fit, 2 points | 61% | 28% | 9% | 1% |
| 15 | the corrected blend, 1.1x | 58% | 30% | 10% | 1% |
| 60 | Test 88's fit, 2 points | 51% | 37% | 11% | 1% |
| 60 | the corrected blend, 1.1x | 50% | 37% | 12% | 1% |

What it shows:

- **Five minutes costs about two fifths of the money.** Test 88's fit at TAB's first price makes +388.8 units by the
  corrected BSP. Placed five minutes later, only where it still clears, it makes +241.2 (+10.8% a unit). After 15
  minutes it makes +161.7, and after that it barely changes (+144.7 at an hour).
- **The corrected blend loses more, faster.** It falls from +183.3 at the open to +83.1 at five minutes and +38.4 at
  fifteen.
- **The prices that move first are the ones that matter.** In the first five minutes 17% of the model's bets
  shortened, and they carried much of the value. The bets whose price stood are worth less.
- **Realised units fall less than the corrected BSP's** (+351 at the open, +236 at five minutes, +219 at fifteen).
  The two judges agree on the shape: most of the edge goes in the first five to fifteen minutes.

What it means: the edge has to be taken in the first seconds after TAB opens. A phone alert, or a job that reads
TAB's prices and then sends bets, gives up 40% to 60% of the money. The way to bet it is an order loaded into BetMatic
before TAB opens (a market-open bet fires within a couple of seconds of the open). That needs each dog's minimum price
decided before TAB's price exists, which is what Test 94 measures. Nothing changes the card.

## Test 94: the order sheet with no TAB price in it (18 Nov 2026, gh topaz run 44207733242, `topaz_round76.py`)

Founder: "whats our profit on back test without tabs price".

An order loaded into BetMatic before TAB opens fires within a couple of seconds of the open, at TAB's first price, if
that price is at or above the order's minimum. A sheet built from our own price alone needs nothing from TAB: each
dog's minimum is a multiple of our own fair price, known the night before.

**The test.** February 2025 to October 2026, bets with a corrected BSP, every bet at TAB's first price after its
deduction. The sheet uses our own price, with Isolynx and without (our chance over TAB's field at its first price):
- a bet when TAB's first price is at least 1.1x, 1.2x, 1.3x, 1.5x or 2x our fair price, our fair price $2 to $15, flat;
- the 2-point margin on our own chance, at a quarter of Kelly on Test 88's scale.

Beside them are the two models that need TAB's opening book.

| rule | bets | a month | corrected BSP per unit staked (SE) | corrected BSP units | Feb 2025 to Jan 2026 | Feb 2026 on | realised units | losing months |
|---|---|---|---|---|---|---|---|---|
| the sheet: ours with Isolynx, 1.1x | 10,311 | 469 | -12.3% (0.4%) | -1,267.8 | -648.1 | -619.7 | -941.4 | 17 of 21 |
| the sheet: ours with Isolynx, 1.2x | 6,949 | 316 | -10.1% (0.5%) | -702.7 | -349.0 | -353.6 | -412.2 | 14 of 21 |
| the sheet: ours with Isolynx, 1.3x | 4,650 | 211 | -8.1% (0.7%) | -377.2 | -178.8 | -198.4 | -260.4 | 14 of 21 |
| the sheet: ours with Isolynx, 1.5x | 2,140 | 97 | -3.5% (1.2%) | -75.8 | -31.3 | -44.6 | +36.6 | 11 of 21 |
| the sheet: ours with Isolynx, 2x | 394 | 18 | +11.4% (3.6%) | +44.9 | +24.5 | +20.4 | -17.5 | 11 of 21 |
| the sheet: ours with Isolynx, 2 points, quarter Kelly | 8,904 | 405 | -2.4% (0.5%) | -218.1 | -82.1 | -136.0 | -11.4 | 8 of 21 |
| the sheet: ours without Isolynx, 1.1x | 10,532 | 479 | -14.1% (0.4%) | -1,483.5 | -762.6 | -720.8 | -1,049.8 | 17 of 21 |
| the sheet: ours without Isolynx, 1.5x | 2,223 | 101 | -5.4% (1.1%) | -119.5 | -53.7 | -65.8 | -99.3 | 13 of 21 |
| the sheet: ours without Isolynx, 2x | 414 | 19 | +9.4% (3.6%) | +39.0 | +21.2 | +17.8 | +49.5 | 11 of 21 |
| the sheet: ours without Isolynx, 2 points, quarter Kelly | 9,003 | 409 | -3.9% (0.5%) | -352.6 | -149.9 | -202.6 | -271.1 | 11 of 21 |
| **needs TAB's book: Test 88's fit, 2 points, quarter Kelly** | 2,580 | 117 | **+15.1% (0.9%)** | **+388.8** | +205.1 | +183.6 | +351.4 | 3 of 21 |
| needs TAB's book: the corrected blend, 1.1x | 1,347 | 61 | +13.6% (1.4%) | +183.3 | +97.3 | +86.0 | +191.1 | 8 of 21 |

What it shows:

- **Our own price alone loses at TAB's open.** Betting every dog TAB opens at 1.1x our fair price or more makes
  about 470 bets a month at -12.3% a unit by the corrected BSP, -1,268 units in 21 months (-941 realised). The loss
  shrinks as the ratio rises, and only at 2x does it turn positive: 18 bets a month, +11.4% a unit (SE 3.6%) by the
  corrected BSP, and -17.5 realised.
- **The disagreements are mostly our mistakes.** Where our price alone says TAB is too generous, the corrected BSP
  usually sides with TAB. On their own the two are about equally good: the live tracker's first read gave log loss
  1.585 for ours and 1.592 for TAB's first book, 6 to 12 November. So the dogs where they disagree carry both models'
  errors, and a sheet built on ours alone bets every one of ours.
- **The edge comes from putting the two together.** Test 88's fit reads ours against TAB's opening book and the
  market's history. It bets 117 dogs a month at +15.1% a unit: a quarter as many bets as the 1.1x sheet, with the
  opposite sign. Our model is worth something only beside TAB's price.

What it means: an order sheet with no TAB price in it does not work. With Test 93, the bet needs TAB's opening price
and has to go on within seconds of it. The two ways to do that are:

- **React to TAB's open within seconds.** For example, BetMatic's live odds feed (its WebSocket, which BetMatic
  switches on by request) read by a program running from about 7am. It would price each race in a second and send
  bets at once.
- **A sheet that estimates the blend in advance.** It would predict where TAB will open the rest of each field and
  set each dog's minimum TAB price from that. The dog's own TAB price is the trigger either way, so this may keep
  most of the edge. It has not been tested. It needs the correction models saved month by month, which the walks do
  not do yet.

Nothing changes the card.

## Test 95: the first minutes after TAB's open (18 Nov 2026, gh topaz run 44212051375, `topaz_round75.py`, ROUND75_TIMES=0,1,2,3,5)

Founder, on BetMatic's live odds: "doesn't that cost extra?" BetMatic's own notes say its "Get live odds" can take up
to a minute to answer. This is Test 93 again at 1, 2, 3 and 5 minutes after TAB's open, to see what a minute costs.

| model and rule | minutes after TAB's open | bets | of the open's bets | corrected BSP per unit staked (SE) | corrected BSP units | of the open's units | realised units |
|---|---|---|---|---|---|---|---|
| Test 88's fit, only if it still clears | 0 | 2,580 | 100% | +15.1% (0.9%) | +388.8 | 100% | +351.4 |
| Test 88's fit, only if it still clears | **1** | 2,449 | 95% | +13.7% (0.8%) | **+335.9** | **86%** | +333.6 |
| Test 88's fit, only if it still clears | 2 | 2,426 | 94% | +13.3% (0.8%) | +324.5 | 83% | +317.6 |
| Test 88's fit, only if it still clears | 3 | 2,270 | 88% | +11.7% (0.8%) | +267.7 | 69% | +248.8 |
| Test 88's fit, only if it still clears | 5 | 2,190 | 85% | +10.8% (0.8%) | +241.2 | 62% | +236.0 |
| the corrected blend, only if it still clears | 0 | 1,347 | 100% | +13.6% (1.4%) | +183.3 | 100% | +191.1 |
| the corrected blend, only if it still clears | 1 | 1,264 | 94% | +11.7% (1.4%) | +148.5 | 81% | +179.5 |
| the corrected blend, only if it still clears | 2 | 1,245 | 92% | +11.1% (1.4%) | +138.5 | 76% | +171.2 |
| the corrected blend, only if it still clears | 3 | 1,157 | 86% | +8.5% (1.4%) | +98.1 | 54% | +107.0 |
| the corrected blend, only if it still clears | 5 | 1,112 | 83% | +7.5% (1.4%) | +83.1 | 45% | +97.8 |

TAB's first price on Test 88's 2-point bets was unchanged after 1 minute on 93% of them, after 2 minutes on 92%,
after 3 minutes on 82% and after 5 minutes on 76%.

What it shows:

- **A minute keeps most of it.** Placed a minute after TAB's open, Test 88's fit keeps 86% of its corrected BSP units
  (+335.9 of +388.8) and 95% of realised (+333.6 of +351.4). Two minutes keeps 83%.
- **The third minute is where it goes.** Between 2 and 3 minutes, the bets whose price TAB has already cut go from 5%
  to 12%, and the units fall from +324.5 to +267.7. TAB's first corrections come about three minutes after the open.
- **The open is as Betwatch saw it.** Betwatch's first TAB price may itself come a little after TAB's real open, so
  "0 minutes" here is Betwatch's first sight of the price.

What it means: a program that sees TAB's open through BetMatic's live odds and bets within a minute or two keeps 80%
to 86% of the edge. Past three minutes it starts to cost a third or more. Nothing changes the card.

## Test 96: the running line, and today's draw against it, in our own price (18 Nov 2026, gh topaz run 44210201808, `topaz_round77.py`)

Founder, on You Good: "it was slow out, went around horses down the straight, stayed to the outside ... if it draws 1,
it can't win today, but was box 6 in that price"; "make it as complicated as possible".

Our own price had never seen a dog's running line against today's box. The one input meant for it (topaz_v2's
`map_rail_vs_box`) read a column nothing builds, so it was blank in every model. `topaz_lines.add_lines` builds 82
inputs, every one from runs on earlier days:
- **Topaz's comment codes.** Every word on at least 0.5% of runs, as the share of the last 10 runs carrying it.
- **GRV's run-line and jump codes**, the same way.
- **The run-line code in metres from the rail**, against dogs drawn in the same box at the same track and distance,
  from tracked runs before February 2025.
- **The dog's own tracked rail distances** against its box: on average, at the jump, at its closest, and at 100, 200
  and 300 m.
- **Today's draw against the lines**: the line rank against the box rank (`clash`); the dogs either side, their lines,
  their early speed and the gaps to them; whether they will come across it (`squeeze`); how many quicker dogs drawn
  inside it run wider (`crossers_in`); how many quicker dogs want its lane (`contention`); and a slow beginner's clash.

Ours with Isolynx was walked again with them, on the same refit dates (saved as walk_a0e86c9a2f5330d5, 131 minutes).

**What was found:**
- Topaz's `comment` is GRV's analyst comment ("has early speed, can lead from here"), not the stewards' report. Its
  commonest words are TO, HERE, IN, CAN, THE, PLACE, EARLY, DANGER, DRAW, SAFE and so on.
- GRV's run-line code is NORMAL on 96% of runs, WIDE on 3% and RAILER on 1%. On tracked runs a WIDE code runs +0.98 m
  wider than its box, and a NORMAL one +0.05 m.
- Isolynx gives the rail distance at the jump, 100, 200 and 300 m on 94% to 95% of tracked runs.
- A running line is known for 93% of runners.

**Distance to BSP**, February 2025 on, clean races (83,187 runners):

| price | distance to BSP (thousandths) | of TAB's distance closed | winners' log loss |
|---|---|---|---|
| TAB's first book | 86.70 | | 1.5913 |
| ours as saved | 91.37 | -5.4% | 1.5935 |
| ours with the lines | 91.17 | -5.2% | 1.5924 |

**Actual wins against expected**, February 2025 on, runners with a corrected BSP:

| dogs | runners | wins | A/E vs ours as saved | A/E vs ours with the lines | A/E vs TAB's first book | A/E vs the corrected BSP | SE |
|---|---|---|---|---|---|---|---|
| a wide runner drawn inside (clash 3 or more) | 19,920 | 2,826 | 1.003 | 1.016 | **0.960** | 1.019 | 0.019 |
| wider than drawn (clash 1 or 2) | 26,012 | 3,892 | 1.017 | 1.017 | 1.005 | 1.010 | 0.016 |
| drawn about where it runs | 18,984 | 2,857 | 1.025 | 1.014 | 1.033 | 1.014 | 0.019 |
| a railer drawn wide (clash -3 or less) | 21,872 | 2,969 | 0.971 | 0.975 | 0.992 | 0.983 | 0.018 |
| squeezed by a neighbour | 3,413 | 375 | 1.010 | 1.018 | 0.963 | 1.018 | 0.052 |
| two or more quicker dogs inside run wider | 3,318 | 356 | 1.006 | 0.996 | 0.984 | 1.003 | 0.053 |
| two or more quicker dogs want its lane | 71,725 | 8,654 | 1.006 | 1.004 | **0.972** | 1.002 | 0.011 |
| a slow beginner with a clash (top tenth) | 11,555 | 1,349 | 1.013 | 1.030 | **0.924** | 1.026 | 0.027 |
| no running line known | 3,995 | 611 | 0.968 | 0.965 | 1.009 | 0.957 | 0.040 |

**The order sheet with no TAB price** (Test 94's rules) is no better with the lines: -12.4% a unit at 1.1x (-1,285
units), -3.8% at 1.5x, -2.3% at the 2-point margin, against -12.3%, -3.5% and -2.4% as saved.

**By track**, February 2025 on, Test 88's fit at 2 points and a quarter of Kelly (bets / corrected BSP units /
realised units): Warragul 234 / +42.1 / +21.7, Geelong 263 / +33.6 / +63.5, Ballarat 264 / +39.3 / +8.4,
Warrnambool 282 / +30.1 / +42.8, Bendigo 238 / +32.0 / +29.1, Shepparton 218 / +34.5 / -6.6, Healesville
277 / +49.1 / +93.4, Sale 181 / +20.8 / +11.5, Horsham 151 / +20.9 / +26.8, The Meadows (both codes) 197 / +37.0 /
+5.2, Sandown (both codes) 220 / +48.1 / +43.3, Traralgon 55 / +1.3 / +12.4.

What it shows:

- **The lines barely move our own price.** Ours gets 0.20 thousandths closer to BSP and 0.0011 better on the winners'
  log loss. Most of what the draw says was already in ours, through the box, the early-speed map and the Isolynx
  ratings.
- **TAB's opening book is the one that misses the founder's dogs.** Our price has them about right; TAB's first book
  does not:
  - A wide runner drawn inside wins 4% less often than TAB's first book says (A/E 0.960, about 2 standard errors).
  - A slow beginner with a clash wins 8% less often (A/E 0.924, about 3 standard errors).
  - A dog with two or more quicker dogs after its lane wins 3% less often (0.972, about 2.5 standard errors).
  - Our price, with or without the lines, has each of them within about 2% to 3%, and the corrected BSP agrees with it.
- **Healesville is not special.** Test 88's fit makes money at every track. At its average of +0.15 units a bet,
  Healesville's 277 bets would make about +42 by the corrected BSP; they made +49.1, within the noise. The 18 November
  bets landing there were chance.

What it means: the founder's reading of the draw is right, and it is already part of why our model beats TAB's open.
TAB's opening price misses it; ours does not. Whether the lines add money once the correction can see them is round
78. Nothing changes the card.

## Test 97: does the running line make the best model more money? (18 Nov 2026, gh topaz run 44227254682, `topaz_round78.py`)

Founder: "once the running line job is ran, want to know if it increase profitablity".

Test 88's fit was walked again with two changes:
- ours with Isolynx is Test 96's walk with the running line (walk_a0e86c9a2f5330d5);
- the 82 running-line inputs are inputs to the correction too, 336 in all.

Same settings and refits; February 2025 to October 2026.

| model | distance to BSP | winners' log loss | 2 points flat: bets / corrected BSP units / realised | quarter Kelly: bets / corrected BSP per unit (SE) / corrected BSP units / realised | deepest fall | losing months |
|---|---|---|---|---|---|---|
| Test 88's fit | 50.96 | 1.5562 | 2,640 / +325.4 / +372.9 | 2,580 / +15.1% (0.9%) / +388.8 / +351.4 | 39.7 | 3 of 21 |
| with the running line | 50.92 | 1.5550 | 2,730 / +306.5 / +328.5 | 2,663 / +14.6% (0.9%) / +388.9 / +337.0 | 30.5 | 4 of 21 |

The running line's inputs took 5.1% of the gain, none more than 0.2%. The model still leads on ours against TAB
(lp_ours 28.8%, gap 23.2%, lp_tab 3.8%).

What it shows: the running line makes no money. At a quarter of Kelly it is level with Test 88's fit by the corrected
BSP (+388.9 against +388.8) and 14 units behind realised. Flat at 2 points it is 19 units behind. It is a little closer
to the winners (log loss 1.5550 against 1.5562), and its deepest fall is shallower, but neither is outside the noise.
TAB's opening book misses the founder's dogs (Test 96), and the correction already caught that through ours against
TAB. The running line stays out of the model.

## Test 98: the best model with only what is known on a live morning (18 Nov 2026, gh topaz run 44227209413, `topaz_round79.py`)

Founder: "Port the best model into the morning program".

Ten of Test 88's inputs are built from BSP: how far BSP closed from TAB's open on the dog's and the trainer's earlier
runs, the backed and drifted rates, and the trainer's last 90 days (`dog_mv_last`, `dog_mv_mean5`, `dog_mv_n`,
`trainer_mv`, `trainer_mv_n`, `mh_steam5`, `mh_drift5`, `mh_tr90_mv`, `mh_tr90_steam`, `mh_tr90_n`). Betfair publishes
its BSP files about a month after the racing, so on a live morning those ten would be a month stale. Test 88's fit was
walked again without them, 244 inputs. Same settings and refits; February 2025 to October 2026.

| model | distance to BSP | winners' log loss | 2 points flat: bets / corrected BSP units / realised | quarter Kelly: bets / corrected BSP per unit (SE) / corrected BSP units / realised | deepest fall | losing months |
|---|---|---|---|---|---|---|
| Test 88's fit | 50.96 | 1.5562 | 2,640 / +325.4 / +372.9 | 2,580 / +15.1% (0.9%) / +388.8 / +351.4 | 39.7 | 3 of 21 |
| **known on the morning** | 51.82 | 1.5568 | 2,621 / +298.0 / +302.2 | 2,559 / **+14.4% (0.9%) / +365.5** / +282.3 | 44.9 | 5 of 21 |

By three months, a quarter of Kelly, corrected BSP units / realised units: +65.2 / +14.9, +50.4 / +61.3,
+41.1 / +51.1, +37.6 / +36.3, +58.7 / -19.1, +37.2 / +38.9, +75.2 / +99.0.

What it shows:
- **The model that can run live keeps 94% of the edge by the corrected BSP:** +365.5 units against +388.8, about 17
  units a month, at +14.4% a unit.
- **Realised, it made +282.3** against Test 88's +351.4. The 69-unit gap is inside the luck in either total (SD about
  83 units). Realised, it lost one quarter (February to April 2026, -19.1); by the corrected BSP every quarter was
  positive.
- **It is about twice the corrected blend.** The corrected blend at 1.1x made +183.3 by the corrected BSP over the same
  months (Test 94), on 1,347 bets against this model's 2,559.

What it means: this is the version to run live. It was ported the same night (`topaz_best.py`): fitted beside the
corrected blend by the weekly train, on the same races and inputs the nightly card keeps, with the market's history
from Betwatch. The morning program prices it at TAB's open from 19 November, paper only.

What the live version changes, and why it may differ a little from this test:
- **The form inputs** are the ones the nightly card keeps for the corrected blend, so live and trained match by
  construction.
- **The market's history** is each dog's earlier runs in Betwatch. This test read it from the runs in the walk.
- **The model** is fitted once on every race, not walked.

The paper results will show whether those differences cost anything. Nothing changes the card.

## Test 99: the first seconds after TAB's open (19 Nov 2026, gh topaz run 44429514070, `topaz_round75.py`, ROUND75_TIMES=0,0.25,0.5,0.75,1,2,3 ROUND75_FIT=r79:c_v)

Founder: "We are missing a fair chunk of value I have seen from prices when seen". On 19 Nov the morning program saw
each race 14 to 50 seconds after Betwatch's first TAB price, and Jill's Fantasy went from $4.40 to $3.50 fifteen
seconds after it. This is Test 95 again in seconds, on the best model the morning program runs (Test 98's walk,
corr_r79), February 2025 on, each bet placed only if TAB's price then still clears the 2-point margin, at the quarter
Kelly stake for that price.

| after TAB's open (Betwatch's first price) | the best model: bets | of the open's | corrected BSP per unit (SE) | corrected BSP units | of the open's units | realised units | the corrected blend, 1.1x flat: corrected BSP units | of the open's |
|---|---|---|---|---|---|---|---|---|
| 0 | 2,559 | 100% | +14.4% (0.9%) | **+367.1** | 100% | +283.6 | +183.3 | 100% |
| 15 seconds | 2,491 | 97% | +14.0% (0.9%) | +347.6 | **95%** | +286.9 | +169.8 | 93% |
| 30 seconds | 2,458 | 96% | +13.1% (0.9%) | +322.7 | **88%** | +275.1 | +153.9 | 84% |
| 45 seconds | 2,444 | 96% | +13.0% (0.9%) | +317.1 | 86% | +264.8 | +151.4 | 83% |
| 1 minute | 2,434 | 95% | +12.8% (0.9%) | +312.1 | 85% | +272.0 | +148.5 | 81% |
| 2 minutes | 2,408 | 94% | +12.4% (0.9%) | +299.7 | 82% | +252.9 | +138.5 | 76% |
| 3 minutes | 2,260 | 88% | +10.8% (0.8%) | +246.1 | 67% | +179.3 | +98.1 | 54% |

TAB's first price on the best model's bets was unchanged 15 seconds on for 96% of them (1% shorter), 30 seconds on
for 95% (3% shorter), a minute on for 93% (4% shorter), and three minutes on for 83% (12% shorter).

What it shows:

- **The first 30 seconds cost an eighth of the money.** 15 seconds keeps 95% of the corrected BSP units, 30 seconds
  88%. From 30 seconds to two minutes it costs little more (88% to 82%); the third minute takes another sixth.
- **The few prices TAB cuts first are the valuable ones.** Only 3% of the bets are shorter at 30 seconds, yet the
  units fall 12%: the dogs TAB cuts first are the ones the model was most right about.
- **"0" is Betwatch's first sight of TAB's price**, which may itself come after TAB's real open (Betwatch: its first
  price "can miss a sharp early move"). So these are the least the first seconds cost.

What it means: the morning program's 19 Nov reaction (a median of about 35 seconds) kept about 87% of the edge. The
new polling (every 10 seconds while TAB opens races, the history table built once) should bring that near 15 seconds
and 95%. A market-open order fired by BetMatic within a couple of seconds of the open keeps it all, if its minimum
price can be set before TAB opens: that is Test 100 (round 80). Nothing changes the card.

## Test 100: the best model's order sheet, set before TAB opens (19 Nov 2026, gh topaz run 44429505551, `topaz_round80.py`)

Founder: "We missed early prices on even the ones we'd bet with like a 70c difference", then "Yep build it".

A market-open order in BetMatic fires within a couple of seconds of TAB's open, at TAB's first price, if that price is
at least the order's minimum. Test 94 found that a sheet built on our own price alone loses. The edge comes from
reading our price against TAB's opening book. The best model (Test 98) does that, so its order needs each dog's
minimum TAB price worked out before TAB has priced anything. The dog's own TAB price triggers the order. The rest of
the field has to be predicted.

**The test.** Test 98's walk was run again, keeping each refit's model, from February 2025 to October 2026. It differs
from the saved walk by 0.0035 in chance on average. For every runner:
- **The rest of the field is predicted three ways.** Ours, scaled to TAB's usual book. A TAB-open model, which
  predicts TAB's opening chance from everything known the night before. And the TAB-open model with the rest of the
  field not moving.
- **The minimum** is the lowest TAB price at which the best model makes the bet (the 2-point margin, fair price under
  $15), found on a 12-point ladder and halved seven times.
- **The order fires** when TAB's first price is at least the minimum. It is paid TAB's first price after its deduction.

The field predictions miss: ours by a median 35% of TAB's first price, the TAB-open model by 25% (42% of runners
within 20%). TAB's book total is close, a median miss of 0.7%.

| rule | flat: bets | flat: corrected BSP per unit (SE) | flat: corrected BSP units / realised | quarter Kelly: bets | quarter Kelly: corrected BSP per unit (SE) | quarter Kelly: corrected BSP units / realised | deepest fall | losing months |
|---|---|---|---|---|---|---|---|---|
| **the best model on TAB's whole opening book (Test 98)** | 2,574 | +11.2% (0.8%) | +289.5 / +221.4 | 2,574 | **+14.2% (0.9%)** | **+364.3 / +266.3** | 35.6 | 4 of 21 |
| the sheet, the field from ours | 5,005 | -4.2% (0.6%) | -208.9 / -173.3 | 3,006 | +10.6% (0.8%) | +280.3 / +234.1 | 61.3 | 4 of 21 |
| the sheet, the field from the TAB-open model | 6,196 | -4.1% (0.5%) | -252.6 / -246.0 | 4,046 | +8.6% (0.7%) | +308.4 / +247.4 | 79.3 | 6 of 21 |
| the sheet, the TAB-open model, the rest not moving | 6,506 | -0.3% (0.4%) | -20.3 / -25.5 | 4,882 | +8.3% (0.6%) | +382.8 / +355.7 | 87.1 | 7 of 21 |

The quarter-Kelly rows are not what a minimum-only order can do. Each bet is staked by the sheet's own edge at TAB's
actual first price, and a dog is bet only where that edge is positive. A minimum-only order has one fixed stake and
fires at any price above it.

| field from | orders set | fired | bets Test 98 makes too | Test 98's bets the sheet misses | flat: both | flat: the sheet only | flat: Test 98 only |
|---|---|---|---|---|---|---|---|
| ours | 36,450 | 5,129 | 2,055 | 579 | +249.4 (2,011) | -458.2 (2,994) | +40.2 (563) |
| the TAB-open model | 39,659 | 6,347 | 2,412 | 222 | +269.4 (2,361) | -522.1 (3,835) | +20.1 (213) |
| the TAB-open model, the rest not moving | 48,216 | 6,682 | 2,471 | 163 | +278.7 (2,416) | -299.0 (4,090) | +10.9 (158) |

(Corrected BSP units, bets in brackets.)

What it shows:
- **A minimum alone loses money flat.** The sheet fires on twice to two and a half times as many dogs as Test 98. The
  extra dogs, the ones the best model would not back on TAB's whole book, lose 7% to 15% a unit: -299 to -522 units.
- **It does catch the edge.** It makes up to 94% of Test 98's bets (2,471 of 2,634), and those shared bets made +249
  to +279 of Test 98's +289.5 units, flat.
- **The losers are dogs whose edge is gone at the price TAB actually opened.** On 25% to 40% of the orders that fired,
  the sheet's own model saw no edge at TAB's first price. The minimum search found that the rule fails again higher up
  on only 6 to 713 of them, because its 12-point ladder is coarse. A dog's edge does not keep growing as TAB lengthens
  it: the model's chance follows TAB's price down.
- **Staked by the edge at TAB's actual price, the same sheet makes money:** +280 to +383 corrected BSP units, at 8%
  to 11% a unit against Test 98's 14%. It does so on more units staked and with deeper falls.

What it means: an order with only a minimum is the wrong instrument. BetMatic orders carry a maximum price as well (the
gallops order files have used max_odds since 14 Oct 2026). So a dog can carry several orders, each a price band with
its own stake, and the sheet can follow the edge up the price ladder and stop where it ends. That is Test 101
(round 81). Nothing changes the card or the morning program.

**Correction (Test 101, 19 Nov).** Test 100 found each minimum against TAB's raw first price, with the chance over the
dogs that ran, and paid the price after TAB's deduction. Test 98 compares that chance with the price after deduction.
In the 29% of runners in a race with a scratching after the open, the raw price overstates the edge. So Test 100's
sheet rows are wrong in those races (round 82 measured how much for the band sheet: Test 101). The minimum-only sheet
was not run again. Its finding that a minimum alone fires on dogs whose edge is gone comes from the ladder, not the
deduction, and stands.

## Test 101: the order sheet in price bands, with a maximum as well as a minimum (19 Nov 2026, gh topaz runs 44449565432 and 44463222792, `topaz_round81.py`, `topaz_round82.py`)

Founder, after Test 100: "Yep build it". A minimum alone fires on dogs whose edge is gone at the price TAB actually
opens. BetMatic orders also carry a maximum price, so each dog can carry several orders, each covering a band of
prices with its own stake.

**The test.** It uses Test 98's walk with each refit's model (Test 100's), February 2025 to October 2026.
- **The ladder.** For every runner, the best model's chance at 28 TAB prices from $1.15 to $41, evenly spaced on a log
  scale. The rest of the field is predicted the three ways of Test 100.
- **A band gets an order** when the best model makes the bet at both of its ends, at a margin of 2, 4, 6 or 8 points
  (fair price under $15). Flat, bands that touch join into one order. At a quarter of Kelly each band is its own order,
  staked at the smaller Kelly of its two ends.
- **The order fires** when TAB's first price falls inside a band. It is paid TAB's first price after its deduction.
- **Beside it** is the same rule at TAB's actual price, which is what a sheet with an endlessly fine ladder would do.

**Round 81 got the footing wrong, and round 82 put it right.** Test 98's bet compares the chance over the dogs that ran
with TAB's first price after its deduction for dogs scratched after the open. Both are known only afterwards, and they
roughly cancel: the field shrinks and the price is cut by about the same share. Round 81 compared that chance with
TAB's raw first price, as Test 100 had. In the races with a scratching after the open, that overstated the edge, and
the sheet fired on dogs the best model would not back. Round 82 sets the bet at each ladder price against the price
it would be paid, as Test 98 does. It also reports separately the races with no scratching after the open, where
nothing known after the open enters any rule. There the two rounds agree to the unit.

| rule (round 82 unless named) | quarter Kelly: bets | corrected BSP per unit (SE) | corrected BSP units / realised | deepest fall | losing months | races with no scratching after the open: corrected BSP units | flat: corrected BSP units |
|---|---|---|---|---|---|---|---|
| **the best model on TAB's whole opening book (Test 98)** | 2,574 | +14.2% (0.9%) | **+364.3** / +266.3 | 35.6 | 4 of 21 | +235.9 | +289.5 |
| **the TAB-open model, the rest not moving, 2 points, bands** | 3,180 | +10.9% (0.8%) | **+346.0** / +360.3 | 59.5 | 3 of 21 | +222.3 | +226.2 |
| the same, at TAB's actual price | 4,446 | +8.7% (0.7%) | +388.8 / +372.1 | 80.4 | 3 of 21 | +256.6 | +240.5 |
| the TAB-open model, the rest not moving, 4 points, bands | 2,244 | +14.4% (1.1%) | +323.4 / +378.7 | 40.2 | 4 of 21 | +206.9 | +185.6 |
| the TAB-open model, 2 points, bands | 2,677 | +10.5% (0.8%) | +281.7 / +249.0 | 66.9 | 1 of 21 | +186.3 | +214.2 |
| ours, 2 points, bands | 1,948 | +12.9% (1.0%) | +251.1 / +195.2 | 53.4 | 4 of 21 | +160.0 | +210.3 |
| round 81: the TAB-open model, the rest not moving, 2 points, bands (raw price) | 5,664 | +3.6% (0.6%) | +204.6 / +250.0 | 112.9 | 9 of 21 | +222.3 | +18.5 |

In the races with a scratching after the open, the same band sheet made +123.7 on round 82's footing (Test 98:
+128.4) and -17.7 as round 81 ran it. Round 81's whole shortfall was there.

The best band sheet (the TAB-open model, the rest not moving, 2 points):
- **Who makes the bet**, at a quarter of Kelly: both, +370.3 corrected BSP units (1,971 bets); the sheet only, -24.3
  (1,126); Test 98 only, +31.5 (603).
- **By half:** +190.0 then +156.0, against Test 98's +196.7 then +167.6.
- **By three months:** within 8 units of Test 98 in every quarter, and ahead in two.
- **Orders:** 44,853 dogs given an order and 3,189 fired. Flat, a dog needs a median of 1 order and at most 2. At a
  quarter of Kelly it needs a median of 10, and up to 27.

What it shows:
- **A sheet set the night before keeps about 95% of the best model's edge at TAB's open** (+346.0 of +364.3), and 94%
  in the races where nothing after the open is known (+222.3 of +235.9). That is what a bet placed within 15 seconds
  of Betwatch's first price keeps (Test 99: 95%). It beats 30 seconds (88%) and the morning program's 19 Nov reaction
  (about 87%). And it does not depend on Betwatch seeing TAB's open quickly.
- **The bands are what make it work.** The bets only the sheet makes now lose 24 units, not 201 as in round 81.
- **It costs some steadiness.** Its deepest fall is 59.5 units against Test 98's 35.6, and it makes 10.9% a unit against
  14.2%. At 4 points it makes 14.4% a unit with a deepest fall of 40.2, for +323.4.
- **Flat, it is weaker:** +226.2 against Test 98's +289.5 (78%). The staking by band is worth having.

What it means: BetMatic's market-open order, priced in bands the night before, is the way to get TAB's first price.
Two things are not known yet. One is whether BetMatic fires within seconds of TAB's open on greyhounds, at TAB's first
price. The other is whether a dog can carry ten or more band orders. The placement-timing probe (one $1 bet, with the
founder's OK) checks both. Nothing changes the card or the morning program.

## Test 102: the dog that comes across, read from where dogs get to at the first point (19 Nov 2026, gh topaz run 44465744526, `topaz_cross.py`, `topaz_round83.py`)

Founder, on Warragul race 3 that day, where the best model backed box 5 (Echo Hunter): "Yes the 6 crossed it, add
that input and test it", then "The market drifted the 5 because of this, had to of, was $3.50 out to $5".

Test 96's map counts a dog drawn outside as a crosser only when its early-speed rating is quicker. Box 6 was slower on
that rating (5th fastest against box 5's 4th) but had led at the first point in 4 of its last 10 runs against box 5's
3 in 10. So the new inputs read the threat from position. They use each dog's mean place at the first point and share
of runs led over its last 10 runs, its running line in metres from the rail, and the day's draw, all known the night
before. For each runner (`topaz_cross.cross_map`):
- **cx_out_first** counts the dogs drawn outside it that are usually ahead of it at the first point and run no more
  than 0.5 m wider.
- **cx_out_led** is the same count, judged by the share of runs led.
- **cx_in_first** counts the dogs drawn inside it that are usually ahead of it and run more than 0.5 m wider.
- **cx_out_pressure** is the outside crossers' lead over it at the first point, each divided by how many boxes away
  it is drawn.
- **cx_nb_out_first and cx_nb_out_led** are the same two measures against the next dog out.

Test 98's walk was run again with the six inputs added (250 inputs), February 2025 on. Of the runners, 56% have at
least one crosser outside them and 34% have two or more.

| the 2-point margin, February 2025 on | bets | quarter Kelly: corrected BSP per unit (SE) | corrected BSP units / realised | flat: corrected BSP units | distance to BSP, clean races (thousandths) |
|---|---|---|---|---|---|
| **Test 98's fit** | 2,559 | +14.4% (0.9%) | **+365.5** / +282.3 | +298.0 | 51.82 |
| with the crossing inputs | 2,538 | +14.5% (0.9%) | +364.3 / +293.6 | +303.5 | 51.80 |
| Test 98, skipping a dog with a crosser outside | 1,636 | +15.7% (1.1%) | +264.4 / +193.2 | +207.3 | |

The crossing inputs took 0.6% of the fit's gain.

| runners, February 2025 on | runners | A/E against Test 98's fit (SE) | A/E against TAB's first book | A/E against the corrected BSP | TAB's first price to BSP | share that drifted |
|---|---|---|---|---|---|---|
| no crosser outside | 46,748 | 0.996 (0.009) | 1.035 | 0.996 | +29.6% | 59% |
| one crosser outside | 26,194 | 1.005 (0.014) | 0.995 | 1.002 | +40.4% | 65% |
| two or more | 39,856 | 1.004 (0.012) | 0.951 | 1.012 | +53.2% | 70% |
| the next dog out a tenth of the field or more ahead | 32,492 | 1.004 (0.015) | 0.940 | 1.004 | +57.3% | 71% |
| the crossers' pressure, the top tenth | 6,261 | 1.050 (0.038) | 0.935 | 1.049 | +77.8% | 76% |
| a dog inside ahead and running wider | 14,023 | 0.979 (0.021) | 0.963 | 0.983 | +47.4% | 67% |

"TAB's first price to BSP" is how far the price went out, on average (the geometric mean). TAB's book carries its
margin and BSP's does not, so even dogs with no crosser go out by 30%.

Of Test 98's bets, 943 had a crosser outside. They made +11.8% a unit staked, +101.1 corrected BSP units, against
+15.7% for the 1,678 without.

What it shows:
- **The founder's drift is real.** Dogs with a crosser outside go out from TAB's first price to Betfair's starting
  price more than dogs without: by 53% with two or more crossers against 30% with none, and by 78% for the tenth under
  the most pressure. TAB's first book overrates them, so they win 5% to 7% less often than its price says. BSP has
  them right.
- **Part of that may be price, not the crossing.** A dog that several dogs outside it usually beat to the first point
  is a slow beginner, and those tend to be longer in the betting, where TAB's margin is heavier. This test did not
  separate the two.
- **The best model already has them right.** Their A/E against it is 1.00 in every group, within its standard error.
  So the new inputs add nothing: 0.6% of the gain, the distance to BSP 51.82 to 51.80, and +364.3 quarter-Kelly units
  against +365.5.
- **Skipping them throws money away.** The best model's bets on crossed dogs make +101 units: less a unit than its
  other bets, but well clear of zero.

What it means: the best model already reads the start well enough that a dog being crossed is priced in. On Warragul
race 3 it backed Echo Hunter at $3.40 against its own $3.10. Its drift to $5 is the kind these dogs show on average,
and over 39,856 runners with two or more crossers the model's chances held up. Nothing changes the card. The inputs
stay in `topaz_cross.py`.

## Test 103: the minimum bet's window, every bookmaker, midday to a minute before the jump (8 Dec 2026, gh topaz run 47992568773, `topaz_round84.py`, ROUND84_FIT=none)

Founder: "Is there a way we win at Sportsbet etc", then "Surely you can get better and find rules etc and models that
are better than those markets when MBL laws hit".

Test 92 found the model's edge gone by midday at TAB's price. Greyhound Racing Victoria's minimum bet limit makes TAB,
Sportsbet, Ladbrokes and the rest lay a fixed-odds win bet, up to a set amount, after midday at meetings whose first
race starts at 2pm or later. This round looks for anything that beats those books in that window. It covers every
book in the Betwatch files, at eight moments, with models refitted for each moment.

**Our own model is not in it.** The saved walks of our model (the walk caches) were evicted from the Actions cache,
because nothing had read them for seven days. The first run (47990095809) stopped on the missing walk. Rebuilding
them takes about five hours of runner time. So this run uses the market's information only: TAB's open and each
book's price at the moment. Test 92 already found our model worth -0.2% a unit at TAB's midday price.

**The test, stated before the run** (round 84's docstring):
- the scope: meetings from 2pm, runners that ran, February 2025 on;
- the moments: midday, and 120, 60, 30, 15, 5, 2 and 1 minutes before the advertised start;
- the models, conditional logits each fitted on one half and judged on the other:
  - the market alone;
  - TAB's open + the market;
  - TAB's open + each book;
  - boosted trees on everything known at the moment;
- the rules, flat stakes, fair price under $15:
  - each model at the best price, 5% and 10%+;
  - the last logit at each book's own price;
  - a book 0, 5 or 10% over the other books' fair price;
  - the market shortened or eased 30% since TAB's open;
  - every runner by its best-price band.

Every rule is judged by the corrected BSP per half, and staked to win $500 ($1,000 metro; amounts not confirmed).
"Found" means positive in both halves and two standard errors above zero in each. 168 rule and moment pairs are
tried.

The data: 90,650 runners in 13,113 races, February 2025 to 12 November 2026. TAB prices the whole field at every
moment; Ladbrokes 96%; Sportsbet 91% at midday and 94% from two hours before.

**The books' prices against the corrected BSP**, every runner at the best of the three, a bet (Feb 2025 to Jan 2026 /
Feb 2026 on):

| best price | midday | 2 hours before | 5 minutes before | 1 minute before |
|---|---|---|---|---|
| under $2 | -8.6% / -8.3% | -8.8% / -9.6% | -9.6% / -9.2% | -9.9% / -8.9% |
| $2 to $4 | -16.9% / -17.5% | -17.0% / -18.2% | -16.0% / -16.9% | -12.5% / -12.6% |
| $4 to $8 | -29.0% / -29.2% | -28.8% / -29.2% | -25.4% / -25.8% | -17.3% / -17.4% |
| $8 to $15 | -40.2% / -41.8% | -39.8% / -40.5% | -34.3% / -35.2% | -24.7% / -25.6% |
| $15 and over | -52.8% / -56.4% | -51.4% / -52.9% | -45.5% / -48.1% | -42.7% / -45.3% |

**The rules without a model, at one minute before** (every other moment is no better):

| rule | bets | Feb 2025 to Jan 2026 | Feb 2026 on | realised flat ROI | losing months |
|---|---|---|---|---|---|
| a book 0%+ over the other books' fair price | 1,313 | -18.7% (1.1%) | -19.6% (1.1%) | -8.9% | 12 of 22 |
| a book 10%+ over the other books' fair price | 297 | -19.5% (3.3%) | -23.2% (2.8%) | -26.0% | 13 of 22 |
| shortened 30%+ since TAB's open, best price | 12,968 | -14.0% (0.2%) | -12.7% (0.2%) | -12.6% | 22 of 22 |
| eased 30%+ since TAB's open, best price | 6,661 | -25.0% (0.3%) | -26.5% (0.3%) | -27.4% | 22 of 22 |

**Which book knows most** (the TAB's open + each book logit, fitted on Feb 2026 on; inputs are log chances):

| moment | TAB's open | TAB | Ladbrokes | Sportsbet |
|---|---|---|---|---|
| midday | -0.16 | 0.37 | 0.49 | 0.57 |
| 1 hour before | -0.14 | 0.57 | 0.36 | 0.46 |
| 15 minutes before | -0.13 | 0.53 | 0.49 | 0.35 |
| 5 minutes before | -0.10 | 0.06 | 0.22 | 1.01 |
| 2 minutes before | -0.09 | -0.12 | 1.02 | 0.37 |
| 1 minute before | -0.05 | 0.02 | 1.14 | 0.07 |

The other half's fit agrees: Ladbrokes 1.18 and 1.02 at two and one minutes before, TAB -0.23 and 0.02.

**What counts as found or worth watching**, flat, by the corrected BSP:

| moment | rule | bets | a month | Feb 2025 to Jan 2026 | Feb 2026 on | realised flat ROI | realised units | losing months | minimum bet, expected $ a month | realised $ a month |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 minute before | TAB's open + each book, best price, 5%+ | 119 | 5.7 | +16.3% (4.0%) | +22.8% (3.2%) | +18.3% | +21.8 | 10 of 21 | +152 | +138 |
| 1 minute before | the same, 10%+ | 48 | 2.5 | +26.6% (8.0%) | +38.1% (5.9%) | +43.4% | +20.9 | 11 of 19 | +106 | +131 |
| 1 minute before | the same, TAB's price only, 5%+ | 66 | 3.5 | +17.0% (4.8%) | +25.0% (5.1%) | +17.0% | +11.2 | 12 of 19 | +103 | +12 |
| 1 minute before | the same, Sportsbet's price only, 5%+ (watching) | 56 | 3.1 | +13.5% (7.0%) | +24.2% (4.5%) | +19.1% | +10.7 | 7 of 18 | +79 | +165 |
| 2 minutes before | TAB's open + each book, best price, 5%+ | 157 | 7.1 | +10.9% (3.2%) | +16.0% (2.9%) | +43.2% | +67.8 | 12 of 22 | +103 | +232 |
| 2 minutes before | the same, 10%+ | 54 | 3.4 | +19.6% (7.3%) | +28.0% (7.2%) | +39.1% | +21.1 | 10 of 16 | +56 | +153 |
| 2 minutes before | the same, TAB's price only, 5%+ | 127 | 5.8 | +7.3% (2.9%) | +17.1% (3.2%) | +29.5% | +37.5 | 12 of 22 | +89 | +149 |
| 5 minutes before | TAB's open + each book, best price, 5%+ | 15 | 1.7 | -20.6% (12.4%) | +17.2% (15.4%) | -79.3% | -11.9 | 8 of 9 | -23 | -306 |
| 2 hours before | the market, best price, 10%+ | 12 | 3.0 | +23.3% (9.1%) | +86.4% (17.2%) | +81.7% | +9.8 | 1 of 4 | +155 | +170 |
| 2 hours before | TAB's open + each book, Sportsbet's price only, 5%+ | 11 | 2.8 | +22.7% (10.5%) | +86.4% (17.2%) | +98.2% | +10.8 | 1 of 4 | +153 | +178 |
| 2 hours before | boosted trees, best price, 10%+ | 16 | 2.3 | +19.8% (8.0%) | +86.4% (17.2%) | +36.3% | +5.8 | 5 of 7 | +86 | -67 |

The five-minute row is shown for contrast; it is neither found nor watched.

What it shows:

- **The books are poor value at every price in this window.** The best of the three loses 9% a bet on favourites and
  43% to 56% on dogs at $15 and over, against the corrected BSP. The losses shrink toward the jump but never reach zero.
- **No rule without a model beats them.** These all lose in both halves at every moment:
  - backing a book that is out of line with the other two;
  - backing dogs the market has shortened since TAB's open;
  - backing dogs it has eased.
- **From midday to five minutes before, the market's models find nothing worth taking.** Three rules two hours before
  pass the test, but each is 11 to 16 bets in 21 months, bet in only four to seven months. Their second half is the same
  handful of bets: the identical +86.4% (17.2%) under three different rules. The hour before and the half hour before
  find nothing. These are chance, not a finding.
- **In the last two minutes Ladbrokes leads.** Its price takes all of the model's weight and TAB's takes none.
  Backing the best price (usually TAB's or Sportsbet's) where the Ladbrokes-led chance is 5% over it made:
  - +16% and +23% a bet at one minute before;
  - +11% and +16% at two minutes before.

  That is about six bets a month. Staked to win the minimum bet, it is worth +$100 to +$150 a month by the corrected
  BSP. Five minutes before, the same rule loses. So the window is about two minutes long.

What it means: in the minimum bet's window, the market's own information beats the books only in the last two
minutes, where Ladbrokes moves first and TAB and Sportsbet follow. That is a lag between books, and it may be a lag in
how Betwatch records them rather than one a bettor can take. Test 104 checks it: the same bets struck 5 to 30 seconds
late, and how finely Betwatch records each book. Even if it holds, it is about six bets a month, worth about $100 to
$150 a month at the minimum bet. Our own model is not in this test. Test 92 found it worth nothing at TAB's midday
price, so a five-hour rebuild of its saved walks is unlikely to change the answer. Nothing goes on paper yet.

## Test 104: the last two minutes, struck seconds late (8 Dec 2026, gh topaz run 47997131088, `topaz_round85.py`)

Test 103 found one thing in the minimum bet's window. In the last two minutes before the start, Ladbrokes' price
carries the model's weight, and the best price (TAB's or Sportsbet's) beats the Ladbrokes-led chance by 5% or more
about six times a month. Is that a gap a bettor can take, or only the order in which Betwatch records the books?

**The test, stated before the run** (round 85's docstring). The data and model are as Test 103: TAB's open + each
book, fitted on each half and judged on the other. It covers 5 minutes, 2 minutes, 1 minute and 30 seconds before the
advertised start. It reports:
- the bet decided at the moment and struck at the bet book's price 0, 5, 10, 20 and 30 seconds later, two ways:
  - taking whatever price the book shows then;
  - re-checking: the bet stands only if that price is still 5% over the model's chance;
- a price with an expected value of 100% or more, set aside as a likely error;
- the bets split by:
  - which book was best;
  - whether Ladbrokes had changed in the 30 seconds before;
  - how long the bet book's price had stood;
  - the fair price;
  - what the bet book did before the start;
- how finely Betwatch records each book.

**How finely each book is recorded**, the last five minutes before the start, races since February 2025:

| book | gaps between successive changes of one dog's price | median gap, seconds | under 5 seconds | under 15 seconds | races where the book changed a price in the last two minutes |
|---|---|---|---|---|---|
| TAB | 300,825 | 49 | 1% | 6% | 98% |
| Ladbrokes | 858,251 | 21 | 1% | 34% | 99% |
| Sportsbet | 613,328 | 30 | 2% | 17% | 97% |

**Struck late**, the best price, corrected BSP per bet (Feb 2025 to Jan 2026 / Feb 2026 on), bets:

| moment | struck | takes the new price | bets | re-checks the price | bets |
|---|---|---|---|---|---|
| 2 minutes before | at once | +11.8% / +16.0% | 155 | | |
| 2 minutes before | 5 seconds later | +9.3% / +12.4% | 155 | +12.3% / +16.6% | 128 |
| 2 minutes before | 10 seconds later | +8.3% / +10.5% | 155 | +14.0% / +17.5% | 113 |
| 2 minutes before | 20 seconds later | +5.3% / +5.5% | 155 | +13.4% / +19.2% | 81 |
| 2 minutes before | 30 seconds later | +4.0% / +3.5% | 155 | +13.1% / +23.2% | 68 |
| 1 minute before | at once | +16.3% / +22.8% | 119 | | |
| 1 minute before | 5 seconds later | +13.2% / +21.7% | 119 | +15.2% / +23.0% | 110 |
| 1 minute before | 10 seconds later | +7.8% / +18.3% | 119 | +10.6% / +22.3% | 91 |
| 1 minute before | 20 seconds later | +6.1% / +14.1% | 119 | +9.4% / +22.2% | 77 |
| 1 minute before | 30 seconds later | +4.6% / +13.1% | 119 | +8.9% / +20.9% | 73 |
| 30 seconds before | at once | +16.4% / +25.3% | 99 | | |
| 30 seconds before | 10 seconds later | +10.4% / +21.3% | 99 | +14.2% / +25.9% | 81 |

Five minutes before, the rule makes 15 bets in 21 months and loses (-20.6% / +17.2%), at once or late.

**The bets at one minute before, split**, corrected BSP per bet:

| split | bets | Feb 2025 to Jan 2026 | Feb 2026 on | realised flat ROI |
|---|---|---|---|---|
| best price TAB's | 65 | +17.0% (4.8%) | +23.2% (4.9%) | +13.9% |
| best price Sportsbet's | 54 | +15.4% (7.0%) | +22.4% (4.3%) | +23.5% |
| Ladbrokes changed in the 30 seconds before | 86 | +22.8% (4.7%) | +24.3% (3.9%) | +20.1% |
| Ladbrokes had not changed for 30 seconds | 33 | -1.2% (5.8%) | +18.9% (5.9%) | +13.6% |
| the bet book's price had stood 10 minutes or more | 39 | +11.5% (4.2%) | +18.6% (4.9%) | +14.7% |
| the bet book then shortened before the start (afterwards) | 69 | +18.0% (4.6%) | +27.0% (4.7%) | +55.4% |
| the bet book then held to the start (afterwards) | 49 | +12.5% (7.9%) | +18.8% (4.6%) | -31.5% |

At two minutes before, 124 of the 155 bets' books shortened before the start.

**Staked to win the minimum bet**, expected dollars a month by the corrected BSP:
- one minute before, struck at once: +$152;
- 5 seconds late: +$127, or +$134 re-checked;
- 10 seconds late: +$86, or +$103 re-checked.

What it shows:

- **Ladbrokes leads, and the edge is strongest just after it moves.** At one minute before, bets where Ladbrokes had
  changed in the previous 30 seconds made +23% and +24% a bet. Where it had not, they made -1% and +19%. Most of the
  bet books then shortened before the start: 58% at one minute, 80% at two. So TAB and Sportsbet follow Ladbrokes,
  and the bet is a race to their old price.
- **It survives a short delay, and fades with a long one.** Struck 10 seconds late at the new price, the one-minute
  rule still makes +8% and +18%. Struck 30 seconds late, it makes +5% and +13%. Re-checking the price keeps it near
  +10% and +22%, on about three bets in four.
- **The data cannot settle how much of the lag is real.** Betwatch records TAB more coarsely than Ladbrokes. The median
  gap between TAB's recorded changes is 49 seconds; Ladbrokes' is 21. Only 6% of TAB's gaps are under 15 seconds,
  against 34% of Ladbrokes'. A TAB price recorded as standing may already have moved on TAB's own screen. Sportsbet,
  recorded at 30 seconds, shows the same edge (+15% and +22%), which argues the lag is at least partly real.
- **It is small.** About five or six bets a month, at most +$100 to +$150 a month staked to win the minimum bet. The
  realised results bounce: the one-minute rule realised +18%, the 30-second rule -6% on the same expected edge.

What it means: this is the only thing found that beats the books inside the minimum bet's window, and it is a speed
trade, not a model. Taking it means watching Ladbrokes, TAB and Sportsbet live in the last two minutes of every
meeting from 2pm, and betting within about ten seconds of Ladbrokes moving. Whether TAB and Sportsbet are really that
slow, or only recorded that slowly, cannot be told from Betwatch's history. A live paper watcher, or a handful of real
bets, would tell. Even if it is real, it is worth about $100 a month at the minimum bet. Nothing changes the card.

## Test 105: rail-huggers, wide runners and the speed map against the open model (12 Dec 2026, gh topaz run 48948471742, `topaz_round86.py`)

The founder, 12 Dec: "I want to check this distance and speed maps. I feel like we miss those dogs that stay wide or
hammer rails etc". Test 96 had cut the draw against ours with Isolynx, never against the open model (Test 98's fit),
which the paper bets are priced by, and never by track, distance or the track's condition.

**The rebuild first.** GitHub dropped the saved walks (unread for seven days), so they were rebuilt (`topaz_walks_rebuild.py`,
runs 48940457070 and 48940458806; signatures 75f5234ed6a4c8d9 without Isolynx and d457b6c8af08fa3b with it) and
Test 98's fit walked again and saved as corr_r79. Against Test 98, Feb 2025 on: 51.98 thousandths from BSP (51.82),
winners' log loss 1.5588 (1.5568); the 2-point margin flat 2,557 bets (2,621), A/E 0.981 (0.982), +11.7% (0.8%) a bet
at the corrected BSP, +298.9 corrected BSP units (+298.0), +237.9 realised (+302.2). A quarter of Kelly: +373.5 and
+257.0. The same model to within the walk's noise.

**The test, stated before the run** (round 86's docstring): no input added and nothing refitted for the groups; wins
against the open model, TAB's first book and the corrected BSP (A/E), with the open model's standard error and its bets
in each group. The running line is each dog's distance off the rail against dogs drawn in its box at that track and
distance, from its last five tracked runs, cut at the tenths.

**The running line**, Feb 2025 on:

| group | runners | A/E: open model (SE) | A/E: TAB's first book | A/E: corrected BSP | the open model's bets | corrected BSP units | realised units |
|---|---|---|---|---|---|---|---|
| hugs the rail hardest (the closest tenth) | 11,530 | 1.015 (0.020) | 1.027 | 1.012 | 227 | +27.3 | +23.0 |
| runs the rail (closest three tenths) | 34,579 | 0.992 (0.012) | 1.008 | 0.991 | 728 | +83.8 | +69.5 |
| the middle four tenths | 46,090 | 0.997 (0.010) | 0.997 | 1.003 | 1,000 | +139.2 | +70.7 |
| runs wide (widest three tenths) | 34,593 | 1.016 (0.013) | 0.995 | 1.012 | 587 | +82.2 | +100.8 |
| widest of all (the widest tenth) | 11,529 | 1.011 (0.023) | 0.972 | 1.005 | 182 | +24.0 | +19.3 |
| runs wide, drawn 1 or 2 | 9,379 | 0.972 (0.023) | 0.916 | 1.004 | 102 | +8.1 | +36.3 |
| runs wide, drawn 7 or 8 | 9,302 | 1.039 (0.024) | 1.061 | 1.015 | 241 | +41.8 | +36.4 |
| runs the rail, drawn 7 or 8 | 9,217 | 0.962 (0.023) | 0.973 | 0.987 | 216 | +25.8 | +34.9 |

**Early speed**, the one lean:

| group | runners | A/E: open model (SE) | Feb 2025 to Jan 2026 | Feb 2026 on | A/E: TAB's first book | A/E: corrected BSP | bets | corrected BSP units | realised units |
|---|---|---|---|---|---|---|---|---|---|
| runs the rail, the fastest beginner in the field | 5,292 | 0.953 (0.023) | 0.979 | 0.924 | 1.021 | 0.963 | 179 | +19.3 | +1.4 |
| runs wide, the fastest beginner in the field | 4,391 | 0.954 (0.028) | | | 1.000 | 0.958 | 153 | +13.7 | +1.9 |
| the fastest beginner, drawn 1 | 2,314 | 0.968 (0.032) | | | 0.968 | 1.000 | 37 | +3.2 | -7.4 |
| the fastest beginner, drawn 7 or 8 | 4,660 | 0.964 (0.026) | | | 1.047 | 0.986 | 231 | +25.2 | +4.7 |

Track by line (39 groups), race distance by line (9), Test 96's speed map (8): nothing two standard errors from the
open model except Warrnambool's rail-runners (1.098, SE 0.048; 1.149 and 1.041 by half; 1,836 runners, 57 bets), which
is what about 83 groups throw up by chance. The track's condition could not be tested: Betwatch's `trackCondition` is
blank for 99.3% of runners.

**Struck later** (round 86's last section): the open model's 2-point bets in races with no late scratching, 1,765 with a
TAB price at every moment, realised flat ROI / the corrected BSP's return a bet at that price:

| bets on | bets | lengthened by 1 minute before | TAB's first price | 30 minutes before | 5 minutes before | 1 minute before |
|---|---|---|---|---|---|---|
| every bet | 1,765 | 18% | +9.4% / +11.5% | -8.6% / -8.4% | -8.8% / -8.4% | -12.7% / -12.9% |
| a quicker dog drawn inside runs wider | 200 | 18% | -20.2% / +7.6% | -30.1% / -9.9% | -29.9% / -9.2% | -33.3% / -13.6% |
| two or more quicker dogs want its lane | 803 | 16% | +11.1% / +12.4% | -11.4% / -9.0% | -11.3% / -8.9% | -14.6% / -13.2% |
| runs the rail | 523 | 16% | +8.2% / +9.0% | -10.5% / -8.6% | -10.4% / -8.3% | -15.4% / -13.9% |
| runs wide | 411 | 19% | +22.0% / +11.6% | -1.2% / -8.5% | -0.8% / -8.4% | -3.2% / -12.8% |

What it shows:

- **The open model does not miss the rail-huggers or the wide runners.** Every line group sits within 1.6% of the
  open model and within 1.3 standard errors. TAB's first book is the one that misreads the line: it rates the widest
  tenth 3% too high and wide runners drawn in 1 or 2 8% too high, and the open model already prices both right. Its
  bets on wide runners were its best group (587 bets, +100.8 realised).
- **The open model over-rates the fastest beginner by about 5%**, on the rail and out wide alike, in both halves.
  Betfair's corrected BSP makes the same mistake (0.963, 0.958); TAB's first book does not (1.021, 1.000). Its bets on
  those dogs still beat the corrected BSP (+33 units on 332) but realised about +1% against +9% overall. Round 90
  tests a shade, judged on the second half at the first half's shade.
- **Waiting never pays.** The same bets at TAB's price 30 minutes, 5 minutes or 1 minute before the start lose, for
  crossed dogs and wide runners as much as the rest. Bet at the open.

## Test 106: the open model's bets doubled up (12 Dec 2026, gh topaz run 48948471742, `topaz_round87.py`)

The open model's 2-point bets, Feb 2025 on (2,557 on 610 days), paired into doubles and trebles across different races
on the same day, a leg used once:

| tickets | legs (1 / 2 / 3) | corrected BSP a unit staked (SE) | corrected BSP units | realised units | tickets that won | longest losing run | deepest fall, flat | losing months | a bank of 100 at a quarter Kelly, at the end | its deepest fall |
|---|---|---|---|---|---|---|---|---|---|---|
| singles: 2,557 | 2,557 / 0 / 0 | +11.7% (0.8%) | +298.9 | +237.9 | 36.5% | 11 | 41.9 | 5 of 22 | 3,868 | 57% |
| doubles: 1,445 | 333 / 1,112 / 0 | +22.1% (1.7%) | +318.1 | +285.7 | 18.2% | 31 | 104.9 | 7 of 22 | 670 | 59% |
| trebles: 1,085 | 236 / 226 / 623 | +31.9% (2.6%) | +345.0 | +80.9 | 12.8% | 35 | 167.6 | 12 of 22 | 82 | 67% |

By half, doubles realised +295.6 then -9.9 (singles +145.7 then +92.2).

What it shows: a double compounds two edges, so it makes more a unit staked, but it stakes fewer units on far wilder
results. The deepest fall more than doubles, the second half lost, and a bank grown at a quarter of Kelly ends a
sixth as big. Singles stay.

## Test 107: after a late scratching, TAB's field priced again (12 Dec 2026, gh topaz run 48948471742, `topaz_round89.py`)

A dog scratched after TAB's first price leaves TAB's book to be framed again. Bets struck after that carry no deduction.
Does TAB frame the field worse than the open model?

**The races**, Feb 2025 on: 5,326 with a dog scratched after TAB's first price (31% of races). 99% of them carry a
deduction in our own data, against 0.1% of the rest. The last late scratching comes a median 575 minutes before the
start (tenth 192, ninetieth 780): the morning, not the track. One late scratching in 71%.

**The 2-point rule at TAB's price after the last late scratching** (fair price under $15, realised at that price):

| moment | TAB changed a price | period | bets | a month | A/E | realised flat ROI | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|---|
| 2 minutes after | either | all | 2,546 | 115.7 | 1.001 | +12.6% | +16.4% (0.8%) | +416.4 |
| 2 minutes after | yes | all | 433 | 19.7 | 0.984 | +3.3% | +4.7% (1.6%) | +20.3 |
| 2 minutes after | no | all | 2,113 | 96.0 | 1.005 | +14.5% | +18.7% (0.9%) | +396.2 |
| 10 minutes after | either | all | 1,476 | 67.1 | 1.024 | +9.6% | +7.7% (0.9%) | +113.0 |
| 10 minutes after | either | Feb 2025 to Jan 2026 | 817 | 68.1 | 1.014 | +6.1% | +4.3% (1.1%) | +35.2 |
| 10 minutes after | either | Feb 2026 on | 659 | 65.9 | 1.036 | +14.1% | +11.8% (1.4%) | +77.9 |
| 10 minutes after | yes | all | 1,035 | 47.0 | 1.051 | +11.6% | +5.4% (1.0%) | +55.9 |
| 10 minutes after | no | all | 441 | 20.0 | 0.952 | +5.1% | +12.9% (1.8%) | +57.1 |

TAB had changed a price in 31% of races two minutes after the scratching and 77% ten minutes after. TAB's raw book
then: median 1.273 and 1.314. The open model's own bets in these races, at TAB's first price less the deduction: 779,
+9.8% realised, +12.4% (1.4%) at the corrected BSP. Of the 1,476 bets at ten minutes, 513 were already backed at the
open. (Round 89's A/E table over every runner is 1.000 for every chance by construction, since each race's chances add
to one, and says nothing.)

What it shows: the two-minute figures are mostly prices TAB had not yet touched (2,113 of 2,546), which on TAB's
screen were very likely suspended while the field was framed again, so they are not a price anyone could take. Ten
minutes after, with TAB's new prices up in 77% of races, the rule still finds about 67 bets a month at +7.7% a bet
against the corrected BSP, positive in both halves. Test 109 shows it is the scratching (TAB's price at the same hour
in other races loses), and Test 111 that most of it is dogs already backed or prices not yet framed again: the new bets
make about +3.5% for twenty minutes.

## Test 108: TAB's fixed place price at the open, and each way (12 Dec 2026, gh topaz run 48963738992, `topaz_round88.py`)

Betwatch carries TAB's fixed place price (`fixedPlace`), pulled from November 2022 (`gh betwatch`, place=yes, run
48941305436). Our place chance is the open model's win chance through Harville, with the second and third places
discounted by a power fitted on races before February 2025.

**The data.** TAB's rule (3 places from 8 runners, 2 from 5 to 7) agrees with Betfair's place market in 96.8% of 32,150
races; placed from the finishing order agrees with Betfair's place result for 99.5% of runners. The fitted discount: 2nd
to the power 0.65, 3rd to 0.55. Scored: 11,912 races with TAB's place price on every runner at the open and no late
scratching, Feb 2025 to 13 Nov 2026. TAB's place book at its first prices: median 1.342 a place (its win book: 1.343).
TAB's first place price is a curve of its first win price for 95% (2 places) and 97% (3 places) of its variation.

| place chance | binary log loss | Feb 2025 to Jan 2026 | Feb 2026 on |
|---|---|---|---|
| ours, Harville | 0.5564 | 0.5564 | 0.5564 |
| ours, discounted 0.65 / 0.55 | 0.5447 | 0.5440 | 0.5455 |
| TAB's first place prices, rescaled | 0.5566 | 0.5556 | 0.5577 |
| place BSP, rescaled | 0.5295 | 0.5307 | 0.5283 |

**Place bets at TAB's first place price**, our place chance times the price at least 1 + the margin, flat:

| our fair place price | margin | bets | A/E vs ours | realised flat ROI | place BSP's return a bet (SE) | by half (place BSP) |
|---|---|---|---|---|---|---|
| under $5 | 0% | 1,665 | 0.928 | -1.6% | -1.6% (0.5%) | -1.9% / -1.3% |
| under $5 | 5% | 477 | 0.957 | +12.5% | +2.3% (1.2%) | +1.4% / +3.6% |
| under $5 | 10% | 209 | 0.968 | +18.9% | +6.6% (2.2%) | +4.3% / +10.5% |
| under $5 | 20% | 61 | 0.933 | +27.5% | +9.3% (5.0%) | +3.4% / +16.1% |
| under $10 | 10% | 248 | 0.953 | +13.9% | +6.9% (2.3%) | +3.7% / +12.0% |

**Each way**: the open model's 1,777 win bets in these races (realised +166.3, +9.4%) with a place leg at TAB's first
place price: the place legs realised -2.7% (-47.5 units), -3.8% (0.4%) a bet at the place BSP. Only where the place leg
is value too: 1,142, -0.9%.

What it shows: TAB prices its place market as a fixed curve of its win price with a 34% margin. Our place chance beats
it (log loss 0.5447 against 0.5566) and Betfair's place BSP beats both (0.5295). Each way gives back part of the win
bet's edge: no. A place bet with a 10% margin makes +6.6% a bet against the place BSP, positive in both halves, on
about ten bets a month. It is real enough to note and small enough to leave: about one unit a month.

## Test 109: a second window at TAB's price on race day (12 Dec 2026, gh topaz run 48963733274, `topaz_round90.py`)

The control for Test 107: in races with no late scratching, the 2-point rule chosen afresh at TAB's price 600, 300,
120, 60 and 30 minutes before the start, split into dogs the open model already backed at the open and new ones.

| minutes before | races | TAB's book then | every bet: bets, realised, corrected BSP per bet (SE) | new bets: bets, realised, corrected BSP per bet (SE) |
|---|---|---|---|---|
| 600 | 5,963 | 1.341 | 832, -10.6%, -3.2% (1.1%) | 316, -7.7%, -10.5% (2.0%) |
| 300 | 10,439 | 1.342 | 1,601, -8.0%, -7.8% (0.8%) | 838, -19.2%, -13.3% (1.2%) |
| 120 | 11,828 | 1.342 | 2,116, -15.1%, -10.7% (0.7%) | 1,354, -20.9%, -13.1% (1.0%) |
| 60 | 11,836 | 1.342 | 2,218, -16.4%, -11.0% (0.7%) | 1,489, -21.8%, -12.7% (1.0%) |
| 30 | 11,836 | 1.342 | 2,257, -12.9%, -10.5% (0.8%) | 1,544, -15.6%, -11.8% (1.2%) |

The A/E against the open model runs 0.90 to 0.94 at every moment: where TAB's price on the day disagrees with the open
model, TAB is right more often than the open model allows. There is no second window. Test 107's edge after a late
scratching, +7.7% a bet at ten minutes, sits against -3% to -11% here: it belongs to the scratching, not the hour.

## Test 110: the fastest beginner shaded (12 Dec 2026, gh topaz run 48963733274, `topaz_round90.py`)

Test 105's one lean. The fastest beginner, Feb 2025 on: 17,139 runners, A/E 0.965 against the open model; 0.979 in the
first half, so the first half's shade is 2.1%. Its chance cut by the shade, the rest of the field scaled up to match:

| shade | period | fastest beginners' A/E | winners' log loss | bets | realised units | corrected BSP per bet (SE) | corrected BSP units |
|---|---|---|---|---|---|---|---|
| none | all | 0.965 | 1.5224 | 2,557 | +237.9 | +11.7% (0.8%) | +298.9 |
| 3% | all | 0.985 | 1.5222 | 2,532 | +219.5 | +11.8% (0.8%) | +297.0 |
| 5% | all | 0.998 | 1.5222 | 2,532 | +205.9 | +11.7% (0.8%) | +294.4 |
| 8% | all | 1.020 | 1.5222 | 2,551 | +250.9 | +11.3% (0.8%) | +287.1 |
| none | Feb 2026 on | 0.949 | 1.5187 | 1,150 | +92.2 | +13.9% (1.2%) | +160.2 |
| 2.1% (the first half's) | Feb 2026 on | 0.963 | 1.5185 | 1,136 | +95.4 | +14.0% (1.2%) | +159.4 |

What it shows: the lean is real but too small to matter. Every shade moves a few dozen bets either way and leaves the
bets' edge where it was; the first half's own shade, judged on the second half, changes nothing. The open model stays
as it is.

## Test 111: after a late scratching, once TAB has priced the field again (12 Dec 2026, gh topaz run 48966173376, `topaz_round89.py`, ROUND89_DELAYS=10,20,30,60)

Test 109 showed Test 107's edge belongs to the scratching. Test 107's figures mixed three things: prices TAB had not
yet touched (likely suspended on TAB's screen), dogs the open model already backed at the open, and new bets. This
keeps only races where TAB had changed a price since the scratching and splits the rest.

The 2-point rule at TAB's price then, where TAB has changed a price since the last late scratching:

| minutes after | TAB had changed a price (races) | already backed: bets, corrected BSP per bet (SE) | new: bets | a month | A/E | realised flat ROI | corrected BSP per bet (SE) | by half |
|---|---|---|---|---|---|---|---|---|
| 10 | 77% | 391, +8.5% (1.4%) | 644 | 29.3 | 1.110 | +14.5% | +3.5% (1.3%) | +1.5% / +6.4% |
| 20 | 84% | 416, +7.9% (1.4%) | 681 | 31.0 | 1.103 | +15.0% | +3.6% (1.4%) | +1.1% / +7.0% |
| 30 | 86% | 412, +7.3% (1.3%) | 666 | 30.3 | 1.110 | +11.6% | +1.9% (1.2%) | +0.3% / +4.0% |
| 60 | 91% | 378, +4.6% (1.4%) | 657 | 29.9 | 1.089 | +6.2% | -1.5% (1.2%) | -3.4% / +1.4% |

The new bets by TAB's price then, ten minutes after (corrected BSP per bet): under $3, 265 bets, +4.2% (1.3%); $3 to
$6, 264, +3.0% (1.8%); $6 and over, 115, +3.0% (5.0%). The open model's own bets in the same races, at TAB's first price
less the deduction: 775, +12.5% (1.4%).

What it shows: once TAB has framed the field again, the new bets beat the corrected BSP by about 3.5% for twenty minutes,
then the edge goes: under 2% at half an hour, nothing at an hour. About 30 bets a month at +3.5% is about one unit a
month, and taking it needs a watcher on GRV's scratchings every morning, betting within twenty minutes. The realised
+14.5% is luck on top (A/E 1.110). The dogs already backed at the open do better at the new price (+8.5%) but are the
same dogs; the open bet at TAB's first price less the deduction is still better (+12.5%). Not worth building for now.

## Test 112: TAB's first price in every state, against BSP, no model (20 Dec 2026, gh betwatch runs 50558644995 and 50562683136, `states_open.py`)

Founder: "What would our theoretical edge be with other states", then "Yep do it". The open model's edge is TAB's first
price. Before asking GRV for the other states' form, this checks with no model whether TAB's first price outside
Victoria is as far from the final price. Betwatch pulled every state's greyhound races, December 2025 to November
2026 (`gh betwatch` mode=pull, locations=Australia, 43 minutes; cache `betwatch-Australia-G-`). They were joined to
Betfair's free ANZ files by date and name: 318,809 runners, no state disagreements. A race counts when every runner
that ran has a TAB first price and a BSP, it has 4+ runners and it has one winner.

| state | races | TAB's first price: median Melbourne time / hours before the jump | TAB's opening book | log loss: TAB first / BSP / gap | ceiling at 1.3x: bets a month, by BSP per bet, units a month (realised) | units a month per 100 races |
|---|---|---|---|---|---|---|
| VIC | 14,399 | 7:25 / 10.5 | 1.341 | 1.5916 / 1.5022 / +0.0894 | 338, +57.7%, +194.9 (+182.6) | 16.2 |
| NSW | 13,182 | 7:24 / 12.1 | 1.337 | 1.5549 / 1.4771 / +0.0778 | 277, +60.4%, +167.1 (+176.8) | 15.2 |
| QLD | 7,937 | 7:29 / 10.7 | 1.355 | 1.5325 / 1.4374 / +0.0951 | 168, +61.7%, +104.0 (+112.9) | 15.7 |
| SA | 4,271 | 7:25 / 7.9 | 1.290 | 1.3342 / 1.2445 / +0.0896 | 95, +60.7%, +57.6 (+50.1) | 16.2 |
| WA | 3,215 | 7:22 / 14.9 | 1.338 | 1.5458 / 1.4437 / +0.1021 | 73, +55.9%, +40.9 (+42.8) | 15.3 |
| TAS | 1,433 | 7:24 / 12.5 | 1.352 | 1.4687 / 1.3896 / +0.0791 | 29, +60.2%, +17.7 (+21.2) | 14.8 |
| NT | 563 | 7:34 / 13.1 | 1.298 | 1.4190 / 1.3497 / +0.0693 | 10, +62.5%, +6.1 (+5.2) | 13.0 |

The ceiling backs every runner under $15 whose TAB first price is at least 1.3 times its fair BSP (BSP's chance
normalised to 100% a race), 1 unit flat. It knows the BSP at the open, so it is a scale, not a strategy. At 1.1x the
other states' ceilings sum to 1.98 times Victoria's (560.4 units a month against 283.2). Every state is positive in
every one of the twelve months.

What it shows:
- **TAB opens every state the same way.** The first price lands about 7:25am Melbourne in all seven states, with a
  book of about 134%, and only 1% to 6% of races open the day before.
- **The softness is about the same everywhere.** Per race, the ceiling is 91% to 100% of Victoria's in NSW, QLD, SA,
  WA and TAS. NSW's open is a little sharper (log-loss gap 0.078 against 0.089); QLD's and WA's are a little softer.
- **Realised matches BSP's verdict in every state.** BSP is a fair judge outside Victoria too.

What it means: in total the other states' ceiling is 2.02 times Victoria's. Victoria's open model makes about
17.4 corrected BSP units a month (Test 98), so a model as good elsewhere would make about 35 more units a month:
NSW 14.9, QLD 9.3, SA 5.1, WA 3.7, TAS 1.6, NT 0.5. That assumes the form is as informative outside Victoria. Building it
needs the other states' Topaz form, and GRV approved our key for Victoria only, so that is the founder's call. The
model is not tested on any other state, and nothing changes the card. The founder confirmed on 20 Dec 2026 that we do
not have GRV's permission for the other states yet: no other state's Topaz data is pulled until we do.

## Test 113: the open model on SA's, WA's and Tasmania's own races (21 Dec 2026, gh topaz runs 50706757890, 50712205136 and 50715328092, `topaz_round91.py`)

Founder: "Just got approved for other states". GRV approved our Topaz access for SA, Tasmania and WA that morning,
but not NSW, QLD or NT. Each state's form was pulled from 2020, one state a run (cache keys cannot hold a comma), and
probed (`topaz_state_probe.py`). The open model (Test 98, round 79) was then walked on each state's own races the way
it was walked on Victoria's, with two changes the data forces:
- Ours stands in for ours with Isolynx, because our Isolynx pull is Victoria's.
- TAB's prices come from the all-states Betwatch pull, through `BETWATCH_GLOB`.

The Betfair joins read `BSP_STATE`. Everything else is Test 98's: the walk's settings, the label (BSP corrected), TAB's
first book as the offset, the inputs known on a live morning, and the live rule (the 2-point margin at TAB's first
price after its deduction, fair under $15, a quarter of Kelly in units of 1.87% of the bank). The walks were scored
from February 2025, to 13 Nov 2026.

| state | walk of ours | runners at TAB's first price | of TAB's distance to BSP closed | bets a month | corrected BSP per unit staked (SE) | corrected BSP units | realised units | losing months |
|---|---|---|---|---|---|---|---|---|
| SA | 26b0038ccc88e559 | 80,648 in 13,661 races | +41.7% | 63 | +12.6% (0.9%) | +219.0 | +303.2 | 2 of 22 |
| WA | edc96b9495822f49 | 52,450 in 7,529 races | +34.5% | 16 | +7.7% (1.5%) | +29.6 | +52.6 | 8 of 22 |
| TAS | 764527da3aa3751f | 21,303 in 3,032 races | +38.2% | 10 | +10.8% (1.9%) | +32.5 | +8.6 | 8 of 22 |

The two halves (corrected BSP per unit) were:
- **SA:** +9.2% to January 2026, then +15.6% with no losing month in ten.
- **WA:** +4.5%, then +10.3%.
- **TAS:** +9.8%, then +12.0%.

By the corrected BSP, every three-month block was positive in all three states. At $50 a unit, from February 2025:
- **SA:** $87,076 staked; the corrected BSP says +$10,949; realised +$15,161 (+17.4% on turnover).
- **WA:** $19,267 staked; corrected BSP +$1,482; realised +$2,628.
- **TAS:** $15,051 staked; corrected BSP +$1,623; realised +$430. That is 1.1 standard deviations of luck below the
  corrected BSP's verdict.

Bet flat at one unit, the same rule's corrected BSP per bet was SA +10.4%, WA +7.6% and TAS +6.8%. Winners' log loss
against TAB's first book was SA 1.3652 to 1.3246, WA 1.5565 to 1.5201 and TAS 1.4372 to 1.3967.

What it shows:
- **The open model works outside Victoria without Isolynx.** SA's edge is nearly Victoria's (+14.4% per unit in Test
  98, with Isolynx). SA makes about 10 corrected BSP units a month, twice the 5.1 that Test 112's scaling from
  Victoria suggested.
- **WA's and Tasmania's edges are thinner and smaller.** They add about 2.8 units a month between them, at 16 and 10
  bets a month.
- Each state's model knows only that state's form: a dog's runs in another state are not in its history. The
  combined walk on Victoria's and SA's races together, and Victoria walked without Isolynx, follow below when their
  runs finish.

What it means: SA comes first. `gh-topaz-state.yml` (21 Dec 2026) runs the state's train, nightly card and morning at
TAB's open on paper, with the state's own caches. Nothing reaches BetMatic. ROUND91_SHOW_DAY seals one day's bets from
the walk, for "what would we have bet today".

**Victoria without Isolynx** (run 50712173679, 176 minutes). Ours was walked again on Victoria with no Isolynx
(757325cdb1056d6d) and the open model on top of it, on the same 32,548 races at TAB's first price. Feb 2025 on: 53.28
thousandths from BSP against TAB's 86.87 (+38.7% of TAB's distance closed; Test 98 with Isolynx, 51.98); a quarter of
Kelly at the 2-point margin made 2,341 bets (106 a month), **+14.2% (0.9%)** per unit staked by the corrected BSP,
+333.5 units, realised +218.3, 5 losing months of 22, positive by the corrected BSP in every three-month block. Test
98 with Isolynx, to October 2026: 2,574 bets, +14.2% (0.9%), +364.3 units. Isolynx buys about one bet in ten at the
same rate, so the states without it are not short of much on that count.

## Test 114: one model on SA's, WA's and Tasmania's races together (21 Dec 2026, gh topaz run 50724039883, `topaz_round91.py`)

The founder, 21 Dec: "We've gotta be better than Tasmania and WA". Test 113 walked each state on its own races: WA
7,529 races at TAB's first price, Tasmania 3,032, and Tasmania's refits chose anything from 75 to 4,000 rounds, the
look of a model short of data. Here one walk of ours (174679ac4e2cdd15) and one open model are walked on all three
states' races together (24,222 races at TAB's first price), scored for each state on its own, with round 91's new
section 9: the same staking at margins of 2 to 6 points. Everything else is Test 113's.

Feb 2025 on, a quarter of Kelly at the 2-point margin, against each state's own model (Test 113):

| state | own model: bets, corrected BSP per unit (SE), units | pooled: bets, corrected BSP per unit (SE), units | realised units, own / pooled | winners' log loss, own / pooled |
|---|---|---|---|---|
| SA | 1,396, +12.6% (0.9%), +219.0 | 1,452, +13.3% (0.9%), +247.4 | +303.2 / +299.1 | 1.3246 / 1.3250 |
| WA | 353, +7.7% (1.5%), +29.6 | 376, +9.3% (2.0%), +39.8 | +52.6 / +70.5 | 1.5201 / 1.5200 |
| TAS | 216, +10.8% (1.9%), +32.5 | 114, +15.0% (3.0%), +24.0 | +8.6 / +42.0 | 1.3967 / 1.3891 |
| all three | 1,965, +281.1 | 1,942, +311.2 | +364.4 / +411.6 | |

On the same runners, WA's dogs that had only ever run in WA: pooled +8.9% (2.0%), +37.2 units over 368 bets; WA alone
+6.8% (1.5%), +25.5 over 345. SA lost 1 month of 22 pooled (2 alone), WA 6 (8), TAS 7 (8).

The margin (section 9): a wider margin raises the return per unit in every state and cuts the bets more, so the
units fall or hold. SA 2 to 6 points: +13.3% to +21.5% per unit, +247.4 to +178.2 units; WA +9.3% to +16.5%, +39.8
to +23.4 (3 points +40.7); TAS +15.0% to +20.4%, +24.0 to +18.8.

What it shows:
- **Pooling helps SA and WA** (+28.4 and +10.2 corrected BSP units, +$1,422 and +$506 at $50 a unit) and sharpens
  Tasmania's forecast (log loss 1.3967 to 1.3891) while halving its bets: fewer units (-8.5, -$425), a better rate.
  Together, +30.1 units (+$1,503). State by state each difference is within the luck; winners' log loss is flat for
  SA and WA and better for Tasmania.
- **The 2-point margin stays.** No state needs a bigger edge to make more.
- One model for three states is one nightly train, not three.

### All four states in one model, and Victoria with SA (gh topaz runs 50724049849 and 50721930185)

The same again with Victoria in the pool: one walk of ours (35fdaa421a2ac933, no Isolynx, 471,791 runners) and one
open model on all four states' races together (56,769 races at TAB's first price, 260 minutes), scored for each state
on its own. Victoria and SA alone together came first (run 50721930185). Feb 2025 on, a quarter of Kelly at the
2-point margin, bets, corrected BSP per unit staked (SE), corrected BSP units:

| state | its own model | SA, WA and Tasmania | Victoria and SA | all four | realised units, own / all four | winners' log loss, own / all four |
|---|---|---|---|---|---|---|
| VIC | 2,341, +14.2% (0.9%), +333.5 | | 2,307, +16.1% (1.0%), +361.2 | 2,281, +16.2% (1.0%), +373.3 | +218.3 / +226.0 | 1.5604 / 1.5608 |
| SA | 1,396, +12.6% (0.9%), +219.0 | 1,452, +13.3% (0.9%), +247.4 | 1,385, +14.8% (1.0%), +265.7 | 1,412, +15.2% (1.0%), +281.4 | +303.2 / +306.3 | 1.3246 / 1.3270 |
| WA | 353, +7.7% (1.5%), +29.6 | 376, +9.3% (2.0%), +39.8 | | 365, +10.6% (2.9%), +44.4 | +52.6 / +59.4 | 1.5201 / 1.5181 |
| TAS | 216, +10.8% (1.9%), +32.5 | 114, +15.0% (3.0%), +24.0 | | 117, +14.4% (3.2%), +22.8 | +8.6 / +39.3 | 1.3967 / 1.3868 |
| all four | 4,306, +614.6 | | | 4,175, +721.9 | +582.7 / +631.0 | |

Dogs that had run in another state before: in SA the pooled model made +16.6% (1.3%) on 774 bets against +14.1%
(1.3%) on 738 for SA's own model; on SA's dogs that had only ever run in SA, +13.5% against +13.0%. In Victoria the
dogs from another state made +7.5% (2.6%) on 206 bets, those that had only run in Victoria +17.1% (1.1%) on 2,075.

What it shows:
- **Every state that pools with more states makes more**, at a better rate, as each state is added: SA +219.0 alone,
  +247.4 with WA and Tasmania, +265.7 with Victoria, +281.4 with all four. Victoria +333.5 alone, +373.3 pooled.
  Tasmania is the exception again: fewer bets at a better rate, -9.7 units.
- **Together +107.3 units over 22 months** by the corrected BSP, +$5,365 at $50 a unit (about $245 a month), and
  realised +48.3. State by state each gain is inside the luck; that it comes in three states of four, step by step as
  states are added, is the evidence.
- **The forecast is no sharper; the bets are better.** The winners' log loss barely moves (Victoria 1.5604 to 1.5608,
  SA 1.3246 to 1.3270), so the pooled model is not closer to the result on every dog. It is better on the dogs it bets
  most, and in SA most on the dogs that came from another state.
- **For Victoria it buys what the tracking buys.** Pooled with no Isolynx, Victoria is +373.3; the live model with
  Isolynx on its own is +381.9 (Test 115). The two together is Test 121.


## Test 115: the tracking data used harder (21 Dec 2026, gh topaz runs 50733229689 and 50733244527, `topaz_round91.py`, `topaz_iso_plus.py`)

The founder, 21 Dec: "Criminal we don't use the tracking data better". Isolynx gives every tracked run's sectionals,
and ours used them the way Test 35 built them: 19 inputs, 4 of them the checks. `topaz_iso_plus.py` (behind
WALK_ISO_PLUS=yes) adds what a form analyst does with sectionals:
- **clean time:** the run's time with the time lost to trouble taken back, rated against the track; its last, mean of
  three and best of five
- **trouble:** how often and how much a dog loses time
- **the race itself:** each early-speed measure (100 m time, jump time, clean time, early position) ranked against
  today's other tracked dogs, the gap to the best of them, and the dogs drawn inside with more early speed

That is 17 inputs, 36 Isolynx inputs in all. Two runs, the same in every other way: ours walked with Isolynx (every 6
months, from 2022-11) and the open model on top of it, on the same 32,548 Victorian races at TAB's first price. 24% of
runners have a tracked run before the race.

Feb 2025 on, a quarter of Kelly at the 2-point margin:

| ours with | of TAB's distance to BSP closed | winners' log loss | bets | corrected BSP per unit staked (SE) | corrected BSP units | realised units | luck (SD) | losing months |
|---|---|---|---|---|---|---|---|---|
| the tracking inputs as live (19) | +40.2% (51.92) | 1.5581 | 2,610 | +14.8% (0.9%) | +381.9 | +280.3 | 84.5 | 6 of 22 |
| the tracking plus inputs (36) | +40.5% (51.67) | 1.5581 | 2,641 | +14.4% (0.8%) | +381.5 | +336.5 | 84.9 | 3 of 22 |
| no tracking (Test 113) | +38.7% (53.28) | | 2,341 | +14.2% (0.9%) | +333.5 | +218.3 | 79.0 | 5 of 22 |

At wider margins the live inputs are as good or better: 4 points, +327.9 units against +319.8; 6 points, +260.5
against +244.7.

What it shows:
- **The extra tracking inputs add nothing.** By BSP the two models are worth the same (+381.9 and +381.5 units), the
  winners' log loss is the same to four places, and the plus model is 0.25 thousandths closer to BSP. Its realised
  +56 units is luck: under one standard deviation.
- **The tracking we already use is worth about 48 units** over 22 months (+$2,400 at $50 a unit) against none, which
  is about one bet in ten more at the same rate (Test 113). The sectionals' value is in the first 19 inputs; cleaning
  them and setting them against today's field does not find more.
- Nothing changes in the live model.

## Test 116: monthly refits in the backtest (21 Dec 2026, gh topaz runs 50741546823 and 50741562559, `topaz_round91.py`)

Founder: "6 months old is old as fuck.... It should be weekly". Live refits both models every Sunday; the walks refitted
ours every six months and the open model every two. Two runs re-walked with monthly refits (`ROUND91_OPEN_EVERY=1`,
and on the second `ROUND91_OURS_EVERY=1`), the closest a walk gets to weekly inside the job's time limit. Victoria
kept ours at six months (its monthly walk of ours does not fit in 350 minutes); SA, WA and Tasmania, pooled as in
Test 114, refitted both every month (201 minutes).

| Feb 2025 on | refits | distance to BSP closed | winners' log loss | bets | corrected BSP per unit | corrected BSP units | realised units |
|---|---|---|---|---|---|---|---|
| Victoria | open model every 2 months | 38.7% | 1.5604 | 2,341 | +14.2% (0.9%) | +333.5 | +218.3 |
| Victoria | open model every month | 39.0% | 1.5601 | 2,292 | +14.5% (1.0%) | +334.9 | +224.3 |
| SA | ours 6, open 2 | 43.2% | 1.3250 | 1,452 | +13.3% (0.9%) | +247.4 | +299.1 |
| SA | both every month | 44.6% | 1.3230 | 1,454 | +14.1% (0.9%) | +270.3 | +275.2 |
| WA | ours 6, open 2 | 35.5% | 1.5200 | 376 | +9.3% (2.0%) | +39.8 | +70.5 |
| WA | both every month | 37.0% | 1.5172 | 405 | +10.0% (1.9%) | +46.2 | +99.5 |
| Tasmania | ours 6, open 2 | 38.6% | 1.3891 | 114 | +15.0% (3.0%) | +24.0 | +42.0 |
| Tasmania | both every month | 41.0% | 1.3870 | 132 | +16.0% (2.9%) | +28.5 | +35.4 |

- **Victoria: nothing.** The open model refitted monthly makes 1.4 more units in 22 months. With 22 months of a state's
  own races and Isolynx-free inputs that hardly drift, two months of staleness costs nothing measurable.
- **SA, WA and Tasmania: every state better, on every measure.** Log loss down 0.002 to 0.003, 1.4 to 2.4 points more
  of TAB's distance closed, and +33.8 corrected BSP units between them (+311.2 to +345.0, +11%). The difference from
  Victoria is ours: refitted every month here, every six there. These states have a third of Victoria's races or less,
  so each month of new races is a larger share of what ours learns from.
- **What it means for live:** live refits both every Sunday, so the other states' live models sit nearer the monthly
  rows than the walks Tests 113 and 114 reported; those walks understated them by about a tenth. Victoria's walk is
  a fair picture of its live model.

## Test 117: the staking check, and what BSP says the bets should have won (21 Dec 2026, gh topaz run 50743755971, `topaz_round92.py`)

The founder, 21 Dec: "a staking check, the higher the units, the higher the ROI should be, and what does Betfair SP
tell us our units won should be versus what it is, because thats more of a reliable indicator". The open model's live
rule (a quarter of Kelly at the 2-point margin, capped) on Test 113's Victorian fit with no Isolynx (r91_VIC), every
bet at TAB's first price after its deduction, February 2025 on. "BSP says" is the price paid times BSP's chance, less
1, summed over the stakes: what the bets would have won if BSP's chances were the truth. The luck is the standard
deviation of the realised units if they were.

| group | bets | units staked | mean price paid | winners | A/E against raw BSP | A/E against corrected BSP | realised units (per unit) | raw BSP says (per unit) | corrected BSP says (per unit) | luck (SD) | price paid over BSP, median | paid longer than BSP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 2,341 | 2,342 | $4.02 | 865 | 0.976 | 0.977 | +218.3 (+9.3%) | +339.7 (+14.5%) | +333.5 (+14.2%) | 79.0 | 1.066 | 59% |

By stake (units of 1.87% of the bank):

| group | bets | units staked | mean price paid | winners | A/E against raw BSP | A/E against corrected BSP | realised units (per unit) | raw BSP says (per unit) | corrected BSP says (per unit) | luck (SD) | price paid over BSP, median | paid longer than BSP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 0.5 | 480 | 200 | $6.41 | 107 | 1.048 | 1.047 | +16.2 (+8.1%) | +12.5 (+6.3%) | +12.3 (+6.1%) | 21.0 | 1.000 | 50% |
| 0.5 to 1 | 996 | 706 | $3.99 | 327 | 0.958 | 0.959 | +42.7 (+6.0%) | +58.4 (+8.3%) | +58.1 (+8.2%) | 39.7 | 1.028 | 54% |
| 1 to 1.5 | 426 | 517 | $3.04 | 186 | 0.954 | 0.958 | +19.5 (+3.8%) | +81.0 (+15.7%) | +78.2 (+15.1%) | 37.6 | 1.086 | 64% |
| 1.5 to 2 | 212 | 362 | $2.59 | 112 | 1.027 | 1.031 | +70.8 (+19.6%) | +60.2 (+16.6%) | +57.6 (+15.9%) | 32.6 | 1.116 | 72% |
| 2 to 2.6 | 128 | 292 | $2.26 | 70 | 0.949 | 0.950 | +31.1 (+10.6%) | +50.9 (+17.4%) | +50.7 (+17.3%) | 29.2 | 1.117 | 75% |
| 2.6 or more (the cap) | 99 | 264 | $2.16 | 63 | 0.964 | 0.964 | +37.9 (+14.3%) | +76.7 (+29.0%) | +76.7 (+29.0%) | 29.9 | 1.189 | 88% |

By the edge at the price paid (our chance x the price paid, less 1):

| group | bets | units staked | mean price paid | winners | A/E against raw BSP | A/E against corrected BSP | realised units (per unit) | raw BSP says (per unit) | corrected BSP says (per unit) | luck (SD) | price paid over BSP, median | paid longer than BSP |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0% to 5% | 160 | 147 | $1.72 | 95 | 0.986 | 0.990 | +2.8 (+1.9%) | +1.7 (+1.2%) | +1.2 (+0.8%) | 8.8 | 1.021 | 56% |
| 5% to 10% | 728 | 653 | $2.44 | 344 | 1.014 | 1.015 | +34.7 (+5.3%) | +29.8 (+4.6%) | +29.1 (+4.4%) | 24.7 | 1.037 | 57% |
| 10% to 15% | 492 | 487 | $3.31 | 169 | 0.907 | 0.907 | +1.8 (+0.4%) | +43.3 (+8.9%) | +43.0 (+8.8%) | 27.4 | 1.065 | 59% |
| 15% to 20% | 318 | 322 | $4.21 | 108 | 1.053 | 1.053 | +61.3 (+19.0%) | +42.8 (+13.3%) | +42.8 (+13.3%) | 26.4 | 1.102 | 61% |
| 20% to 30% | 334 | 364 | $5.35 | 88 | 0.917 | 0.917 | +38.9 (+10.7%) | +74.7 (+20.5%) | +74.6 (+20.5%) | 33.9 | 1.117 | 62% |
| 30% or more | 309 | 370 | $8.39 | 61 | 0.923 | 0.932 | +78.8 (+21.3%) | +147.5 (+39.9%) | +143.0 (+38.7%) | 54.4 | 1.216 | 61% |

The halves: Feb 2025 to Jan 2026, 1,322 bets, realised +129.3 units (+9.8%), corrected BSP says +176.0 (+13.4%), luck
60.8; Feb 2026 on, 1,019 bets, realised +88.9 (+8.7%), corrected BSP says +157.5 (+15.4%), luck 50.5, and 63% of the
bets paid more than BSP (56% in the first half). At $50 a unit: $117,076 staked, the corrected BSP says +$16,675,
realised +$10,913.

What it shows:
- **The staking is the right way up.** What BSP says a unit is worth rises with the stake at every step: 6.1%, 8.2%,
  15.1%, 15.9%, 17.3% and 29.0% from the smallest stakes to the capped ones, and with the edge from 0.8% to 38.7%.
  Each half climbs the same way (2.6% to 28.6%, and 10.4% to 29.4%) with one flat step. The biggest stakes also beat
  BSP most often: 88% of the capped bets paid more than BSP, against 50% of the smallest.
- **Realised is behind what BSP says, by luck's measure.** +218.3 units against +333.5 is 1.5 standard deviations of
  luck short over 22 months, and it is short in both halves. The winners ran at 0.977 of BSP's count (865 against
  about 885). The realised return by stake is noisy (the 1 to 1.5 unit bets made +3.8% where BSP says +15.1%; the
  1.5 to 2 unit bets made +19.6% where it says +15.9%), which is why BSP is the better judge of a staking plan.
- Nothing changes on the card: the stakes stay a quarter of Kelly, capped.

## Test 118: rules on Betfair, for an API key (21 Dec 2026, gh topaz run 50747098498, `topaz_round93.py`)

The founder, 21 Dec: "I'd love to find some rules based on betfair SP like laying drifters etc that I could give you
the API Key and we make a profit ... see if anything sticks like 1.6x drifting our price lay". Tests 1, 7, 25, 34, 39,
40, 42 and 45 to 48 had tried angles, the drift, blends and rule searches at BSP with the older models and found
nothing after 8% commission. This test puts the open model's price (Test 113's Victorian fit, r91_VIC, out of sample
from February 2025) against Betfair, and adds orders resting on Betfair at our price.

119,339 runners in 17,145 Victorian races from February 2025 with BSP, the corrected BSP and our price. Betfair
matched a median $8,497 a race before the off (a quarter of races under $6,044) and $3,582 at BSP. Six families, each
stated before the run, in four price bands, back and lay: 288 cells. A back wins (price - 1) less 8%, or loses 1; a
lay wins 1 less 8%, or loses (price - 1); both are per unit of the backer's stake. A rule passes when it is positive
after commission in both halves (Feb 2025 to Jan 2026, Feb 2026 on) on at least 200 bets a half.

### Does our price say anything BSP does not?

No. Blended with BSP, our price gets a weight of 0.026 fitted on the first half and -0.098 fitted on the second, and
the blend scores worse than BSP alone on the other half (winner log loss 1.4625 against 1.4623, and 1.4822 against
1.4814). Runners grouped by how far BSP is from our price win what BSP says, within the luck:

| BSP over our price | runners | winners | A/E against raw BSP (1st / 2nd) | A/E against corrected BSP (1st / 2nd) |
|---|---|---|---|---|
| 0x to 0.5x | 3,761 | 469 | 1.022 / 1.075 | 1.016 / 1.068 |
| 0.5x to 0.7x | 12,070 | 1,939 | 0.993 / 1.053 | 0.992 / 1.048 |
| 0.7x to 0.85x | 17,130 | 3,344 | 0.986 / 0.973 | 0.986 / 0.970 |
| 0.85x to 1x | 20,288 | 4,408 | 1.011 / 0.997 | 1.011 / 0.995 |
| 1x to 1.2x | 22,357 | 3,763 | 1.000 / 1.006 | 0.998 / 1.007 |
| 1.2x to 1.6x | 23,683 | 2,378 | 0.967 / 0.987 | 0.968 / 0.992 |
| 1.6x to 2.5x | 15,146 | 743 | 1.113 / 0.942 | 1.129 / 0.960 |
| 2.5x or more | 4,904 | 101 | 1.041 / 1.226 | 1.083 / 1.283 |

### The founder's rule: BSP at least 1.6x our price

| rule | side | bets (1st / 2nd half) | mean price | A/E against corrected BSP (1st / 2nd) | after 8% commission, per unit (1st / 2nd) | t | corrected BSP says, per unit (1st / 2nd) | on the money at risk (1st / 2nd) | both halves |
|---|---|---|---|---|---|---|---|---|---|
| A. BSP at least 1.6x our price, under $15 | back | 1,862 / 2,050 | $9.77 | 1.104 / 0.971 | +2.8% / -9.8% | -0.8 |  |  | no |
| A. BSP at least 1.6x our price, under $6 | back | 265 / 278 | $4.87 | 1.157 / 1.005 | +5.6% / -6.1% | -0.1 |  |  | no |
| A. BSP at least 1.6x our price, $6 to $15 | back | 1,597 / 1,772 | $10.56 | 1.086 / 0.960 | +2.4% / -10.3% | -0.8 |  |  | no |
| A. BSP at least 1.6x our price, $15 to $40 | back | 2,913 / 3,009 | $25.76 | 1.085 / 1.054 | +0.1% / -6.3% | -0.5 |  |  | no |
| A. BSP at least 1.6x our price, under $15 | lay | 1,862 / 2,050 | $9.77 | 1.104 / 0.971 | -17.6% / -4.2% | -2.2 |  | -2.01% / -0.48% | no |
| A. BSP at least 1.6x our price, under $6 | lay | 265 / 278 | $4.87 | 1.157 / 1.005 | -18.6% / -6.5% | -1.5 |  | -4.80% / -1.68% | no |
| A. BSP at least 1.6x our price, $6 to $15 | lay | 1,597 / 1,772 | $10.56 | 1.086 / 0.960 | -17.5% / -3.9% | -1.9 |  | -1.82% / -0.41% | no |
| A. BSP at least 1.6x our price, $15 to $40 | lay | 2,913 / 3,009 | $25.76 | 1.085 / 1.054 | -16.1% / -9.1% | -1.9 |  | -0.66% / -0.36% | no |

It loses in both halves in every band. These dogs win about what BSP says or a little more (A/E 1.10 and 0.97 under
$15, 1.09 and 1.05 at $15 to $40), and a lay needs them to win well under it, about 0.92 to 0.95, to pay the 8%.
Backing them does not pay either.

### Orders resting at our price

A back order at k x our price counts as filled when the highest price matched before the off reached it; a lay order
at our price / k when the lowest price matched reached it. A back order at 1.1x our price fills on 69% of runners, at
1.5x on 37%, at 2x on 18%; a lay order at our price / 1.1 on 62%, at / 2 on 11%.

| rule | side | bets (1st / 2nd half) | mean price | A/E against corrected BSP (1st / 2nd) | after 8% commission, per unit (1st / 2nd) | t | corrected BSP says, per unit (1st / 2nd) | on the money at risk (1st / 2nd) | both halves |
|---|---|---|---|---|---|---|---|---|---|
| E. back order at 1.1x our price, under $15 | back | 24,220 / 22,777 | $6.96 | 1.002 / 0.996 | -12.2% / -12.9% | -12.4 | -12.9% / -12.4% |  | no |
| E. back order at 1.5x our price, under $15 | back | 7,611 / 7,784 | $8.69 | 1.021 / 0.996 | +0.2% / -1.1% | -0.2 | -2.1% / -2.3% |  | no |
| E. back order at 2x our price, under $15 | back | 1,625 / 1,645 | $10.23 | 0.952 / 0.978 | +9.0% / -0.2% | +0.8 | +11.4% / +3.3% |  | no |
| E. lay order at our price / 1.1, under $15 | lay | 23,117 / 21,430 | $6.45 | 1.002 / 1.008 | -14.6% / -16.1% | -13.3 | -13.5% / -13.9% | -2.66% / -2.98% | no |
| E. lay order at our price / 1.5, under $15 | lay | 8,389 / 7,905 | $7.26 | 1.003 / 1.027 | -7.9% / -9.7% | -4.4 | -4.9% / -5.0% | -1.25% / -1.57% | no |
| E. lay order at our price / 2, under $15 | lay | 2,493 / 2,377 | $7.96 | 0.987 / 1.011 | -0.3% / +2.8% | +0.4 | +1.1% / +1.3% | -0.04% / +0.41% | no |

An order close to our price is filled most of the time and loses 12 to 16% a bet: it is filled when the market has
moved through our price, and the market is right. Further out the orders fill less often and lose less, and none is
ahead in both halves by more than luck. This is also the most a resting order could have got, because the files do not
say how much money traded at the extreme price.

### What passed

288 cells tried; 9 were positive after commission in both halves on at least 200 bets a half. The best t is +1.0. On
made-up prices with no edge in them 4 of 288 pass by luck alone.

| rule | side | bets | return per unit, mean of the halves | t |
|---|---|---|---|---|
| F. average matched price at least 1.4x our price, $15 to $40 | lay | 7,969 | +5.2% | +1.0 |
| E. lay order at our price / 2, $6 to $15 | lay | 3,170 | +4.2% | +0.8 |
| E. back order at 1.5x our price, under $6 | back | 3,991 | +2.3% | +0.8 |
| B. BSP at most our price / 1.4, $15 to $40 | back | 3,600 | +6.9% | +0.8 |
| D. BSP at most TAB's first price / 1.6, $6 to $15 | back | 487 | +8.8% | +0.7 |
| B. BSP at most our price / 1.6, $15 to $40 | back | 2,289 | +7.4% | +0.6 |
| B. BSP at most our price / 2, $15 to $40 | back | 998 | +7.1% | +0.4 |
| F. average matched price at most our price / 1.4, $6 to $15 | back | 5,168 | +1.5% | +0.4 |
| F. average matched price at least 1.6x our price, $15 to $40 | lay | 5,208 | +1.7% | +0.3 |

What it shows:
- **Nothing sticks on Victoria's win market.** Not the founder's lay, not its back, not TAB's drifters or firmers
  taken at BSP, not orders resting at our price, not the going price against ours. BSP already holds what our price
  knows, and 8% commission is more than any lean left in it.
- **The nearest thing** is backing dogs BSP has at $15 to $40 that we rate much longer (BSP at most our price / 1.4):
  they win 16% and 18% more often than BSP says in the two halves, +3.9% and +9.8% after commission on 3,600 bets,
  t +0.8. That is a market-backed outsider, not our pick, and at that t it is not a rule.
- **The model's edge is at TAB's first price**, hours before the off, where Test 117 has it at +14.2% a unit by BSP's
  own measure. By the jump the exchange has it all.

### The same test on SA, WA and Tasmania (gh topaz runs 50748441639, 50748458550 and 50748477168)

Each state's own fit from Test 113, the same 288 cells. Betfair matches about as much a race there as in Victoria (a
median $7,555, $8,643 and $9,523 before the off).

| state | runners | races | BSP blended with our price: our weight, fitted on each half | blend less BSP, winner log loss, each half scored | cells passed | best t |
|---|---|---|---|---|---|---|
| VIC | 119,339 | 17,145 | 0.026 / -0.098 | +0.0002 / +0.0008 | 9 | +1.0 |
| SA | 41,053 | 7,207 | 0.080 / 0.053 | -0.0001 / -0.0001 | 15 | +1.9 |
| WA | 24,641 | 3,549 | 0.172 / -0.082 | +0.0013 / +0.0011 | 24 | +2.5 |
| TAS | 11,316 | 1,619 | 0.169 / 0.311 | -0.0023 / +0.0028 | 13 | +2.0 |

The founder's lay (BSP at least 1.6x our price, under $15), per unit after commission in the two halves:

- VIC -17.6% / -4.2% on 1,862 / 2,050 lays (A/E 1.104 / 0.971, t -2.2)
- SA -10.6% / -26.4% on 892 / 727 lays (A/E 1.085 / 1.151, t -2.4)
- WA -14.3% / +19.1% on 380 / 357 lays (A/E 1.054 / 0.745, t +0.2)
- TAS +11.1% / -27.0% on 198 / 173 lays (A/E 0.849 / 1.263, t -0.5)

- **No rule passes in more than one state by more than luck.** 57 cells passed somewhere; three passed in two states
  or more, each at a t of 2.2 or less, and one of the three is the far back order below.
- **WA's lay of TAB's drifters is one state's luck.** Laying a dog whose TAB price has drifted 1.2x or more, at BSP
  under $15, made +12.4% and +6.8% in WA's halves (t +2.4, and more at 1.4x and 1.6x). The same lay loses in Victoria
  on five times the bets (-7.0% and -5.2%), in SA and in Tasmania, and in WA itself it loses at $15 to $40.
- **The one family ahead in all four states** is a back order resting well above our price on a dog we rate short
  (the order at 1.5x or 2x our price, its price under $6). Test 120 takes it apart.

## Test 119: everything known at the jump, fitted (21 Dec 2026, gh topaz runs 50749102463 and 50749119281, `topaz_round94.py`)

The founder, on Test 118: "did you test everything". Test 118 tried hand rules one condition at a time. This hands one
fitted model everything known at the jump at once (BSP, our price, TAB's first and last price, Betfair's average
matched price, the highest and lowest price matched, and the money) and lets it find the rule. Two models: a blend (a
conditional logit, the race softmax of weighted logs) and a boosted model that starts from BSP and learns what is left.
Each is fitted on one half and bet on the other, both ways round, so every bet is out of sample. "Before the jump"
leaves BSP out, decides on the average matched price and is paid at BSP. Then two-condition hand rules, and the open
model's TAB bets laid off at BSP. 216 cells a state. Victoria and SA.

| state, scored half | BSP | the blend at the jump | the boosted model at the jump | the average matched price | the blend before the jump |
|---|---|---|---|---|---|
| VIC, Feb 2026 on | 1.4619 | 1.4620 | 1.4619 (0 rounds) | 1.4664 | 1.4659 |
| VIC, Feb 2025 to Jan 2026 | 1.4817 | 1.4819 | 1.4817 (0 rounds) | 1.4837 | 1.4837 |
| SA, Feb 2026 on | 1.2376 | 1.2380 | 1.2373 (25 rounds) | 1.2393 | 1.2396 |
| SA, Feb 2025 to Jan 2026 | 1.3058 | 1.3043 | 1.3058 (0 rounds) | 1.3076 | 1.3056 |

(Winner log loss; lower is better.)

- **In Victoria nothing beats BSP alone.** The blend is worse than BSP both ways round, and the boosted model, free to
  use every ratio, the money, the box, the distance and the track, chose 0 rounds both times: the price alone. 7 of
  216 cells passed, the best t +1.5.
- **In SA there is a lean and it is not enough.** The blend puts weight on our price in both halves (+0.35 and +0.15)
  and takes it off TAB's first price (-0.48 and -0.20), and it beats BSP one way round (1.3043 against 1.3058) and not
  the other. Backing at BSP where it sees any edge made +19.6% in the first half and +1.8% in the second (3,356 bets
  under $15, t +2.0): the half that was bet forward in time made nothing to speak of. 13 of 216 passed, the best t
  +2.0.
- **The two-condition rules add nothing.** The founder's lay with a TAB drift as well: -20.6% and -1.5% in Victoria
  under $15. Our top pick when it is not the BSP favourite: -7.5% and -8.1% backed. Thin races are no softer: the 1.2x
  back in the thin third of races by money lost 11.2% and 15.7%.

### The open model's TAB bets laid off at BSP

A lay at BSP sized so the profit is the same whether the dog wins or loses, 8% commission on the lay's winnings.
Units are the card's (1.87% of the bank).

Victoria:

| which bets are laid off | bets | laid off | all run: realised units / corrected BSP says / luck SD | with the lay-off: realised / says / luck SD | says, 1st / 2nd half |
|---|---|---|---|---|---|
| none | 2,339 | 0 | +217.3 / +333.0 / 79.0 | +217.3 / +333.0 / 79.0 | +176.0 / +157.0 |
| all of them | 2,339 | 2,339 | +217.3 / +333.0 / 79.0 | +233.4 / +233.4 / 0.0 | +119.5 / +113.9 |
| price paid at least 1.1x BSP (firmed) | 2,339 | 1,035 | +217.3 / +333.0 / 79.0 | +312.9 / +280.1 / 47.3 | +148.3 / +131.8 |
| price paid at least 1.2x BSP (firmed) | 2,339 | 738 | +217.3 / +333.0 / 79.0 | +302.5 / +291.9 / 53.2 | +154.4 / +137.5 |
| price paid at least 1.3x BSP (firmed) | 2,339 | 527 | +217.3 / +333.0 / 79.0 | +301.7 / +300.9 / 57.8 | +159.0 / +141.9 |
| price paid at least 1.5x BSP (firmed) | 2,339 | 259 | +217.3 / +333.0 / 79.0 | +329.3 / +314.1 / 64.9 | +166.3 / +147.7 |
| BSP at least 1.1x the price paid (drifted) | 2,339 | 657 | +217.3 / +333.0 / 79.0 | +188.1 / +312.4 / 72.0 | +162.5 / +149.9 |
| BSP at least 1.3x the price paid (drifted) | 2,339 | 298 | +217.3 / +333.0 / 79.0 | +182.7 / +325.1 / 76.0 | +170.2 / +154.9 |

SA:

| which bets are laid off | bets | laid off | all run: realised units / corrected BSP says / luck SD | with the lay-off: realised / says / luck SD | says, 1st / 2nd half |
|---|---|---|---|---|---|
| none | 1,389 | 0 | +300.8 / +216.5 / 56.2 | +300.8 / +216.5 / 56.2 | +74.4 / +142.1 |
| all of them | 1,389 | 1,389 | +300.8 / +216.5 / 56.2 | +136.8 / +136.8 / 0.0 | +35.7 / +101.1 |
| price paid at least 1.1x BSP (firmed) | 1,389 | 617 | +300.8 / +216.5 / 56.2 | +268.4 / +177.7 / 36.7 | +56.8 / +120.9 |
| price paid at least 1.2x BSP (firmed) | 1,389 | 390 | +300.8 / +216.5 / 56.2 | +273.4 / +190.8 / 42.8 | +62.6 / +128.3 |
| price paid at least 1.3x BSP (firmed) | 1,389 | 251 | +300.8 / +216.5 / 56.2 | +283.0 / +198.9 / 46.6 | +66.9 / +132.0 |
| price paid at least 1.5x BSP (firmed) | 1,389 | 121 | +300.8 / +216.5 / 56.2 | +279.8 / +207.2 / 50.2 | +70.3 / +136.9 |
| BSP at least 1.1x the price paid (drifted) | 1,389 | 324 | +300.8 / +216.5 / 56.2 | +256.1 / +201.6 / 51.5 | +66.2 / +135.4 |
| BSP at least 1.3x the price paid (drifted) | 1,389 | 141 | +300.8 / +216.5 / 56.2 | +266.8 / +210.8 / 54.6 | +71.4 / +139.4 |

- **Laying everything off locks +233.4 units in Victoria with no luck left in it**, against +333.0 that BSP says the
  bets are worth run to the line: 70% of the edge, for certain. In SA +136.8 against +216.5 (63%).
- It costs the commission, a third of the edge. Laying off only what has firmed 1.5x keeps +314.1 of the +333.0 and
  takes the luck from 79.0 units to 64.9.
- A lay that size has to fit in the BSP pool: Betfair matches a median $296 a runner at BSP in Victoria, so it holds
  at $50 a unit and not far beyond.
- **Decision:** none taken. Nothing is laid off without the founder's word.

## Test 120: the back order far above our price on the dogs we rate short, sized (21 Dec 2026, gh topaz runs 50751049332, 50751067678, 50751085550 and 50751102796, `topaz_round95.py`)

The one Test 118 family ahead in all four states. A back order rests on Betfair at k x our price and counts as filled
when the highest price matched before the off reached it; it is paid at the order's price, less 8% on a win. This cuts
it by our price. It is the same data as Test 118, cut finer after seeing it, so it sizes the rule and proves nothing
new.

The order at 1.5x our price, by state, the two halves:

| our price | state | fills (1st / 2nd) | after 8% commission, per unit (1st / 2nd) | t | corrected BSP says, per unit (1st / 2nd) |
|---|---|---|---|---|---|
| under $2 | VIC | 126 / 169 | +39.3% / +21.7% | +4.0 | +15.6% / +18.3% |
| under $2 | SA | 124 / 125 | +24.3% / +12.0% | +2.3 | +11.2% / +16.3% |
| under $2 | WA | 49 / 51 | -11.7% / +15.5% | +0.2 | +5.6% / +16.1% |
| under $2 | TAS | 54 / 57 | +38.3% / +17.6% | +2.5 | +11.8% / +26.7% |
| $2 to $3 | VIC | 745 / 822 | +5.1% / +3.2% | +1.0 | +4.0% / +9.4% |
| $2 to $3 | SA | 416 / 349 | +13.4% / +13.5% | +2.3 | +1.5% / +3.9% |
| $2 to $3 | WA | 185 / 168 | +7.4% / -11.9% | -0.2 | +1.4% / +6.5% |
| $2 to $3 | TAS | 95 / 84 | +0.7% / +8.7% | +0.4 | +3.1% / +4.7% |
| $3 to $4 | VIC | 1,092 / 1,037 | -0.4% / -5.2% | -0.7 | +1.6% / -0.2% |
| $3 to $4 | SA | 488 / 396 | +4.8% / -6.7% | -0.1 | -4.2% / -6.8% |
| $3 to $4 | WA | 199 / 193 | +9.9% / +0.5% | +0.5 | -4.6% / -0.6% |
| $3 to $4 | TAS | 118 / 84 | +15.7% / -15.0% | +0.2 | -2.8% / -4.3% |

The order at 2x our price, our price under $3:

| state | fills | a month | winners / BSP's count | after 8% commission, per unit | corrected BSP says, per unit | BSP ended at or over the order's price | ceiling on the money at the order's price, median |
|---|---|---|---|---|---|---|---|
| VIC | 327 | 15.3 | 86 / 88.8 | +16.7% | +22.4% | 28% | $915 |
| SA | 168 | 7.9 | 54 / 41.9 | +43.6% | +10.7% | 38% | $863 |
| WA | 73 | 3.4 | 19 / 19.1 | +15.6% | +13.8% | 30% | $934 |
| TAS | 46 | 2.2 | 20 / 14.7 | +68.0% | +30.2% | 28% | $1,003 |

What it shows:
- **The shorter we rate the dog, the better the order does.** On dogs we rate under $2, the order at 1.5x our price
  filled 755 times in the four states over 21 months (35 a month), made +21.7% a bet after commission, ahead in seven
  of eight state-halves, and the corrected BSP says the price taken was worth +15.6% (ahead in all eight, 5.6% to
  26.7%). At $2 to $3: 2,864 fills, +5.9% realised, +5.1% by BSP. At $3 to $4 it is gone.
- **It is a price, not a pick.** At 2x, the filled dogs win about what BSP says in Victoria and WA (0.97 and 1.00 of
  its count; SA and Tasmania ran above it on 168 and 46 fills). The money is in the price: when a dog the open model rates a short favourite trades on Betfair at half as
  much again, the price mostly comes back in before the off. Where BSP ends at or over the order (about three fills in
  ten) the order was wrong and BSP says it lost 19% to 27%.
- **The files cannot say two things, and both decide it.** When the high price traded: our price exists only after
  TAB opens, and a trade the night before could not have been ours. And how much: the ceiling on the money matched at
  or over the order's price is a median of about $900 a fill, under $100 on 0 to 3% of fills, but a ceiling is the
  most it can have been, not what it was.
- **Size, at best:** at $50 a fill, every fill real and whole, BSP's measure is about +$276 a month on the dogs under
  $2 and +$342 on the $2 to $3 dogs across the four states.
- **Next, on the founder's word only:** record the live Betfair book for these dogs from TAB's open (a paper run), or
  rest small real orders. Either needs an API key, added as an Actions secret. Nothing is placed without his OK.

## Test 121: all four states pooled, with Victoria's tracking data (21 Dec 2026, gh topaz run 50757993225, `topaz_round91.py`)

Test 114 left one combination untried: the four states' races in one model, with Isolynx on Victoria's dogs. This is
it: ours walked on SA's, WA's, Tasmania's and Victoria's races from 2020 (776,404 runners, 187 inputs, refitted every six
months), the open model on top, scored for each state on its own by the live rule. February 2025 to 13 November 2026.

| state | own model (as it runs now): bets, corrected BSP per unit (SE), units, realised | all four with the tracking: bets, corrected BSP per unit (SE), units, realised | by half (corrected BSP per unit) | winners' log loss, own / all four |
|---|---|---|---|---|
| VIC (own has the tracking, Test 115) | 2,610, +14.8% (0.9%), +381.9, +280.3 | 2,588, **+16.2% (0.9%), +416.3**, +313.6 | +15.4% / +17.3% | 1.5581 / 1.5583 |
| SA | 1,396, +12.6% (0.9%), +219.0, +303.2 | 1,432, **+14.9% (1.0%), +279.4**, +325.8 | +10.3% / +19.7% | 1.3246 / 1.3271 |
| WA | 353, +7.7% (1.5%), +29.6, +52.6 | 365, **+11.0% (2.9%), +45.1**, +89.9 | +7.8% / +14.9% | 1.5201 / 1.5179 |
| TAS | 216, +10.8% (1.9%), +32.5, +8.6 | 113, **+15.0% (3.2%)**, +22.5, +35.5 | +11.5% / +19.6% | 1.3967 / 1.3843 |
| all four | 4,575, +13.2%, +663.0, +644.7 | 4,498, **+15.3%, +763.3, +764.8** | | |

What it shows:
- **The best result so far, on the same number of bets:** +100.3 units by the corrected BSP and +120.1 realised over 22
  months, about $230 to $270 a month at $50 a unit. The return per unit staked goes from 13.2% to 15.3%.
- **Victoria gains on top of its tracking data** (+34.4 units), as it did without it (+39.8, Test 114). Each state's gain
  is inside the luck on its own; three states of four gain by the corrected BSP, all four gain realised, and both halves
  are positive everywhere.
- **The forecast is no sharper** (Victoria's distance to BSP closed is 40.2% either way), as in Test 114: the gain is on
  the dogs it bets.
- For SA the tracking adds nothing (+281.4 without it, +279.4 with); it is Victoria's dogs that carry it.

This was reported on 21 December as failed: an earlier attempt had been, and this run was filed with it. It was found on
22 December when the founder asked where Victoria was in the comparison. What it means: run it on paper in all four
states beside the models running now.

## Test 122: Tasmania's first position from the first split (21 Dec 2026, gh topaz runs 50765586147, 50765589123, 50766019376 and 50766562504, `topaz_pir_probe.py`, `topaz_round91.py`)

Founder, on Tasmania's weekly train dying for want of running positions: "Surely they do". They do, in another field.
`topaz_pir_probe.py` (counts only) found Tasmania's `pir` filled on 92% of runs but as a single digit that is never 1
in any of 10,654 races, never the finish and never the first-split position: a placeholder, not a position. WA's
`pir` names one leader in about 2,000 to 2,400 races a year. Tasmania's `split_pos` (Topaz's first-split position) is
the real thing: on 12% of runs to 2022, 38% in 2023 and 85 to 91% since 2024, naming one leader in about 800 races a
year. So every input read from `pir` (the lead label and lead chance, style, prev_led, the track's leader-win rate)
was noise in Tasmania.

`WALK_PIR_FROM_SPLIT=yes` (topaz_walk.build) gives a race whose `pir` names no leader its first positions from
`split_pos`; off by default, and a race whose `pir` does name a leader is never touched. Tasmania re-walked with it
(walk 9cb6b85af9df011c; the lead model got 2 half-year fits, its 1,500-race floor first met in 2025):

| Tasmania, Feb 2025 on | distance to BSP closed | winners' log loss | bets | corrected BSP per unit | corrected BSP units | realised units |
|---|---|---|---|---|---|---|
| as walked (Test 113, junk `pir`) | 38.2% | 1.3967 | 216 | +10.8% (1.9%) | +32.5 | +8.6 |
| first position from the first split | 38.3% | 1.3968 | 198 | +10.0% (1.9%) | +28.0 | +34.0 |

Nothing moves. On the same 5,144 clean runners the two price the field the same to the fourth decimal; the units are
within one standard error (the realised +34.0 is luck, 20 units of SD). The model already reads early speed from
Tasmania's first-split TIMES, which Topaz has on the same runs, so the position adds nothing those times do not
already say, and the placeholder `pir` was an input the boosted trees learned to ignore. Tasmania's paper model stays
as walked; the switch stays in the code, off. The weekly train now saves no lead model under the 1,500-race floor
(Tasmania's had none to fit, and the train died on it) and the price run leaves the lead chance out, as the walk did.

## Test 123: where the open model's remaining distance to BSP sits (21 Dec 2026, gh topaz runs 50775029242 and 50775038854, `topaz_round96.py`)

Founder: "It's crazy we can't get closer to bsp with all this data", then "Go". The open model closes about 39% of
TAB's first book's distance to the corrected BSP. Round 96 splits what is left (Feb 2025 on, every race with BSP on
every runner; Victoria 17,145 races on fit r91_VIC, SA 7,207 on r91_SA). A runner's part of a race's distance is
q log(q / p) - q + p, never negative, adding up to the race's distance.

**The late money knows something.** Runners grouped by BSP's price against ours; winners against our count and BSP's:

| BSP's price against ours | VIC runners | VIC: A/E against ours / against BSP | SA runners | SA: A/E against ours / against BSP |
|---|---|---|---|---|
| under 0.6x | 7,943 | 2.076 / 1.031 | 2,670 | 2.022 / 1.002 |
| 0.6x to 0.8x | 17,566 | 1.387 / 0.992 | 6,003 | 1.366 / 0.979 |
| 0.8x to 1.25x | 52,152 | 1.006 / 0.995 | 18,398 | 1.007 / 0.995 |
| 1.25x to 1.67x | 21,915 | 0.718 / 1.008 | 7,352 | 0.717 / 1.007 |
| over 1.67x | 19,764 | 0.487 / 1.030 | 6,631 | 0.543 / 1.159 |

In both states, a dog BSP backs to under 0.6 of our price wins twice as often as we said and as often as BSP said; a
dog BSP lets drift past 1.67 of our price wins half as often as we said. The same holds on the dogs we rate under $10.
BSP's moves after TAB opens are information, not noise: someone knows something on the day that form at 7:25am does not
carry. Test 109 found the same from the other side: TAB's own price later on race day is right more often than the open
model allows, and there is no second window against it.

**Where the rest sits:**

- **The movers.** Runners BSP moved past 0.6x or 1.67x of our price are 23% of Victoria's runners and 57% of the
  model's remaining distance (27% and 30%); runners BSP left within 0.8x to 1.25x are 44% of runners and 8% of it.
- **Not late scratchings.** Races with one or more dogs scratched after the open sit at the same distance as the rest
  (VIC 50.6 and 51.5 against 53.3; SA a little worse at 2 or more, 4% of races).
- **Not thin Betfair markets.** The distance grows with Betfair's money on the race (VIC thinnest fifth 46.1, deepest
  59.3; SA 41.0 to 57.8). BSP is not a noisy answer where little is matched; the races with the most money carry the
  most late information.
- **Open races, not hot favourites.** The model's distance is flat (VIC 50 to 55) whatever the favourite's strength;
  TAB's first book is the one that swings (64 in open races, 126 where BSP's favourite is 60% or more), so the model
  closes 60% of TAB's distance in hot-favourite races and 13% in open ones (SA 62% and 4%).
- **The middle of the market.** By the runner's BSP price, the model closes 63 to 67% of TAB's part at under $2 and
  over $20 and about none of it at $3 to $10 (VIC +1% and -19%; SA -13% and -4%). Grouping by BSP's price groups by
  the answer, so this partly restates the movers above.
- The hour-of-the-jump table is left out: the start times were read in the wrong time zone, so its bands are wrong.

What it means: the distance left is mostly information that reaches the market after TAB opens, concentrated in the
runners it moves a long way. Form at 7:25am cannot hold it. Getting closer to BSP needs a source of that information
before the open, or a bet later in the day against a price that already carries it, and Test 109 found no edge there.
The open model's edge is that TAB's first price is further from the truth than ours, and that is measured against BSP
with the late information already in it.

## Test 124: the dog's weight as the live card has it, the night before (21 Dec 2026, gh topaz runs 50784293435, 50784297671, 50788911202 and 50788915185, `topaz_walk.py` WALK_WEIGHT=lagged, `topaz_round96.py` sections 4 and 5)

Topaz fills a dog's weight at kennelling, after TAB opens, so the night-before card carries none (SA's card for 22 Dec:
0 of 128 runners). Every walk above trained and priced on race-day weight; the live models price every runner with
weight and weight change blank. `WALK_WEIGHT=lagged` gives each runner the weight and change of its last weighed start
on an earlier day, which is what the card can know, and both states were walked again with it (Feb 2025 on, the live
rule):

| | VIC, race-day weight | VIC, the night before | SA, race-day weight | SA, the night before |
|---|---|---|---|---|
| of TAB's distance to BSP closed | +38.7% | +38.4% | +41.7% | +41.5% |
| winners' log loss | 1.5604 | 1.5604 | 1.3246 | 1.3257 |
| bets | 2,341 | 2,262 | 1,396 | 1,425 |
| corrected BSP per unit staked | +14.2% | +14.9% | +12.6% | +12.6% |
| corrected BSP units | +333.5 | +338.1 | +219.0 | +222.6 |
| realised units | +218.3 | +243.2 | +303.2 | +234.4 |

Race-day weight was not flattering the backtests: with only what the card knows, the corrected BSP units are the same
or a little better in both states. The realised units move within their luck (VIC up 25 against
a standard deviation of 79.5; SA down 69 against 56.5). The live models are still trained on race-day weight and priced with it blank; training them with
`WALK_WEIGHT=lagged` would make them the walks in the second and fourth columns.

**The weight on the day, against the late money (section 4).** Victoria, by the change since the dog's last weighed
start (it is known only after TAB opens):

| change | runners | share | A/E against ours | against BSP |
|---|---|---|---|---|
| down 1kg or more | 667 | 0.6% | 0.937 | 0.915 |
| down 0.5 to 0.9kg | 6,955 | 5.8% | 1.015 | 1.021 |
| within 0.4kg | 94,602 | 79.3% | 1.004 | 1.010 |
| up 0.5 to 0.9kg | 7,296 | 6.1% | 0.951 | 0.900 |
| up 1kg or more | 830 | 0.7% | 0.957 | 0.900 |

A dog half a kilo or more heavier than last time wins about 10% less often than BSP says (SA: 1kg or more, 379
runners, 0.727). The market does not fully price the weigh-in, but it reaches nobody before TAB's open, so it is
nothing the morning bets can use.

**Heavy at the last start and ran poorly (section 5, founder: "maybe if it's heavy and runs a bad race it's more
likely to be good next start?").** A poor run is a dog GRV's SP made a 20%+ chance finishing 4th or worse. Victoria's
dogs half a kilo or more heavier at that start win next time as often as we say (463 runners, A/E 1.022 against ours,
1.030 against BSP; under $10, 311 runners, 1.018 and 1.030). SA's read 1.123 against ours, on 35 winners, too few to
separate from luck. The model and the market already price it; there is no rule in it.

## Test 125: who steams after TAB opens, and can we see them coming (21 Dec 2026, gh topaz runs 50790710136 and 50790713363, `topaz_round96.py` section 6)

Founder: "The steamers, what do they weigh more than us". A steamer is a runner BSP backs to under 0.6 of our price:
6.7% of Victoria's runners and 6.5% of SA's (Feb 2025 on). They win about twice as often as we say and as often as BSP
says (A/E about 2.0 against ours, about 1.0 against BSP).

- **Who they are.** The steam rate rises with our price (Victoria 0.3% under $3, 1.9% at $3 to $5, 5.5% at $5 to $10,
  8.6% at $10 to $20, 10.8% at $20 and over). It is higher for debutants (13.4%), dogs back from 61 days or more
  (8.6%), dogs GRV did not tip (9.1%, against 2.5% for its first tip), and dogs from trainers winning under 10% (8.6%,
  against 4.1% at 20% or more). SA reads the same.
- **Can we see them coming.** A model of who steams, fitted on what is known at TAB's open: AUC 0.660 on the prices
  alone (ours, TAB's and the gap between them) and 0.691 with every morning input in Victoria (SA 0.656 and 0.678).
  The prices carry most of it; weight carries 1.0% of the gain.
- **The top 5% it predicts.** Victoria: A/E 0.757 against TAB's first price, 1.234 against ours, 1.070 against BSP (SA
  0.881, 1.315 and 1.217). They win more often than we say, but less often than TAB's first price says, so there is no
  back bet at TAB's open in them. The late money knows something on the day that the morning cannot see.

## Test 126: does a smaller edge mean more profit? (22 Dec 2026, gh topaz run 50938870908, `topaz_round97.py`)

The founder, 22 Dec: "just want to see our edge if we make it smaller does it mean more profit". Test 90 said no for
Victoria's own model. This asks it of Test 121's four-state model on its saved fit, the same stakes, February 2025 to 13
November 2026. All four states:

| edge needed | bets | a month | units staked | corrected BSP per unit (SE) | corrected BSP units | realised units |
|---|---|---|---|---|---|---|
| any | 9,404 | 427 | 5,939 | +13.2% (0.6%) | +781.7 | +779.6 |
| 0.5 points | 7,768 | 353 | 5,853 | +13.4% (0.6%) | +783.0 | +784.9 |
| 1 point | 6,469 | 294 | 5,645 | +13.9% (0.6%) | +783.3 | +775.7 |
| 1.5 points | 5,392 | 245 | 5,347 | +14.5% (0.6%) | +776.1 | +763.9 |
| **2 points (the live rule)** | 4,498 | 204 | 5,000 | +15.3% (0.7%) | +763.3 | +764.9 |
| 2.5 points | 3,760 | 171 | 4,628 | +16.2% (0.7%) | +748.3 | +729.5 |
| 3 points | 3,092 | 141 | 4,194 | +17.4% (0.8%) | +729.5 | +671.9 |

What each step down adds on its own: 1.5 to 2 points, 894 bets at +3.7% (0.9%), +12.8 units; 1 to 1.5 points, 1,077 at
+2.4% (0.8%), +7.2; 0.5 to 1 point, 1,299 at -0.1%, -0.3; under 0.5, 1,636 at -1.5%, -1.3.

- **The edge is real down to 1 point and gone below it.** Going from 2 points to 1 adds 1,971 bets (90 a month) and +20.0
  units over 22 months, about $45 a month at $50 a unit, on stakes averaging a third of a unit.
- State by state the gain from 2 points to 1 is +10.1 units in Victoria, +5.5 in SA, +2.6 in Tasmania, +1.8 in WA.
- The other way costs more: 3 points gives up 33.8 units (93 realised) for a third fewer bets.
- The rule stays at 2 points.

## Test 127: the open brief, beat the open model by any method (22 Dec 2026, gh topaz run 50903304660, gh open brief runs 50945292663, 50964447625, 50964038168 and 50973317659, `open_brief.py`, `open_brief_methods.py`)

Founder, 22 Dec: "Sure", to locking September to December 2026 away and trying any method on Victoria. Every try is walked
the open model's way (refits every two months, only earlier races seen, the results of the races priced blanked) over
February 2025 to August 2026: 15,051 races, weights as the night-before card has them. The locked months (3,273 races)
sit in a cache the search cannot restore, and nothing here has seen them.

The bets are read two ways: by the live rule, and at the open model's own number of bets and total staked. A quarter of
Kelly stakes the edge a model claims, so of two models that forecast alike the surer one makes more units; the second
reading takes that out.

| try | winners' log loss better by (SE) | of TAB's distance to BSP closed | same bets and money: corrected BSP per unit | units | more than the open model (SE) | realised |
|---|---|---|---|---|---|---|
| **the open model** | | 39.5% | +14.5% | +313.0 | | +271.1 |
| the open model's own fit through the harness (`gbm_same`) | -0.0000 (0.0003) | 39.5% | | | | |
| that fit, four averaged (`gbm_bag`) | -0.0003 (0.0003) | 39.6% | | | | |
| a network over the whole race (`net_race`) | -0.0034 (0.0007) | 37.1% | +15.4% | +333.6 | +20.6 (16.4) | +277.3 |
| reading each dog's last ten runs in order (`net_runs`) | -0.0010 (0.0009) | 40.0% | +16.3% | +351.5 | +38.5 (17.1) | +232.2 |
| first taught on every race since 2020 without TAB's price (`net_pre`) | -0.0006 (0.0010) | 40.0% | +17.5% | +378.0 | +65.0 (18.1) | +245.4 |
| wider, twelve runs, taught longer (`net_big`) | +0.0008 (0.0010) | **41.6%** | +16.3% | +351.6 | +38.6 (15.4) | +217.5 |
| half the open model, half `net_pre` | +0.0015 (0.0005) | 41.9% | +17.7% | +382.9 | +69.9 (8.6) | +293.0 |
| **half the open model, half `net_big`** | **+0.0022 (0.0005)** | **42.7%** | **+17.5%** | **+378.0** | **+65.0 (8.3)** | **+295.1** |

- **The first thing to beat the open model's forecast since it was built.** Alone, a network taught on form first forecasts
  as well as the open model or better; averaged with it, better by four standard errors on the winners, which owes
  nothing to BSP, and by 55 to 83 units in each of the ten plain averages tried, in both halves.
- **The runs in order and the first teaching are what matter** (37.1% to 40.0%), then width (41.6%). Averaging the open
  model's own fits does nothing.
- Weights learnt on the walk's earlier months close more of the distance (43.4%) and choose worse bets (+16.1% a unit)
  than a plain half and half.
- By the live rule the blends bet about half as often, because they are less sure. Taking the open model's number of bets
  puts their smallest edge at 0.6 to 0.8 of a point.
- **Wider again stops paying** (`net_huge`, 256 wide, sixteen runs, run 50973514869): 42.9% alone and 44.5% averaged with
  the open model given Test 128's ratings, against 43.7% for `net_big` there, but +17.5% a unit at the same bets and
  money against +18.1%. With both networks in, 44.3% and +18.3%. The three cannot be told apart, so the simplest stands:
  half the open model with the ratings, half `net_big`.
- **By the live rule every blend makes fewer units than the open model** (+246.6 against +313.0 for the best), because it
  is less sure of its edges and bets about half as often. The rule for the locked months first compared units that way.
  It was changed on 22 Dec, after these months were read and before the locked ones were opened, to the same bets and
  money; the live rule's units will be printed beside it.
- **Then:** one version was chosen, written down and read once on the locked months. It passed (Test 130).

## Test 128: the harness model's approach on greyhounds (22 Dec 2026, gh open brief runs 50970597013 and 50981463168, `open_brief_harness.py`)

The founder, through the harness session: "try the same approach the Harness Model session used today on the greyhound
model, and see if it beats your current model". Of its list, the greyhound model already had form and time ratings,
learning by whole race, training on BSP, weekly refits, versions with and without TAB's price, and scratchings counted.
New here is `hx_ratings`: one rating a dog moved rival by rival, by form lines and by how the MARKET priced the runners
against each other in past races. Same races and scoring as Test 127.

On January to October 2024 the ratings alone gave the winners a log loss of 1.8579 from form lines and **1.7384** from
past markets.

| | winners' log loss | of TAB's distance to BSP closed | same bets and money: corrected BSP per unit | more units than the open model (SE) | realised |
|---|---|---|---|---|---|
| TAB's first price | 1.5599 | 0% | | | |
| no bookmaker's price: ours | 1.5633 | -7.3% | +6.7% | | |
| no bookmaker's price: **the harness way** | **1.5559** | **+1.7%** | +10.0% | | |
| with TAB's price: **the open model** | 1.5277 | 39.5% | +14.5% | | +271.1 |
| with TAB's price: the harness way | 1.5267 | 40.9% | +15.0% | +10.1 (12.2) | +201.1 |
| the open model with their two ratings added | **1.5258** | 40.5% | +14.6% | +3.1 (11.3) | +273.4 |
| half the open model, half `net_big` (Test 127's best) | 1.5255 | 42.7% | +17.5% | +65.0 (8.3) | +295.1 |
| **half the open model with the ratings, half `net_big`** | **1.5241** | **43.7%** | **+18.1%** | **+78.6 (12.2)** | +307.9 |

- **With no bookmaker's price it clearly beats ours**, and picks winners as well as TAB's own first price does.
- **With TAB's price it forecasts a little better than the open model and bets no better:** 0.0010 on the winners (SE
  0.0007), 10 units more (SE 12), fewer realised.
- **The ratings are the part worth having.** Added to the open model's inputs they take 0.0019 (SE 0.0007) off its log loss
  and nothing off its betting by itself; in the blend with `net_big` they take the distance closed from 42.7% to 43.7%.
- Adding them to `net_pre` did not help it (39.5% against 40.0%).

## Test 129: pricing BSP before the jump from three books, the last of the harness approach (22 Dec 2026, gh topaz run 50970888466, gh open brief run 50975525114, `open_brief_late_build.py`, `open_brief_late.py`)

TAB's, Sportsbet's and Ladbrokes' prices 120, 60, 30 and 10 minutes before the jump, their moves since TAB's open, and
everything the open model reads, fitted to BSP two ways (the harness learner and the open model's own) and averaged. Walked and
scored as in Test 127 on the same 15,051 races. A bet is struck a MINUTE after the prices the model saw, with later
scratchings counted. "New" bets are on dogs the open model did not already back at TAB's open.

| minutes before | TAB's log loss then | the model's | of TAB's distance to BSP closed | new bets at TAB (harness way) | corrected BSP units (SE) | new bets at the best of three books | corrected BSP units (SE) |
|---|---|---|---|---|---|---|---|
| 120 | 1.5320 | 1.5080 | 43.2% | 76 | +9.3 (6.5) | 148 | +14.6 (7.5) |
| 60 | 1.5301 | 1.5068 | 43.3% | 53 | +2.5 (2.0) | 108 | +5.5 (2.3) |
| 30 | 1.5292 | 1.5058 | 43.5% | 45 | +2.4 (1.2) | 94 | +4.4 (1.7) |
| 10 | 1.5279 | 1.5051 | 43.5% | 43 | +1.7 (0.9) | 104 | +14.5 (7.4) |

(The model's columns are the two fits averaged; the bets are the harness way's, the better of the two on new bets.)

- **It prices BSP far better than TAB does at every moment, and there is almost nothing to bet.** Two to four new bets a
  month at TAB, five to eight at the best of three books, for at most 15 units in nineteen months.
- **The two bigger totals are not dependable.** At 120 and 10 minutes most of the units are from February to August 2026
  with a standard error near seven, which is what one or two large bets do.
- **The open model bet at these moments loses** (-7% to -9% a unit at TAB): its edge is TAB's first price, not the race.
- Not adopted, and nothing to run on paper.

## Test 130: the blend on all four states, and the locked months (22 Dec 2026, gh topaz run 50981842517, gh open brief runs 51011255677, 51043343256 and 51043820085)

Founder, 22 Dec: "State by state?" Tests 127 and 128 were Victoria alone. The table is built again on Victoria, SA, WA and
Tasmania pooled, with Victoria's tracking data, in its own cache, and the same methods walked over it: 25,999 races in
the search months. The bar is Test 121's model, the open model fitted on all four states, and each state is read at that
model's own number of bets and total staked there.

| February 2025 to August 2026, all four states | winners' log loss better by (SE) | of TAB's distance to BSP closed | same bets and money: corrected BSP per unit | units | more than the four-state open model (SE) | realised |
|---|---|---|---|---|---|---|
| **the four-state open model** | | 40.3% | +15.2% | +645.0 | | +605.2 |
| the open model's way with the ratings (`gbm_rate`) | +0.0004 (0.0006) | 40.1% | +14.9% | +634.2 | -10.7 (16.8) | +585.0 |
| `net_big` | +0.0024 (0.0007) | 43.2% | +17.9% | +762.8 | +117.8 (22.2) | +697.2 |
| `net_huge` | +0.0039 (0.0007) | 44.6% | +16.5% | +702.6 | +57.7 (22.2) | +674.0 |
| **half `gbm_rate`, half `net_big`** | **+0.0035 (0.0005)** | **44.3%** | **+18.3%** | **+780.5** | **+135.5 (15.7)** | **+723.7** |
| half `gbm_rate`, half `net_huge` | +0.0044 (0.0005) | 45.2% | +18.0% | +765.5 | +120.6 (15.3) | +699.5 |
| the open model, `gbm_rate`, `net_big` and `net_huge` averaged | +0.0040 (0.0004) | 44.8% | +18.3% | +778.3 | +133.4 (12.7) | +727.8 |

| state | races | bets | four-state open model: per unit, units | the blend: per unit, units | more (SE) | realised, open model and blend |
|---|---|---|---|---|---|---|
| VIC | 15,051 | 2,266 | +16.0%, +357.5 | **+18.7%, +418.9** | +61.3 (12.5) | +228.9, +263.9 |
| SA | 6,433 | 1,161 | +14.9%, +227.7 | **+18.7%, +285.9** | +58.2 (8.5) | +267.7, +313.3 |
| WA | 3,095 | 325 | +10.7%, +38.4 | **+14.6%, +52.0** | +13.6 (3.3) | +78.5, +92.0 |
| TAS | 1,420 | 102 | +16.3%, +21.3 | **+18.8%, +24.6** | +3.3 (2.4) | +30.0, +43.8 |

- **Better in every state and in both halves** (+93.8 and +39.7 units more). Tasmania's gain is within luck on 102 bets.
- **A network alone gains more with four states than with one:** SA is where it adds most (+61.2 units by itself).
- **The version chosen** is the one chosen on Victoria that afternoon, half `gbm_rate` and half `net_big`: no blend beats
  it by more than chance, and it is the simplest. It was written into `open_brief_final.json` with its pass mark before the
  locked months were read (PR 385).

**The locked months, read once (1 September to 21 December 2026, 5,442 races): PASSED.** The refits at September and
November saw only earlier races. Betfair has not published December's BSP, so December is judged on the winners alone.

| | races | winners' log loss better by (SE) | of TAB's distance to BSP closed: open model, blend | bets | same bets and money: open model per unit, units | the blend: per unit, units | more (SE) | realised, open model and blend |
|---|---|---|---|---|---|---|---|---|
| **all locked months** | 5,442 | **+0.0041 (0.0009)** | 44.3%, **47.7%** | 677 | +20.4%, +166.5 | **+23.9%, +195.2** | **+28.7 (6.9)** | +154.5, +155.8 |
| September | 1,504 | +0.0039 (0.0017) | 43.9%, 47.8% | 237 | +16.5%, +46.3 | +21.5%, +60.2 | +14.0 (3.7) | +27.8, +36.4 |
| October | 1,491 | +0.0045 (0.0016) | 43.0%, 46.7% | 196 | +22.9%, +55.1 | +25.1%, +60.3 | +5.2 (4.8) | +69.2, +62.2 |
| November | 1,484 | +0.0040 (0.0017) | 45.8%, 48.6% | 244 | +22.1%, +65.1 | +25.3%, +74.6 | +9.5 (3.5) | +57.4, +56.7 |
| December | 963 | +0.0039 (0.0022) | no BSP yet | | | | | |
| VIC | 3,272 | +0.0042 (0.0012) | 42.8%, 45.7% | 368 | +21.9%, +85.3 | +24.1%, +93.7 | +8.4 (4.0) | +100.7, +121.3 |
| SA | 1,178 | +0.0028 (0.0019) | 49.3%, 53.5% | 253 | +20.0%, +71.7 | +25.5%, +91.1 | +19.4 (4.4) | +41.9, +39.3 |
| WA | 685 | +0.0053 (0.0023) | 40.2%, 44.0% | 45 | +12.6%, +7.1 | +14.8%, +8.4 | +1.2 (0.9) | +1.0, +8.0 |
| TAS | 307 | +0.0053 (0.0031) | 41.0%, 45.8% | 11 | +19.4%, +2.4 | +21.0%, +2.6 | +0.2 (0.7) | +10.9, +7.4 |

- **It holds on races it never saw:** a better forecast in every month and every state, 4.5 standard errors on the winners
  and 4.1 on the units. The gain in log loss is no smaller than on the search months (0.0041 against 0.0035), so choosing
  among several versions did not flatter it.
- **By results alone the two are level** (+155.8 units against +154.5), over 677 bets.
- **Not at the live rule.** At a 2-point margin the blend makes 28.7 units FEWER (450 bets against 677): it is less sure,
  so it must take a smaller edge, about 0.9 of a point here, to make the same number of bets.
- **What it earns:** a place on paper beside the open model in all four states, with its margin set at 0.9 of a point. Not
  live. The locked months are spent: any later change has to be judged on races from 22 December 2026 on.

## Test 131: the blend with only what a live morning knows, and on paper in four states (23 Dec 2026, gh open brief runs 51056310054 and 51095594446, gh topaz blend runs 51072560266, 51092247904, 51092252936 and 51092256649, `topaz_blend.py`)

Building the blend's live card turned up a gap in Test 130. It reads each dog's earlier runs at BSP, and Betfair publishes
a month's BSP early the next month, so a live morning does not have it for the latest runs. Both halves were walked again
two ways on the same 25,999 search-month races: `_pub`, BSP only once it would have been published (the 8th of the next
month) and the starting price until then; and `_sp`, the starting price for every earlier run.

| February 2025 to August 2026, all four states | winners' log loss better by (SE) | of TAB's distance to BSP closed | same bets and money: corrected BSP per unit | units | more than the four-state open model (SE) | realised |
|---|---|---|---|---|---|---|
| the four-state open model | | 40.3% | +15.2% | +645.0 | | +605.2 |
| the blend as Test 130 read it | +0.0035 (0.0005) | 44.3% | +18.3% | +780.5 | +135.5 (15.7) | +723.7 |
| the blend, BSP once published | +0.0037 (0.0005) | 44.4% | +18.5% | +788.2 | +143.3 (16.1) | +724.8 |
| **the blend, starting prices only** | **+0.0051 (0.0005)** | **46.3%** | **+19.2%** | **+818.0** | **+173.1 (15.6)** | **+747.3** |
| its first half alone (`gbm_rate_sp`) | +0.0036 (0.0006) | 44.2% | +16.2% | +690.6 | +45.6 (13.2) | +587.9 |
| its network alone (`net_big_sp`) | +0.0024 (0.0007) | 43.3% | +18.1% | +769.1 | +124.1 (22.2) | +703.5 |

| state | bets | four-state open model: per unit, units | the blend, starting prices only: per unit, units | more (SE) | realised, open model and blend |
|---|---|---|---|---|---|
| VIC | 2,266 | +16.0%, +357.5 | **+20.0%, +447.2** | +89.7 (11.7) | +228.9, +248.0 |
| SA | 1,161 | +14.9%, +227.7 | **+19.5%, +298.3** | +70.6 (8.4) | +267.7, +352.3 |
| WA | 325 | +10.7%, +38.4 | **+15.6%, +55.9** | +17.5 (3.5) | +78.5, +86.9 |
| TAS | 102 | +16.3%, +21.3 | **+18.7%, +24.5** | +3.2 (2.7) | +30.0, +51.4 |

- **The gap cost nothing.** Read as it would have been known, the blend is as good as Test 130 said, and with starting
  prices throughout it is better, in every state and both halves of the search months (+108.1 and +64.2 units more).
- **The gain is in the first half.** The market rating read at one kind of price for every run beats a mix of two; the
  network does not mind which it reads.
- **Not judged on locked months.** They were spent on Test 130's version, and this one was chosen from three on the search
  months. The paper record from 23 December is its test.

**On paper in all four states from 23 December.** One model fitted each Sunday on the four states, its own card at 1:23am
and its own watch at TAB's open, at a margin of 0.9 of a point, fair price under $15, a quarter of Kelly capped at 5%. It
keeps its own ledger and touches nothing live. Before it started, three past days were carded as the night before would
have carded them and priced at TAB's first price by the saved model, against the backtest's own table:

| day | races compared | the blend apart, on average and at most | bets by the table, by the card, the same |
|---|---|---|---|
| 26 November | 62 | 0.10 and 0.91 of a point | 27, 28, 27 |
| 12 December | 21 | 0.07 and 0.62 | 1, 1, 1 |
| 17 December | 48 | 0.09 and 0.82 | 11, 13, 11 |

Of 262 inputs, 259 were the same on every runner; the last three come from the early-leader model, which was fitted again
for each card. A fit samples its inputs by their place in the table, so the same inputs in another order give a slightly
different model (checked: two swapped are enough), and the comment words are placed by how often they appear. The train
now saves its own and the card reads it. Every dog's last twelve runs were the same. The first live card (23 December) showed one more gap: the night before, GRV's runs carry no prize
money, so the race's prize was blank. The blend's card now takes the first prize from the race record. Checked again on 17 December with the runs' prize money taken out: it was the backtest's on
every runner. The current models'
cards have the same blank and are not changed here.

## Test 132: the race's first prize, blank on every live card, filled in (23 Dec 2026, gh topaz run 51152502031, `topaz_prize.py`)

GRV's runs carry prize money only once it is won, so on a card priced before the race `race_prize_log` is blank, though
the model was trained with it on every race. The race record holds it from the start (`prizeMoney1`); the new blend's
card already fills it, Victoria's live card does not. One set of models (the lead model, ours, the open model) priced
every race twice, prize filled and prize blank, Feb 2025 to Aug 2026. "The open model" here is the live one, prize blank.

| period | model | races | of TAB's distance to BSP closed | bets | corrected BSP per unit | corrected BSP units | units more (SE) | realised units |
|---|---|---|---|---|---|---|---|---|
| all 19 months | prize blank (live) | 15,051 | +39.2% | 2,037 | +14.6% | +285.1 | | +177.4 |
| all 19 months | prize filled | 15,051 | +39.4% | 2,265 | +13.8% | +308.6 | +23.4 (4.2) | +200.7 |
| Feb 2025 to Jan 2026 | prize filled | 9,075 | +38.5% (38.3%) | 1,430 (1,287) | +13.6% | +195.0 (183.0) | +12.0 (3.1) | +155.7 (126.7) |
| Feb to Aug 2026 | prize filled | 5,976 | +40.6% (40.4%) | 835 (750) | +14.2% | +113.6 (102.1) | +11.5 (2.8) | +45.0 (50.7) |

In brackets, the prize blank. At the same number of bets and the same money the two are level: -0.8 units (SE 3.5).

- **It is worth about 1.2 units a month, from more bets.** Filled, the model finds 12 more bets a month at the same
  2-point margin, at about +8% a unit (23.4 units on about 283 more staked); it does not pick better among the ones it already makes.
- **A blank moves the open model's chance by 0.20 of a point on average,** 1.27 at the 99th percentile: through the lead
  model (0.14) and ours (0.39).
- **The live card is unchanged.** Filling it changes live bets, so it waits for the founder's word. The band sheet, the
  one that is live, reads the same model of ours but is scored in Test 133.

## Test 133: the prize filled in, scored on the band sheet itself (23 Dec 2026, gh topaz run 51195073367, `topaz_prize_sheet.py`)

The band sheet is what goes to BetMatic, and it reads the prize twice more than the open model: in the prices it predicts
for the rest of the field, and in the open model at each price on the ladder. Same fits as Test 132, every race priced
filled and blank, the sheet judged as round 82 judged it (2 points, a quarter of Kelly, prices after TAB's deduction),
Feb 2025 to Aug 2026. Only the ladder band TAB's first price falls in is priced, since no other order can fire
(`tests/test_prize_sheet.py` checks it gives the whole ladder's bets).

| period | band sheet, prize | bets | units staked | corrected BSP per unit | corrected BSP units | units more (SE) | realised units |
|---|---|---|---|---|---|---|---|
| all 19 months | blank (live) | 2,504 | 2,502 | +11.1% | +277.0 | | +222.5 |
| all 19 months | filled | 2,729 | 2,794 | +10.6% | +296.7 | +19.7 (4.2) | +234.7 |
| Feb 2025 to Jan 2026 | filled (blank) | 1,692 (1,535) | 1,733 (1,545) | +11.1% (+11.8%) | +193.1 (+182.6) | +10.5 (3.3) | +126.5 (+122.9) |
| Feb to Aug 2026 | filled (blank) | 1,037 (969) | 1,061 (957) | +9.8% (+9.9%) | +103.6 (+94.4) | +9.2 (2.6) | +108.1 (+99.6) |

- **About 1.0 unit a month more, for about 15 more units staked a month:** the extra money earns about +6.7% a unit.
- **Three quarters of it is bigger stakes on the bets the sheet already makes** (2,428 bets: 2,618 units staked against
  2,468, at the same +11.1%). The 301 new bets earn only +3.0% a unit on 176 staked; 76 bets it drops earned nothing.
- **It does not pick better.** The live card with the prize blank slightly understates our edge; filled, the stake is
  what the model was trained to ask for.
- **The live card is unchanged** and waits for the founder's word.

## Test 134: a sheet made before GRV's tips are out (23 Dec 2026, gh topaz runs 51236582756 and 51236617237, `topaz_prize_sheet.py` with `BLANK=preview`)

GRV can draw, price and rate a meeting days before its tips and comments appear (Saturday 26 Dec's The Meadows, on the
Wednesday), and the live models read the tips and the comments. Would a sheet sent without them still pay? Two answers,
on the band sheet, Feb 2025 to Aug 2026: today's model with the tips and comments left blank, and a model that never had
them. Fits, races and staking as in Test 133, prize filled; its own fit, so "as now" is a little off Test 133's row.

| band sheet, all 19 months | bets | units staked | corrected BSP per unit | corrected BSP units | realised units |
|---|---|---|---|---|---|
| as now, tips and comments in | 2,644 | 2,748 | +11.0% | +301.9 | +246.8 |
| a model that never had them | 2,641 | 2,852 | +8.3% | +237.3 | +171.8 |
| today's model, both left blank | 2,134 | 1,778 | +9.5% | +168.5 | +122.4 |

- **Waiting for them is worth 133.4 units over 19 months (SE 15.1), about 7 a month,** against sending today's model
  blind, and it held in both halves (+88.0 and +45.4). The open model says the same: +316.8 against +206.5.
- **Blind, today's model bets less and swaps in worse bets:** it drops 1,193 bets that earned +5.0% a unit and adds 683
  that lost 7.5%.
- **A sheet without them still pays,** so if TAB is about to open a meeting GRV has not tipped, blind beats nothing. A
  model fitted without them would do that job better (+237.3 against +168.5); it would need its own weekly fit.
- **Nothing live changes:** a day is priced only once its tips and comments are out, unless the founder says otherwise.

## Test 135: the band sheet in fewer orders, with BetMatic's queue built in (25 Dec 2026, gh topaz runs 51660094186, 51683607144 and 51684033260, `topaz_round98.py`, `sheet_orders.py`, `betmatic/gh_timing.py`)

The founder passed on what the thoroughbred side learned: BetMatic hands a race's orders to the bot one at a time, about
8 are with it in 6 seconds, 15 to 20 take 10 to 11, and all codes share the one session. The dogs' sheet is one order a
band, a median of 28 a race and 37 or more in one race in ten. Would fewer orders do better?

Each dog's band stakes were told in up to one, two, three or four nested orders ("this much from $a to $b, this much more
from $c to $d inside it"), weighted by the chance TAB's first price lands there, a race's most valuable first. Every order
then waited its turn: the kth is looked at some seconds after TAB opened the race, bets if the price is in its range,
keeps trying for 60 seconds while the price is over its ceiling, and stops once it is under its minimum. Prices are
Betwatch's by the second. Feb 2025 to Aug 2026, Test 133's walk, prize filled; Sep to Dec 2026 not read.

| corrected BSP units, 19 months | orders a race | at TAB's first price | first order at 8 s, 0.4 s more each | 9 s, 0.85 s | 12 s, 1.6 s | dogs with more on than asked |
|---|---|---|---|---|---|---|
| today, a band an order | 28 | +296.5 | +298.3 | +282.4 | +282.9 | 41 to 43 |
| the same orders, likeliest first | 28 | +296.5 | +301.1 | +291.5 | +278.8 | 39 to 41 |
| up to four a dog, 8 a race, $5 steps | 8 | +291.8 | +278.8 | +274.7 | +267.4 | 3 to 8 |
| up to three a dog, 8 a race, $5 steps | 6 | +290.0 | +277.3 | +273.2 | +266.9 | 2 to 4 |
| up to two a dog, 6 a race, $5 steps | 5 | +287.7 | +275.1 | +270.5 | +266.7 | 0 |
| our three shortest dogs, up to two each | 4 | +279.4 | +267.2 | +262.8 | +259.3 | 0 |
| one order a dog | 3 | +255.0 | +244.8 | +241.6 | +236.1 | 0 |

- **Fewer orders do not earn more here.** Eight a race cost 19.4, 7.7 and 15.5 units against today's sheet at the three
  speeds (SE 7.7, 5.7 and 6.0): 3% to 7% of the profit, 0.4 to 1.0 units a month. Actual results are level: +232.1,
  +233.9 and +225.2 realised units against +232.2, +209.6 and +209.4. The dogs' prices hold long enough after TAB's open
  (Test 99) that the wait costs a 28-order sheet little.
- **Why the small sheet gives some up:** in the first seconds a price can fall under its lowest minimum, where today's
  lower bands still catch it.
- **Bands can put too much on a dog.** 41 to 43 of about 2,590 dogs (1.6%) got at least a tenth more than the sheet asks
  at TAB's first price: a band fires, the price drops, and the next band down, still trying, fires too. Nested orders cut
  that to 3 to 8 at four a dog and none at two. This was known only in theory; no such double is on BetMatic's record.
- **Do not copy the horses' "top three runners" rule:** it costs 20 to 31 units here. Sorting today's orders by
  chance adds +2.8, +9.1 and -4.1, and +12.2 (SE 6.0) at the first run's speed (8 s, 1.1 s more each): nothing reliable.
- **The speeds are assumed, not measured for the dogs.** On 19 and 20 Dec the bot had a race's first order a median 7
  seconds after BetMatic fired it and the last after 14 to 18, but it skipped the orders sampled (balance under the
  minimum stake, or no session), so that is orders arriving, not being worked. On 18 Dec the orders were sent again into
  open markets: TAB took one and refused 153 for a price under our minimum. The speeds here bracket those arrivals and the
  horses' measured ones. A slower bot would favour the small sheet.
- **What the backtest cannot see:** the dogs' orders sit in the same queue as the founder's horses.
- **Nothing live changes.** The dogs are on paper; the sheet's shape is the founder's call.

## The band sheet, live: BetMatic orders for TAB's open, set the night before (20 Nov 2026, `topaz_sheet.py`, `gh-betmatic-sheet.yml`)

Founder, on 20 Nov: "We need to create like a betmatic sheet to bet before open". This puts Test 101's sheet on the
live models. It is paper only until the founder says otherwise.

- **The TAB-open model.** It predicts TAB's opening chance from the open model's inputs, minus the three built from
  TAB's price, using round 80's settings and 600 rounds. TAB's usual book for each field size (the median over six
  months) is kept beside it. It is fitted in the weekly train, after the open model, and was fitted once on 20 Nov.
- **Each night** after the card is priced, every dog's open-model chance is priced at the 28 ladder prices from $1.15
  to $41, with the rest of the field held at its predicted prices (Test 101's best sheet).
- **A band gets an order** when the 2-point margin holds at both its ends and our fair price is under $15. Each band
  is staked at the smaller quarter-Kelly share of the bank of its two ends, capped at 5%. The bands tile the prices to
  the cent, so TAB's first price fires exactly one order.
- **Where the sheet goes:**
  - kept as `sheet_DAY.csv.gz` and as BetMatic's order file `sheet_DAY-betmatic.csv` (Actions cache only);
  - sealed on the card, which shows it as "BetMatic sheet for TAB's open";
  - scored each morning by the morning program at TAB's first price, as the "Band sheet" paper model.
- **The send** (`gh-betmatic-sheet.yml`). It runs in the betmatic environment, so it needs the founder's approval,
  and it does a dry run by default. Each band goes as one Market Open, Fixed Win bet on TAB, with its minimum and
  maximum price. The stake is the order's percent of the bank times the unit (the dollars for 1%). The sender checks
  every dog's name at its number in BetMatic's own field. The log prints counts only (`--quiet`), and the ledger stays
  in the Actions cache.
- **The sender's changes** (`betmatic/betmatic_send.py`):
  - `--code Greyhounds`;
  - labels start "gh-", so they never clash with a gallops label at Bendigo, Traralgon or Sale on the same day;
  - a venue is matched to BetMatic's own name without a leading "The".
- **A market TAB opened before the sheet existed cannot fire an order** (21 Nov 2026). TAB priced all twelve Sandown
  races on Wednesday 18 Nov at 2:38pm, three days before the meeting and two days before the sheet, so the first morning
  scored three band-sheet orders as placed at Wednesday's prices. No order made on Friday night could have taken them.
  Each sheet now records when it was made (`made_at`), and the morning places a band-sheet order only when TAB's first
  price came after it (`topaz_morning.opened_early`). A sheet without the time is taken as made at 11pm the night
  before. The unsettled rows already kept are re-marked by the same rule. The open model and the corrected blend
  never placed those races, because TAB had cut the prices by the morning. Their misses are now counted apart:
  "TAB had cut the price" or "TAB opened the market before the card was made". The delay figure also leaves out a race
  TAB opened more than ten minutes before the first poll; Sandown's had read 230,814 seconds.
- **The sheet goes as soon as the fields are out** (founder, 22 Dec 2026: "do it earliest that you can comfortably say all
  fields are out"). Fields are drawn about two days ahead, so it goes about 1pm the day before, and Saturday's city
  meeting on Wednesday about 1pm, before TAB's 2:38pm. `topaz_fields_ready.py` (gh topaz fields, every three hours)
  counts the drawn races so the time can be moved. Since 20 Nov, 21 of the band sheet's 212 bets had been lost to
  markets opened before the sheet existed.
- **Each race goes once, held in code** (`betmatic/sheet_once.py`). Every send writes the races it sent; a later send of
  the same day leaves them out and stops when nothing is left. The night's re-price keeps a sent race's orders as they
  went (`topaz_sheet.keep_sent`), so the paper record is what BetMatic holds.
- **Still to prove live:** whether BetMatic places within seconds of TAB's open at TAB's first price. BetMatic fired
  Geelong R1's eight market-open orders at TAB's open on 27 Oct, but the bot skipped them because the TAB account held
  under $1.

**The small sheet, on paper beside it (25 Dec 2026, founder: "Yep build it and run it on paper").** The band sheet's own
stakes in at most 8 orders a race and 4 a dog (Test 135), as nested orders in $5 steps at $50 a unit.
- Every pricing of a Victorian day keeps it as `sheet_small_DAY.csv.gz`, with BetMatic's order file
  `sheet_small_DAY-betmatic.csv` (Actions cache only). It is worked out from the band sheet's rows
  (`topaz_sheet.small_sheet`, `sheet_orders.small`), so the two always hold the same dogs' stakes. If it fails, the band
  sheet stands.
- The morning watch scores it as the "Small sheet" paper model at TAB's first price, one bet a dog: every nested order
  the price is inside fires, and the bet is their sum. That is the band sheet's own footing, so the two compare directly.
  It does not show what BetMatic's queue does to either.
- It is left off the tracker page, whose bottom row adds the models up: these are the band sheet's bets again.
- **Checked the same morning.** The live code scored in Test 135's queue (gh topaz run 51691017197): +281.3, +277.3 and
  +270.6 corrected BSP units at the three speeds, against today's +298.3, +282.4 and +282.9. Saturday 26 Dec's card as a
  trial (gh topaz nightly run 51691020232): 169 orders for the band sheet's 664, on the same 59 dogs, at most 8 a race.
- `gh-betmatic-sheet.yml` can send it (`sheet=small`); the default stays `bands`, and neither goes until the founder says
  it is live. The two share the day's record of sent races, so a race sent on one is never sent on the other.

**All four states, at 3am (26 Dec 2026, founder: "I want you to do all states starting tomorrow morning at 3am if that
covers the prices").** The small sheet, live from Sunday 27 December, $15 a unit.
- **Does 3am cover the prices?** (`opens_early.py`, gh betwatch run 51853250836.) From 1 Aug to 24 Dec 2026 TAB had
  priced 229 of 9,415 races before 3am on race day (2.4%): 144 of 5,779 in Victoria, 46 of 1,746 in SA, 30 of 1,280 in
  WA, 9 of 610 in Tasmania. The rest opened from about 6am, the middle race at about 7:35am. What 3am misses is mostly city
  meetings TAB opens two or three days ahead: Sandown Park on a Saturday (23 of 33 races), Angle Park on a Thursday (33
  of 237), Sandown on a Thursday (25 of 202), Cannington on a Saturday (23 of 213). It is growing: 19 races in August,
  61 in November, 77 to 24 December.
- **Each state's own sheet.** SA, WA and Tasmania have had the open model and the TAB-open model since 21 December (Test
  113); their price runs now keep both sheets, as Victoria's does, and their morning watches score them on paper.
- **One send.** `gh-betmatic-sheet.yml` takes `states` ("VIC SA WA TAS") and joins their sheets (`sheet_once.py join`). A
  state that did not race has none and is named. `at` (HH:MM Melbourne) makes the run wait for that time first, up to five
  hours, in a job of its own, so a check or a cancel can run meanwhile. A live send also waits for any other BetMatic job
  to end, up to 90 minutes, then gives up and sends nothing. The day's record of sent races is shared by every state.
- **A race TAB has already priced is never sent** (`betmatic/open_now.py`). Its orders would fire at once at whatever the price
  is by then. TAB had opened four of Sunday's Sale races on the Thursday. The send asks Betwatch, matching races by their
  dogs, and sends nothing at all if Betwatch does not answer.
- `gh-sheet-now.yml` reads all four states' sheets against TAB's first prices.
- `scripts/gh_live_morning.py` says each bet as TAB takes it, and what the sheet should have fired that TAB has not taken, for any
  day and state, then draws the day's picture. Read only. Replayed on 26 December's records it gives the same four bets, $67.
- **Checked before it went live**: SA's sheet for Sunday 27 December as a dry run (run 51854190172), 113 orders in 22 races
  at Gawler and Mount Gambier, every race and dog matched on BetMatic. WA and Tasmania did not race.
  Victoria and SA together (run 51855989528): 288 orders built, the four priced Sale races left out, 258 orders in 42 races
  to go, all matched.
- **Later meetings go in too** (founder, asked whether to add every later meeting that is ready to the 3am send: "Yes as long as the
  timing worked, send all to betmatic"). `later` (0 to 4 days) on the two price workflows prices the days after in one job, and on
  the send takes their races that are ready: `ready_DAY.csv`, kept with the sheets. Victoria's are ready once GRV's tips and
  race comment are out (Test 134). GRV tips no other state, and its card there is close to a race-day one two to four days out (dogs with a rating:
  Tasmania 94% to 98% ahead and 98% to 100% on the day, SA 36% to 58% and 45% to 85%, WA 13% to 17% and 16% to 31%), so a drawn and priced race is ready. A day with no racing or no card is
  passed over, and one day's trouble does not stop the next. Betwatch lists a day only once a race on it is priced, so an empty later
  day counts as unpriced while today's races are still listed. A race sent early keeps its orders whatever later pricing says, and the live
  watch knows the night it went (`gh_live_morning.went`); `gh_live_morning.py later` looks for bets on the days after.
  Dry runs (gh betmatic sheet runs 51860129086, 51862658089 and 51863488812): Sunday 27 December 258 orders in 42 races, Monday 263 in 40,
  Tuesday 197 in 35 (Tasmania not priced yet), all matched.
- **Perth's last races jump after midnight in Melbourne**, so BetMatic lists them under the next day: Mandurah R10 to R12 of
  Tuesday 29 December, 16 orders, were skipped in the first of Tuesday's dry runs. A dog race before 6am now belongs to the night
  before (`betmatic_send.race_day`; the other codes are untouched), and the dog's name at its number is still checked.
- **Do waiting orders slow the bot?** (founder: "Yeah as long as this doesn't slow orders".) Nothing measured says so. An order sits
  at BetMatic and first shows in the bot's log once BetMatic hands its race over, so there are two times to look at.
  **Reaching the bot:** on 20 December a race's first order took 6.8 seconds with 630 waiting and 6.8 with 17, a median 6.7 in
  both halves of the day; on 26 December 2 to 5 seconds, a mean of 3.6 with more than 100 waiting and 3.3 with fewer than 60.
  **Working a race's orders:** only 26 December can say. From handover to the last line for the race was a median 43 seconds in
  the 12 races with the most waiting (91 to 170) and 42 in the 12 with the fewest (5 to 83). On 20 December the bot skipped all
  630 orders (balance under the minimum stake), so that day shows orders arriving, not bets going on. Betting with more than
  170 waiting is not yet measured; the first four-day send, for 27 to 30 December, is 989 orders.
  What can hold a race up is another opening in the same few seconds: once in 24 races on 26 December, for 4 seconds. By Betwatch's
  times, which bunch races together, all four states make that about a quarter likelier than Victoria alone (37.7% of races against
  30.6%, gh betwatch early run, `opens_early.clashes`). A few seconds cost little: Test 135's slower bot, 8 to 12
  seconds to the first order and up to 1.6 for each after it, still kept 92% to 96% of the small sheet's profit.
- **The four Sale races cost no bet.** We had orders on 13 dogs in them and TAB opened every one shorter than our price. GRV
  had the fields out that Thursday morning, before TAB opened at 3:33pm; the card is normally built the night before a meeting.

**Reserves and scratchings (23 Dec 2026, gh topaz runs 51178490440, 51180104935 and 51181688647,
`topaz_reserves_probe.py`).** TAB opened eight races that morning that our cards could not price: seven of Victoria's 52
and one of SA's 12. In six of the Victorian ones TAB still had a dog GRV had scratched the evening before; in three of
those six a reserve had since been given the box and our card, made at 10:56pm, had seven dogs for a race of eight, so
the sheet's chances were a little high. The seventh was not traced. From Jan 2025 to Nov 2026, 4,131 Victorian races had a scratching and a reserve
listed, and a reserve ran in 3,127 (76%), in the scratched dog's own box every time only one dog was out (2,340 of 2,340).
With two reserves waiting it is close to a coin toss which: the first in order 56% of 1,609, whatever the box, the race
number or the month. From 23 Dec:
- the card puts the first waiting reserve in a scratched dog's empty box (`topaz_price_upcoming.reserves_in`);
- a dog GRV had scratched when the card was made is taken out of TAB's field at the open with its deduction, as TAB's
  reserves are (`topaz_iso.known_out`), so the race is priced.

Checked the same morning (gh topaz nightly run 51181823339, gh topaz morning run 51186162050, a throwaway ledger): with
23 Dec's card made again, 51 of the 52 races priced at TAB's first price against 45. The open model and the corrected
blend had no bet in the races they had missed; the band sheet had one bet fewer, a dog at The Meadows priced as if the
reserve were not running.

The 52nd race was Ballarat 2: one of its reserves runs in Ballarat 1, so matched by name it looked like a race holding
two cards. From 24 December a reserve whose card race is not its field's (`topaz_iso.elsewhere`) is read as a reserve,
and a runner that is also a reserve elsewhere keeps its band-sheet order when the sheet is scored.

On 26 December one race in 24, The Meadows R12, was still missed on paper by the open model, the corrected blend and the
new blend: a dog GRV had scratched from it was on our card as R10's reserve with a run, so TAB's R12 field looked like two
races in one. Such a dog now counts as scratched in the race it left (`topaz_iso.at_open`, days from 26 December). The band
and small sheets, and the live orders, price a race dog by dog and were not touched.

SA's card is not helped: Topaz had not marked SA's scratched dogs by the next morning. Orders on a reserve are still
skipped by the sender, whose number check expects the box.

## The live tracker: what the card would have taken at TAB's open (from 14 Nov 2026, `topaz_track.py`, gh topaz track)

Founder, 14 Nov 2026: "There's a key that pulls the live races on GitHub, can you track what we would of taken the model
live". Every backtest above reads history; this reads the cards as they were sent.

- **Each night** gh topaz nightly prices tomorrow's card as before, and also keeps it in this repository's Actions cache
  (`topaz-cards-`): race, dog, our chance and GRV's pre-race price for every runner (`topaz_price_upcoming.save_card`).
- **Each afternoon** (2:41pm Melbourne, gh topaz track, once Topaz has yesterday's results) the job brings the results (Topaz) and every bookmaker's price
  history (Betwatch, `BETWATCH_API_KEY`) up to yesterday, and settles every kept card three ways, all at TAB's first
  price:
  1. the card as sent: the bets the card listed, at the card's units;
  2. the same bets, only where TAB's first price was still at least 1.3x the card's blended price;
  3. the rule at TAB's open (Tests 51 and 54): ours over the field at TAB's first price, blended with TAB's book there,
     held at 0.54 ours / 0.67 TAB; a bet at 1.3x, $2 to $15, Kelly units. A race counts only when every dog in TAB's
     field at its open is on the card.
  4. and 5. **the corrected blend at TAB's open, paper only, from 18 Nov 2026** (founder, 17 Nov: "Yep build it, track
     both 1.1x and 1.2x"; Tests 80 and 81; `topaz_iso.py`).
     - **What it is.** Ours with Isolynx, over every dog in TAB's field at its first price, blended with TAB's book at
       0.54 / 0.67, then corrected for its own mistakes.
     - **The bet.** One unit flat when TAB's first price is at least 1.1x (4) or 1.2x (5) the corrected price, $2 to
       $15.
     - **Only what is known at the open.** No dog is known to be scratched later, so a dog scratched after the bet is a
       refund. The backtests put those dogs at TAB's chance instead (Test 51).
- **How the corrected blend is kept and trained.**
  - **Two field faults fixed on 22 Dec 2026.** Topaz listed every Angle Park race twice, so none matched TAB's field and
    the morning said "no bets" for a card it had never priced (`topaz_price_upcoming.once_each`; the morning now says
    NOT PRICED). And a race where TAB lists a reserve our card does not was skipped whole: 55 of 184 races over five
    Victorian mornings. The reserve now stays in TAB's book and its deduction comes off the price
    (`topaz_iso.reserves_out`, from 22 Dec only; the record before it is left as it was).
  - **Each night** the Isolynx pull is topped up (the dogs with a tracked run in the last four days), and tomorrow's
    runners are priced by ours with Isolynx and kept beside the card (`card_iso_DAY`, with every input the correction
    needs).
  - **Each Sunday** the weekly train also fits ours with Isolynx on every resulted race, the way the card's model is
    fitted, and the correction on every race at TAB's first price that has an out-of-sample chance. Those come from
    ours with Isolynx walked forward every six months from November 2022, as in round 50 (walked once by the first
    train, kept with the model), and the kept card_iso files after it. The number of rounds is chosen on the last
    three months, as in Test 59.
  - **Why it is walked again.** GitHub lets a run read only the caches of its own branch and the default branch. The
    research's Isolynx pull and walks were made on the research branch, so the nightly run on main cannot read them.
    The Isolynx pull was redone on main on 17 Nov (gh topaz run 44000072279).
  - **Isolated from the card.** Both run as separate steps, so nothing in them can change the card, its model or its
    page.
- **Settling** is the backtests' rule: TAB's first price less TAB's deduction for the dogs scratched after it
  (`topaz_round33.field_rows`). A bet on a dog scratched after the bet is a refund; a card bet on a dog scratched before
  TAB opened is void. A race with a winner settles every dog in it (a dog that fell lost). The best first price of
  three and Betfair's BSP (once Betfair publishes the month) ride along: BSP under the price paid means the bet beat
  the closing market.
- **What is public.** The run's summary carries counts and units only: bets, voids, refunds, winners against the winners
  the prices taken expected, units staked and won, by day. The bets themselves (dogs, prices) are sealed, as the card
  is: GRV's values are personal use and Betwatch's are for our own models. Nothing is bet.
- **The nights before the cards were kept** (6 to 14 Nov) are settled the same way from the sealed cards: the job seals
  that span's market facts (`facts_from`), and `topaz_track.py --local` settles them on a private copy.

### The first nine nights, 6 to 14 Nov (gh topaz track runs 43494513933, 43591246290 and 43701269228, settled from the sealed cards)

The cards before 15 Nov were never kept in the cache, so the runs sealed those days' market facts (`facts_from`:
353 races, 2,798 runners in TAB's field at its open) and the cards were settled against them on a private copy
(`topaz_track.py --local`). The 5 Nov card is left out: it predates the rule. Every card race was found in TAB's market
and the join was checked: venue the same on every race, race number the same on 97% of runners (the rest are the
"Extra" meetings, numbered apart). The 13 and 14 Nov cards were settled the next night each (runs 43591246290 and
43701269228, their facts sealed the same way). From 15 Nov each card is kept and settled by the job itself. Betfair had not yet published November, so there is no BSP yet.

| way of betting | bets | refunded | unsettled | settled | winners | expected at the price taken | A/E | units staked | units won | Kelly ROI | flat ROI | units won at the best first of three |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. the card as sent, at TAB's first price | 56 | 1 | 0 | 55 | 21 | 21.77 | 0.96 | 130.82 | -29.40 | -22.5% | -14.8% | -27.69 |
| 2. the card's bets still 1.3x at TAB's first price | 2 | 0 | 0 | 2 | 0 | 0.30 | 0.00 | 8.00 | -8.00 | -100.0% | -100.0% | -8.00 |
| 3. the rule at TAB's open, blend held 0.54 / 0.67 | 0 | | | | | | | | | | | |

| day | card bets | settled | winners | units won at TAB's first price |
|---|---|---|---|---|
| 6 Nov | 10 | 9 | 7 | +7.82 |
| 7 Nov | 2 | 2 | 1 | +1.14 |
| 8 Nov | 2 | 2 | 1 | -0.56 |
| 9 Nov | 11 | 11 | 5 | -4.22 |
| 10 Nov | 9 | 9 | 2 | -12.94 |
| 11 Nov | 9 | 9 | 2 | -9.19 |
| 12 Nov | 7 | 7 | 3 | -2.05 |
| 13 Nov | 5 | 5 | 0 | -8.71 |
| 14 Nov | 1 | 1 | 0 | -0.70 |

What it shows:

- **TAB opened every one of the card's bets shorter than GRV's evening price** (55 of the first 55, and the 14 Nov one):
  median $2.50 against GRV's $6.50, TAB at 45% of GRV's price. Only 7 of the 55 opened at or above even the card's own
  blended price. The 4 Nov compare
  (above) found GRV's evening `startPrice` is not the SP but a separate early price that moves a median 72% by the
  jump; the card picks the dogs that price says are long, and TAB's market does not agree. Over every runner on these
  cards, log GRV's evening price correlates 0.71 with log TAB's first price; ours, 0.89.
- **At TAB's first price the bets are about fair before the margin, and the stakes are not**: 21 winners against 21.77
  expected (A/E 0.96), -14.8% flat, -22.5% at the card's Kelly units, which were sized against GRV's longer price.
- **Ours held its own against TAB's opening book** on the 291 races of 6 to 12 Nov where all three priced every runner
  and the result is in: log loss 1.585 ours (over the card's field), 1.592 TAB's first book, 1.717 GRV's evening price. Eight nights
  is a small sample; it is the first out-of-sample read of the live model against TAB's open.
- **The rule at TAB's open made no bet** in the 233 races where every dog in TAB's field at its open was on the card.
  Test 54's held blend made 99 bets in 22 months since February 2025, about one a week, so none in nine nights is
  what the backtest expects; it will take months to say anything.

### The kept cards, from 15 Nov (settled by gh topaz track itself)

From 15 Nov each card is kept in the Actions cache and the job settles it the afternoon after. Betfair has not yet
published November, so there is no BSP yet.

| day | run | card races | found in TAB's market | every dog on the card | card bets | settled | winners | expected at the price taken | units staked | units won | still 1.3x at TAB's first price | rule at TAB's open: bets | corrected blend 1.1x: bets, winners, units won (flat) | corrected blend 1.2x: bets, winners, units won (flat) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 Nov | 43860008304 | 24 | 24 | 22 | 4 | 4 | 2 | 1.26 | 5.34 | +5.77 | 0 | 0 | not kept yet | not kept yet |
| 16 Nov | 44075152202 | 50 | 50 | 36 | 10 | 10 | 4 | 4.17 | 22.26 | -5.00 | 0 | 0 | not kept yet | not kept yet |
| 17 Nov | 44296970713 | 37 | 37 | 23 | 8 | 8 | 4 | 2.91 | 19.73 | +10.94 | 1 | 0 | not kept yet | not kept yet |
| 18 Nov | 44517107055 | 48 | 48 | 0 (a bug, fixed 20 Nov) | 10 | 10 | 4 | 4.70 | 18.90 | -5.85 | 0 | 0 | 3, 2, +8.50 (+283.3%) | 1, 1, +4.50 (+450.0%) |
| 19 Nov | 44729935724 | 50 | 50 | 90 over 18 and 19 Nov | 7 | 7 | 3 | 3.00 | 11.47 | -0.75 | 0 | 0 | 1, 1, +10.00 (+1000.0%) | 1, 1, +10.00 (+1000.0%) |
| 20 Nov | 44900288784 | 47 | 47 | 35 | 7 | 7 | 3 | 3.57 | 17.04 | -4.94 | 0 | 0 | 1, 1, +3.20 (+320.0%) | 0 |
| 21 Nov | 45018519555 | 24 | 24 | 12 | 3 | 3 | 1 | 0.77 | 4.69 | -2.87 | 0 | 0 | 2, 1, +4.00 (+200.0%) | 2, 1, +4.00 (+200.0%) |
| 22 Nov | 45167524626 | 24 | 24 | 22 | 2 | 2 | 1 | 0.91 | 7.99 | -0.59 | 0 | 0 | 3, 0, -3.00 (-100.0%) | 3, 0, -3.00 (-100.0%) |
| 23 Nov | 45387400796 | 47 | 48 | 41 | 14 | 13 | 6 | 5.20 | 40.87 | +19.78 | 1 | 0 | 4, 1, +11.00 (+275.0%) | 0 |
| 24 Nov | 45606740507 | 37 | 37 | 15 | 4 | 4 | 2 | 1.90 | 8.61 | +3.41 | 0 | 0 | 2, 0, -2.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 25 Nov | 45812865122 | 52 | 52 | 50 | 7 | 7 | 3 | 3.06 | 16.82 | -1.37 | 0 | 0 | 4, 2, +6.30 (+157.5%) | 2, 1, +2.80 (+140.0%) |
| 26 Nov | 45992573997 | 50 | 50 | 42 | 5 | 5 | 1 | 2.55 | 10.69 | -4.49 | 0 | 0 | 4, 1, +2.00 (+50.0%) | 3, 1, +3.00 (+100.0%) |
| 27 Nov | 46141042388 | 47 | 47 | 26 | 6 | 6 | 3 | 2.53 | 11.19 | +0.76 | 0 | 0 | 3, 1, -0.40 (-13.3%) | 2, 0, -2.00 (-100.0%) |
| 28 Nov | 46258602034 | 24 | 24 | 13 | 6 | 6 | 3 | 2.53 | 18.94 | +13.06 | 2 | 0 | 1, 1, +4.00 (+400.0%) | 0 |
| 29 Nov | 46411573941 | 23 | 24 | 17 | 2 | 2 | 0 | 0.57 | 5.13 | -5.13 | 0 | 0 | 3, 0, -3.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 30 Nov | 46638837647 | 51 | 51 | 31 | 18 | 18 | 8 | 6.96 | 50.19 | +14.96 | 1 | 0 | 0 | 0 |
| 1 Dec | 46873666306 | 38 | 38 | 31 | 5 | 5 | 1 | 2.32 | 11.65 | -9.26 | 1 | 0 | 0 | 0 |
| 2 Dec | 47098336758 | 47 | 47 | 38 | 10 | 10 | 2 | 3.65 | 20.13 | -17.45 | 0 | 0 | 6, 0, -6.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 3 Dec | 47269188541 | 50 | 50 | 39 | 17 | 17 | 6 | 6.80 | 34.16 | -2.19 | 0 | 0 | 4, 0, -4.00 (-100.0%) | 0 |
| 4 Dec | 47515687557 | 47 | 48 | 32 | 6 | 6 | 3 | 2.31 | 15.94 | +10.22 | 0 | 0 | 2, 2, +13.40 (+670.0%) | 1, 1, +2.40 (+240.0%) |
| 5 Dec | 47645173545 | 24 | 24 | 12 | 3 | 3 | 0 | 0.92 | 4.72 | -4.72 | 0 | 0 | 1, 0, -1.00 (-100.0%) | 0 |
| 6 Dec | 47812575395 | 24 | 24 | 18 | 7 | 7 | 1 | 2.21 | 13.52 | -7.85 | 0 | 0 | 3, 1, +1.40 (+46.7%) | 0 |
| 7 Dec | 48052108797 | 47 | 47 | 42 | 10 | 10 | 2 | 3.95 | 18.45 | -9.74 | 0 | 0 | 2, 0, -2.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 8 Dec | 48293840984 | 34 | 35 | 12 | 5 | 5 | 1 | 2.35 | 13.82 | -7.22 | 0 | 0 | 0 | 0 |
| 9 Dec | 48537828818 | 48 | 48 | 47 | 14 | 14 | 5 | 5.05 | 25.23 | +5.36 | 0 | 0 | 2, 0, -2.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 10 Dec | 48775347864 | 50 | 50 | 37 | 5 | 5 | 2 | 2.01 | 9.15 | +5.23 | 0 | 0 | 6 (one refunded), 2, +0.60 (+12.0%) | 3 (one refunded), 0, -2.00 (-100.0%) |
| 11 and 12 Dec | 49012840588 | 71 | 72 | 50 | 10 | 10 | 3 | 4.39 | 14.95 | +0.11 | 0 | 0 | 3, 2, +6.00 (+200.0%) | 1, 1, +3.80 (+380.0%) |
| 13 Dec | 49278020905 | 24 | 24 | 17 | 5 | 5 | 2 | 1.85 | 7.25 | -0.56 | 1 | 1 | 3, 1, -0.20 (-6.7%) | 1, 0, -1.00 (-100.0%) |
| 14 Dec | 49531748908 | 52 | 52 | 37 | 16 | 16 | 5 | 6.41 | 48.33 | -10.33 | 2 | 0 | 0 | 0 |
| 15 Dec | 49788262424 | 36 | 36 | 29 | 6 | 6 | 1 | 2.53 | 8.60 | -4.34 | 0 | 0 | 0 | 0 |
| 16 Dec | 50032173155 | 50 | 50 | 29 | 5 | 5 | 2 | 2.18 | 8.67 | -0.42 | 0 | 0 | 2, 0, -2.00 (-100.0%) | 0 |
| 17 Dec | 50271854558 | 49 | 49 | 36 | 7 | 7 | 2 | 2.36 | 9.28 | +6.06 | 0 | 1 | 2, 0, -2.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 18 Dec | 50471706532 | 48 | 48 | 37 | 5 | 5 | 3 | 1.79 | 6.56 | +0.87 | 0 | 1 | 6, 0, -6.00 (-100.0%) | 3, 0, -3.00 (-100.0%) |
| 19 Dec | 50609129724 | 24 | 24 | 5 | 7 | 7 | 3 | 2.28 | 19.53 | -4.31 | 2 | 0 | 0 | 0 |
| 20 Dec | 50482947208 | 24 | 24 | 19 | 2 | 1 | 0 | 0.57 | 4.00 | -4.00 | 0 | 0 | 2, 0, -2.00 (-100.0%) | 1, 0, -1.00 (-100.0%) |
| 21 Dec | 50630892270 | 48 | 48 | 39 | 3 | 3 | 3 | 1.61 | 8.64 | +7.34 | 0 | 0 | 3, 1, -0.30 (-10.0%) | 0 |
| 23 Dec | 51047881427 | 52 | 52 | 32 | 7 | 7 | 1 | 2.58 | 15.40 | -13.66 | 1 | 0 | 7, 1, +0.50 (+10.0%) | 3, 1, +3.50 (+175.0%) |
| 24 Dec | 51322571311 | 51 | 51 | 32 | 10 | 10 | 4 | 3.52 | 28.62 | +5.04 | 1 | 0 | 5, 1, -1.73 (-34.5%) | 0 |
| 26 Dec | 51779664146 | 24 | 24 | 4 | 2 | 2 | 1 | 0.66 | 5.30 | +2.99 | 0 | 0 | 0 | 0 |

All four 15 Nov bets opened shorter on TAB than GRV's evening price (TAB at 24% to 49% of it) and below the card's own
blended price, the same pattern as the first nine nights. Two won, at TAB's first price less the deduction: +5.77
units on 5.34 staked, +66.2% flat. Four bets is noise.

All ten 16 Nov bets opened shorter on TAB than GRV's evening price too (TAB at 21% to 57% of it), and every one was
below 1.3x at TAB's first price (TAB's price times the card's blend 0.40 to 0.77). Four won: -5.00 units on 22.26
staked, -22.3% flat. The 16 Nov run is the first to print rows for the corrected blend; it has none until the 18 Nov
card.

Seven of the eight 17 Nov bets opened shorter on TAB than GRV's evening price (TAB at 9% to 86% of it). The eighth, at
Ballarat, opened longer than GRV's price (TAB at 118% of it) and was still 1.3x the card's blended price at TAB's open,
the second bet to do so since 6 Nov. It won: +16.28 units at its 4 units, less a 26c deduction. Four of the eight
won: +10.94 units on 19.73 staked, +50.6% flat. The corrected blend's rows (variants 4 and 5) start with the 18 Nov
card, so the 17 Nov run (44296970713) still shows none.

All ten 18 Nov bets opened shorter on TAB than the card's own blended price, and none was still 1.3x it at TAB's
open. Four won: -5.85 units on 18.90 staked, -16.4% flat. The 18 Nov card is the first the corrected blend settles
(variants 4 and 5, paper, one unit flat), all three bets at Healesville:
- **At 1.1x: three bets, two won, +8.50 units.** Innocent Beauty (R1) won at $6.00 against its corrected price of
  $5.01, and You Good (R3) won at $5.50 against $4.34. Negative Nibbs (R7) lost at $4.40 against $3.94.
- **At 1.2x: one bet, which won, +4.50 units.** You Good was the only one. Innocent Beauty missed 1.2x by a cent:
  $6.00 against $6.01.
- **The sample is far too small to read.** Four bets mean nothing yet.
- **The rule at TAB's open could price no 18 Nov race.** None counted as having every dog in TAB's field at its open
  on the card, against 81 of 111 races on 15 to 17 Nov. The corrected blend's check found 43 of the 48 races whole
  on its own copy of the card, so the cause is in the card side of the rule's check, not the market data. **Found
  and fixed on 20 Nov (PR 225):** the tracker read the kept cards with the pattern card_*.csv.gz, which from the 18
  Nov card also matched the corrected blend's card_iso files beside them. Every dog was on the card twice, once with
  no chance from ours, so no race had every dog priced. With the fix, 171 of the 209 races from 15 to 19 Nov are
  whole. The rule has made no bet on any day so far, so nothing it would have taken is missing from the totals.

Seven 19 Nov bets on the card as sent, three won: -0.75 units on 11.47 staked, +11.4% flat, -0.70 at the best first
price of three. None was still 1.3x the card's blended price at TAB's open. The corrected blend took one bet at both
1.1x and 1.2x, Heathcote Rupee (The Meadows R12), which won at $11.00: +10.00 units each.

The rule at TAB's open priced the 18 and 19 Nov races once the fix was in and still made no bet, and that is the
rule itself, not the data. On the 233 whole races at TAB's open from 6 to 14 Nov (1,708 runners), the most TAB
offered on any runner priced $2-$15 by the blend was 1.29x the blended price, and 99% were under 1.12x. TAB's opening
book has a median of 1.35, a 35% margin, and the blend leans on TAB's own price (0.67 against ours at 0.54), so the
1.3x hurdle that works against GRV's SP cannot be cleared at TAB's open. The open model and the band sheet are built
for TAB's open; this rule is not.

The corrected blend's 18 Nov rows stay as first scored. The 20 Nov run re-scored 18 Nov with the correction refitted
that morning and found a second 1.2x bet: a dog on the line moving across it with the refit, not a leak, because the
correction trains only on races with Betfair's starting price for every runner, which arrive about a month late. A
day's paper bets are the ones the model made at the time.

Seven 20 Nov bets on the card as sent, three won: -4.94 units on 17.04 staked (-17.9% flat), -4.69 at the best first
price of three. All seven opened on TAB at 13% to 75% of GRV's evening price, and none was still 1.3x the card's
blended price at TAB's open. The rule at TAB's open priced the day's whole races and, as expected, made no bet. The
corrected blend took one bet at 1.1x, Opawa Victoria (The Meadows R7). It won at $4.20 against its corrected price
of $3.72: +3.20 units. It missed 1.2x, which needed $4.43. The morning program scored the same bet live at TAB's
first price.

Three 21 Nov bets on the card as sent, one won: -2.87 units on 4.69 staked (+60.0% flat), the same at the best
first price of three. Maximum Ruby (Ballarat R6) won at $4.80; Rachel (Ballarat R10) and Power Squeeze (Sandown Park
R1) lost. All three opened on TAB at 40% to 58% of GRV's evening price, and none was still 1.3x the card's blended
price at TAB's open. The rule at TAB's open made no bet, as expected. The corrected blend took the same two bets at
1.1x and 1.2x: Ruby Ruby (Ballarat R1) lost at $13.00 and Blue Storm (Sandown Park R2) won at $6.00, +4.00 units each.
**Blue Storm's $6.00 could not have been taken from the card.** TAB opened Sandown on Wednesday 18 Nov, two days
before the card was made, and the tracker scores every bet at TAB's first price whenever it came. The morning
program, which since PR 227 places a bet only when TAB's first price came after the card, scored Blue Storm as
missed and has the corrected blend at -1.00 for the day. Power Squeeze, the card's Sandown bet, also opened on 18 Nov.
Without Blue Storm the corrected blend's 21 Nov rows are one bet each at -1.00.

Two 22 Nov bets on the card as sent, both at Healesville, one won: -0.59 units on 7.99 staked (-7.5% flat), the
same at the best first price of three. Santana Boy (R7) won at $1.85, +3.40 at its 4 units; Willow Star (R10) lost at
$2.70. Both opened on TAB at 54% to 61% of GRV's evening price, and neither was still 1.3x the card's blended price
at TAB's open. The rule at TAB's open made no bet, as expected. The corrected blend took the same three bets at 1.1x
and 1.2x, and all three lost: Archie McIvor (Healesville R9) at $7.50, You Good (Healesville R10) at $13.00 and Once
More (Sale R10) at $9.50, -3.00 units each. All five TAB first prices came between 8:52 and 9:06am on race morning,
after the card, so every one could have been taken; the morning program scored the corrected blend's three as placed
and lost. The 23 Nov run re-scored the earlier days with the refitted correction (at 1.2x it now finds two 18 Nov
bets and none on 19 Nov); the kept rows stay as first scored.

Fourteen 23 Nov bets on the card as sent, thirteen settled: Paw Nessy (Ballarat R5) was not in TAB's market at its
open, so it is void. Six won: +19.78 units on 40.87 staked (+48.4% at the card's units, +44.2% flat), against 5.20
winners expected at the prices taken, and +22.18 at the best first price of three. Every TAB first price came between
7:51 and 8:46am on race morning, after the card (made at 10:41pm the night before), so every bet could have been
taken. Shepparton R4, the race whose GRV book summed to 58% on five dogs, carried four of the card's bets at 4 units
each: Got A Rustler won at $6.00 (+20.00) and the other three lost, +8.00 units on 16 staked. A book that far under
100% makes every dog in the race look long against the blend, so that race says more about GRV's prices than about
the rule. Big White Skier (Warrnambool R4) was still 1.3x the card's blended price at TAB's open and won at $4.00,
+12.00 at its 4 units. The corrected blend had four bets at 1.1x and one winner, Lacrimal (Warrnambool R5) at
$15.00, +11.00 units; none reached 1.2x. The run counts 48 races found in TAB's market against 47 on the card because
the count takes every Betwatch race on the day, including one that was not on the card. This run (45387400796) is a
re-run: the first (45386549245) was sealed to the old card key, which was lost when the cloud container was
replaced, and PR 239 put a new key in its place.

Four 24 Nov bets on the card as sent, two won: +3.41 units on 8.61 staked (+39.6% at the card's units, -2.2%
flat), +3.65 at the best first price of three. Zipping Merlina (Geelong R1) won at $2.30, +5.20 at its 4 units, and
Lightning Range (Horsham R4) won at $1.90 less a 32c deduction for a scratching; Aston Hercules (Horsham R10) and Fast
Bowler (Warragul R3) lost. Every TAB first price came between 7:40 and 8:16am on race morning, after the card (made at
about 10:40pm the night before), so every bet could have been taken. None was still 1.3x the card's blended price at
TAB's open, and the rule at TAB's open made no bet, as expected. The corrected blend took two bets at 1.1x, Sinister
Six (Horsham R3) at $5.50 and Odds Assassin (Warragul R3) at $11.00, and both lost, -2.00 units; Odds Assassin was
also its one bet at 1.2x, -1.00. The 24 Nov run's totals re-score the earlier days with the refitted correction; the
kept rows stay as first scored.

Seven 25 Nov bets on the card as sent, three won: -1.37 units on 16.82 staked (-8.1% at the card's units, -17.9%
flat), the same at the best first price of three. Buster Bazooka (Bendigo R1) won at $2.00, Cool Disguise (Ballarat
R10) at $2.10 and Flywheel Jess (Traralgon R10) at $1.65; Finesse (Ballarat R10), Paw Gusto (Ballarat R6), Delightful
Rain (Traralgon R13) and Find The Sun (Cranbourne R10) lost. Every TAB first price came between 8:06 and 9:30am on
race morning, after the card (made at about 11:00pm the night before), so every bet could have been taken. None was
still 1.3x the card's blended price at TAB's open, and the rule at TAB's open made no bet, as expected. The corrected
blend took four bets at 1.1x and two won, +6.30 units: Jewel Edition (Ballarat R4) at $4.80 and Lektra Princess
(Ballarat R12) at $5.50; Hanna's Avatar (Traralgon R6) at $11.00 and She's A Vision (Bendigo R1) at $10.00 lost. At
1.2x it took Jewel Edition and Hanna's Avatar, +2.80. The kept rows of earlier days stay as first scored.

Five 26 Nov bets on the card as sent, one won: -4.49 units on 10.69 staked (-42.0% at the card's units, -69.0%
flat), the same at the best first price of three. Minter Delicious (Shepparton R13) won at $1.55; Madam Serious
(Warrnambool R7), Mighty (Shepparton R1), Change Paige (Shepparton R9) and Space Invader (Warragul R6) lost. Every
TAB first price came between 7:28 and 9:00am on race morning, after the card (made at about 11:00pm the night
before), so every bet could have been taken. None was still 1.3x the card's blended price at TAB's open, and the rule
at TAB's open made no bet. The corrected blend took four bets at 1.1x and one won, +2.00 units: Bomb Peter (Warragul
R2) at $6.00; Big Darryl (Shepparton R1), Chattahooche (Shepparton R5) and Habanero (Warragul R2) lost. At 1.2x it
took Big Darryl, Bomb Peter and Habanero, +3.00. The kept rows of earlier days stay as first scored.

Six 27 Nov bets on the card as sent, three won: +0.76 units on 11.19 staked (+6.8% at the card's units, +32.6%
flat), the same at the best first price of three. Star Fury (Traralgon R3) won at $1.86 after a 5c deduction, She's A
Brute (Healesville R2) at $3.70 and Quest For Storm (The Meadows R8) at $2.40; Extremity (Traralgon R5), Never Thought
(Geelong R2) and Elusive Cazz (Healesville R2) lost. Every TAB first price came between 6:46 and 7:49am on race
morning, after the card (made at about 11:00pm the night before), so every bet could have been taken. None was still
1.3x the card's blended price at TAB's open, and the rule at TAB's open made no bet. The corrected blend took three
bets at 1.1x and one won, -0.40 units: Dr. Bill (Healesville R5) at $2.60; Stalking (The Meadows R1) and Regal Jyle
(Geelong R6) lost. At 1.2x it took Stalking and Regal Jyle, -2.00. The kept rows of earlier days stay as first
scored.

Six 28 Nov bets on the card as sent, three won: +13.06 units on 18.94 staked (+69.0% at the card's units, +46.7%
flat), +15.16 at the best first price of three. Time Meddler (Warragul R7) won at $5.00, +16.00 at its 4 units, and
Mookaite (Warragul R11) at $1.80; Slick Nitro (Sandown Park R6) won at TAB's first $5.00 less a 75c deduction for
scratchings, paying $2.00. Power Squeeze (Sandown Park R8), Scribe (Sandown Park R3) and Whiskey Whiskers (Sandown
Park R6) lost. TAB had opened all 12 Sandown Park races on 25 Nov, days before the card (made at about 11:00pm on 27
Nov), so the four Sandown bets' first prices came before the card and could not have been taken; the two Warragul
first prices came at 8:57 and 9:05am on race morning, after it. Power Squeeze and Whiskey Whiskers were still 1.3x
the card's blended price at TAB's first price, both from Sandown's early market, and the rule at TAB's open made no
bet. The corrected blend took one bet at 1.1x, Time Meddler at $5.00, and it won, +4.00 units; it took none at 1.2x.
The kept rows of earlier days stay as first scored.

Two 29 Nov bets on the card as sent, both lost: -5.13 units on 5.13 staked, the same at the best first price of
three. Chevy The Beast (Healesville R12) lost at $4.40 and Indy's Charm (Healesville R4) at $2.90. TAB's first
Healesville prices came at 8:00 and 8:07am on race morning, after the card (made at about 10:55pm on 28 Nov), so both
bets could have been taken. Neither was still 1.3x the card's blended price at TAB's open, and the rule at TAB's open
made no bet. The corrected blend took three bets at 1.1x and all three lost, -3.00 units: Indy's Charm, Willow Star
(Healesville R9) and Chevy The Beast. At 1.2x it took Chevy The Beast, -1.00. The kept rows of earlier days stay as
first scored.

Eighteen 30 Nov bets on the card as sent, eight won: +14.96 units on 50.19 staked (+29.8% at the card's units, +15.2%
flat), +16.34 at the best first price of three. Flying Boo (Ballarat R3) won at TAB's first $6.00 less a 25c
deduction for scratchings, paying $4.75, +13.39 at its 3.57 units, and Silken Kennedy (Ballarat R6) paid $3.62 after
a 23c deduction, +10.47 at 4 units. Aston Ostuni (Healesville R9), Go Harry Go (Warrnambool R10), Scott The Pop
(Ballarat R10), Follow That Tune (Ballarat R7), Zipping Bangalow (Warrnambool R12) and Mccreery (Healesville R3) also
won; all four Healesville R11 bets lost. TAB's first prices came between 7:10am (Healesville) and 8:08am
(Warrnambool) on race morning, after the card (made at about 10:57pm on 29 Nov), so every bet could have been taken.
Flying Boo was still 1.3x the card's blended price at TAB's first price, and the rule at TAB's open made no bet. The
corrected blend took no bet at 1.1x or 1.2x. The kept rows of earlier days stay as first scored.

Five 1 Dec bets on the card as sent, one won: -9.26 units on 11.65 staked (-79.5% at the card's units, -64.0%
flat), the same at the best first price of three. Power Affect (Geelong R13) won at TAB's first $1.80, +1.06 at its
1.33 units; Paw Meowth (Geelong R2), Elite Intention (Warragul R10), Brindle Road (Horsham R9) and Candy Stride
(Horsham R10) lost. TAB's first prices came between 6:59am (Warragul) and 7:54am (Geelong) on race morning, after
the card (made at about 10:57pm on 30 Nov), so every bet could have been taken. Elite Intention was still 1.3x the
card's blended price at TAB's first $3.10, and the rule at TAB's open made no bet. The corrected blend took no bet at
1.1x or 1.2x. The kept rows of earlier days stay as first scored.

Ten 2 Dec bets on the card as sent, two won: -17.45 units on 20.13 staked (-86.7% at the card's units, -47.5% flat),
-17.42 at the best first price of three. Chappy's Totem (Bendigo R8) won at TAB's first $2.15, +0.85 at its 0.74
units, and Simply Friends (Traralgon R11) at $3.10, +0.73 at 0.35 units; the other eight lost, Extravaganza (Ballarat
R4) and Petali (The Meadows R7) at 4 units each. TAB's first prices came between 7:28am (Traralgon) and 8:21am
(Ballarat) on race morning, after the card (made at about 10:59pm on 1 Dec), so every bet could have been taken. None
was still 1.3x the card's blended price at TAB's first price, and the rule at TAB's open made no bet. The corrected
blend took six bets at 1.1x and all six lost, -6.00 units: Miles Lee Rose, Moraine Merlin, Paw Minty, Sphinx Keeping,
Stalking and Wah Elm. At 1.2x it took Sphinx Keeping, -1.00. The kept rows of earlier days stay as first scored.

Seventeen 3 Dec bets on the card as sent, six won: -2.19 units on 34.16 staked (-6.4% at the card's units, -15.4%
flat), -0.78 at the best first price of three. Mega Cool (Shepparton R3) won at TAB's first $2.80, +2.84 at its 1.58
units; Suta's Delight (Shepparton R4) at $3.30, +3.34 at 1.45; Cash In Space (Shepparton R13) at $2.50, paid $2.275
after a 15c deduction, +5.10 at 4 units; Bowie Sunny (Warragul R12) at $2.50, +2.06 at 1.37; Sky Falcon (Warrnambool
R3) at $1.80, +3.00 at 3.75; and Opawa Leo (Warrnambool R11) at $1.70, +1.44 at 2.05. The other eleven lost, Figure Of
Speech (Shepparton R8) at 4 units. TAB opened Shepparton at about 7:13pm to 7:30pm on 2 Dec, BEFORE the card (made at
about 10:55pm on 2 Dec), so none of the eight Shepparton bets (Mega Cool, Suta's Delight, Paw Incineroar, Ivory
Quill, Dim Sim Rixi, Figure Of Speech, Bogan Bend and Cash In Space, +0.54 units on 17.77 staked) could have been
taken at TAB's first price; without them the day was -2.73 on 16.39. Sandown's first prices came at about 7:12am,
Warragul's 7:42am and Warrnambool's 7:55am to 8:00am on race morning, after the card. None was still 1.3x the card's
blended price at TAB's first price, and the rule at TAB's open made no bet. The corrected blend took four bets at
1.1x and all four lost, -4.00 units: Maxi Grin (Sandown R8), and Miss My Brother, Paw Manny and Grapefruit Zippy at
Shepparton, from the market TAB opened before the card. It took no bet at 1.2x. The kept rows of earlier days stay
as first scored.

Six 4 Dec bets on the card as sent, three won: +10.22 units on 15.94 staked (+64.1% at the card's units, +10.3%
flat), +12.20 at the best first price of three. Chevy The Beast (Healesville R11) won at TAB's first $2.80, +7.20 at its
4 units; Did Not (Bendigo R4) at $2.00, paid $1.92 after an 8c deduction, +3.68 at 4 units; and Analyzation (Geelong
R8) at $1.90, +3.45 at 3.83 units. Berserker Viking (Bendigo R11), Despicable Andy (Healesville R12) and Scooby Dooby
Doo (Traralgon R7) lost. TAB's first prices came between 6:52am (Healesville) and 8:10am (Bendigo) on race morning,
after the card (made at about 11:02pm on 3 Dec), so every bet could have been taken. None was still 1.3x the card's
blended price at TAB's first price, and the rule at TAB's open made no bet. The corrected blend took two bets at 1.1x
and both won, +13.40 units: Diamond Archie (Bendigo R10) at $12.00, +11.00, and Step Up Boys (Healesville R1) at
$3.40, +2.40. At 1.2x it took Step Up Boys, +2.40. The kept rows of earlier days stay as first scored.

Three 5 Dec bets on the card as sent, none won: -4.72 units on 4.72 staked (-100.0% at the card's units, -100.0%
flat), -4.72 at the best first price of three. Paw Jaxson (The Meadows R10) lost at TAB's first $3.70, Geraldton Crew
(The Meadows R12) at $3.00 and Cessna Titan (Cranbourne R10) at $3.30. TAB's first prices came between 7:41am
(Cranbourne) and 7:54am (The Meadows) on race morning, after the card (made at about 10:53pm on 4 Dec), so every bet
could have been taken. None was still 1.3x the card's blended price at TAB's first price, and the rule at TAB's open
made no bet. The corrected blend took one bet at 1.1x, Kiwi Birchip (The Meadows R5) at $4.80, which lost, -1.00
unit. It took no bet at 1.2x. The kept rows of earlier days stay as first scored.

Seven 6 Dec bets on the card as sent, one won: -7.85 units on 13.52 staked (-58.1% at the card's units, -61.4% flat),
-7.22 at the best first price of three. Paw Nina (Bendigo R3) won at TAB's first $2.70, +3.57 at 2.1 units. Mega Cool
(Bendigo R3), Rothwell Bonnie (Bendigo R9), Ivory Quill, Trenton's Miss and Red Cabang (all Bendigo R10) and Matilda
Rose (Sale R11) lost. TAB's first prices came between 7:49am (Bendigo) and 8:12am (Sale) on race morning, after the
card (made at about 10:55pm on 5 Dec), so every bet could have been taken. None was still 1.3x the card's blended
price at TAB's first price, and the rule at TAB's open made no bet. The corrected blend took three bets at 1.1x and
one won, +1.40 units: Heathcote Rupee (Bendigo R7) at $4.40, +3.40; Star Meli (Bendigo R7) and Dr. Zaiden (Sale R9)
lost. It took no bet at 1.2x. This run is the first after Sunday's weekly train refitted the correction, and it now
also finds 1.1x bets on 30 Nov and 1 Dec; the kept rows of earlier days stay as first scored.

Ten 7 Dec bets on the card as sent, two won: -9.74 units on 18.45 staked (-52.8% at the card's units, -12.0% flat),
-9.29 at the best first price of three. Chattahooche (Shepparton R14) won at TAB's first $7.50, +5.00 at 0.77 units,
and Scheming Mclean (Warrnambool R6) at $1.30, +0.68 at 2.26 units. Prince Pedro, Miss My Brother, Polly Gold and Ever
So Clever (all Ballarat), Essence and Merry Merriwa (Shepparton), and Mini Milky and All Net (both Warrnambool R9) lost.
TAB's first prices came between 6:54am (Shepparton) and 8:07am (Ballarat) on race morning, after the card (made at
about 10:59pm on 6 Dec), so every bet could have been taken. None was still 1.3x the card's blended price at TAB's
first price, and the rule at TAB's open made no bet. The corrected blend took two bets at 1.1x and both lost, -2.00
units: Misty Shadow (Ballarat R4) at $5.00 and Glimmering (Sandown R4) at $4.60. At 1.2x it took Glimmering, -1.00.
The kept rows of earlier days stay as first scored.

Five 8 Dec bets on the card as sent, one won: -7.22 units on 13.82 staked (-52.2% at the card's units, -67.0% flat),
-7.22 at the best first price of three. Paw Olympus (Geelong R8) won at TAB's first $2.00, paid $1.65 after a 35c
deduction, +2.60 at 4.00 units. Greysynd Merlin (Horsham R3), Sphinx Keeping (Geelong R1), Paw Voltron (Geelong R4) and
Paw Treacle (Geelong R8) lost. TAB's first prices came between 7:55am (Horsham) and 8:08am (Geelong) on race morning,
after the card (made at about 11:00pm on 7 Dec), so every bet could have been taken. None was still 1.3x the card's
blended price at TAB's first price, the rule at TAB's open made no bet, and the corrected blend took no bet at 1.1x or
1.2x.

Fourteen 9 Dec bets on the card as sent, five won: +5.36 units on 25.23 staked (+21.2% at the card's units, +12.9%
flat), +6.70 at the best first price of three. Simply Friends (Traralgon R8) won at TAB's first $2.70, +6.80 at 4.00
units, Bees Hive (Bendigo R5) at $3.50, +4.78, Yellow Sapphire (Traralgon R3) at $3.30, +3.29, Implicit Mikado
(Traralgon R2) at $2.70, +2.99, and Sustainable (Bendigo R7) at $3.60, +2.63. Rothwell Bonnie, Paw Zillie, Smooth
Beauty, Night Ralf and Kiah's Rufus (all Traralgon), Little Dumpling and Coolabah Station (both Bendigo), and White
Mocha and Spring Henry (both Ballarat) lost. TAB's first prices came between 7:24am (Traralgon) and 8:59am (Bendigo) on
race morning, after the card (made at about 11:00pm on 8 Dec), so every bet could have been taken. None was still 1.3x
the card's blended price at TAB's first price, and the rule at TAB's open made no bet. The corrected blend took two
bets at 1.1x and both lost, -2.00 units: Zug (The Meadows R2) at $8.50 and White Mocha (Ballarat R5) at $3.40. At 1.2x
it took White Mocha, -1.00.

Five 10 Dec bets on the card as sent, two won: +5.23 units on 9.15 staked (+57.2% at the card's units, +14.0% flat),
+5.23 at the best first price of three. Bernardo Blue (Shepparton R8) won at TAB's first $2.40, +5.60 at 4.00 units,
and Delightful Rain (Warragul R12) at $3.30, +3.33. Paw Cornelius (Sandown Park R11), Incinerate and Sweet Peach (both
Warragul) lost. TAB's first prices came between 7:53am (Shepparton) and 8:42am (Warragul) on race morning, after the
card (made at about 11:00pm on 9 Dec), so every bet could have been taken. None was still 1.3x the card's blended price
at TAB's first price, and the rule at TAB's open made no bet. The corrected blend took six bets at 1.1x: Scott Matrix
(Shepparton R4) won at $3.20 and Reliable Motor (Warragul R6) at $2.40, Miss Annabelle, Miss Bobbie and Sixteen Sins
lost, and Dr. Autumn (Warragul R8) was scratched after the bet and refunded, +0.60 units on five settled. At 1.2x it
took Miss Annabelle and Miss Bobbie, both lost, -2.00, and Dr. Autumn, refunded.

Ten 11 Dec bets on the card as sent, three won: +0.11 units on 14.95 staked (+0.7% at the card's units, -33.1% flat),
+0.11 at the best first price of three. White Nile (Bendigo R11) won at TAB's first $2.60, +5.57 at 4.00 units less a
13c deduction, Mumma Easy (Geelong R3) at $2.60, +2.27, and Cartman (Healesville R7) at $1.70, +0.74; Rothwell Jack
(Geelong R11) lost 3.23 and six smaller bets lost. TAB's first prices came between 7:08am (Healesville) and 8:13am
(Bendigo) on race morning, after the card (made at about 10:58pm on 10 Dec), so every bet could have been taken. None
was still 1.3x the card's blended price at TAB's first price, and the rule at TAB's open made no bet. The corrected
blend took three bets at 1.1x: Miss Karis (Healesville R5) won at $4.80 and Twisted Fantasy (Bendigo R8) at $4.20,
Paw Nelly (Geelong R12) lost, +6.00 units. At 1.2x it took Miss Karis, +3.80. The 12 Dec card (Cranbourne and The
Meadows) made no rule bet and the corrected blend none, so this one run, at about 5:54am on 13 Dec, covers both days
and the row's race counts are the two cards together.

Five 13 Dec bets on the card as sent, two won: -0.56 units on 7.25 staked (-7.8% at the card's units, -28.6% flat),
-0.48 at the best first price of three. Aston Bugsy (Sale R6) won at TAB's first $1.85, +1.56 at 1.83 units, and Dr.
Freddy (Sale R7) at $1.80, +1.38 less a 10c deduction; Black Boss (Healesville R1) lost 1.61, Be My Tiger (Sale R3)
1.35 and No Iron Team (Healesville R3) 0.54. Saturday night's run never fired, so this card was made at about 8:00am ON
RACE MORNING, and TAB had already opened Healesville: Black Boss's first price came at 7:40am and No Iron Team's at
7:55am, before the card, so neither could have been taken; the three Sale bets opened between 8:26am and 8:29am, after
it. Black Boss was still 1.3x the card's blended price at TAB's first price, and it was the first bet the rule at TAB's
open has made, lost 1.59 units, from a market TAB opened before the card. The corrected blend took three bets at 1.1x:
Magic Mania (Healesville R7) won at $2.80, Black Boss and Chevy The Beast (Healesville R12) lost, -0.20 units. At 1.2x
it took Black Boss, -1.00. Black Boss's -1.61, -1.59 and both -1.00s came from a market nobody could have bet at its
first price.

Sixteen 14 Dec bets on the card as sent, five won: -10.33 units on 48.33 staked (-21.4% at the card's units, -31.0%
flat), -8.88 at the best first price of three. Say My Grace (Sandown Park R12) won at TAB's first $3.80, +8.40 at 3.00
units, Zipping Columbus (Shepparton R8) at $2.15, +4.60, Rebekah Joy (Warrnambool R3) at $4.00, +4.56 after a 62c
deduction, Spring Victoria (Shepparton R5) at $1.45, +1.80, and Paw Zillie (Warrnambool R7) at $1.50, +1.22; eleven
lost, the biggest Paw Treacle, Brindle Road and Georgie Sunshine (all Shepparton R5) and Ace Chaser (Warrnambool R3)
at 4.00 units each. The card as sent was made at about midnight on 13 Dec, and TAB had opened Shepparton at 5:37pm
that Sunday, before it, so Shepparton's five bets (R5's four and R8's one, -5.60 units together) could not have been
taken at their first price; the other eleven opened between 7:28am (Sandown Park) and 8:21am (Warrnambool) on race morning, after it.
Shepparton R5, where GRV's book summed to 53.3% on six dogs, held four of the card's bets: one won at $1.45, three
lost, -10.20 units. Georgie Sunshine and Ace Chaser were still 1.3x the card's blended price at TAB's first price and
both lost. The rule at TAB's open made no bet, and the corrected blend made none.

Six 15 Dec bets on the card as sent, one won: -4.34 units on 8.60 staked (-50.4% at the card's units, -61.5% flat),
the same at the best first price of three. Take A Jaguar (Geelong R5) won at TAB's first $2.50, +2.41 at 1.85 units
after a 13c deduction; five lost, the biggest Vaporize (Warragul R7) at $1.80 and 1.83 units. The card was made at
10:55pm on 14 Dec, and TAB opened all three meetings on race morning, between 7:13am (Warragul) and 8:13am (Geelong),
after it, so all six could have been taken at their first price. None was still 1.3x the card's blended price at TAB's
first price, the rule at TAB's open made no bet, and the corrected blend made none.

Five 16 Dec bets on the card as sent, two won: -0.42 units on 8.67 staked (-4.9% at the card's units, +21.3% flat),
-0.26 at the best first price of three. Flying Boo (Ballarat R4) won at TAB's first $3.80, +4.31 at 1.75 units after a
12c deduction, and Hara's Max (Bendigo R3) at $2.60, +1.34 at 0.84 units; three lost, the biggest Decisively (The
Meadows R3) at $2.00 and 3.50 units. The card was made at 10:58pm on 15 Dec, and TAB opened the meetings on race
morning, between 7:18am (The Meadows) and 7:53am (Traralgon), after it, so all five could have been taken at their
first price. None was still 1.3x the card's blended price at TAB's first price and the rule at TAB's open made no bet.
The corrected blend made two bets at 1.1x, Storm Goddess and Ice Maiden (both Traralgon), and both lost, -2.00.

Seven 17 Dec bets on the card as sent, two won: +6.06 units on 9.28 staked (+65.3% at the card's units, +11.4% flat),
the same at the best first price of three. Moraine Damian (Sandown Park R12) won at TAB's first $4.40, +7.75 at 2.28
units, and Mister Rico (Sandown Park R5) at $3.40, +3.74 at 1.56 units; five lost, the biggest Aussie Moss (Sandown Park
R9) at $3.60 and 1.65 units. The card was made at 10:48pm on 16 Dec, and TAB had opened Shepparton at 5:47pm that day,
before it, so Shepparton's one bet, Karen's Witch (R8, lost, -1.45 units), could not have been taken at its first price;
the other six opened on race morning, between 7:40am (Sandown Park) and 8:13am (Warrnambool), after it. None was still
1.3x the card's blended price at TAB's first price. The rule at TAB's open made its second bet, Scott Enigma (Shepparton
R3), which won at $4.40, +4.18 units at 1.23, from a market TAB opened at 5:54pm on 16 Dec, before the card. The
corrected blend made two bets at 1.1x, Mepunga Power (Sandown Park R3) and Scott Salish (Shepparton R1, from a market
opened before the card), and one at 1.2x, Mepunga Power; all lost, -2.00 and -1.00.

Five 18 Dec bets on the card as sent, three won: +0.87 units on 6.56 staked (+13.3% at the card's units, +92.6% flat),
+0.96 at the best first price of three. Stojanovic (Geelong R3) won at TAB's first $2.00, +1.80 at 1.89 units after a 5c
deduction, Mumma Easy (Geelong R6) at $3.50, +1.20 at 0.51 units after a 6c deduction, and Paw Unity (Geelong R12) at
$4.40, +1.57 at 0.47 units after a 2c deduction; two lost, Demi Devere (Bendigo R7) at $2.50 and 2.89 units, and Mini
Easy (Healesville R10) at $2.90 and 0.80 units. The card was made at about 10:52pm on 17 Dec, and TAB opened the
meetings on race morning, between 6:41am (Healesville) and 8:46am (Sale), after it, so all five could have been taken
at their first price. None was still 1.3x the card's blended price at TAB's first price. The rule at TAB's open made
its third bet, Big Darryl (Healesville R5), which lost at $4.80, -0.74 units, from a market TAB opened at 6:47am, after
the card. The corrected blend made six bets at 1.1x and three at 1.2x, and all lost, -6.00 and -3.00.

Seven 19 Dec bets on the card as sent, all at The Meadows, three won: -4.31 units on 19.53 staked (-22.1% at the
card's units, +19.1% flat), -3.05 at the best first price of three. Paw Damon (R5) won at TAB's first $4.50, +2.20 at
0.73 units after a 14c deduction, Paw Urla (R11) at $2.70, +2.99 at 4.00 units after a 56c deduction, and Kiwi Fred
(R12) at $2.80, +3.25 at 2.05 units after a 12c deduction; four lost, Tarbhach (R10) at $2.50 and 1.71 units, and three
more in R11: Lucky Spin at $31.00 and 3.04 units, Lakeview Rowdy at $9.00 and 4.00 units, and Oklahoma Bale at $4.80 and
4.00 units. Four of the seven bets were in that one race, which carried a 56c deduction after a scratching. The card
was made at about 10:41pm on 18 Dec, and TAB opened The Meadows from 7:22am on 19 Dec, after it, so all seven could
have been taken at their first price. Lucky Spin and Lakeview Rowdy were still 1.3x the card's blended price at TAB's
first price; both lost. The rule at TAB's open made no bet, and the corrected blend none.

Two 20 Dec bets on the card as sent, both at Sale, neither won: -4.00 units on 4.00 staked. Dewana Lynette (R8) lost
at TAB's first $2.00, -4.00 at 4.00 units after a 26c deduction, and Justice Matters (R2, TAB's first $3.90) was
scratched after the bet and refunded. The card was made at about 10:57pm on 19 Dec, and TAB opened Sale from 8:24am on
20 Dec, after it. Neither was still 1.3x the card's blended price at TAB's first price, and the rule at TAB's open made
no bet. The corrected blend made two bets at 1.1x and one at 1.2x, all at Healesville from markets TAB opened at 8:00am
and 8:09am: Aston Winslet (R2) lost at $5.00 at both, and Evil Eye (R11) at $2.60 at 1.1x, -2.00 and -1.00.

Three 21 Dec bets on the card as sent, and all three won: +7.34 units on 8.64 staked. Pace of Grace (Ballarat R9) at
TAB's first $2.00, +3.24 at 4.00 units after a 19c deduction; Aston Berry (Sandown R4) at $2.00, +3.25 at 3.69 units
after a 12c deduction; and Paw Tiffy (Ballarat R11) at $1.90, +0.86 at 0.95 units. The card was made at about 12:45am on
21 Dec, and TAB opened Sandown from 7:22am and Ballarat from 8:31am, after it. None was still 1.3x the card's blended
price at TAB's first price, and the rule at TAB's open made no bet. The corrected blend made three bets at 1.1x and none
at 1.2x: Black Mascara (Shepparton R6) won at $2.70, and Ken Kaneki (Shepparton R7, $2.70) and Aston McEvoy
(Warrnambool R4, $7.00) lost, -0.30 together. TAB had opened Shepparton at 9:37pm on 20 Dec, before the card.

The card as sent so far, 6 Nov to 21 Dec: 317 bets, 314 settled (two refunds, one void), 116 winners against 125.90
expected at the prices taken (A/E 0.92), 703.26 units staked, -38.92 units won (-5.5% at the card's units, -6.7% flat),
-21.12 at the best first price of three. The rule at TAB's open has made three bets, Black Boss 13 Dec -1.59, Scott
Enigma 17 Dec +4.18 and Big Darryl 18 Dec -0.74, +1.85 together; the first two came from markets TAB opened before the
card. The corrected blend so far: 78 bets at 1.1x (20 won, +34.50 units) and 30 at 1.2x (7 won, +12.50), each day as
first scored; Blue Storm's +5.00 and Black Boss's -1.00 at both, and Scott Salish's -1.00, Black Mascara's +1.70 and Ken
Kaneki's -1.00 at 1.1x, are in those totals and came from markets TAB opened before the card.

There is no VIC card for Tuesday 22 Dec: Topaz holds no Victorian race that day (21 Dec's 48 and 23 Dec's 52 either
side of it), so /race/upcoming answered with none and the nightly price stopped on 0 races, harmlessly.

Seven 23 Dec bets on the card as sent, one won: -13.66 units on 15.40 staked. Eureka Mac (Bendigo R6) won at TAB's
first $3.70 less a 35c deduction. Obito (Bendigo R1), still 1.3x the card's blended price at TAB's open, lost. The
corrected blend made seven bets at 1.1x and three at 1.2x; Minter Whirl (Traralgon R2) won at $5.50 at both. Tipsy Tilly
(Bendigo R3) was scratched and refunded. Holly Hook (Traralgon R8) has no result: races 6 to 12 there never got one.

Ten 24 Dec bets on the card as sent, four won: +5.04 units on 28.62 staked. Minds Eye (Sandown R1, $3.70) made +10.80 at
4 units, beside two losers in the same race; Thorkildsen (Sale R6), Trenton's Creed (Shepparton R6) and Zipping Cadel
(Warrnambool R2) also won. Devil Storm (Sale R3), still 1.3x at TAB's open, lost. The corrected blend's five at 1.1x had
one winner, Stilton Sydney (Warrnambool R1), -1.73.

Two 26 Dec bets on the card as sent, one won: +2.99 units on 5.30 staked. Paw Harkonnen (The Meadows R2) won at TAB's
first $2.60 less a 33c deduction for two reserves; Implicit Mikado (Cranbourne R3) lost. The corrected blend had none.

To 26 Dec the card as sent has 336 bets, 333 settled, 122 winners against 132.66 expected (A/E 0.92), 752.58 units
staked and -44.55 won (-5.9%, -7.3% flat). The corrected blend has 90 bets at 1.1x (22 won, +33.27) and 33 at 1.2x (8 won,
+16.00), Holly Hook still open in both.

Results go here as they come in.

## Test 136: 5 units as the most on one dog (26 Dec 2026, gh topaz run 51840523262, `topaz_round98.py` with `ROUND98_CAPS`)

The founder, told the most on one dog was 2.67 units (5% of the bank): "5u should be max". Test 135's kept backtest
(Victoria, Feb 2025 to Aug 2026), a quarter of Kelly as always, with only the cap moved, at TAB's first price:

| sheet | cap | dogs bet | units staked | corrected BSP units | per unit | more than the old cap (SE) | each half | realised units | deepest fall, realised | most staked in a day |
|---|---|---|---|---|---|---|---|---|---|---|
| band | 2.67 | 2,630 | 2,724 | +296.5 | +10.9% | | +191.2, +105.3 | +235.3 | 55.8 | 15.4 |
| band | 3.5 | 2,630 | 2,807 | +321.3 | +11.4% | +24.8 (3.7) | +207.5, +113.8 | +244.7 | 57.4 | 16.4 |
| band | 5 | 2,630 | 2,850 | +340.2 | +11.9% | +43.7 (7.6) | +219.6, +120.6 | +247.9 | 58.7 | 17.7 |
| band | none | 2,630 | 2,857 | +344.1 | +12.0% | +47.6 (8.8) | +223.0, +121.1 | +252.9 | 58.7 | 17.7 |
| small | 2.67 | 2,622 | 2,757 | +293.9 | +10.7% | | +189.6, +104.3 | +225.4 | 55.5 | 15.9 |
| small | 3.5 | 2,622 | 2,847 | +319.2 | +11.2% | +25.3 (3.8) | +206.3, +113.0 | +234.1 | 56.4 | 16.7 |
| small | 5 | 2,622 | 2,895 | +339.2 | +11.7% | +45.3 (7.8) | +219.9, +119.4 | +236.4 | 58.1 | 17.6 |
| small | none | 2,622 | 2,903 | +342.5 | +11.8% | +48.6 (8.6) | +222.2, +120.3 | +240.5 | 57.9 | 17.9 |

- **5 units is better than 2.67**: 5% more staked for 15% more corrected BSP units, in both halves. The dogs the old cap
  held back are the best the sheet has (+27% to +29% a unit).
- **What they really paid is behind that**: the band sheet's 157 capped dogs made +36.6 units on 420 (+8.7%) at the old cap
  and +49.2 on 546 (+9.0%) at 5. So the extra 126 units staked won 12.6 (10%), against 43.7 by corrected BSP.
- Almost nothing is left above 5: the largest quarter-Kelly stake in 19 months was 7.17 units.
- The deepest fall is 3 units longer. A 5-unit dog that loses costs 9.35% of the bank, against 5%.

Live from 26 December's evening pricing (`topaz_best.MAX_UNITS`), on every sheet and paper model that stakes by it. The
small sheet's rounding could add up to 5.1 units; it is held to 5.

## Test 137: how fast BetMatic got the bets on, and whether the small sheet worked (26 Dec 2026, `betmatic/gh_taken.py --logs all`, gh taken run 51852964862)

Founder: "can you do an audit of the times of how Betmatic got our bet on, and if it worked the sheet". The first live
morning of the small sheet: 170 orders, 24 races, 60 dogs, sent at 6:05am. The bot's own log was read for every order.

| what | time |
|---|---|
| BetMatic hands a race to the bot, before TAB prices it | 21 to 51 seconds, middle race 38 |
| the bot asks TAB for the price while it waits | about once a second, every order at once |
| the first order acted on, after the price appears | 0 to 1 second, 4 in one race (the race before it was still going) |
| each order after it | 0.6 seconds |
| the last order of a race | middle race 4 seconds, slowest 8 |
| TAB's receipt, after the bet goes in | 1 to 2 seconds |

- **The bot was in place before TAB in every race, and all 170 orders were worked.** 135 were acted on within three
  seconds of the price and 161 within five.
- **The sheet made the right call on 58 of 60 dogs.** Four were bet, in six orders, each at the price first seen. I'm
  Fabulous (Cranbourne R5) was $3.60 when the bot looked and $2.50 when the bet reached TAB in the same second, under our
  minimum, so it was refused. Yale Dean (The Meadows R12) was $4.40, where the band sheet had 0.44 units and the
  small sheet's first order starts higher: the small sheet's known cost, seen once.
- **An order gets one go.** Once TAB answers under the minimum the order is finished; a price that comes back is not taken.
  (`max_attempts` does not cover the wait for a price either, as first written here: see Test 138.)
- **Betwatch is not a clock for this.** Its first price came before the bot saw one in 8 races, by up to 25 seconds, and after it in 16,
  by up to 86. The bot's first price was the feed's first on 41 of 60 dogs, higher on some and lower on others.
- **Test 135 assumed a much slower bot** (8 to 12 seconds to the first order, 0.4 to 1.6 for each one after). At the speed
  measured here, 0 or 1 second and 0.55 for each order after (gh topaz run 51853688048, the same 19 months, the cap it was
  first run at):

  | sheet | orders a race | corrected BSP units | realised units | dogs with more on than asked |
  |---|---|---|---|---|
  | band | 28 | +305.4 | +235.6 | 44 |
  | small, as built | 8 | +287.2 | +228.0 | 0 |

  The small sheet gives up 18.2 units (SE 7.5), 6%, about one a month; realised results are level. The band sheet's extra comes
  from its lower bands catching a price that drops in the first seconds, as Yale Dean's would have.
## Test 138: 989 orders waiting, scratched dogs, and how often an order should try again (27 Dec 2026, `betmatic/gh_taken.py --logs all`, gh taken run 52015207578, gh topaz run 52016300756)

Sunday 27 December was the first morning with later days' orders waiting as well: 989 sent at 3am, 257 of them for the day's
42 races. Founder: "Yeah as long as this doesn't slow orders". The bot's own log, every order, against 26 December's 170:

| | 26 Dec, 5 to 170 waiting | 27 Dec, 733 to 989 waiting |
|---|---|---|
| BetMatic hands a race to the bot | middle race 5 seconds, slowest 7 | 6, slowest 8 |
| TAB's price, after BetMatic fires the race | 22 to 52 seconds | 12 to 51 |
| acted on within 3 seconds of the price | 85% of orders | 85% |
| within 5 seconds | 96% | 98% |

Three Sale races (27 orders) are not in the last two rows: they were held up, as below, and the price was already there.

- **The waiting orders did not slow a bet.** The bot was in place before the price every time it was free. The extra second
  does not follow the number waiting: Healesville (916 to 989) took 6 to 8, Mount Gambier (856 to 908) 3 to 5, Sale (796 to
  851) 6 to 7, Gawler (733 to 789) 3 to 6.
- **Orders that keep trying did.** An order that TAB answers "scratched", or "over the notification odds", is put back and
  tried again up to `max_attempts` times, and each try takes the one shared session. Four orders on one scratched dog were tried
  240 times over three minutes (Mount Gambier R4): the race's one other order waited 73 seconds after the price. One order over its
  ceiling was tried 60 times over 95 seconds (Sale R3): Sale R8's orders were looked at 75 seconds after they arrived. The wait
  for a price uses no tries at all (up to 42 looks inside the first). No bet of the two days needed a second try.
- **Why orders were on a scratched dog.** GRV's record of an SA race does not mark a scratched dog; Victoria's does. Six
  dogs scratched at 4:21pm on Saturday were priced as runners at 10:40pm, in five races, so every other dog there was priced
  against dogs that were not running: too long, so bets could be missed, not made wrongly. In one of the five (Mount Gambier R5)
  a reserve had the scratched dog's box and was not on the card, so the SA and new-blend paper watches could not price that race.

What changed:

1. **SA, WA and Tasmania's cards drop the dogs Betwatch has scratched** (`feed_scratched`), matched by their dogs' names
   within the race; a waiting reserve takes the box, as in Victoria. Betwatch lists a race once a bookmaker has priced it, so
   the night before it covers part of a card (28 of Sunday's 46 races). Checked on Sunday's SA card at
   9:14am: 7 dogs in 6 races, none of them marked by GRV.
2. **The 3am send leaves out orders on scratched dogs** (`betmatic/open_now.py`), whatever the card said.
3. **8 tries for the dogs' orders, not 60.** What the later tries are worth, for an order over its ceiling waiting for the
   price to come down (the live small sheet, 19 months of prices by the second, first look 1 second after the price, 0.55 for
   each order after it):

   | keeps looking for | corrected BSP units | against 60 seconds (SE) |
   |---|---|---|
   | 60 seconds | +287.2 | |
   | 15 | +287.8 | +0.6 (0.4) |
   | 8 | +286.6 | -0.6 (1.3) |
   | 5 or less | +281.1 | -6.2 (4.9) |

   Eight orders in 19 months were ever bet by waiting. Eight tries is about 11 seconds.

A dog scratched after the send still has its orders: they now cost about 11 seconds each instead of 90. `gh-betmatic-sheet.yml`
action=cancel-scratched (`betmatic/out_orders.py`) takes only those orders out, for a day and the days after it, before TAB
prices their race. It is run by hand, and for real only on the founder's word.


## Test 139: the price TAB gives at the open is not the one it shows (27 Dec 2026, `topaz_round99.py`, gh topaz runs 52104452010 and 52106921931, `betmatic/gh_taken.py --logs all`)

The bot's own log for 26 and 27 December. It looked at a dog, saw a price, placed the bet in the same second, and TAB answered
"odds changed to" another one. Sixteen dogs got as far as a bet:

| | dogs |
|---|---|
| TAB gave the price it showed | 5 |
| gave less | 8 (8% to 31% less) |
| gave more | 3 (3% to 10% more) |
| so refused, under our minimum | 4 |

Over the 16 the price given was 0.92 of the price shown. TAB's prices in Betwatch say why: the price given is the one the feed shows
**30 to 40 seconds later**. TAB's display, and every feed read from it, is that far behind the price TAB bets at. Every backtest and
paper bet here has been paid the first price shown.

**How often it matters has changed.** Victoria, every runner under $15 at the first price, the share still at that price 40 seconds
on: 93% to 99% through 2025, 98% to 100% from May to October 2026, **88% in November and 77% in December**
(to the 26th). The earlier low months are April 2024 (86%) and April 2026 (82%).

**The paper bets since 20 November**, those found in the feed (404 of the three models'; 27 December not yet in it), re-marked at
the price 40 seconds after TAB's first, taking every bet:

| | bets | at the price shown | 40 seconds on |
|---|---|---|---|
| open model | 126 | +30.2 units, +23.4% | +20.2, +15.7% |
| band sheet | 207 | +55.8, +25.6% | +33.8, +15.5% |
| corrected blend | 71 | +16.3, +23.0% | +6.0, +8.4% |
| all three | 404 | +102.3, +24.5% | +60.0, +14.4% |

**The sheets on Test 135's 19 months** (first look 1 second after the price, 0.55 for each order after it), an order let in on the
price shown and paid the later one, refused outside its range:

| sheet | feed behind by | dogs bet | corrected BSP units | per unit | realised units |
|---|---|---|---|---|---|
| small (live) | nothing | 2,590 | +286.6 | +10.5% | +228.4 |
| small (live) | 40 seconds | 2,528 | +242.6 | +9.1% | +197.6 |
| band | nothing | 2,598 | +288.9 | +10.7% | +238.7 |
| band | 40 seconds | 2,477 | +232.8 | +9.1% | +224.2 |

On only the dogs whose price had moved by then, which is what December looks like: the small sheet gets on 82 of 138 (+15.6% a unit,
+33.1% at the price shown) and the band sheet on 34 (+12.9%).

- **The live edge is smaller than the paper said, and still there**: about a seventh of the units in the quiet 19 months, more in a
  month that moves like this one.
- **The live small sheet is the right one of the two for this.** Its orders are open upwards, so a price that moves inside the range is
  still bet; a band sheet's order is refused as soon as the price leaves its band.
- **No bet goes on under our minimum**: BetMatic checks TAB's answer against it, and refused four of the sixteen.
- Test 137 said each of 26 December's bets was struck at the price first seen. One was not (shown $7, given $7.50).

From 28 December each settled paper bet also carries `tab_given` (the feed's price 40 seconds after the dog's first) and the result at it
(`topaz_morning.add_given`), beside the record at the price shown. The models' bets and the band sheet are paid whatever TAB gave, with a
count of those under their minimum; the small sheet, which is what BetMatic holds, takes or refuses each of its orders by its own range. A
dog's lower order still goes on when its higher one is refused: on 27 December TAB gave four of South Australia's five dogs less than
their highest order asked, and all five went on.

## Test 140: a meeting GRV has put nothing out for (28 Dec 2026, gh topaz runs 52168112397 and 52168127683, `topaz_prize_sheet.py` with `BLANK=grv`)

Ballarat's 14 races on Monday 28 December had no live orders: GRV had no price, rating, tip or comment out for them by 7am, and TAB
opened them at 7:24am. A race with no GRV price is left off the card. What would betting such a meeting without them earn? As Test 134,
with GRV's rating blank too: today's model with all of it missing, and a model fitted without any of it from the start. Victoria,
February 2025 to August 2026, at TAB's first price shown; its own fit, so "as now" is a little off Test 134's row.

| band sheet, all 19 months | bets | units staked | corrected BSP per unit | corrected BSP units | realised units |
|---|---|---|---|---|---|
| as now, GRV's figures in | 2,678 | 2,768 | +10.4% | +288.2 | +245.6 |
| a model that never had them | 2,694 | 2,898 | +7.1% | +205.4 | +222.1 |
| today's model, all left blank | 2,435 | 1,918 | +6.9% | +133.1 | +137.1 |

| open model, all 19 months | bets | units staked | corrected BSP per unit | corrected BSP units | realised units |
|---|---|---|---|---|---|
| as now, GRV's figures in | 2,224 | 2,216 | +13.9% | +308.3 | +207.1 |
| a model that never had them | 1,952 | 2,014 | +11.6% | +234.1 | +228.0 |
| today's model, all left blank | 1,888 | 1,472 | +12.1% | +178.6 | +183.2 |

- **It still pays, a third less a unit,** in both halves (band sheet, blank: +6.8% and +7.2%; never had them: +7.3% and +6.8%).
- **It almost never happens.** From 20 November to 28 December the nightly card priced 1,451 of the 1,470 races drawn: Ballarat's 14
  and five single races are all it missed.
- **So it is worth very little:** the 205.4 units come from about 12,500 races, 0.23 of a unit for a 14-race meeting, and 0.15 with
  today's model blank, before the price TAB gives falls short of the one it shows (Test 139).
- **Nothing live changes.** A second model would need its own weekly fit for about one meeting in six weeks. Look again if GRV starts
  leaving meetings out regularly.

## Test 141: how the stakes are shared out (28 Dec 2026, gh topaz runs 52191591858 and 52193599097, `topaz_round100.py`; gh open brief run 52216684142, `stake_check.py`)

The founder sent the thoroughbred model's staking and orders document. Each part of it the dogs had not tried was put on the live small
sheet: who is bet never changes and at most 5 units go on a dog. The shapes stake the same total before the sheet's rounding (doubling and 35% of
Kelly stake more). Victoria,
February 2025 to August 2026, paid the price shown 40 seconds after the first (Test 139). The fall is the deepest of the realised units.

| small sheet, Victoria | dogs | units staked | corrected BSP units | per unit | more than live (SE) | realised units | deepest fall |
|---|---|---|---|---|---|---|---|
| **live: a quarter of Kelly** | 2,528 | 2,782 | +277.2 | +10.0% | | +206.1 | 60.9 |
| the thoroughbreds' square root | 2,534 | 2,772 | +266.0 | +9.6% | -11.2 (3.4) | +206.8 | 59.3 |
| our chance pulled to the market | 2,185 | 2,754 | +284.6 | +10.3% | +7.3 (6.1) | +260.9 | 63.9 |
| doubled when TAB opens at 1.3 times our price | 2,521 | 3,233 | +381.5 | +11.8% | +104.3 (16.8) | +302.3 | 78.4 |
| 35% of Kelly | 2,528 | 3,843 | +373.0 | +9.7% | +95.8 (11.0) | +293.3 | 82.2 |
| one ceiling for all of a dog's orders | 2,528 | 2,784 | +279.5 | +10.0% | +2.3 (2.0) | +203.8 | 61.2 |
| edge to the power 1.25 | 2,411 | 2,702 | +321.6 | +11.9% | +44.3 (8.7) | +254.8 | 69.4 |
| edge to the power 1.5 | 2,180 | 2,606 | +362.9 | +13.9% | +85.7 (16.7) | +292.5 | 79.6 |
| edge to the power 2 | 1,850 | 2,535 | +441.4 | +17.4% | +164.1 (33.7) | +414.3 | 88.9 |
| edge to the power 2.5 | 1,728 | 2,560 | +486.2 | +19.0% | +209.0 (39.4) | +492.7 | 105.6 |

"Edge to the power n" stakes edge^n / (price - 1), scaled to the same total: Kelly is n = 1, and a higher n moves money from the small edges
to the big ones. It pays because the edges are real nearly in proportion (corrected BSP against the edge claimed, at the first price):

| our edge | bets | claimed | corrected BSP's |
|---|---|---|---|
| up to 5% | 134 | +4.1% | +1.6% |
| 5% to 10% | 677 | +7.5% | +4.0% |
| 10% to 15% | 491 | +12.3% | +5.6% |
| 15% to 20% | 298 | +17.3% | +11.0% |
| 20% to 30% | 327 | +24.3% | +14.6% |
| over 30% | 340 | +48.2% | +29.5% |

**The check on races not used to choose it.** The scales were fitted on Victoria, the power 1.5 was written down as the choice (commit of
28 December, before the run), and both were used as they stood on South Australia, Western Australia and Tasmania: 1,618 bets of the open
model at TAB's first price, single stakes and not the sheet's orders, so the levels sit above the live sheet's and only the gaps matter.

| SA, WA and Tasmania | units staked | corrected BSP units | per unit | more a unit than live (SE) | each half | realised units | deepest fall |
|---|---|---|---|---|---|---|---|
| live: a quarter of Kelly | 2,183 | +320.8 | +14.7% | | | +407.4 | 27.3 |
| **power 1.5, the choice** | 1,954 | +395.8 | +20.3% | **+5.6% (1.2%)** | +3.9%, +8.0% | +485.5 | 26.3 |
| power 2 | 1,758 | +441.8 | +25.1% | +10.4% (2.2%) | +7.9%, +14.1% | +530.0 | 23.6 |
| power 2.5 | 1,607 | +464.0 | +28.9% | +14.2% (3.0%) | +11.4%, +18.1% | +563.4 | 31.1 |

- **It passed,** in both halves and in each of the three states. Tasmania is 101 bets.
- **The thoroughbreds' formula is a little worse here,** in both halves: it spreads money more evenly and the dogs' big edges deserve more.
- **Doubling and 35% of Kelly earn more by staking more.** The powers earn more on the same money or less.
- **The growth of a bank whose unit moves with it is best near 1.75.** The founder stakes a fixed $50, where the profit and the deepest fall
  are what count: power 2 has about 80% of what 2.5 adds, with a shallower fall in both sets.
- **What it cannot say:** the powers were picked from many versions on Victoria, whose own gains are therefore flattered, and nothing here
  knows whether TAB takes a bigger bet at the open. The most on a dog stays 5 units.
- **LIVE from the races of 29 December 2026** (founder, 28 December: "Yep do it"): the small sheet stakes 1.21 x edge^2 / (price - 1) of the
  bank, at most 5 units on a dog (`topaz_sheet.LEAN`, gh topaz run 52217249027). That constant stakes a quarter of Kelly's total on Victoria, and
  gives the power 2 row above. The band sheet, on paper, stays at a quarter of Kelly, so the two can be compared.

| small sheet, Victoria, 40 seconds after the first price | dogs at 5 units | at 3 or more | at 1 or more | under half a unit | orders a race |
|---|---|---|---|---|---|
| a quarter of Kelly | 8 (0%) | 108 (4%) | 1,078 (42%) | 291 (11%) | 7.2 |
| edge squared, 1.21 | 82 (4%) | 227 (12%) | 862 (46%) | 434 (23%) | 7.3 |

A bigger constant earns more by staking more, with a deeper fall: 1.4 made +479.6 on 2,906 units with a fall of 101.4, 1.6 +512.0 on 3,283 with
107.4.

**If TAB limits what a dog may win** (gh topaz run 52254331023). On 28 December, by hand and the evening before the race, TAB took $75 of about
$140 at $15: a win of $1,050. One bet does not prove a limit. The same orders, 40 seconds after the first price, each dog cut to the limit:

| the most a dog may win, at $50 a unit | a quarter of Kelly | edge squared, 1.21 | more than a quarter of Kelly (SE) | its deepest fall |
|---|---|---|---|---|
| no limit | +277.2 | +442.2 | +165.0 (34.1) | 88.9 |
| $1,500 | +277.0 | +404.3 | +127.3 | 79.8 |
| **$1,000** | +275.1 | +372.8 | +97.7 | 75.4 |
| $500 | +256.7 | +299.3 | +42.6 | 64.1 |

The new stakes stay ahead at every limit. This assumes TAB takes the part of a bet it allows. If it turns a big order down whole, more is lost, and
a dog's stake being spread over up to four orders is the only cushion. The powers were chosen on these races, so the levels are flattered.
