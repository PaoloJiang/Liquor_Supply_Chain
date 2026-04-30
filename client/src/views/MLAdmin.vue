<template>
  <div class="ml-admin">
    <div class="page-header">
      <h2 class="page-title">{{ t('mlAdmin.title') }}</h2>
    </div>

    <div v-if="!isModelTrained" class="not-trained-panel">
      <el-card class="not-trained-card">
        <div class="not-trained-content">
          <div class="warning-icon">
            <el-icon :size="48"><WarningFilled /></el-icon>
          </div>
          <h3 class="not-trained-title">{{ t('mlAdmin.modelNotTrained') }}</h3>
          <p class="not-trained-desc">{{ t('mlAdmin.modelNotTrainedDesc') }}</p>
          <div class="train-section">
            <el-form :inline="true" :model="trainForm" class="train-form">
              <el-form-item :label="t('warehouse.name')">
                <el-select v-model="trainForm.warehouse_id" :placeholder="t('mlAdmin.allWarehouses')">
                  <el-option :label="t('mlAdmin.allWarehouses')" value="" />
                  <el-option v-for="wh in warehouses" :key="wh.warehouse_code" :label="wh.name" :value="wh.warehouse_code" />
                </el-select>
              </el-form-item>
              <el-form-item :label="t('product.name')">
                <el-select v-model="trainForm.product_code" :placeholder="t('mlAdmin.allProducts')" filterable>
                  <el-option :label="t('mlAdmin.allProducts')" value="" />
                  <el-option v-for="p in products" :key="p.product_code" :label="p.product_code" :value="p.product_code" />
                </el-select>
              </el-form-item>
            </el-form>
            <el-button type="danger" size="large" @click="handleTrain" :loading="training" class="train-btn">
              <el-icon v-if="!training"><Refresh /></el-icon>
              {{ training ? t('mlAdmin.training') : t('mlAdmin.trainModel') }}
            </el-button>
          </div>
          <div class="train-tips">
            <p><el-icon><InfoFilled /></el-icon> {{ t('mlAdmin.trainTips') }}</p>
          </div>
        </div>
      </el-card>
    </div>

    <el-row :gutter="20" class="metrics-row" v-else>
      <el-col :span="12">
        <el-card class="metric-card">
          <template #header>
            <span>{{ t('mlAdmin.linearRegressionMetrics') }}</span>
          </template>
          <div class="metrics-content" v-if="metrics?.linear">
            <div class="metric-item">
              <span class="label">MAE:</span>
              <span class="value">{{ metrics.linear.mae?.toFixed(4) }}</span>
            </div>
            <div class="metric-item">
              <span class="label">RMSE:</span>
              <span class="value">{{ metrics.linear.rmse?.toFixed(4) }}</span>
            </div>
            <div class="metric-item">
              <span class="label">R²:</span>
              <span class="value">{{ metrics.linear.r2?.toFixed(4) }}</span>
            </div>
          </div>
          <el-empty v-else :description="t('mlAdmin.notTrained')" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="metric-card">
          <template #header>
            <span>{{ t('mlAdmin.randomForestMetrics') }}</span>
          </template>
          <div class="metrics-content" v-if="metrics?.rf">
            <div class="metric-item">
              <span class="label">MAE:</span>
              <span class="value">{{ metrics.rf.mae?.toFixed(4) }}</span>
            </div>
            <div class="metric-item">
              <span class="label">RMSE:</span>
              <span class="value">{{ metrics.rf.rmse?.toFixed(4) }}</span>
            </div>
            <div class="metric-item">
              <span class="label">R²:</span>
              <span class="value">{{ metrics.rf.r2?.toFixed(4) }}</span>
            </div>
          </div>
          <el-empty v-else :description="t('mlAdmin.notTrained')" />
        </el-card>
      </el-col>
    </el-row>

    <el-card class="action-card" v-if="isModelTrained">
      <template #header>
        <div class="card-header">
          <span>{{ t('mlAdmin.modelTraining') }}</span>
          <span class="train-info" v-if="metrics?.trained_at">
            {{ t('mlAdmin.lastTraining') }}: {{ formatDate(metrics.trained_at) }} | {{ t('mlAdmin.samples') }}: {{ metrics.samples }}
          </span>
        </div>
      </template>
      <el-form :inline="true" :model="trainForm">
        <el-form-item :label="t('warehouse.name')">
          <el-select v-model="trainForm.warehouse_id" :placeholder="t('mlAdmin.allWarehouses')">
            <el-option :label="t('mlAdmin.allWarehouses')" value="" />
            <el-option v-for="wh in warehouses" :key="wh.warehouse_code" :label="wh.name" :value="wh.warehouse_code" />
          </el-select>
        </el-form-item>
        <el-form-item :label="t('product.name')">
          <el-select v-model="trainForm.product_code" :placeholder="t('mlAdmin.allProducts')" filterable>
            <el-option :label="t('mlAdmin.allProducts')" value="" />
            <el-option v-for="p in products" :key="p.product_code" :label="p.product_code" :value="p.product_code" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleTrain" :loading="training">
            <el-icon v-if="!training"><Refresh /></el-icon>
            {{ training ? t('mlAdmin.training') : t('mlAdmin.startTraining') }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="forecast-card" v-if="isModelTrained">
      <template #header>
        <span>{{ t('mlAdmin.salesForecast') }}</span>
      </template>
      <el-form :inline="true" :model="forecastForm">
        <el-form-item :label="t('warehouse.name')" required>
          <el-select v-model="forecastForm.warehouse_id" :placeholder="t('mlAdmin.selectWarehouse')">
            <el-option v-for="wh in warehouses" :key="wh.warehouse_code" :label="wh.name" :value="wh.warehouse_code" />
          </el-select>
        </el-form-item>
        <el-form-item :label="t('product.name')" required>
          <el-select v-model="forecastForm.product_code" :placeholder="t('mlAdmin.selectProduct')" filterable>
            <el-option v-for="p in products" :key="p.product_code" :label="`${p.product_code} - ${p.name}`" :value="p.product_code" />
          </el-select>
        </el-form-item>
        <el-form-item :label="t('mlAdmin.forecastDays')">
          <el-input-number v-model="forecastForm.horizon_days" :min="1" :max="30" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleForecast" :loading="forecasting">
            <el-icon v-if="!forecasting"><DataAnalysis /></el-icon>
            {{ forecasting ? t('mlAdmin.forecasting') : t('mlAdmin.getForecast') }}
          </el-button>
        </el-form-item>
      </el-form>

      <el-table :data="forecasts" v-loading="forecasting" stripe v-if="forecasts.length > 0">
        <el-table-column prop="date" :label="t('dashboard.startDate')" width="120" />
        <el-table-column prop="day_of_week" :label="t('mlAdmin.dayOfWeek')" width="80" />
        <el-table-column prop="predicted_quantity" :label="t('mlAdmin.predictedQuantity')" width="120">
          <template #default="{ row }">
            {{ row.predicted_quantity?.toFixed(2) }} {{ t('mlAdmin.units') }}
          </template>
        </el-table-column>
        <el-table-column prop="product_name" :label="t('product.name')" />
      </el-table>
      <el-empty v-else :description="t('mlAdmin.noForecastData')" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { Refresh, DataAnalysis, WarningFilled, InfoFilled } from '@element-plus/icons-vue'
import { mlAPI, warehouseAPI, productsAPI } from '@/api'

const { t } = useI18n()

const metrics = ref(null)
const warehouses = ref([])
const products = ref([])
const forecasts = ref([])

const training = ref(false)
const forecasting = ref(false)

const isModelTrained = computed(() => {
  return metrics.value?.linear || metrics.value?.rf
})

const trainForm = reactive({
  warehouse_id: '',
  product_code: ''
})

const forecastForm = reactive({
  warehouse_id: '',
  product_code: '',
  horizon_days: 7
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

const loadMetrics = async () => {
  try {
    const res = await mlAPI.getMetrics()
    if (!res.error) {
      metrics.value = res
    }
  } catch (error) {
    console.error('Failed to load metrics:', error)
  }
}

const loadWarehouses = async () => {
  try {
    const res = await warehouseAPI.getAll({ limit: 100 })
    console.log('Warehouses API response:', res)
    const data = res.data || res
    warehouses.value = data.warehouses || data.items || []
    console.log('Warehouses loaded:', warehouses.value)
  } catch (error) {
    console.error('Failed to load warehouses:', error)
    warehouses.value = []
  }
}

const loadProducts = async () => {
  try {
    const res = await productsAPI.getAll({ limit: 100 })
    console.log('Products API response:', res)
    const data = res.data || res
    products.value = data.products || data.items || []
    console.log('Products loaded:', products.value)
  } catch (error) {
    console.error('Failed to load products:', error)
    products.value = []
  }
}

const handleTrain = async () => {
  training.value = true
  try {
    const data = {}
    if (trainForm.warehouse_id) data.warehouse_id = trainForm.warehouse_id
    if (trainForm.product_code) data.product_code = trainForm.product_code

    console.log('Training with params:', data)
    const res = await mlAPI.train(data)
    console.log('Training response:', res)
    
    if (res.error) {
      ElMessage.warning(res.error)
    } else {
      ElMessage.success(t('mlAdmin.trainSuccess'))
      metrics.value = res.metrics || res
    }
  } catch (error) {
    console.error('Failed to train:', error)
    ElMessage.error(t('mlAdmin.trainFailed') + ': ' + (error.message || t('mlAdmin.unknownError')))
  } finally {
    training.value = false
  }
}

const handleForecast = async () => {
  if (!forecastForm.warehouse_id || !forecastForm.product_code) {
    ElMessage.warning(t('ml.selectWarehouseAndProduct'))
    return
  }

  forecasting.value = true
  forecasts.value = []
  try {
    const res = await mlAPI.getForecast({
      warehouse_id: forecastForm.warehouse_id,
      product_code: forecastForm.product_code,
      horizon_days: forecastForm.horizon_days
    })

    if (res.error) {
      ElMessage.warning(res.error)
    } else {
      forecasts.value = res.forecasts || []
    }
  } catch (error) {
    console.error('Failed to forecast:', error)
  } finally {
    forecasting.value = false
  }
}

onMounted(() => {
  loadMetrics()
  loadWarehouses()
  loadProducts()
})
</script>

<style scoped lang="scss">
.ml-admin {
  .page-header {
    margin-bottom: var(--spacing-lg);
  }

  .not-trained-panel {
    margin-bottom: var(--spacing-lg);

    .not-trained-card {
      background: #FFFFFF;
      border: 2px solid #D4AF37;

      .not-trained-content {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: var(--spacing-xl) var(--spacing-lg);
        text-align: center;

        .warning-icon {
          color: #C41E3A;
          margin-bottom: var(--spacing-md);
        }

        .not-trained-title {
          font-size: 24px;
          font-weight: 600;
          color: #333333;
          margin: 0 0 var(--spacing-sm) 0;
        }

        .not-trained-desc {
          font-size: 14px;
          color: #666666;
          margin: 0 0 var(--spacing-lg) 0;
        }

        .train-section {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--spacing-md);
          margin-bottom: var(--spacing-lg);

          .train-form {
            justify-content: center;
          }

          .train-btn {
            background: #C41E3A;
            border-color: #C41E3A;
            font-size: 16px;
            padding: 12px 32px;

            &:hover {
              background: #A01830;
              border-color: #A01830;
            }
          }
        }

        .train-tips {
          background: #FFF9E6;
          border: 1px solid #D4AF37;
          border-radius: 4px;
          padding: var(--spacing-sm) var(--spacing-md);
          width: 100%;
          max-width: 400px;

          p {
            margin: 0;
            font-size: 12px;
            color: #8B7355;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 4px;
          }
        }
      }
    }
  }

  .metrics-row {
    margin-bottom: var(--spacing-lg);
  }

  .metric-card {
    .metrics-content {
      .metric-item {
        display: flex;
        justify-content: space-between;
        padding: var(--spacing-sm) 0;
        border-bottom: 1px solid var(--border-light);

        &:last-child {
          border-bottom: none;
        }

        .label {
          color: var(--text-secondary);
        }

        .value {
          font-weight: 600;
          font-family: 'DIN Alternate', monospace;
        }
      }
    }
  }

  .action-card {
    margin-bottom: var(--spacing-lg);

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .train-info {
        font-size: var(--font-size-xs);
        color: var(--text-secondary);
      }
    }
  }
}
</style>
