import type { Metadata, Viewport } from "next";
import "./globals.css";

// System fonts only. So the build and the browser make no request to a font service.
export const metadata: Metadata = {
  title: "Cybergate Printing: Order online",
  description: "Check a price or place a printing order with the Cybergate Printing assistant.",
  icons: { icon: "/favicon.svg" },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#0f4c75",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full">
      <body className="h-full">{children}</body>
    </html>
  );
}
