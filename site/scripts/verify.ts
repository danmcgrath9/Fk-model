// Prints the card record so it can be checked against an independent count. Run: LOCAL_REPO=... TODAY=... npx tsx scripts/verify.ts
import { getSiteData } from "../lib/source";
getSiteData().then((d) => {
  for (const day of d.days) for (const m of day.meetings) console.log(m.date, m.name, m.card, m.tips.length, m.tips.filter((t) => t.result !== "VOID").length, m.tips.reduce((a, t) => a + t.pl, 0).toFixed(2));
  console.log(JSON.stringify(d.record), "upcoming", d.upcoming.map((x) => x.date), "awaiting", d.awaiting.map((x) => x.date));
});
