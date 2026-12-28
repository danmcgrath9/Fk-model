# BetMatic tickets to raise (7)

Do them while the bot is running, and before the bot is updated.

1. Go to https://betmatic.app/my-bets, tap the funnel and set Meeting Date to the day shown.
2. Find the card by its stake and price. Cards are dated when the order was sent (24 Dec).
3. Expand it, then View machine logs, then Create support ticket. Issue: Other. Keep the logs attached.
4. Check the ID after "Add Tasks" matches, paste the text, Submit.

If time is short, do 1, 3 and 5: that covers each problem once.

## Meeting Date 29 Dec

### 1. Silver Serenade, Corowa R1 #2: $245 @ 2.67, sent 24/12 06:59, ID 14277788

    Market open delay. Triggered 10:17:31am 28 Dec, first odds check 10:17:39, then price=0 about once a second until 10:18:11, when it showed $3.10. Bet placed 10:18:27.

### 2. Egotistic, Bowraville R4 #6: $145 @ 4.49, sent 24/12 07:07, ID 14277938

    Market open delay. Triggered 10:42:50am 28 Dec, first odds check 10:42:55, then price=0 about once a second until 10:43:40, when it showed $4.60. Bet placed 10:43:54.

## Meeting Date 28 Dec

### 3. Ratnaraj, Naracoorte R5 #8: $40 @ 14.30, sent 24/12 about 11:25, ID 14279838

    Missed bet. The bot had this order by 8:26:00am 28 Dec and the horse opened at $16 at about 8:26:18. The first price check I can see is at 8:27:36, when it was $10 and under my $14.30 minimum. The bot was retrying orders on a scratched runner in Race 4 in between.

### 4. Ratnaraj, Naracoorte R5 #8: $10 @ 17.88, sent 24/12 about 11:25, ID 14279933

    Same delay as 14279838. This order's $17.88 minimum was above the $16 opening price, so it would not have bet, but its first price check was held up in the same way.

### 5, 6 and 7. Shaddap, Naracoorte R4 #6, sent 24/12 about 11:25 (same text for all three)

- $96 @ 6.34, ID 14279818
- $22 @ 7.92, ID 14279896
- $118 @ 10.71, ID 14279866

    This runner was scratched before the market opened on 28 Dec, but the bot kept retrying the order, up to 60 times, with "The runner was scratched". I think it held up my Race 5 orders (14279838 and 14279933).
