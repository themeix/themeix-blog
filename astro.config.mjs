// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import tailwindcss from '@tailwindcss/vite';
import fs from 'node:fs';
import path from 'node:path';

/**
 * Map of post URL -> last modified date, read from post frontmatter,
 * so sitemap entries carry an accurate <lastmod>.
 */
function buildLastmodMap() {
  const dir = path.resolve('./src/content/blog');
  const map = new Map();
  for (const file of fs.readdirSync(dir)) {
    if (!/\.mdx?$/.test(file)) continue;
    const src = fs.readFileSync(path.join(dir, file), 'utf-8');
    const fm = src.match(/^---\n([\s\S]*?)\n---/);
    if (!fm) continue;
    if (/^draft:\s*true/m.test(fm[1])) continue;
    const get = (key) => fm[1].match(new RegExp(`^${key}:\\s*["']?([^"'\\n]+)`, 'm'))?.[1];
    const date = get('updatedDate') || get('pubDate');
    if (!date) continue;
    const d = new Date(date);
    if (!isNaN(d.getTime())) {
      map.set(`https://themeix.com/blog/${file.replace(/\.mdx?$/, '')}/`, d.toISOString());
    }
  }
  return map;
}
const lastmodMap = buildLastmodMap();

/** Rehype plugin: lazy-load + async-decode images inside post content. */
function rehypeLazyImages() {
  /** @param {any} node */
  const walk = (node) => {
    if (node.type === 'element' && node.tagName === 'img') {
      node.properties = node.properties || {};
      if (!node.properties.loading) node.properties.loading = 'lazy';
      if (!node.properties.decoding) node.properties.decoding = 'async';
    }
    if (node.children) node.children.forEach(walk);
  };
  return (/** @type {any} */ tree) => walk(tree);
}

export default defineConfig({
  site: 'https://themeix.com',
  base: '/blog',
  trailingSlash: 'always',
  // Legacy Ghost URLs that no longer exist as pages. Static builds emit a
  // noindex + canonical + meta-refresh page; also add real 301s at the proxy
  // (see REVERSE_PROXY.md).
  redirects: {
    '/page/2/': '/blog/',
    '/page/3/': '/blog/',
    '/page/4/': '/blog/',
    '/tag/ghost-cms/page/2/': '/blog/tag/ghost-cms/',
    '/tag/tutorial/page/2/': '/blog/tag/tutorial/',
    '/author/nurullah/page/2/': '/blog/author/nurullah/',
    '/rss/': '/blog/rss.xml',
  },
  integrations: [
    mdx(),
    sitemap({
      filter: (page) => !page.includes('/admin/') && !/\/page\/\d+\/$/.test(page) && !page.endsWith('/rss/'),
      serialize(item) {
        const lastmod = lastmodMap.get(item.url);
        if (lastmod) item.lastmod = lastmod;
        return item;
      },
    }),
  ],
  vite: {
    plugins: [tailwindcss()],
  },
  markdown: {
    rehypePlugins: [rehypeLazyImages],
    shikiConfig: {
      theme: 'github-dark',
      wrap: true,
    },
  },
});
