import { SiteShell } from "@/components/layout/SiteShell";
import { ExplorePageClient } from "@/components/explore/ExplorePageClient";
import { getArticles } from "@/data/articles";

export default async function ExplorePage() {
  const initialData = await getArticles(1, 12);

  return (
    <SiteShell headerVariant="explore">
      <ExplorePageClient initialData={initialData} />
    </SiteShell>
  );
}
