/**
 * 高级请求缓存管理
 * 支持多种缓存策略和自动清理
 *
 * @module requestCache
 */

class RequestCache {
  constructor() {
    this.cache = new Map()
    this.pending = new Map() // 正在进行的请求
    this.defaultTTL = 5 * 60 * 1000 // 5分钟
    this.maxCacheSize = 100 // 最大缓存条数
  }

  /**
   * 生成缓存键
   *
   * @param {Object} config - 请求配置
   * @returns {string} 缓存键
   */
  generateKey(config) {
    const { method, url, params = {}, data = {} } = config
    return `${method}:${url}:${JSON.stringify(params)}:${JSON.stringify(data)}`
  }

  /**
   * 获取缓存
   *
   * @param {string} key - 缓存键
   * @returns {*} 缓存的数据，如果不存在或已过期返回null
   */
  get(key) {
    const entry = this.cache.get(key)
    if (!entry) return null

    // 检查是否过期
    if (Date.now() - entry.timestamp > entry.ttl) {
      this.cache.delete(key)
      return null
    }

    return entry.data
  }

  /**
   * 设置缓存
   *
   * @param {string} key - 缓存键
   * @param {*} data - 缓存的数据
   * @param {number} ttl - 过期时间（毫秒）
   */
  set(key, data, ttl = this.defaultTTL) {
    // 如果缓存已满，删除最旧的条目
    if (this.cache.size >= this.maxCacheSize) {
      const oldestKey = this.cache.keys().next().value
      this.cache.delete(oldestKey)
    }

    this.cache.set(key, {
      data,
      timestamp: Date.now(),
      ttl
    })
  }

  /**
   * 删除缓存
   *
   * @param {string} key - 缓存键
   */
  delete(key) {
    this.cache.delete(key)
  }

  /**
   * 清空所有缓存
   */
  clear() {
    this.cache.clear()
  }

  /**
   * 删除匹配URL的缓存
   *
   * @param {string} url - URL字符串
   */
  deleteByUrl(url) {
    for (const key of this.cache.keys()) {
      if (key.includes(url)) {
        this.cache.delete(key)
      }
    }
  }

  /**
   * 获取统计信息
   *
   * @returns {Object} 缓存统计信息
   */
  getStats() {
    return {
      size: this.cache.size,
      maxSize: this.maxCacheSize,
      oldest: this.cache.size > 0
        ? Math.min(...Array.from(this.cache.values()).map(v => v.timestamp))
        : null,
      newest: this.cache.size > 0
        ? Math.max(...Array.from(this.cache.values()).map(v => v.timestamp))
        : null
    }
  }

  /**
   * 清理过期缓存
   */
  cleanExpired() {
    const now = Date.now()
    for (const [key, entry] of this.cache.entries()) {
      if (now - entry.timestamp > entry.ttl) {
        this.cache.delete(key)
      }
    }
  }

  /**
   * 防止重复请求 - 添加正在进行的请求
   *
   * @param {string} key - 请求键
   * @param {Promise} promise - 请求的Promise对象
   */
  addPending(key, promise) {
    this.pending.set(key, promise)
  }

  /**
   * 获取正在进行的请求
   *
   * @param {string} key - 请求键
   * @returns {Promise|null} 请求的Promise对象
   */
  getPending(key) {
    return this.pending.get(key)
  }

  /**
   * 移除正在进行的请求
   *
   * @param {string} key - 请求键
   */
  removePending(key) {
    this.pending.delete(key)
  }

  /**
   * 是否有正在进行的请求
   *
   * @param {string} key - 请求键
   * @returns {boolean} 是否存在
   */
  hasPending(key) {
    return this.pending.has(key)
  }

  /**
   * 获取缓存并支持批量操作
   *
   * @param {Array<string>} keys - 缓存键数组
   * @returns {Array} 缓存数据数组
   */
  getMultiple(keys) {
    return keys.map(key => this.get(key))
  }

  /**
   * 设置多个缓存
   *
   * @param {Object} entries - 键值对对象
   * @param {number} ttl - 过期时间
   */
  setMultiple(entries, ttl = this.defaultTTL) {
    for (const [key, data] of Object.entries(entries)) {
      this.set(key, data, ttl)
    }
  }
}

// 创建全局缓存实例
const requestCache = new RequestCache()

// 定期清理过期缓存（每分钟）
setInterval(() => {
  requestCache.cleanExpired()
}, 60 * 1000)

// 导出
export default requestCache

// 导出类以供测试
export { RequestCache }
