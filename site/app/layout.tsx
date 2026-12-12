import "./globals.css";
import Link from "next/link";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: { default: "Mercer Tipping | Victorian racing tips", template: "%s | Mercer Tipping" },
  description: "Win tips on Victorian gallops. Every tip on the record at the price it was tipped.",
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-AU">
      <body>
        {process.env.SITE_PUBLIC === "1" ? null : <div className="preview">Private preview. Not public yet.</div>}
        <header className="mast">
          <div className="wrap">
            <Link href="/" className="lock"><span className="ring"><span>M</span></span><span className="word">MERCER<span>TIPPING</span></span></Link>
            <nav>
              <Link href="/tips">Tips</Link>
              <Link href="/results">Record</Link>
              <Link href="/join" className="join">Get the card</Link>
            </nav>
          </div>
        </header>
        <nav className="subnav"><Link href="/tips">Tips</Link><Link href="/results">Record</Link></nav>
        {children}
        <footer className="site">
          <div className="wrap">
            <div className="rg">
              <span className="tag">What are you prepared to lose today? Set a deposit limit.</span>
              <b>18+</b> Gambling Help:{" "}
              <a href="tel:1800858858">1800 858 858</a>, <a href="https://www.gamblinghelponline.org.au">gamblinghelponline.org.au</a>. Self-exclude at <a href="https://www.betstop.gov.au">betstop.gov.au</a>.
            </div>
            <p className="small">
              Mercer Tipping sells tips. Not a bookmaker. General information, not financial advice. Past results don&apos;t guarantee future results. <Link href="/responsible-gambling">Responsible gambling</Link>
            </p>
          </div>
        </footer>
      </body>
    </html>
  );
}
