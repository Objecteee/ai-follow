import "@/app/globals.css";
import { NotImplementedProvider } from "@/components/feedback/NotImplementedProvider";
import { ThemeProvider } from "@/components/layout/ThemeProvider";
import type { Metadata } from "next";
import { Noto_Sans_SC, Source_Serif_4 } from "next/font/google";
import { Toaster } from "sonner";

const notoSans = Noto_Sans_SC({
  subsets: ["latin"],
  variable: "--font-noto-sans",
  weight: ["400", "500", "600", "700"],
});

const sourceSerif = Source_Serif_4({
  subsets: ["latin"],
  variable: "--font-source-serif",
  weight: ["600", "700"],
});

export const metadata: Metadata = {
  title: "BestBlogs - 发现真正适合你的高质量内容",
  description:
    "BestBlogs 每天从优质订阅源中筛选内容，结合你的关注、兴趣和阅读行为，整理真正适合你的内容。",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="zh-CN"
      className={`${notoSans.variable} ${sourceSerif.variable} h-full`}
      suppressHydrationWarning
    >
      <body className="min-h-full flex flex-col bg-background font-sans text-foreground antialiased">
        <ThemeProvider>
          <NotImplementedProvider>
            {children}
            <Toaster
              position="bottom-center"
              toastOptions={{
                classNames: {
                  toast:
                    "rounded-xl border border-border bg-card text-foreground shadow-lg",
                },
              }}
            />
          </NotImplementedProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
