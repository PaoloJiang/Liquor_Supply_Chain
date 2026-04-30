<template>
  <div class="customer-management">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.customerManagement') }}</h2>
      <div class="page-actions">
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon> {{ $t('customer.addCustomer') }}
        </el-button>
      </div>
    </div>

    <el-card>
      <el-form :inline="true" :model="searchForm">
        <el-form-item :label="$t('customer.memberLevel')">
          <el-select v-model="searchForm.member_level" :placeholder="$t('customer.allLevels')">
            <el-option :label="$t('customer.allLevels')" value="" />
            <el-option :label="$t('customer.regular')" value="regular" />
            <el-option :label="$t('customer.silver')" value="silver" />
            <el-option :label="$t('customer.gold')" value="gold" />
            <el-option :label="$t('customer.diamond')" value="diamond" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">{{ $t('sales.search') }}</el-button>
          <el-button @click="handleReset">{{ $t('sales.reset') }}</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="customers" v-loading="loading">
        <el-table-column prop="name" :label="$t('customer.name')" width="120" />
        <el-table-column prop="phone" :label="$t('customer.phone')" width="130" />
        <el-table-column prop="email" :label="$t('customer.email')" width="180" />
        <el-table-column prop="member_level" :label="$t('customer.memberLevel')" width="100">
          <template #default="{ row }">
            <el-tag :type="getMemberLevelType(row.member_level)" size="small">
              {{ getMemberLevelText(row.member_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="points" :label="$t('customer.points')" width="80" />
        <el-table-column prop="total_spent" :label="$t('customer.totalSpent')" width="120">
          <template #default="{ row }">¥{{ row.total_spent || 0 }}</template>
        </el-table-column>
        <el-table-column prop="order_count" :label="$t('customer.orderCount')" width="80" />
        <el-table-column prop="last_purchase" :label="$t('customer.lastPurchase')" width="160">
          <template #default="{ row }">{{ formatDateTime(row.last_purchase) }}</template>
        </el-table-column>
        <el-table-column :label="$t('common.actions')" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">{{ $t('button.edit') }}</el-button>
            <el-button size="small" type="success" @click="handleAddPoints(row)">{{ $t('customer.addPoints') }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadCustomers"
          @current-change="loadCustomers"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item :label="$t('customer.type')" prop="customer_type">
          <el-radio-group v-model="form.customer_type">
            <el-radio value="individual">{{ $t('customer.individual') }}</el-radio>
            <el-radio value="business">{{ $t('customer.business') }}</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item :label="$t('customer.name')" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item :label="$t('customer.phone')" prop="phone">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item :label="$t('customer.email')">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item :label="$t('customer.address')">
          <el-input v-model="form.address" />
        </el-form-item>
        <el-form-item :label="$t('customer.memberLevel')">
          <el-select v-model="form.member_level" style="width: 100%">
            <el-option :label="$t('customer.regular')" value="regular" />
            <el-option :label="$t('customer.silver')" value="silver" />
            <el-option :label="$t('customer.gold')" value="gold" />
            <el-option :label="$t('customer.diamond')" value="diamond" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('customer.birthday')">
          <el-date-picker v-model="form.birthday" type="date" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" @click="handleSubmit">{{ $t('common.save') }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import { customersAPI } from '@/api'
import { formatDateTime } from '@/utils/format'

const { t } = useI18n()

const customers = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const dialogVisible = ref(false)
const dialogTitle = ref(t('customer.addCustomer'))
const formRef = ref(null)

const searchForm = reactive({
  member_level: ''
})

const form = reactive({
  customer_type: 'individual',
  name: '',
  phone: '',
  email: '',
  address: '',
  member_level: 'regular',
  birthday: '',
  points: 0
})

const rules = {
  customer_type: [{ required: true, message: t('customer.typeRequired'), trigger: 'change' }],
  name: [{ required: true, message: t('customer.nameRequired'), trigger: 'blur' }],
  phone: [{ required: true, message: t('customer.phoneRequired'), trigger: 'blur' }]
}

const getMemberLevelType = (level) => {
  const map = { regular: 'info', silver: '', gold: 'warning', diamond: 'danger' }
  return map[level] || 'info'
}

const getMemberLevelText = (level) => {
  const map = { regular: t('customer.regular'), silver: t('customer.silver'), gold: t('customer.gold'), diamond: t('customer.diamond') }
  return map[level] || level
}

const loadCustomers = async () => {
  loading.value = true
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    
    // Only add filters if they have values
    if (searchForm.member_level) {
      params.member_level = searchForm.member_level
    }
    
    const res = await customersAPI.getAll(params)
    console.log('Customers API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the customers data correctly
    let customerItems = Array.isArray(data.customers) ? data.customers :
                        Array.isArray(data.items) ? data.items :
                        Array.isArray(data) ? data : []
    
    // Filter by member_level if specified
    if (searchForm.member_level) {
      customerItems = customerItems.filter(c => c.member_level === searchForm.member_level)
    }
    
    customers.value = customerItems
    total.value = data.total || data.totalCount || data.count || customerItems.length
  } catch (error) {
    console.error('Failed to load customers:', error)
    ElMessage.error(t('customer.loadFailed') + ': ' + (error.message || 'Unknown error'))
    customers.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadCustomers()
}

const handleReset = () => {
  searchForm.member_level = ''
  handleSearch()
}

const handleAdd = () => {
  dialogTitle.value = t('customer.addCustomer')
  Object.keys(form).forEach(key => {
    if (Array.isArray(form[key])) form[key] = []
    else if (key === 'customer_type') form[key] = 'individual'
    else if (key === 'member_level') form[key] = 'regular'
    else form[key] = ''
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogTitle.value = t('customer.editCustomer')
  Object.assign(form, row)
  dialogVisible.value = true
}

const handleAddPoints = async (row) => {
  try {
    const { value } = await ElMessageBox.prompt(t('customer.enterPoints'), t('customer.enterPointsTitle'), {
      confirmButtonText: t('common.confirm'),
      cancelButtonText: t('common.cancel'),
      inputPattern: /^\d+$/,
      inputErrorMessage: t('customer.enterNumber')
    })
    await customersAPI.addPoints(row._id, parseInt(value))
    ElMessage.success(t('customer.pointsAdded'))
    loadCustomers()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(t('customer.operateFailed'))
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      if (form._id) {
        await customersAPI.update(form._id, form)
        ElMessage.success(t('customer.updateSuccess'))
      } else {
        await customersAPI.create(form)
        ElMessage.success(t('customer.createSuccess'))
      }
      dialogVisible.value = false
      loadCustomers()
    } catch (error) {
      ElMessage.error(t('customer.operateFailed'))
    }
  })
}

onMounted(() => {
  loadCustomers()
})
</script>

<style scoped lang="scss">
.customer-management {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    h2 { margin: 0; }
  }
  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>
