import { getCollection, type CollectionEntry } from 'astro:content';

export type BlogPost = CollectionEntry<'blog'>;
export type AuthorEntry = CollectionEntry<'authors'>;
export type TagEntry = CollectionEntry<'tags'>;

export async function getPublishedPosts() {
  const posts = await getCollection('blog', ({ data }) => !data.draft);
  return posts.sort((a, b) => b.data.pubDate.getTime() - a.data.pubDate.getTime());
}

export async function getAuthorsMap() {
  const authors = await getCollection('authors');
  return new Map(authors.map((a) => [a.data.slug, a.data]));
}

export async function getTagsMap() {
  const tags = await getCollection('tags');
  return new Map(tags.map((t) => [t.data.slug, t.data]));
}

export function estimateReadingTime(body: string | undefined): string {
  if (!body) return '3 min read';
  const words = body.trim().split(/\s+/).length;
  const mins = Math.max(1, Math.ceil(words / 220));
  return `${mins} min read`;
}

export function resolvePostTags(
  tagSlugs: string[],
  tagsMap: Map<string, TagEntry['data']>
): { slug: string; name: string }[] {
  return tagSlugs.map((slug) => {
    const found = tagsMap.get(slug);
    return {
      slug,
      name:
        found?.name ||
        slug
          .split('-')
          .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
          .join(' '),
    };
  });
}
