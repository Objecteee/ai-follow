"use client";

import { useNotImplemented } from "@/components/feedback/NotImplementedProvider";
import { cn } from "@/lib/utils";

const tabs = [
  { id: "all", label: "全部" },
  { id: "articles", label: "文章" },
  { id: "podcasts", label: "播客" },
  { id: "videos", label: "视频" },
  { id: "tweets", label: "推文" },
] as const;

export type ExploreTab = (typeof tabs)[number]["id"];

interface ExploreTabsProps {
  activeTab: ExploreTab;
  onTabChange: (tab: ExploreTab) => void;
}

export function ExploreTabs({ activeTab, onTabChange }: ExploreTabsProps) {
  const { showNotImplemented } = useNotImplemented();

  return (
    <div className="flex flex-wrap gap-2">
      {tabs.map((tab) => {
        const isActive = activeTab === tab.id;
        const isArticles = tab.id === "articles" || tab.id === "all";

        return (
          <button
            key={tab.id}
            type="button"
            className={cn(
              "rounded-full px-4 py-1.5 text-sm font-medium transition-colors",
              isActive
                ? "bg-primary text-primary-foreground"
                : "bg-muted text-muted-foreground hover:bg-muted/80 hover:text-foreground",
            )}
            onClick={() => {
              if (isArticles) {
                onTabChange(tab.id);
              } else {
                showNotImplemented();
              }
            }}
          >
            {tab.label}
          </button>
        );
      })}
    </div>
  );
}

interface ExplorePaginationProps {
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
}

export function ExplorePagination({
  page,
  totalPages,
  onPageChange,
}: ExplorePaginationProps) {
  if (totalPages <= 1) return null;

  return (
    <div className="mt-10 flex items-center justify-center gap-2">
      <button
        type="button"
        disabled={page <= 1}
        className="rounded-lg border border-border px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted disabled:cursor-not-allowed disabled:opacity-40"
        onClick={() => onPageChange(page - 1)}
      >
        上一页
      </button>
      <span className="px-3 text-sm text-muted-foreground">
        {page} / {totalPages}
      </span>
      <button
        type="button"
        disabled={page >= totalPages}
        className="rounded-lg border border-border px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted disabled:cursor-not-allowed disabled:opacity-40"
        onClick={() => onPageChange(page + 1)}
      >
        下一页
      </button>
    </div>
  );
}
