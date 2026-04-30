<template>
  <div class="warehouse-management">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.warehouseManagement') }}</h2>
      <div class="page-actions">
        <el-button type="primary" @click="showDialog('create')">
          <el-icon><Plus /></el-icon> {{ $t('warehouse.addWarehouse') }}
        </el-button>
      </div>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item :label="$t('warehouse.city')">
          <el-select v-model="filters.city" :placeholder="$t('warehouse.allCities')" @change="loadData">
            <el-option :label="$t('warehouse.allCities')" value="" />
            <el-option v-for="city in cities" :key="city" :label="city" :value="city" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button @click="resetFilters">{{ $t('warehouse.reset') }}</el-button>
          <el-button type="primary" @click="loadData">{{ $t('warehouse.search') }}</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table :data="warehouses" v-loading="loading" stripe>
        <el-table-column prop="name" :label="$t('warehouse.name')" min-width="120" />
        <el-table-column prop="city" :label="$t('warehouse.city')" width="100" />
        <el-table-column prop="address" :label="$t('warehouse.address')" min-width="180" show-overflow-tooltip />
        <el-table-column prop="manager_name" :label="$t('warehouse.manager')" width="100" />
        <el-table-column prop="manager_phone" :label="$t('warehouse.phone')" width="130" />
        <el-table-column prop="capacity" :label="$t('warehouse.capacity')" width="100">
          <template #default="{ row }">
            {{ row.capacity ? `${row.capacity} ${$t('warehouse.capacityUnit')}` : '-' }}
          </template>
        </el-table-column>
        <el-table-column :label="$t('common.status')" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? $t('warehouse.active') : $t('warehouse.inactive') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column :label="$t('common.actions')" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDialog('edit', row)">{{ $t('button.edit') }}</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">{{ $t('button.delete') }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.limit"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" @close="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item :label="$t('warehouse.name')" prop="name">
          <el-input v-model="form.name" :placeholder="$t('warehouse.enterName')" />
        </el-form-item>
        <el-form-item :label="$t('warehouse.city')" prop="city">
          <el-input v-model="form.city" :placeholder="$t('warehouse.enterCity')" />
        </el-form-item>
        <el-form-item :label="$t('warehouse.address')" prop="address">
          <el-input v-model="form.address" :placeholder="$t('warehouse.enterAddress')" />
        </el-form-item>
        <el-form-item :label="$t('warehouse.manager')" prop="manager_name">
          <el-input v-model="form.manager_name" :placeholder="$t('warehouse.enterManager')" />
        </el-form-item>
        <el-form-item :label="$t('warehouse.phone')" prop="manager_phone">
          <el-input v-model="form.manager_phone" :placeholder="$t('warehouse.enterPhone')" />
        </el-form-item>
        <el-form-item :label="$t('warehouse.warehouseCapacity')">
          <el-input-number v-model="form.capacity" :min="0" :placeholder="$t('common.optional')" />
        </el-form-item>
        <el-form-item :label="$t('product.description')">
          <el-input v-model="form.description" type="textarea" :rows="3" :placeholder="$t('common.optional')" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ $t('button.cancel') }}</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">{{ $t('button.confirm') }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { warehouseAPI } from '@/api'

const { t } = useI18n()

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const formRef = ref(null)
const warehouses = ref([])
const cities = ref([])
const dialogMode = ref('create')
const currentWarehouse = ref(null)

const pagination = reactive({
  page: 1,
  limit: 20,
  total: 0
})

const filters = reactive({
  city: ''
})

const form = reactive({
  name: '',
  city: '',
  address: '',
  manager_name: '',
  manager_phone: '',
  capacity: null,
  description: ''
})

const rules = {
  name: [{ required: true, message: () => t('warehouse.enterName'), trigger: 'blur' }],
  city: [{ required: true, message: () => t('warehouse.enterCity'), trigger: 'blur' }],
  address: [{ required: true, message: () => t('warehouse.enterAddress'), trigger: 'blur' }]
}

const dialogTitle = computed(() => dialogMode.value === 'create' ? t('warehouse.addWarehouse') : t('warehouse.editWarehouse'))

const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      limit: pagination.limit
    }
    if (filters.city) {
      params.city = filters.city
    }
    
    const res = await warehouseAPI.getAll(params)
    console.log('Warehouses API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the warehouses data correctly
    warehouses.value = Array.isArray(data.warehouses) ? data.warehouses :
                      Array.isArray(data.items) ? data.items :
                      Array.isArray(data) ? data : []
    pagination.total = data.total || data.totalCount || data.count || warehouses.value.length
  } catch (error) {
    console.error('Failed to load warehouses:', error)
    ElMessage.error(t('warehouse.loadFailed') + ': ' + (error.message || ''))
    warehouses.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

const loadCities = async () => {
  try {
    const res = await warehouseAPI.getCities()
    console.log('Cities API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Cities API returns an array or object with cities property
    if (Array.isArray(data.cities)) {
      cities.value = data.cities
    } else if (Array.isArray(data)) {
      cities.value = data
    } else if (data && typeof data === 'object') {
      // Try to extract cities from any available property
      const keys = Object.keys(data)
      for (const key of keys) {
        if (Array.isArray(data[key])) {
          cities.value = data[key]
          break
        }
      }
      cities.value = cities.value || []
    } else {
      cities.value = []
    }
    
    console.log('Loaded cities:', cities.value)
  } catch (error) {
    console.error('Failed to load cities:', error)
    ElMessage.error(t('warehouse.loadCitiesFailed') + ': ' + (error.message || ''))
    cities.value = []
  }
}

const showDialog = (mode, row = null) => {
  dialogMode.value = mode
  if (mode === 'edit' && row) {
    currentWarehouse.value = row
    Object.assign(form, {
      name: row.name,
      city: row.city,
      address: row.address,
      manager_name: row.manager_name || '',
      manager_phone: row.manager_phone || '',
      capacity: row.capacity,
      description: row.description || ''
    })
  }
  dialogVisible.value = true
}

const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(form, {
    name: '',
    city: '',
    address: '',
    manager_name: '',
    manager_phone: '',
    capacity: null,
    description: ''
  })
  currentWarehouse.value = null
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitting.value = true
    try {
      if (dialogMode.value === 'create') {
        await warehouseAPI.create(form)
        ElMessage.success(t('warehouse.createSuccess'))
      } else {
        await warehouseAPI.update(currentWarehouse.value._id, form)
        ElMessage.success(t('warehouse.updateSuccess'))
      }
      dialogVisible.value = false
      loadData()
      loadCities()
    } catch (error) {
      console.error('Failed to submit:', error)
    } finally {
      submitting.value = false
    }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(t('warehouse.confirmDelete'), t('common.info'), {
      confirmButtonText: t('button.confirm'),
      cancelButtonText: t('button.cancel'),
      type: 'warning'
    })
    await warehouseAPI.delete(row._id)
    ElMessage.success(t('warehouse.deleteSuccess'))
    loadData()
    loadCities()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete:', error)
    }
  }
}

const resetFilters = () => {
  filters.city = ''
  loadData()
}

onMounted(() => {
  loadData()
  loadCities()
})
</script>

<style scoped lang="scss">
.warehouse-management {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--spacing-lg);
  }

  .filter-card {
    margin-bottom: var(--spacing-lg);
  }

  .pagination {
    margin-top: var(--spacing-lg);
    display: flex;
    justify-content: flex-end;
  }
}
</style>
