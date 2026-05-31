import Link from "next/link";
import { formatDate } from "@/lib/utils";
import type { Article } from "@/types/article";

interface ArticleCardProps {
  article: Article;
}

export function ArticleCard({ article }: ArticleCardProps) {
  return (
    <Link
      href={`/article/${article.id}`}
      className="group flex flex-col overflow-hidden rounded-2xl border border-border bg-card shadow-sm transition-all hover:border-accent/20 hover:shadow-md"
    >
      {article.cover_image && (
        <div className="relative aspect-[16/9] overflow-hidden bg-muted">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={article.cover_image}
            alt=""
            className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
          />
        </div>
      )}
      <div className="flex flex-1 flex-col p-5">
        <div className="mb-2 flex flex-wrap items-center gap-2">
          {article.tags.slice(0, 2).map((tag) => (
            <span
              key={tag}
              className="rounded-full bg-accent/10 px-2 py-0.5 text-xs font-medium text-accent"
            >
              {tag}
            </span>
          ))}
          {article.score && (
            <span className="ml-auto text-xs font-medium text-muted-foreground">
              {article.score} 分
            </span>
          )}
        </div>
        <h3 className="line-clamp-2 font-semibold leading-snug text-foreground transition-colors group-hover:text-accent">
          {article.title}
        </h3>
        <p className="mt-2 line-clamp-2 flex-1 text-sm leading-relaxed text-muted-foreground">
          {article.summary}
        </p>
        <p className="mt-4 text-xs text-muted-foreground">
          {article.source_name} · {formatDate(article.published_at)}
        </p>
      </div>
    </Link>
  );
}
