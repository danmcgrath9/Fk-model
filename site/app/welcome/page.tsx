import type { Metadata } from "next";
import { inviteFor, portalUrl } from "@/lib/members";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "You're in", robots: { index: false } };

export default async function Welcome({ searchParams }: { searchParams: Promise<{ session_id?: string }> }) {
  const { session_id } = await searchParams;
  const r = session_id ? await inviteFor(session_id).catch(() => ({ error: "Something went wrong. Reload in a minute." })) : { error: "No checkout found." };
  const portal = portalUrl();
  return (
    <main className="wrap">
      <div className="front">
        <div>
          <p className="kicker">Membership</p>
          {"invite" in r ? (
            <>
              <h1>You&apos;re in.</h1>
              <p className="dek">Every card lands in the Telegram channel before the first race. Tap below and ask to join. You&apos;re let in straight away.</p>
              <div className="cta"><a className="btn" href={r.invite}>Join the Telegram</a></div>
              <p className="small" style={{ marginTop: 10 }}>This link is yours. It only lets in one paid membership. Keep this page or bookmark the link.</p>
            </>
          ) : (
            <>
              <h1>Hold up.</h1>
              <p className="dek">{r.error}</p>
            </>
          )}
          {portal ? <p className="small" style={{ marginTop: 18 }}><a href={portal}>Manage or cancel</a></p> : null}
        </div>
      </div>
    </main>
  );
}
