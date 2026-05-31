import type { Article } from "@/types/article";

export const mockArticles: Article[] = [
  {
    id: "1",
    source_id: "48bd969b",
    title: "OpenClaw 与 Hermes：源码里的 AI Agent 架构知识大复盘",
    summary:
      "本文通过深度拆解 OpenClaw 和 Hermes 两个开源 AI Agent 框架的源码，系统总结了 Agent 架构在消息路由、记忆管理、上下文工程、安全沙箱等核心模块的设计取舍与工程实践。",
    author: "腾讯技术工程",
    source_name: "腾讯技术工程",
    published_at: "2026-05-29T08:00:00Z",
    original_url: "https://www.bestblogs.dev/article/48bd969b",
    cover_image:
      "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800&q=80",
    tags: ["AI Agent", "架构", "开源"],
    score: 92,
    content_html: `
      <p>AI Agent 框架正在快速演进，OpenClaw 与 Hermes 代表了两种典型工程路径：前者强调消息路由与多 Agent 协作，后者聚焦上下文工程与工具调用稳定性。</p>
      <h2>消息路由层</h2>
      <p>在 OpenClaw 中，消息路由并非简单的 publish/subscribe，而是通过显式状态机管理 Agent 间通信，避免循环调用与上下文污染。</p>
      <h2>记忆管理</h2>
      <p>Hermes 采用分层记忆结构：短期工作记忆、会话摘要记忆与长期向量记忆，分别对应不同的检索与写入策略。</p>
      <h2>工程启示</h2>
      <p>对于准备落地 Agent 系统的团队，建议优先评估路由层与记忆层的边界设计，而非过早优化模型选型。</p>
    `,
  },
  {
    id: "2",
    source_id: "aecf2588",
    title: "RAG 检索的 5 类架构性失效：换模型未必有用",
    summary:
      "大多数 RAG 生产失败并非生成质量问题，而是检索链路在上游就已失效。本文梳理五类结构性故障模式，并给出可操作的过滤与分层策略。",
    author: "BestBlogs 精选",
    source_name: "BestBlogs",
    published_at: "2026-05-30T10:30:00Z",
    original_url: "https://www.bestblogs.dev/article/aecf2588",
    cover_image:
      "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=800&q=80",
    tags: ["RAG", "检索", "架构"],
    score: 95,
    content_html: `
      <p>当 RAG 系统回答不准确时，团队的第一反应往往是更换更大的模型。但在大量生产案例中，真正的问题出在检索之前。</p>
      <h2>五类失效模式</h2>
      <ul>
        <li>文档切片策略与查询粒度不匹配</li>
        <li>缺少领域过滤导致噪声文档进入候选集</li>
        <li>Embedding 模型与业务语料分布偏移</li>
        <li>重排层缺失或阈值设置不当</li>
        <li>多跳检索未建立中间验证机制</li>
      </ul>
      <p>上游过滤是被低估的杠杆：在增加模型参数之前，先建立可观测的检索漏斗。</p>
    `,
  },
  {
    id: "3",
    source_id: "codex-mvp",
    title: "没有工程背景的产品负责人，如何用 Codex 独自交付 MVP",
    summary:
      "OpenAI 最新播客展示了 PR 自动审查、Linear 任务管理、隔夜研究一气呵成的第一手演示，非工程背景的产品负责人也能在数周内完成过去团队数月的交付量。",
    author: "OpenAI Podcast",
    source_name: "OpenAI",
    published_at: "2026-05-31T06:00:00Z",
    original_url: "https://www.bestblogs.dev/article/codex-mvp",
    tags: ["Codex", "MVP", "产品"],
    score: 90,
    content_html: `
      <p>Codex 正在改变「谁能构建软件」的边界。播客中的案例展示了一位产品负责人如何在没有传统工程团队的情况下，完成从需求到部署的完整闭环。</p>
      <h2>关键工作流</h2>
      <p>PR 自动审查、任务管理工具集成、以及隔夜研究三项能力组合，使得单人开发者也能维持较高的交付节奏。</p>
    `,
  },
  {
    id: "4",
    source_id: "agent-luxury",
    title: "AI Agent 产品进入诡异阶段：大家都在造奢侈品",
    summary:
      "玉伯认为当前 AI Agent 产品陷入为有钱人服务的怪圈，真正好用的产品依赖昂贵模型，To C 端豆包最强但未必能走到终局。",
    author: "Frank Wang 玉伯",
    source_name: "X / Twitter",
    published_at: "2026-05-02T12:00:00Z",
    original_url: "https://www.bestblogs.dev/article/agent-luxury",
    tags: ["AI Agent", "产品", "行业观察"],
    score: 88,
    content_html: `
      <p>当 Agent 产品的核心体验绑定在最昂贵的模型上时，商业化路径会自然滑向高净值用户，而非大众市场。</p>
      <p>玉伯指出，To B 端利用企业焦虑赚钱的模式看似稳定，但 To C 端真正的终局可能属于能够平衡成本与体验的产品。</p>
    `,
  },
  {
    id: "5",
    source_id: "claude-interpret",
    title: "Anthropic 稀疏自编码器：3400 万可解释特征如何改变 LLM 认知",
    summary:
      "Anthropic 在 Claude 3 Sonnet 中通过稀疏自编码器 surfaced 3400 万个可解释特征，为 LLM 可解释性研究提供了全新视角。",
    author: "Anthropic",
    source_name: "Anthropic Research",
    published_at: "2026-05-28T14:00:00Z",
    original_url: "https://www.bestblogs.dev/article/claude-interpret",
    tags: ["Claude", "可解释性", "研究"],
    score: 91,
    content_html: `
      <p>稀疏自编码器（Sparse Autoencoders）让研究者能够在不破坏模型性能的前提下，识别出与人类可理解概念对应的内部特征。</p>
      <p>这一进展意味着 LLM 不再是完全的黑箱——至少在特定任务上，我们可以追踪模型「正在想什么」。</p>
    `,
  },
  {
    id: "6",
    source_id: "agent-engineer",
    title: "为什么资深工程师在构建 Agent 时会卡住？",
    summary:
      "Philipp Schmid 指出，Agent 开发的核心挑战不是代码能力，而是系统设计思维：状态管理、失败恢复与边界定义才是瓶颈。",
    author: "Philipp Schmid",
    source_name: "Hugging Face",
    published_at: "2026-05-27T09:00:00Z",
    original_url: "https://www.bestblogs.dev/article/agent-engineer",
    tags: ["Agent", "工程", "最佳实践"],
    score: 87,
    content_html: `
      <p>资深工程师习惯了确定性系统，但 Agent 系统本质上是概率性的。这种范式差异导致了常见的「卡住」现象。</p>
      <p>解决方案不是写更多代码，而是建立清晰的 Agent 边界、工具契约和失败恢复策略。</p>
    `,
  },
  {
    id: "7",
    source_id: "ai-alienation",
    title: "AI 认知异化：能力退化之外更深的不安",
    summary:
      "AI 造成的不只是能力退化，而是认知成果与主体形成过程的断裂，一种新的异化正在发生。",
    author: "BestBlogs 精选",
    source_name: "BestBlogs",
    published_at: "2026-05-26T16:00:00Z",
    original_url: "https://www.bestblogs.dev/article/ai-alienation",
    tags: ["AI", "认知", "哲学"],
    score: 89,
    content_html: `
      <p>当我们将思考外包给 AI 时，失去的可能不只是技能，而是形成独立判断力的过程本身。</p>
      <p>这种「认知异化」比简单的能力退化更难察觉，也更难逆转。</p>
    `,
  },
  {
    id: "8",
    source_id: "kling-ai",
    title: "LatePost 独家 | 快手 Kling AI MAU 突破 1200 万",
    summary:
      "快手旗下 Kling AI 月活用户突破 1200 万，视频生成赛道竞争进入白热化阶段，国内外产品差距正在快速缩小。",
    author: "LatePost",
    source_name: "晚点 LatePost",
    published_at: "2026-05-25T11:00:00Z",
    original_url: "https://www.bestblogs.dev/article/kling-ai",
    tags: ["视频生成", "Kling", "行业"],
    score: 86,
    content_html: `
      <p>Kling AI 的快速增长表明，视频生成已从实验室走向大规模消费级应用。</p>
      <p>竞争焦点正从「能否生成」转向「生成质量、可控性与工作流集成」。</p>
    `,
  },
  {
    id: "9",
    source_id: "mcp-protocol",
    title: "MCP 协议如何成为 AI 工具集成的 USB 接口",
    summary:
      "Model Context Protocol 正在标准化 AI 与外部工具的连接方式，开发者可以用统一接口接入数据库、API 和本地文件系统。",
    author: "Anthropic",
    source_name: "Anthropic Engineering",
    published_at: "2026-05-24T08:00:00Z",
    original_url: "https://www.bestblogs.dev/article/mcp-protocol",
    tags: ["MCP", "工具集成", "协议"],
    score: 93,
    content_html: `
      <p>MCP 的核心价值在于解耦：AI 应用不需要为每个工具编写专用集成代码，只需实现 MCP 客户端即可访问所有兼容工具。</p>
    `,
  },
  {
    id: "10",
    source_id: "llm-cost",
    title: "2026 年 LLM 推理成本下降曲线与产品启示",
    summary:
      "推理成本以每年 10 倍速度下降，这意味着 yesterday 的 Pro 功能 tomorrow 可能成为免费标配，产品策略需要重新校准。",
    author: "a]6z",
    source_name: "Andreessen Horowitz",
    published_at: "2026-05-23T13:00:00Z",
    original_url: "https://www.bestblogs.dev/article/llm-cost",
    tags: ["LLM", "成本", "商业"],
    score: 85,
    content_html: `
      <p>成本曲线是 AI 产品策略的隐藏变量。当推理成本持续下降，基于用量的定价模型将面临压力。</p>
    `,
  },
  {
    id: "11",
    source_id: "cursor-agent",
    title: "Cursor Agent 模式：IDE 内 AI 协作的下一个范式",
    summary:
      "Cursor 的 Agent 模式将代码编辑、终端操作和文件管理整合为统一的 AI 驱动工作流，重新定义了开发者与 AI 的协作边界。",
    author: "Cursor Team",
    source_name: "Cursor Blog",
    published_at: "2026-05-22T10:00:00Z",
    original_url: "https://www.bestblogs.dev/article/cursor-agent",
    tags: ["Cursor", "Agent", "开发工具"],
    score: 88,
    content_html: `
      <p>Agent 模式不是简单的代码补全升级，而是将 AI 从「助手」提升为「协作者」，能够自主规划并执行多步骤任务。</p>
    `,
  },
  {
    id: "12",
    source_id: "gpt5-rumors",
    title: "GPT-5 发布前瞻：多模态、推理与 Agent 的三位一体",
    summary:
      "据多方消息，GPT-5 将在推理能力、多模态理解和 Agent 编排三个维度同时突破，可能重新定义 AI 产品的竞争格局。",
    author: "The Information",
    source_name: "The Information",
    published_at: "2026-05-21T07:00:00Z",
    original_url: "https://www.bestblogs.dev/article/gpt5-rumors",
    tags: ["GPT-5", "OpenAI", "前瞻"],
    score: 84,
    content_html: `
      <p>如果 GPT-5 确实在三个维度同时突破，现有基于 GPT-4 构建的产品将面临全面重构的压力。</p>
    `,
  },
];
