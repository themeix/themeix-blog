# Reverse Proxy Setup (`themeix.com/blog` -> `blog.themeix.com`)

This Astro blog is configured with:
- `site: 'https://themeix.com'`
- `base: '/blog'`
- `trailingSlash: 'always'`

That means all routes, static assets (`/_astro/` -> `/blog/_astro/`), images (`/blog/content/images/...`), sitemaps (`/blog/sitemap-index.xml`), `robots.txt` (`/blog/robots.txt`), `llms.txt` (`/blog/llms.txt`), RSS (`/blog/rss.xml`), and Decap CMS (`/blog/admin/`) live under `/blog/`.

## Option 1: Next.js `rewrites` (on `themeix.com`)

In `next.config.js` / `next.config.mjs` on the main `themeix.com` Next.js app:

```js
async rewrites() {
  return [
    {
      source: '/blog',
      destination: 'https://blog.themeix.com/blog/',
    },
    {
      source: '/blog/:path*',
      destination: 'https://blog.themeix.com/blog/:path*',
    },
  ];
}
```

## Option 2: Nginx Reverse Proxy

```nginx
location /blog {
    proxy_pass https://blog.themeix.com;
    proxy_set_header Host blog.themeix.com;
    proxy_set_header X-Forwarded-Host themeix.com;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_ssl_server_name on;
}
```

## Option 3: Cloudflare Worker / Snippet

Route `themeix.com/blog*` to `blog.themeix.com` preserving the `/blog` pathname.

## Local Decap CMS Editing

```bash
npm run dev
# In a second terminal:
npx decap-server
```
Then open `http://localhost:4321/blog/admin/`.

## SEO: Legacy Ghost URL redirects (add as real 301s at the proxy)

All 100 URLs from the old Ghost sitemap exist in this build at the same path.
Ghost also served some URLs that are not pages here. The build emits
`noindex` + canonical + meta-refresh fallbacks for these, but proper 301s on
`themeix.com` are better for SEO and are required for feed readers:

| Old Ghost URL | Redirect to |
|---|---|
| `/blog/rss/` | `/blog/rss.xml` |
| `/blog/tag/:tag/rss/` | `/blog/rss.xml` |
| `/blog/author/:author/rss/` | `/blog/rss.xml` |
| `/blog/page/:n/` | `/blog/` |
| `/blog/tag/:tag/page/:n/` | `/blog/tag/:tag/` |
| `/blog/author/:author/page/:n/` | `/blog/author/:author/` |
| `/blog/sitemap-posts.xml`, `/blog/sitemap-pages.xml`, `/blog/sitemap-tags.xml`, `/blog/sitemap-authors.xml` | `/blog/sitemap-index.xml` |

`/blog/sitemap.xml` (Ghost's old sitemap URL) is still served by this build as a
sitemap index, so the existing Search Console submission keeps working.

Next.js example (place before the `/blog/:path*` rewrite; `redirects()` runs before `rewrites()`):

```js
async redirects() {
  return [
    { source: '/blog/rss', destination: '/blog/rss.xml', permanent: true },
    { source: '/blog/:type(tag|author)/:slug/rss', destination: '/blog/rss.xml', permanent: true },
    { source: '/blog/page/:n(\\d+)', destination: '/blog/', permanent: true },
    { source: '/blog/:type(tag|author)/:slug/page/:n(\\d+)', destination: '/blog/:type/:slug/', permanent: true },
    { source: '/blog/sitemap-:name(posts|pages|tags|authors).xml', destination: '/blog/sitemap-index.xml', permanent: true },
  ];
}
```

## SEO: root robots.txt

Crawlers only read `https://themeix.com/robots.txt`; `/blog/robots.txt` is ignored.
Add these lines to the main site's robots.txt:

```
Sitemap: https://themeix.com/blog/sitemap-index.xml
Disallow: /blog/admin/
```

## SEO: 404 page

The build outputs `404.html` (noindex). Configure the blog host so unknown
`/blog/*` paths return it with HTTP status 404 (not 200 / soft 404).
