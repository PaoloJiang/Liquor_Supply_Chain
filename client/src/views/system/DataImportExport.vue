<template>
  <div class="data-import-export">
    <div class="page-header">
      <h2 class="page-title">{{ $t('dataImportExport.title') }}</h2>
    </div>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>{{ $t('dataImportExport.dataImport') }}</span>
          </template>
          <el-tabs>
            <el-tab-pane :label="$t('dataImportExport.productData')">
              <el-upload
                ref="productUploadRef"
                :auto-upload="false"
                :limit="1"
                accept=".csv"
                :on-change="handleProductFileChange"
              >
                <template #trigger>
                  <el-button type="primary">{{ $t('dataImportExport.selectCsvFile') }}</el-button>
                </template>
                <template #tip>
                  <div class="el-upload__tip">{{ $t('dataImportExport.productCsvTip') }}</div>
                </template>
              </el-upload>
              <el-button type="success" :loading="importing" @click="handleImportProducts" style="margin-top: 10px">
                {{ $t('dataImportExport.importProductData') }}
              </el-button>
            </el-tab-pane>
            <el-tab-pane :label="$t('dataImportExport.salesData')">
              <el-upload
                ref="salesUploadRef"
                :auto-upload="false"
                :limit="1"
                accept=".csv"
                :on-change="handleSalesFileChange"
              >
                <template #trigger>
                  <el-button type="primary">{{ $t('dataImportExport.selectCsvFile') }}</el-button>
                </template>
                <template #tip>
                  <div class="el-upload__tip">{{ $t('dataImportExport.salesCsvTip') }}</div>
                </template>
              </el-upload>
              <el-button type="success" :loading="importing" @click="handleImportSales" style="margin-top: 10px">
                {{ $t('dataImportExport.importSalesData') }}
              </el-button>
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>{{ $t('dataImportExport.dataExport') }}</span>
          </template>
          <el-space direction="vertical" :size="15" style="width: 100%">
            <div>
              <h4>{{ $t('dataImportExport.csvFormatExport') }}</h4>
              <el-space>
                <el-button @click="handleExport('products', 'csv')">{{ $t('dataImportExport.exportProducts') }}</el-button>
                <el-button @click="handleExport('sales', 'csv')">{{ $t('dataImportExport.exportSales') }}</el-button>
                <el-button @click="handleExport('inventory', 'csv')">{{ $t('dataImportExport.exportInventory') }}</el-button>
                <el-button @click="handleExport('forecasts', 'csv')">{{ $t('dataImportExport.exportForecasts') }}</el-button>
              </el-space>
            </div>
            <el-divider />
            <div>
              <h4>{{ $t('dataImportExport.excelFormatExport') }}</h4>
              <el-space>
                <el-button @click="handleExport('products', 'excel')">{{ $t('dataImportExport.exportProducts') }}</el-button>
                <el-button @click="handleExport('sales', 'excel')">{{ $t('dataImportExport.exportSales') }}</el-button>
                <el-button @click="handleExport('inventory', 'excel')">{{ $t('dataImportExport.exportInventory') }}</el-button>
                <el-button @click="handleExport('forecasts', 'excel')">{{ $t('dataImportExport.exportForecasts') }}</el-button>
              </el-space>
            </div>
          </el-space>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>{{ $t('dataImportExport.importHistory') }}</span>
        <el-button text @click="loadImportHistory" style="float: right">
          <el-icon><Refresh /></el-icon>
        </el-button>
      </template>
      <el-table :data="importHistory" v-loading="loadingHistory">
        <el-table-column prop="type" :label="$t('dataImportExport.dataType')" width="120">
          <template #default="{ row }">
            <el-tag>{{ row.type === 'product' ? $t('dataImportExport.product') : $t('dataImportExport.sales') }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="filename" :label="$t('dataImportExport.detail')" />
        <el-table-column prop="imported" :label="$t('dataImportExport.successImport')" width="100" />
        <el-table-column prop="total" :label="$t('dataImportExport.totalRecords')" width="100" />
        <el-table-column prop="status" :label="$t('dataImportExport.status')" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'">
              {{ row.status === 'success' ? $t('dataImportExport.success') : $t('dataImportExport.failed') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" :label="$t('dataImportExport.importTime')" width="180">
          <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import apiClient from '@/api/axios'
import { formatDateTime } from '@/utils/format'

const { t } = useI18n()

const productUploadRef = ref(null)
const salesUploadRef = ref(null)
const productFile = ref(null)
const salesFile = ref(null)
const importing = ref(false)
const loadingHistory = ref(false)
const importHistory = ref([])

const loadImportHistory = async () => {
  loadingHistory.value = true
  try {
    const response = await apiClient.get('/data/import/history')
    importHistory.value = response.history || []
  } catch (error) {
    console.error(t('dataImportExport.loadHistoryFailed'), error)
  } finally {
    loadingHistory.value = false
  }
}

const handleProductFileChange = (file) => {
  productFile.value = file.raw
}

const handleSalesFileChange = (file) => {
  salesFile.value = file.raw
}

const handleImportProducts = async () => {
  if (!productFile.value) {
    ElMessage.warning(t('dataImportExport.selectProductCsvFirst'))
    return
  }
  importing.value = true
  try {
    const formData = new FormData()
    formData.append('file', productFile.value)
    const response = await apiClient.post('/data/import/products', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120000
    })
    ElMessage.success(t('dataImportExport.importProductSuccess', { count: response.result?.imported || 0 }))
    productUploadRef.value?.clearFiles()
    productFile.value = null
    loadImportHistory()
  } catch (error) {
    ElMessage.error(t('dataImportExport.importFailed'))
  } finally {
    importing.value = false
  }
}

const handleImportSales = async () => {
  if (!salesFile.value) {
    ElMessage.warning(t('dataImportExport.selectSalesCsvFirst'))
    return
  }
  importing.value = true
  try {
    const formData = new FormData()
    formData.append('file', salesFile.value)
    const response = await apiClient.post('/data/import/sales', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000
    })
    ElMessage.success(t('dataImportExport.importSalesSuccess', { count: response.result?.imported || 0 }))
    salesUploadRef.value?.clearFiles()
    salesFile.value = null
    loadImportHistory()
  } catch (error) {
    ElMessage.error(t('dataImportExport.importFailed'))
  } finally {
    importing.value = false
  }
}

const handleExport = async (type, format) => {
  try {
    ElMessage.info(t('dataImportExport.exporting', { type }))
    if (format === 'csv') {
      window.location.href = `/api/data/export/csv/${type}`
    } else {
      window.location.href = `/api/data/export/excel/${type}`
    }
    ElMessage.success(t('dataImportExport.exportRequestSent'))
  } catch (error) {
    ElMessage.error(t('dataImportExport.exportFailed'))
  }
}

onMounted(() => {
  loadImportHistory()
})
</script>

<style scoped lang="scss">
.data-import-export {
  .page-header {
    margin-bottom: 20px;
    h2 { margin: 0; }
  }
  h4 {
    margin: 0 0 10px 0;
    color: #606266;
  }
}
</style>
