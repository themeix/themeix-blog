import type { APIRoute } from 'astro';
import {
  getPublishedPosts,
  getAuthorsMap,
  getTagsMap,
  resolvePostTags,
} from '../../../../../lib/blog';

const SITE_ORIGIN = 'https://themeix.com';

function toAbsoluteUrl(pathOrUrl: string | undefined, fallback: string): string {
  const val = pathOrUrl || fallback;
  if (val.startsWith('http://') || val.startsWith('https://')) return val;
  return `${SITE_ORIGIN}${val.startsWith('/') ? '' : '/'}${val}`;
}

export const GET: APIRoute = async () => {
  const allPosts = await getPublishedPosts();
  const recentPosts = allPosts.slice(0, 6);
  const authorsMap = await getAuthorsMap();
  const tagsMap = await getTagsMap();

  const posts = recentPosts.map((post, idx) => {
    const author = authorsMap.get(post.data.author);
    const tags = resolvePostTags(post.data.tags, tagsMap);
    const words = (post.body || '').trim().split(/\s+/).length;
    const readingTime = Math.max(1, Math.ceil(words / 220));
    const authorObj = {
      id: author?.slug || 'themeix',
      name: author?.name || 'Themeix',
      slug: author?.slug || 'themeix',
      profile_image: toAbsoluteUrl(author?.avatar, '/blog/images/logo.png'),
      bio: author?.bio || '',
      url: `${SITE_ORIGIN}/blog/author/${author?.slug || 'themeix'}/`,
    };
    const tagObjs = tags.map((t) => ({
      id: t.slug,
      name: t.name,
      slug: t.slug,
      description: tagsMap.get(t.slug)?.description || null,
      url: `${SITE_ORIGIN}/blog/tag/${t.slug}/`,
    }));

    return {
      id: `${idx + 1}`,
      uuid: post.id,
      title: post.data.title,
      slug: post.id,
      html: post.body || '',
      plaintext: post.body || '',
      feature_image: toAbsoluteUrl(post.data.featuredImage, '/blog/images/logo.png'),
      feature_image_alt: post.data.featuredImageAlt || post.data.title,
      featured: true,
      visibility: 'public',
      created_at: post.data.pubDate.toISOString(),
      updated_at: (post.data.updatedDate || post.data.pubDate).toISOString(),
      published_at: post.data.pubDate.toISOString(),
      custom_excerpt: post.data.description,
      excerpt: post.data.description,
      reading_time: readingTime,
      url: `${SITE_ORIGIN}/blog/${post.id}/`,
      tags: tagObjs,
      primary_tag: tagObjs[0] || null,
      authors: [authorObj],
      primary_author: authorObj,
    };
  });

  return new Response(
    JSON.stringify({
      posts,
      meta: {
        pagination: {
          page: 1,
          limit: 6,
          pages: Math.ceil(allPosts.length / 6),
          total: allPosts.length,
          next: null,
          prev: null,
        },
      },
    }),
    {
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        'Access-Control-Allow-Origin': '*',
      },
    }
  );
};
