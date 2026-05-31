# AIFollow MVP 设计规格

> 版本：MVP v0.1  
> 日期：2026-05-31  
> 状态：待审阅

## 1. 产品概述

### 1.1 产品名称

**AIFollow** — AI 热点文章自动化采集与展示网站。

### 1.2 一句话定位

自动化采集 AI 热点文章，经处理后在前端展示的阅读网站。

### 1.3 MVP 目标

本轮 MVP 只实现**前端页面结构、交互逻辑与视觉展示**，严格仿制 BestBlogs 的页面结构与视觉效果。文章列表与文章详情使用 mock 数据模拟，便于观察真实展示效果。

后端、数据库和爬虫仅保留目录、接口契约或占位说明，不在本轮实现真实逻辑。

### 1.4 MVP 不做

- SEO 优化（sitemap、meta、结构化数据等）
- 用户登录 / 注册 / 个性化
- AI 打分、摘要、标签（仅预留接口与数据库字段）
- 真实 Express API、Supabase 写入、Python 爬虫逻辑
- 多数据源（Twitter、微信公众号、RSS 等）
- 人工审核后台
- 推送、订阅、邮件、Pro 付费
- OpenAPI 对外暴露

### 1.5 品牌与演示约束

MVP 演示阶段，前端 UI **1:1 复制 [BestBlogs](https://www.bestblogs.dev/)** 的品牌、文案与视觉结构，用于本地开发与功能验证。

> **警告**：正式上线前必须替换为 AIFollow 自有品牌与文案，避免侵权风险。此约束仅适用于 MVP demo 阶段。

### 1.6 前端实现原则

- 编写前端页面时必须使用 `frontend-design` skill。
- 页面结构、交互层级、布局节奏、色彩、卡片、导航、Footer、暗色主题等严格参考目标网站与本文档约定。
- 代码结构必须清晰、模块化、可扩展，避免把页面、数据、交互和样式逻辑耦合在同一个大文件中。
- mock 数据必须集中管理，前端通过数据访问层读取，后续替换为真实 API 时不需要重写页面组件。

---

## 2. 技术架构

### 2.1 总体架构

目标架构仍是三端独立部署，但本轮只实现 `web/` 前端。`server/`、`crawler/` 和 Supabase 在本轮作为占位或契约存在。

```
┌─────────────────────────────────────────────────────────────┐
│  Next.js (web/)                                             │
│  · BestBlogs UI 完整壳                                       │
│  · 主题切换（明/暗，实装）                                    │
│  · 内容广场 / 文章详情 → 读取 mock 数据                        │
│  · 未实现功能 → Toast 提示                                    │
└──────────────────────────┬──────────────────────────────────┘
                           │ Future: HTTP (NEXT_PUBLIC_API_URL)
┌──────────────────────────▼──────────────────────────────────┐
│  Express (server/)                                          │
│  · 本轮占位                                                   │
│  · 后续对外 REST API（供 Next.js 调用）                        │
│  · 后续数据清洗、去重、入库                                    │
│  · 后续对内接口接收 Python 爬虫推送                            │
└───────────────┬──────────────────────────┬──────────────────┘
                │                          │
                ▼                          ▼
         Supabase (DB)          Python (crawler/)
                                  · 爬取 bestblogs.dev/explore
                                  · 仅 Articles 类型
                                  · 定时 / 手动运行
                                  · POST 原始数据 → Express
```

### 2.2 技术栈

| 层 | 技术 | 说明 |
|----|------|------|
| 前端 | Next.js + React Bits + Tailwind CSS | **本轮实现**；UI 组件库使用 React Bits；主题切换用 `next-themes` |
| 中台 | Express (Node.js) | **本轮占位**；后续作为 API 网关、数据处理、Supabase 读写 |
| 采集 | Python 3 | **本轮占位**；后续爬虫脚本，推荐 `httpx` + `playwright`（按需） |
| 数据库 | Supabase (PostgreSQL) | **本轮占位**；后续文章存储 |
| 调度 | cron / 系统定时任务 | **本轮占位**；后续 Python 爬虫定时触发 |

### 2.3 项目目录结构

```
aifollow/
├── web/                 # Next.js 前端
├── server/              # Express 后端（本轮占位）
├── crawler/             # Python 爬虫（本轮占位）
├── docs/
│   └── superpowers/
│       └── specs/
│           └── 2026-05-31-aifollow-design.md
└── README.md
```

### 2.4 数据流

本轮实现数据流：

1. **Next.js** 从 `web/src/data/mockArticles` 或等价 mock 数据模块读取文章列表与详情。
2. 页面组件只依赖 `Article` 类型和数据访问函数，例如 `getArticles()`、`getArticleById()`。
3. 未实现入口统一调用 Toast。

后续真实数据流：

1. **Python** 定时或手动运行，爬取 BestBlogs 内容广场（Explore）中的 **Articles** 列表及详情页。
2. **Python** 将原始数据批量 `POST` 至 Express 内网接口 `/internal/ingest`。
3. **Express** 执行字段校验、以 `source_id` 去重、清洗后写入 **Supabase**。
4. **Next.js** 将 mock 数据访问层替换为 `GET /api/articles` 和 `GET /api/articles/:id`。

---

## 3. 数据来源与爬虫规格

> 本章定义后续真实数据阶段的爬虫契约。本轮前端 MVP 不实现爬虫，不请求 BestBlogs，也不实现登录态、Cookie、Playwright 或定时任务。

### 3.1 数据源

| 项 | 值 |
|----|-----|
| 目标站点 | `https://www.bestblogs.dev/` |
| 目标板块 | 内容广场（`/explore`） |
| 内容类型 | **仅 Articles（文章）** |
| 采集范围 | MVP 阶段不爬 RSS、不爬其他网站 |

### 3.2 爬虫策略

后续阶段再实现：

1. **优先**：通过 DevTools 网络面板探测 Explore 页面的内部 JSON API，直接请求 API 获取列表与详情。
2. **降级**：若 API 不可用或需登录，使用 Playwright headless 浏览器模拟访问，处理 Cookie/Session。
3. **频率**：默认每 6 小时执行一次，可通过环境变量 `CRAWL_INTERVAL_HOURS` 配置。
4. **触发方式**：cron 定时任务；后续真实数据阶段支持手动运行 `python main.py`。

### 3.3 采集字段

| 字段 | 类型 | 说明 |
|------|------|------|
| source_id | string | BestBlogs 文章唯一 ID（去重键） |
| title | string | 标题 |
| summary | string | 摘要 |
| author | string | 作者 |
| source_name | string | 来源媒体/博客名 |
| published_at | ISO 8601 | 发布时间 |
| original_url | string | 原文链接 |
| cover_image | string | 封面图 URL |
| tags | string[] | 标签列表 |
| content_html | string | 正文 HTML |

### 3.4 推送协议

Python → Express：

```
POST /internal/ingest
Headers:
  Content-Type: application/json
  X-Internal-Token: <INTERNAL_API_TOKEN>

Body:
{
  "articles": [
    { "source_id": "...", "title": "...", ... }
  ]
}

Response:
{
  "inserted": 5,
  "skipped": 2,
  "errors": []
}
```

### 3.5 风险与应对

| 风险 | 应对 |
|------|------|
| Explore 页面需登录才能访问 | 优先找内部 API；降级 Playwright + Session；记录失败日志 |
| 页面结构变更导致解析失败 | 爬虫日志告警；字段解析器模块化，便于单独修复 |
| 请求频率过高被封 IP | 设置请求间隔（≥ 1s）；遵守 robots.txt |
| 法律/合规 | MVP 仅用于本地 demo；后续切换为自有数据源 |

---

## 4. Express API 设计

> 本章定义后续真实 API 契约。本轮前端 MVP 不实现 Express 业务逻辑，最多保留 `server/README.md` 或空目录说明。

### 4.1 对外接口（Next.js 调用）

#### GET /api/health

健康检查。

```json
{ "status": "ok", "timestamp": "2026-05-31T00:00:00Z" }
```

#### GET /api/articles

文章列表。

**Query 参数：**

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| page | number | 1 | 页码 |
| limit | number | 20 | 每页条数（最大 100） |
| sort | string | `published_at_desc` | 排序方式 |

**Response：**

```json
{
  "data": [ { "id": "uuid", "title": "...", "summary": "...", ... } ],
  "pagination": { "page": 1, "limit": 20, "total": 150 }
}
```

#### GET /api/articles/:id

文章详情（`:id` 为 Supabase uuid 或 source_id）。

**Response：**

```json
{
  "id": "uuid",
  "source_id": "...",
  "title": "...",
  "summary": "...",
  "author": "...",
  "source_name": "...",
  "published_at": "...",
  "original_url": "...",
  "cover_image": "...",
  "tags": ["AI", "Agent"],
  "content_html": "..."
}
```

### 4.2 对内接口（Python 调用）

#### POST /internal/ingest

接收爬虫推送的原始数据。需 Header `X-Internal-Token` 鉴权。

**处理逻辑：**

1. 校验 token
2. 逐条校验必填字段（source_id、title）
3. 以 source_id 去重（已存在则 skip）
4. 写入 Supabase
5. 返回 `{ inserted, skipped, errors }`

### 4.3 环境变量

| 变量 | 说明 |
|------|------|
| PORT | Express 端口，默认 3001 |
| SUPABASE_URL | Supabase 项目 URL |
| SUPABASE_SERVICE_ROLE_KEY | Supabase service role key |
| INTERNAL_API_TOKEN | Python → Express 鉴权 token |
| CORS_ORIGIN | 允许的前端 origin，默认 `http://localhost:3000` |

---

## 5. 数据库设计（Supabase）

> 本章定义后续数据库契约。本轮前端 MVP 不创建 Supabase 项目、不执行 SQL、不连接数据库。

### 5.1 articles 表

```sql
CREATE TABLE articles (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_id     TEXT NOT NULL UNIQUE,
  title         TEXT NOT NULL,
  summary       TEXT,
  author        TEXT,
  source_name   TEXT,
  published_at  TIMESTAMPTZ,
  original_url  TEXT,
  cover_image   TEXT,
  tags          TEXT[] DEFAULT '{}',
  content_html  TEXT,
  ai_score      FLOAT,
  ai_summary    TEXT,
  ai_tags       TEXT[],
  crawled_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_articles_published_at ON articles (published_at DESC);
CREATE INDEX idx_articles_source_id ON articles (source_id);
```

### 5.2 AI 扩展字段（MVP 不使用）

| 字段 | 用途 |
|------|------|
| ai_score | AI 热点相关度评分 |
| ai_summary | AI 生成摘要 |
| ai_tags | AI 生成标签 |

MVP 阶段这些字段保持 `NULL`，代码中预留 `processArticle(article)` 钩子但不调用。

### 5.3 访问策略

MVP 不启用 Row Level Security。Express 使用 service role key 读写数据库。前端不直连 Supabase。

---

## 6. 前端设计

### 6.1 页面清单

| 路由 | 页面 | MVP 状态 |
|------|------|----------|
| `/` | 首页 | 静态壳：Hero、早报卡片、定价区、精选展示均为假数据/占位 |
| `/explore` | 内容广场 | **mock 数据**：Articles Tab 展示模拟文章；其余 Tab Toast |
| `/article/[id]` | 文章详情 | **mock 数据**：展示模拟文章字段 |
| `/signin` | 登录 | 壳 → Toast |
| `/brief` 等 | 每日早报 | 壳 → Toast |
| `/newsletter` 等 | 精选周刊 | 壳 → Toast |
| 文档/关于/FAQ 等 | 静态页 | 壳 → Toast 或空页面 |

### 6.2 首页行为

- 视觉与 BestBlogs 首页一致（Hero、定价对比、三步引导、Footer）。
- 「今天值得读的」精选区块使用**静态假数据**，不调用 API。
- 所有可点击入口（早报、周刊、Pro 订阅等）→ Toast「功能未开发，敬请期待」。

### 6.3 内容广场行为

- 默认展示 Articles Tab，从本地 mock 数据访问层读取文章列表。
- 支持分页或无限滚动（MVP 推荐分页，page size 20）。
- Podcasts / Videos / Tweets Tab 可见但点击 → Toast。
- 搜索按钮 → Toast。

### 6.4 文章详情行为

- 展示：标题、摘要、作者、来源、发布时间、标签、正文 HTML、原文链接。
- 数据来自 mock 数据访问层，路由参数匹配 mock article 的 `id` 或 `source_id`。
- 不实现：AI 伴读、收藏、划线、分享等 → Toast。

### 6.5 主题切换（实装）

- 使用 `next-themes` + Tailwind CSS `dark:` 变体。
- Header 中的主题切换按钮可用，点击切换明/暗模式。
- 偏好持久化至 `localStorage`。
- 默认跟随系统偏好（`prefers-color-scheme`）。

### 6.6 未开发功能交互

- **方式**：Toast 轻提示。
- **文案**：「功能未开发，敬请期待」。
- **行为**：2～3 秒自动消失，不打断当前浏览。
- **适用范围**：除内容广场（Articles）、文章详情、主题切换外的所有交互入口。

### 6.7 环境变量

| 变量 | 说明 |
|------|------|
| NEXT_PUBLIC_API_URL | 后续接入 Express 时使用；本轮可不配置 |

### 6.8 前端代码结构要求

前端实现必须按职责拆分，避免页面文件承担过多逻辑：

```
web/
├── src/
│   ├── app/                         # Next.js App Router 页面
│   │   ├── page.tsx                 # 首页
│   │   ├── explore/page.tsx         # 内容广场
│   │   └── article/[id]/page.tsx    # 文章详情
│   ├── components/
│   │   ├── layout/                  # Header、Footer、Shell
│   │   ├── home/                    # 首页区块
│   │   ├── explore/                 # 内容广场组件
│   │   ├── article/                 # 文章详情组件
│   │   └── feedback/                # Toast、未开发交互
│   ├── data/
│   │   ├── mockArticles.ts          # mock 文章数据
│   │   └── articles.ts              # getArticles / getArticleById 数据访问层
│   ├── types/
│   │   └── article.ts               # Article 类型
│   └── styles/
│       └── globals.css
```

页面组件只能调用数据访问层，不直接 import 大段 mock 数据。后续真实 API 接入时，只需要替换 `data/articles.ts` 内部实现。

### 6.9 视觉仿制要求

- Header、Logo、登录、语言切换、主题切换、移动端菜单、Footer 分组必须严格参考 BestBlogs。
- 首页 Hero、早报卡片、Free/Pro 定价、精选区块、三步引导、页脚结构必须按目标网站还原。
- 内容广场必须还原目标网站的标题、筛选 Tab、文章卡片密度、留白、圆角、阴影、暗色模式层次。
- 文章详情页必须沿用 BestBlogs 的阅读页排版风格，包括标题区、元信息、标签、正文宽度、原文链接入口。
- 所有未实现功能保持可见，但点击只触发 Toast，不跳转到空白或破损页面。

---

## 7. AI 扩展点（后续阶段，不在本轮前端 MVP 范围）

### 7.1 预留接口

后续 Express 数据处理管道中预留钩子：

```javascript
async function processArticle(article) {
  // Future phase: initially return article unchanged
  // Phase 2: 调用 LLM API 打分、生成摘要和标签
  return article;
}
```

### 7.2 Phase 2 方向（不在 MVP 范围）

- AI 热点相关度打分与排序
- AI 生成中文摘要与主题标签
- AI 过滤非 AI 领域内容
- 替换 BestBlogs 为自有多源采集

---

## 8. 部署与本地开发

### 8.1 本地启动顺序

本轮前端 MVP：

1. `web/` — 安装依赖。
2. `web/` — `npm run dev`（端口 3000）。
3. 通过 mock 数据观察首页、内容广场和文章详情效果。

后续真实数据阶段：

1. Supabase 项目创建，执行建表 SQL。
2. `server/` — 配置 `.env`，`npm run dev`（端口 3001）。
3. `crawler/` — 配置 `.env`，手动运行 `python main.py` 或等待 cron。
4. `web/` — 配置 `NEXT_PUBLIC_API_URL` 后切换至真实 API。

### 8.2 服务端口

| 服务 | 默认端口 |
|------|----------|
| Next.js | 3000 |
| Express | 3001（本轮占位，不启动） |
| Python | 无常驻端口（本轮占位，不运行） |

---

## 9. 验收标准

| # | 验收项 | 标准 |
|---|--------|------|
| 1 | 项目范围 | 本轮只实现 `web/` 前端；`server/`、`crawler/`、Supabase 不包含真实逻辑 |
| 2 | 首页 | `/` 静态壳严格仿制 BestBlogs，不依赖 API |
| 3 | 内容广场 | `/explore` Articles Tab 展示 mock 文章列表 |
| 4 | 文章详情 | `/article/[id]` 正确渲染 mock 文章字段 |
| 5 | mock 数据 | mock 数据集中管理，页面通过数据访问层读取 |
| 6 | UI 仿制 | 首页、Header、Footer、内容广场、文章详情视觉严格参考 BestBlogs |
| 7 | 主题切换 | 明/暗模式切换正常，刷新后偏好保持 |
| 8 | 占位交互 | 未实现功能点击弹出 Toast，不出现报错或白屏 |
| 9 | 代码结构 | 组件、数据、类型、布局、反馈交互模块清晰解耦 |
| 10 | frontend-design | 编写前端页面前必须使用 `frontend-design` skill |

---

## 10. 开放问题（后续迭代）

1. BestBlogs Explore 登录墙的具体绕过方案（后续后端/爬虫阶段实测）。
2. 文章详情正文 HTML 的 XSS 消毒策略（接入真实 API 时建议使用 DOMPurify）。
3. 正式上线前的品牌替换与自有数据源切换计划。
4. Phase 2 AI 模块的 LLM 选型与成本估算。
5. mock 数据与真实 API 字段之间的最终兼容策略。
