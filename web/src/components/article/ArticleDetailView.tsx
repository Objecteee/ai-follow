"use client";

import Link from "next/link";
import { ArrowLeft, ExternalLink } from "lucide-react";
import { NotImplementedButton } from "@/components/feedback/NotImplementedButton";
import { formatDate } from "@/lib/utils";
import type { Article } from "@/types/article";

interface ArticleDetailProps {
  article: Article;
}

export function ArticleDetailView({ article }: ArticleDetailProps) {
  return (
    <article className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
      <Link
        href="/explore"
        className="mb-8 inline-flex items-center gap-1.5 text-sm text-muted-foreground transition-colors hover:text-foreground"
      >
        <ArrowLeft className="h-4 w-4" />
        返回内容广场
      </Link>

      <header className="mb-8">
        <div className="mb-4 flex flex-wrap gap-2">
          {article.tags.map((tag) => (
            <span
              key={tag}
              className="rounded-full bg-accent/10 px-2.5 py-0.5 text-xs font-medium text-accent"
            >
              {tag}
            </span>
          ))}
        </div>

        <h1 className="font-serif text-3xl font-bold leading-tight tracking-tight text-foreground sm:text-4xl">
          {article.title}
        </h1>

        <p className="mt-4 text-lg leading-relaxed text-muted-foreground">
          {article.summary}
        </p>

        <div className="mt-6 flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-muted-foreground">
          <span>{article.author}</span>
          <span>·</span>
          <span>{article.source_name}</span>
          <span>·</span>
          <span>{formatDate(article.published_at)}</span>
          {article.score && (
            <>
              <span>·</span>
              <span className="font-medium text-accent">{article.score} 分</span>
            </>
          )}
        </div>
      </header>

      {article.cover_image && (
        <div className="mb-8 overflow-hidden rounded-2xl">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={article.cover_image}
            alt=""
            className="aspect-[16/9] w-full object-cover"
          />
        </div>
      )}

      <div
        className="article-content prose prose-neutral max-w-none dark:prose-invert prose-headings:font-serif prose-headings:font-bold prose-a:text-accent prose-p:leading-relaxed"
        dangerouslySetInnerHTML={{ __html: article.content_html }}
      />

      <div className="mt-10 flex flex-wrap items-center gap-3 border-t border-border pt-8">
        <a
          href={article.original_url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
        >
          阅读原文
          <ExternalLink className="h-4 w-4" />
        </a>
        <NotImplementedButton className="rounded-xl border border-border px-5 py-2.5 text-sm font-medium text-foreground transition-colors hover:bg-muted">
          AI 伴读
        </NotImplementedButton>
        <NotImplementedButton className="rounded-xl border border-border px-5 py-2.5 text-sm font-medium text-foreground transition-colors hover:bg-muted">
          收藏
        </NotImplementedButton>
      </div>
    </article>
  );
}
