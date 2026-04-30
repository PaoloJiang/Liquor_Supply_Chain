<template>
  <div class="replenishment">
    <div class="page-header">
      <h2 class="page-title">{{ $t('replenishment.title') }}</h2>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item :label="$t('replenishment.warehouse')">
          <el-select v-model="filters.warehouse_id" :placeholder="$t('replenishment.allWarehouses')" clearable @change="loadData">
            <el-option v-for="wh in warehouses" :key="wh.warehouse_code" :label="wh.name" :value="wh.warehouse_code" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('replenishment.leadTimeDays')">
          <el-input-number v-model="filters.lead_time_days" :min="1" :max="30" :step="1" @change="loadData" />
        </el-form-item>
        <el-form-item :label="$t('replenishment.safetyStockDays')">
          <el-input-number v-model="filters.safety_stock_days" :min="1" :max="14" :step="1" @change="loadData" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData" :loading="loading">
            <el-icon><Refresh /></el-icon> {{ $t('replenishment.refreshSuggestions') }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="summary-card" v-if="suggestions.length > 0 || loading">
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="summary-item">
            <span class="label">{{ $t('replenishment.pendingProducts') }}</span>
            <span class="value">{{ suggestions.length }}</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="summary-item">
            <span class="label">{{ $t('replenishment.urgentReplenishment') }}</span>
            <span class="value urgent">{{ urgentCount }}</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="summary-item">
            <span class="label">{{ $t('replenishment.estimatedTotalQty') }}</span>
            <span class="value">{{ totalOrderQty }}</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="summary-item">
            <span class="label">{{ $t('replenishment.involvedWarehouses') }}</span>
            <span class="value">{{ warehouseCount }}</span>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <el-card class="table-card">
      <template #header v-if="suggestions.length > 0">
        <div class="card-header">
          <span>{{ $t('replenishment.replenishmentList') }}</span>
          <span class="info-text" v-if="processedItems > 0">
            {{ $t('replenishment.processedItems', { count: processedItems }) }} | {{ $t('replenishment.generatedAt', { time: formatTime(generatedAt) }) }}
          </span>
        </div>
      </template>

      <el-table :data="suggestions" v-loading="loading" stripe>
        <el-table-column prop="product_code" :label="$t('replenishment.productCode')" width="120" />
        <el-table-column prop="product_name" :label="$t('replenishment.productName')" min-width="150" />
        <el-table-column prop="category" :label="$t('replenishment.category')" width="100" />
        <el-table-column :label="$t('replenishment.warehouse')" width="120">
          <template #default="{ row }">
            {{ getWarehouseName(row.warehouse_id) }}
          </template>
        </el-table-column>
        <el-table-column :label="$t('replenishment.stockStatus')" width="200">
          <template #default="{ row }">
            <div class="stock-status">
              <span class="stock-item">
                <span class="label">{{ $t('replenishment.current') }}:</span>
                <span class="value">{{ row.current_stock }}</span>
              </span>
              <span class="stock-item">
                <span class="label">{{ $t('replenishment.inTransit') }}:</span>
                <span class="value">{{ row.in_transit_stock }}</span>
              </span>
              <span class="stock-item">
                <span class="label">{{ $t('replenishment.available') }}:</span>
                <span class="value" :class="{ low: row.available_stock < row.safety_stock }">{{ row.available_stock }}</span>
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column :label="$t('replenishment.ropSafetyStock')" width="150">
          <template #default="{ row }">
            <div class="rop-info">
              <span>ROP: {{ row.reorder_point?.toFixed(0) }}</span>
              <span>{{ $t('replenishment.urgencyNormal') }}: {{ row.safety_stock?.toFixed(0) }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column :label="$t('replenishment.dailyUsage')" width="100">
          <template #default="{ row }">
            {{ row.avg_daily_usage?.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="recommended_order_qty" :label="$t('replenishment.suggestedOrderQty')" width="120">
          <template #default="{ row }">
            <span class="order-qty">{{ row.recommended_order_qty }}</span>
          </template>
        </el-table-column>
        <el-table-column :label="$t('replenishment.urgency')" width="100">
          <template #default="{ row }">
            <el-tag :type="getUrgencyType(row.urgency)" size="small">
              {{ getUrgencyLabel(row.urgency) }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="suggestions.length === 0 && !loading" :description="$t('replenishment.noReplenishmentSuggestions')">
        <template #image>
          <el-icon :size="60" class="empty-icon"><Box /></el-icon>
        </template>
        <template #default>
          <p class="empty-title">{{ $t('replenishment.stockSufficient') }}</p>
          <p class="empty-desc">{{ $t('replenishment.stockSufficientDesc') }}</p>
          <div class="empty-actions">
            <el-button type="primary" @click="loadData" :loading="loading">{{ $t('replenishment.refreshData') }}</el-button>
            <el-button @click="resetFilters">{{ $t('replenishment.resetFilters') }}</el-button>
          </div>
        </template>
      </el-empty>

      <div v-if="errors.length > 0 && suggestions.length === 0" class="error-panel">
        <el-alert type="warning" :closable="false" show-icon>
          <template #title>
            <strong>{{ $t('replenishment.partialDataFailed') }}</strong>
          </template>
          <template #default>
            <ul class="error-list">
              <li v-for="(err, idx) in errors.slice(0, 5)" :key="idx">{{ err }}</li>
            </ul>
          </template>
        </el-alert>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { Refresh, Box } from '@element-plus/icons-vue'
import { mlAPI, warehouseAPI } from '@/api'
import { ElMessage } from 'element-plus'

const { t } = useI18n()

const loading = ref(false)
const suggestions = ref([])
const warehouses = ref([])
const errors = ref([])
const processedItems = ref(0)
const generatedAt = ref('')

const filters = reactive({
  warehouse_id: '',
  lead_time_days: 7,
  safety_stock_days: 3
})

const urgentCount = computed(() => suggestions.value.filter(s => s.urgency === 'high' || s.urgency === 'critical').length)
const totalOrderQty = computed(() => suggestions.value.reduce((sum, s) => sum + (s.recommended_order_qty || 0), 0))
const warehouseCount = computed(() => new Set(suggestions.value.map(s => s.warehouse_id)).size)

const getWarehouseName = (warehouseId) => {
  const wh = warehouses.value.find(w => w.warehouse_code === warehouseId)
  return wh ? wh.name : warehouseId
}

const getUrgencyType = (urgency) => {
  const types = { critical: 'danger', high: 'danger', normal: 'warning', low: 'info' }
  return types[urgency] || 'info'
}

const getUrgencyLabel = (urgency) => {
  const labels = { critical: t('replenishment.urgencyCritical'), high: t('replenishment.urgencyHigh'), normal: t('replenishment.urgencyNormal'), low: t('replenishment.urgencyLow') }
  return labels[urgency] || t('replenishment.urgencyUnknown')
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  try {
    const date = new Date(timeStr)
    return date.toLocaleString('zh-CN')
  } catch {
    return timeStr
  }
}

const resetFilters = () => {
  filters.warehouse_id = ''
  filters.lead_time_days = 7
  filters.safety_stock_days = 3
  loadData()
}

const loadWarehouses = async () => {
  try {
    const res = await warehouseAPI.getAll({ limit: 100 })
    console.log('Warehouses API response:', res)
    const data = res.data || res
    warehouses.value = data.warehouses || data.items || []
    console.log('Warehouses loaded:', warehouses.value.length)
  } catch (error) {
    console.error('Failed to load warehouses:', error)
    ElMessage.error(t('replenishment.loadWarehouseFailed'))
    warehouses.value = []
  }
}

const loadData = async () => {
  loading.value = true
  suggestions.value = []
  errors.value = []
  processedItems.value = 0
  generatedAt.value = ''

  try {
    const params = {
      lead_time_days: filters.lead_time_days,
      safety_stock_days: filters.safety_stock_days
    }
    if (filters.warehouse_id) {
      params.warehouse_id = filters.warehouse_id
    }

    console.log('Loading replenishment data with params:', params)
    const res = await mlAPI.getReplenishment(params)
    console.log('Replenishment API response:', res)

    if (res.error) {
      console.warn('Replenishment error:', res.error)
      ElMessage.warning(res.error)
    } else {
      const data = res.data || res
      suggestions.value = data.suggestions || []
      errors.value = data.errors || []
      processedItems.value = data.processed_items || 0
      generatedAt.value = data.generated_at || ''

      if (suggestions.value.length === 0) {
        ElMessage.info(t('replenishment.noReplenishmentNeeded'))
      }
    }
  } catch (error) {
    console.error('Failed to load suggestions:', error)
    ElMessage.error(t('replenishment.loadReplenishmentFailed') + ': ' + (error.message || 'Unknown Error'))
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadWarehouses()
  loadData()
})
</script>

<style scoped lang="scss">
.replenishment {
  .page-header {
    margin-bottom: var(--spacing-lg);
  }

  .filter-card {
    margin-bottom: var(--spacing-lg);
  }

  .summary-card {
    margin-bottom: var(--spacing-lg);

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .info-text {
        font-size: 12px;
        color: var(--text-secondary);
      }
    }

    .summary-item {
      text-align: center;
      padding: var(--spacing-base);

      .label {
        display: block;
        color: var(--text-secondary);
        font-size: var(--font-size-sm);
        margin-bottom: var(--spacing-xs);
      }

      .value {
        font-size: 28px;
        font-weight: 600;
        color: var(--text-primary);
        font-family: 'DIN Alternate', monospace;

        &.urgent {
          color: var(--danger-color);
        }
      }
    }
  }

  .table-card {
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .info-text {
        font-size: 12px;
        color: var(--text-secondary);
      }
    }

    .stock-status {
      display: flex;
      gap: var(--spacing-sm);
      font-size: var(--font-size-xs);

      .stock-item {
        .label {
          color: var(--text-secondary);
        }

        .value {
          font-weight: 600;
          font-family: 'DIN Alternate', monospace;

          &.low {
            color: var(--danger-color);
          }
        }
      }
    }

    .rop-info {
      display: flex;
      flex-direction: column;
      gap: 2px;
      font-size: var(--font-size-xs);
      color: var(--text-secondary);
    }

    .order-qty {
      font-weight: 600;
      color: var(--primary-color);
      font-family: 'DIN Alternate', monospace;
    }

    .empty-icon {
      color: var(--text-secondary);
    }

    .empty-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 8px 0;
    }

    .empty-desc {
      font-size: 14px;
      color: var(--text-secondary);
      margin: 0 0 16px 0;
    }

    .empty-actions {
      display: flex;
      gap: 12px;
      justify-content: center;
    }

    .error-panel {
      margin-top: 16px;

      .error-list {
        margin: 8px 0 0 0;
        padding-left: 20px;

        li {
          font-size: 13px;
          line-height: 1.6;
        }
      }
    }
  }
}
</style>
