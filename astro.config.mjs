// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import tailwindcss from '@tailwindcss/vite';

import { readPostDates, remarkScheduledLinks } from './src/lib/scheduled.mjs';

const isDev = process.argv.includes('dev');

/** Post URL -> last modified date, so sitemap entries carry an accurate <lastmod>. */
const lastmodMap = new Map(
  [...readPostDates()]
    .filter(([, d]) => !d.draft && (d.updatedDate || d.pubDate))
    .map(([slug, d]) => [`https://themeix.com/blog/${slug}/`, (d.updatedDate || d.pubDate).toISOString()])
);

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
    remarkPlugins: [remarkScheduledLinks({ enabled: !isDev })],
    rehypePlugins: [rehypeLazyImages],
    shikiConfig: {
      theme: 'github-dark',
      wrap: true,
    },
  },
});
