import apiClient from './axios'

export const inventoryAPI = {
  getLogs(params = {}) {
    return apiClient.get('/inventory/logs', { params })
  },
  getLowStock(params = {}) {
    return apiClient.get('/inventory/low-stock', { params })
  },
  getNearExpiry(params = {}) {
    return apiClient.get('/inventory/near-expiry', { params })
  },
  getStock(productCode, warehouseId = 'WH-001') {
    return apiClient.get(`/inventory/stock/${productCode}`, { params: { warehouse_id: warehouseId } })
  },
  getStocksBatch(productCodes, warehouseId = 'WH-001') {
    return apiClient.post('/inventory/stocks/batch', { product_codes: productCodes, warehouse_id: warehouseId })
  },
  createIn(data) {
    return apiClient.post('/inventory/in', data)
  },
  createOut(data) {
    return apiClient.post('/inventory/out', data)
  },
  createTransfer(data) {
    return apiClient.post('/inventory/transfer', data)
  },
  createBatch(data) {
    return apiClient.post('/inventory/batch', data)
  }
}
