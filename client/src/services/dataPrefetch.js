/**
 * 数据预取服务
 * 在路由切换前预先获取数据
 *
 * @module dataPrefetch
 */

class DataPrefetchService {
  constructor() {
    this.prefetchCache = new Map()
    this.prefetchTimeout = 30 * 1000 // 30秒有效期
  }

  /**
   * 预取数据
   *
   * @param {string} key - 缓存键
   * @param {Function} fetcher - 数据获取函数
   * @returns {Promise} 数据Promise
   */
  async prefetch(key, fetcher) {
    // 如果缓存中有且未过期，直接返回
    const cached = this.prefetchCache.get(key)
    if (cached && Date.now() - cached.timestamp < this.prefetchTimeout) {
      return cached.data
    }

    try {
      const data = await fetcher()
      this.prefetchCache.set(key, {
        data,
        timestamp: Date.now()
      })
      return data
    } catch (error) {
      console.error(`预取数据失败: ${key}`, error)
      return null
    }
  }

  /**
   * 批量预取
   *
   * @param {Array} items - 预取项数组
   * @returns {Promise<Array>} 预取结果数组
   */
  async prefetchAll(items) {
    const results = await Promise.allSettled(
      items.map(({ key, fetcher }) => this.prefetch(key, fetcher))
    )
    return results.map((result, index) => ({
      key: items[index].key,
      success: result.status === 'fulfilled',
      data: result.value
    }))
  }

  /**
   * 获取缓存的数据
   *
   * @param {string} key - 缓存键
   * @returns {*} 缓存的数据
   */
  get(key) {
    const cached = this.prefetchCache.get(key)
    if (cached && Date.now() - cached.timestamp < this.prefetchTimeout) {
      return cached.data
    }
    return null
  }

  /**
   * 获取所有缓存的键
   *
   * @returns {Array<string>} 缓存键数组
   */
  keys() {
    return Array.from(this.prefetchCache.keys())
  }

  /**
   * 检查是否有缓存
   *
   * @param {string} key - 缓存键
   * @returns {boolean} 是否存在有效缓存
   */
  has(key) {
    const cached = this.prefetchCache.get(key)
    return cached && Date.now() - cached.timestamp < this.prefetchTimeout
  }

  /**
   * 清除所有预取缓存
   */
  clear() {
    this.prefetchCache.clear()
  }

  /**
   * 清除单个缓存
   *
   * @param {string} key - 缓存键
   */
  clearItem(key) {
    this.prefetchCache.delete(key)
  }

  /**
   * 获取统计信息
   *
   * @returns {Object} 统计信息
   */
  getStats() {
    const now = Date.now()
    const validCount = Array.from(this.prefetchCache.values())
      .filter(v => now - v.timestamp < this.prefetchTimeout).length

    return {
      total: this.prefetchCache.size,
      valid: validCount,
      expired: this.prefetchCache.size - validCount,
      oldest: this.prefetchCache.size > 0
        ? Math.min(...Array.from(this.prefetchCache.values()).map(v => v.timestamp))
        : null
    }
  }
}

// 创建全局实例
const prefetchService = new DataPrefetchService()

// 导出
export default prefetchService

// 导出类以供测试
export { DataPrefetchService }

// 预定义的预取任务
// 注意：这些函数需要在实际使用时从API模块导入
export const prefetchTasks = {
  /**
   * 预取仓库列表
   * @param {Function} fetchWarehouseList - 仓库列表API
   */
  warehouses: (fetchWarehouseList) => {
    return prefetchService.prefetch('warehouses', fetchWarehouseList)
  },

  /**
   * 预取当前用户信息
   * @param {Function} fetchCurrentUser - 用户信息API
   */
  currentUser: (fetchCurrentUser) => {
    return prefetchService.prefetch('currentUser', fetchCurrentUser)
  },

  /**
   * 预取全局数据（仓库+用户）
   * @param {Object} apiFunctions - API函数对象
   */
  global: (apiFunctions) => {
    return prefetchService.prefetchAll([
      { key: 'warehouses', fetcher: apiFunctions.fetchWarehouseList },
      { key: 'currentUser', fetcher: apiFunctions.fetchCurrentUser }
    ])
  },

  /**
   * 预取产品列表
   * @param {Function} fetchProducts - 产品列表API
   */
  products: (fetchProducts) => {
    return prefetchService.prefetch('products', fetchProducts)
  },

  /**
   * 预取销售记录
   * @param {Function} fetchSales - 销售记录API
   */
  sales: (fetchSales) => {
    return prefetchService.prefetch('sales', fetchSales)
  },

  /**
   * 预取库存数据
   * @param {Function} fetchInventory - 库存API
   */
  inventory: (fetchInventory) => {
    return prefetchService.prefetch('inventory', fetchInventory)
  }
}

// 路由预取钩子
export const routerPrefetchHooks = {
  /**
   * 创建路由进入前的预取钩子
   * @param {Object} routeNames - 路由名称到预取任务的映射
   * @returns {Function} 路由进入前钩子
   */
  createBeforeEnterHook(routeNames) {
    return async (to, from, next) => {
      const routeName = to.name
      const prefetchConfig = routeNames[routeName]

      if (prefetchConfig) {
        const { tasks, apiFunctions } = prefetchConfig
        if (tasks && apiFunctions) {
          // 静默预取，不阻塞路由
          prefetchService.prefetchAll(
            tasks.map(taskName => ({
              key: taskName,
              fetcher: () => {
                const fetcher = apiFunctions[taskName]
                return fetcher ? fetcher() : Promise.resolve(null)
              }
            }))
          ).catch(err => {
            console.warn('路由预取失败:', err)
          })
        }
      }

      next()
    }
  }
}
