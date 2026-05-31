"use client";

import { Check, X } from "lucide-react";
import { NotImplementedButton } from "@/components/feedback/NotImplementedButton";

const freeFeatures = [
  { label: "全部公共内容免费阅读", included: true },
  { label: "公共版每日早报", included: true },
  { label: "每周精选周刊", included: true },
  { label: "我的早报（图文/邮件）", included: false },
  { label: "每日回顾（Pro 专属）", included: false },
  { label: "自定义视图（最多 10 个）", included: false },
  { label: "AI 伴读（3 次/天）", included: false },
  { label: "订阅源（最多 500 个）", included: false },
  { label: "私有订阅源（最多 20 个）", included: false },
  { label: "OpenAPI 调用（50 次/天）", included: false },
  { label: "沉浸式翻译（3 次/天）", included: false },
];

const proFeatures = [
  { label: "全部公共内容免费阅读", included: true },
  { label: "公共版每日早报", included: true },
  { label: "每周精选周刊", included: true },
  { label: "我的早报（图文/邮件）", included: true },
  { label: "每日回顾（Pro 专属）", included: true },
  { label: "自定义视图（最多 10 个）", included: true },
  { label: "AI 伴读（30 次/天）", included: true },
  { label: "订阅源（最多 5000 个）", included: true },
  { label: "私有订阅源（最多 5000 个）+ OPML 批量导入", included: true },
  { label: "OpenAPI 调用（500 次/天）", included: true },
  { label: "沉浸式翻译（30 次/天）", included: true },
];

function PricingCard({
  title,
  price,
  priceNote,
  features,
  cta,
  highlighted = false,
  badge,
}: {
  title: string;
  price: string;
  priceNote?: string;
  features: { label: string; included: boolean }[];
  cta: string;
  highlighted?: boolean;
  badge?: string;
}) {
  return (
    <div
      className={`relative flex flex-col rounded-2xl border p-6 sm:p-8 ${
        highlighted
          ? "border-accent/30 bg-card shadow-lg ring-1 ring-accent/10"
          : "border-border bg-card shadow-sm"
      }`}
    >
      {badge && (
        <span className="absolute -top-3 left-6 rounded-full bg-accent px-3 py-0.5 text-xs font-semibold text-white">
          {badge}
        </span>
      )}
      <h3 className="text-lg font-semibold text-foreground">{title}</h3>
      <div className="mt-3 flex items-baseline gap-1">
        <span className="text-3xl font-bold text-foreground">{price}</span>
        {priceNote && (
          <span className="text-sm text-muted-foreground">{priceNote}</span>
        )}
      </div>
      <ul className="mt-6 flex-1 space-y-3">
        {features.map((feature) => (
          <li key={feature.label} className="flex items-start gap-2.5 text-sm">
            {feature.included ? (
              <Check className="mt-0.5 h-4 w-4 shrink-0 text-accent" />
            ) : (
              <X className="mt-0.5 h-4 w-4 shrink-0 text-muted-foreground/40" />
            )}
            <span
              className={
                feature.included
                  ? "text-foreground"
                  : "text-muted-foreground/60"
              }
            >
              {feature.label}
            </span>
          </li>
        ))}
      </ul>
      <NotImplementedButton
        className={`mt-8 w-full rounded-xl py-3 text-sm font-medium transition-colors ${
          highlighted
            ? "bg-primary text-primary-foreground hover:bg-primary/90"
            : "border border-border bg-background text-foreground hover:bg-muted"
        }`}
      >
        {cta}
      </NotImplementedButton>
    </div>
  );
}

export function PricingSection() {
  return (
    <section
      aria-label="Free 够用，Pro 真正懂你"
      className="border-y border-border/60 bg-muted/30 px-4 py-16 sm:px-6"
    >
      <div className="mx-auto max-w-5xl">
        <div className="text-center">
          <h2 className="font-serif text-3xl font-bold text-foreground sm:text-4xl">
            Free 够用，Pro 真正懂你
          </h2>
          <p className="mt-3 text-muted-foreground">
            Free 让你开始接触高质量内容。Pro 让这些内容真正变得更适合你。
          </p>
          <p className="mx-auto mt-2 max-w-2xl text-sm text-muted-foreground">
            Pro 多了 3 项我的空间能力（我的早报 / 每日回顾 /
            自定义视图），另有 5 项额度提升至 10 倍（AI 伴读 / 订阅源 /
            私有源 / OpenAPI / 沉浸式翻译）。
          </p>
        </div>

        <div className="mt-10 grid gap-6 md:grid-cols-2">
          <PricingCard
            title="免费版"
            price="$0"
            priceNote="永久免费"
            features={freeFeatures}
            cta="免费开始"
          />
          <PricingCard
            title="Pro"
            price="$4.9"
            priceNote="/ 月（早鸟价）"
            features={proFeatures}
            cta="订阅 Pro"
            highlighted
            badge="早鸟优惠"
          />
        </div>

        <p className="mt-6 text-center text-xs text-muted-foreground">
          早鸟优惠至 2026 年 9 月 1 日，之后恢复原价（首月 8 折）。
        </p>
      </div>
    </section>
  );
}
