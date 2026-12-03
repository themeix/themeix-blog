// Internal link health check for blog posts.
//   npm run check:links            -> report
//   npm run check:links -- --strict -> exit 1 on broken internal links (used in CI)
//
// Reports:
//   - links to blog posts that do not exist (broken)
//   - live posts with no inbound links from other articles (orphans)
//   - posts with few inbound links, and scheduled posts with their go-live date
import fs from 'node:fs';
import path from 'node:path';
import { readPostDates, postSlugFromUrl, blogNow } from '../src/lib/scheduled.mjs';

const BLOG_DIR = path.resolve('./src/content/blog');
const PAGES = new Set(['', 'archive', 'tags', 'tag', 'author', 'rss.xml', 'llms.txt', 'llms-full.txt', 'sitemap.xml', 'sitemap-index.xml']);
const strict = process.argv.includes('--strict');
const now = blogNow();

const dates = readPostDates();
const live = (slug) => {
  const d = dates.get(slug);
  return d && !d.draft && (!d.pubDate || d.pubDate <= now);
};

const inbound = new Map([...dates.keys()].map((s) => [s, new Set()]));
const broken = [];

for (const file of fs.readdirSync(BLOG_DIR)) {
  if (!/\.mdx?$/.test(file)) continue;
  const from = file.replace(/\.mdx?$/, '');
  const body = fs.readFileSync(path.join(BLOG_DIR, file), 'utf-8').replace(/^---\n[\s\S]*?\n---\n/, '');
  for (const [, url] of body.matchAll(/\]\(([^)\s]+)\)/g)) {
    const slug = postSlugFromUrl(url);
    if (slug === null) continue;
    if (dates.has(slug)) {
      if (slug !== from) inbound.get(slug).add(from);
    } else if (!PAGES.has(slug) && !/^\/blog\/(tag|author|content|images)\//.test(url.replace(/^https?:\/\/[^/]+/, ''))) {
      broken.push(`${from} -> ${url}`);
    }
  }
}

const liveInbound = (slug) => [...inbound.get(slug)].filter(live).length;
const livePosts = [...dates.keys()].filter(live);
const orphans = livePosts.filter((s) => liveInbound(s) === 0).sort();
const weak = livePosts.filter((s) => liveInbound(s) === 1).sort();
const scheduled = [...dates.entries()]
  .filter(([s]) => !live(s))
  .sort((a, b) => (a[1].pubDate?.getTime() ?? 0) - (b[1].pubDate?.getTime() ?? 0));

console.log(`Posts: ${dates.size} (${livePosts.length} live, ${scheduled.length} scheduled/draft)\n`);
console.log(broken.length ? `BROKEN internal links (${broken.length}):\n  ${broken.join('\n  ')}\n` : 'Broken internal links: none\n');
console.log(`Orphans: live posts with no inbound links from live articles (${orphans.length}):`);
console.log(orphans.length ? '  ' + orphans.join('\n  ') : '  none');
console.log(`\nLive posts with only 1 inbound link (${weak.length}):`);
console.log(weak.length ? '  ' + weak.join('\n  ') : '  none');
if (scheduled.length) {
  console.log('\nScheduled (links to these render as plain text until live):');
  for (const [s, d] of scheduled) {
    console.log(`  ${d.draft ? 'draft     ' : d.pubDate.toISOString().slice(0, 10)}  ${s}  (inbound: ${inbound.get(s).size})`);
  }
}
if (strict && broken.length) process.exit(1);
