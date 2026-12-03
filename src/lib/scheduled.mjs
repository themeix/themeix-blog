// Shared helpers for scheduled (future-dated) posts.
// Used by astro.config.mjs (remark plugin, sitemap) and by endpoints at build time.
import fs from 'node:fs';
import path from 'node:path';

const BLOG_DIR = path.resolve('./src/content/blog');

/** Current time for scheduling. BLOG_NOW=2026-12-14 lets you test a future build. */
export function blogNow() {
  const fake = process.env.BLOG_NOW ? new Date(process.env.BLOG_NOW) : null;
  return fake && !isNaN(fake.getTime()) ? fake : new Date();
}

/** Read every post's frontmatter dates: Map<slug, { pubDate, updatedDate, draft }> */
export function readPostDates() {
  const map = new Map();
  for (const file of fs.readdirSync(BLOG_DIR)) {
    if (!/\.mdx?$/.test(file)) continue;
    const src = fs.readFileSync(path.join(BLOG_DIR, file), 'utf-8');
    const fm = src.match(/^---\n([\s\S]*?)\n---/);
    if (!fm) continue;
    const get = (key) => fm[1].match(new RegExp(`^${key}:\\s*["']?([^"'\\n]+)`, 'm'))?.[1];
    const pub = new Date(get('pubDate') || '');
    const upd = new Date(get('updatedDate') || '');
    map.set(file.replace(/\.mdx?$/, ''), {
      pubDate: isNaN(pub.getTime()) ? null : pub,
      updatedDate: isNaN(upd.getTime()) ? null : upd,
      draft: /^draft:\s*true/m.test(fm[1]),
    });
  }
  return map;
}

/** Slugs that are not live yet (future pubDate or draft) at `now`. */
export function hiddenSlugs(now = blogNow()) {
  const hidden = new Set();
  for (const [slug, d] of readPostDates()) {
    if (d.draft || (d.pubDate && d.pubDate > now)) hidden.add(slug);
  }
  return hidden;
}

const POST_LINK = /^(?:https?:\/\/(?:www\.)?themeix\.com)?\/blog\/([a-z0-9-]+)\/?(?:[#?].*)?$/;

/** Return the post slug a URL points to, or null. */
export function postSlugFromUrl(url) {
  const m = typeof url === 'string' ? url.match(POST_LINK) : null;
  return m ? m[1] : null;
}

/**
 * Remark plugin: a link to a post that is not live yet renders as plain text.
 * The daily rebuild turns it into a real link on the post's publish date,
 * so hub posts can link to a whole scheduled series without broken links.
 * Disabled in `astro dev` so scheduled posts can be previewed with links.
 */
export function remarkScheduledLinks({ enabled = true } = {}) {
  return () => (tree) => {
    if (!enabled) return;
    const hidden = hiddenSlugs();
    const isHiddenLink = (n) => n?.type === 'link' && hidden.has(postSlugFromUrl(n.url) ?? '');

    // A list item whose text starts with a link to an unpublished post
    // ("- [Title](/blog/slug/): note") is dropped entirely, not unlinked.
    const isHiddenListItem = (item) => {
      const first = item.children?.[0];
      return first?.type === 'paragraph' && isHiddenLink(first.children?.[0]);
    };

    const walk = (node) => {
      if (!node.children) return;
      const out = [];
      for (const child of node.children) {
        if (child.type === 'list') {
          child.children = child.children.filter((item) => !isHiddenListItem(item));
          if (child.children.length === 0) {
            // Drop the empty list and a heading that directly introduced it.
            if (out.length && out[out.length - 1].type === 'heading') out.pop();
            continue;
          }
        }
        if (isHiddenLink(child)) {
          out.push(...child.children);
          continue;
        }
        walk(child);
        out.push(child);
      }
      node.children = out;
    };
    walk(tree);
  };
}

/** Same rule for raw Markdown text (llms-full.txt). */
export function unlinkHiddenPosts(markdown, hidden = hiddenSlugs()) {
  const isHidden = (url) => hidden.has(postSlugFromUrl(url) ?? '');
  return markdown
    .split('\n')
    .filter((line) => {
      const m = line.match(/^\s*[-*]\s+\[[^\]]+\]\(([^)\s]+)\)/);
      return !(m && isHidden(m[1]));
    })
    .join('\n')
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (full, text, url) => (isHidden(url) ? text : full));
}
