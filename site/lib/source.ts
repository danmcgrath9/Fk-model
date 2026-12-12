// Reads the Mercer cards and race results straight from the public GitHub repo danmcgrath9/fk-model, so a new card or
// results file shows on the site within a few minutes of being committed, with nothing to change in the model's repo.
//
// - The head commit of main comes from git's own ref list (github.com/<repo>.git/info/refs), not rate limited. Re-read every 5 minutes.
// - The file list for that commit comes from the GitHub API (one call per new commit, cached after).
//   Set GITHUB_TOKEN (a read-only token) on the host to lift the anonymous API limit if it ever bites.
// - Each file is read from raw.githubusercontent.com at that commit and cached by its git blob sha.
import { unstable_cache } from "next/cache";
import { buildSiteData, type FileSource, type SiteData } from "./cards";

const OWNER = "danmcgrath9", REPO = "fk-model", BRANCH = "main";
const DIRS = ["data/live_bets/", "branding/mercer-tipping/"];
const LOCAL = process.env.LOCAL_REPO; // for local checks only: a checkout of the repo

const TOKEN = process.env.GITHUB_TOKEN; // needed once the repo is private: a fine-grained token, read-only Contents on fk-model
const auth = (): Record<string, string> => (TOKEN ? { Authorization: `Bearer ${TOKEN}` } : {});

async function headCommit(): Promise<string> {
  if (TOKEN) {
    const r = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/commits/${BRANCH}`, {
      headers: { ...auth(), Accept: "application/vnd.github.sha", "User-Agent": "mercer-tipping-site" }, next: { revalidate: 300 } });
    if (!r.ok) throw new Error(`head ${r.status}`);
    return (await r.text()).trim();
  }
  const r = await fetch(`https://github.com/${OWNER}/${REPO}.git/info/refs?service=git-upload-pack`, { next: { revalidate: 300 } });
  if (!r.ok) throw new Error(`refs ${r.status}`);
  const t = await r.text();
  const m = t.match(new RegExp(`([0-9a-f]{40}) refs/heads/${BRANCH}\\b`)) ?? t.match(/([0-9a-f]{40}) HEAD/);
  if (!m) throw new Error("no head commit");
  return m[1];
}

const inDirs = (p: string) => DIRS.some((d) => p.startsWith(d) && !p.slice(d.length).includes("/"));

const listFiles = (commit: string) =>
  unstable_cache(async () => {
    const headers: Record<string, string> = { Accept: "application/vnd.github+json", "User-Agent": "mercer-tipping-site" };
    Object.assign(headers, auth());
    const r = await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/git/trees/${commit}?recursive=1`, { headers, cache: "no-store" });
    if (!r.ok) throw new Error(`tree ${r.status}`);
    const j = (await r.json()) as { truncated: boolean; tree: { path: string; type: string; sha: string }[] };
    if (j.truncated) throw new Error("tree truncated");
    return j.tree.filter((e) => e.type === "blob" && inDirs(e.path)).map((e) => [e.path, e.sha] as [string, string]);
  }, ["tree2", commit])();

const readFile = (commit: string, path: string, blob: string) =>
  unstable_cache(async () => {
    const enc = path.split("/").map(encodeURIComponent).join("/");
    const r = TOKEN
      ? await fetch(`https://api.github.com/repos/${OWNER}/${REPO}/contents/${enc}?ref=${commit}`, {
          headers: { ...auth(), Accept: "application/vnd.github.raw+json", "User-Agent": "mercer-tipping-site" }, cache: "no-store" })
      : await fetch(`https://raw.githubusercontent.com/${OWNER}/${REPO}/${commit}/${enc}`, { cache: "no-store" });
    if (!r.ok) throw new Error(`raw ${r.status} ${path}`);
    return r.text();
  }, ["blob", path, blob])();

export function melbourneToday(now = new Date()) {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Australia/Melbourne", year: "numeric", month: "2-digit", day: "2-digit" }).format(now);
}
export const today = () => process.env.TODAY ?? melbourneToday();

export async function getSiteData(): Promise<SiteData & { asOf: string }> {
  const asOf = new Date().toISOString();
  if (LOCAL) {
    const fs = await import("node:fs");
    const list = DIRS.flatMap((d) => fs.readdirSync(`${LOCAL}/${d}`).map((n) => d + n));
    const src: FileSource = { list, read: async (p) => (fs.existsSync(`${LOCAL}/${p}`) ? fs.readFileSync(`${LOCAL}/${p}`, "utf8") : null) };
    return { ...(await buildSiteData(src, today())), asOf };
  }
  const commit = await headCommit();
  const files = new Map(await listFiles(commit));
  const src: FileSource = { list: [...files.keys()], read: async (p) => (files.has(p) ? readFile(commit, p, files.get(p)!) : null) };
  return { ...(await buildSiteData(src, today())), asOf };
}
