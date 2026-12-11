import { Shell } from "@/components/shell";
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CarbonLedger — Retirement integrity",
  description:
    "Independent, evidence-based carbon credit retirement due diligence.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className="dark">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
