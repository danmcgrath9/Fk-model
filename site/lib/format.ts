export const u = (n: number, sign = false) => `${sign && n > 0 ? "+" : ""}${n.toFixed(2)}u`;
export const pct = (n: number | null) => (n == null ? "-" : `${n > 0 ? "+" : ""}${Math.round(n * 100)}%`);
export const price = (n: number | null | undefined) => (n == null ? "-" : `$${n < 10 ? n.toFixed(2) : n % 1 === 0 ? n.toFixed(0) : n.toFixed(2)}`);
export function day(iso: string, opts: Intl.DateTimeFormatOptions = { weekday: "short", day: "numeric", month: "short" }) {
  return new Intl.DateTimeFormat("en-AU", { ...opts, timeZone: "UTC" }).format(new Date(iso + "T00:00:00Z"));
}
export function asOfMelbourne(iso: string) {
  return new Intl.DateTimeFormat("en-AU", { timeZone: "Australia/Melbourne", weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit" }).format(new Date(iso));
}
export const ord = (f: string | null) => {
  if (!f || f === "None" || f === "0") return "No finish";
  const n = parseInt(f); if (!n) return f;
  const s = n % 100 >= 11 && n % 100 <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" } as Record<number, string>)[n % 10] ?? "th";
  return `${n}${s}`;
};
