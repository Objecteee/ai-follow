import Link from "next/link";
import { SiteShell } from "@/components/layout/SiteShell";

export default function NotFound() {
  return (
    <SiteShell>
      <div className="mx-auto flex max-w-lg flex-col items-center px-4 py-24 text-center">
        <h1 className="font-serif text-4xl font-bold text-foreground">404</h1>
        <p className="mt-3 text-muted-foreground">页面不存在</p>
        <Link
          href="/explore"
          className="mt-6 rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-primary-foreground"
        >
          返回内容广场
        </Link>
      </div>
    </SiteShell>
  );
}
