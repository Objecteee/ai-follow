"use client";

import { NotImplementedButton } from "@/components/feedback/NotImplementedButton";

const featuredItems = [
  {
    type: "文章精选",
    title: "OpenClaw 与 Hermes：源码里的 AI Agent 架构知识大复盘",
    summary:
      "本文通过深度拆解 OpenClaw 和 Hermes 两个开源 AI Agent 框架的源码，系统总结了 Agent 架构在消息路由、记忆管理、上下文工程、安全沙箱等核心模块的设计取舍与工程实践。",
    source: "腾讯技术工程",
    date: "05-29",
  },
  {
    type: "推文精选",
    title: "AI Agent 产品进入诡异阶段：大家都在造奢侈品",
    summary:
      "玉伯认为当前 AI Agent 产品陷入为有钱人服务的怪圈，真正好用的产品依赖昂贵模型，To C 端豆包最强但未必能走到终局，To B 端则利用企业焦虑赚钱，最稳的反而是课程和咨询。",
    source: "Frank Wang 玉伯(@lifesinger)",
    date: "05-02",
  },
  {
    type: "播客精选",
    title: "支撑你走了很久的一句话是什么",
    summary:
      "通过十句名言警句，探讨如何与时间、命运、自我和生命相处，倡导在快节奏时代保持韧性、接纳复杂性并体验生命的全部。",
    source: "谭立人",
    date: "今天",
  },
];

export function FeaturedSection() {
  return (
    <section
      aria-label="今天值得读的，BestBlogs 已经选好了"
      className="px-4 py-16 sm:px-6"
    >
      <div className="mx-auto max-w-5xl">
        <p className="text-center text-sm font-medium text-accent">
          不是更多内容，而是更适合你的内容
        </p>
        <h2 className="mt-2 text-center font-serif text-3xl font-bold text-foreground sm:text-4xl">
          今天值得读的，BestBlogs 已经选好了
        </h2>
        <p className="mx-auto mt-3 max-w-2xl text-center text-muted-foreground">
          每天从大量文章、播客、视频和推文中，先由 AI 初筛，再由人工校准。
        </p>

        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {featuredItems.map((item) => (
            <NotImplementedButton
              key={item.title}
              className="group rounded-2xl border border-border bg-card p-5 text-left shadow-sm transition-all hover:border-accent/20 hover:shadow-md"
            >
              <span className="inline-block rounded-full bg-accent/10 px-2.5 py-0.5 text-xs font-medium text-accent">
                {item.type}
              </span>
              <h3 className="mt-3 line-clamp-2 font-semibold leading-snug text-foreground group-hover:text-accent">
                {item.title}
              </h3>
              <p className="mt-2 line-clamp-3 text-sm leading-relaxed text-muted-foreground">
                {item.summary}
              </p>
              <p className="mt-4 text-xs text-muted-foreground">
                {item.source} · {item.date}
              </p>
            </NotImplementedButton>
          ))}
        </div>

        <p className="mt-8 text-center text-sm text-muted-foreground">
          从 RSS、X、YouTube、Podcast 等来源筛选一手优质内容
        </p>
      </div>
    </section>
  );
}
