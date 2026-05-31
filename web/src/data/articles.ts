import { mockArticles } from "@/data/mockArticles";
import type { Article, PaginatedArticles } from "@/types/article";

export async function getArticles(
  page = 1,
  limit = 20,
): Promise<PaginatedArticles> {
  const sorted = [...mockArticles].sort(
    (a, b) =>
      new Date(b.published_at).getTime() - new Date(a.published_at).getTime(),
  );
  const start = (page - 1) * limit;
  const data = sorted.slice(start, start + limit);
  const total = sorted.length;

  return {
    data,
    pagination: {
      page,
      limit,
      total,
      totalPages: Math.ceil(total / limit),
    },
  };
}

export async function getArticleById(id: string): Promise<Article | null> {
  return (
    mockArticles.find(
      (article) => article.id === id || article.source_id === id,
    ) ?? null
  );
}
