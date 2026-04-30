<template>
  <div class="inventory-transfer">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.inventoryTransfer') }}</h2>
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
            <el-form-item :label="$t('inventory.transferNo')">
              <el-input v-model="form.reference_no" :placeholder="$t('inventory.generateAuto')" disabled />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('inventory.sourceWarehouse')">
              <el-select v-model="form.from_warehouse" :placeholder="$t('inventory.selectSourceWarehouse')" @change="handleFromWarehouseChange">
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
            <el-form-item :label="$t('inventory.targetWarehouse')">
              <el-select v-model="form.to_warehouse" :placeholder="$t('inventory.selectTargetWarehouse')" @change="handleToWarehouseChange">
                <el-option
                  v-for="wh in warehouses"
                  :key="wh.warehouse_code"
                  :label="wh.name"
                  :value="wh.warehouse_code"
                />
              </el-select>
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
        <el-form-item :label="$t('inventory.remarks')">
          <el-input v-model="form.remarks" :placeholder="$t('inventory.enterRemarks')" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">{{ $t('inventory.confirmTransfer') }}</el-button>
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
  from_warehouse: '',
  to_warehouse: '',
  quantity: 1,
  unit_cost: 0,
  reference_no: '',
  remarks: '',
  from_warehouse_name: '',
  to_warehouse_name: ''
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
    if (warehouses.value.length > 0) {
      if (!form.from_warehouse) {
        form.from_warehouse = warehouses.value[0].warehouse_code
        form.from_warehouse_name = warehouses.value[0].name
      }
      if (warehouses.value.length > 1 && !form.to_warehouse) {
        form.to_warehouse = warehouses.value[1].warehouse_code
        form.to_warehouse_name = warehouses.value[1].name
      }
    }
  } catch (error) {
    console.error('Failed to load warehouses:', error)
    ElMessage.error(t('inventory.loadFailed'))
    warehouses.value = []
  }
}

const handleProductChange = (productId) => {
  const product = products.value.find(p => (p._id || p.product_id) === productId)
  if (product) {
    form.product_code = product.product_code
    form.unit_cost = product.cost_price || product.unit_price || 0
  }
}

const handleFromWarehouseChange = (warehouseId) => {
  const warehouse = warehouses.value.find(wh => wh.warehouse_code === warehouseId)
  if (warehouse) {
    form.from_warehouse_name = warehouse.name
  }
}

const handleToWarehouseChange = (warehouseId) => {
  const warehouse = warehouses.value.find(wh => wh.warehouse_code === warehouseId)
  if (warehouse) {
    form.to_warehouse_name = warehouse.name
  }
}

const handleSubmit = async () => {
  if (!form.product_id) {
    ElMessage.warning(t('inventory.pleaseSelectProduct'))
    return
  }
  if (!form.from_warehouse) {
    ElMessage.warning(t('inventory.selectSourceWarehouse'))
    return
  }
  if (!form.to_warehouse) {
    ElMessage.warning(t('inventory.selectTargetWarehouse'))
    return
  }
  if (form.from_warehouse === form.to_warehouse) {
    ElMessage.warning(t('inventory.sameWarehouseError'))
    return
  }

  loading.value = true
  try {
    await inventoryAPI.createTransfer(form)
    ElMessage.success(t('inventory.transferSuccess'))
  } catch (error) {
    console.error('Failed to create transfer:', error)
    ElMessage.error(t('inventory.transferFailed'))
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
.inventory-transfer {
  .page-header {
    margin-bottom: 20px;

    h2 {
      margin: 0;
    }
  }
}
</style>
