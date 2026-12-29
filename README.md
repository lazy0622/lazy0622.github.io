# 汪岱原的个人主页

[线上主页](https://lazy0622.me/)使用 Astro 静态构建，包含开源项目、简历、工程文章和 RSS。

## 本地预览

需要 Node.js 24 和 Python 3.11。

```sh
npm ci
npm run dev
```

打开终端给出的本地地址。开发模式会在首页和文章列表显示符合条件的草稿，并允许打开草稿正文。项目回放路径由 PatchGate 和 QueryWitness 的独立 Pages 站点提供，可在 [线上主页域名](https://lazy0622.me/) 核查。

## 写文章

1. 运行 `npm run new-post -- my-post`，在 `src/content/blog/` 创建 `YYYY-MM-DD-my-post.md`。文件名前缀和文章日期使用同一天，命令会拒绝覆盖同名文件。
2. 填写 `title`、`date`、`summary`、`project` 和 `tags`。文章涉及多个项目时，`project` 可以是项目名列表。可加 `demoUrl`、`repoUrl`，以及用 `featured: true` 进入首页精选。
3. 用 `npm run dev` 核对正文、回放链接和每个数字的来源。准备发布时把 `draft` 改为 `false`。
4. 运行 `npm run check`。它会执行 Astro 类型检查、首页源数字检查、静态构建，以及产物的数字、资源和隐私检查。只想预览正式产物时，运行 `npm run build` 后接 `npm run preview`。
5. 推送到 `main` 后，GitHub Actions 检查、构建并发布 `dist/`。草稿会从正式首页、列表、筛选页、文章路由和 RSS 排除。

`scripts/homepage_numbers.json` 记录首页已有数字。只有经过简历或公开项目记录核对的首页变动才更新它。检查脚本在当前电脑能读取到原简历 YAML 时同时比对，其他机器可显式传入 `python scripts/check_numbers.py --yaml <path>`。CI 使用仓库内白名单。

## GitHub Pages 发布源

首次迁移需在 GitHub 仓库的 **Settings → Pages → Build and deployment** 中把 **Source** 切换为 **GitHub Actions**，并确认 **Custom domain** 为 `lazy0622.me` 且开启 **Enforce HTTPS**。设置就绪后可推送 `main`，也可在 **Actions** 页面手动触发 **Deploy to GitHub Pages**。官方步骤见 [Astro 的 GitHub Pages 部署文档](https://docs.astro.build/en/guides/deploy/github/)。

部署后核查首页、`/blog/`、`/rss.xml`、简历和两个项目的线上回放。项目子路径由各自的 Pages 站点提供。
