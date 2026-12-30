# Harness Phase 1: data sources (25 Oct 2026)

> **Read this first (22 Dec 2026, Test 20). The opening-price profits in Tests 9 to 19 are mostly not real.** They used the
> final field with TAB's first prices. When a horse TAB had priced was scratched later, the rest looked generous, and a real
> bet on them would have carried a deduction. 214 of 2026's 272 picks were in such races. Made as they could have been made at
> the open, with deductions: 71 bets, +9.4% (95% range -33% to +51%), about +$660 at $100 a bet, not +$6,650. No edge is
> proven. The log-loss results (sectionals, form) stand: in the 10,427 races with no later scratching, ours beats TAB's first
> price 1.6932 to 1.7156.

Follows docs/HARNESS_MODEL_BRIEF.md, Phase 1. Founder's call the same day: harness now, not after greyhounds.

## How this was checked, and what is not yet checked

The Claude cloud session's network refuses harness.org.au, thetrots.com.au, historicdata.betfair.com, betfair.com.au,
the Betfair data scientists site and betmatic.app. Everything below came from search results. **No provider's terms
have been read from the page itself yet.** The `fk read terms` workflow fetches a page as text into the run log from
GitHub's runners, which can reach those hosts; terms are read that way before anything is downloaded.

## Sources

| Source | Holds | Back to | Access | Terms (as found) | Cost |
|---|---|---|---|---|---|
| harness.org.au (the shared national site of HRA, the state bodies and the clubs; RISE runs it) | Fields, form, results, every state | Long-run | Web pages | Legacy terms: no copying or re-transmitting "except with express approval". Current terms unread. **Not downloadable without approval.** | Free to view |
| RISE Racing (harness industry data and systems company) | "Commercial API"; PJ Data refers bulk historic sectionals to RISE since Nov 2022 | Unknown (PJ Data sectionals from 2015) | Ask: siteadmin@riseracing.com | Not published | Not published |
| HRV | Victorian fields; its race-fields licence is for wagering service providers | - | Via RISE / harness.org.au | WSP business use only | WSP fees |
| HRNSW and other states | HRNSW sectional PDFs per meeting: gross time, mile rate, lead time, four quarters, position and width at 800m and 400m | Seen Apr 2024 to Feb 2026 | PDFs | Unread | Free |
| Betfair Hub CSVs | ANZ harness, per runner: BSP, win/place result, WAPs, LTP, pre-play and in-play max/min matched, best prices at the scheduled off; harness model-results files too | Yearly 2020-2025, monthly 2026 | Free, no login | Unread | Free |
| Betfair historic data (Advanced/Pro) | Full exchange stream, timestamped from market creation | AU from Oct 2016 | Paid download; Betfair asks ANZ customers to contact them first | Unread | Not confirmed |
| PuntersEdge | Per bookmaker: first price after the open, last pre-jump price, finish | 4 Aug 2026 only; price paths kept 45 days | API | Personal on Free/Hobby/Standard; commercial from Business | Business $99/mo, Platform $199/mo |
| BetMatic (ours) | TAB's price from our own bot; odds request accepts code "Harness" | From when we record | WebSocket (enabled 18 Oct) | Our account | Already paid |
| FormFav | Harness form and results (their analysis, not the official feed) | Unknown | API, Pro, 7-day trial | Not found | Not found |
| Form King, Punting Form | Thoroughbreds only (Form King raceType Flat/Hurdle; Punting Form per a competitor's page) | - | - | - | - |

## Findings

1. **No historical timestamped opening price per runner exists in any source found.** PuntersEdge has about 12 weeks
   from 4 Aug 2026. Betfair Pro has a timestamped exchange open from 2016, but harness exchange markets open thin, so
   that open needs measuring before it is trusted, and it is not the bookmaker open the gallops edge was found at.
2. So the open is recorded forward: `betmatic/harness_open_watch.py` (workflow `fk harness opens`). The gallops README
   already found back-filled opens differ from live ones (+41.9% back-filled, -11.6% live), so a recorded open is the
   honest quantity anyway.
3. Licensed form, results and sectionals mean RISE. Emailed 25 Oct 2026 (personal betting only; nothing published or
   shared). That promise covers anything derived from RISE data: no harness tips or cards while it stands.
4. BSP history is free (Betfair Hub, 2020 on), subject to the terms read.

## The recorder: what it stores and what it cannot say

Per race (data/harness_opens/YYYY-MM-DD.json): `last_empty_at` (last poll with no market) and `opened_at` (first poll
with prices), so the open happened between them; per runner per bookmaker, the first win and place price and when.
`open_seen_on_first_poll` true means the market was already up when we first looked: those prices may have moved, so
those races are left out of any open-price test. Gaps between runs widen the bracket, and the bracket says so.

## Open questions

- Does BetMatic's schedule carry harness under code "Harness", and is the bot's TAB session answering for it? The first
  run says (it stops with the codes it saw if not).
- When does TAB open harness markets? Measured by the recorder.
- Where it runs long-term: continuous recording is about 1,440 Actions minutes a day. That is free while this repository
  is public and roughly US$300+ a month if it is made private, so the founder's always-on machine may be the place.

## Test 1: Betfair's free ANZ harness files (25 Oct 2026, `fk harness betfair`, research/harness/profile_betfair.py)

Terms: read through `fk read terms` from the data listing page itself. Its only condition on downloading is a
disclaimer (no warranty as to accuracy or completeness; use at your own risk). Downloaded fresh on each run from
Betfair; nothing mirrored or committed. harness.org.au's terms page answered 403 to GitHub's runner too (it blocks
automated clients), and historicdata.betfair.com did the same; neither was pushed past.

What the files hold: 15 files (yearly zips 2020-2025, monthly CSVs Jan-Sep 2026), 41 columns, the same in every file.

| | |
|---|---|
| Runner rows | 1,043,222 as published; 1,025,126 after removing 18,096 duplicates |
| Win markets (races) | 112,242, Jan 2020 to Sep 2026, every month present (1,100 to 1,600 races a month) |
| By state | NSW 26,834, VIC 24,950, QLD 18,078, NZ 15,569, WA 14,406, SA 6,838, TAS 4,817, ACT 750 |
| By gait | Pace 96,332, Trot 15,870 (a few dozen races carry a class word in the gait field instead) |
| Win BSP present | 84.4% of rows overall; 77% to 98% by month, about 80% to 87% since 2022 |
| Place BSP present | 62.7% of rows |
| Tracks | 125; Albion Park, Redcliffe, Gloucester Park, Menangle and Melton carry the most |

Columns, all one row per runner per race: meeting date, scheduled and actual off time, track, state, race number,
distance, gait (RACE_TYPE), win and place market ids and the win market name (e.g. "R1 2138m Trot S"), selection id,
TAB number, name, win and place result, win and place BSP and BSP volume, pre-play max/min/last/weighted-average price
and volume, in-play the same, best back and lay at the scheduled off and the book percentages there.

What they do NOT hold: any timestamped early price (the earliest prices are pre-play extremes and averages over the
whole pre-play period, with no time on them), driver, trainer, barrier draw (TAB_NUMBER is the saddlecloth, which in
harness usually follows the draw but is not guaranteed to), start type stated as such (the trailing letter in the
market name may encode it: not yet checked), margins, mile rate, sectionals, or whether a horse broke.

Data quality: several 2021 and 2022 monthly files (Jan-Apr 2021, Jul-Sep 2021, Jan-Mar 2022, Jul-Aug 2022, Oct-Nov 2022)
carry exactly the row count of a neighbouring file and start days before their own month, i.e. they overlap. Removing
duplicate (market, selection) pairs leaves every month at a normal size, but a file with an identical row count to its
neighbour may also be missing rows of its own month; spot-check a few days against another source before trusting
2021-22 month by month. Two of the first profile's errors were mine and are fixed: the meeting date is written day
first (1/12/2020 is 1 December), and coverage was first counted on place BSP instead of win BSP.

Use: BSP history for the Phase 2 scoring (KL to BSP, winner log loss) and the BSP lay test, across about 96,700
Australian races. Not usable for the open-price edge, which still needs the recorder.

## Test 2: how sharp is BSP for harness? (25 Oct 2026, research/harness/t_bsp_sharp.py, `fk harness betfair`)

Founder's question. Betfair's free files, Jan 2020 to Sep 2026, duplicates removed. A race counts when at least four
runners carry a BSP above $1, there is exactly one winner, and the winner has a BSP: 96,209 Australian harness races,
863,818 runners. Thoroughbreds (Betfair's ANZ files, Jan 2024 to Sep 2026, 46,596 Australian races) run the same way as
the yardstick. NZ harness is left out: only 48 NZ races carry a usable BSP.

Calibration: wins against what BSP says (expected = sum of 1/BSP), back ROI flat 1 unit at BSP, BEFORE commission.

| BSP band | harness runners | harness A/E | harness back ROI | gallops A/E | gallops back ROI |
|---|---|---|---|---|---|
| $1-$2 | 27,081 | 1.000 | -0.0% | 1.001 | -0.0% |
| $2-$3 | 39,738 | 1.005 | +0.7% | 0.998 | -0.1% |
| $3-$4 | 43,293 | 1.003 | +0.3% | 1.011 | +1.1% |
| $4-$6 | 76,276 | 1.000 | +0.1% | 1.003 | +0.3% |
| $6-$8 | 61,634 | 0.996 | -0.5% | 0.984 | -1.5% |
| $8-$11 | 75,864 | 1.007 | +0.5% | 0.988 | -1.0% |
| $11-$16 | 88,498 | 0.996 | -0.5% | 0.991 | -1.0% |
| $16-$21 | 60,093 | 0.993 | -0.6% | 0.990 | -0.9% |
| $21-$31 | 80,667 | 0.966 | -3.5% | 1.005 | +0.5% |
| $31-$51 | 87,888 | 0.974 | -2.5% | 0.931 | -6.5% |
| $51+ | 222,751 | 0.985 | -0.0% | 0.980 | -7.3% |
| all | 863,818 | 0.999 | -0.6% | 0.996 | -2.5% |

Winner log loss, each price renormalised per race (lower = sharper), on the races where all three exist:

| | harness (96,052 races) | gallops (46,575 races) |
|---|---|---|
| BSP | 1.5716 | 1.7651 |
| pre-play weighted average price | 1.5762 | 1.7700 |
| best back at the scheduled off | 1.5813 | 1.7698 |
| BSP's gain over the pre-play WAP | 0.0046 | 0.0049 |

The two codes' log losses are not comparable with each other (harness fields are smaller and more favourite-heavy:
27,081 harness runners went off under $2 against 5,936 gallopers); the gain from pre-play to BSP is, and it is the same.

Stability, harness: A/E overall 0.993 to 1.004 in every year 2020-2026; 0.995 to 1.006 in every state; 0.997 and 1.001
in the two date halves; BSP's log loss beats the pre-play WAP's in every year, state, volume tercile and half. The only
leans: runners from $21 to $51 win 3% fewer than BSP says in both halves combined (A/E 0.966 and 0.974), and in the
lowest-volume third of races runners under $4 win 2.4% more than BSP says (A/E 1.024).

What it says:
1. Harness BSP is as sharp as gallops BSP: within half a percent of fair in every band up to $21, overall 0.6% under
   fair before commission. Backing at BSP is a zero-edge bet before commission and a loser after it, as it is in gallops.
2. The $21-$51 lean is worth +2.5% to +3.5% to a BSP layer per $1 of the backer's stake before commission. Commission is
   charged on net winnings and a typical exchange rate (5% or more) is larger than that, so it is not an edge by itself;
   it is a place for the model-disagreement lay rule (ours/BSP >= 1.6) to start looking, nothing more.
3. BSP is the sharpest price Betfair records, better than anything pre-play, so it is the right yardstick for Phase 2:
   a harness model is good when it gets close to BSP, and useful only where it is close AND a softer price exists
   earlier, which brings it back to the opening price the recorder is collecting.
4. Calibration on average is not the same as unbeatable runner by runner: these tables say the market has no bias by
   price band, not that a model cannot find the runners it has wrong. That needs form data (RISE).

## Test 3: a price from the market's own history of each horse, scored against BSP (25 Oct 2026, hx_model.py)

Founder: build on what we have while RISE is asked. Inputs, all from races that started BEFORE this one in Betfair's
files: the horse's last three BSP chances and its five-run mean, runs, days since, wins and places, wins against what
BSP expected, last start's BSP rank and in-running low, changes of distance, track and gait; plus the field (track,
state, distance, gait, TAB number, field size, the market name's last word). No current-race price. Scratchings excluded
from history. Trees (LightGBM, 289 rounds by early stopping) and a logistic regression; the validation months chose
the trees alone. Train 64,799 races to 30 Jun 2024; validation 7,299 (Jul-Dec 2024); holdout 24,111 (Jan 2025 to Sep
2026), split at 15 Nov 2025.

| price | winner log loss, 1st half | 2nd half | KL to BSP, 1st half | 2nd half |
|---|---|---|---|---|
| equal chances | 2.1901 | 2.1832 | 0.5826 | 0.6089 |
| market-history model | 2.1017 | 2.1026 | 0.4934 | 0.5185 |
| pre-play WAP | 1.5942 | 1.5794 | 0.0084 | 0.0107 |
| BSP | 1.5897 | 1.5692 | 0 | 0 |

By month the model closes 10% to 16% of the distance from equal chances to BSP (every month, no trend). Biggest inputs
by gain: track 18.9%, mean of the last five BSP chances 13.5%, last start's BSP rank 10.9%, field 7.9%, last BSP chance
7.7%, days since 5.9%, TAB number 3.7%.

Verdict: market history alone is nowhere near BSP. For scale, the gallops model with full Form King form sat at KL
0.08-0.09 against an opening market at 0.14; this sits at 0.49-0.52. A horse's past prices say who the market rated,
not why, and in harness the why (driver, draw, how the race will be run, the horse's actual times) is the price. The
pipeline (point-in-time history, cut-off, halves, KL by month) is built and is where RISE's form drops in.

## Test 4: betting angles at BSP, both halves, 8% commission (25 Oct 2026, hx_angles.py)

82,587 Australian races, Jan 2021 to Sep 2026 (2020 builds the history), split at 15 Nov 2023. Every angle is a back or
a lay at BSP because BSP is the only price the files carry. Each table also shows the back ROI without the group's ten
biggest wins. Full tables are in the run's step summary (`fk harness betfair`, run 40177753707).

Held in both halves after commission: one.

| angle | half | bets | wins | A/E | lay ROI after 8% |
|---|---|---|---|---|---|
| TAB 1 pacers under $4 (lay) | 2021-Nov 2023 | 7,232 | 2,991 | 0.932 | +3.2% |
| | Nov 2023-Sep 2026 | 6,353 | 2,569 | 0.950 | +0.4% |

The lean behind it is the clearest in the set: TAB 1 pacers as a whole win 4.4% and 7.1% less than BSP says (A/E 0.956
and 0.929 on 35,654 and 34,164 runners), and TAB 2 and TAB 1-2 in fields of 10+ lean the same way (A/E 0.92-0.97). The
market overrates the inside draw in pacers. After an 8% commission the lay is close to break-even (+1.8% across both
halves), so whether it pays depends on the commission actually charged; at 5% it would be about +3.5% (the 3 points saved apply only to the 59% of lays that win). Not a bet yet: one
lean that survives about thirty angles tried is what chance alone would also produce now and then, so it needs a
forward test on races after September 2026 before it is believed.

Did not hold (selected): favourites (A/E 0.998/1.008, lose 3-5% after commission either side); favourites in
low-volume races (A/E 1.009/1.033, still -1.3% to -4.1% backed); $21-$51 lay (-7.1%, -2.5%); first up, backed up,
beaten favourite, unlucky last start (traded $1.50 or less and lost), surprise last-start winners, gait switchers, horses
that beat BSP before: all within commission of zero in at least one half.

Model-disagreement angles (Test 3's model on its holdout): the only group positive in both halves, runners the model
rates at 0.625x BSP or less at $15-$30 BACKED, is 86 and 61 bets with 8 and 6 winners, and minus its ten biggest wins it
is -100%: noise. Runners the model rates at 2x BSP or more win less than BSP says (A/E 0.933, 0.921): BSP is right about
them and the model is wrong, as expected of a model this far from BSP.

Place market (63,333 races after cleaning; 1,764 dropped for infinite or absurd place BSPs or a placed count that does
not match the places paid): every band from $1 to $50 is within commission of zero. Place BSPs of $50 and up show A/E
2.59 and 1.16 and +444%/+41% backed, but minus the ten biggest wins the second half is -1.9%, and a place BSP above $50
is set by almost no money: a real bet there moves the price it is settled at. Read as illiquid prices, not an edge. The
first run of this test reported two place "edges" before the cleaning; both came from infinite place BSPs in Betfair's
files.

## Test 5: the opening-price recorder's first run (25 Oct 2026, `fk harness opens` run 40176208641)

Ran 7:20pm to 12:51am Sydney time on Sunday 25 Oct, every race in BetMatic's "Harness" schedule starting within 36
hours: 124 races at 13 venues. BetMatic's harness schedule is not only Australian: it carried French (Enghien, Salon de
Provence, Le Croise Laroche), North American (Woodbine, Flamboro Downs, Northfield Park, Yonkers) and New Zealand
(Ashburton) meetings beside Redcliffe, Dubbo, Globe Derby, Pinjarra and Hamilton.

| | |
|---|---|
| Requests answered | 10,820 (median 106 per race; a race stops being asked once it starts or every runner is priced) |
| Requests unanswered within 20 s | 162 (1.5% of 10,982); the WebSocket reconnected on its own |
| Races already open at our first look | 17 (Redcliffe's evening card, Ashburton's next-day card) |
| Races that opened while watched | 8, all French (Salon de Provence, Enghien) |
| Races still not open when the run ended | 99, including every Australian Monday meeting (Dubbo, Globe Derby, Pinjarra) |
| Bracket on the 8 opens (opened_at minus last_empty_at) | median 3.2 min, range 2.3 to 5.9 min |
| When those 8 opened | 20 to 40 minutes before the start |
| Bookmakers seen | TAB and Sportsbet (the bot's two sessions); on Salon R4 Sportsbet priced 2 min before TAB, otherwise together |

What it says:
1. The recorder works: answers come back, are paired to the right race, and an open is timed to about three minutes.
   The bracket is the length of one pass over every watched race, so watching fewer races narrows it.
2. No Australian open was caught. Tonight's Redcliffe card was already up at 7:20pm, and Monday's Australian meetings
   were still not up at 12:51am, so Australian harness markets open some time between 1am and the evening of race day
   at the latest; the next run has to cover the morning.
3. Overseas races are a third of the schedule and slow every pass: filter to Australian venues.
4. Done 26 Oct (founder OK): an Australian-venue filter (config/harness_au_tracks.txt), races more than 6 hours out asked every 10 minutes instead of 2, and the workflow scheduled four times a day (about 5am, 10:30am,
   4pm and 9:30pm Sydney, 5.5 hours each), which covers about 22 hours a day with half-hour gaps. Free while the
   repository is public.

## Test 5b: the recorder's second run, Monday morning (26 Oct 2026, run 40245645282, cancelled at 2:16pm)

Australian venues only, lighter polling. Cancelled at 2:16pm Sydney by us (founder: "don't get my TAB limited"); the
record was kept. Monday's four Australian meetings (Dubbo, Globe Derby, Hamilton, Pinjarra: 32 races) were already
priced at the run's first look at 10:38am, by TAB and Sportsbet together, and they had not been at 12:51am, so they
opened between 1am and 10:38am on race day (the bracket, about 9.9 hours, is honest and too wide to use). Tuesday's
42 races were not open by 2:16pm Monday. So Australian harness markets open on the MORNING OF RACE DAY: a recorder
only has to watch race-day mornings, which is a small fraction of the reads of round-the-clock watching. The schedule
is paused until the founder decides how far odds reads through his TAB session may go.

## Test 6: model v2 and v3, and a ranking model (26 Oct 2026, hx_model.py, runs 40262142697 and 40263348982)

Same splits as Test 3 (train to 30 Jun 2024, validation Jul-Dec 2024, holdout 24,111 races 2025-26 in two halves).
v2 adds each horse's market rating per run, log(BSP chance x field), smoothed, best and trend; how it ran against its
price and in running; its rating against today's rivals and its rank in the field; and point-in-time draw records by
track, gait and TAB number. v3 adds its record in the place market (placed minus place-BSP chance, smoothed), its
in-running high last start, the class move (today's rivals against last start's) and its rating at this track and
distance band. A test pins that every input uses earlier races only.

| inputs | LL 1st half | LL 2nd half | KL to BSP 1st half | KL 2nd half | gap to BSP closed |
|---|---|---|---|---|---|
| v1 (Test 3) | 2.1017 | 2.1026 | 0.4934 | 0.5185 | 13.9% |
| v2 | 2.0966 | 2.1017 | 0.4893 | 0.5159 | 14.4% |
| **v3** | **2.0844** | **2.0916** | **0.4776** | **0.5045** | **16.3%** |
| v3 as a ranking model (lambdarank, winner 2, placed 1) | 2.1029 | 2.1065 | 0.4966 | 0.5213 | 13.5% |

v3 is better than v2 in both halves on both measures, and closes 12% to 21% of the gap by month (every month). Its
biggest inputs by gain: rating against today's rivals 16.6%, track 16.0%, field 6.2%, class move 5.9%, rating at this
track 4.7%, draw win rate 4.0%. The ranking objective is worse than the win model on the same inputs; dropped.

## Test 7: Benter's second stage (26 Oct 2026, hx_stage2.py)

Founder: "Are we doing a Benter style model?" Yes in structure: stage 1 (the fundamental model), then stage 2,
log p = a x log(model) + b x log(market), fitted on validation. The market for live bets will be the open; until enough
opens are recorded the pre-play weighted average price (WAP) stands in for it.

| price | LL 1st half | LL 2nd half | KL to BSP 1st half | KL 2nd half |
|---|---|---|---|---|
| v3 model alone | 2.0845 | 2.0918 | 0.4777 | 0.5045 |
| pre-play WAP alone | 1.5942 | 1.5794 | 0.0084 | 0.0107 |
| stage 2: model + WAP (fitted: a = 0.00, b = 1.00) | 1.5942 | 1.5794 | 0.0084 | 0.0107 |
| BSP | 1.5899 | 1.5697 | 0 | 0 |

Same answer with v2 (a = 0.00). The fit gives the model NO weight: a model built from a horse's past Betfair prices
knows nothing the market does not, because those prices are the market's own opinion. Benter's edge came from form the
market had not fully priced; this is the measured case for waiting on RISE's form and sectionals. Stage 1 can still be
made closer to BSP on Betfair data, but no bet should be expected from it until stage 2 gives the model a weight.

## Test 8: Betwatch's driver, trainer, class and TAB prices joined to Betfair (18 Nov 2026, bw_model.py, run 44261848718)

Founder, 18 Nov: "Times and sectionals would be the most important but sure, Option 3": build now from Betwatch (driver,
trainer, class, track condition, TAB's timestamped prices from Nov 2022) joined to Betfair's free files, and add RISE's
times and sectionals when its reseller is available. Betwatch data is for our own use only: it lives in this
repository's Actions cache, the logs print counts and scores, and nothing per runner is committed or uploaded.

**The pull** (run 44209230835, 87 minutes): all 49 months from Nov 2022 to 17 Nov 2026, every month complete. 59,159
races and 533,999 runners not scratched, 1,000 to 1,400 races a month; TAB price changes on 99%+ of runners in every
month.

**The join**, by Betfair market id and selection id only: 99.1% of Betwatch races carry a Betfair win market id. Of the
57,342 Australian Betfair races inside Betwatch's dates, 51,168 joined (89.2%), 460,807 runners (88.9%). Betfair's winner
is also first in Betwatch's results in 50,636 of 50,668 races, and Betwatch's runner number equals Betfair's TAB number
on 100.0% of joined runners. Model races (every starter joined, all with a BSP, one winner, field 4+, from 2023): 48,630,
with a driver on 99.9% of runners, a trainer on 99.8%, a TAB first price on every runner in 99.8% of races.

**The first run is void (runs 44249952697 and 44258812960).** It closed 108% of the gap to BSP, i.e. beat BSP, and
showed +100% ROI at TAB prices, which cannot happen without the result leaking in. It did: driver, trainer and barrier
records were running sums taken row by row in start order, and a key that more than one runner in a race shares then
carried that race's winner into the rows sorted after it. Two keys did this. Betwatch's `barrier` field for harness is
not a barrier draw: it is 0 for most runners (99th percentile 20) and the same for every runner in 95.8% of races,
which reads as a handicap in metres; its record "at this barrier" was the leak's biggest carrier and was the top input.
And a trainer with two runners in one race. Records are now totals over races that STARTED EARLIER only
(bw_data.prior_totals), with a test for both cases; the leak check stays in the script. The draw itself is in the model
through the TAB number, which in Australian harness follows the barrier draw.

**Holdout** (9,804 races, 1 Jan to 31 Oct 2026, never seen in fitting; train 2023 to Jun 2025, validation Jul-Dec 2025):

| price | LL 1st half | LL 2nd half | KL to BSP 1st half | KL 2nd half | gap to BSP closed |
|---|---|---|---|---|---|
| equal chances | 2.1698 | 2.1773 | 0.6071 | 0.6182 | 0% |
| v3, market history only (Tests 3 and 6, refitted on these races) | 2.0794 | 2.0789 | 0.5066 | 0.5082 | 15.4% |
| **v3 + driver, trainer, class, condition (a form price, no price from the race)** | **1.9706** | **1.9739** | **0.4002** | **0.4078** | **32.9%** |
| the same without the barrier field | 1.9723 | 1.9778 | 0.4021 | 0.4088 | 32.4% |
| TAB's first price (median about 9 to 22 hours before the jump) | 1.7120 | 1.7027 | 0.1514 | 0.1475 | 76.2% |
| v3 + people + TAB's first price as an input | 1.6982 | 1.6898 | 0.1399 | 0.1360 | 78.3% |
| **stage 2: log p = 0.20 log(form price) + 1.10 log(TAB first price)** | **1.6963** | **1.6866** | **0.1343** | **0.1303** | **78.8%** |
| TAB's last price before the start | 1.5907 | 1.5892 | 0.0303 | 0.0305 | 95.3% |
| pre-play WAP (9,792 races) | 1.5719 | 1.5707 | 0.0104 | 0.0120 | 98.4% |
| BSP | 1.5609 | 1.5616 | 0 | 0 | 100% |

What this says:
- Driver and trainer are real form. They double what market history alone gets (15.4% to 32.9% of the gap), in both
  halves. The biggest inputs: track 13.6%, driver win rate 10.8%, class 9.6%, trainer win rate 9.4%, rating against
  today's rivals 5.1%. The barrier field adds nothing (32.4% without it).
- For the first time, stage 2 gives the form model a weight against a market price: 0.20 on the form price with 1.10
  on TAB's first price (Test 7 gave market history 0.00 against WAP). The combined price is closer to BSP than TAB's
  first price in both halves (KL 0.134 against 0.151; 0.130 against 0.148): the form sees some of how TAB's morning
  price will move. It is a small step: 76.2% to 78.8%, while TAB's own price moves from 76% to 95% between the morning
  and the jump.
- No price here is close to BSP yet. That needs what the market has and this does not: times, sectionals, gear,
  trials. RISE remains the gap.

**Paper bets on the holdout (no money).** Backing at TAB's first price where the stage-2 chance x that price was at
least 1.05: 307 bets in the first half +17.2%, 317 in the second +20.4%; at 1.10: +29.0% and +37.0%. Both halves are
positive at every cut and for both TAB-open models, BUT with each group's ten biggest wins removed every row is
-15% to -55%: a few long winners carry it, on a few hundred bets a half. That is not evidence of an edge, and TAB's
first price here is the first Betwatch recorded (not guaranteed to be the open) at a bookmaker that limits winners.
Backing at BSP on the form price alone loses 14% to 16% in both halves after commission. **No bet is suggested.** What
would change that: the TAB-open result holding on more bets once sectionals are in, then paper bets recorded forward at
real morning prices before any money.

## Test 9: a form price against TAB's first price, then TAB priced in (18 Nov 2026, bw_form.py, runs 44386590720 and 44389293619)

Founder, 18 Nov: "I want to create a model that beats tab without its prices and then if we price tab in can we win".
Same races and splits as Test 8, restricted to races where every runner has a TAB first price (holdout 9,804 races,
2026, two halves). Two new form prices, neither seeing any price from the race being priced:
- **form+** (110 inputs): Test 8's inputs plus each horse's Betwatch record (finishing positions in every Betwatch race,
  including those Betfair lacks; its rating at TAB's last price in earlier races and how those prices moved), stable and
  driver form over the last 60 days, class and handicap change, and every key rating against the race (minus the race
  mean, and rank). Tested on earlier races only;
- **pure form** (64 inputs): form+ with every input built from any price removed (past BSP, past TAB, in-running
  prices, records measured against a price). Positions, wins, places, driver, trainer, class, handicap, draw, days.

**Part 1: does a form price beat TAB's first price? No.**

| price | LL 1st half | LL 2nd half | KL to BSP 1st half | KL 2nd half | gap to BSP closed | beats TAB first? |
|---|---|---|---|---|---|---|
| people (Test 8) | 1.9731 | 1.9766 | 0.4012 | 0.4087 | 32.5% | no |
| form+ | 1.9576 | 1.9607 | 0.3852 | 0.3937 | 35.0% | no |
| pure form | 1.9740 | 1.9799 | 0.4061 | 0.4152 | 32.1% | no |
| TAB first price | 1.7120 | 1.7027 | 0.1514 | 0.1475 | 76.2% | |
| stage 2: form+ with TAB first (0.15 / 1.10) | 1.6967 | 1.6868 | 0.1348 | 0.1307 | 78.7% | yes, both halves |
| stage 2: pure form with TAB first (0.20 / 1.10) | 1.6963 | 1.6868 | 0.1348 | 0.1308 | 78.7% | yes, both halves |
| TAB last price | 1.5907 | 1.5892 | 0.0303 | 0.0305 | 95.3% | yes |

The new inputs add 2.5 points (32.5% to 35.0%); finishing positions and past TAB prices add little beyond what was
there. Biggest inputs: track 13%, trainer win rate against the race 11%, class 9%, driver win rate rank 8%. Pure form
is as good as people, so almost none of the form signal comes from past prices. What the form prices lack is how fast
a horse runs: times and sectionals (RISE).

**Part 2: with TAB priced in, can we win? On paper at TAB's first price, yes in both halves; but read Part 3.**
Backing at TAB's first price where the stage-2 chance x that price clears an edge (no commission):

| edge at least | form+ 1st half | form+ 2nd half | pure form 1st half | pure form 2nd half |
|---|---|---|---|---|
| 5% | 286 bets, +11.9% | 307, +20.1% | 312, +19.6% | 327, +22.8% |
| 10% | 198, +28.8% | 218, +42.6% | 230, +22.8% | 232, +33.1% |
| 20% | 117, +41.5% | 126, +63.7% | 124, +49.5% | 138, +41.3% |

Positive at every cut, both halves, both models; with each group's ten biggest wins removed, every row is -18% to
-52% (a harsh cut on 50 to 100 winners, but the profits do lean on long winners). The form price alone, backed at TAB's
first price, loses 43% to 47%: TAB's first prices carry a large margin (every runner backed at TAB's first price
returns -36.9%).

**Part 3: closing-line value: where the profit comes from.**

| stage-2 bets, edge at least | half | bets | TAB price shortened after the bet | drifted | mean log(first / last) | ROI at TAB first | at TAB last | at BSP, 8% comm. | A/E v BSP |
|---|---|---|---|---|---|---|---|---|---|
| form+, 5% | 1st | 286 | 74% | 22% | +0.294 | +11.9% | -34.4% | -30.4% | 0.82 |
| form+, 5% | 2nd | 307 | 74% | 22% | +0.317 | +20.1% | -26.5% | -17.0% | 0.99 |
| form+, 10% | 1st | 198 | 75% | 22% | +0.329 | +28.8% | -28.1% | -24.7% | 0.87 |
| form+, 10% | 2nd | 218 | 78% | 18% | +0.408 | +42.6% | -18.9% | -9.2% | 1.06 |
| pure form, 10% | 1st | 230 | 73% | 23% | +0.305 | +22.8% | -28.0% | -25.8% | 0.87 |
| pure form, 10% | 2nd | 232 | 77% | 20% | +0.378 | +33.1% | -12.4% | +4.3% | 1.04 |
| every runner (baseline) | both | 87,709 | 30% | 64% | -0.258 | -36.9% | -33.2% | -10.8% | 1.00 |

What this says, plainly:
- The model is good at spotting TAB first prices that are too big: 72% to 83% of its bets shorten afterwards, against
  30% of all runners, and on average TAB's last price is 25% to 40% shorter than the price taken (log 0.29 to 0.54).
  That holds in both halves and is not carried by a few winners.
- The same horses are NOT better than the market thinks. At BSP they win about as often as BSP says (A/E 0.82 to 1.06,
  around 0.95 overall) and lose after commission; at TAB's last price they lose 12% to 34%. The model has no edge on
  the horses; its edge is on TAB's early price.
- So the paper profit exists only if TAB's first price can actually be taken, in size, before TAB moves it. That is
  exactly the bet TAB limits accounts for, and the "first price" here is the first Betwatch recorded (not guaranteed
  to be bettable at that moment, or to be the open).

**Decision for the founder: no bet.** The honest answer to "can we win" is: on TAB's early prices, perhaps, while the
account lasts; on the horses themselves, not yet. To test the early-price edge properly it has to be recorded forward:
at the moment a TAB price first appears, log the model's chance and the price that could really be taken, and see if
the bet would have been accepted (paper; and Test 5's recorder reads TAB through the founder's session, which is why it
is paused). To get an edge on the horses themselves, the form needs times and sectionals.

## Test 10: Racing Queensland's sectionals in the form price (19 Nov 2026, bw_sect.py, run 44437276233)

Founder, 19 Nov: "Just plug in". Racing Queensland publishes a sectional CSV for every TAB harness meeting
(racingqueensland.com.au/industry/harness/harness-sectionals). Its Disclaimer and Copyright page, read first: the site's
information "is intended to be used for personal use only and may not be used for commercial purposes without the
prior written consent of Racing Queensland", and except as the Copyright Act permits nothing "may be reproduced,
re-used or redistributed for any purpose whatsoever, without the express prior written permission". Our use is
personal: the files are in this repository's Actions cache only, the logs print counts. (HRV's Sectionals Hub refuses
every request from GitHub's runners, robots.txt included; it was not worked around.)

**The data** (rq_sectionals.py, run 44433257303): 835 meeting files listed, Nov 2023 to 18 Nov 2026; all fetched; 773
read (62 unreadable or empty, to look at). 59,978 runner rows in 6,734 races. Per runner: lead time, first, middle and
last half, the four quarters (time, metres travelled, position), last mile, top speed, metres travelled.
rq_join.py turns each run into speeds (metres travelled over time: last half, last quarter, first half, lead time),
top speed, each against the race's mean, ground covered beyond the shortest route anyone took, and position at the
first and third quarter; then each horse's record from EARLIER runs only (last, EWMA, best of five). Tested.

**The join** (date, track, race number, horse name): 73.6% of Betwatch runners at RQ's tracks inside RQ's dates; on
joined runners RQ's winner is Betwatch's winner 100.0% of the time and the TAB numbers agree 100.0%. 82% of 2026
Queensland runners had at least one earlier sectional run.

**Holdout: Queensland 2026, 2,039 races** (train 2023 to Jun 2025, of which 3,699 Queensland races with sectionals;
validation Jul-Dec 2025; stage 2 fitted on Queensland validation for both prices, so they compare fairly):

| price | LL 1st half | LL 2nd half | beats TAB first? |
|---|---|---|---|
| equal chances | 2.1335 | 2.1637 | no |
| form (Betwatch-only pure form, the live model) | 1.9419 | 1.9638 | no |
| **form + sectionals** | **1.8218** | **1.8381** | no |
| TAB first price | 1.6520 | 1.6344 | |
| stage 2: form + TAB first (0.25 / 1.30) | 1.6130 | 1.5922 | yes, both halves |
| **stage 2: form + sectionals + TAB first (0.30 / 1.20)** | **1.6090** | **1.5889** | yes, both halves |
| TAB last price | 1.5053 | 1.4988 | yes |

Sectionals are the biggest single lift the form price has had: 0.12 off the log loss in both halves. Measured from
equal chances to TAB's first price, the form price goes from about 39% of the way there to about 63%. Inside stage 2
the gain is small (0.003 to 0.004), and the form's weight rises only from 0.25 to 0.30: TAB's price already knows most
of what the sectionals say. Sectional inputs carry 8% of the tree's gain; the largest is the horse's smoothed
last-half speed against the race, measured against today's field.

**Paper bets at TAB's first price, Queensland 2026** (no commission):

**Correction, 22 Dec 2026: these bet tables include placeholder markets.** bw_sect.py does not drop races whose TAB first
book is under 100% (Test 12), which the live picks refuse. With them removed, Queensland and Tasmania together had 70
bets in 2026 at a 10% edge (Test 16: +46.2% at TAB first, 95% range about +1% to +91%), not the 272 to 372 shown in
Tests 10 and 15. Do not quote the ROI here as something that could have been bet. The log-loss results stand: under 1.5%
of races are placeholders, and the case for the sectionals rests on those.

| edge | half | without sectionals: bets, ROI at TAB first, at TAB last | with sectionals: bets, ROI at TAB first, at TAB last |
|---|---|---|---|
| 5% | 1st | 201, +20.4%, -17.4% | 287, +32.7%, -2.2% |
| 5% | 2nd | 187, -7.6%, -32.7% | 285, +6.4%, -22.3% |
| 10% | 1st | 114, +31.3%, -22.1% | 164, +46.1%, -2.2% |
| 10% | 2nd | 109, -2.2%, -36.4% | 154, +9.3%, -31.6% |
| 20% | 1st | 55, +75.0%, -11.0% | 60, +79.4%, -7.3% |
| 20% | 2nd | 63, +4.1%, -46.1% | 74, +37.0%, -25.2% |

With sectionals the bets are better at every cut in both halves, at TAB's first price and at TAB's last. 71% to 84% of
them shorten after the bet, as in Test 9. At TAB's last price they still lose, but the first half comes close to break
even (-2.2% at 5% and 10%), which the form alone never did: a first sign of an edge on the horses rather than only on
TAB's opener. The second half is much weaker than the first in every row, and these are a few hundred bets in one
state, so this is direction, not proof. Next: the 62 unreadable files, whether the 26% of unjoined runners are a name
mismatch, and the live picks (bw_live.py) to carry sectionals for Queensland races.

## Test 11: with sectionals, how close to BSP, and profit at TAB's first price? (19 Nov 2026, bw_bsp_sect.py, run 44439467885)

Founder, 19 Nov: "we also want to get close to BSP and make a profit on tabs opening price". Test 9's Betfair-joined
form+ with and without Racing Queensland's sectional records (Test 10), on Queensland's 2026 races (1,713 with a BSP
and a TAB first price on every runner); stage 2 fitted on Queensland validation.

| price | LL 1st half | LL 2nd half | KL to BSP 1st half | KL 2nd half | gap to BSP closed |
|---|---|---|---|---|---|
| equal chances | 2.1274 | 2.1592 | 0.6193 | 0.6369 | 0% |
| form+ | 1.9383 | 1.9317 | 0.4294 | 0.4115 | 30.3% |
| **form+ + sectionals** | **1.8300** | **1.8348** | **0.3295** | **0.3284** | **45.1%** |
| TAB first price | 1.6577 | 1.6343 | 0.1604 | 0.1553 | 72.2% |
| stage 2: form+ with TAB first (0.20 / 1.25) | 1.6260 | 1.5933 | 0.1313 | 0.1255 | 77.5% |
| **stage 2: form+ + sectionals with TAB first (0.30 / 1.15)** | **1.6224** | **1.5901** | **0.1291** | **0.1224** | **78.0%** |
| TAB last price | 1.5085 | 1.4902 | 0.0322 | 0.0299 | 93.5% |
| pre-play WAP | 1.4780 | 1.4603 | 0.0113 | 0.0111 | 97.9% |
| BSP | 1.4602 | 1.4489 | 0 | 0 | 100% |

On its own the form price moves from 30% to 45% of the way to BSP with sectionals, the largest step any input has
given; with TAB's first price it is 78%, half a point better than without. So in Queensland the form price is about
halfway to BSP and the combined price is closer to BSP than TAB's opener, but well short of where the market ends.

**Paper bets at TAB's first price, stage 2 with sectionals** (without sectionals in brackets, same edge and half):

| edge | half | bets | ROI at TAB first | at TAB last | at BSP, 8% comm. | A/E v BSP |
|---|---|---|---|---|---|---|
| 5% | 1st | 184 (87) | +28.6% (+39.8%) | -7.6% | -4.5% | 1.07 |
| 5% | 2nd | 214 (104) | -14.3% (+0.9%) | -38.3% | -35.1% | 0.80 |
| 10% | 1st | 95 (58) | +56.8% (+64.3%) | +3.5% | +2.5% | 1.31 |
| 10% | 2nd | 123 (70) | +5.5% (+5.7%) | -28.7% | -27.2% | 0.92 |
| 20% | 1st | 44 (34) | +128.4% (+100.6%) | +36.4% | +26.1% | 1.53 |
| 20% | 2nd | 57 (44) | +34.0% (+19.3%) | -19.4% | -20.2% | 0.96 |

The first half is the first time any version has been profitable at BSP (10% and 20% edges, winners 1.31 and 1.53
times what BSP expected). The second half loses at BSP and at TAB's last price at every edge, and at TAB's first price
it is barely positive at 10%. On 50 to 200 bets a half that split is what noise looks like; neither half settles it.
Backing at BSP on the form price alone loses 22% to 39% (A/E 0.85 to 0.93): the form price is not close enough to
BSP to bet against it. **No bet suggested.** What would move it: more sectional coverage (Victoria, NSW), more races
per state, and the forward paper record.

### Test 11b: the same, trained on Queensland races only (run 44460818171)

Founder: "What about just QLD". Train 3,384 Queensland races (all with sectionals), validation 787, scored on the
same 1,713 Queensland races of 2026. Gap to BSP closed: form+ 26.8% (was 30.3% trained on every state), **form+ +
sectionals 45.3%** (45.1%), stage 2 with TAB first **78.5%** (78.0%), and the sectionals' gain inside stage 2 is
larger here (77.3% to 78.5%). Paper bets at TAB's first price, 10% edge: without sectionals 60 bets +64.2% and 66
bets +0.3% (+$38.7 on 126); **with sectionals 79 bets +76.0% and 98 bets +9.0% (+$68.9 on 177, +39%)**, against +$60.7
on 218 (+28%) for the all-states model. At BSP the same bets make +8.4% in the first half and lose 24.9% in the
second. A Queensland-only model is at least as good as the all-states one in Queensland and better on the bets; the
halves still disagree at BSP.

## Test 12: half of the TAB-first-price profit came from placeholder markets (20 Nov 2026, bw_live.py, run 44640424773)

The first automatic morning run picked 7 of the 8 runners in one race. TAB's first prices in that race added to a book
of about 49%: every runner priced at roughly twice its odds at once, which is a placeholder or error market, not a
price anyone could take in size. So the 2026 paper bets (live model with sectionals, 10% edge) were split by the
race's TAB first book (sum of 1 / first price):

| TAB first book | bets | winners | ROI at TAB first | ROI at TAB last |
|---|---|---|---|---|
| under 90% | 347 | 66 | +59.2% | -27.7% |
| 90% to 100% | 128 | 41 | +20.4% | -13.5% |
| 100% to 110% | 90 | 34 | +23.9% | +6.7% |
| 110% to 120% | 51 | 22 | +22.6% | -1.4% |
| 120% to 130% | 25 | 12 | +29.0% | -3.4% |
| 130% and over | 94 | 42 | +11.4% | -11.3% |

Only 169 of 12,192 races (1.4%) opened with a book under 100%, but they produced 475 of the 735 bets (65%), and the
under-90% books alone 47%. **The +38% "every month positive" result of Tests 9 and the live re-score leaned on those
markets.** In races with a real book (100% and over): 260 bets, about +$51, **+19.6% at TAB's first price**, and
-2.4% at TAB's last. In books of 100% to 130%, the markets most like a normal TAB opener: 166 bets, +24.3% at TAB
first and **+2.7% at TAB's last**, the first slice of any test that does not lose at TAB's closing price. Small, but
it is the honest number. From today the daily picks leave out any race whose TAB first book is under 100% and report
it separately; every earlier TAB-first-price figure in this document should be read as including those markets.

## Test 13: when can the picks actually be bet? (14 Dec 2026, bw_bettime.py, runs 49192995540 and 49193835919)

Founder, 14 Dec: "you can check open? Then run the model and then bet?" The live record is scored at TAB's first
price, but the picks went out at 10:38am, after most of the move. This replays the 2026 paper bets (the live model,
stage 2, 10% edge) at the last TAB price change before a given moment, from Betwatch's timed TAB prices. Three rules:
follow (every first-price pick at the price then), min price (only those still at a 10% edge then) and re-check (every
runner at a 10% edge then).

**When TAB opens**: 85% of the picks' markets open on race day, mostly 6am to 9am Sydney (7am the busiest hour);
median 12.1 hours before the start.

**All races (includes the placeholder books Test 12 found, which the live picks leave out)**: 877 bets, +30.3% at TAB
first; min price +31.3% at 15 minutes, +24.0% at 30, +23.4% at 60, +8.5% at 10:40am.

**Races with a real TAB first book (100% and over), what the live picks actually bet: 349 bets, 133 winners, +9.0% at
TAB's first price.**

| moment | follow bets | follow ROI | min price bets | min price ROI |
|---|---|---|---|---|
| TAB's first price | 349 | +9.0% | 349 | +9.0% |
| 15 min after | 349 | +6.7% | 283 | +8.8% |
| 30 min after | 349 | +4.7% | 256 | +7.6% |
| 60 min after | 349 | +4.1% | 240 | +6.9% |
| 2 hours after | 349 | -0.7% | 186 | +0.1% |
| 10:40am race day | 347 | -6.3% | 128 | +0.8% |
| 10 min before the start | 349 | -13.8% | 91 | -6.5% |

Re-check (adding runners that drift out to a 10% edge later) loses 21% to 41% at every moment: the drift is the
market being right.

**Reading**: about two thirds of the +30% backtest came from placeholder markets that cannot be bet. On the races that
can, the edge is +9% at the first price and +7% to +9% with a minimum price inside the first hour, on 240 to 349 bets.
At those sizes one standard error is about 8 to 9 points, so none of these is distinguishable from zero yet. The picks
now run at 6:10 to 9:40am every half hour (within about 30 minutes of the open) and Betmatic is wired in dry run.

## Test 14: do the picks that drift after TAB's open lose? (15 Dec 2026, bw_bettime.py, run 49412691576)

Founder, 15 Dec, on the first live $1 bet (Emerging Deal, TAB $2.00 at the open, $2.50 an hour later): "Its drifted
massively? is that not a problem". The 2026 first-price picks split by TAB's move from its first price to 15, 30 and 60
minutes later, each scored at the price then.

Races with a real TAB first book (what the live picks bet), at 30 minutes:

| TAB's move since its first price | bets | winners | ROI at the price then |
|---|---|---|---|
| shortened 10%+ | 78 | 36 | +2.7% |
| shortened under 10% | 28 | 14 | +12.9% |
| held | 167 | 57 | -9.3% |
| drifted under 10% | 53 | 22 | +33.1% |
| drifted 10-25% | 25 | 5 | +25.6% |
| drifted 25%+ | 7 | 0 | -100.0% |

At 15 and 60 minutes the 25%+ drifters on real books are 0 of 7 and 0 of 10; across all races (placeholder books
included) they win 2 of 26 at 30 minutes and 4 of 41 at 60, about one in ten, far below the model's chances for them.
Small and middling drifts did not lose. **Rule from 15 Dec**: every BetMatic bet carries a maximum price just under
1.25 x TAB's first price (bw_live.py MAX_DRIFT), so a pick that has drifted 25% or more is not placed. It removes 7 to
10 of 349 real-book bets in the replay. The samples are small: this is a cheap guard, not a proven edge.

## Sectionals for the other states: sources and terms (20 Dec 2026, fk read terms runs)

Founder, 20 Dec: download the other states' harness sectionals the same way as Queensland's, and note any state with
no source. Each source's terms were read from the page itself (fk read terms) before anything was downloaded. **Nothing
was downloaded**: no other state's terms allow it the way Racing Queensland's personal-use terms do.

| State | Source found | Terms (read 20 Dec 2026) | Downloadable? |
|---|---|---|---|
| QLD | Racing Queensland sectional CSVs | Personal, non-commercial use | Yes (already pulled) |
| NSW | HRNSW per-meeting PDFs, hrnsw.com.au/Uploads/files/Sectional Times/ (data credited to RISE and HRA) | Website Terms and Conditions: personal, non-commercial use, and "You are not entitled to download all or any part of such files. You are only entitled to view such files on screen or print relevant information for your own personal use." | **No**, without HRNSW's written permission |
| VIC | HRV Sectionals Hub (thetrots.com.au) | Refuses every request from GitHub's runners, robots.txt included (19 Nov); not worked around. Since Dec 2026 the data comes through the private data repository instead (Test 25) | **Yes, new model** |
| WA | RWWA Harness Hub PDFs (rwwa.com.au) | The site and its terms page answered 429 Too Many Requests to the runner's first request; terms unread; not worked around | **Unknown** until the terms can be read |
| TAS | Tasracing calculated sectionals (PJ Data PDFs) and FORMPLUS | Website terms of use: view, "download for caching purposes only", and print for personal use. **Update 22 Dec: Tasracing gave written permission for personal use only (no publishing, sharing or reselling).** Pulled by another session into the private repo danmcgrath9/harness-data: 659 meetings, 5,312 races, 54,395 runner rows, 1 Jan 2020 to 19 Dec 2026; lead time and quarters for 4,593 races from 19 Jul 2020; a daily job adds new meetings | **Yes, with permission** (not yet joined to this model) |
| SA | None official found. harness.org.au/sa is RISE's site (no copying without approval); trotsguide.com.au did not resolve; Racing and Sports (rsn.net.au) prints only a leader's last 600m | - | **No source** |

So Racing Queensland remains the only state whose sectionals can be held under its own terms. The route to the rest is
the one already open: RISE (emailed 25 Oct and followed up since; no reply yet), or a written request to HRNSW, RWWA and Tasracing
for personal-use access.

## Test 15: Tasracing's sectionals in the form price (22 Dec 2026, bw_sect.py with sect=tas, run 50901223285)

Founder, 22 Dec: plug in the Tasmanian sectionals. Data: the private repository danmcgrath9/harness-data (Tasracing's
written permission of 21 Dec, personal modelling only), checked out onto the runner only with a read-only token; the log
prints counts. tas_join.py maps each runner's last 800m and last 400m times onto Queensland's last-half and
last-quarter speeds and its metres-behind at the 400m onto a third-quarter position; Tasracing has no per-runner lead
time, first half or top speed, so those stay blank. Same model, splits and scoring as Test 10, scored on Tasmania.

**The join:** 50,734 Tasracing runners in 5,310 races (2020 to 19 Dec 2026), last 800m timed on 86%. Of 28,172
Betwatch runners at Tasmanian tracks in those dates, 78.5% joined a sectional row; on joined runners the winner and the
TAB number agree 100%. Races: train 36,026 (1,747 Tasmanian with sectionals), validation 6,779 (362), 2026 13,401 (677);
78% of Tasmania's 2026 runners had an earlier timed run.

**Holdout: Tasmania 2026, 677 races, split at 26 Jun**

| price | LL 1st half | LL 2nd half | beats TAB first? |
|---|---|---|---|
| equal chances | 2.1860 | 2.1512 | no |
| form | 1.9725 | 1.9315 | no |
| **form + sectionals** | **1.8694** | **1.8532** | no |
| TAB first price | 1.7762 | 1.7377 | |
| stage 2: form + TAB first | 1.7653 | 1.7271 | yes, both halves |
| **stage 2: form + sectionals + TAB first** | **1.7534** | **1.7183** | yes, both halves |
| TAB last price | 1.6611 | 1.6176 | yes, both halves |

Sectionals take 0.08 to 0.10 off the form price's log loss, and stage 2 improves by 0.009 to 0.012 in both halves:
about three times Queensland's stage-2 gain in Test 10. Without sectionals the Tasmanian form got NO weight next to TAB's
price (stage 2: 0.00 log form + 1.15 log TAB first); with them it gets 0.20. Sectional inputs carry 2.6% of the trees'
gain (only 1,747 Tasmanian training races have them).

**Bets at TAB's first price, Tasmania 2026 (10% edge)**

**Correction, 22 Dec 2026: these bet tables include placeholder markets.** bw_sect.py does not drop races whose TAB first
book is under 100% (Test 12), which the live picks refuse. With them removed, Queensland and Tasmania together had 70
bets in 2026 at a 10% edge (Test 16: +46.2% at TAB first, 95% range about +1% to +91%), not the 272 to 372 shown in
Tests 10 and 15. Do not quote the ROI here as something that could have been bet. The log-loss results stand: under 1.5%
of races are placeholders, and the case for the sectionals rests on those.

| | half | bets | winners | ROI at TAB first | shortened after | ROI at TAB last |
|---|---|---|---|---|---|---|
| without sectionals | 1st | 43 | 5 | +15.6% | 67% | -35.2% |
| without sectionals | 2nd | 20 | 4 | +43.0% | 70% | -0.2% |
| with sectionals | 1st | 36 | 5 | +43.6% | 72% | -11.0% |
| with sectionals | 2nd | 18 | 4 | +58.9% | 72% | +10.8% |

Better in both halves at every edge (5%, 10%, 20%), and more of the picks shorten after the open (72% against 67%),
which is the sign the market agrees with them. The bet samples are small (4 or 5 winners a half) and prove little on
their own; the log loss is the evidence.

**Conclusion:** the Tasmanian sectionals belong in the live model, the same as Queensland's.

**Test 15, part 2: Queensland and Tasmania pooled (runs 50903935606 pooled, 50903949662 Queensland only).** One model
and one stage 2 for both states' sectional races, scored on each state over the whole of 2026 (log loss, lower is better):

| state | races | TAB first | stage 2 without sectionals | stage 2 with sectionals |
|---|---|---|---|---|
| Queensland, pooled model | 2,262 | 1.6413 | 1.6058 | 1.5995 |
| Queensland, Queensland-only model | 2,262 | 1.6413 | 1.6025 | 1.5982 |
| Tasmania, pooled model | 677 | 1.7560 | 1.7434 | 1.7363 |

Pooled, sectionals lift both states (Queensland by 0.006, Tasmania by 0.007). Pooling costs Queensland 0.0013 against a
Queensland-only model, which is smaller than the 0.003 the two runs differ by WITHOUT sectionals (the same inputs,
fitted twice), so it is inside the run-to-run noise. Stage 2 for the pooled sectional races: 0.25 log form + 1.15 log
TAB first. Pooled bets at a 10% edge, 2026: 272 (65 winners), +34.2% at TAB first, -18.9% at TAB last; without
sectionals 223 bets, +33.2% and -26.5%.

**Decision:** the live picks use both states' sectionals from 22 Dec 2026 (bw_live.py --tas; fk-harness-auto.yml checks
the Tasmanian data out with the read-only HARNESS_DATA_TOKEN, and prices Tasmania as before if it cannot).

## Test 16: can the bets sit at TAB before it opens? (22 Dec 2026, bw_preopen.py, run 50917043323)

Founder, 22 Dec: "ideally the order sits there before the odds come out?" BetMatic can hold such an order (Market Open,
minimum and maximum odds). The question is whether our price can set the range without seeing TAB's. The rest of the
field's opening prices were guessed from our form (TAB opening share ~ form^0.87, within-race R2 only 0.37) and TAB's
usual opening book (median 136%), both fitted on Jul to Dec 2025, then scored on 2026. Real books (100% and over) only.

| rule | bets | winners | ROI at TAB first (95% range) | shortened after | ROI at TAB last |
|---|---|---|---|---|---|
| live rule, actual prices, 10% edge | 155 | 57 | +17.4% (+/-28%) | 70% | -6.4% |
| - first half / second half | 92 / 63 | 28 / 29 | -1.1% / +44.3% | 70% / 71% | -24.2% / +19.6% |
| - races with sectionals (QLD, TAS) | 70 | 31 | +46.2% (+/-45%) | 74% | +13.5% |
| - races without | 85 | 26 | -6.4% (+/-35%) | 67% | -22.8% |
| waiting order, range at a 10% edge | 14 | 7 | +35.0% (+/-72%) | 71% | -2.5% |
| waiting order, 15% / 20% / 30% | 2 / 0 / 0 | | | | |

**Answer: no, not with this price.** Only 58 orders could be placed in 13,401 races, 14 fired, and they caught 5% of the
live picks. At TAB's usual 136% book almost no horse clears a 10% edge; the live picks come from races where TAB opens
with a smaller book than usual, and that is not known until it opens. (Reading of the result, not separately tested.)
History also holds the final field and drivers, which the night before does not, so the real thing would be worse.

**What it says about the live rule.** On markets that could be bet, a 10% edge has given 155 bets in 2026, about three a
week, and +17.4% with a range that runs from about -11% to +45%: not distinguishable from nothing. The races without
sectionals show no sign of an edge. The split by sectionals was looked at after the fact, so it is a lead, not a proof.

**Timing, from the live runs' own logs (19 to 22 Dec).** A run takes 6 to 10 minutes and starts every 5, so a pick reaches
BetMatic roughly 6 to 15 minutes after TAB opens. Monopollie went from $3.60 to $2.60 in about ten. But Lewielewis, Queen
Tide and Saltie were NOT picks at the open (edges 5% to 9%); they crossed 10% between 30 minutes and 2.5 hours later,
probably on scratchings. "TAB first" results count such picks at an opening price nobody could have taken on our signal
(those three: -0.5 units together); the backtests, which use the final field, carry the same flaw by an unknown amount.

## The long run (22 Dec 2026, bw_fast.py, fk-harness-fast.yml)

Founder, on why every run rebuilt the model: "Of course? I don't understand why we don't do that". The 5-minute runs spent
about four minutes each on four years of form and retraining. The long run does that once from 5:37am Sydney, then reads
TAB's prices every 20 seconds until 10:55 and sends each new pick at once. Picks, minimum and maximum prices, stake and
labels are the same code as before.

Checks before it went live, none with a bet: 21 Dec priced both ways, 322 runners in 35 races, all 99 inputs and every
price equal (run 50919937291; the same check runs each morning and stops the run on any difference); on 22 Dec's live
prices its ten highest edges equalled the 5-minute run that read the same data, to three decimals. The live code prices
today with the trees alone while the tests used 0.8 trees + 0.2 logistic: on 2026's real books 149 bets are in both, 14 only in
the first and 6 only in the second (+17.5% and +17.4% at TAB first), so it was left as it is.

## Tests 17 to 20 (22 Dec 2026)

**Test 17, Victoria's sectionals** (bw_vic.py, runs 50940811492 and 50943112650). HRV hub data, 124,459 runners in 13,841 races, Jan
2023 to 19 Dec 2026; 94.4% of Betwatch's Victorian runners match a row and the winner agrees on 100%. 2026 log loss, Victoria:
form alone 1.9147 to 1.7928, stage 2 1.6500 to 1.6427. One shared stage 2 cost Queensland 0.003 (1.6105 to 1.6137); giving
Victoria its own (0.35/0.95) put it back (1.6101) and scored best on the validation half-year (1.7170 against 1.7193 without
Victoria). Letting sectionals follow a horse to untimed tracks gained nothing. Built into bw_fast.py (--vic), off by default.

**Test 18, the other bookmakers at TAB's open** (bw_books.py, run 50945607888). TAB is first with a whole field in 87% of races;
Sportsbet and Ladbrokes follow about two hours later (median). Where they were up first their prices made ours slightly worse.

**Test 19, Sportsbet and Ladbrokes priced off TAB** (bw_books2.py, run 50947615696). Backing what they open too long against TAB two
hours in, 5% edge: Sportsbet 449 bets, -30.2% (+/-26%); Ladbrokes 282 bets, -10.3% (+/-43%). Dropped.

**Test 20, scratchings after TAB opens** (bw_scr.py, run 50949079399). A runner TAB had priced came out later in 22% of races, and in
100% of races whose first book reads under 110%: the "placeholder markets" of Test 12 were scratchings.

| 2026 picks, 10% edge | bets, winners | ROI | $ at $100 |
|---|---|---|---|
| as tested so far (final field, first price) | 272, 96 | +24.4% (+/-24%) | +6,650 |
| - in races with a later scratching | 214, 77 | +28.6% | +6,120 |
| - the same, after deductions | 214, 77 | +6.6% | +1,419 |
| - in races without one | 58, 19 | +9.1% (+/-44%) | +530 |
| **as they could have been made at the open, after deductions** | **71, 22** | **+9.4% (+/-42%)** | **+664** |

Deductions are approximated as 1 / the scratched runner's TAB price when it came out, not TAB's published table. Remaking the
picks gives scratched runners TAB's own share, since our rows hold no form for them. It also explains the live picks that were
"already cut" when found, or that appeared hours after the open: bw_live.py and bw_fast.py compare today's remaining runners with
prices set while the scratched horse was still in. Fixed the same day (bw_live.at_open): a pick must have had its 10% edge
with every runner TAB had priced still in the race.

**Test 21, one rating per horse** (hx_ratings.py, bw_ratings.py, run 50950543537). Founder: do what Dave Pfundt does with Form King. His
is a hand-checked time rating per run, priced and then calibrated. Three states here have no times, so ours is built from form
lines: a rating moves by how a horse finished against each rival compared with what the ratings expected, with driver, trainer,
draw and handicap parts. 60,442 races rated; metres beaten used in 16,394. Settings from 33 tries on Jan to Jun 2025, weights on
Jul to Dec 2025, 2026 scored once.

| 2026 log loss (13,401 races) | all | VIC | NSW | QLD | WA | SA | TAS |
|---|---|---|---|---|---|---|---|
| ratings alone | 1.9579 | 1.8878 | 2.0348 | 1.9356 | 2.0281 | 1.8053 | 1.9429 |
| form model (Test 17) | 1.9158 | 1.7899 | 2.0387 | 1.8330 | 2.0500 | 1.8113 | 1.8572 |
| **form + ratings** | **1.8848** | 1.7685 | 2.0066 | 1.8071 | 2.0016 | 1.7758 | 1.8251 |
| TAB first | 1.7076 | 1.6703 | 1.7793 | 1.6507 | 1.7387 | 1.5793 | 1.7552 |
| with TAB, before | 1.6859 | 1.6430 | 1.7688 | 1.6107 | 1.7194 | 1.5688 | 1.7351 |
| **with TAB + ratings** | **1.6821** | 1.6377 | 1.7661 | 1.6070 | 1.7156 | 1.5694 | 1.7265 |

Better in both halves and every state (SA level once TAB is in). Our own prices still trail TAB's first by 0.177, was 0.208. The
prices are honest: horses given 20 to 30% won 24.4%, 40 to 50% won 44.6%.

Bets as they could have been made at the open, after deductions: 5% edge 879 bets, +9.6% (+/-12%), first half +15.8%, second +3.3%;
10% edge (the live rule) 313 bets, -8.3% (+/-19%). A bigger edge doing worse means the size of our edge is not yet to be trusted, and
5% was not the rule set beforehand, so it is something to follow on paper, not a result. Backing our own prices with no TAB in them
loses 37%.

bw_prices.py prices the day's card three ways (rating, rating + form, with TAB); sealed, nothing sent.

**Test 22, better prices** (bw_better.py, run 50954538115). Four additions to Test 21's form + ratings, chosen on Jul to Dec 2025: past market
strength (TAB's last prices of a horse's earlier races, rival by rival), time figures against par and the meeting (hx_times.py),
learning by race (softmax over the field), and training to Dec 2025.

| log loss | Jul to Dec 2025: ours / with TAB | 2026: ours / with TAB | 2026 bets at 5% | 2026 bets at 10% |
|---|---|---|---|---|
| form + ratings | 1.9100 / 1.7127 | 1.8859 / 1.6822 | 868, +4.4% (+/-11%) | 315, -12.9% (+/-18%) |
| + market | 1.8882 / 1.7111 | 1.8599 / 1.6807 | 1,039, +3.5% (+/-15%) | 448, +1.2% (+/-19%) |
| + times | 1.9081 / 1.7124 | 1.8829 / 1.6818 | 900, +3.4% (+/-11%) | 300, -9.9% (+/-19%) |
| by race: ratings | 1.8993 / 1.7112 | 1.8787 / 1.6813 | 1,034, +6.2% (+/-11%) | 487, +10.1% (+/-17%) |
| **by race: ratings + market + times** (best on 2025) | **1.8759 / 1.7088** | 1.8519 / 1.6797 | 1,676, +4.7% (+/-11%) | 798, +9.1% (+/-18%) |
| **the same, trained to Dec 2025** | | **1.8494 / 1.6793** | 1,645, +3.7% (+/-11%) | 821, +8.3% (+/-17%) |
| TAB first | 1.7366 | 1.7076 | | |

Every part helps our own price in 2025 and 2026; past market strength most, times least. With TAB in, the gain is small (1.6822 to
1.6793): much of it TAB already knows. Our own price is now 0.142 behind TAB's first, from 0.208 before Test 21. Bets are at TAB's
first price with scratchings and deductions counted; every range includes nil, and at TAB's last price all of them lose.

**Test 23, learning from Betfair's starting price** (bw_bsp.py, run 50955803108). Same inputs as Test 22; the target is every runner's BSP
chance instead of the one winner. BSP is never an input. Bets at TAB's first price as they could have been made at the open, after
deductions; WORTH = BSP's own chance x the price taken.

| 10% edge, 2026 | 2026 log loss (BSP races) | bets, winners | returned | worth at BSP | halves | worth 1 min later |
|---|---|---|---|---|---|---|
| learnt from winners, with TAB | 1.6775 | 817, 245 | +8.2% (+/-17%) | +7.3% (+/-4.3%) | +11.9% / +2.6% | +6.6% |
| **learnt from BSP, with TAB** | **1.6762** | 1,053, 329 | **+14.2% (+/-13%)** | **+10.4% (+/-4.4%)** | +15.1% / +5.6% | +9.6% |
| the same without past prices | 1.6772 | 711, 247 | +14.6% (+/-14%) | +9.6% (+/-4.4%) | +14.1% / +5.4% | +8.8% |
| TAB's open as an input, to Dec 2025 | 1.6676 | 2,991, 433 | +1.3% (+/-15%) | +9.5% (+/-3.4%) | +12.1% / +6.1% | +9.1% |
| every runner | | 92,784 | -39.0% | -37.9% | | |

Horses that started at $20 or less: typical miss against BSP 32% for TAB's first price, 29 to 31% for ours, 13% for TAB's last. The first positive
result whose range clears nil, but one of about 28 lines looked at on 2026, and the second half is weaker. Not accepted until Test 25
(bw_proof.py) has tried to break it. The gap-to-BSP column failed on runners with an endless BSP; fixed for Tests 24 and 25.

**Test 25, trying to break Test 23's edge** (bw_proof.py, run 50964352165). Trained to Dec 2025, TAB's first price, 10% edge, 2026, after deductions:

| check | bets, winners | returned (95% range) | worth at BSP (95% range) |
|---|---|---|---|
| all | 1,036, 339 | +15.1% (+/-12%) | +11.2% (+/-4.4%) |
| no later scratching | 832, 278 | +13.9% (+/-13%) | +11.9% (+/-4.9%) |
| never told today's driver or the condition | 373, 150 | +38.3% (+/-30%) | +16.8% (+/-7.0%) |
| without the best 1% by worth | 1,028, 337 | +14.4% (+/-12%) | +7.6% (+/-3.4%) |
| without the best 5% by worth | 996, 323 | +10.4% (+/-12%) | +2.1% (+/-2.9%) |
| live price rule, 1 minute late | 995, 318 | +14.0% (+/-13%) | +10.2% (+/-4.5%) |
| 5 minutes late | 883, 274 | +10.4% (+/-14%) | +6.8% (+/-4.6%) |
| 10 minutes late | 794, 241 | +5.8% (+/-14%) | +3.4% (+/-4.7%) |
| 30 minutes late | 670, 193 | +0.5% (+/-15%) | -1.3% (+/-4.2%) |

Worth at BSP was above nil in each of the 11 months with BSP (December has none yet); halves +14.0% / +8.2%. By state: VIC 472 bets, worth +11.0%;
QLD 266, +12.4%; NSW 87, +47.2% (+/-34%); TAS 82, +1.9%; WA 110, -9.2%; SA 17, -5.6%. Jul to Dec 2025 at 10%: 489 bets, +14.4% (+/-20%), worth
+15.8% (+/-5.7%), but that half-year also set the rounds and the blend. On 2025 a 5% edge earned the most in total; in 2026 it made 1,946 bets,
+12.8% (+/-11%), worth +7.9% (+/-2.8%).

It survives, with limits: half the bets are worth under +3.9%, so much of the edge sits in a few big TAB openers (dropping the best 5% in hindsight
always hurts, so that line is harsh); it is gone after about 10 minutes; 2026 has been looked at many times; nothing here shows TAB would take the
bet or the stake. Next is paper on new races.

**Test 24, pricing BSP nearer the jump** (bw_late.py, run 50964413863). Learnt from BSP, seeing TAB, Sportsbet and Ladbrokes at each moment. Share of the
gap from equal chances to BSP closed, 2026, 10,382 races:

| moment | model | TAB alone | three books averaged | model's typical miss, BSP to $20 | model within 20% of BSP |
|---|---|---|---|---|---|
| before any price | 53.0% | | | 43% | 25% |
| TAB's open | 80.5% | 75.8% | | 30% | 35% |
| 2 hours | 89.9% | 86.4% | 86.6% | 22% | 46% |
| 1 hour | 90.0% | 86.7% | 86.9% | 22% | 46% |
| 30 minutes | 90.2% | 87.0% | 87.2% | 22% | 46% |
| 10 minutes | 90.6% | 87.6% | 87.8% | 21% | 47% |

The model beats the books at every moment, in both halves. Little changes between 2 hours and 10 minutes: what is left to learn arrives in the last
minutes. Bets there look worth +7% to +19% at BSP, but they are nearly all longshots (30 minutes, TAB, 10%: 17 winners in 690) and
returned -15% to +55% with ranges of 34 to 100 points: no evidence yet, since BSP itself is loose on longshots. A fault in this run: races with two
endless BSPs made the past market rating blank for those horses and their later races. Fixed; rerun with 5 and 2 minutes and a $15 cap.

**Test 24 again, blank fixed, 5 and 2 minutes added** (run 50971720377). This replaces the table above.

| moment | model: gap to BSP closed | TAB alone | three books averaged | model's typical miss, BSP to $20 | model within 20% of BSP |
|---|---|---|---|---|---|
| before any price | 56.3% | | | 42% | 25% |
| TAB's open | 81.0% | 75.8% | | 29% | 35% |
| 2 hours | 90.0% | 86.4% | 86.6% | 22% | 46% |
| 30 minutes | 90.3% | 87.0% | 87.2% | 22% | 47% |
| 10 minutes | 90.7% | 87.6% | 87.8% | 21% | 48% |
| 5 minutes | 93.8% | 90.2% | 91.4% | 16% | 58% |
| 2 minutes | 96.2% | 93.4% | 94.1% | 13% | 70% |

Late bets are not accepted. At 30 and 10 minutes, TAB at $15 or less with a 10% edge is 20 to 25 bets; without the cap it is longshots (30 minutes: 15 winners
in 694). At 5 minutes they are worth nil or less. At 2 minutes the best of three books at $15 or less is 68 bets, 13 winners, worth +33.9% (+/-11.7%):
a lead only. It is small, one of 40 lines, and a book Betwatch is slow to read looks exactly like this. TAB alone shows nothing there.

**Paper run ready** (bw_paper.py, fk-harness-paper.yml; from 23 Dec 2026, 5:12am Sydney to 10:50am; it has no way to bet). It places Test 25's model on new races:
our price and TAB's for every runner once TAB has priced the field, and each pick's TAB price when found and 1 and 5 minutes later, sealed on the
harness-paper branch. Checked on two real days, card alone against a full rebuild: 19 Dec (510 runners, 53 races) and 21 Dec (322, 35), all 157 inputs
and every chance equal. Ready 15 to 19 minutes after the data is in.

The same model rebuilt gives the same accuracy (1.6771, 1.6773, 1.6772) but not the same return on 2026 at 10%: +15.1% (1,036 bets, 339 winners), +21.8%
(1,038, 341), +18.8% (1,048, 341; +197 units). Long prices are not the cause: at $15 or less 987 bets won 224.7 units, above it 61 bets lost 27.7. Small
changes move bets across the 10% line, so 4 to 7 points of return is noise from the rebuild alone. Worth at BSP (+11.2%) stays the guide.

## Test 26: what to do when a pick drifts, on the BSP-taught model (22 Dec 2026, bw_drift.py, run 51032876463)

Founder, after Dark Velocity went $4.60 to $7.00 in five minutes: "What do we do if it drifts?", then "Ok well test". The same bets as
Test 25 (full, to Dec, 10% edge). "Worth" = BSP's chance x the price taken, less deductions. The cap was to be chosen on Jul to Dec 2025.

**Not on yet**, by TAB's move 5 minutes after its first price, bet at the price THEN:

| move | 2025 H2: bets, winners | returned | worth | 2026: bets, winners | returned | worth |
|---|---|---|---|---|---|---|
| shortened 10%+ | 74, 33 | +17.2% | +5.9% | 131, 57 | +5.9% | +6.0% |
| shortened under 10% | 14, 10 | +100.1% | +11.4% | 24, 11 | -4.8% | +19.6% |
| held | 331, 87 | +4.9% | +10.0% | 802, 252 | +11.5% | +8.6% |
| drifted under 10% | 46, 7 | -2.7% | +7.0% | 50, 14 | -12.7% | -7.8% |
| drifted 10% to 25% | 15, 3 | +14.7% | +23.2% | 22, 5 | +33.1% | -20.0% |
| drifted 25%+ | 9, 1 | -16.7% | +36.3% | 7, 0 | -100.0% | -18.2% |

(This table has no minimum price; the next one does.)

**The cap** (at least 1.1 x our price, under the cap x TAB's first):

| | 2025 H2, 5 min | 2026, 1 min | 2026, 5 min | 2026, 15 min | 2026, 30 min |
|---|---|---|---|---|---|
| no drift at all | 337 bets, +8.0%, worth +10.1% | 972, +14.8%, +10.7% | 811, +11.3%, +8.6% | 601, +8.2%, +2.9% | 507, +2.5%, +0.2% |
| 1.25x (the rule) | 398, +7.0%, +10.3% | 995, +14.0%, +10.2% | 883, +10.4%, +6.8% | 749, +6.6%, +1.8% | 670, +0.5%, -1.3% |
| no cap | 407, +6.5%, +11.0% | 996, +13.9%, +10.2% | 890, +9.6%, +6.7% | 771, +4.8%, +1.5% | 696, -1.9%, -1.6% |

**Already on at the first price**, by the move to TAB's LAST price (known only afterwards), 2026:

| move | bets, winners | returned | $ at $100 | worth |
|---|---|---|---|---|
| shortened | 720, 300 | +44.8% | +32,290 | |
| held | 38, 4 | -40.8% | -1,550 | -25.1% |
| drifted under 25% | 133, 18 | -56.4% | -7,504 | |
| drifted 25%+ | 145, 17 | -52.6% | -7,633 | -53.1% |

**Not a pick at the first price, 10% value only once it drifted**: 2026 at 5 minutes 504 bets, 44 winners, -44.2% (worth -18.3%); at 30
minutes 1,551 bets, -33.3% (worth -17.6%). 2025 H2: -1.7% and -6.5%.

**Reading.** The cap hardly matters while we are early: it stops 1 bet of 996 at one minute and 7 of 890 at five. 2025 leaned to no cap by
a hair on worth, and 2026 did not bear it out, so there is no case for changing it: **the 1.25x rule stays**, as cheap insurance and not as a
proven edge. 2026 alone would favour skipping every drifter (worth +8.6% against +6.8% at five minutes); 2025 does not (+10.1% against
+10.3%), so that is not adopted. What costs money is being LATE: +10.2% worth at one minute, +6.8% at five, +1.8% at fifteen, below zero at
thirty. Never chase a horse that became value by drifting. Once on, nothing about a drift can be acted on without paying the new price.

## Test 27: a sheet of orders waiting before TAB opens, on the new model (22 Dec 2026, bw_sheet.py, run 51040868876)

Founder, 22 Dec: "Though we made it to bet before open with a sheet to betmatic?" No: Test 16 had failed on the old model (14 orders fired),
so harness has only ever bet after TAB opens. Asked again of the BSP-taught model, whose price uses nothing of today's market. TAB's opening
share follows our price to the power 0.75 (within-race R2 0.52; the old model 0.37), usual book 137%, both from Jul to Dec 2025.

| 2026, 10% edge unless said | bets, winners | returned | $ at $100 | worth at BSP | worth, halves |
|---|---|---|---|---|---|
| live rule at TAB's first price | 1,036, 339 | +15.1% (+/-12%) | +15,603 | +11.2% (+/-4.4%) | +14.0 / +8.2% |
| live rule, 1 minute later | 995, 318 | +14.0% (+/-13%) | +13,915 | +10.2% (+/-4.5%) | +12.8 / +7.6% |
| live rule, 5 minutes later | 883, 274 | +10.4% (+/-14%) | +9,216 | +6.8% (+/-4.6%) | +9.1 / +4.5% |
| **range sheet, 10%** | 819, 258 | +13.7% (+/-14%) | +11,241 | +7.9% (+/-4.2%) | +13.0 / +2.9% |
| - of them live picks too | 716, 237 | +16.6% | +11,897 | +9.5% | +14.2 / +4.6% |
| - of them not live picks | 103, 21 | -6.4% | -657 | -3.6% | +3.0 / -9.6% |
| range sheet, 5% | 1,539, 499 | +11.5% (+/-10%) | +17,753 | +7.3% (+/-3.0%) | +11.2 / +3.2% |
| plain sheet (our price x 2 to x 3, chosen on 2025) | 5,562, 232 | -36.9% | -205,225 | -28.3% | -25.3 / -31.5% |

Jul to Dec 2025, 10%: range sheet 404 bets, +20.4%, worth +17.6%; live rule 489, +14.4%, +15.8%; a minute later +14.0%; five +10.1%.
The 10% sheet is 8,652 orders in 13,401 races, 9% of which fire. By state, worth: VIC +9.7%, QLD +12.6%, NSW +19.2%, TAS +1.2%, WA -12.2%.

**Reading.** The new model CAN set orders before the open, where the old one could not: it catches 716 of the 1,036 live picks and its edge is
clear of zero. It is not better than reading TAB and betting within a minute (worth +7.9% against +10.2%), and only about level with
betting five minutes late. It misses three picks in ten because it must guess the rest of TAB's market. The test is also kind to the sheet:
it knows the final drivers, and fills every order at the first price. A minimum price alone, with no range from the rest of the field, loses
heavily: it buys the horses TAB knows are poor. **So: stay with reading TAB, and let the paper run's measured seconds from TAB's first price
to our finding it decide.** If that is about five minutes or more on real mornings, the sheet becomes the better way.

**The sheet, built in check mode (23 Dec 2026; founder: "When I say bet sheet I mean sent to betmatic", "Yes").** bw_paper.py now makes the 10%
sheet from each race's card before TAB opens it, makes it again when the card changes, freezes it at TAB's first price, and passes it to
betmatic_send.py's dry run. Nothing can be sent. First check, run 51172426566, today's card: 37 races, 43 orders, all 43 matched to BetMatic's
schedule by venue, race, number and name. It was made at 8:34am, after TAB had opened, so it shows only that the plumbing works; mornings count
from 24 Dec. Against that morning's first prices, 33 races priced: 6 orders would have fired, among them 5 of the 7 live 10% picks. What was found
on the way: BetMatic had TAB's harness session at $0.43, so it needs money before any real order.

**The sheet goes live for one day (23 Dec 2026, bw_send.py; founder, asked whether to send it for real on Thursday 24 December, how much and which
states: "That's fine, send them at $50 a bet live").** He named no states, so it is VIC and QLD, the ones agreed on 22 Dec to go first. The workflow
holds the date (LIVE_DAY); any other day needs his own words. This is ahead of the plan (a month or 100 paper bets): when it was switched on the new
model had no settled bet at all, only the backtest. The live picks stay on paper beside it. Rules: one order a horse; changed cards cancel and resend;
nothing sent once TAB prices a runner; an unfired order is cancelled 3 minutes after the open, and every waiting one when the run ends; no sending
unless the self-test passes and 2026 re-scores to Test 25. Checked: test_bw_send.py, and a rehearsal of the whole loop on 12 made-up races against a
pretend BetMatic that began by failing (39 sent, 1 cancelled for a changed card, 13 fired, 25 cleared at the end, no horse twice, other orders
untouched). Not yet proven: a harness order waiting at the real BetMatic through TAB's open. On 23 Dec's card it would have been 41 orders and 5 bets.

**States for 24 Dec, later the same day.** The founder: "All states have positive ROI so probably should just do all of them?" They do not: WA is
-9.5% (110 bets) and SA -18.0% (17 bets) in Test 25, and WA's sheet is worth -12.2% in Test 27. So the live sheet is VIC, QLD, NSW and TAS, the four that
made money; WA and SA stay on paper. TAS is the weak one: +12.6%, but worth only +1.9%.

**Called off the same evening (23 Dec).** The founder: "Just paper bets tomorrow no betmatic." LIVE_DAY is empty, so no harness order is sent on any day; the
sheet is still made and checked with BetMatic's dry run each morning, and scored on paper. A live day needs his own words again.

## Test 28: why the morning's edges were gone at night (25 Dec 2026, bw_paper.py look mode, runs 51589943436, 51593187161, 51593226434)

On 24 December the same model priced the same card twice, in the morning and after the last race, and disagreed with itself: the day's one 10% pick went
from a 26% edge to 5%, and the three other 5% picks to between -2.9% and 1.6%. Something on the card had changed in between.

**Track condition was my first guess, and it was wrong.** Blank, or filled with the track's usual, 2026 is the same: log loss with TAB 1.6772 either way, 10% bets
+18.5% (1,052) as stored, +18.8% (1,050) blank, +18.6% (1,053) usual.

**The horse's Betfair id was missing.** Every form input is looked up by it, and Betwatch has none on a card days ahead (253 of 253 runners on the next
card). A horse without one was looked up as a stranger. On 24 December all 27 races were rebuilt at once at 9:40am, about half an hour after TAB had finished opening, which
looks like the ids arriving; that timing is inferred, the ids themselves were not logged. The same two days priced three ways, after the event:

| day, card | runners with no past run | log loss alone | with TAB | TAB first | 5% picks | 10% picks |
|---|---|---|---|---|---|---|
| 23 Dec (37 races), ids blank | 77% | 1.8033 | 1.7244 | 1.7892 | 9 | 7 |
| 23 Dec, ids as given later | 13% | 1.7686 | 1.7212 | 1.7892 | 9 | 6 |
| 23 Dec, ids blank, found by name | 4% | 1.7581 | 1.7171 | 1.7892 | 9 | 6 |
| 24 Dec (27 races), ids blank | 60% | 1.7342 | 1.4389 | 1.5283 | 3 | 1 |
| 24 Dec, ids as given later | 7% | 1.7247 | 1.4381 | 1.5283 | 1 | 0 |
| 24 Dec, ids blank, found by name | 2% | 1.7122 | 1.4359 | 1.5283 | 1 | 0 |

So the prices barely moved overall, but the picks did, and picks are where the money goes. The paper bets of 23 and 24 December are not a fair test of the
model. The old model uses the same lookup, so its live record since 19 November may be affected too; that has not been measured. The backtests had the ids.
Fixed 25 December (bw_fast.known): a runner with no id takes the one its name last ran under; an id Betwatch gives is never replaced.

## Test 29: knowing each horse by its name, not its Betfair id (25 Dec 2026, runs 51598133561, 51598156354, 51603552599)

Test 28 turned up something bigger. **A Betfair id does not follow a horse.** The rows hold 17,510 names and 138,374 ids; a name with five runs or more has 10
ids over 27 runs (medians). Only 0.7% of ids are on more than one name, so an id hardly ever mixes horses up, but it loses most of a horse's past: form, ratings,
market strength and times all rested on it in every test so far. The key is now the name, falling back to the id. Everything rebuilt from scratch, same
inputs, same dates. 2026 at TAB's first price, bw_paper.py's re-score (trained to Dec 2025):

| | known by id | known by name |
|---|---|---|
| log loss with TAB (TAB first 1.7078) | 1.6772 | 1.6549 |
| log loss, our price alone | not measured on these races | 1.7050 |
| 10% edge | 1,052 bets, +18.5%, +194.9u | 4,031 bets, 1,154 winners, +23.8%, +960.8u |
| 5% edge | not recorded here | 5,917 bets, 1,708 winners, +18.4%, +1,087.6u |

**Trying to break it** (bw_proof.py, Test 25's checks, 10% edge, 2026, after deductions; its model has two seeds and its own rounds, so counts differ a little):

| check | bets, winners | returned (95% range) | worth at BSP (95% range) |
|---|---|---|---|
| all | 4,569, 1,248 | +26.9% (+/-10%) | +26.3% (+/-2.5%) |
| no race with a horse that ran under 20 hours before (a race listed twice) | 4,565, 1,248 | +27.0% (+/-10%) | +26.2% (+/-2.5%) |
| no later scratching | 3,605, 980 | +26.1% (+/-11%) | +25.2% (+/-2.7%) |
| **never told today's driver or the condition** | 2,222, 668 | **+13.9% (+/-10%)** | +18.7% (+/-3.4%) |
| without the best 1% by worth | 4,533, 1,239 | +24.7% (+/-10%) | +21.9% (+/-1.9%) |
| without the best 5% by worth | 4,393, 1,203 | +21.2% (+/-10%) | +15.0% (+/-1.6%) |
| TAB first over $15 | 667, 44 | +57.0% (+/-53%) | +58.5% (+/-12.6%) |
| live price rule, 1 minute late | 4,390, 1,192 | +26.8% (+/-10%) | +25.7% (+/-2.6%) |
| 5 minutes late | 3,974, 1,061 | +22.8% (+/-10%) | +23.4% (+/-2.7%) |
| 10 minutes late | 3,621, 940 | +19.5% (+/-11%) | +20.3% (+/-2.6%) |
| 30 minutes late | 3,085, 765 | +14.7% (+/-12%) | +16.0% (+/-2.7%) |

By state, returned and worth at BSP: VIC 1,068 bets, +24.0% / +30.1%; NSW 1,284, +38.5% / +35.8%; QLD 968, +20.3% / +24.7%; WA 759, +9.3% / +11.6%; SA 185, +23.0% / +14.7%;
TAS 274, +36.3% / +19.2%. Worth at BSP was above nil in each of the 11 months with BSP; 11 of 12 months returned a profit (July -4.7%). Jul to Dec 2025: 2,707
bets, +27.7%, worth +39.2%, but that half-year also set the rounds and the blend.

**What is left to worry about.** The stored card names the driver who finally drove. Hidden from the model, half the return goes; some of that is honest (the driver is
usually known at the open), some may be hindsight, so the live figure should lie between about +14% and +27%. Nothing here shows TAB would take the bets at size,
and 2026 has been looked at many times. Only new races settle it.

**23 and 24 December by name** (runs 51598156354, 51598133561), priced after the event from the final cards, so not paper bets. With TAB 1.6905 and 1.3511 against TAB first's
1.7892 and 1.5283 (37 and 27 races). At 10%: 19 bets, 6 winners, +2.9u and 9 bets, 2 winners, -3.3u; together 28 bets, 8 winners, **-0.4u**. All 28 closed shorter at TAB
than they opened (31% of all runners did), worth +52% at that close: far above the backtest's +21%, on two days, so not a figure to expect.

**The paper run knows horses by name from 25 December** (fk-harness-paper.yml, horse_key; id brings the old one back). Its record starts again from nil. LIVE_DAY
is still empty: nothing is sent.

## Test 30: the order sheet on the by-name model (25 Dec 2026, bw_sheet.py, run 51657991570)

Founder: "Do we need tab prices? Or can we do an order sheet". Test 27 again, horses known by name. TAB's opening share follows our price to the power 0.70 (within-race
R2 0.70, was 0.52), usual book 137%.

| 2026, 10% edge unless said | bets, winners | returned (95% range) | $ at $100 | worth at BSP |
|---|---|---|---|---|
| live rule at TAB's first price | 4,583, 1,252 | +26.9% (+/-10%) | +123,272 | +26.3% (+/-2.5%) |
| live rule, 1 minute later | 4,400, 1,195 | +27.1% (+/-10%) | +119,312 | +25.7% (+/-2.6%) |
| live rule, 5 minutes later | 3,988, 1,065 | +23.0% (+/-10%) | +91,660 | +23.5% (+/-2.7%) |
| **range sheet, 10%** | 3,752, 1,072 | **+23.3% (+/-8%)** | +87,521 | +24.1% (+/-2.3%) |
| - of them not live picks | 144, 31 | -17.4% (+/-31%) | -2,506 | +5.2% (+/-9.2%) |
| range sheet, 5% | 5,471, 1,581 | +19.5% (+/-7%) | +106,879 | +19.9% (+/-1.8%) |
| plain sheet, minimum only (1.4 x our price, chosen on 2025) | 8,882, 987 | +8.2% (+/-10%) | +72,689 | +11.3% (+/-1.9%) |

The 10% sheet catches 3,608 of the 4,583 live picks (79%, was 69%). By state, returned: VIC +20.7% (861), NSW +31.7% (1,058), QLD +20.7% (798), WA +8.7% (619), SA +30.9% (153), TAS
+10.1% (235). Jul to Dec 2025: 2,169 bets, +22.2%, worth +33.6%. It is 45,948 orders over 13,499 races, 3.4 a race, 8% of which fire: about 10 bets a day.

**Reading.** About level with betting five minutes after the open, whatever our own speed. A range still beats a minimum alone. As before the test is kind to the sheet: final drivers, and
every order filled at the first price. It is inside what the thoroughbred side found BetMatic can hand over in time (about 8 orders a race in about 6 seconds, docs/MARKET_OPENS.md), and
that side has shown a Market Open order does fire and bet at TAB; no harness order has yet. The sender's stop for a faulty sheet was 3 orders a race and would have refused this one:
it is 6 now. Nothing is live: LIVE_DAY is empty.

## Test 31: once TAB has to take the bet (25 Dec 2026, bw_mbl.py, run 51664454327)

Founder, of the thoroughbreds' accepted bets: "Yeah but that's MBL stuff, harness we might get knocked back a bunch", then "Do testing on MBL". The harness minimum bet rules begin
later than TAB's open: 10am on race day in Victoria and NSW; in Queensland, by a secondary source only, the last hour before the race (the official pages could not be opened from
here, only search summaries). In 2026 TAB had its whole field up a middle 155 minutes before 10am (a quarter under 139). So before the rule starts TAB may refuse. Same bets as
Test 29, 10% edge. "Left over" = a pick at TAB's first price whose price at that moment is still at least our minimum and under 1.25 x the first. "Capped" = the stake cut so a win
pays no more than 10 units ($500 at $50 a bet, the limit outside the big meetings).

| 2026 | bets, winners | returned (95% range) | worth at BSP | capped, on money staked |
|---|---|---|---|---|
| at TAB's first price | 4,572, 1,249 | +26.9% (+/-10%) | +26.2% (+/-2.5%) | +994u on 4,167u, +23.9% |
| **10:01am, left over (44% of the picks)** | 1,966, 430 | **+2.7% (+/-12%)** | +7.3% (+/-2.7%) | +45u on 1,782u, +2.5% |
| - VIC | 458, 106 | +5.8% (+/-27%) | +15.7% (+/-6.2%) | +4.6% |
| - NSW | 554, 96 | +5.2% (+/-26%) | +11.5% (+/-5.5%) | +5.2% |
| - QLD | 349, 105 | +10.6% (+/-24%) | +9.7% (+/-5.8%) | +8.0% |
| 10:01am, every runner priced again | 855, 211 | +28.1% (+/-42%) | +14.5% (+/-5.0%) | +8u on 791u, +1.0% |
| 59 minutes out, left over | 1,090, 230 | +5.4% (+/-24%) | -8.0% (+/-2.4%) | -47u on 1,005u, -4.7% |
| 59 minutes out, priced again | 128, 27 | -27.6% (+/-31%) | -0.8% (+/-10.2%) | -23.0% |

Jul to Dec 2025, left over at 10:01am: 1,032 bets, -0.5%, worth +10.9%. The +28.1% is longshots: capped it is +1.0%. At 10:01am the worth at BSP was +13.1% in the first half of
2026 and -1.1% in the second.

**Reading.** The minimum bet rule does not rescue the bets: by 10am 56% of the picks are gone and the rest are about break-even; an hour out there is nothing. The edge is at the
open, where nothing makes TAB take us. If TAB knocks back bets at random the return on the ones it takes stands and the units shrink in step (half taken, about half the units); if
it knocks back the best ones the return falls too, and no price history can show which. Retrying a knocked-back bet at 10am is worth little either way.

**What TAB has done with our harness bets so far** (read back from BetMatic, runs 51666813367 and 51667229310, reads only): 4 orders, all Albion Park. The $1 bet of 15 Dec was
taken at $2.50 and lost. The $50 of 18 Dec and the two of $100 on 19 Dec have NO bet record at all: nothing was staked. That is not a refusal by TAB, which would leave a record with
its message; BetMatic's notes say an empty record means no TAB session received the order. So the real harness loss is **$1, not the $151 reported before**, and
TAB has never yet been asked to take a harness bet above $1.

## Test 32: unit sizes (26 Dec 2026, bw_units.py, run 51848720565)

Founder: "do testing on different unit sizes". The bet sheet's own bets, VIC, NSW, QLD and TAS, 10% edge, TAB's first price; every plan stakes the same total. The rules (what
replaces flat, how a bank goes bust) were in the script before the run.

| 2026, 2,952 bets, 871 winners | units | return | worth at BSP | deepest fall | profit per unit of fall | worst month |
|---|---|---|---|---|---|---|
| flat (now) | +702 | +23.8% | +27.3% | 140 | 5.0 | -63 |
| to win a set amount | +680 | +23.0% | +21.6% | 55 | 12.3 | -11 |
| by our own chance (set before the open) | +770 | +26.1% | +26.9% | 99 | 7.8 | -40 |
| half stake over $10 | +697 | +23.6% | +26.5% | 124 | 5.6 | -48 |
| a win capped at 10 units | +702 | +23.8% | +26.4% | 128 | 5.5 | -54 |
| **by edge, to 50%** | +1,012 | +34.3% | +35.9% | 146 | 6.9 | -61 |
| **Kelly's shape** | +884 | +30.0% | +29.2% | 74 | 11.9 | -25 |

By edge and Kelly's shape beat flat on profit and on profit per unit of fall in Jul to Dec 2025 and in both halves of 2026, and pass the rule. Both need TAB's price to set the stake,
and the sheet goes in before there is one, so neither can be sent as it stands (Test 33). Only by edge is clear of flat beyond luck in 2026 (+5.1% to +16.3%); Kelly's shape is
-0.5% to +12.7%. By our own chance passes both profit tests but misses on worth by 0.5%: no.

By price, flat: under $8 is 72% of the bets and 80% of the profit. $1 to $3 +25.9% (667 bets), $3 to $5 +12.0% (773), $5 to $8 +43.5% (678), $8 to $12 +6.4% (377), $12 to $20 +24.3%
(341), $20 to $31 +29.9% (116).

The bank, flat, in units for a year: 44 for a 5% chance of not covering a day, 65 for 1%, at the tested return; 80 and 114 at half of it; 253 and 320 with no edge. **These are too kind.**
Days are drawn at random, which gives a 1 in 20 fall of 75, and the real order of 2026 had one of 140, all in the second half (+14.0% against +33.4% in the first). Bad days come together.
Use 140 units until there is a longer live record. A race day is a middle 8 bets, 1 day in 20 over 15, at most 26, all staked before a result. Longest run of losers: 30.

**Reading.** Flat stays for now. Size: 140 units is $3,500 at $25, $7,000 at $50, $14,000 at $100. What TAB does with bigger bets is not in here. Live on 26 Dec: 13 of 13 at $25 taken in full.

## Test 33: stakes set before the open, and fewer orders (26 Dec 2026, bw_orders.py, run 51850647192)

Follows Test 32. Fitted on Jul to Dec 2025, judged on 2026 (2,952 bets), rules in the script before the run.

| stake | units | return | minus flat (95%) | worth at BSP | deepest fall | worst month |
|---|---|---|---|---|---|---|
| flat (now) | +702 | +23.8% | | +27.3% | 140 | -63 |
| Kelly, guessed before the open | +770 | +26.1% | -4.7% to +9.4% | +26.4% | 72 | -25 |
| edge, guessed before the open | +724 | +24.5% | -0.1% to +1.5% | +27.3% | 135 | -59 |
| by our chance | +770 | +26.1% | -1.8% to +6.3% | +26.9% | 99 | -40 |
| to win a set amount at the lowest price | +789 | +26.7% | -3.7% to +9.5% | +25.9% | 66 | -19 |

No stake that can be sent before the open passes: each made a little more in both halves, none is clear of luck, and all are a touch below flat on worth at BSP, which the rule
does not allow. Flat stays. "To win a set amount" halves the deepest fall (140 to 66), so it is the one to come back to if the size of a losing run matters more than the return.

Leaving out orders with under a 1% chance of firing (the rule's pick) takes orders a race from 3.4 to 2.8, bets from 2,952 to 2,931 and profit from +702 to +723. Deeper cuts
fail the 2025 test. The chances are too high at the top (said 48%, fired 34%). Not live: the audit below shows the number of orders is not what we wait for.

## Audit of the first real morning, 26 Dec 2026 (BetMatic's own log, runs 51848775383 and 51852612512, reads only)

- 90 orders, 33 races, all four states. All in by 6:56:49am; the first race fired at 7:02:46. The least time an order had been waiting was 7 min 51 s.
- All 33 races fired and every order was looked at. 13 taken in full at $25, $325 in all; 77 were under our lowest price. No doubles, no knock-backs, no cuts. All 90 decisions agree with the sheet.
- **What we wait for is TAB's page.** BetMatic had each order within 4 s of firing (middle 2) and then found no price on TAB for a middle 30 s, 20 to 66. It looked about once a second.
  Once the price showed it decided in a middle 4 s (90% within 10, worst 22); the 13 bets took 2 to 10.
- It saw a price before Betwatch did in 27 of 33 races, by a middle 15 s an order. While Dubbo, Leeton and Albion Park opened together (7:35 to 7:43) that lead shrank from 23 to 8 s, and in
  six races Betwatch had the price first, by up to 27 s (Dubbo R1). So the blank ran longer when it was busy; the log does not say whether that is TAB or BetMatic.
- The one miss (Albion Park R2): Betwatch had the opening price at 7:42:00 and BetMatic's first price, at 7:42:12, was already the shorter one.
- The 13 bets against TAB's price about 8:50am: 10 shorter now, 2 longer, 1 the same; the price taken is an average 48% above it. The 77 not taken: 10%. Some of that is TAB moving because we bet.
- **The real gap: 8 of the 41 races in our four states opened on Tuesday night, three and a half days early, before we had any order in.**

This corrects what was said earlier the same morning, that BetMatic was slow and that fewer orders would fix it.

## Test 34: races TAB opens before race morning (26 Dec 2026, bw_early.py, run 51855582607)

The sheet is made on race morning and is in by about 5:45am. Every backtest up to here counted every race as if we could have had its opening price.

15,912 races in our four states since July 2025: 94% open on race morning (18% of those in the 6am hour, 71% in the 7am hour), 5% more than two days before. It is a Saturday thing: 35% of Saturday's
races open more than two days early, nearly all on the Tuesday between 3pm and 11pm; on every other day it is 0% to 3%.

| 2026, the sheet's bets by when the race opened | bets, winners | units | return | worth at BSP | deepest fall |
|---|---|---|---|---|---|
| any time (Tests 30, 32 and 33) | 2,952, 871 | +702 | +23.8% (+/-9%) | +27.3% | 140 |
| **race morning: what the live sheet can get** | 2,690, 782 | +559 | +20.8% (+/-9%) | +25.4% | 145 |
| early | 262, 89 | +143 | +54.6% (+/-39%) | +47.4% | 13 |

Jul to Dec 2025: race morning 1,616 bets, +351 units, +21.7%, worth +35.7%; early 113 bets, +33 units, +29.0%, worth +51.2%.

**Reading.** Quote the race-morning row for the live sheet: earlier totals were about a quarter too high in units (702 against 559). The early races are 9% of the bets and 20% of the profit; both
periods rate them better than the rest, on few bets. Only one of the 262 horses ran between the open and race day, so newer form is not what makes them look good. To get them the Saturday sheet
has to be in by about 2:30pm on the Tuesday. Not live.

## Sending days ahead: Tests 35 and 36 (26 Dec 2026)

Founder: "Send all to betmatic when fields come out as long as the send is quick from betmatic to fab". The send is quick: that morning's 13 bets were on
2 to 10 seconds after BetMatic could see a price. The card is the hard part. BetMatic's schedule has the fields about three days ahead but only track, race, start,
number and name; everything else was filled in from past runs (bw_thin.py). 662 races on 18 days of 2026, rules written first, bets at TAB's first price, our four states:

| card | bets | return | worth at BSP | good enough (rule 2) |
|---|---|---|---|---|
| as tested (full card, form to the day before) | 128 | -31.7% | +16.8% | |
| full card, form three days old | 126 | -33.3% | +19.1% | yes |
| BetMatic's fields only | 183 | -20.3% | -0.0% | **no** |
| + race name, class, distance | 175 | -25.2% | +0.8% | **no** |
| + driver and trainer | 131 | -5.1% | +17.2% | yes |
| + both | 125 | -32.8% | +19.0% | yes |

Every card lost money on these 18 days; at about 130 bets that says nothing either way, which is why the rule judges on BSP. (Test 35, the first run, gave the
same answer: -0.9% at BSP for BetMatic's fields, +16.9% as tested.) **Only the driver and trainer are missing.** So THIN_OK stays False and bw_ahead.py
(fk-harness-ahead.yml, every 3 minutes from late morning) sends only races Betwatch has a full, unpriced card for.

How often is that (bw_created.py, run 51867876081, ten weeks of Saturdays and Tuesdays)? Races TAB opens on race day: Betwatch had 100% of Saturday's (made a day
ahead, middle) and 96% of Tuesday's before the open. Races TAB opens DAYS ahead: 0 of 117. Betwatch makes those races at the moment TAB opens them, so its card can never be in time.

Other sources of drivers looked at: TAB's site refuses GitHub's runners (403 and 500; not worked around); harness.org.au needs approval; Racing Queensland's meeting pages
exist days ahead, but the runners on them come from a licensed form company's widget and the form guide links to harness.org.au. None is used. Open: permission from
harness.org.au's owners, or Betwatch loading harness cards when fields are released.

**All states and $100 a bet, 28 December 2026.** WA and SA had been left out on Test 25 (the old model: WA -9.5%, SA -18.0% on 17 bets), which the new model made out of date: its
sheet returned +8.7% in WA (619 bets) and +30.9% in SA (153). Told that, and advised to add SA but keep WA on paper as the weakest state, the founder chose: "Nope add all, and also $100
units". The switch is $100 a bet in VIC, QLD, NSW, TAS, SA and WA, every day, from the races of 29 December (every race of the 28th had opened). Real bets so far were 19 settled at $25: 6
winners, +$127.00, +26.7%; the earlier plan was to look at a bigger stake after 50.

## Test 37: Kelly before the open, in price steps (28 Dec 2026, bw_ladder.py, runs 52189257615 and 52191073459)

Founder: "Im surprised different Kelly stakings don't help us get a better ROI". Test 32 had said they do, and Test 33 that none could be sent before the open. An order carries a lowest and a
highest price, so a horse can have several orders, one for each step of price with its own stake. Six live states, races opened on race morning, steps fitted on Jul to Dec 2025, same total staked.
(The first run printed the main table and then stopped on a slip in the ending; the second, with the slip fixed and nothing else changed, gave the same table and the rest.)

| 2026, 3,443 bets, 973 winners | units | return | minus flat (95%) | worth at BSP | deepest fall |
|---|---|---|---|---|---|
| flat (now) | +753 | +21.9% | | +22.5% | 108 |
| Kelly, 3 steps | +819 | +23.8% | -4.3% to +7.9% | +23.0% | 73 |
| edge, 3 steps | +950 | +27.6% | +1.9% to +9.8% | +28.2% | 115 |

All four step plans passed Test 32's rule. Not used as it stands: BetMatic keeps retrying an order whose price is over its ceiling (docs/BETMATIC_RUNDOWN.md), so a price moving between two steps
could bet a horse twice or not at all.

## Test 38: the thoroughbreds' ladder with harness's own numbers (28 Dec 2026, bw_ladder2.py, run 52191443963)

From docs/STAKING_AND_ORDERS.md: every order on a horse has the same highest price and carries only the extra stake its lowest price has earned, at 1, 1.25, 1.5 and 2 times the horse's lowest
price. No horse over 3 times the average stake. Rules in the script before the run.

| | units | return | minus flat (95%) | worth at BSP | deepest fall | biggest bet |
|---|---|---|---|---|---|---|
| Jul to Dec 2025 (1,990 bets), flat | +486 | +24.4% | | +32.4% | 39 | 1.0 |
| - edge ladder | +553 | +27.8% | -1.3% to +8.1% | +37.3% | 42 | 1.7 |
| 2026 (3,443 bets), flat | +753 | +21.9% | | +22.5% | 108 | 1.0 |
| - Kelly ladder | +831 | +24.1% | -3.8% to +8.3% | +22.3% | 81 | 2.6 |
| - root ladder (the thoroughbreds' shape) | +822 | +23.9% | -4.1% to +8.0% | +22.1% | 80 | 2.5 |
| **- edge ladder** | **+920** | **+26.7%** | +1.5% to +8.1% | +26.7% | 110 | 1.8 |

**The edge ladder passes and is the one chosen**: more profit and more per unit of fall in all three periods, worth at BSP +4.3%. Kelly's and the root shape pass on profit but not on worth (-0.2% and
-0.4%). Every state is better than flat: VIC +38.0% (from +30.8%), NSW +37.4% (+32.3%), QLD +15.3% (+11.5%), TAS +12.2% (+5.8%), SA +44.3% (+37.4%), WA +7.7% (+6.9%).

At $100 on average: 1 bet in 10 under $68, middle $81, 1 in 10 over $160, most $173; a day's stakes middle $845, 1 day in 20 over $1,821, most $3,178 (flat: $900, $1,900, $3,200). It takes 9.1
orders a race against 3.4, too many for the bot; **with only our 3 shortest runners it is 7.7, 1 race in 20 over 9, and nothing is lost**: 3,358 of the 3,443 bets, +27.5%, 101% of the profit.

Our chances are honest, which staking by edge needs (docs/STAKING_AND_ORDERS.md, section 6): said 7.4 / 15.0 / 24.7 / 34.6 / 44.6 / 61.9%, won 7.9 / 15.2 / 24.2 / 32.8 / 45.1 / 61.5%.

**What it does not do:** make the losing runs shorter (110 units against 108: about $11,000 at $100). Nor can it see TAB cutting a bigger bet, or a second order getting a worse price than the first.

### The ladder in the live sender: LIVE since 28 Dec 2026, about noon, for the races of 29 December on

Then: "Yep so next Betmatic orders and any live ones are ladder". Before the switch, practice sheets with nothing sent (runs 52196593550 and 52196596305): BetMatic's check accepted all 790 ladder
orders (28 Dec 175, 29 Dec 294, 30 Dec 321), 6.7 to 7.0 orders a race, at most 9, never over 3 horses a race or 1.73 units a horse; the 2026 re-score was 1.6546 against the tested 1.6549.

**Test 38 run again to print the scale (run 52194891069): 3.4632, the cap never reached (0 of 2,025 bets).** The table came out a little different, because five more Tasmanian races of sectionals had
arrived and the run was on another kind of machine, so the model was not built quite the same. 2026: flat +20.1% (+688 units, fall 116), edge ladder **+24.9%** (+852 units, fall 114, worth at BSP
+27.1% against +22.8%, 95% gain +1.7% to +8.0%); only our 3 shortest +26.6%. The gain over flat is 4.8 points both times and all three periods pass again. Expect the lower figures: a rebuild moves
the return by a couple of points either way.

Asked "Do you want me to switch the real harness bets from flat $100 to the edge ladder, averaging $100 a bet, from tomorrow's races?", the founder said: "Yes build and send to betmatic".

- **The sheet** (`bw_paper.ladders`): the flat sheet's own price range for each horse, only our 3 shortest runners a race, cut at 1, 1.25, 1.5 and 2 times the lowest price. What should be on at each
  step comes from the backtest's own functions (`known`, `ladder`), in units = 3.46 x edge, the edge counted to 50%. Each order carries only what the ones before it have not; an extra under 0.05 units
  waits for the next step. `test_bw_ladder.py`: over 70,091 opening prices on made-up races, live and backtest are never more than 0.027 units apart.
- **The sender** (`bw_send.py`): up to four orders a horse, labels ending -s1 to -s4, one highest price. A step is replaced only when it moves. Once any order of a horse has fired or will not cancel,
  that horse gets nothing more. Every horse's first order goes before any second one, biggest first, 60 at a time. A sheet over 10.5 orders a race, over 3 horses a race, over 1.8 units a horse, or with
  two highest prices on a horse is not sent at all.
- **The switch** (`live_switch.json`): `"stakes": "ladder"`, read every poll. Take it out, or write "flat", and what is waiting is cancelled and flat $100 goes back on.
- The days-ahead run and the morning run use the same ladder, and each takes over or replaces the other's orders step by step.

## Test 39: drivers and trainers from Betwatch's beta feed (29 Dec 2026)

Founder, waiting for the morning's cards: "Can we pull drivers and trainers from somewhere else". Betwatch's beta feed (same company, the founder's own key, own use) had them
all along: at 6:19am on 29 Dec it held all 44 of the day's harness races, 44 for the next day, 19 and 6 for the two after, with drivers and trainers; the feed the
model uses held none of them. It writes the details its own way, so they were compared before anything else (bw_beta.py, counts only):

| day | horses in both | driver the same person | trainer the same person | of the drivers that differ |
|---|---|---|---|---|
| 28 Dec | 254 | 87.0% | 98.8% | 15 of 33 on scratched horses |
| 26 Dec | 488 | 94.3% | 99.8% | 28 of 28 on scratched horses |
| 12 Sep | 415 | 81.9% | 97.8% | 22 of 75 on scratched horses |

Track, number, distance, start and scratchings agree. First names are in full (the first feed has an initial), the barrier is the gate and not the handicap, and the race's name and
class are written another way, so only driver, trainer and distance are taken. Its history has nothing for May or January 2026.
Rules for the test are at the top of research/harness/bw_beta_test.py, written before any result. Nothing is sent from this feed unless it passes.

**Result (run 52368869568): it passes rule 2.** The beta feed held 15 of the 18 days picked (29 Aug to 21 Dec 2026; 10 Saturdays), 583 races priced every way, flat stakes, all six states:

| card | bets, winners | units | return at TAB's first price | worth at BSP | units at BSP | bets shared with as tested |
|---|---|---|---|---|---|---|
| as tested (full card) | 162, 44 | +15.1 | +9.3% | +27.6% | +31.8 | 162 |
| beta card | 159, 44 | +8.3 | +5.2% | +23.1% | +26.6 | 127 |
| thin card, the usual feed's drivers and trainers | 149, 40 | +8.6 | +5.8% | +26.6% | +28.4 | 134 |

Needed: at least +18.4% at BSP and +15.9 units; it had +23.1% and +26.6. It is a little worse than the full card (log loss 1.7493 against 1.7238), so the usual card is used wherever
it is there in time. Not tested: a driver changed between the days-ahead card and the race (the beta's history shows each race as it ended up), and the ladder's stakes.
Mildura, 29 Dec: the founder asked for it from the beta feed at 6:48am, then stopped it at about 6:55am until the test was in; that run was cancelled while building and sent nothing.
Nothing is sent from this feed without his yes.

**Switched on, 29 Dec 2026.** Told the result, the founder said yes to two things: Mildura that day from the beta feed (78 orders on by 7:22am), and the days-ahead sender from it once a practice run
was clean. The first practice of the morning run was not: the beta feed lists the Maitland meeting a second time as Newcastle, so 9 races would have been ordered twice, and its self-test failed. A
meeting listed under two names is now used once. The second practices were clean: today 10 of 35 races on the beta card, self-test agrees; tomorrow 312 orders, 31 Dec 114, 1 Jan 33, all accepted by
BetMatic's check. It is on in the morning run too, which clears and sends each day's orders again. A day whose self-test fails is not sent.

## Orders stay on until each market opens, 29 Dec 2026

The founder: "keep orders open if the market hasn't opened". There is no 10:50am cut-off any more. A run lasts under six hours, so
several run in turn from 5:12am to 10:45pm: each one ends with its orders still waiting and the next takes them over as they stand.
Orders are cleared only once every race that day has opened or started, or at 10:45pm. An order still waiting three minutes after its own race opened
is cancelled, as before. Checked with a pretend BetMatic (6 orders handed over: none cancelled, none doubled) and a practice that sent
nothing (35 races, 25 already open and 10 still shut; self-test agrees; 13 polls). The first practice crashed on a name clash; fixed.

**A moved meeting (29 Dec 2026).** Mildura was moved from Tuesday evening to Wednesday afternoon for the heat (HRV, 27 Dec). The usual feed was right to
leave it out on Tuesday; the beta feed listed it on both days, so orders sat on a meeting that was not being run (none could fire). A beta race that one of
the next three days lists again, same track and half the horses or more, is now left out of the earlier day.

## Test 40: a rough check of South Australia's sectionals (30 Dec 2026, bw_sa.py, run 52673637002)

The founder said yes to a rough check of SA's 2026 sectionals (107 meetings, 834 races, 8 March to 26 December, typed from Harness Racing SA's PDFs into the private harness-data repository;
personal modelling only). Rough because the tables hold no race before 2026: the model could not learn from them, and nothing could be tuned on them.

**Method.** The live paper model as it stands, taught on races before 2026 with no SA sectionals, priced SA's 2026 races as now, and again with each horse's EARLIER SA runs filled in: last 800m, last
400m, whole time and metres beaten. The 400m position is used only in races that pass every check; four runners with junk times or no usable time are left out. A timed track also lets a horse's
earlier Victorian, Queensland and Tasmanian runs count there, so the gain below is not all from the SA tables. Checks: rebuilt without SA, every input equals the live model's; all 6,579 runners were
found in Betwatch with the same winner in every race; the count of horses with an earlier timed run was worked out again separately and agreed (825 races with half the field or more).

| 831 SA races, log loss (lower is better) | now | with SA's | difference (95% range) |
|---|---|---|---|
| our price alone | 1.5971 | 1.5703 | -0.0268 (-0.0431 to -0.0122) |
| - first half (389) / second half (442) | 1.6119 / 1.5841 | 1.5860 / 1.5566 | -0.0259 / -0.0275, both ranges below nil |
| with TAB's first price, weighed as now | 1.5396 | 1.5317 | -0.0078 (-0.0158 to -0.0008) |
| - first half / second half | 1.5360 / 1.5427 | 1.5277 / 1.5352 | -0.0082 / -0.0075, both ranges cross nil |
| with TAB's first price, weighed as at the timed tracks | 1.5396 | 1.5340 | -0.0055 (-0.0150 to +0.0036) |

TAB's first price alone scores 1.5711 there. Other states (12,560 races): no change (-0.0001).

| bets at TAB's first price, after deductions | bets, winners | units | ROI |
|---|---|---|---|
| now, 10% edge | 121, 42 | +40.0 | +33.1% |
| with SA's, weighed as now, 10% | 107, 43 | +39.8 | +37.2% |
| with SA's, weighed as at the timed tracks, 10% | 158, 66 | +38.6 | +24.5% |
| now, 5% edge | 191, 59 | +15.0 | +7.8% |
| with SA's, weighed as now, 5% | 171, 62 | +30.1 | +17.6% |
| with SA's, weighed as at the timed tracks, 5% | 277, 124 | +61.4 | +22.1% |

**Reading.** They look worth having: our own price gets better in both halves, by about as much as the rest of the inputs left it behind TAB. At the 10% edge we bet at, the units did not move, and 107 to
158 bets cannot tell the versions apart. **Decision:** not in the live model. The proper test waits for SA's 2025 meetings (then 2024), so the weights can be fitted before 2026 as they were for the
other states. Live use would also need each new SA meeting read into the tables as it is published.

## Test 41: the proper test of South Australia's sectionals (31 Dec 2026, bw_sa2.py, run 52827650251)

SA's tables now run from August 2018 to 26 December 2026 (2023 to 2025 in full), so the model could learn from them. The founder's words on the last missing files: "surely 2015 doesn't matter".

**Method.** The live paper model built twice on the same races: as it is, and with SA's last 800m, last 400m, whole time, metres beaten and (in races that pass every check) 400m position among its
inputs from the start. Trees on races before 2026, the weight against TAB's price on July to December 2025, 2026 scored once. Checks: 64,170 of 64,178 runners read, same winner as Betwatch in every
race both list, the same 157 inputs in both versions. Whether SA gets weights of its own was settled on July to December 2025, before 2026 was scored: it does (1.5876 against 1.5894 with the shared ones).

**The rule, set before the run.** SA goes in only if, on SA's 2026 races, the price with TAB's is better in both halves of the year, the 95% range of the year's gain leaves out nil, and the other
states are not worse beyond their own range.

| 2026 log loss (lower is better), with TAB's first price | races | now | with SA's | difference (95% range) |
|---|---|---|---|---|
| SA, timed | 1,016 | 1.5510 | 1.5432 | -0.0078 (-0.0161 to +0.0005) |
| - first half | 485 | 1.5881 | 1.5764 | -0.0117 (-0.0216 to -0.0015) |
| - second half | 531 | 1.5171 | 1.5129 | -0.0043 (-0.0169 to +0.0082) |
| Queensland | 2,582 | 1.5714 | 1.5741 | +0.0027 (+0.0011 to +0.0042) |
| all states but SA | 12,598 | 1.6635 | 1.6642 | +0.0008 (+0.0001 to +0.0014) |
| all | 13,674 | 1.6543 | 1.6544 | +0.0001 (-0.0008 to +0.0009) |

Our price alone on SA's timed races: 1.6055 to 1.5737, -0.0318 (-0.0481 to -0.0165), better in both halves. TAB's first price alone scores 1.5802 there.

| bets at TAB's first price, after deductions | bets, winners | units | ROI (95% range) | worth at TAB's last |
|---|---|---|---|---|
| SA now, 10% edge | 144, 52 | +54.5 | +37.8% (+/-34) | +8.7% |
| SA with SA's, own weights, 10% | 115, 36 | +22.9 | +19.9% (+/-36) | +31.5% |
| SA with SA's, shared weights, 10% | 167, 65 | +42.4 | +25.4% (+/-27) | +15.0% |
| SA now, 5% edge | 234, 73 | +19.1 | +8.2% (+/-23) | +6.3% |
| SA with SA's, own weights, 5% | 205, 57 | +17.1 | +8.4% (+/-27) | +17.8% |
| all but SA now, 10% | 3,987, 1,133 | +947.9 | +23.8% (+/-10) | +22.5% |
| all but SA with SA's, 10% | 3,897, 1,082 | +1,035.5 | +26.6% (+/-10) | +23.4% |

**Reading.** Passed: better in both halves. Failed: the year's gain just touches nil, and the other states got slightly worse, Queensland beyond its own range. The gain in SA is real for our own price
and small once TAB's is in, the same size as in Test 40, but the SA races are mostly the same ones, so that is not a second proof. Bets at 10% made fewer units and were worth more at TAB's last price;
too few to settle it. **Decision:** not in the live model. Using it for SA's races only would take away the harm elsewhere, but that idea came after seeing 2026, so it can only be judged on races still to come.

**Tracked from 31 Dec 2026, on paper only** (bw_sa_track.py; the founder, asked about running it on paper for SA's races only: "No no betmatic order just track them"). Frozen as above, SA's own weights
0.50/0.65, scored on SA races from 31 December 2026 beside the model as it is. Each run also repeats 2026 up to 30 December, which has to match the table above.

**How much two runs of the same test differ** (runs 52832997908 and 52840554333, the tracker's check of the same 1,016 SA races, same data). GitHub's machines do not grow quite the same trees each time:

| run | now: log loss | now: 10% bets, units | with SA's: log loss | with SA's: 10% bets, units | with SA's: the 5 to 10% bets alone |
|---|---|---|---|---|---|
| Test 41 | 1.5510 | 144, +54.5 | 1.5432 | 115, +22.9 | 90, -5.8 |
| check 1 | 1.5510 | 144, +54.5 | 1.5436 | 119, +19.0 | 81, -1.7 |
| check 2 | 1.5501 | 148, +55.9 | 1.5433 | 117, +25.5 | 94, +7.4 |

So a handful of bets and several units are the luck of the run. SA's gain came out at -0.0078, -0.0074 and -0.0068: the decision stands. The 5 to 10% bets are about break-even in SA, not clearly losing.

## Test 42: the live model averaged over 8 builds instead of 2 (31 Dec 2026, bw_seeds.py, run 52848479419)

Test 41's repeats showed the model comes out a little different each time it is built. Here it was built from 8 seeds and priced as four separate pairs (what ran live, four times over), two fours and all
eight; weights against TAB's price fitted on July to December 2025 for each group; 13,674 races of 2026 scored once. **The rule, set before the run:** 8 go live if the price with TAB's beats the pairs'
average in both halves of the year and the 95% range leaves out nil.

| builds | log loss with TAB | ours alone | 10% bets | units | ROI | worth at TAB's last |
|---|---|---|---|---|---|---|
| 2 (four different pairs) | 1.6543 to 1.6550 | 1.7034 to 1.7048 | 4,053 to 4,145 | +972 to +1,091 | +23.8% to +26.9% | +21.9% to +22.4% |
| 4 (two) | 1.6542, 1.6549 | 1.7030, 1.7042 | 4,092, 4,043 | +1,021, +1,057 | +25.0%, +26.2% | +22.2%, +22.3% |
| 8 | 1.6545 | 1.7034 | 4,042 | +1,046 | +25.9% | +22.4% |

Against the pairs' average, 8 builds: -0.0002 with TAB, in both halves and every state; ours alone -0.0007. **Passed, but the rule was too easy:** averaging builds beats the average of the same builds
almost by arithmetic, so the narrow range (-0.00021 to -0.00020) shows nothing beyond that. The gain in price is tiny and the profit is the same within luck. What it does buy is steadiness: two models of 2
builds share only 81% of the bets either makes, two of 4 share 87%. **Decision:** 8 builds, made once by bw_trees.py and stored, for the paper model. Every run of a day then prices alike, and a run is ready
about 10 minutes sooner because it builds nothing. If the stored trees are missing, or do not score 2025 as they did when made, the run builds its own 2 as before.
