import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// En Docker la API está en http://api:8787 (ADR-ST-008); fuera de Docker, en localhost.
const api = process.env.API_URL ?? 'http://localhost:8787'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: { '/api': api },
    // Si los cambios no se detectan a través del volumen: VITE_POLLING=1
    watch: process.env.VITE_POLLING ? { usePolling: true, interval: 300 } : undefined,
  },
})
