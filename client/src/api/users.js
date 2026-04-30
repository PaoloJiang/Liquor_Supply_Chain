import apiClient from './axios'

export const usersAPI = {
  getAll(params = {}) {
    return apiClient.get('/users', { params })
  },
  getById(id) {
    return apiClient.get(`/users/${id}`)
  },
  create(data) {
    return apiClient.post('/users', data)
  },
  update(id, data) {
    return apiClient.put(`/users/${id}`, data)
  },
  delete(id) {
    return apiClient.delete(`/users/${id}`)
  },
  resetPassword(id, data) {
    return apiClient.post(`/users/${id}/reset-password`, data)
  },
  toggleStatus(id) {
    return apiClient.post(`/users/${id}/toggle-status`)
  },
  getLoginHistory(id, params = {}) {
    return apiClient.get(`/users/${id}/login-history`, { params })
  },
  getRoles() {
    return apiClient.get('/users/roles')
  },
  getPermissions() {
    return apiClient.get('/users/permissions')
  }
}
