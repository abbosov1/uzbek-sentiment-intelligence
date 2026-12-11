import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: "Uzbek Sentiment Intelligence",
  description:
    "O‘zbekcha mijoz fikrlari va sharhlarini tahlil qilish platformasi.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="uz">
      <body>{children}</body>
    </html>
  );
}
