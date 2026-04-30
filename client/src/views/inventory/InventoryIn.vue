<template>
  <div class="inventory-in">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.inventoryIn') }}</h2>
    </div>

    <el-card>
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('product.name')">
              <el-select v-model="form.product_id" :placeholder="$t('inventory.selectProduct')" filterable @change="handleProductChange">
                <el-option
                  v-for="p in products"
                  :key="p._id || p.product_id"
                  :label="`${p.product_code} - ${p.name}`"
                  :value="p._id || p.product_id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('inventory.referenceNo')">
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
          <el-col :span="12">
            <el-form-item :label="$t('inventory.remarks')">
              <el-input v-model="form.remarks" :placeholder="$t('inventory.enterRemarks')" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">{{ $t('inventory.confirmInbound') }}</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>{{ $t('inventory.inboundRecords') }}</span>
      </template>
      <el-table :data="logs" v-loading="logsLoading">
        <el-table-column prop="reference_no" :label="$t('inventory.referenceNo')" width="180" />
        <el-table-column prop="product_code" :label="$t('product.code')" width="120" />
        <el-table-column prop="quantity" :label="$t('inventory.quantity')" width="80" />
        <el-table-column prop="unit_cost" :label="$t('inventory.unitCost')" width="100">
          <template #default="{ row }">¥{{ row.unit_cost }}</template>
        </el-table-column>
        <el-table-column prop="total_amount" :label="$t('inventory.totalAmount')" width="120">
          <template #default="{ row }">¥{{ row.total_amount }}</template>
        </el-table-column>
        <el-table-column prop="operator_name" :label="$t('inventory.operator')" width="100" />
        <el-table-column prop="created_at" :label="$t('inventory.createdAt')" width="160">
          <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { productsAPI, inventoryAPI, warehouseAPI } from '@/api'
import { formatDateTime } from '@/utils/format'

const { t } = useI18n()

const products = ref([])
const logs = ref([])
const warehouses = ref([])
const loading = ref(false)
const logsLoading = ref(false)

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

const loadLogs = async () => {
  logsLoading.value = true
  try {
    const res = await inventoryAPI.getLogs({ log_type: 'in', limit: 20 })
    console.log('Logs API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    logs.value = Array.isArray(data.logs) ? data.logs :
                Array.isArray(data.items) ? data.items :
                Array.isArray(data) ? data : []
  } catch (error) {
    console.error('Failed to load logs:', error)
    ElMessage.error(t('inventory.loadInboundFailed'))
    logs.value = []
  } finally {
    logsLoading.value = false
  }
}

const handleProductChange = (productId) => {
  const product = products.value.find(p => (p._id || p.product_id) === productId)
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
  if (!form.quantity) {
    ElMessage.warning(t('inventory.pleaseEnterQuantity'))
    return
  }

  loading.value = true
  try {
    await inventoryAPI.createIn(form)
    ElMessage.success(t('inventory.inboundSuccess'))
    loadLogs()
  } catch (error) {
    console.error('Failed to create inventory in:', error)
    ElMessage.error(t('inventory.inboundFailed'))
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  Promise.all([
    loadProducts(),
    loadWarehouses(),
    loadLogs()
  ])
})
</script>

<style scoped lang="scss">
.inventory-in {
  .page-header {
    margin-bottom: 20px;

    h2 {
      margin: 0;
    }
  }
}
</style>
