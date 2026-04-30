import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import terser from '@rollup/plugin-terser'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          // Vue 核心
          'vue-vendor': ['vue', 'vue-router', 'pinia'],
          // Element Plus
          'element-plus': ['element-plus'],
          // ECharts - 大库单独打包
          'echarts': ['echarts'],
          // axios
          'axios': ['axios'],
          // i18n
          'vue-i18n': ['vue-i18n']
        }
      },
      plugins: [terser({
        compress: {
          drop_console: true,
          drop_debugger: true
        }
      })]
    },
    // 警告阈值
    chunkSizeWarningLimit: 600
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  },
  preview: {
    port: 4173,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
