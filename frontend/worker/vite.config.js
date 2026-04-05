import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

export default defineConfig({
  base: process.env.VITE_PUBLIC_BASE || '/',
  plugins: [uni()],
  server: {
    port: Number(process.env.VITE_UNI_PORT || 3001),
    host: '0.0.0.0',
  },
})
