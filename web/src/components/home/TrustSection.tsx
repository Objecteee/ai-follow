"use client";

import { ArrowRight } from "lucide-react";
import { NotImplementedButton } from "@/components/feedback/NotImplementedButton";

const steps = [
  {
    number: "01",
    title: "关注你信任的来源",
    description:
      "添加 RSS、X 账号、YouTube 频道、播客节目等内容来源，建立你自己的信息输入边界。",
  },
  {
    number: "02",
    title: "告诉 BestBlogs 你关心什么",
    description:
      "通过兴趣标签、阅读、收藏、划线和反馈，逐步形成你的阅读偏好。",
  },
  {
    number: "03",
    title: "每天生成更适合你的内容",
    description:
      "BestBlogs 根据你的关注和阅读行为，整理我的早报和个人阅读流。读得越多，越懂你。",
  },
];

export function TrustSection() {
  return (
    <section
      aria-label="可信的私人阅读助手"
      className="border-t border-border/60 bg-muted/20 px-4 py-16 sm:px-6"
    >
      <div className="mx-auto max-w-5xl">
        <div className="text-center">
          <h2 className="font-serif text-3xl font-bold text-foreground sm:text-4xl">
            可信的私人阅读助手
          </h2>
          <p className="mt-3 text-muted-foreground">
            从高质量内容开始，建立属于你的阅读节奏。
          </p>
        </div>

        <div className="mt-12 grid gap-8 md:grid-cols-3">
          {steps.map((step) => (
            <div key={step.number} className="text-center md:text-left">
              <span className="text-4xl font-bold text-accent/20">
                {step.number}
              </span>
              <h3 className="mt-2 text-lg font-semibold text-foreground">
                {step.title}
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
                {step.description}
              </p>
            </div>
          ))}
        </div>

        <p className="mx-auto mt-12 max-w-2xl text-center text-sm leading-relaxed text-muted-foreground">
          AI 放大判断力，不替代判断力。读什么、信什么、如何理解，始终由你决定。
        </p>

        <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <NotImplementedButton className="inline-flex items-center gap-2 rounded-xl bg-primary px-6 py-3 text-sm font-medium text-primary-foreground shadow-md transition-all hover:bg-primary/90">
            体验我的早报
            <ArrowRight className="h-4 w-4" />
          </NotImplementedButton>
          <NotImplementedButton className="inline-flex items-center gap-2 rounded-xl border border-border bg-card px-6 py-3 text-sm font-medium text-foreground transition-colors hover:bg-muted">
            浏览精选周刊
          </NotImplementedButton>
        </div>
      </div>
    </section>
  );
}
