import apiClient from './axios'

export const forecastsAPI = {
  getAll(params = {}) {
    return apiClient.get('/forecasts', { params })
  },
  getById(id) {
    return apiClient.get(`/forecasts/${id}`)
  },
  generate(data) {
    return apiClient.post('/forecasts/generate', data)
  },
  batchGenerate(data) {
    return apiClient.post('/forecasts/batch-generate', data)
  },
  updateStatus(id, status) {
    return apiClient.put(`/forecasts/${id}/status`, { status })
  },
  getLatest(productCode) {
    return apiClient.get(`/forecasts/latest/${productCode}`)
  },
  predict(productCode, modelType) {
    return apiClient.get(`/forecasts/predict/${productCode}`, { params: { model_type: modelType } })
  },
  getSafetyStock(productCode) {
    return apiClient.get(`/forecasts/safety-stock/${productCode}`)
  }
}
