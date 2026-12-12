import type { Metadata } from "next";
import Link from "next/link";
import { getSiteData } from "@/lib/source";
import { MercerCard } from "../components";
import { asOfMelbourne } from "@/lib/format";

export const revalidate = 300;
export const metadata: Metadata = { title: "Tips" };

export default async function Tips() {
  const d = await getSiteData();
  return (
    <main className="wrap">
      <p className="kicker page-top">Tips</p>
      <h1>Next card</h1>
      {d.upcoming.length ? (
        <>
          <p>Members have it. Everyone else sees it after the last race. <Link href="/join">Get the card</Link>.</p>
          <div className="cards">{d.upcoming.map((x) => <MercerCard key={x.date} d={x} locked />)}</div>
          <div className="box gold">
            <h3>Preview only: what members see</h3>
            <p className="small">Not on the public site.</p>
            <div className="cards">{d.upcoming.map((x) => <MercerCard key={x.date} d={x} />)}</div>
          </div>
        </>
      ) : (
        <>
          <p>Not out yet. Members get it on Telegram. <Link href="/join">Get the card</Link>.</p>
          {d.awaiting.length ? (
            <div className="box gold">
              <h3>Preview only: how a card looks before the races</h3>
              <p className="small">Not on the public site.</p>
              <div className="cards"><MercerCard d={d.awaiting.at(-1)!} locked /></div>
            </div>
          ) : null}
        </>
      )}
      {d.awaiting.length ? (
        <>
          <h2>Run, results to come</h2>
          <div className="cards">{[...d.awaiting].reverse().map((x) => <MercerCard key={x.date} d={x} />)}</div>
        </>
      ) : null}
      {!d.upcoming.length && !d.awaiting.length && d.days.length ? (
        <>
          <h2>Last card</h2>
          <div className="cards"><MercerCard d={d.days.at(-1)!} results /></div>
        </>
      ) : null}
      <p className="small" style={{ marginTop: 18 }}>Win bets at the tipped price. Updated {asOfMelbourne(d.asOf)}.</p>
    </main>
  );
}
