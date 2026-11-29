# The weekly schedule: acceptances out, TAB opens, when we price (24-30 Nov 2026)

Founder, 23 Nov 2026: "Lets check for the next week ... do it for every state so we know exactly when we have to do all
of them". Built 30 Nov from one week of fk-fields-watch.yml (every state, every 15 minutes, about 6am to 11:40pm
Melbourne, the first time Form King's meeting status showed FINAL_FIELDS) and Betwatch's TAB first price per meeting
(the earliest race's first TAB price). Melbourne time throughout. The long-run opens (17 months) are in
docs/MARKET_OPENS.md; this file adds the acceptance side for one week and checks our pricing runs against both.

Limits, stated once: one week is one week (a carnival or a public holiday moves everything); the watch started Mon 23
10:09am, so Tuesday 24's acceptances (out the Friday before) are not in it; it sees a status change at 15-minute
resolution and only while it runs; and Form King's status can lag the fields themselves (Geelong was priced at 11:21am
Mon 23 from complete fields, two hours before the status read FINAL_FIELDS; Sandown 30 minutes before).

## Victoria

| Race day | This week | Acceptances out | TAB opened | Window | Long-run open (median) | Our first sheet | Against the open |
|---|---|---|---|---|---|---|---|
| Mon | Kyneton 30 | Fri 11:14am | Sat 11:56am | 25h | Sat 9:36am | Fri 11:26am | before |
| Tue | Ararat 24 | (Fri, before the watch) | Sat 21 10:05am | - | Sat 9:58am | Sat 21 11:20am | MISSED by 1h15 (the reason the window went to four days on 23 Nov) |
| Tue | Bendigo 1 Dec | Fri 11:14am | (next week) | - | Sat 9:58am | Fri 11:26am | before (open not yet measured) |
| Wed | Geelong 25 | Mon 1:23pm | Mon 2:32pm | 1.2h | Mon 2:36pm metro, 2:43pm country | Mon 11:21am | before |
| Wed | Sandown Lakeside 2 Dec | still at weights Mon 10:30am | (next week) | - | Mon 2:36pm | - | - |
| Thu | Mornington 26 | Tue 11:14am | Tue 3:45pm | 4.5h | Tue 3:38pm | Tue 11:21am | before |
| Fri | Pakenham 27 | Wed 11:15am | Wed 3:52pm | 4.6h | Wed 3:49pm | Wed 11:23am | before |
| Fri | Wodonga 27 | Wed 11:15am | Fri 8:06am (race morning) | 45h | Wed 3:49pm | Wed 11:23am | before |
| Sat metro | Sandown Hillside 28 | Wed 11:30am | Wed 12:41pm | 1.2h | Wed 12:32pm | Wed 11:02am | before |
| Sat country | Yarra Valley 28 | Thu 10:14am | Sat 8:00am (race morning) | 46h | Fri 3:35pm | Thu 11:27am | before |
| Sat country | Woolamai 28 | Thu 11:14am | not on TAB | - | - | Thu 11:27am | - |
| Sun country | Traralgon 29 | Thu 11:14am | Thu 1:31pm | 2.3h | Fri 10:52am | Thu 11:27am | before |
| Sun country | Warrnambool 29 | Tue 12:56pm | Fri 10:13am | 69h | Fri 10:52am | Wed 10:48am | before |

What it means for Victoria:
- Acceptances come out late morning, almost always 10:15 to 11:30am: two days before for Wednesday to Saturday country
  meetings, Wednesday for Saturday metro, Thursday for Sunday (Warrnambool this week came out on the Tuesday), and
  Friday for Monday and Tuesday. The 11:15 run lands on them.
- The tight windows are Saturday metro (acceptances Wed about 11:30am, TAB about 12:30-12:45pm: about an hour) and
  Wednesday meetings (acceptances Mon 11am to 1:30pm, TAB about 2:30pm: one to two hours). The :45 checks are what
  cover these: an 11:15 run alone misses an 11:30 acceptance until 12:15, close to the Saturday metro open.
- Monday and Tuesday meetings must be priced on the Friday (acceptances Fri about 11:15am, TAB Sat about 9:30-10am).
  The four-day window does this; Ararat on 21 Nov, priced Saturday 11:20am after a 10:05am open, is what it fixed.
- This week every Victorian meeting with acceptances inside the watch was priced before TAB opened.

## Other states (we price none of them yet; this is what the same runs would have done)

| State | Race day | This week | Acceptances out | TAB opened | Window |
|---|---|---|---|---|---|
| NSW | Mon | Tamworth 30, Sapphire Coast 30 | Thu 10:29-11:14am | Sat 10:12am, Sun 10:10am | 47-72h |
| NSW | Tue | Tamworth 24 | (Fri, before the watch) | Sat 21 10:03am | - |
| NSW | Wed | Wyong 25 | Mon 1:23pm | Mon 2:13pm | 0.8h |
| NSW | Thu | Hawkesbury 26 | Tue 12:11pm | Tue 3:21pm | 3.2h |
| NSW | Fri | Canterbury, Queanbeyan, Muswellbrook 27 | Wed 10:14-11:15am | Wed 3:34-4:30pm (Muswellbrook Thu 9:28am) | 5-23h |
| NSW | Sat metro | Rosehill 28 | Wed 11:30am | Wed 12:40pm | 1.2h |
| NSW | Sat country | Kembla Grange, Kempsey, Wagga 28 | Thu 10:14am-12:11pm | Fri 6:55-10:18am | 19-24h |
| NSW | Sun | Newcastle, Grafton 29 | Thu 10:14-11:14am | Fri 10:29am, Sat 9:43am | 23-48h |
| QLD | Wed | Ipswich 25 | Mon 1:23pm | Tue 10:00am | 21h |
| QLD | Thu | Rockhampton 26 | Tue 1:27pm | Wed 1:23pm | 24h |
| QLD | Fri | Sunshine Coast, Cairns 27 | Wed 11:30am-1:11pm | Thu 10:28am, Fri 8:37am | 23-43h |
| QLD | Sat metro | Doomben 28 | Wed 12:26pm | Wed 1:43pm | 1.3h |
| QLD | Sat country | Toowoomba 28 | Thu 11:14am | Fri 2:05pm | 27h |
| QLD | Sun | Sunshine Coast 29 | Thu 11:55am | Sun 8:44am | 69h |
| SA | Wed | Strathalbyn 25 | Mon 10:09am or earlier | Tue 2:36pm | 28h |
| SA | Fri | Mount Gambier 27 | Wed 11:15am | Thu 12:09pm | 25h |
| SA | Sat metro | Morphettville Parks 28 | Wed 11:30am | Wed 3:31pm | 4.0h |
| WA | Wed | Albany 25 | Mon 1:23pm | Tue 9:43am | 20h |
| WA | Thu | Geraldton 26 | Mon 5:26pm | Wed 10:09am | 41h |
| WA | Sat metro | Ascot 28 | Wed 2:27pm | Wed 3:20pm | 0.9h |
| WA | Sun | Bunbury 29 | Thu 11:55am | Fri 5:38pm | 30h |
| TAS | Wed | Launceston 25 | Mon 1:23pm | Tue 9:24am | 20h |
| TAS | Sun | Hobart 29 | Thu 10:14am | Sat 9:59am | 48h |
| NT | Sat | Darwin 28 | Wed 11:56am | Fri 10:18am | 46h |

The same 11:15 run, hourly catch-ups to 4:15 and :45 checks to 4:45pm, over four days ahead, would have priced every one
of these before TAB opened. The windows under two hours are the metro Saturdays (Rosehill 1.2h, Doomben 1.3h, Ascot
0.9h with acceptances at 2:27pm) and NSW's Wednesday (Wyong 0.8h); an acceptance after 4:45pm (Geraldton, Mon 5:26pm)
waits for the next day's 11:15 run, which was still a day before its open. Tuesday meetings in every state open on the
Saturday, so they are priced on the Friday.

## The watch

fk-fields-watch.yml ran 22 Nov to 30 Nov: 23 runs, about 500 checks at 1 credit each (the last run, started 5:56am
Mon 30, was left to finish at about 11:45am). Its scheduled task was switched off on 30 Nov.
