import apiClient from './axios'

export const suppliersAPI = {
  getAll(params = {}) {
    return apiClient.get('/suppliers', { params })
  },
  getById(id) {
    return apiClient.get(`/suppliers/${id}`)
  },
  create(data) {
    return apiClient.post('/suppliers', data)
  },
  update(id, data) {
    return apiClient.put(`/suppliers/${id}`, data)
  },
  delete(id) {
    return apiClient.delete(`/suppliers/${id}`)
  }
}

export const customersAPI = {
  getAll(params = {}) {
    return apiClient.get('/customers', { params })
  },
  getById(id) {
    return apiClient.get(`/customers/${id}`)
  },
  getByPhone(phone) {
    return apiClient.get(`/customers/phone/${phone}`)
  },
  create(data) {
    return apiClient.post('/customers', data)
  },
  update(id, data) {
    return apiClient.put(`/customers/${id}`, data)
  },
  addPoints(id, points) {
    return apiClient.post(`/customers/${id}/points`, { points })
  }
}

export const activityLogsAPI = {
  getAll(params = {}) {
    return apiClient.get('/activity-logs', { params })
  },
  getByUser(userId, params = {}) {
    return apiClient.get(`/activity-logs/user/${userId}`, { params })
  }
}

export const dataAPI = {
  exportCsv(dataType, params = {}) {
    return apiClient.get(`/data/export/csv/${dataType}`, { params, responseType: 'blob' })
  },
  exportExcel(dataType) {
    return apiClient.get(`/data/export/excel/${dataType}`, { responseType: 'blob' })
  },
  importProducts(file) {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient.post('/data/import/products', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000
    })
  },
  importSales(file) {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient.post('/data/import/sales', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000
    })
  }
}
