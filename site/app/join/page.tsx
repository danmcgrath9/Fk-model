import type { Metadata } from "next";
import Link from "next/link";
import { getSiteData } from "@/lib/source";
import { u, pct, day } from "@/lib/format";
import { paymentLink, portalUrl } from "@/lib/members";

export const revalidate = 300;
export const metadata: Metadata = { title: "Join" };

const PRICE = 49;

export default async function Join() {
  const d = await getSiteData();
  const all = d.record.all;
  const pay = paymentLink(), portal = portalUrl();
  return (
    <main className="wrap">
      <div className="front">
        <div>
          <p className="kicker">Membership</p>
          <h1>Get the card.</h1>
          <p className="dek">{all.tips} tips since {d.record.first ? day(d.record.first, { day: "numeric", month: "short" }) : "-"}. {u(all.pl, true)}, {pct(all.roi)} on turnover. <Link href="/results">Every tip</Link>.</p>
          <div className="price"><b>${PRICE}</b><span>a month<br />about $1.60 a day</span></div>
          <p className="small">Founding price, locked while you stay. Cancel any time.</p>
          {pay ? (
            <div className="cta"><a className="btn" href={pay}>Get the card</a></div>
          ) : (
            <>
              <div className="cta"><a className="btn" aria-disabled="true" href="#">Get the card</a></div>
              <p className="small" style={{ marginTop: 10 }}>Sign-up opens soon.</p>
            </>
          )}
          {portal ? <p className="small" style={{ marginTop: 10 }}>Already a member? <a href={portal}>Manage or cancel</a>.</p> : null}
        </div>
        <div className="box">
          <h3>What you get</h3>
          <ul className="ticks">
            <li>Every card in the private Telegram before the first race.</li>
            <li>Race, time, horse, price, stake.</li>
            <li>About {Math.round((all.tips / Math.max(1, d.days.length)) * 10) / 10} tips a race day.</li>
            <li>No bookie ads or affiliate links.</li>
          </ul>
        </div>
      </div>

    </main>
  );
}
