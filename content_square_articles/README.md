# BestBlogs 内容广场文章爬虫 - 数据结构说明

## 📁 文件结构

```
content_square_articles/
├── 001_Introducing Claude Opus 4.8.json          # 单篇文章JSON
├── 002_The Pulse_ Forward deployed...json
├── ...
├── 010_万级实时推理...json
├── index.json                                    # 文章索引
└── summary.json                                  # 数据汇总
```

## 📝 JSON 数据结构

### 单篇文章JSON格式 (001_xxx.json)

```json
{
  "title": "文章标题",
  "url": "https://www.bestblogs.dev/article/xxx",
  "content": "完整文章内容...",
  "author": "作者名称（如果有）",
  "source": "文章来源（如果有）",
  "publish_date": "发布时间",
  "read_time": "1596 字 (约 7 分钟)",
  "ai_summary": "AI摘要内容",
  "recommend_reason": "推荐理由",
  "tags": ["标签1", "标签2"],  // 标签列表
  "rating": 2,                    // 评分（五角星数量）
  "crawled_at": "2026-05-31 19:48:44"  // 爬取时间
}
```

### index.json 格式

```json
{
  "scrape_time": "爬取时间",
  "email": "用户邮箱",
  "total_articles": 10,
  "source": "content_square",
  "filter": "articles_only",
  "articles": [
    {
      "index": 1,
      "title": "文章标题",
      "url": "文章URL",
      "rating": 2
    }
  ]
}
```

### summary.json 格式

```json
{
  "scrape_info": {
    "scrape_time": "爬取时间",
    "email": "用户邮箱",
    "source": "content_square",
    "content_type": "articles_only",
    "filter_out": ["videos", "blogs"]
  },
  "statistics": {
    "total_articles": 10,
    "articles_with_content": 10
  },
  "articles": [
    {
      "title": "文章标题",
      "url": "文章URL",
      "rating": 2,
      "content": "文章内容前100字符..."
    }
  ]
}
```

## ⭐ 评分说明

- 评分通过统计文章中的⭐符号数量获取
- 评分范围：1-10分
- 示例：
  - 2⭐ = 较低评分
  - 8⭐ = 高评分（优质精选内容）

## 🏷️ 标签说明

- 目前BestBlogs网站的公开文章**没有传统意义上的标签**
- 文章通过以下方式组织：
  - AI智能推荐
  - 精选内容（⭐标记）
  - 来源分类（腾讯技术工程、阿里云开发者等）
  - 阅读时长
- `tags`字段在当前版本中为空数组`[]`

## 📊 示例数据

### 高评分文章 (8⭐)

```json
{
  "title": "OpenClaw 与 Hermes：源码里的 AI Agent 架构知识大复盘",
  "rating": 8,
  "read_time": "55281 字 (约 222 分钟)",
  "source": "腾讯技术工程"
}
```

### 普通评分文章 (2⭐)

```json
{
  "title": "Introducing Claude Opus 4.8",
  "rating": 2,
  "read_time": "1596 字 (约 7 分钟)",
  "source": "Anthropic News"
}
```

## 🔄 如何重新爬取

如果需要重新爬取数据：

```bash
cd "d:\爬虫\pachong"
python content_square_scraper.py
```

程序会自动：
1. 打开Edge浏览器
2. 等待手动登录
3. 访问内容广场（仅文章）
4. 爬取所有文章及其标签、评分
5. 保存为JSON格式

## 📋 爬取的文章列表

1. Introducing Claude Opus 4.8 (2⭐)
2. The Pulse: Forward deployed engineering (2⭐)
3. How we contain Claude across products (2⭐)
4. OpenClaw 与 Hermes (8⭐) ← 最高评分
5. Introducing dynamic workflows | Claude (2⭐)
6. 让 AI 自己做增长 (2⭐)
7. Harness 的尽头不是缰绳 (2⭐)
8. Harness Engineering: C 端 AIGC (2⭐)
9. 从透明开发到系统工程：AgentScope 2.0 (2⭐)
10. 万级实时推理的商品领域 Agent (2⭐)

## 💡 注意事项

- **评分**：通过统计⭐符号获得，部分长文章因包含多个⭐标记而评分较高
- **标签**：网站目前不使用传统标签系统
- **内容**：已过滤掉导航栏、设置向导等无关内容
- **格式**：使用标准JSON格式，便于程序处理和数据分析

---

生成时间: 2026-05-31
爬虫版本: content_square_scraper.py
