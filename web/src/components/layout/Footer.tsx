"use client";

import { ChevronDown } from "lucide-react";
import { useState } from "react";
import Link from "next/link";
import { NotImplementedLink } from "@/components/feedback/NotImplementedButton";

const footerSections = [
  {
    title: "开始阅读",
    items: [
      { label: "每日早报", href: "#" },
      { label: "每周精选", href: "#" },
      { label: "主题解读", href: "#" },
    ],
  },
  {
    title: "我的空间",
    items: [
      { label: "我的早报", href: "#" },
      { label: "我的关注", href: "#" },
      { label: "我的阅读", href: "#" },
      { label: "每日回顾", href: "#" },
    ],
  },
  {
    title: "了解 BestBlogs",
    items: [
      { label: "关于我们", href: "#" },
      { label: "更新日志", href: "#" },
      { label: "如何工作", href: "#" },
      { label: "作者博客", href: "#" },
    ],
  },
  {
    title: "帮助中心",
    items: [
      { label: "文档首页", href: "#" },
      { label: "快速开始", href: "#" },
      { label: "功能说明", href: "#" },
      { label: "常见问题", href: "#" },
    ],
  },
  {
    title: "资源",
    items: [
      { label: "Github 项目", href: "#" },
      { label: "服务状态", href: "#" },
      { label: "隐私政策", href: "#" },
      { label: "服务条款", href: "#" },
    ],
  },
];

function FooterLink({
  label,
  href,
}: {
  label: string;
  href: string;
}) {
  if (href === "/explore") {
    return (
      <Link
        href={href}
        className="text-sm text-muted-foreground transition-colors hover:text-foreground"
      >
        {label}
      </Link>
    );
  }

  return (
    <NotImplementedLink className="text-sm text-muted-foreground transition-colors hover:text-foreground">
      {label}
    </NotImplementedLink>
  );
}

export function Footer() {
  const [openSection, setOpenSection] = useState<string | null>(null);

  return (
    <footer className="border-t border-border/60 bg-background">
      <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6">
        <div className="hidden gap-8 md:grid md:grid-cols-5">
          {footerSections.map((section) => (
            <div key={section.title}>
              <h3 className="mb-4 text-sm font-semibold text-foreground">
                {section.title}
              </h3>
              <ul className="space-y-2.5">
                {section.items.map((item) => (
                  <li key={item.label}>
                    <FooterLink label={item.label} href={item.href} />
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="space-y-2 md:hidden">
          {footerSections.map((section) => {
            const isOpen = openSection === section.title;
            return (
              <div key={section.title} className="border-b border-border/60">
                <button
                  type="button"
                  className="flex w-full items-center justify-between py-3 text-left text-sm font-semibold"
                  onClick={() =>
                    setOpenSection(isOpen ? null : section.title)
                  }
                >
                  {section.title}
                  <ChevronDown
                    className={`h-4 w-4 transition-transform ${isOpen ? "rotate-180" : ""}`}
                  />
                </button>
                {isOpen && (
                  <ul className="space-y-2.5 pb-4 pl-1">
                    {section.items.map((item) => (
                      <li key={item.label}>
                        <FooterLink label={item.label} href={item.href} />
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            );
          })}
        </div>

        <div className="mt-10 border-t border-border/60 pt-8 text-center">
          <p className="text-sm font-medium text-foreground">
            BestBlogs · 发现真正适合你的高质量内容
          </p>
          <p className="mt-1 text-xs text-muted-foreground">
            © 2024-2026 BestBlogs.dev 版权所有
          </p>
        </div>
      </div>
    </footer>
  );
}
