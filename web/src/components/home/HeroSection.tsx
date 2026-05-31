"use client";

import { ArrowRight, BookOpen, Compass, Zap } from "lucide-react";
import SplitText from "@/components/react-bits/SplitText";
import { NotImplementedButton } from "@/components/feedback/NotImplementedButton";
import Link from "next/link";

const features = [
  { icon: BookOpen, label: "读得更少一点" },
  { icon: Compass, label: "判断更稳一点" },
  { icon: Zap, label: "理解更快一点" },
];

export function HeroSection() {
  return (
    <section
      aria-label="发现真正适合你的高质量内容"
      className="relative overflow-hidden px-4 pb-8 pt-12 sm:px-6 sm:pt-16"
    >
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(249,115,22,0.06),transparent_60%)]" />

      <div className="relative mx-auto max-w-3xl text-center">
        <p className="mb-4 text-sm font-semibold tracking-wide text-accent">
          AI 驱动的私人阅读助手
        </p>

        <h1 className="font-serif text-4xl font-bold leading-tight tracking-tight text-foreground sm:text-5xl">
          <SplitText text="发现真正适合你的高质量内容" delay={30} />
        </h1>

        <p className="mx-auto mt-5 max-w-2xl text-base leading-relaxed text-muted-foreground sm:text-lg">
          BestBlogs 每天从优质订阅源中筛选内容，结合你的关注、兴趣和阅读行为，整理真正适合你的内容。
        </p>

        <ul className="mt-8 flex flex-wrap items-center justify-center gap-x-6 gap-y-3">
          {features.map(({ icon: Icon, label }) => (
            <li
              key={label}
              className="flex items-center gap-2 text-sm text-muted-foreground"
            >
              <Icon className="h-4 w-4 text-accent" />
              {label}
            </li>
          ))}
        </ul>

        <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <NotImplementedButton className="inline-flex items-center gap-2 rounded-xl bg-primary px-6 py-3 text-sm font-medium text-primary-foreground shadow-md transition-all hover:bg-primary/90 hover:shadow-lg">
            体验我的早报
            <ArrowRight className="h-4 w-4" />
          </NotImplementedButton>
          <NotImplementedButton className="inline-flex items-center gap-2 rounded-xl border border-border bg-card px-6 py-3 text-sm font-medium text-foreground transition-colors hover:bg-muted">
            浏览精选周刊
          </NotImplementedButton>
        </div>

        <p className="mt-5 text-xs text-muted-foreground">
          7 天 Pro 试用 · 无需信用卡 · 早鸟价 $4.9 / 月
        </p>
      </div>
    </section>
  );
}

export function BriefPreviewCard() {
  return (
    <section className="px-4 pb-12 sm:px-6">
      <div className="mx-auto max-w-3xl">
        <NotImplementedButton className="group w-full rounded-2xl border border-border bg-card p-6 text-left shadow-sm transition-all hover:shadow-md sm:p-8">
          <p className="text-xs font-medium text-accent">今日早报 · 2026-05-31</p>
          <h3 className="mt-2 font-serif text-xl font-bold leading-snug text-foreground sm:text-2xl">
            EP73 · Codex 开发操作系统、RAG 检索架构失效、AI 认知异化 · 05-31 早报
          </h3>
          <p className="mt-2 text-xs text-muted-foreground">
            3 头条 · 7 精选 · 30 篇内容池
          </p>
          <div className="mt-4 rounded-xl bg-accent/5 p-4 text-sm leading-relaxed text-muted-foreground">
            没有工程背景的产品负责人，如何用 Codex 独自完成过去 15 人花 18 个月才能交付的
            MVP？OpenAI 这期播客给出的不是理论，而是 PR 自动审查、Linear
            任务管理、隔夜研究一气呵成的第一手演示。第二篇拆解 RAG 检索的 5
            类架构性失效，换模型未必有用，上游过滤才是被低估的杠杆。
          </div>
          <span className="mt-4 inline-flex items-center gap-1 text-sm font-medium text-accent">
            阅读今日早报
            <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
          </span>
        </NotImplementedButton>

        <div className="mt-4 flex flex-wrap justify-center gap-3 text-sm">
          <Link
            href="/explore"
            className="text-muted-foreground transition-colors hover:text-accent"
          >
            每日早报
          </Link>
          <NotImplementedButton className="text-muted-foreground transition-colors hover:text-accent">
            精选周刊
          </NotImplementedButton>
          <NotImplementedButton className="text-muted-foreground transition-colors hover:text-accent">
            主题解读
          </NotImplementedButton>
          <Link
            href="/explore"
            className="font-medium text-accent transition-colors hover:text-accent/80"
          >
            浏览全部精选
          </Link>
        </div>
      </div>
    </section>
  );
}
