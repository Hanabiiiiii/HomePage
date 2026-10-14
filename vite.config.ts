import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],

  resolve: {
    alias: {
      '@': fileURLToPath(
        new URL('./src', import.meta.url),
      ),
    },
  },

  build: {
    cssMinify: 'esbuild',

    /*
     * 框架代码单独分包：
     * 发版时业务代码变了，vendor 的缓存依然可用。
     *
     * Vite 8（Rolldown）只接受函数形式的 manualChunks。
     */
    rollupOptions: {
      output: {
        manualChunks(id: string) {
          if (
            /[\\/]node_modules[\\/](vue|@vue|pinia)[\\/]/.test(
              id,
            )
          ) {
            return 'vendor-vue'
          }
        },
      },
    },
  },

  server: {
    host: '0.0.0.0',

    port: 3000,

    open: true,
  },
})
