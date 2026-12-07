import { getCollection, type CollectionEntry } from 'astro:content';
import { blogNow } from './scheduled.mjs';

export type BlogPost = CollectionEntry<'blog'>;
export type AuthorEntry = CollectionEntry<'authors'>;
export type TagEntry = CollectionEntry<'tags'>;

export const POSTS_PER_PAGE = 30;

export interface PaginatedResult<T> {
  items: T[];
  currentPage: number;
  totalPages: number;
  totalItems: number;
  hasPrev: boolean;
  hasNext: boolean;
}

export function paginatePosts<T>(
  allItems: T[],
  currentPage: number,
  pageSize: number = POSTS_PER_PAGE
): PaginatedResult<T> {
  const totalItems = allItems.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / pageSize));
  const safePage = Math.min(Math.max(1, currentPage), totalPages);
  const start = (safePage - 1) * pageSize;
  return {
    items: allItems.slice(start, start + pageSize),
    currentPage: safePage,
    totalPages,
    totalItems,
    hasPrev: safePage > 1,
    hasNext: safePage < totalPages,
  };
}

export function getPageUrl(basePath: string, page: number): string {
  const normalizedBase = basePath.endsWith('/') ? basePath.slice(0, -1) : basePath;
  return page <= 1 ? `${normalizedBase}/` : `${normalizedBase}/page/${page}/`;
}

/**
 * Posts that are live. A post with a future pubDate is scheduled: it is left
 * out of production builds until a build runs on or after that date (the
 * GitHub Actions workflow rebuilds daily). In `astro dev` scheduled posts are
 * shown so they can be previewed locally.
 */
export async function getPublishedPosts() {
  const now = blogNow();
  const posts = await getCollection(
    'blog',
    ({ data }) => !data.draft && (import.meta.env.DEV || data.pubDate <= now)
  );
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
