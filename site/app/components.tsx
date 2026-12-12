import type { Line, Day, Tip, Extras } from "@/lib/cards";
import { u, pct, day } from "@/lib/format";

const tipped = (iso: string) => new Intl.DateTimeFormat("en-AU", { weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit", timeZone: "UTC" }).format(new Date(iso + ":00Z"));
const cls = (n: number) => (n > 0.005 ? "pos" : n < -0.005 ? "neg" : "");

/** The headline numbers, ruled off in a row like a form line. */
export function FormLine({ line, x, full }: { line: Line; x: Extras; full?: boolean }) {
  return (
    <div className={`formline${full ? " six" : ""}`}>
      <div><b className={cls(line.pl)}>{u(line.pl, true)}</b><span>Units profit</span></div>
      <div><b>{pct(line.roi)}</b><span>On {line.staked.toFixed(0)}u staked</span></div>
      <div><b>{line.won}/{line.tips}</b><span>Winners ({x.strike == null ? "-" : Math.round(x.strike * 100)}%)</span></div>
      <div><b>${x.avgWinPrice?.toFixed(2) ?? "-"}</b><span>Average winning price</span></div>
      {full ? (
        <>
          <div><b>{x.upDays}/{x.days}</b><span>Race days in front</span></div>
          <div><b>${x.biggest?.tip.paid?.toFixed(2) ?? "-"}</b><span>Best winner</span></div>
        </>
      ) : null}
    </div>
  );
}

/** Running total by race day. */
export function ProfitChart({ days, rows, narrow }: { days: Day[]; rows: { date: string; tip: Tip }[]; narrow?: boolean }) {
  if (days.length < 2) return null;
  const W = narrow ? 420 : 960, H = narrow ? 280 : 300, L = narrow ? 40 : 46, R = narrow ? 12 : 20, T = narrow ? 50 : 34, B = 30;
  const fs = narrow ? 13 : 13;
  const ys = [0, ...days.map((d) => d.cum)];
  const lo = Math.min(...ys), hi = Math.max(...ys);
  const x = (i: number) => L + (i * (W - L - R)) / (days.length - 1);
  const y = (v: number) => T + (1 - (v - lo) / (hi - lo || 1)) * (H - T - B);
  const pts = days.map((d, i) => `${x(i).toFixed(1)},${y(d.cum).toFixed(1)}`).join(" ");
  const big = rows.reduce<{ date: string; tip: Tip } | null>((a, r) => (!a || r.tip.pl > a.tip.pl ? r : a), null);
  const bi = big ? days.findIndex((d) => d.date === big.date) : -1;
  const left = bi >= 0 && x(bi) < W / 2;
  const step = Math.ceil((hi - lo) / 4 / 10) * 10 || 10;
  const grid: number[] = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi; v += step) grid.push(v);
  const months = days.map((d, i) => ({ i, m: d.date.slice(0, 7) })).filter((o, k, a) => k === 0 || a[k - 1].m !== o.m);
  return (
    <figure className={`chart ${narrow ? "only-sm" : "only-lg"}`}>
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="Running total in units by race day">
        {grid.map((v) => (
          <g key={v}>
            <line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke={v === 0 ? "#7c8daa" : "#24395a"} strokeWidth={v === 0 ? 1 : 0.8} />
            <text x={L - 8} y={y(v) + 4} fontSize="13" fill="#a9b8cf" textAnchor="end">{`${v > 0 ? "+" : ""}${v}u`}</text>
          </g>
        ))}
        {months.map((o) => (
          <text key={o.m} x={x(o.i)} y={H - 10} fontSize="13" fill="#a9b8cf" textAnchor={o.i === 0 ? "start" : "middle"}>
            {day(days[o.i].date, { month: narrow ? "short" : "long" }).toUpperCase()}
          </text>
        ))}
        <polyline points={pts} fill="none" stroke="#e0b04a" strokeWidth="3" strokeLinejoin="round" />
        {days.map((d, i) => <circle key={d.date} cx={x(i)} cy={y(d.cum)} r="2.6" fill={d.pl >= 0 ? "#e0b04a" : "#14233b"} stroke="#e0b04a" strokeWidth="1.2" />)}
        {big && bi >= 0 ? (
          <g>
            <line x1={x(bi)} x2={x(bi)} y1={y(days[bi].cum) - 6} y2={narrow ? T - 24 : T - 8} stroke="#a9b8cf" strokeDasharray="3 3" />
            {narrow ? (
              <text x={x(bi) + (left ? 6 : -6)} y={T - 14} fontSize="13" fill="#f4f6fa" textAnchor={left ? "start" : "end"}>
                <tspan x={x(bi) + (left ? 6 : -6)}>{big.tip.horse}</tspan>
                <tspan x={x(bi) + (left ? 6 : -6)} dy="15" fill="#a9b8cf">{`$${big.tip.paid?.toFixed(2)}, ${u(big.tip.pl, true)}`}</tspan>
              </text>
            ) : (
              <text x={x(bi) + (bi < days.length * 0.6 ? 6 : -6)} y={T - 12} fontSize="14" fill="#f4f6fa" textAnchor={bi < days.length * 0.6 ? "start" : "end"}>{`${big.tip.horse} won at $${big.tip.paid?.toFixed(2)}, ${u(big.tip.pl, true)}`}</text>
            )}
          </g>
        ) : null}
        <text x={W - R} y={y(days.at(-1)!.cum) - 10} fontSize="22" fontWeight="800" textAnchor="end" fill="#e0b04a">{u(days.at(-1)!.cum, true)}</text>
      </svg>
    </figure>
  );
}

/** One line per race day, the way a bookmaker keeps a ledger. */
export function Book({ days, limit }: { days: Day[]; limit?: number }) {
  const shown = [...days].reverse().slice(0, limit ?? days.length);
  return (
    <div className="scroll">
      <table className="ledger">
        <thead><tr><th>Day</th><th className="meet">Meetings</th><th className="n">Tips</th><th className="n">Won</th><th className="n hide-sm">Staked</th><th className="n">Result</th><th className="n">Running</th></tr></thead>
        <tbody>
          {shown.map((d) => (
            <tr key={d.date}>
              <td className="when">{day(d.date)}</td>
              <td className="meet">{d.meetings.map((m) => m.name).join(", ")}</td>
              <td className="n">{d.line.tips}</td>
              <td className="n">{d.line.won}</td>
              <td className="n hide-sm">{d.line.staked.toFixed(2)}</td>
              <td className={`n ${cls(d.pl)}`}>{u(d.pl, true)}</td>
              <td className="n">{u(d.cum, true)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const ordinal = (f: string) => { const n = parseInt(f); if (!n) return f; const s = n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] ?? "th"; return `${n}${s}`; };
const resText = (t: Tip) => (t.result === "WON" ? "1st" : t.result === "LOST" ? (t.finish ? ordinal(t.finish) : "Lost") : t.result === "VOID" ? "Scratched" : "To run");

/** Every tip, one row each. */
export function TipTable({ days }: { days: Day[] }) {
  return (
    <div className="scroll">
      <table>
        <thead><tr><th>Day</th><th>Race</th><th>Horse</th><th className="n">Price</th><th className="n">Stake</th><th className="n">Finish</th><th className="n">Result</th></tr></thead>
        <tbody>
          {days.flatMap((d) => d.meetings.flatMap((m) => m.tips.map((t) => (
            <tr key={`${d.date}-${m.name}-${t.race}-${t.horse}`}>
              <td style={{ whiteSpace: "nowrap" }}>{day(d.date, { day: "numeric", month: "short" })}</td>
              <td style={{ whiteSpace: "nowrap" }}>{m.name} R{t.race}</td>
              <td>{t.horse}</td>
              <td className="n">{t.priceText}{t.priceText.toUpperCase() === "BSP" && t.paid ? <span className="small"> (${t.paid.toFixed(2)})</span> : null}</td>
              <td className="n">{t.units.toFixed(2)}u</td>
              <td className="n">{resText(t)}</td>
              <td className={`n ${cls(t.pl)}`}>{t.result === "VOID" ? "void" : u(t.pl, true)}</td>
            </tr>
          ))))}
        </tbody>
      </table>
    </div>
  );
}

/** A small split table: by meeting, price or month. */
export function Split({ head, rows }: { head: string; rows: { k: string; line: Line }[] }) {
  return (
    <table>
      <thead><tr><th>{head}</th><th className="n">Tips</th><th className="n">Won</th><th className="n">Units</th><th className="n">ROI</th></tr></thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.k}><td>{r.k}</td><td className="n">{r.line.tips}</td><td className="n">{r.line.won}</td><td className={`n ${cls(r.line.pl)}`}>{u(r.line.pl, true)}</td><td className="n">{pct(r.line.roi)}</td></tr>
        ))}
      </tbody>
    </table>
  );
}

const resultTag = (t: Tip) =>
  t.result === "WON" ? <span className="res won">Won</span>
  : t.result === "LOST" ? <span className="res lost">Lost</span>
  : t.result === "VOID" ? <span className="res void">Scr</span> : null;

const HIDDEN = ["Members only", "Hidden till the jump", "On the card"];

/** A day's Mercer card, drawn like the posted card. With results, each tip shows how it went. Locked hides the selections. */
export function MercerCard({ d, results, locked }: { d: Day; results?: boolean; locked?: boolean }) {
  const settled = results && d.settled;
  const n = d.meetings.reduce((a, m) => a + m.tips.length, 0);
  return (
    <article className={`mcard${locked ? " locked" : ""}`} id={d.date} aria-label={`Mercer card for ${day(d.date, { weekday: "long", day: "numeric", month: "long" })}`}>
      <div className="mtop">
        <div className="mlock"><div className="mmark"><span>M</span></div><div className="mbrand">MERCER<span>TIPPING</span></div></div>
        <div className="mwhen">{day(d.date, { weekday: "long" })}<span>{day(d.date, { day: "numeric", month: "long" })}</span></div>
      </div>
      {d.meetings.map((m) => (
        <div className="mmtg" key={m.name}>
          <h4>{m.name}{!settled && m.tippedAt ? <small>Prices as at {tipped(m.tippedAt)}</small> : null}</h4>
          {m.tips.map((t, i) => (
            <div className={`mrow${settled ? " withres" : ""}`} key={`${t.race}-${t.horse}`}>
              <div><div className="mr">R{t.race}</div>{t.time ? <div className="mt">{t.time}</div> : null}</div>
              <div className="mh" aria-hidden={locked || undefined}>{locked ? HIDDEN[i % 3] : t.horse}</div>
              <div className="mp" aria-hidden={locked || undefined}>{locked ? "$0.00" : t.priceText}{settled && t.priceText.toUpperCase() === "BSP" && t.paid ? <small>paid ${t.paid.toFixed(2)}</small> : null}</div>
              <div className="mu" aria-hidden={locked || undefined}>{locked ? "0.00u WIN" : `${t.units.toFixed(2)}u WIN`}</div>
              {settled ? <div className="mres">{resultTag(t)}<b className={cls(t.pl)}>{t.result === "VOID" ? "0.00u" : u(t.pl, true)}</b></div> : null}
            </div>
          ))}
        </div>
      ))}
      {locked ? <div className="lockbar"><b>{n} tips.</b> Members have it. Full card here after the last race.</div> : null}
      <div className="mfoot">
        <span>{settled ? `${u(d.pl, true)} on the day, ${d.line.won} of ${d.line.tips} won` : "Win bets."}</span>
        <span>18+ · Gamble responsibly</span>
      </div>
    </article>
  );
}

/** Every tip pulled from a card after it went out, and whether it counts. */
export function Changes({ changes }: { changes: import("@/lib/cards").Change[] }) {
  const t = (iso: string | null) => (iso ? new Intl.DateTimeFormat("en-AU", { weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit", timeZone: "UTC" }).format(new Date(iso + ":00Z")) : "-");
  return (
    <div className="scroll">
      <table>
        <thead><tr><th>Race</th><th>Horse</th><th>On the card</th><th>Pulled</th><th className="n">Counted</th></tr></thead>
        <tbody>
          {changes.map((c) => (
            <tr key={`${c.date}-${c.meeting}-${c.race}-${c.horse}`}>
              <td style={{ whiteSpace: "nowrap" }}>{day(c.date, { day: "numeric", month: "short" })} {c.meeting} R{c.race}, {c.time}</td>
              <td>{c.horse} <span className="small">{c.price}, {c.units}</span></td>
              <td>{t(c.published)}</td>
              <td>{t(c.removed)}</td>
              <td className="n">{c.counted ? <span className={cls(c.result?.pl ?? 0)}>Yes, {c.result ? (c.result.result === "VOID" ? "void" : u(c.result.pl, true)) : "to settle"}</span> : "No, pulled before the jump"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
