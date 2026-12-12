import { getSiteData } from "@/lib/source";
import { recordCsv } from "@/lib/cards";

export const revalidate = 300;

export async function GET() {
  const d = await getSiteData();
  return new Response(recordCsv(d.days), {
    headers: { "Content-Type": "text/csv; charset=utf-8", "Content-Disposition": 'attachment; filename="mercer-tipping-record.csv"' },
  });
}
