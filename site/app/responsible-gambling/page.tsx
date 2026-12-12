import type { Metadata } from "next";

export const metadata: Metadata = { title: "Responsible gambling" };

export default function RG() {
  return (
    <main className="wrap prose">
      <h2>Responsible gambling</h2>
      <p className="lede">18+ only. Bet what you can afford to lose.</p>
      <ul>
        <li>Set a budget and stick to it. Don&apos;t chase.</li>
        <li>Tips are general information, not financial advice. Mercer Tipping isn&apos;t a bookmaker and takes no bets.</li>
        <li>Past results don&apos;t guarantee future results.</li>
      </ul>
      <h2>Free, confidential help</h2>
      <ul>
        <li><b>Gambling Help:</b> <a href="tel:1800858858">1800 858 858</a> or <a href="https://www.gamblinghelponline.org.au">gamblinghelponline.org.au</a>.</li>
        <li><b>Youthline (Victoria):</b> <a href="tel:1800262376">1800 262 376</a>.</li>
        <li><b>BetStop:</b> self-exclude from every licensed Australian bookie at <a href="https://www.betstop.gov.au">betstop.gov.au</a> or <a href="tel:1800238786">1800 238 786</a>.</li>
      </ul>
    </main>
  );
}
