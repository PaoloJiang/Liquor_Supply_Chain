<template>
  <div class="inventory-batch">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.inventoryBatch') }}</h2>
    </div>

    <el-card>
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('product.name')">
              <el-select v-model="form.product_id" :placeholder="$t('inventory.selectProduct')" filterable @change="handleProductChange">
                <el-option
                  v-for="p in products"
                  :key="p._id || p.product_code"
                  :label="`${p.product_code} - ${p.name}`"
                  :value="p._id || p.product_code"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('inventory.batchNo2')">
              <el-input v-model="form.reference_no" :placeholder="$t('inventory.generateAuto')" disabled />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('inventory.warehouse')">
              <el-select v-model="form.warehouse_id" :placeholder="$t('inventory.selectWarehouse')" @change="handleWarehouseChange">
                <el-option
                  v-for="wh in warehouses"
                  :key="wh.warehouse_code"
                  :label="wh.name"
                  :value="wh.warehouse_code"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('inventory.batchNo')">
              <el-input v-model="form.batch_no" :placeholder="$t('inventory.enterBatchNo')" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('inventory.quantity')">
              <el-input-number v-model="form.quantity" :min="1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('inventory.unitCost')">
              <el-input-number v-model="form.unit_cost" :min="0" :precision="2" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('inventory.expiryDate')">
              <el-date-picker v-model="form.expiry_date" type="date" :placeholder="$t('inventory.selectDate')" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item :label="$t('inventory.remarks')">
          <el-input v-model="form.remarks" :placeholder="$t('inventory.enterRemarks')" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">{{ $t('inventory.confirmBatchSale') }}</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { productsAPI, inventoryAPI, warehouseAPI } from '@/api'

const { t } = useI18n()

const products = ref([])
const warehouses = ref([])
const loading = ref(false)

const form = reactive({
  product_id: '',
  product_code: '',
  warehouse_id: '',
  quantity: 1,
  unit_cost: 0,
  reference_no: '',
  batch_no: '',
  expiry_date: '',
  remarks: '',
  warehouse_name: ''
})

const loadProducts = async () => {
  try {
    const res = await productsAPI.getAll({ limit: 100 })
    console.log('Products API response:', res)

    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }

    products.value = Array.isArray(data.products) ? data.products :
                   Array.isArray(data.items) ? data.items :
                   Array.isArray(data) ? data : []
    console.log('Products loaded:', products.value.length)
  } catch (error) {
    console.error('Failed to load products:', error)
    ElMessage.error(t('inventory.loadFailed'))
    products.value = []
  }
}

const loadWarehouses = async () => {
  try {
    const res = await warehouseAPI.getAll({ limit: 100 })
    console.log('Warehouses API response:', res)

    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }

    warehouses.value = Array.isArray(data.warehouses) ? data.warehouses :
                      Array.isArray(data.items) ? data.items :
                      Array.isArray(data) ? data : []
    console.log('Warehouses loaded:', warehouses.value)
    if (warehouses.value.length > 0 && !form.warehouse_id) {
      form.warehouse_id = warehouses.value[0].warehouse_code
      form.warehouse_name = warehouses.value[0].name
    }
  } catch (error) {
    console.error('Failed to load warehouses:', error)
    ElMessage.error(t('inventory.loadFailed'))
    warehouses.value = []
  }
}

const handleProductChange = (productId) => {
  const product = products.value.find(p => (p._id || p.product_code) === productId)
  if (product) {
    form.product_code = product.product_code
    form.unit_cost = product.cost_price || product.unit_price || 0
  }
}

const handleWarehouseChange = (warehouseId) => {
  const warehouse = warehouses.value.find(wh => wh.warehouse_code === warehouseId)
  if (warehouse) {
    form.warehouse_name = warehouse.name
  }
}

const handleSubmit = async () => {
  if (!form.product_id) {
    ElMessage.warning(t('inventory.pleaseSelectProduct'))
    return
  }
  if (!form.warehouse_id) {
    ElMessage.warning(t('inventory.pleaseSelectWarehouse'))
    return
  }
  if (!form.batch_no) {
    ElMessage.warning(t('inventory.enterBatchNo'))
    return
  }

  loading.value = true
  try {
    await inventoryAPI.createBatch(form)
    ElMessage.success(t('inventory.batchSaleSuccess'))
  } catch (error) {
    console.error('Failed to create batch sale:', error)
    ElMessage.error(t('message.error'))
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  Promise.all([
    loadProducts(),
    loadWarehouses()
  ])
})
</script>

<style scoped lang="scss">
.inventory-batch {
  .page-header {
    margin-bottom: 20px;

    h2 {
      margin: 0;
    }
  }
}
</style>
