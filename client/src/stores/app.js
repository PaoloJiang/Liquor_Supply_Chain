import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    sidebarCollapsed: false,
    pageLoading: false,
    // 全局配置
    config: {
      // 低库存警告阈值
      lowStockThreshold: 50,
      // 临期预警天数
      nearExpiryDays: 30,
      // 危险库存阈值
      dangerStockThreshold: 20
    },
    // 应用元数据
    appInfo: {
      name: 'Liquor Supply Chain',
      version: '2.2.0',
      buildDate: new Date().toISOString()
    }
  }),

  getters: {
    isMobile: () => window.innerWidth < 768,

    isTablet: () => window.innerWidth >= 768 && window.innerWidth < 1024,

    isDesktop: () => window.innerWidth >= 1024,

    effectiveLowStockThreshold: (state) => state.config.lowStockThreshold,

    effectiveDangerThreshold: (state) => state.config.dangerStockThreshold,

    effectiveNearExpiryDays: (state) => state.config.nearExpiryDays
  },

  actions: {
    toggleSidebar() {
      this.sidebarCollapsed = !this.sidebarCollapsed
    },

    setSidebarCollapsed(collapsed) {
      this.sidebarCollapsed = collapsed
    },

    setPageLoading(loading) {
      this.pageLoading = loading
    },

    updateConfig(config) {
      this.config = { ...this.config, ...config }
    },

    setLowStockThreshold(threshold) {
      this.config.lowStockThreshold = threshold
    },

    setDangerStockThreshold(threshold) {
      this.config.dangerStockThreshold = threshold
    },

    setNearExpiryDays(days) {
      this.config.nearExpiryDays = days
    }
  },

  persist: import.meta.env.VITE_USE_PERSIST !== 'false'
})
