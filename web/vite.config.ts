import { fileURLToPath, URL } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// In Docker, Nginx sends /api to the API before a request reaches the web app.
// For `npm run dev` this proxy sends /api to the local API instead.
const apiUrl = process.env.API_URL ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  server: {
    // Port 3000 matches APP_URL in backend/src/printing_api/config.py (signed file links).
    port: 3000,
    strictPort: true,
    proxy: { "/api": apiUrl },
  },
  preview: { port: 3000 },
});
