// Membership: Stripe takes the $49 a month, a Telegram bot lets paying members into the private channel.
//
// Flow, with no database: the Stripe Payment Link (STRIPE_PAYMENT_LINK) sends the buyer back to
// /welcome?session_id={CHECKOUT_SESSION_ID}. That page checks the session with Stripe, makes one Telegram invite link
// for the subscription (named with the subscription id, joining needs the bot's approval) and keeps it on the
// subscription's metadata, so a reload shows the same link. When someone asks to join through it, the bot looks up that
// subscription and lets them in only while it is active. When a subscription ends, Stripe's webhook has the bot remove them.
//
// Settings on the host:
//   STRIPE_SECRET_KEY        restricted or secret key (read/write Checkout Sessions and Subscriptions)
//   STRIPE_WEBHOOK_SECRET    whsec_… for the endpoint /api/stripe (events: customer.subscription.deleted, customer.subscription.updated)
//   STRIPE_PAYMENT_LINK      https://buy.stripe.com/… ($49 AUD a month, after payment redirect to /welcome?session_id={CHECKOUT_SESSION_ID})
//   STRIPE_PORTAL_URL        the customer portal login link, for cancelling
//   TELEGRAM_BOT_TOKEN       from @BotFather; the bot is an admin of the channel with "Invite users" and "Ban users"
//   TELEGRAM_CHAT_ID         the private channel's id (-100…)
//   TELEGRAM_WEBHOOK_SECRET  any long random string; set the bot's webhook to /api/telegram with it as secret_token
import crypto from "node:crypto";

const env = (k: string) => process.env[k] ?? "";
export const paymentLink = () => env("STRIPE_PAYMENT_LINK") || null;
export const portalUrl = () => env("STRIPE_PORTAL_URL") || null;

function form(obj: Record<string, string>) {
  return new URLSearchParams(obj).toString();
}
export async function stripe<T>(path: string, method: "GET" | "POST" = "GET", body?: Record<string, string>): Promise<T> {
  const r = await fetch(`https://api.stripe.com/v1/${path}`, {
    method,
    headers: { Authorization: `Bearer ${env("STRIPE_SECRET_KEY")}`, ...(body ? { "Content-Type": "application/x-www-form-urlencoded" } : {}) },
    body: body ? form(body) : undefined,
    cache: "no-store",
  });
  const j = await r.json();
  if (!r.ok) throw new Error(`stripe ${path}: ${j?.error?.message ?? r.status}`);
  return j as T;
}
export async function telegram<T>(method: string, body: Record<string, unknown>): Promise<T> {
  const r = await fetch(`https://api.telegram.org/bot${env("TELEGRAM_BOT_TOKEN")}/${method}`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), cache: "no-store",
  });
  const j = await r.json();
  if (!j.ok) throw new Error(`telegram ${method}: ${j.description ?? r.status}`);
  return j.result as T;
}

export interface Sub { id: string; status: string; metadata: Record<string, string>; customer: string }
const LIVE = new Set(["active", "trialing", "past_due"]);
export const isLive = (s: Sub) => LIVE.has(s.status);

/** The member's invite link for a finished checkout, made once and kept on the subscription. */
export async function inviteFor(sessionId: string): Promise<{ invite: string; email: string | null } | { error: string }> {
  if (!/^cs_[A-Za-z0-9_]+$/.test(sessionId)) return { error: "That link isn't from a checkout." };
  const s = await stripe<{ status: string; subscription: Sub | null; customer_details?: { email?: string } }>(
    `checkout/sessions/${sessionId}?expand[]=subscription`);
  const sub = s.subscription;
  if (s.status !== "complete" || !sub) return { error: "Payment isn't finished yet. Give it a minute and reload." };
  if (!isLive(sub)) return { error: "This membership has ended." };
  let invite = sub.metadata.telegram_invite;
  if (!invite) {
    const link = await telegram<{ invite_link: string }>("createChatInviteLink", {
      chat_id: env("TELEGRAM_CHAT_ID"), name: sub.id.slice(0, 32), creates_join_request: true,
    });
    invite = link.invite_link;
    await stripe(`subscriptions/${sub.id}`, "POST", { "metadata[telegram_invite]": invite });
  }
  return { invite, email: s.customer_details?.email ?? null };
}

/** Stripe-Signature check: t=…,v1=… over "t.payload", within 5 minutes. */
export function stripeSigned(payload: string, header: string | null): boolean {
  const secret = env("STRIPE_WEBHOOK_SECRET");
  if (!secret || !header) return false;
  const parts = Object.fromEntries(header.split(",").map((p) => p.split("=") as [string, string]).filter((p) => p.length === 2));
  const t = Number(parts.t);
  if (!t || Math.abs(Date.now() / 1000 - t) > 300) return false;
  const want = crypto.createHmac("sha256", secret).update(`${t}.${payload}`).digest("hex");
  const sigs = header.split(",").filter((p) => p.startsWith("v1=")).map((p) => p.slice(3));
  return sigs.some((v) => v.length === want.length && crypto.timingSafeEqual(Buffer.from(v), Buffer.from(want)));
}
export function telegramSigned(header: string | null) {
  const s = env("TELEGRAM_WEBHOOK_SECRET");
  return !!s && !!header && header.length === s.length && crypto.timingSafeEqual(Buffer.from(header), Buffer.from(s));
}

/** Take a member out of the channel when their subscription ends. */
export async function removeMember(sub: Sub) {
  const chat_id = env("TELEGRAM_CHAT_ID");
  const user = sub.metadata.telegram_user_id;
  if (user) {
    await telegram("banChatMember", { chat_id, user_id: Number(user) });
    await telegram("unbanChatMember", { chat_id, user_id: Number(user), only_if_banned: true });
  }
  if (sub.metadata.telegram_invite) await telegram("revokeChatInviteLink", { chat_id, invite_link: sub.metadata.telegram_invite }).catch(() => null);
}
