import type { APIRoute } from 'astro';
import { getPublishedPosts, getTagsMap } from '../lib/blog';

export const GET: APIRoute = async () => {
  const posts = await getPublishedPosts();
  const tagsMap = await getTagsMap();

  const lines: string[] = [
    '# Themeix Blog',
    '',
    '> Official blog of Themeix (https://themeix.com/), a Certified Ghost Partner crafting Tailwind CSS themes and templates for Ghost CMS, Jekyll, Framer, and HTML.',
    '',
    '## Main Links',
    '',
    '- [Themeix Home](https://themeix.com/)',
    '- [Blog Home](https://themeix.com/blog/)',
    '- [All Tags](https://themeix.com/blog/tags/)',
    '- [Blog Archive](https://themeix.com/blog/archive/)',
    '- [RSS Feed](https://themeix.com/blog/rss.xml)',
    '- [Full LLM Content](https://themeix.com/blog/llms-full.txt)',
    '',
    '## Topics',
    '',
    ...Array.from(tagsMap.values()).map(
      (t) => `- [${t.name}](https://themeix.com/blog/tag/${t.slug}/): ${t.description}`
    ),
    '',
    `## Articles (${posts.length})`,
    '',
    ...posts.map(
      (p) =>
        `- [${p.data.title}](https://themeix.com/blog/${p.id}/): ${p.data.description || ''}`
    ),
    '',
  ];

  return new Response(lines.join('\n'), {
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
    },
  });
};
