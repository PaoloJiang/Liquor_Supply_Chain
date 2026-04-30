/**
 * 统一的API客户端
 * 整合了请求缓存，去重、重试、错误处理等功能
 *
 * @module axios
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken, removeToken } from '@/utils/auth'
import requestCache from '@/plugins/requestCache'

// 创建axios实例
const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 最大重试次数
const MAX_RETRIES = 2

// 统一响应解包函数 - 处理多种后端响应格式
function unwrapResponse(response) {
  // 优先返回 data.data（分页响应的 items）
  if (response.data?.data?.items !== undefined) {
    return response.data.data.items
  }
  // 返回 data（普通响应的 data）
  if (response.data?.data !== undefined) {
    return response.data.data
  }
  // 直接返回响应数据
  if (response.data !== undefined) {
    return response.data
  }
  // 兜底返回整个响应
  return response
}

// 缓存默认TTL (毫秒)
const CACHE_TTL = 5 * 60 * 1000 // 5分钟

// 请求拦截器
service.interceptors.request.use(
  config => {
    // 添加Token
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }

    // 添加时间戳防止缓存（必须在缓存检查之前，以便生成正确的缓存key）
    if (config.method === 'get') {
      config.params = {
        ...config.params,
        _t: Date.now()
      }
    }

    // GET请求缓存 - 使用增强的缓存机制
    if (config.method === 'get' && config.enableCache !== false) {
      const cacheKey = requestCache.generateKey(config)
      const cached = requestCache.get(cacheKey)

      if (cached) {
        // 返回缓存数据
        return Promise.resolve({
          ...cached,
          cached: true
        })
      }

      // 检查是否有正在进行的相同请求
      if (requestCache.hasPending(cacheKey)) {
        console.log('等待相同请求完成:', config.url)
        return requestCache.getPending(cacheKey)
      }
    }

    // 添加请求ID
    config.requestId = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`

    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  response => {
    const config = response.config
    const cacheKey = requestCache.generateKey(config)

    // 移除pending标记
    requestCache.removePending(cacheKey)

    const res = response.data

    // 处理业务错误
    if (res.error || res.success === false) {
      if (res.error === 'Token has expired' || res.message === 'Token has expired') {
        ElMessage.error('登录已过期，请重新登录')
        removeToken()
        window.location.href = '/login'
      }
      return Promise.reject(new Error(res.error || res.message || 'Request failed'))
    }

    // 统一解包：将 res.data 解包为直接返回的数据
    // 这样调用方可以直接使用 response.data 而不是 response.data.data
    let unwrappedData = res
    if (res.data !== undefined) {
      // 优先返回 data.data（分页响应的 items）
      if (res.data.items !== undefined) {
        unwrappedData = res.data.items
      }
      // 返回 data（普通响应的 data）
      else if (res.data.data !== undefined) {
        unwrappedData = res.data.data
      }
      // 直接返回 data
      else {
        unwrappedData = res.data
      }
    }

    // 缓存GET响应
    if (config.method === 'get' && config.enableCache !== false && response.status === 200) {
      requestCache.set(cacheKey, unwrappedData)
    }

    return unwrappedData
  },
  error => {
    const config = error.config

    // 处理取消的请求 - 不再输出错误日志
    if (axios.isCancel(error)) {
      return Promise.reject(error)
    }

    // 如果有config，处理重试逻辑
    if (config) {
      const cacheKey = requestCache.generateKey(config)

      // 移除pending标记
      requestCache.removePending(cacheKey)

      // 重试逻辑
      if (!config.__retryCount) {
        config.__retryCount = 0
      }

      if (config.__retryCount < MAX_RETRIES) {
        config.__retryCount += 1

        // 仅对网络错误和5xx错误重试
        if (!error.response || error.response.status >= 500) {
          console.log(`Retrying request (${config.__retryCount}/${MAX_RETRIES}):`, config.url)

          // 指数退避
          const delay = Math.pow(2, config.__retryCount) * 1000
          return new Promise(resolve => {
            setTimeout(() => {
              resolve(service(config))
            }, delay)
          })
        }
      }
    }

    // 错误处理
    const status = error.response?.status
    const message = error.response?.data?.error ||
                   error.response?.data?.message ||
                   error.message ||
                   '请求失败'

    if (status === 401) {
      removeToken()
      window.location.href = '/login'
    } else if (status === 404) {
      ElMessage.error('请求的资源不存在')
    } else if (status === 429) {
      ElMessage.error('请求过于频繁，请稍后再试')
    } else if (status === 500) {
      ElMessage.error('服务器内部错误')
    } else if (!status) {
      ElMessage.error('网络连接失败，请检查网络')
    } else {
      ElMessage.error(message)
    }

    return Promise.reject(error)
  }
)

// 清除缓存
function clearRequestCache() {
  requestCache.clear()
}

// 清除指定URL的缓存
function clearCacheByUrl(url) {
  requestCache.deleteByUrl(url)
}

// 获取缓存统计
function getCacheStats() {
  return requestCache.getStats()
}

// 批量请求
async function batchRequest(requests) {
  const results = await Promise.allSettled(requests)

  return results.map((result, index) => {
    if (result.status === 'fulfilled') {
      return { success: true, data: result.value, index }
    } else {
      return { success: false, error: result.reason.message, index }
    }
  })
}

// 并行请求但有失败容错
async function parallelRequests(requests, options = {}) {
  const {
    continueOnError = true,
    timeout = 30000
  } = options

  const results = await Promise.allSettled(
    requests.map(req => {
      if (typeof req === 'function') {
        return req()
      }
      return service(req)
    })
  )

  const successful = []
  const failed = []

  results.forEach((result, index) => {
    if (result.status === 'fulfilled') {
      successful.push(result.value)
    } else {
      if (continueOnError) {
        console.error(`Request ${index} failed:`, result.reason)
        failed.push({ index, error: result.reason.message })
      } else {
        throw result.reason
      }
    }
  })

  return { successful, failed }
}

// 智能请求（失败后自动降级）
async function smartRequest(primaryRequest, fallbackRequest) {
  try {
    return await primaryRequest()
  } catch (error) {
    console.warn('Primary request failed, trying fallback:', error)

    if (fallbackRequest) {
      try {
        return await fallbackRequest()
      } catch (fallbackError) {
        console.error('Fallback also failed:', fallbackError)
        throw fallbackError
      }
    }

    throw error
  }
}

// 带缓存的请求封装
function cachedGet(url, params = {}, options = {}) {
  return service.get(url, {
    params,
    enableCache: options.enableCache !== false,
    cacheTime: options.cacheTime || CACHE_TTL,
    ...options
  })
}

// 带重试的请求封装
function retryRequest(method, url, config = {}) {
  return service({
    method,
    url,
    ...config,
    retry: true
  })
}

// 带速率限制的请求
async function rateLimitedRequest(method, url, config = {}, limitKey = 'api') {
  return service({
    method,
    url,
    ...config
  })
}

export default service

// 导出所有API方法
export {
  service as apiClient,
  unwrapResponse,
  clearRequestCache,
  clearCacheByUrl,
  getCacheStats,
  batchRequest,
  parallelRequests,
  smartRequest,
  cachedGet,
  retryRequest,
  rateLimitedRequest
}
