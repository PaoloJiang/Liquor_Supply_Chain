import apiClient from './axios'

export const configAPI = {
  getAll() {
    return apiClient.get('/config')
  },
  update(data) {
    return apiClient.put('/config', data)
  }
}