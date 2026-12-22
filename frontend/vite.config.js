import { existsSync } from "node:fs";
import examples from "./src/examples.json";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// FastAPI serves the build on :5000. Vite is optional for live editing.
const proxy = {
  "/api": "http://127.0.0.1:5000",
  "/files": "http://127.0.0.1:5000",
};

export default defineConfig({
  define: { __LOCAL_PHOTOS__: JSON.stringify(examples.every(item => existsSync("public" + item.image))) },
  plugins: [react()],
  server: { host: "127.0.0.1", port: 5174, strictPort: true, proxy },
  preview: { host: "127.0.0.1", proxy },
});

