import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En desarrollo, /api va directo a la API. En el contenedor lo reenvia interfaz/main.py.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": { target: "http://127.0.0.1:8000", rewrite: (ruta) => ruta.replace(/^\/api/, "") },
    },
  },
});
