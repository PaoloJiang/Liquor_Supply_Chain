import apiClient from './axios'

export const purchaseAPI = {
  getAll(params = {}) {
    return apiClient.get('/purchase', { params })
  },
  getById(id) {
    return apiClient.get(`/purchase/${id}`)
  },
  create(data) {
    return apiClient.post('/purchase', data)
  },
  update(id, data) {
    return apiClient.put(`/purchase/${id}`, data)
  },
  confirm(id) {
    return apiClient.post(`/purchase/${id}/confirm`)
  },
  cancel(id, reason) {
    return apiClient.post(`/purchase/${id}/cancel`, { reason })
  },
  receive(id, items, updateInventory = true) {
    return apiClient.post(`/purchase/${id}/receive`, { items, update_inventory: updateInventory })
  },
  delete(id) {
    return apiClient.delete(`/purchase/${id}`)
  },
  createFromSuggestion(suggestion, warehouseId, createdBy = '') {
    return apiClient.post('/purchase/from-suggestion', {
      suggestion,
      warehouse_id: warehouseId,
      created_by: createdBy
    })
  }
}