import request from './axios'

export const mlAPI = {
  train(data = {}) {
    return request({
      url: '/ml/train',
      method: 'POST',
      data
    })
  },

  getForecast(params = {}) {
    return request({
      url: '/ml/forecast',
      method: 'GET',
      params
    })
  },

  getMetrics() {
    return request({
      url: '/ml/metrics',
      method: 'GET'
    })
  },

  getReplenishment(params = {}) {
    return request({
      url: '/ml/replenishment',
      method: 'GET',
      params
    })
  }
}
