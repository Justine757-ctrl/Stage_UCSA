import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  // Port autorisé par CORS_ALLOWED_ORIGINS côté Django
  server: { port: 5173, strictPort: true },
  test: { environment: "jsdom", globals: true },
});
