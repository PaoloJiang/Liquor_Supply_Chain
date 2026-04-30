import apiClient from './axios'

export const transferAPI = {
  getAll(params = {}) {
    return apiClient.get('/transfers', { params })
  },
  getById(id) {
    return apiClient.get(`/transfers/${id}`)
  },
  create(data) {
    return apiClient.post('/transfers', data)
  },
  ship(id, data = {}) {
    return apiClient.post(`/transfers/${id}/ship`, data)
  },
  receive(id, data = {}) {
    return apiClient.post(`/transfers/${id}/receive`, data)
  },
  cancel(id, data = {}) {
    return apiClient.post(`/transfers/${id}/cancel`, data)
  }
}
