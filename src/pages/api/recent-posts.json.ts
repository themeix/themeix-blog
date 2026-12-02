import type { APIRoute } from 'astro';
import {
  getPublishedPosts,
  getAuthorsMap,
  getTagsMap,
  estimateReadingTime,
  resolvePostTags,
} from '../../lib/blog';

const SITE_ORIGIN = 'https://themeix.com';

function toAbsoluteUrl(pathOrUrl: string | undefined, fallback: string): string {
  const val = pathOrUrl || fallback;
  if (val.startsWith('http://') || val.startsWith('https://')) return val;
  return `${SITE_ORIGIN}${val.startsWith('/') ? '' : '/'}${val}`;
}

export const GET: APIRoute = async () => {
  const posts = (await getPublishedPosts()).slice(0, 5);
  const authorsMap = await getAuthorsMap();
  const tagsMap = await getTagsMap();

  const items = posts.map((post) => {
    const author = authorsMap.get(post.data.author);
    const tags = resolvePostTags(post.data.tags, tagsMap);

    return {
      slug: post.id,
      title: post.data.title,
      description: post.data.description,
      url: `${SITE_ORIGIN}/blog/${post.id}/`,
      pubDate: post.data.pubDate.toISOString(),
      updatedDate: (post.data.updatedDate || post.data.pubDate).toISOString(),
      readingTime: estimateReadingTime(post.body),
      featuredImage: toAbsoluteUrl(post.data.featuredImage, '/blog/images/logo.png'),
      featuredImageAlt: post.data.featuredImageAlt || post.data.title,
      author: {
        name: author?.name || 'Themeix',
        slug: author?.slug || 'themeix',
        avatar: toAbsoluteUrl(author?.avatar, '/blog/images/logo.png'),
        url: `${SITE_ORIGIN}/blog/author/${author?.slug || 'themeix'}/`,
      },
      tags: tags.map((t) => ({
        name: t.name,
        slug: t.slug,
        url: `${SITE_ORIGIN}/blog/tag/${t.slug}/`,
      })),
      content: (post.body || '').trim(),
    };
  });

  return new Response(
    JSON.stringify(
      {
        generatedAt: new Date().toISOString(),
        count: items.length,
        posts: items,
      },
      null,
      2
    ),
    {
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        'Access-Control-Allow-Origin': '*',
      },
    }
  );
};
