import type { APIRoute } from 'astro';
import {
  getPublishedPosts,
  getAuthorsMap,
  getTagsMap,
  estimateReadingTime,
  resolvePostTags,
} from '../../lib/blog';

export const GET: APIRoute = async () => {
  const posts = await getPublishedPosts();
  const authorsMap = await getAuthorsMap();
  const tagsMap = await getTagsMap();

  const items = posts.map((post) => {
    const author = authorsMap.get(post.data.author);
    const tags = resolvePostTags(post.data.tags, tagsMap);
    const formattedDate = post.data.pubDate.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });

    return {
      slug: post.id,
      title: post.data.title,
      description: post.data.description,
      pubDateISO: post.data.pubDate.toISOString(),
      formattedDate,
      featuredImage: post.data.featuredImage || '',
      featuredImageAlt: post.data.featuredImageAlt || post.data.title,
      tags: tags.slice(0, 2),
      author: author
        ? {
            slug: author.slug,
            name: author.name,
            avatar: author.avatar || '/blog/images/logo.png',
          }
        : null,
      readingTime: estimateReadingTime(post.body),
      search: `${post.data.title} ${post.data.description} ${post.id.replace(/-/g, ' ')} ${tags.map((t) => t.name).join(' ')} ${author?.name || ''}`.toLowerCase(),
    };
  });

  return new Response(JSON.stringify(items), {
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
    },
  });
};
