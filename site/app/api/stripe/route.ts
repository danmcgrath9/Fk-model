import { removeMember, stripeSigned, isLive, type Sub } from "@/lib/members";

export const dynamic = "force-dynamic";

export async function POST(req: Request) {
  const payload = await req.text();
  if (!stripeSigned(payload, req.headers.get("stripe-signature"))) return new Response("bad signature", { status: 400 });
  const ev = JSON.parse(payload) as { type: string; data: { object: Sub } };
  const sub = ev.data.object;
  if (ev.type === "customer.subscription.deleted" || (ev.type === "customer.subscription.updated" && !isLive(sub))) {
    await removeMember(sub);
  }
  return Response.json({ ok: true });
}
