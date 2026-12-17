import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode, command }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const apiUrl = env.VITE_API_URL?.trim()
  if (command === 'build' && mode === 'production') {
    if (!apiUrl) throw new Error('Falta VITE_API_URL. Configura el origen HTTPS de FastAPI en Vercel.')
    let parsed: URL
    try { parsed = new URL(apiUrl) } catch { throw new Error('VITE_API_URL no es una URL válida.') }
    if (parsed.protocol !== 'https:' || parsed.pathname !== '/' || parsed.search || parsed.hash) {
      throw new Error('VITE_API_URL debe ser únicamente el origen HTTPS del backend.')
    }
  }
  return {
    plugins: [react()],
    server: { proxy: { '/api': { target: env.VITE_PROXY_TARGET || 'http://localhost:8000', changeOrigin: true } } },
  }
})
