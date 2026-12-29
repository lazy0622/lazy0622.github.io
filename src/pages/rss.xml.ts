import rss from "@astrojs/rss";
import type { APIContext } from "astro";
import { getPosts, postUrl } from "../blog";

export async function GET({ site }: APIContext) {
  const posts = await getPosts({ drafts: false });
  return rss({
    title: "汪岱原的工程文章",
    description: "围绕 AI Agent 评测、执行与验证的工程复盘。",
    site: site!,
    customData: "<language>zh-CN</language>",
    items: posts.map((post) => ({
      title: post.data.title,
      description: post.data.summary,
      pubDate: post.data.date,
      link: postUrl(post),
      categories: post.data.tags,
    })),
  });
}
