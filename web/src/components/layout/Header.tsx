"use client";

import Link from "next/link";
import { Globe, Menu, Search, X } from "lucide-react";
import { useState } from "react";
import { NotImplementedButton, NotImplementedLink } from "@/components/feedback/NotImplementedButton";
import { ThemeToggle } from "@/components/layout/ThemeToggle";
import { cn } from "@/lib/utils";

function Logo({ className }: { className?: string }) {
  return (
    <Link href="/" className={cn("flex items-center gap-2.5", className)}>
      <span className="relative flex h-8 w-8 items-center justify-center">
        <span className="absolute h-5 w-5 rotate-12 rounded-sm bg-[#3B82F6]" />
        <span className="absolute h-5 w-5 -rotate-12 rounded-sm bg-[#F97316]" />
      </span>
      <span className="font-serif text-xl font-semibold tracking-tight text-foreground">
        BestBlogs
      </span>
    </Link>
  );
}

const mobileNavItems = [
  { label: "Free vs Pro", href: "#" },
  { label: "今日精选", href: "/explore" },
  { label: "工作原理", href: "#" },
  { label: "免费开始", href: "#" },
];

interface HeaderProps {
  variant?: "default" | "explore";
}

export function Header({ variant = "default" }: HeaderProps) {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <>
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-[100] focus:rounded-md focus:bg-background focus:px-4 focus:py-2 focus:shadow"
      >
        跳转到主要内容
      </a>

      <header className="sticky top-0 z-50 border-b border-border/60 bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <Logo />
            {variant === "default" && (
              <button
                type="button"
                aria-label="Menu"
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground md:hidden"
                onClick={() => setMenuOpen(true)}
              >
                <Menu className="h-5 w-5" />
              </button>
            )}
          </div>

          <div className="flex items-center gap-2">
            {variant === "explore" && (
              <NotImplementedButton
                aria-label="搜索"
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-background text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
              >
                <Search className="h-4 w-4" />
              </NotImplementedButton>
            )}

            <NotImplementedButton
              aria-label="切换语言"
              className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-background text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
            >
              <Globe className="h-4 w-4" />
            </NotImplementedButton>

            <ThemeToggle />

            <NotImplementedLink className="hidden rounded-lg px-3 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted sm:inline-block">
              登录
            </NotImplementedLink>
          </div>
        </div>
      </header>

      {menuOpen && variant === "default" && (
        <div className="fixed inset-0 z-[60] md:hidden">
          <button
            type="button"
            aria-label="Close overlay"
            className="absolute inset-0 bg-black/40"
            onClick={() => setMenuOpen(false)}
          />
          <div className="absolute right-0 top-0 h-full w-[min(100%,320px)] bg-background p-6 shadow-2xl">
            <div className="mb-8 flex items-center justify-between">
              <h2 className="text-lg font-semibold">Navigation</h2>
              <button
                type="button"
                aria-label="Close"
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg hover:bg-muted"
                onClick={() => setMenuOpen(false)}
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <nav className="flex flex-col gap-1">
              {mobileNavItems.map((item) =>
                item.href === "/explore" ? (
                  <Link
                    key={item.label}
                    href={item.href}
                    className="rounded-lg px-3 py-2.5 text-base font-medium hover:bg-muted"
                    onClick={() => setMenuOpen(false)}
                  >
                    {item.label}
                  </Link>
                ) : (
                  <NotImplementedButton
                    key={item.label}
                    className="rounded-lg px-3 py-2.5 text-left text-base font-medium hover:bg-muted"
                  >
                    {item.label}
                  </NotImplementedButton>
                ),
              )}
            </nav>
          </div>
        </div>
      )}
    </>
  );
}
