import { getCollection, type CollectionEntry } from "astro:content";

export type Post = CollectionEntry<"blog">;

export async function getPosts({ drafts = import.meta.env.DEV } = {}) {
  const posts = await getCollection("blog", ({ data }) => drafts || !data.draft);
  return posts.sort((a, b) =>
    b.data.date.getTime() - a.data.date.getTime() || a.id.localeCompare(b.id)
  );
}

export const postUrl = (post: Post) => `/blog/${post.id}/`;
export const postDate = (post: Post) => post.data.date.toISOString().slice(0, 10);

export function readingMinutes(post: Post) {
  const body = post.body ?? "";
  const han = body.match(/\p{Script=Han}/gu)?.length ?? 0;
  const words = body.replace(/\p{Script=Han}/gu, "").match(/[A-Za-z]+/g)?.length ?? 0;
  return Math.max(1, Math.ceil(han / 400 + words / 200));
}

export function postTopics(post: Post) {
  const { project, tags } = post.data;
  return [
    ...project.map((name) => ({ id: `project-${name}`, label: name })),
    ...tags.map((tag) => ({ id: `tag-${tag}`, label: tag })),
  ];
}

export function blogTopics(posts: Post[]) {
  return [...new Map(posts.flatMap(postTopics).map((topic) => [topic.id, topic])).values()];
}

export const topicUrl = (id: string) => `/blog/topics/${encodeURIComponent(id)}/`;
