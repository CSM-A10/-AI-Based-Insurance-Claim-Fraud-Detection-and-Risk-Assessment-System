import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: "Aurelia | Insurance intelligence",
  icons: { icon: "/icon.svg" },
  description: "Automotive claim assessment and human-led investigation.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
