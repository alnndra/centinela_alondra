/// <reference types="vitest" />
import { fileURLToPath, URL } from "node:url";

import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const API = process.env.CENTINELA_API ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
  server: {
    port: 5173,
    proxy: { "/api": API },
    // el reporte de cobertura (npm run test:cobertura) no debe recargar la página
    watch: { ignored: ["**/coverage/**"] },
  },
  build: {
    // Monaco (~3,3 MB) va en su propio chunk y solo se descarga en las pantallas con editor
    chunkSizeWarningLimit: 3500,
    rollupOptions: {
      output: {
        manualChunks: {
          react: ["react", "react-dom", "react-router-dom"],
          graficos: ["recharts"],
        },
      },
    },
  },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    css: false,
    coverage: {
      provider: "v8",
      reporter: ["text-summary", "lcov"], // lcov lo lee SonarQube
      reportsDirectory: "coverage",
      include: ["src/**/*.{ts,tsx}"],
      // pruebas, tipos generados desde OpenAPI y datos de muestra generados por el compilador
      exclude: [
        "src/test/**",
        "src/api/types.ts",
        "src/features/estilos/muestras.ts",
        "src/vite-env.d.ts",
      ],
    },
  },
});
