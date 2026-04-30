<template>
  <div class="product-list">
    <div class="page-header">
      <div class="page-title-group">
        <h2 class="page-title">{{ $t('pageTitle.products') }}</h2>
        <p class="page-desc">{{ $t('pageTitle.productDesc') }}</p>
      </div>
      <div class="page-actions">
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon> {{ $t('product.addProduct') }}
        </el-button>
      </div>
    </div>

    <el-card class="table-card">
      <el-table :data="products" v-loading="loading" stripe>
        <el-table-column prop="product_code" :label="$t('product.code')" width="140" />
        <el-table-column prop="name" :label="$t('product.name')" min-width="180" />
        <el-table-column prop="category" :label="$t('product.category')" width="120" />
        <el-table-column prop="brand" :label="$t('product.brand')" width="120" />
        <el-table-column prop="alcohol_content" :label="$t('product.alcoholContent')" width="100">
          <template #default="{ row }">
            {{ row.alcohol_content }}%
          </template>
        </el-table-column>
        <el-table-column prop="specification" :label="$t('product.specification')" width="120" />
        <el-table-column prop="unit_price" :label="$t('product.unitPrice')" width="120" align="right">
          <template #default="{ row }">
            <span class="price-text">¥{{ row.unit_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="cost_price" :label="$t('product.costPrice')" width="120" align="right">
          <template #default="{ row }">
            <span class="price-text muted">¥{{ row.cost_price }}</span>
          </template>
        </el-table-column>
        <el-table-column :label="$t('common.actions')" width="180" fixed="right" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" text @click="handleEdit(row)">{{ $t('button.edit') }}</el-button>
            <el-button size="small" type="danger" text @click="handleDelete(row)">{{ $t('button.delete') }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadProducts"
          @current-change="loadProducts"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { productsAPI } from '@/api'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const router = useRouter()

const products = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const loadProducts = async () => {
  loading.value = true
  try {
    const res = await productsAPI.getAll({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    })
    console.log('Products API response:', res)

    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the products data correctly
    products.value = Array.isArray(data.products) ? data.products :
                   Array.isArray(data.items) ? data.items :
                   Array.isArray(data) ? data : []
    total.value = data.total || data.totalCount || data.count || products.value.length
  } catch (error) {
    console.error('Failed to load products:', error)
    ElMessage.error(t('product.loadFailed') + ': ' + (error.message || ''))
    products.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  router.push('/products/new')
}

const handleEdit = (row) => {
  router.push(`/products/new?id=${row._id}`)
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(t('product.confirmDelete'), t('common.warning'), { type: 'warning' })
    await productsAPI.delete(row._id)
    ElMessage.success(t('product.deleteSuccess'))
    loadProducts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(t('product.deleteFailed'))
    }
  }
}

onMounted(() => {
  loadProducts()
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.product-list {
  .page-header {
    .page-actions {
      gap: $spacing-sm;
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
