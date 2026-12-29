import { mkdir, writeFile } from "node:fs/promises";

const [slug, ...extra] = process.argv.slice(2);
if (!slug || extra.length || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
  console.error("用法：npm run new-post -- my-post（只接受小写字母、数字与单连字符）");
  process.exit(1);
}

const folder = new URL("../src/content/blog/", import.meta.url);
const date = new Date().toISOString().slice(0, 10);
const filename = `${date}-${slug}.md`;
const template = `---
title: "待填写标题"
date: ${date}
summary: "待填写摘要"
project: "待填写项目"
tags: []
featured: false
draft: true
---

`;

try {
  await mkdir(folder, { recursive: true });
  await writeFile(new URL(filename, folder), template, { flag: "wx" });
  console.log(`已创建 src/content/blog/${filename}`);
} catch (error) {
  if (error.code !== "EEXIST") throw error;
  console.error(`草稿已存在：src/content/blog/${filename}`);
  process.exitCode = 1;
}
