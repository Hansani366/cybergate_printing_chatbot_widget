import type { NextConfig } from "next";

// In Docker, Nginx sends /api to the API before a request reaches Next.js.
// For `npm run dev` this rewrite sends /api to the local API instead.
const apiUrl = process.env.API_URL ?? "http://localhost:8000";

// Sites that may show the widget (/embed) in an iframe. Fixed at build time.
const widgetSites = (process.env.WIDGET_ALLOWED_ORIGINS ?? "https://cybergate.lk https://www.cybergate.lk").trim();

const common = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "same-origin" },
];

const nextConfig: NextConfig = {
  output: "standalone",
  cacheComponents: false, // every page loads its data in the browser
  poweredByHeader: false,
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiUrl}/api/:path*` }];
  },
  async headers() {
    return [
      // Every page except /embed refuses to load inside a frame.
      { source: "/((?!embed).*)", headers: [...common, { key: "X-Frame-Options", value: "DENY" }] },
      { source: "/embed", headers: [...common, { key: "Content-Security-Policy", value: `frame-ancestors 'self' ${widgetSites}` }] },
      { source: "/widget.js", headers: [{ key: "Cache-Control", value: "public, max-age=300" }] },
    ];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
