<template>
  <div class="activity-logs">
    <div class="page-header">
      <h2 class="page-title">{{ $t('activityLogs.title') }}</h2>
    </div>

    <el-card>
      <el-form :inline="true" :model="searchForm">
        <el-form-item :label="$t('activityLogs.actionType')">
          <el-select v-model="searchForm.action" :placeholder="$t('activityLogs.allTypes')">
            <el-option :label="$t('activityLogs.allTypes')" value="" />
            <el-option :label="$t('activityLogs.actionCreate')" value="create" />
            <el-option :label="$t('activityLogs.actionUpdate')" value="update" />
            <el-option :label="$t('activityLogs.actionDelete')" value="delete" />
            <el-option :label="$t('activityLogs.actionLogin')" value="login" />
            <el-option :label="$t('activityLogs.actionLogout')" value="logout" />
            <el-option :label="$t('activityLogs.actionImport')" value="import" />
            <el-option :label="$t('activityLogs.actionExport')" value="export" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('activityLogs.resourceType')">
          <el-select v-model="searchForm.resource_type" :placeholder="$t('activityLogs.allResources')">
            <el-option :label="$t('activityLogs.allResources')" value="" />
            <el-option :label="$t('activityLogs.resourceUser')" value="user" />
            <el-option :label="$t('activityLogs.resourceProduct')" value="product" />
            <el-option :label="$t('activityLogs.resourceInventory')" value="inventory" />
            <el-option :label="$t('activityLogs.resourceSale')" value="sale" />
            <el-option :label="$t('activityLogs.resourceForecast')" value="forecast" />
            <el-option :label="$t('activityLogs.resourceSupplier')" value="supplier" />
            <el-option :label="$t('activityLogs.resourceCustomer')" value="customer" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('activityLogs.dateRange')">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            :range-separator="$t('common.to')"
            :start-placeholder="$t('common.startDate')"
            :end-placeholder="$t('common.endDate')"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">{{ $t('activityLogs.search') }}</el-button>
          <el-button @click="handleReset">{{ $t('activityLogs.reset') }}</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="logs" v-loading="loading" stripe>
        <el-table-column prop="username" :label="$t('activityLogs.username')" width="120" />
        <el-table-column prop="action" :label="$t('activityLogs.action')" width="100">
          <template #default="{ row }">
            <el-tag :type="getActionType(row.action)" size="small">
              {{ getActionText(row.action) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="resource_type" :label="$t('activityLogs.resourceType')" width="100">
          <template #default="{ row }">
            {{ getResourceText(row.resource_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="resource_id" :label="$t('activityLogs.resourceId')" width="200">
          <template #default="{ row }">
            <span class="muted-text">{{ row.resource_id || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="details" :label="$t('activityLogs.details')" min-width="200">
          <template #default="{ row }">
            <span v-if="row.details && Object.keys(row.details).length">
              {{ JSON.stringify(row.details) }}
            </span>
            <span v-else style="color: #c0c4cc">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="ip_address" :label="$t('activityLogs.ipAddress')" width="140">
          <template #default="{ row }">
            <span class="muted-text">{{ row.ip_address || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" :label="$t('activityLogs.time')" width="160">
          <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadLogs"
          @current-change="loadLogs"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { activityLogsAPI } from '@/api'
import { formatDateTime } from '@/utils/format'

const { t } = useI18n()

const logs = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const dateRange = ref([])

const searchForm = reactive({
  action: '',
  resource_type: ''
})

const getActionType = (action) => {
  const map = {
    create: 'success',
    update: 'warning',
    delete: 'danger',
    login: 'primary',
    logout: 'info',
    import: 'success',
    export: 'primary'
  }
  return map[action] || ''
}

const getActionText = (action) => {
  const map = {
    create: t('activityLogs.actionCreate'),
    update: t('activityLogs.actionUpdate'),
    delete: t('activityLogs.actionDelete'),
    login: t('activityLogs.actionLogin'),
    logout: t('activityLogs.actionLogout'),
    import: t('activityLogs.actionImport'),
    export: t('activityLogs.actionExport'),
    view: t('activityLogs.actionView'),
    approve: t('activityLogs.actionApprove'),
    reject: t('activityLogs.actionReject')
  }
  return map[action] || action
}

const getResourceText = (type) => {
  const map = {
    user: t('activityLogs.resourceUser'),
    product: t('activityLogs.resourceProduct'),
    inventory: t('activityLogs.resourceInventory'),
    sale: t('activityLogs.resourceSale'),
    forecast: t('activityLogs.resourceForecast'),
    supplier: t('activityLogs.resourceSupplier'),
    customer: t('activityLogs.resourceCustomer')
  }
  return map[type] || type
}

const loadLogs = async () => {
  loading.value = true
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      ...searchForm
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0].toISOString()
      params.end_date = dateRange.value[1].toISOString()
    }
    const res = await activityLogsAPI.getAll(params)
    console.log('Activity logs API response:', res)
    const data = res.data || res
    logs.value = data.logs || data.items || []
    total.value = data.total || 0
  } catch (error) {
    console.error('Failed to load logs:', error)
    ElMessage.error(t('activityLogs.loadFailed'))
    logs.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadLogs()
}

const handleReset = () => {
  searchForm.action = ''
  searchForm.resource_type = ''
  dateRange.value = []
  handleSearch()
}

onMounted(() => {
  loadLogs()
})
</script>

<style scoped lang="scss">
.activity-logs {
  .page-header {
    margin-bottom: 20px;
    h2 { margin: 0; }
  }
  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
  .muted-text {
    color: var(--text-secondary);
    font-size: 12px;
  }
}
</style>
