import { SiteShell } from "@/components/layout/SiteShell";
import { BriefPreviewCard, HeroSection } from "@/components/home/HeroSection";
import { FeaturedSection } from "@/components/home/FeaturedSection";
import { PricingSection } from "@/components/home/PricingSection";
import { TrustSection } from "@/components/home/TrustSection";

export default function HomePage() {
  return (
    <SiteShell>
      <HeroSection />
      <BriefPreviewCard />
      <PricingSection />
      <FeaturedSection />
      <TrustSection />
    </SiteShell>
  );
}
