// The Mercer Tipping cards and their record, read from the files the Fk-model pipeline writes.
//
// A card  = branding/mercer-tipping/card_<day>_mercer_now.json: the day's tips by meeting, each with race, time, horse,
//           the price printed on the card and the stake in units. Where two cards cover the same meeting on the same day
//           (21 Nov 2026), the later one counts: a single-day card over a combined one, then the later prices_as_at.
//           Meetings marked "(paper)" and empty cards are left off.
// Settled = from data/live_bets/<date>-<track>-results.txt. A winner is paid at the price on the card less the race's
//           scratching deduction where one was recorded (<prefix>-deductions-actual.txt). A "BSP" tip is paid at
//           Betfair SP with no deduction. Scratched, or no finish recorded: void.

import AMENDMENTS from "./amendments.json";
import LEDGER from "./ledger.json";

// Tips taken off a card after they were published, found in the card files' git history (scripts/card_history.py).
// One taken off after its race had started counts, settled like any other tip: nothing leaves the record once the
// race is under way. One taken off before the jump was a change to the card, and is listed but not counted.
export interface Change { date: string; meeting: string; race: number; time: string; horse: string; price: string; units: string; published: string; removed: string | null; counted: boolean; flag: string; result?: Tip }
const CHANGES: Change[] = AMENDMENTS as Change[];

export const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
// Card meeting names whose files in data/live_bets use another track name.
const TRACK_FILES: Record<string, string> = { "yarra-valley": "yarra-glen" };
const CARD_DIR = "branding/mercer-tipping/", LB = "data/live_bets/";

export interface FileSource {
  list: string[]; // repo paths: data/live_bets/<file> and branding/mercer-tipping/<file>
  read: (path: string) => Promise<string | null>;
}

type Result = "WON" | "LOST" | "VOID" | "PENDING";
export interface Tip {
  race: number; time: string; horse: string; priceText: string; units: number;
  finish: string | null; paid: number | null; ded: number; result: Result; pl: number;
  late?: boolean; // taken off the card after the jump, and counted
  note?: string; // from the ledger: a tip posted but not in a card file
}
export interface Meeting { date: string; name: string; tips: Tip[]; settled: boolean; card: string; tippedAt: string | null }
export interface Day { date: string; meetings: Meeting[]; settled: boolean; pl: number; cum: number; line: Line }
export interface Line { tips: number; won: number; staked: number; pl: number; roi: number | null }
export interface SiteData { days: Day[]; upcoming: Day[]; awaiting: Day[]; changes: Change[]; record: { all: Line; last7: Line; first: string | null; last: string | null } }

interface LedgerTip { date: string; meeting: string; race: number; horse: string; price: string; units: number; result: Result; pl: number; paid: number | null; source: string }
interface CardJSON { day: string; date: string; prices_as_at?: string; meetings: { name: string; bets: { race: number; time?: string; horse: string; price: string; units: string; scr?: boolean }[] }[] }

const MONTHS = "january february march april may june july august september october november december".split(" ");
const iso = (y: number, m: number, d: number) => `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
export function addDays(s: string, n: number) { const d = new Date(s + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }

/** "Fri & Sat 6–7 November" -> ["…-11-06", "…-11-07"]; the year is the latest that does not put the card well after today. */
function cardDates(text: string, asAt: string | undefined, today: string): string[] {
  const m = MONTHS.findIndex((x) => text.toLowerCase().includes(x)) + 1;
  let nums = (text.match(/\d+/g) ?? []).map(Number);
  if (!m || !nums.length) return [];
  if (nums.length === 2 && nums[1] > nums[0]) nums = Array.from({ length: nums[1] - nums[0] + 1 }, (_, i) => nums[0] + i);
  let y = asAt ? parseInt(asAt) : parseInt(today);
  if (!asAt && iso(y, m, nums[0]) > addDays(today, 60)) y -= 1;
  return nums.map((d) => iso(y, m, d));
}

function parseFinishes(text: string) {
  const fin = new Map<string, string>(), bsp = new Map<string, number>();
  for (const l of text.split("\n")) {
    const m = l.match(/^R(\d+) (.+?)\s+finish (\S+)(?:\s+SP \S+\s+BSP (\S+))?/);
    if (!m) continue;
    const k = `${parseInt(m[1])}|${norm(m[2])}`;
    fin.set(k, m[3]);
    const b = m[4] ? parseFloat(m[4]) : NaN;
    if (b > 1) bsp.set(k, b);
  }
  return { fin, bsp };
}
function parseDeductions(text: string | null) {
  const out = new Map<number, number>();
  for (const l of (text ?? "").split("\n")) {
    const pa = l.split("#")[0].split(",").map((x) => x.trim());
    if (pa.length >= 2 && /^\d+$/.test(pa[0]) && !isNaN(parseFloat(pa[1]))) out.set(parseInt(pa[0]), parseFloat(pa[1]) / 100);
  }
  return out;
}

export function line(tips: Tip[]): Line {
  const s = tips.filter((t) => t.result === "WON" || t.result === "LOST");
  const staked = s.reduce((a, t) => a + t.units, 0), pl = s.reduce((a, t) => a + t.pl, 0);
  return { tips: s.length, won: s.filter((t) => t.result === "WON").length, staked, pl, roi: staked ? pl / staked : null };
}

export async function buildSiteData(src: FileSource, today: string): Promise<SiteData> {
  const files = new Set(src.list);
  const cardPaths = src.list.filter((p) => p.startsWith(CARD_DIR) && /^card_.+_mercer_now\.json$/.test(p.slice(CARD_DIR.length))).sort();
  const lbNames = src.list.filter((p) => p.startsWith(LB)).map((p) => p.slice(LB.length));

  // pick one card per (date, meeting)
  const chosen = new Map<string, { rank: [number, string, string]; date: string; name: string; bets: CardJSON["meetings"][0]["bets"]; card: string; tippedAt: string | null }>();
  for (const p of cardPaths) {
    let c: CardJSON;
    try { c = JSON.parse((await src.read(p)) ?? ""); } catch { continue; }
    const dates = cardDates(c.date ?? "", c.prices_as_at, today);
    if (!dates.length) continue;
    for (const m of c.meetings ?? []) {
      if (/\(paper\)/i.test(m.name) || !m.bets?.length) continue;
      const t = TRACK_FILES[slug(m.name)] ?? slug(m.name);
      const date = dates.find((d) => lbNames.some((n) => n.startsWith(`${d}-${t}-`))) ?? dates[0];
      const rank: [number, string, string] = [dates.length === 1 ? 1 : 0, c.prices_as_at ?? "", p];
      const k = `${date}|${slug(m.name)}`, cur = chosen.get(k);
      if (!cur || rank[0] > cur.rank[0] || (rank[0] === cur.rank[0] && (rank[1] > cur.rank[1] || (rank[1] === cur.rank[1] && rank[2] > cur.rank[2]))))
        chosen.set(k, { rank, date, name: m.name, bets: m.bets, card: p.slice(CARD_DIR.length), tippedAt: c.prices_as_at ?? null });
    }
  }

  const meetings: Meeting[] = [];
  for (const c of chosen.values()) {
    const prefix = `${LB}${c.date}-${TRACK_FILES[slug(c.name)] ?? slug(c.name)}`;
    const res = files.has(`${prefix}-results.txt`) ? await src.read(`${prefix}-results.txt`) : null;
    const { fin, bsp } = parseFinishes(res ?? "");
    const ded = parseDeductions(files.has(`${prefix}-deductions-actual.txt`) ? await src.read(`${prefix}-deductions-actual.txt`) : null);
    const late = CHANGES.filter((x) => x.counted && x.date === c.date && slug(x.meeting) === slug(c.name) && !c.bets.some((b) => b.race === x.race && norm(b.horse) === norm(x.horse)));
    const bets = [...c.bets.map((b) => ({ ...b, late: false })), ...late.map((x) => ({ race: x.race, time: x.time, horse: x.horse, price: x.price, units: x.units, scr: false, late: true }))]
      .sort((a, b) => a.race - b.race);
    const tips: Tip[] = bets.map((b) => {
      const units = parseFloat(String(b.units)) || 0, k = `${b.race}|${norm(b.horse)}`;
      const isBsp = /bsp/i.test(b.price), f = fin.get(k) ?? null;
      const tip: Tip = { race: b.race, time: b.time ?? "", horse: b.horse, priceText: b.price, units, finish: f, paid: null, ded: 0, result: "PENDING", pl: 0, ...(b.late ? { late: true } : {}) };
      if (res == null) return tip;
      if (b.scr || !f || f === "None" || f === "0") { tip.result = "VOID"; return tip; }
      const price = isBsp ? bsp.get(k) ?? null : parseFloat(b.price.replace(/[^0-9.]/g, ""));
      tip.paid = price; tip.ded = isBsp ? 0 : ded.get(b.race) ?? 0;
      if (f === "1" && price) { tip.result = "WON"; tip.pl = units * (price - 1) * (1 - tip.ded); }
      else if (f === "1") { tip.result = "VOID"; } // BSP winner with no BSP recorded: cannot settle
      else { tip.result = "LOST"; tip.pl = -units; }
      return tip;
    });
    meetings.push({ date: c.date, name: c.name, tips, settled: res != null, card: c.card, tippedAt: c.tippedAt });
  }

  // Tips he posted that are not in a card file (17 Oct to 2 Nov, before the card files; one late tip), settled as posted.
  for (const x of LEDGER as LedgerTip[]) {
    let m = meetings.find((y) => y.date === x.date && slug(y.name) === slug(x.meeting));
    if (!m) { m = { date: x.date, name: x.meeting, tips: [], settled: true, card: "ledger", tippedAt: null }; meetings.push(m); }
    if (m.tips.some((t) => t.race === x.race && norm(t.horse) === norm(x.horse))) continue;
    m.tips.push({ race: x.race, time: "", horse: x.horse, priceText: x.price, units: x.units, finish: x.result === "WON" ? "1" : null, paid: x.paid, ded: 0, result: x.result, pl: x.pl, note: x.source });
    m.tips.sort((a, b) => a.race - b.race);
  }

  const byDate = new Map<string, Meeting[]>();
  for (const m of meetings.sort((a, b) => a.date.localeCompare(b.date) || a.name.localeCompare(b.name))) byDate.set(m.date, [...(byDate.get(m.date) ?? []), m]);
  const all: Day[] = [...byDate.entries()].map(([date, ms]) => {
    const l = line(ms.flatMap((m) => m.tips));
    return { date, meetings: ms, settled: ms.every((m) => m.settled), pl: l.pl, cum: 0, line: l };
  });
  let cum = 0;
  const days = all.filter((d) => d.settled);
  for (const d of days) { cum += d.pl; d.cum = cum; }
  const tipsOf = (ds: Day[]) => ds.flatMap((d) => d.meetings.flatMap((m) => m.tips));
  const from7 = addDays(today, -7);
  const changes = CHANGES.map((x) => {
    const m = meetings.find((y) => y.date === x.date && slug(y.name) === slug(x.meeting));
    return { ...x, result: m?.tips.find((t) => t.race === x.race && norm(t.horse) === norm(x.horse)) };
  }).sort((a, b) => b.date.localeCompare(a.date) || a.meeting.localeCompare(b.meeting) || a.race - b.race);
  return {
    days, changes,
    upcoming: all.filter((d) => !d.settled && d.date >= today),
    awaiting: all.filter((d) => !d.settled && d.date < today && d.date >= from7),
    record: { all: line(tipsOf(days)), last7: line(tipsOf(days.filter((d) => d.date >= from7))), first: days[0]?.date ?? null, last: days.at(-1)?.date ?? null },
  };
}

// ---- the fuller record: the numbers a punter checks before paying ----
const mins = (t: string) => { const m = t.match(/(\d+):(\d+)\s*([AP]M)?/i); if (!m) return 0; let h = parseInt(m[1]) % 12; if (/pm/i.test(m[3] ?? "")) h += 12; return h * 60 + parseInt(m[2]); };
export interface Row { date: string; meeting: string; tip: Tip }
/** Every settled tip (won or lost), in the order the races were run. */
export function settledRows(days: Day[]): Row[] {
  return days.flatMap((d) => d.meetings.flatMap((m) => m.tips.map((tip) => ({ date: d.date, meeting: m.name, tip }))))
    .filter((r) => r.tip.result === "WON" || r.tip.result === "LOST")
    .sort((a, b) => a.date.localeCompare(b.date) || mins(a.tip.time) - mins(b.tip.time) || a.tip.race - b.tip.race);
}
export interface Extras {
  strike: number | null; avgWinPrice: number | null; avgPrice: number | null; avgStake: number | null;
  longestLosingRun: number; runFrom: string | null; runTo: string | null; maxDrawdown: number; days: number; upDays: number;
  biggest: Row | null;
  bestDay: Day | null; worstDay: Day | null; voids: number;
  byMeeting: { name: string; line: Line }[];
  byPrice: { band: string; line: Line }[];
  byMonth: { month: string; line: Line }[];
}
export function extras(days: Day[]): Extras {
  const rows = settledRows(days), tips = rows.map((r) => r.tip);
  const all = line(tips);
  let run = 0, longest = 0, cum = 0, peak = 0, dd = 0, from = "", runFrom: string | null = null, runTo: string | null = null;
  let biggest: Row | null = null;
  for (const r of rows) {
    const t = r.tip;
    if (t.result === "LOST") { if (!run) from = r.date; run++; if (run > longest) { longest = run; runFrom = from; runTo = r.date; } } else run = 0;
    cum += t.pl; peak = Math.max(peak, cum); dd = Math.max(dd, peak - cum);
    if (!biggest || t.pl > biggest.tip.pl) biggest = r;
  }
  const winners = tips.filter((t) => t.result === "WON" && t.paid);
  const priced = tips.filter((t) => t.paid);
  const group = <K extends string>(key: (r: Row) => K) => {
    const m = new Map<K, Tip[]>();
    for (const r of rows) m.set(key(r), [...(m.get(key(r)) ?? []), r.tip]);
    return m;
  };
  const band = (p: number | null) => (p == null ? "BSP" : p < 4 ? "Under $4" : p < 7 ? "$4 to $6.99" : p < 11 ? "$7 to $10.99" : "$11 and up");
  const bands = ["Under $4", "$4 to $6.99", "$7 to $10.99", "$11 and up"];
  const pm = group((r) => band(r.tip.paid) as string);
  const voids = days.flatMap((d) => d.meetings.flatMap((m) => m.tips)).filter((t) => t.result === "VOID").length;
  const sortedDays = [...days].sort((a, b) => a.pl - b.pl);
  return {
    strike: all.tips ? all.won / all.tips : null,
    avgWinPrice: winners.length ? winners.reduce((a, t) => a + (t.paid ?? 0), 0) / winners.length : null,
    avgPrice: priced.length ? priced.reduce((a, t) => a + (t.paid ?? 0), 0) / priced.length : null,
    avgStake: all.tips ? all.staked / all.tips : null,
    longestLosingRun: longest, runFrom, runTo, biggest, maxDrawdown: dd, days: days.length, upDays: days.filter((d) => d.pl > 0).length,
    bestDay: sortedDays.at(-1) ?? null, worstDay: sortedDays[0] ?? null, voids,
    byMeeting: [...group((r) => r.meeting).entries()].map(([name, t]) => ({ name, line: line(t) })).sort((a, b) => b.line.tips - a.line.tips || a.name.localeCompare(b.name)),
    byPrice: bands.filter((b) => pm.has(b)).map((b) => ({ band: b, line: line(pm.get(b)!) })),
    byMonth: [...group((r) => r.date.slice(0, 7)).entries()].map(([month, t]) => ({ month, line: line(t) })),
  };
}
/** Every tip on every settled card as CSV, for anyone who wants to check the sums. */
export function recordCsv(days: Day[]): string {
  const q = (s: string) => (/[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s);
  const out = ["date,meeting,race,time,horse,price_on_card,stake_units,finish,paid_price,deduction,result,profit_units,note"];
  for (const d of days) for (const m of d.meetings) for (const t of m.tips)
    out.push([d.date, m.name, t.race, t.time, t.horse, t.priceText, t.units.toFixed(2), t.finish ?? "", t.paid?.toFixed(2) ?? "", t.ded ? (t.ded * 100).toFixed(1) + "%" : "", t.result, t.pl.toFixed(2), t.late ? "taken off the card after the jump, counted" : t.note ?? ""].map((x) => q(String(x))).join(","));
  return out.join("\n") + "\n";
}
