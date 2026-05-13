import type { Metadata } from "next";
import { Geist } from "next/font/google";
import "./globals.css";
import { Providers } from "@/components/providers";

const geist = Geist({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Нүдний торлог бүрхэвчийн оношилгоо",
  description: "Торлог бүрхэвчийн өвчин илрүүлэх платформ",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="mn" className={geist.className}>
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
