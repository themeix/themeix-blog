import type { APIRoute } from 'astro';
import { getPublishedPosts } from '../lib/blog';

export const GET: APIRoute = async () => {
  const posts = await getPublishedPosts();

  const sections = posts.map((p) => {
    return [
      `# ${p.data.title}`,
      `URL: https://themeix.com/blog/${p.id}/`,
      `Published: ${p.data.pubDate.toISOString()}`,
      `Author: ${p.data.author}`,
      `Tags: ${p.data.tags.join(', ')}`,
      `Description: ${p.data.description}`,
      '',
      p.body || '',
      '',
      '---',
      '',
    ].join('\n');
  });

  return new Response(sections.join('\n'), {
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
    },
  });
};
