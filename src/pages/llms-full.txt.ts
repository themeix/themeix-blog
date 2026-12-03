import type { APIRoute } from 'astro';
import { getPublishedPosts } from '../lib/blog';
import { hiddenSlugs, unlinkHiddenPosts } from '../lib/scheduled.mjs';

export const GET: APIRoute = async () => {
  const posts = await getPublishedPosts();
  const hidden = import.meta.env.DEV ? new Set<string>() : hiddenSlugs();

  const sections = posts.map((p) => {
    return [
      `# ${p.data.title}`,
      `URL: https://themeix.com/blog/${p.id}/`,
      `Published: ${p.data.pubDate.toISOString()}`,
      `Author: ${p.data.author}`,
      `Tags: ${p.data.tags.join(', ')}`,
      `Description: ${p.data.description}`,
      '',
      unlinkHiddenPosts(p.body || '', hidden),
      ...(p.data.faqs.length > 0
        ? ['', '## Frequently asked questions', '', ...p.data.faqs.flatMap((f) => [`### ${f.q}`, '', f.a, ''])]
        : []),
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
