# Sending rules

**Nothing is sent without the founder's "send" on the exact final text (founder, 27 Oct 2026: "Never do that again, always ask send").**

Applies to every email, message, reply, tweet and bet. An instruction to send something ("ask him the issue", "send it about the ones that didn't fire") is a request for a draft, not permission to send it. Show the final text, wait for "send", then send exactly that text.

Broken on 27 Oct: a follow-up to BetMatic support about the Warrnambool Market Open orders was sent without the founder seeing the wording first.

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

Founder, 4:40pm: "Yeah let's do $1 practices on those starting next open." TAB stays the only bookie with real stakes.

- One $1 order a top-3 horse, at that horse's lowest minimum, as a Market Open order to the Sportsbet session
  (`scripts/sportsbet_practice.py` writes `PREFIX-sportsbet-practice.csv`; fk-betmatic `unit` 1, `bookie` Sportsbet;
  labels end `-sb`). 269 orders across the 13 meetings unopened that afternoon.
- It answers four things: does BetMatic fire at Sportsbet's open, how many seconds after, does Sportsbet accept, and does a
  second running session slow the TAB one.
- Not sent until BetMatic shows a Sportsbet session with its bot running (the send refuses otherwise, and that refusal is
  not bypassed). A new meeting gets its practice sheet after its TAB orders are on, never before.
- Ladbrokes has no session on BetMatic, so there is no practice there. Real stakes at Sportsbet need the founder's word.
