# How the thoroughbred model stakes and places its orders

For the greyhound and harness models. As at Mon 28 Dec 2026. How BetMatic itself behaves is in `docs/BETMATIC_RUNDOWN.md`.

## In short

1. Work out our price for every runner.
2. Turn it into a minimum price, with an edge built in.
3. Use Kelly to size the bet at each price the market could open at.
4. Send those sizes as a ladder of orders before TAB opens. TAB's opening price decides how many fire.

We never need to know TAB's price before we send. The ladder already holds the right stake for each one.

## 1. The chance we stake on

We don't bet on our raw chance. We pull it part of the way towards the market, because the market knows things we don't.

    chance at price t = p^0.82 x t^-0.22          (p = our chance = 1 / our price)

Example: we rate a horse $2.26, which is 44%. At an open of $3.10 we stake as if it is 40%.

## 2. The minimum price

A bet needs chance x price of at least 1.2 (a 20% edge), or 1.15 when TAB opens it under $4. Solved for the price:

    minimum = shade x (1.2 / p^0.82)^(1/0.78)     shade = 0.95 (1.05 in QLD and WA)

| our price | minimum if it opens $4 or more | minimum if it opens under $4 |
|---|---|---|
| $2.26 | $4.00 | $2.67 |
| $6.75 | $8.93 | |
| $10 | $13.51 | |

The highest price we take is 6x our price. Past that, the price is telling us something is wrong.

## 3. The stake

    k     = (sqrt(chance x price) - 1) / (price - 1)
    units = 78 x k, never more than 10 units       1 unit = $50

It is Kelly with the edge cut down first (that is the square root). On a bank of 100 units it works out at about
**35% to 37% of full Kelly**.

| our price | TAB opens | full Kelly, 100-unit bank | we stake |
|---|---|---|---|
| $2.26 | $3.10 | 11.4u | 4.2u |
| $6.75 | $11 | 3.6u | 1.3u |
| $10 | $14 | 1.4u | 0.5u |

So a short price with an edge gets a big bet, and a long shot with an edge gets a small one.

**Big overlays:** if TAB opens at 2.2x our price or more, and we rate the horse under $8, the stake doubles (still 10 units at most).

**Why 10 units is the most:** in our test, going from 5 to 10 lifted profit from +1,601u to +1,989u, and the worst losing run
only went from 54u to 68u. Going to 15 added almost nothing.

## 4. The ladder

Each horse gets about 2 to 4 orders: one at the minimum, one at 1.25x, one at 1.5x, and one at the big-overlay price. Each order
carries only the **extra** stake for that price, so they add up. Each step is sized at the next step's price.

Silver Serenade, Corowa R1, 29 Dec. We rate it $2.26:

| order | fires at | adds | total on |
|---|---|---|---|
| 1 | $2.67 or more | 4.90u, $245 | $245 |
| 2 | $3.34 or more | 1.09u, $55 | $300 |
| 3 | $4.00 or more | 0.23u, $12 | $312 |
| 4 | $4.97 or more | 3.78u, $189 | $501 |

TAB opened it at $3.10. Order 1 fired for $245 and the other three were below their minimum, so they did nothing.

Every order in the ladder has the same ceiling (the 6x), so there is no gap between steps for a moving price to fall through.
We had a gap at $4 until 23 Dec, and it cost us a 4-unit bet.

## 5. What we send

- **Only our 3 shortest-rated runners in a race.** That is about 8 orders. With 15 to 20, the opening price was gone before the bot
  reached the last ones. It kept 87% of the tested profit.
- **Before the market opens, always.** New fields are checked every 15 minutes, then priced and sent straight away.
- **First orders before extras, biggest first.** The bot does one order at a time.
- **Bets are at the open only.** A horse that opens too short and drifts out later is not a bet.
- **Scratched horses' orders are cancelled before the open.** At Naracoorte (28 Dec) the bot was busy retrying them and missed a
  price.
- **After every open:** dollars on against dollars due, for every bet.

## 6. Using it on another code

- **Copy the method, not the numbers.** The 0.82, 0.22, 1.2, 78 and 10 were fitted on thoroughbreds. Fit your own on older races,
  then judge them on newer ones.
- **The chances must be honest first.** If you say 40% and they win 34%, Kelly bets too much on exactly the wrong runners.
- **Harness:** Test 32 found Kelly's shape beat flat stakes (+884u against +702u on the same money, worst losing run 74u against
  140u), but set it aside because the stake needs TAB's price. The ladder gets around that. It has not been tested on harness.
  Test it there before any real money changes.
- **Greyhounds:** already on a quarter of Kelly with a stake for each price band, so the useful parts are sections 4 and 5.
- **All three codes share one TAB balance and one bot.** Set the unit from the whole bank, not one code's share of it.

## Where it lives

`research/form_gbm/stake_rule.py` (the stake), `research/form_gbm/betmatic_orders.py` (minimums and the ladder),
`betmatic/betmatic_send.py` (sending). Victoria adds two things: a forecast of Betfair's starting price in place of the formula in
section 1, and a stake halved or doubled when that forecast says the price will drift or firm. The big city tracks (Flemington,
Caulfield, Moonee Valley, Sandown) lean a further 20% to the market.
