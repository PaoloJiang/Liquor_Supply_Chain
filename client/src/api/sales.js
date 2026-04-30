import apiClient from './axios'

export const salesAPI = {
  getAll(params = {}) {
    return apiClient.get('/sales', { params })
  },
  getById(id) {
    return apiClient.get(`/sales/${id}`)
  },
  create(data) {
    return apiClient.post('/sales', data)
  },
  getSummary(params = {}) {
    return apiClient.get('/sales/summary', { params })
  },
  getByPeriod(productCode) {
    return apiClient.get(`/sales/by-period/${productCode}`)
  },
  getTrend(params = {}) {
    return apiClient.get('/sales/trend', { params })
  }
}
