import Link from "next/link";
import { getSiteData } from "@/lib/source";
import { extras, settledRows } from "@/lib/cards";
import { MercerCard, Book, ProfitChart } from "./components";
import { day, asOfMelbourne, pct } from "@/lib/format";

export const revalidate = 300;

export default async function Home() {
  const d = await getSiteData();
  const x = extras(d.days);
  const rows = settledRows(d.days);
  const all = d.record.all;
  const next = d.upcoming[0] ?? null;
  const latest = d.days.at(-1) ?? null;
  const show = next ?? d.awaiting.at(-1) ?? latest;
  const since = d.record.first ? day(d.record.first, { day: "numeric", month: "short" }) : "";
  const sign = all.pl > 0 ? "+" : "";
  return (
    <main className="wrap">
      <div className="hero">
        <div>
          <p className="kicker">Victorian gallops · Win bets · Since {since}</p>
          <p className="big">{sign}{all.pl.toFixed(2)}<small>U</small></p>
          <p className="bigsub">Profit from {all.tips} tips</p>
          <p className="dek">Every tip, at the price I tipped it.</p>
          <div className="stats">
            <div><b className="gold">{pct(all.roi)}</b><span>Return on {all.staked.toFixed(0)}u</span></div>
            <div><b>{all.won}</b><span>Winners ({x.strike == null ? "-" : Math.round(x.strike * 100)}%)</span></div>
            <div><b>${x.avgWinPrice?.toFixed(2) ?? "-"}</b><span>Avg win price</span></div>
          </div>
          <div className="cta"><Link className="btn" href="/join">Get the card</Link></div>
          <p className="fine">$49 a month · about $1.60 a day · cancel any time</p>
          <Link className="textlink" href="/results">Check every tip</Link>
        </div>
        <div>
          <p className="cardlabel">{next ? `Next card · ${day(next.date, { weekday: "long" })}` : d.awaiting.length ? "Run, results to come" : `Last card · ${day(show!.date, { weekday: "long" })}`}</p>
          {show ? <MercerCard d={show} locked={!!next} results={!next && show.settled} /> : <p>No card yet.</p>}
        </div>
      </div>


      <h2>Running total</h2>
      <ProfitChart days={d.days} rows={rows} narrow />
      <ProfitChart days={d.days} rows={rows} />

      <h2>Last 10 race days</h2>
      <Book days={d.days} limit={10} />
      <p className="small" style={{ marginTop: 12 }}><Link href="/results">Every tip, every day</Link>. Updated {asOfMelbourne(d.asOf)}.</p>

      {latest && latest !== show ? (
        <>
          <h2>Last result</h2>
          <div className="cards"><MercerCard d={latest} results /></div>
        </>
      ) : null}

      <div className="band">
        <h2>Get the card before the jump</h2>
        <p>$49 a month. About $1.60 a day. Cancel any time.</p>
        <Link className="btn" href="/join">Get the card</Link>
      </div>
    </main>
  );
}
