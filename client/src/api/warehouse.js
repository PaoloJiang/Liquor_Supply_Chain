import apiClient from './axios'

export const warehouseAPI = {
  getAll(params = {}) {
    return apiClient.get('/warehouses', { params })
  },
  getById(id) {
    return apiClient.get(`/warehouses/${id}`)
  },
  create(data) {
    return apiClient.post('/warehouses', data)
  },
  update(id, data) {
    return apiClient.put(`/warehouses/${id}`, data)
  },
  delete(id) {
    return apiClient.delete(`/warehouses/${id}`)
  },
  getCities() {
    return apiClient.get('/warehouses/cities')
  }
}
