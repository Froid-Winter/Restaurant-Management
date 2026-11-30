import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig(({ mode }) => {
  // Read .env / .env.local (no VITE_ prefix required for this config file)
  const env = loadEnv(mode, process.cwd(), '')

  const devPort = Number(env.VITE_PORT || 5173)
  const previewPort = Number(env.VITE_PREVIEW_PORT || 4173)
  // Use 127.0.0.1 instead of localhost: Node may resolve localhost to ::1
  // while Django's runserver listens on 127.0.0.1 only (ECONNREFUSED ::1:8000).
  const apiTarget = env.VITE_API_PROXY_TARGET || 'http://127.0.0.1:8000'

  return {
    plugins: [react(), tailwindcss()],
    server: {
      // Listen on all interfaces so localhost, 127.0.0.1, [::1] and LAN all work.
      host: true,
      port: devPort,
      // If the port is taken, Vite picks the next free one instead of failing.
      strictPort: false,
      proxy: {
        '/api': {
          target: apiTarget,
          changeOrigin: true,
        },
      },
    },
    preview: {
      host: true,
      port: previewPort,
      strictPort: false,
    },
  }
})
