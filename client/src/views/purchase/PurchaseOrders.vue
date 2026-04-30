<template>
  <div class="purchase-orders">
    <div class="page-header">
      <h2 class="page-title">{{ $t('menu.purchases') }}</h2>
      <div class="page-actions">
        <el-button type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon> {{ $t('purchase.addPurchase') }}
        </el-button>
      </div>
    </div>

    <el-card>
      <el-form :inline="true" :model="filters">
        <el-form-item :label="$t('purchase.status')">
          <el-select v-model="filters.status" :placeholder="$t('user.allStatus')" clearable>
            <el-option
              v-for="item in statusOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('common.dateRange')">
          <el-date-picker
            v-model="filters.dateRange"
            type="daterange"
            range-separator="~"
            :start-placeholder="$t('common.startDate')"
            :end-placeholder="$t('common.endDate')"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadOrders">{{ $t('sales.search') }}</el-button>
          <el-button @click="handleReset">{{ $t('sales.reset') }}</el-button>
          <el-button @click="loadOrders">
            <el-icon><Refresh /></el-icon> {{ $t('common.refresh') }}
          </el-button>
        </el-form-item>
      </el-form>

      <el-table :data="orders" v-loading="loading">
        <el-table-column prop="order_no" :label="$t('purchase.orderNo')" width="160" />
        <el-table-column prop="supplier_name" :label="$t('purchase.supplier')" min-width="150" />
        <el-table-column prop="warehouse_name" :label="$t('inventory.warehouse')" width="120" />
        <el-table-column prop="total_amount" :label="$t('purchase.totalAmount')" width="120">
          <template #default="{ row }">¥{{ row.total_amount }}</template>
        </el-table-column>
        <el-table-column prop="status" :label="$t('common.status')" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="getStatusTag(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" :label="$t('common.createdAt')" width="160">
          <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column :label="$t('common.actions')" width="280" fixed="right">
          <template #default="{ row }">
            <el-button size="small" link type="primary" @click="showOrderDetail(row)">{{ $t('button.view') }}</el-button>
            <el-button
              v-if="row.status === 'draft'"
              size="small"
              link
              type="success"
              @click="handleConfirm(row)"
            >{{ $t('common.confirm') }}</el-button>
            <el-button
              v-if="row.status === 'confirmed' || row.status === 'partial'"
              size="small"
              link
              type="success"
              @click="openReceiveDialog(row)"
            >{{ $t('purchase.receive') }}</el-button>
            <el-button
              v-if="row.status === 'draft' || row.status === 'confirmed'"
              size="small"
              link
              type="danger"
              @click="handleCancel(row)"
            >{{ $t('common.cancel') }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadOrders"
          @current-change="loadOrders"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="$t('purchase.orderDetails')" width="800px" destroy-on-close>
      <div v-if="currentOrder">
        <el-descriptions :column="2" border>
          <el-descriptions-item :label="$t('purchase.orderNo')">{{ currentOrder.order_no }}</el-descriptions-item>
          <el-descriptions-item :label="$t('purchase.supplier')">{{ currentOrder.supplier_name }}</el-descriptions-item>
          <el-descriptions-item :label="$t('inventory.warehouse')">{{ currentOrder.warehouse_name }}</el-descriptions-item>
          <el-descriptions-item :label="$t('common.status')">
            <el-tag size="small" :type="getStatusTag(currentOrder.status)">
              {{ getStatusText(currentOrder.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item :label="$t('purchase.totalAmount')">¥{{ currentOrder.total_amount }}</el-descriptions-item>
          <el-descriptions-item :label="$t('common.createdAt')">{{ formatDateTime(currentOrder.created_at) }}</el-descriptions-item>
        </el-descriptions>

        <h4 style="margin-top: 20px;">{{ $t('purchase.orderItems') }}</h4>
        <el-table :data="currentOrder.items" border size="small">
          <el-table-column prop="product_code" :label="$t('product.code')" width="120" />
          <el-table-column prop="product_name" :label="$t('product.name')" min-width="150" />
          <el-table-column prop="quantity" :label="$t('inventory.quantity')" width="80" />
          <el-table-column prop="unit_price" :label="$t('product.unitPrice')" width="100">
            <template #default="{ row }">¥{{ row.unit_price }}</template>
          </el-table-column>
          <el-table-column prop="subtotal" :label="$t('purchase.subtotal')" width="100">
            <template #default="{ row }">¥{{ row.subtotal }}</template>
          </el-table-column>
        </el-table>

        <div v-if="currentOrder.notes" style="margin-top: 16px;">
          <h4>{{ $t('inventory.remarks') }}</h4>
          <p>{{ currentOrder.notes }}</p>
        </div>

        <div style="margin-top: 20px; text-align: right;">
          <el-button @click="dialogVisible = false">{{ $t('common.cancel') }}</el-button>
          <el-button
            v-if="currentOrder.status === 'draft'"
            type="success"
            @click="handleConfirm(currentOrder)"
          >{{ $t('purchase.confirmOrder') }}</el-button>
          <el-button
            v-if="currentOrder.status === 'confirmed' || currentOrder.status === 'partial'"
            type="success"
            @click="openReceiveDialog(currentOrder)"
          >{{ $t('purchase.confirmReceive') }}</el-button>
        </div>
      </div>
    </el-dialog>

    <el-dialog v-model="receiveDialogVisible" :title="$t('purchase.receive')" width="600px" destroy-on-close>
      <div v-if="currentOrder">
        <el-table :data="receiveItems" border size="small">
          <el-table-column prop="product_code" :label="$t('product.code')" width="120" />
          <el-table-column prop="product_name" :label="$t('product.name')" min-width="150" />
          <el-table-column prop="quantity" :label="$t('purchase.orderQuantity')" width="100" />
          <el-table-column prop="received" :label="$t('purchase.received')" width="100" />
          <el-table-column :label="$t('purchase.thisReceive')" width="150">
            <template #default="{ row }">
              <el-input-number
                v-model="row.receiveQty"
                :min="0"
                :max="row.quantity - row.received"
                size="small"
              />
            </template>
          </el-table-column>
        </el-table>

        <el-form style="margin-top: 16px;">
          <el-form-item :label="$t('purchase.updateInventory')">
            <el-switch v-model="updateInventory" />
          </el-form-item>
        </el-form>

        <div style="text-align: right; margin-top: 16px;">
          <el-button @click="receiveDialogVisible = false">{{ $t('common.cancel') }}</el-button>
          <el-button type="primary" @click="handleReceive">{{ $t('purchase.confirmReceive') }}</el-button>
        </div>
      </div>
    </el-dialog>

    <el-dialog v-model="createDialogVisible" :title="$t('purchase.createPurchaseOrder')" width="600px" destroy-on-close>
      <el-form :model="createForm" :rules="createRules" ref="createFormRef" label-width="100px">
        <el-form-item :label="$t('purchase.supplier')" prop="supplier_id">
          <el-select v-model="createForm.supplier_id" :placeholder="$t('purchase.selectSupplier')" filterable>
            <el-option
              v-for="s in suppliers"
              :key="s.id"
              :label="s.name"
              :value="s.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('inventory.warehouse')" prop="warehouse_id">
          <el-select v-model="createForm.warehouse_id" :placeholder="$t('purchase.selectWarehouse')" filterable>
            <el-option
              v-for="w in warehouses"
              :key="w.id"
              :label="w.name"
              :value="w.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('inventory.remarks')">
          <el-input v-model="createForm.notes" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" @click="handleCreateSubmit" :loading="createLoading">{{ $t('button.add') }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import { purchaseAPI, suppliersAPI } from '@/api'
import { warehouseAPI } from '@/api/warehouse'
import { formatDateTime } from '@/utils/format'
import { Plus, Refresh } from '@element-plus/icons-vue'

const { t } = useI18n()

const orders = ref([])
const loading = ref(false)
const total = ref(0)
const pagination = reactive({
  page: 1,
  pageSize: 10
})

const filters = reactive({
  status: '',
  dateRange: []
})

const statusOptions = computed(() => [
  { label: t('purchase.draft'), value: 'draft' },
  { label: t('purchase.confirmed'), value: 'confirmed' },
  { label: t('purchase.partial'), value: 'partial' },
  { label: t('purchase.received'), value: 'received' },
  { label: t('purchase.cancelled'), value: 'cancelled' }
])

const currentOrder = ref(null)
const dialogVisible = ref(false)
const receiveDialogVisible = ref(false)
const receiveItems = ref([])
const updateInventory = ref(true)

const createDialogVisible = ref(false)
const createFormRef = ref(null)
const createLoading = ref(false)
const suppliers = ref([])
const warehouses = ref([])

const createForm = reactive({
  supplier_id: '',
  warehouse_id: '',
  notes: ''
})

const createRules = {
  supplier_id: [{ required: true, message: () => t('purchase.selectSupplier'), trigger: 'change' }],
  warehouse_id: [{ required: true, message: () => t('purchase.selectWarehouse'), trigger: 'change' }]
}

const loadOrders = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
      status: filters.status || undefined,
      start_date: filters.dateRange?.[0] || undefined,
      end_date: filters.dateRange?.[1] || undefined
    }
    const res = await purchaseAPI.getAll(params)
    orders.value = res.purchase_orders || res.orders || res.data || []
    total.value = res.total || 0
  } catch (error) {
    ElMessage.error(t('purchase.loadFailed'))
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  filters.status = ''
  filters.dateRange = []
  pagination.page = 1
  loadOrders()
}

const handleCreate = async () => {
  try {
    const [suppliersRes, warehousesRes] = await Promise.all([
      suppliersAPI.getAll({ limit: 1000 }),
      warehouseAPI.getAll({ limit: 1000 })
    ])
    suppliers.value = suppliersRes.suppliers || suppliersRes.data || []
    warehouses.value = warehousesRes.warehouses || warehousesRes.data || []
  } catch (error) {
    console.error(t('common.loadFailed'), error)
  }
  createForm.supplier_id = ''
  createForm.warehouse_id = ''
  createForm.notes = ''
  createDialogVisible.value = true
}

const handleCreateSubmit = async () => {
  if (!createFormRef.value) return
  await createFormRef.value.validate(async (valid) => {
    if (valid) {
      createLoading.value = true
      try {
        await purchaseAPI.create(createForm)
        ElMessage.success(t('purchase.createSuccess'))
        createDialogVisible.value = false
        loadOrders()
      } catch (error) {
        ElMessage.error(t('purchase.createFailed'))
      } finally {
        createLoading.value = false
      }
    }
  })
}

const showOrderDetail = async (row) => {
  try {
    const res = await purchaseAPI.getById(row.id)
    currentOrder.value = res.purchase_order || res.order || res.data || res
    dialogVisible.value = true
  } catch (error) {
    ElMessage.error(t('purchase.loadDetailFailed'))
  }
}

const handleConfirm = async (row) => {
  try {
    await ElMessageBox.confirm(t('purchase.confirmOrderMessage'), t('common.warning'), {
      confirmButtonText: t('common.confirm'),
      cancelButtonText: t('common.cancel'),
      type: 'warning'
    })
    await purchaseAPI.confirm(row.id)
    ElMessage.success(t('purchase.confirmSuccess'))
    loadOrders()
    if (dialogVisible.value) {
      showOrderDetail({ id: row.id })
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(t('purchase.confirmFailed'))
    }
  }
}

const openReceiveDialog = (row) => {
  currentOrder.value = row
  receiveItems.value = (row.items || []).map(item => ({
    ...item,
    receiveQty: item.quantity - (item.received || 0)
  }))
  updateInventory.value = true
  receiveDialogVisible.value = true
}

const handleReceive = async () => {
  if (!currentOrder.value) return
  const items = receiveItems.value
    .filter(item => item.receiveQty > 0)
    .map(item => ({
      product_id: item.product_id,
      quantity: item.receiveQty
    }))
  if (items.length === 0) {
    ElMessage.warning(t('purchase.enterQuantity'))
    return
  }
  try {
    await purchaseAPI.receive(currentOrder.value.id, items, updateInventory.value)
    ElMessage.success(t('purchase.receiveSuccess'))
    receiveDialogVisible.value = false
    loadOrders()
    dialogVisible.value = false
  } catch (error) {
    ElMessage.error(t('purchase.receiveFailed'))
  }
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.prompt(t('purchase.enterCancelReason'), t('purchase.cancelOrder'), {
      confirmButtonText: t('common.confirm'),
      cancelButtonText: t('common.cancel'),
      inputPlaceholder: t('purchase.cancelReason')
    })
    const reason = t('purchase.userCancel')
    await purchaseAPI.cancel(row.id, reason)
    ElMessage.success(t('purchase.cancelSuccess'))
    loadOrders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(t('purchase.cancelFailed'))
    }
  }
}

const getStatusTag = (status) => {
  const map = {
    draft: '',
    confirmed: 'success',
    partial: 'warning',
    received: 'info',
    cancelled: 'danger'
  }
  return map[status] || ''
}

const getStatusText = (status) => {
  const map = {
    draft: t('purchase.draft'),
    confirmed: t('purchase.confirmed'),
    partial: t('purchase.partial'),
    received: t('purchase.received'),
    cancelled: t('purchase.cancelled')
  }
  return map[status] || status
}

onMounted(() => {
  loadOrders()
})
</script>

<style scoped lang="scss">
.purchase-orders {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;

    h2 {
      margin: 0;
    }
  }

  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>