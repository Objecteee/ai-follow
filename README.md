# AIFollow

AI 热点文章自动化采集与展示网站。

## 当前阶段

本轮 MVP 仅实现 **前端**（`web/`），严格仿制 [BestBlogs](https://www.bestblogs.dev/) 的页面结构与视觉。内容广场与文章详情使用 mock 数据展示。

## 快速开始

```bash
cd web
npm install
npm run dev
```

访问 http://localhost:3000

## 项目结构

```
aifollow/
├── web/       # Next.js 前端（当前实现）
├── server/    # Express 后端（占位）
├── crawler/   # Python 爬虫（占位）
└── docs/      # 设计规格文档
```

## 页面

| 路由 | 说明 |
|------|------|
| `/` | 首页（BestBlogs 壳 + 静态占位） |
| `/explore` | 内容广场（mock 文章列表） |
| `/article/[id]` | 文章详情（mock 数据） |

## 设计规格

详见 [`docs/superpowers/specs/2026-05-31-aifollow-design.md`](docs/superpowers/specs/2026-05-31-aifollow-design.md)
