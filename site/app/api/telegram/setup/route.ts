import { telegram } from "@/lib/members";

export const dynamic = "force-dynamic";

// One-off: open /api/telegram/setup?key=<TELEGRAM_WEBHOOK_SECRET> once the site is live, to point the bot at this site
// and check it can manage the channel.
export async function GET(req: Request) {
  const url = new URL(req.url), secret = process.env.TELEGRAM_WEBHOOK_SECRET ?? "";
  if (!secret || url.searchParams.get("key") !== secret) return new Response("no", { status: 401 });
  await telegram("setWebhook", { url: `${url.origin}/api/telegram`, secret_token: secret, allowed_updates: ["chat_join_request"] });
  const me = await telegram<{ id: number; username: string }>("getMe", {});
  const member = await telegram<{ status: string; can_invite_users?: boolean; can_restrict_members?: boolean }>(
    "getChatMember", { chat_id: process.env.TELEGRAM_CHAT_ID, user_id: me.id });
  const ok = member.status === "administrator" && member.can_invite_users && member.can_restrict_members;
  return Response.json({ webhook: "set", bot: me.username, admin: member.status, canInvite: !!member.can_invite_users, canBan: !!member.can_restrict_members, ready: !!ok });
}
