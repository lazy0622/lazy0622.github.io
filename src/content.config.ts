import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

const projectName = z.string().trim().min(1);

const blog = defineCollection({
  loader: glob({ base: "./src/content/blog", pattern: "*.md" }),
  schema: z.object({
    title: z.string().trim().min(1),
    date: z.coerce.date(),
    summary: z.string().trim().min(1),
    project: z.union([projectName, z.array(projectName).min(1)])
      .transform((project) => typeof project === "string" ? [project] : project),
    tags: z.array(z.string().trim().min(1)),
    demoUrl: z.string().regex(/^\/(?!\/)|^https:\/\//).optional(),
    repoUrl: z.url().optional(),
    featured: z.boolean(),
    draft: z.boolean(),
  }),
});

export const collections = { blog };
