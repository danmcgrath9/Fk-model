import { stripe, telegram, telegramSigned, isLive, type Sub } from "@/lib/members";

export const dynamic = "force-dynamic";

interface Update { chat_join_request?: { chat: { id: number }; from: { id: number }; invite_link?: { name?: string } } }

export async function POST(req: Request) {
  if (!telegramSigned(req.headers.get("x-telegram-bot-api-secret-token"))) return new Response("no", { status: 401 });
  const u = (await req.json()) as Update;
  const jr = u.chat_join_request;
  if (!jr) return Response.json({ ok: true });
  const chat_id = jr.chat.id, user_id = jr.from.id, name = jr.invite_link?.name ?? "";
  let sub: Sub | null = null;
  if (/^sub_[A-Za-z0-9]+$/.test(name)) sub = await stripe<Sub>(`subscriptions/${name}`).catch(() => null);
  if (sub && isLive(sub)) {
    await telegram("approveChatJoinRequest", { chat_id, user_id });
    await stripe(`subscriptions/${sub.id}`, "POST", { "metadata[telegram_user_id]": String(user_id) });
  } else {
    await telegram("declineChatJoinRequest", { chat_id, user_id });
  }
  return Response.json({ ok: true });
}
