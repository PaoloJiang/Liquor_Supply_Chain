<template>
  <div class="sales-records">
    <div class="page-header">
      <div class="page-title-group">
        <h2 class="page-title">{{ $t('pageTitle.salesRecords') }}</h2>
        <p class="page-desc">{{ $t('pageTitle.salesRecordsDesc') }}</p>
      </div>
      <div class="page-actions">
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon> {{ $t('sales.addSale') }}
        </el-button>
      </div>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item :label="$t('sales.productCode')" class="filter-item">
          <el-input v-model="searchForm.product_code" :placeholder="$t('sales.productCode')" clearable />
        </el-form-item>
        <el-form-item :label="$t('sales.saleType')" class="filter-item">
          <el-select v-model="searchForm.sale_type" :placeholder="$t('sales.allTypes')">
            <el-option :label="$t('sales.allTypes')" value="" />
            <el-option :label="$t('sales.retail')" value="retail" />
            <el-option :label="$t('sales.wholesale')" value="wholesale" />
            <el-option :label="$t('sales.batch')" value="batch" />
          </el-select>
        </el-form-item>
        <el-form-item class="filter-item">
          <el-button type="primary" @click="handleSearch">{{ $t('sales.search') }}</el-button>
          <el-button @click="handleReset">{{ $t('sales.reset') }}</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table :data="sales" v-loading="loading" stripe>
        <el-table-column prop="product_code" :label="$t('sales.productCode')" width="120" />
        <el-table-column prop="product_name" :label="$t('sales.productName')" min-width="150" />
        <el-table-column prop="quantity" :label="$t('inventory.quantity')" width="80" align="center" />
        <el-table-column prop="unit_price" :label="$t('sales.unitPrice')" width="100" align="right">
          <template #default="{ row }">
            <span class="price-text">¥{{ row.unit_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="discount" :label="$t('sales.discount')" width="80" align="right">
          <template #default="{ row }">
            <span class="price-text muted">¥{{ row.discount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="actual_amount" :label="$t('sales.actualAmount')" width="120" align="right">
          <template #default="{ row }">
            <span class="price-text primary">¥{{ row.actual_amount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="sale_type" :label="$t('sales.saleType')" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="getSaleTypeTag(row.sale_type)">
              {{ getSaleTypeText(row.sale_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="payment_method" :label="$t('sales.paymentMethod')" width="100" align="center">
          <template #default="{ row }">
            {{ getPaymentText(row.payment_method) }}
          </template>
        </el-table-column>
        <el-table-column prop="sale_date" :label="$t('sales.saleTime')" width="160" />
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadSales"
          @current-change="loadSales"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { salesAPI } from '@/api'
import { formatDateTime } from '@/utils/format'

const { t } = useI18n()

const sales = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const searchForm = reactive({
  product_code: '',
  sale_type: ''
})

const loadSales = async () => {
  loading.value = true
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    // Only add filters if they have values
    if (searchForm.product_code) {
      params.product_code = searchForm.product_code
    }
    if (searchForm.sale_type) {
      params.sale_type = searchForm.sale_type
    }
    
    const res = await salesAPI.getAll(params)
    console.log('Sales API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the sales data correctly
    let salesItems = Array.isArray(data.sales) ? data.sales : 
                      Array.isArray(data.items) ? data.items : 
                      Array.isArray(data) ? data : []
    
    // Filter by sale_type if specified
    if (searchForm.sale_type) {
      salesItems = salesItems.filter(s => s.sale_type === searchForm.sale_type)
    }
    
    sales.value = salesItems
    total.value = data.total || data.totalCount || data.count || salesItems.length
  } catch (error) {
    console.error('Failed to load sales:', error)
    ElMessage.error(t('sales.loadFailed') + ': ' + (error.message || ''))
    sales.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadSales()
}

const handleReset = () => {
  searchForm.product_code = ''
  searchForm.sale_type = ''
  handleSearch()
}

const handleAdd = () => {
  ElMessage.info(t('sales.addSaleDeveloping'))
}

const getSaleTypeTag = (type) => {
  const map = { retail: '', wholesale: 'success', batch: 'warning' }
  return map[type] || ''
}

const getSaleTypeText = (type) => {
  const map = { retail: t('sales.retail'), wholesale: t('sales.wholesale'), batch: t('sales.batch') }
  return map[type] || type
}

const getPaymentText = (method) => {
  const map = { alipay: t('paymentMethodMap.alipay'), wechat: t('paymentMethodMap.wechat'), cash: t('paymentMethodMap.cash'), card: t('paymentMethodMap.card') }
  return map[method] || method
}

onMounted(() => {
  loadSales()
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.sales-records {
  .page-header {
    .page-actions {
      gap: $spacing-sm;
    }
  }

  .filter-card {
    margin-bottom: $spacing-xl;

    :deep(.el-card__body) {
      padding: $spacing-xl;
    }
  }

  .table-card {
    :deep(.el-card__body) {
      padding: 0;
    }
  }

  .price-text {
    font-weight: $font-weight-medium;
    color: $text-primary;
    font-family: $font-family-number;

    &.muted {
      color: $text-secondary;
    }

    &.primary {
      color: $color-primary;
      font-weight: $font-weight-semibold;
    }
  }

  .pagination-wrapper {
    padding: $spacing-xl;
    display: flex;
    justify-content: flex-end;
    border-top: 1px solid $border-light;
    background: $bg-card;
  }
}
</style>
