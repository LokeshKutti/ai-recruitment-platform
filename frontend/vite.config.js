import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // The browser calls /api/... and Vite forwards it to the FastAPI server.
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
