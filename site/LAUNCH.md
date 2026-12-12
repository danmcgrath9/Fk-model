# Mercer Tipping: going live

## Host (Vercel)
Import the site repo as a new Vercel project (framework Next.js). Settings:

| Setting | What |
|---|---|
| GITHUB_TOKEN | fine-grained token, read-only "Contents" on danmcgrath9/fk-model (needed once that repo is private) |
| STRIPE_SECRET_KEY | Stripe secret key (or a restricted key with write on Checkout Sessions and Subscriptions) |
| STRIPE_PAYMENT_LINK | https://buy.stripe.com/... |
| STRIPE_PORTAL_URL | Stripe customer portal login link |
| STRIPE_WEBHOOK_SECRET | whsec_... from the webhook below |
| TELEGRAM_BOT_TOKEN | from @BotFather |
| TELEGRAM_CHAT_ID | the private channel id, -100... |
| TELEGRAM_WEBHOOK_SECRET | any long random string |
| SITE_PUBLIC | 1 when it should show in Google and drop the preview banner |

## Stripe
1. Product "Mercer Tipping membership", price $49 AUD, recurring monthly.
2. Payment Link for it. After payment: don't show confirmation page, redirect to https://<site>/welcome?session_id={CHECKOUT_SESSION_ID}
3. Customer portal on (cancel any time). Copy its login link.
4. Webhook endpoint https://<site>/api/stripe, events customer.subscription.deleted and customer.subscription.updated.

## Telegram
1. @BotFather: /newbot, copy the token.
2. New private channel "Mercer Tipping". Add the bot as admin with Invite users and Ban users.
3. Get the channel id (forward a post to @userinfobot or similar, it starts -100).
4. After deploy, open https://<site>/api/telegram/setup?key=<TELEGRAM_WEBHOOK_SECRET>. It should say "ready": true.

## How members get in
Pay on the Payment Link, land on /welcome, tap Join the Telegram, the bot approves them while the subscription is live.
Cancelled or failed payment: the bot removes them.
