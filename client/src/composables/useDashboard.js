/**
 * Dashboard Composable
 * 提取 Dashboard 页面的逻辑到可复用 composable
 */
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import { salesAPI, productsAPI, inventoryAPI, warehouseAPI, mlAPI, purchaseAPI } from '@/api'
import { formatNumber } from '@/utils/format'
import { isLoggedIn } from '@/utils/auth'

export function useDashboard() {
  const { t } = useI18n()

  // State
  const summary = ref({ total_amount: 0, total_quantity: 0, order_count: 0 })
  const productCount = ref(0)
  const pendingOrders = ref(0)
  const lowStockCount = ref(0)
  const nearExpiryCount = ref(0)
  const historicalData = ref([])
  const predictedData = ref([])
  const lowStockProducts = ref([])
  const nearExpiryProducts = ref([])
  const chartPeriod = ref('month')
  const loading = ref(true)
  const replenishmentLoading = ref(false)

  const dateRange = ref([])
  const selectedWarehouse = ref('')
  const warehouseList = ref([])
  const warehouseLoading = ref(false)
  const replenishmentSuggestions = ref([])

  // Computed
  const dateShortcuts = computed(() => [
    {
      text: t('dashboard.lastWeek'),
      value: () => {
        const end = new Date()
        const start = new Date()
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
        return [start, end]
      }
    },
    {
      text: t('dashboard.lastMonth'),
      value: () => {
        const end = new Date()
        const start = new Date()
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
        return [start, end]
      }
    },
    {
      text: t('dashboard.lastThreeMonths'),
      value: () => {
        const end = new Date()
        const start = new Date()
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 90)
        return [start, end]
      }
    }
  ])

  const statCards = computed(() => [
    {
      title: t('dashboard.totalSales'),
      value: `¥${formatNumber(summary.value.total_amount || 0)}`,
      icon: 'Money',
      color: '#D4AF37',
      change: t('dashboard.comparedToLastMonth') + ' +12.5%',
      changeType: 'up'
    },
    {
      title: t('dashboard.totalQuantity'),
      value: `${formatNumber(summary.value.total_quantity || 0)} ${t('product.unit')}`,
      icon: 'Sell',
      color: '#8B0000',
      change: t('dashboard.comparedToLastMonth') + ' +8.3%',
      changeType: 'up'
    },
    {
      title: t('dashboard.productCategories'),
      value: formatNumber(productCount.value),
      icon: 'Goods',
      color: '#B8860B',
      change: t('dashboard.stockSufficient'),
      changeType: ''
    },
    {
      title: t('dashboard.lowStockProducts'),
      value: formatNumber(lowStockCount.value),
      icon: 'Warning',
      color: '#E6A23C',
      change: t('dashboard.needsAttention'),
      changeType: 'down'
    },
    {
      title: t('dashboard.nearExpiryProducts'),
      value: formatNumber(nearExpiryCount.value),
      icon: 'Clock',
      color: '#F56C6C',
      change: t('dashboard.expiringWithin30Days'),
      changeType: 'down'
    },
    {
      title: t('dashboard.pendingOrders'),
      value: formatNumber(pendingOrders.value),
      icon: 'Document',
      color: '#909399',
      change: t('dashboard.comparedToLastMonth') + ' -5',
      changeType: 'down'
    }
  ])

  // Methods
  const getFilterParams = () => {
    const params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    if (selectedWarehouse.value) {
      params.warehouse_code = selectedWarehouse.value
    }
    return params
  }

  const handleFilterChange = () => {
    loadDashboardData()
    loadSalesTrendData()
  }

  const handleReset = () => {
    dateRange.value = []
    selectedWarehouse.value = ''
    loadDashboardData()
    loadSalesTrendData()
  }

  const getPriorityType = (priority) => {
    const typeMap = { high: 'danger', medium: 'warning', low: 'info' }
    return typeMap[priority] || 'info'
  }

  const getPriorityLabel = (priority) => {
    const labelMap = {
      high: t('dashboard.high'),
      medium: t('dashboard.medium'),
      low: t('dashboard.low')
    }
    return labelMap[priority] || priority
  }

  const createPurchaseOrder = async (item) => {
    try {
      await ElMessageBox.confirm(
        t('dashboard.createPurchaseConfirm', {
          name: item.product_name,
          quantity: item.suggested_quantity
        }),
        t('purchase.addPurchase'),
        {
          confirmButtonText: t('common.confirm'),
          cancelButtonText: t('common.cancel'),
          type: 'info'
        }
      )

      const warehouseId = selectedWarehouse.value || item.warehouse_id
      if (!warehouseId) {
        ElMessage.error(t('dashboard.warehouseRequired') || '请先选择一个仓库')
        return
      }

      const res = await purchaseAPI.createFromSuggestion(
        {
          product_code: item.product_code,
          product_name: item.product_name,
          suggested_quantity: item.suggested_quantity,
          priority: item.priority
        },
        warehouseId,
        ''
      )

      if (res && res.success !== false) {
        ElMessage.success(t('purchase.addPurchase') + ' ' + t('common.success'))
        loadReplenishment()
      } else {
        ElMessage.error(res?.error || res?.message || t('dashboard.createPurchaseFailed'))
      }
    } catch (error) {
      if (error !== 'cancel') {
        ElMessage.error(t('dashboard.createPurchaseFailed'))
      }
    }
  }

  const loadReplenishment = async () => {
    replenishmentLoading.value = true
    try {
      const params = {}
      if (selectedWarehouse.value) {
        params.warehouse_code = selectedWarehouse.value
      }
      const data = await mlAPI.getReplenishment(params)
      replenishmentSuggestions.value = Array.isArray(data.suggestions)
        ? data.suggestions
        : Array.isArray(data.items)
          ? data.items
          : []
    } catch (error) {
      ElMessage.error(t('dashboard.loadReplenishmentFailed'))
    } finally {
      replenishmentLoading.value = false
    }
  }

  const loadWarehouseList = async () => {
    warehouseLoading.value = true
    try {
      const data = await warehouseAPI.getAll({ limit: 100 })
      warehouseList.value = Array.isArray(data.warehouses)
        ? data.warehouses
        : Array.isArray(data.items)
          ? data.items
          : Array.isArray(data)
            ? data
            : []
    } catch (error) {
      ElMessage.error(t('dashboard.loadWarehouseFailed'))
    } finally {
      warehouseLoading.value = false
    }
  }

  const loadDashboardData = async () => {
    if (!isLoggedIn()) return

    loading.value = true
    try {
      const filterParams = getFilterParams()

      const [summaryData, productsData, salesData, lowStockData, nearExpiryData] = await Promise.all([
        salesAPI.getSummary(filterParams),
        productsAPI.getAll({ limit: 100 }),
        salesAPI.getAll({ limit: 1000 }),
        inventoryAPI.getLowStock({ ...filterParams, limit: 100 }),
        inventoryAPI.getNearExpiry({ ...filterParams, days: 30, limit: 100 })
      ])

      if (summaryData && summaryData._id !== undefined) {
        delete summaryData._id
      }
      summary.value = summaryData || {}

      productCount.value = summaryData.total_products || summaryData.total || 0

      const productsWithStock = (productsData.products || productsData.items || productsData || []).slice(0, 10)
      const productCodes = productsWithStock.map(p => p.product_code)

      if (productCodes.length > 0) {
        const stockData = await inventoryAPI.getStocksBatch(productCodes)
        const stockMap = stockData.stocks || stockData.items || {}

        lowStockProducts.value = productsWithStock
          .map(p => ({
            product_code: p.product_code,
            product_name: p.name || p.product_name,
            stock: stockMap[p.product_code] || 0,
            status: (stockMap[p.product_code] || 0) < 20 ? 'danger' : 'warning'
          }))
          .filter(r => r.stock < 50)
          .sort((a, b) => a.stock - b.stock)
          .slice(0, 5)
      } else {
        lowStockProducts.value = []
      }

      pendingOrders.value = salesData.total || salesData.count || 0
      lowStockCount.value = lowStockData.total ||
        lowStockData.count ||
        (Array.isArray(lowStockData.items) ? lowStockData.items.length : 0) ||
        0

      const nearExpiryItems = nearExpiryData.items || nearExpiryData.products || []
      nearExpiryProducts.value = nearExpiryItems.slice(0, 10).map(item => ({
        ...item,
        days_remaining: item.days_remaining || item.expiry_days || 0
      }))
      nearExpiryCount.value = nearExpiryData.total || nearExpiryData.count || nearExpiryItems.length || 0
    } catch (error) {
      ElMessage.error(t('dashboard.loadFailed'))
    } finally {
      loading.value = false
    }
  }

  const loadSalesTrendData = async () => {
    try {
      const params = {
        period: chartPeriod.value,
        ...getFilterParams()
      }

      const trendData = await salesAPI.getTrend(params)

      const dates = Array.isArray(trendData.dates)
        ? trendData.dates
        : Array.isArray(trendData.periods)
          ? trendData.periods
          : []
      const sales = Array.isArray(trendData.sales)
        ? trendData.sales
        : Array.isArray(trendData.quantities)
          ? trendData.quantities
          : []
      const amounts = Array.isArray(trendData.amounts) ? trendData.amounts : []

      historicalData.value = dates.map((period, index) => ({
        period: period,
        date: period,
        amount: amounts[index] || sales[index] || 0,
        quantity: sales[index] || amounts[index] || 0
      }))

      const forecastDates = trendData.forecast_dates || []
      const forecastSales = trendData.forecast_sales || []
      const forecastAmounts = trendData.forecast_amounts || []

      if (forecastDates.length > 0) {
        predictedData.value = forecastDates.map((period, index) => ({
          period: period,
          date: period,
          amount: forecastAmounts[index] || forecastSales[index] || 0,
          quantity: forecastSales[index] || forecastAmounts[index] || 0
        }))
      } else {
        predictedData.value = []
      }
    } catch (error) {
      historicalData.value = []
      predictedData.value = []
      ElMessage.warning({
        message: t('dashboard.loadSalesTrendFailed'),
        duration: 3000
      })
    }
  }

  // Initialize data on mount
  const init = async () => {
    await Promise.all([
      loadWarehouseList(),
      loadDashboardData(),
      loadReplenishment(),
      loadSalesTrendData()
    ])
  }

  return {
    // State
    summary,
    productCount,
    pendingOrders,
    lowStockCount,
    nearExpiryCount,
    historicalData,
    predictedData,
    lowStockProducts,
    nearExpiryProducts,
    chartPeriod,
    loading,
    replenishmentLoading,
    dateRange,
    selectedWarehouse,
    warehouseList,
    warehouseLoading,
    replenishmentSuggestions,
    // Computed
    dateShortcuts,
    statCards,
    // Methods
    getFilterParams,
    handleFilterChange,
    handleReset,
    getPriorityType,
    getPriorityLabel,
    createPurchaseOrder,
    loadReplenishment,
    loadWarehouseList,
    loadDashboardData,
    loadSalesTrendData,
    init
  }
}
