import type { Metadata } from "next";
import { getSiteData } from "@/lib/source";
import { extras, settledRows } from "@/lib/cards";
import Link from "next/link";
import { FormLine, ProfitChart, Book, TipTable, Split } from "../components";
import { u, day, asOfMelbourne } from "@/lib/format";

export const revalidate = 300;
export const metadata: Metadata = { title: "The record" };

export default async function Results() {
  const d = await getSiteData();
  const x = extras(d.days);
  const rows = settledRows(d.days);
  const l7 = d.record.last7;
  const months = [...new Set(d.days.map((z) => z.date.slice(0, 7)))].reverse();
  return (
    <main className="wrap">
      <p className="kicker page-top">Every tip since {d.record.first ? day(d.record.first, { day: "numeric", month: "long", year: "numeric" }) : "-"}</p>
      <h1>The record</h1>
      <p className="dek">Win only. Tipped price and stake, less deductions. BSP at Betfair SP. Scratched is void.</p>
      <FormLine line={d.record.all} x={x} full />
      <p className="small">Last 7 days: {l7.tips} tips, {l7.won} won, {u(l7.pl, true)}. {x.voids} scratched and void. <Link href="/join">Get the card</Link>.</p>

      <h2>Running total</h2>
      <ProfitChart days={d.days} rows={rows} narrow />
      <ProfitChart days={d.days} rows={rows} />

      <div className="cols2">
        <div>
          <h2>By month</h2>
          <Split head="Month" rows={x.byMonth.map((m) => ({ k: day(m.month + "-01", { month: "long", year: "numeric" }), line: m.line }))} />
          <h2>By price</h2>
          <Split head="Price on the card" rows={x.byPrice.map((m) => ({ k: m.band, line: m.line }))} />
        </div>
        <div>
          <h2>By meeting</h2>
          <Split head="Track" rows={x.byMeeting.map((m) => ({ k: m.name, line: m.line }))} />
        </div>
      </div>


      <h2>Day by day</h2>
      <Book days={d.days} />

      <h2>Every tip <small><a href="/record.csv" download="mercer-tipping-record.csv">Download the lot</a></small></h2>
      {months.map((m, i) => (
        <details key={m} open={i === 0}>
          <summary><span>{day(m + "-01", { month: "long", year: "numeric" })}</span><em>{u(x.byMonth.find((z) => z.month === m)?.line.pl ?? 0, true)}</em></summary>
          <div className="inner"><TipTable days={[...d.days].filter((z) => z.date.startsWith(m)).reverse()} /></div>
        </details>
      ))}
      <p className="small" style={{ marginTop: 16 }}>Updated {asOfMelbourne(d.asOf)}.</p>
    </main>
  );
}
