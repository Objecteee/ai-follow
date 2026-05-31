"use client";

import { useState } from "react";
import { ArticleCard } from "@/components/explore/ArticleCard";
import {
  ExplorePagination,
  ExploreTabs,
  type ExploreTab,
} from "@/components/explore/ExploreTabs";
import type { PaginatedArticles } from "@/types/article";

interface ExplorePageClientProps {
  initialData: PaginatedArticles;
}

export function ExplorePageClient({ initialData }: ExplorePageClientProps) {
  const [activeTab, setActiveTab] = useState<ExploreTab>("articles");
  const [data, setData] = useState(initialData);
  const [loading, setLoading] = useState(false);

  async function loadPage(nextPage: number, tab: ExploreTab) {
    setLoading(true);
    try {
      const params = new URLSearchParams({
        page: String(nextPage),
        limit: "12",
        tab,
      });
      const response = await fetch(`/api/mock/articles?${params.toString()}`);
      const result = (await response.json()) as PaginatedArticles;
      setData(result);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6">
      <div className="mb-8">
        <h1 className="font-serif text-3xl font-bold text-foreground sm:text-4xl">
          内容广场
        </h1>
        <p className="mt-2 text-muted-foreground">
          来自我们精选公共内容库的高质量内容
        </p>
      </div>

      <ExploreTabs
        activeTab={activeTab}
        onTabChange={(tab) => {
          setActiveTab(tab);
          void loadPage(1, tab);
        }}
      />

      <div
        className={`mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 ${loading ? "opacity-60" : ""}`}
      >
        {data.data.map((article) => (
          <ArticleCard key={article.id} article={article} />
        ))}
      </div>

      <ExplorePagination
        page={data.pagination.page}
        totalPages={data.pagination.totalPages}
        onPageChange={(nextPage) => void loadPage(nextPage, activeTab)}
      />
    </div>
  );
}
