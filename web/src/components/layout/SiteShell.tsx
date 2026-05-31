import { Footer } from "@/components/layout/Footer";
import { Header } from "@/components/layout/Header";
import { type ReactNode } from "react";

interface SiteShellProps {
  children: ReactNode;
  headerVariant?: "default" | "explore";
}

export function SiteShell({
  children,
  headerVariant = "default",
}: SiteShellProps) {
  return (
    <>
      <Header variant={headerVariant} />
      <main id="main-content" className="flex-1">
        {children}
      </main>
      <Footer />
    </>
  );
}
