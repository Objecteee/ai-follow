import { notFound } from "next/navigation";
import { SiteShell } from "@/components/layout/SiteShell";
import { ArticleDetailView } from "@/components/article/ArticleDetailView";
import { getArticleById } from "@/data/articles";

interface ArticlePageProps {
  params: Promise<{ id: string }>;
}

export default async function ArticlePage({ params }: ArticlePageProps) {
  const { id } = await params;
  const article = await getArticleById(id);

  if (!article) {
    notFound();
  }

  return (
    <SiteShell headerVariant="explore">
      <ArticleDetailView article={article} />
    </SiteShell>
  );
}
