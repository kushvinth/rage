import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@rage/guard-sdk': path.resolve(__dirname, '../packages/rage-sdk/src/index.js'),
    },
  },
  server: {
    port: 3000,
    host: '0.0.0.0',
    cors: true,
    allowedHosts: ['rage.kushvinth.com'],
    // No proxy - frontend will make direct calls with fetch API
  },
  preview: {
    port: 3000,
    host: '0.0.0.0',
  },
  optimizeDeps: {
    include: ['react', 'react-dom', 'lucide-react']
  },
  // Define environment variable for API endpoint
})
