import { defineConfig } from "vitest/config";
import vue from "@vitejs/plugin-vue";
import legacy from "@vitejs/plugin-legacy";

export default defineConfig({
  plugins: [
    vue(),
    legacy({
      // 覆盖微信 X5 / 老安卓 WebView：让可选链、async 等语法降级到 ES5
      targets: ["defaults", "chrome >= 64", "safari >= 12", "and_chr >= 64"],
    }),
  ],
  build: {
    target: "es2015",
  },
  server: {
    port: 5173,
    proxy: {
      "/api": { target: "http://127.0.0.1:8000", changeOrigin: true },
    },
  },
  test: {
    environment: "happy-dom",
    globals: true,
  },
});
