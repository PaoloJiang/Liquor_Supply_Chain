<template>
  <div class="user-management">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.userManagement') }}</h2>
      <div class="page-actions">
        <el-button type="primary" @click="handleAdd" v-if="hasPermission('users', 'create')">
          <el-icon><Plus /></el-icon> {{ $t('user.addUser') }}
        </el-button>
      </div>
    </div>

    <el-card class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item :label="$t('user.search')">
          <el-input v-model="filters.search" :placeholder="$t('user.searchPlaceholder')" clearable @clear="handleFilterChange" />
        </el-form-item>
        <el-form-item :label="$t('user.role')">
          <el-select v-model="filters.role" :placeholder="$t('user.allRoles')" clearable @change="handleFilterChange">
            <el-option v-for="role in roles" :key="role.name" :label="role.description" :value="role.name" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('user.status')">
          <el-select v-model="filters.is_active" :placeholder="$t('user.allStatus')" clearable @change="handleFilterChange">
            <el-option :label="$t('user.enabled')" :value="true" />
            <el-option :label="$t('user.disabled')" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleFilterChange">{{ $t('user.query') }}</el-button>
          <el-button @click="handleReset">{{ $t('sales.reset') }}</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <el-table :data="users" v-loading="loading" stripe>
        <el-table-column prop="username" :label="$t('user.username')" width="120" sortable />
        <el-table-column prop="full_name" :label="$t('user.fullName')" width="100" />
        <el-table-column prop="email" :label="$t('user.email')" width="180" />
        <el-table-column prop="employee_id" :label="$t('user.employeeId')" width="100" />
        <el-table-column prop="department" :label="$t('user.department')" width="100" />
        <el-table-column prop="role" :label="$t('user.role')" width="100">
          <template #default="{ row }">
            <el-tag :type="getRoleTagType(row.role)" size="small">
              {{ getRoleLabel(row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="phone" :label="$t('user.phone')" width="120" />
        <el-table-column prop="is_active" :label="$t('user.status')" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? $t('user.enabled') : $t('user.disabled') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="last_login" :label="$t('user.lastLogin')" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.last_login) }}
          </template>
        </el-table-column>
        <el-table-column :label="$t('common.actions')" width="280" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row)" v-if="hasPermission('users', 'view')">{{ $t('button.view') }}</el-button>
            <el-button size="small" @click="handleEdit(row)" v-if="hasPermission('users', 'update')">{{ $t('button.edit') }}</el-button>
            <el-button size="small" type="warning" @click="handleResetPwd(row)" v-if="hasPermission('users', 'update')">{{ $t('button.resetPwd') }}</el-button>
            <el-button size="small" :type="row.is_active ? 'danger' : 'success'" @click="handleToggleStatus(row)" v-if="hasPermission('users', 'update') && row.role !== 'admin'">
              {{ row.is_active ? $t('user.disabled') : $t('user.enabled') }}
            </el-button>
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
          @size-change="loadUsers"
          @current-change="loadUsers"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item :label="$t('user.username')" prop="username" v-if="!isEditMode">
          <el-input v-model="form.username" :placeholder="$t('user.enterUsername')" />
        </el-form-item>
        <el-form-item :label="$t('system.password')" prop="password" v-if="!isEditMode">
          <el-input v-model="form.password" type="password" :placeholder="$t('user.enterPassword')" show-password />
        </el-form-item>
        <el-form-item :label="$t('user.fullName')" prop="full_name">
          <el-input v-model="form.full_name" :placeholder="$t('user.enterFullName')" />
        </el-form-item>
        <el-form-item :label="$t('user.email')" prop="email">
          <el-input v-model="form.email" :placeholder="$t('user.enterEmail')" />
        </el-form-item>
        <el-form-item :label="$t('user.employeeId')" prop="employee_id">
          <el-input v-model="form.employee_id" :placeholder="$t('user.enterEmployeeId')" />
        </el-form-item>
        <el-form-item :label="$t('user.department')" prop="department">
          <el-input v-model="form.department" :placeholder="$t('user.enterDepartment')" />
        </el-form-item>
        <el-form-item :label="$t('user.phone')" prop="phone">
          <el-input v-model="form.phone" :placeholder="$t('user.enterPhone')" />
        </el-form-item>
        <el-form-item :label="$t('user.role')" prop="role">
          <el-select v-model="form.role" :placeholder="$t('user.selectRole')">
            <el-option v-for="role in roles" :key="role.name" :label="role.description" :value="role.name" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">{{ $t('common.confirm') }}</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" :title="$t('user.userDetails')" width="600px">
      <el-descriptions :column="2" border v-if="currentUser">
        <el-descriptions-item :label="$t('user.username')">{{ currentUser.username }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.fullName')">{{ currentUser.full_name }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.email')">{{ currentUser.email }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.employeeId')">{{ currentUser.employee_id }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.department')">{{ currentUser.department }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.phone')">{{ currentUser.phone }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.role')">{{ getRoleLabel(currentUser.role) }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.status')">
          <el-tag :type="currentUser.is_active ? 'success' : 'info'">
            {{ currentUser.is_active ? $t('user.enabled') : $t('user.disabled') }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item :label="$t('user.loginCount')">{{ currentUser.login_count }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.lastLogin')">{{ formatDateTime(currentUser.last_login) }}</el-descriptions-item>
        <el-descriptions-item :label="$t('user.createdAt')" :span="2">{{ formatDateTime(currentUser.created_at) }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <el-dialog v-model="resetPwdVisible" :title="$t('user.resetPassword')" width="400px">
      <el-form ref="resetPwdFormRef" :model="resetPwdForm" :rules="resetPwdRules" label-width="80px">
        <el-form-item :label="$t('user.newPassword')" prop="new_password">
          <el-input v-model="resetPwdForm.new_password" type="password" :placeholder="$t('user.enterNewPassword')" show-password />
        </el-form-item>
        <el-form-item :label="$t('user.confirmPassword')" prop="confirm_password">
          <el-input v-model="resetPwdForm.confirm_password" type="password" :placeholder="$t('user.confirmPassword')" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resetPwdVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" @click="handleResetPwdSubmit" :loading="submitLoading">{{ $t('common.confirm') }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useI18n } from 'vue-i18n'
import { usersAPI } from '@/api'
import { formatDateTime } from '@/utils/format'
import { useAuthStore } from '@/stores/auth'

const { t } = useI18n()
const authStore = useAuthStore()

const hasPermission = (resource, permission) => {
  return authStore.hasPermission(resource, permission)
}

const users = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const roles = ref([])

const filters = reactive({
  search: '',
  role: '',
  is_active: null
})

const dialogVisible = ref(false)
const detailVisible = ref(false)
const resetPwdVisible = ref(false)
const isEditMode = ref(false)
const submitLoading = ref(false)
const currentUser = ref(null)
const formRef = ref(null)
const resetPwdFormRef = ref(null)
const resetPwdTargetUser = ref(null)

const form = reactive({
  username: '',
  password: '',
  full_name: '',
  email: '',
  phone: '',
  department: '',
  employee_id: '',
  role: 'staff'
})

const formRules = {
  username: [{ required: true, message: () => t('user.enterUsername'), trigger: 'blur' }],
  password: [{ required: true, message: () => t('user.enterPassword'), trigger: 'blur' }, { min: 6, message: () => t('user.passwordMinLength'), trigger: 'blur' }],
  role: [{ required: true, message: () => t('user.selectRole'), trigger: 'change' }]
}

const resetPwdForm = reactive({
  new_password: '',
  confirm_password: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== resetPwdForm.new_password) {
    callback(new Error(t('user.passwordMismatch')))
  } else {
    callback()
  }
}

const resetPwdRules = {
  new_password: [{ required: true, message: () => t('user.enterNewPassword'), trigger: 'blur' }, { min: 6, message: () => t('user.passwordMinLength'), trigger: 'blur' }],
  confirm_password: [{ required: true, message: () => t('user.confirmPassword'), trigger: 'blur' }, { validator: validateConfirmPassword, trigger: 'blur' }]
}

const dialogTitle = ref('')

const getRoleLabel = (role) => {
  const roleObj = roles.value.find(r => r.name === role)
  return roleObj ? roleObj.description : role
}

const getRoleTagType = (role) => {
  const typeMap = { admin: 'danger', operator: 'warning', staff: 'primary', readonly: 'info' }
  return typeMap[role] || 'info'
}

const loadUsers = async () => {
  loading.value = true
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      search: filters.search || undefined,
      role: filters.role || undefined,
      is_active: filters.is_active !== null ? filters.is_active : undefined
    }
    const res = await usersAPI.getAll(params)
    console.log('Users API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the users data correctly
    users.value = Array.isArray(data.users) ? data.users :
                 Array.isArray(data.items) ? data.items :
                 Array.isArray(data) ? data : []
    total.value = data.total || data.totalCount || data.count || users.value.length
  } catch (error) {
    console.error('Failed to load users:', error)
    ElMessage.error(t('user.loadFailed') + (error.message ? ': ' + error.message : ''))
    users.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const loadRoles = async () => {
  try {
    const res = await usersAPI.getRoles()
    console.log('Roles API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the roles data correctly
    roles.value = Array.isArray(data.roles) ? data.roles :
                 Array.isArray(data.items) ? data.items :
                 Array.isArray(data) ? data : []
    
    // Use default roles if none loaded
    if (roles.value.length === 0) {
      roles.value = [
        { name: 'admin', description: t('role.admin') },
        { name: 'operator', description: t('role.operator') },
        { name: 'staff', description: t('role.staff') },
        { name: 'readonly', description: t('role.readonly') }
      ]
    }
  } catch (error) {
    console.error('Failed to load roles:', error)
    roles.value = [
      { name: 'admin', description: t('role.admin') },
      { name: 'operator', description: t('role.operator') },
      { name: 'staff', description: t('role.staff') },
      { name: 'readonly', description: t('role.readonly') }
    ]
  }
}

const handleFilterChange = () => {
  currentPage.value = 1
  loadUsers()
}

const handleReset = () => {
  filters.search = ''
  filters.role = ''
  filters.is_active = null
  handleFilterChange()
}

const handleAdd = () => {
  isEditMode.value = false
  dialogTitle.value = t('user.addUser')
  Object.keys(form).forEach(key => {
    if (key === 'is_active') form[key] = true
    else if (key === 'role') form[key] = 'staff'
    else form[key] = ''
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEditMode.value = true
  dialogTitle.value = t('user.editUser')
  Object.assign(form, {
    username: row.username,
    full_name: row.full_name || '',
    email: row.email || '',
    phone: row.phone || '',
    department: row.department || '',
    employee_id: row.employee_id || '',
    role: row.role,
    password: ''
  })
  currentUser.value = row
  dialogVisible.value = true
}

const handleView = async (row) => {
  try {
    const res = await usersAPI.getById(row._id)
    currentUser.value = res
    detailVisible.value = true
  } catch (error) {
    ElMessage.error(t('user.userDetailFailed'))
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        if (isEditMode.value) {
          await usersAPI.update(currentUser.value._id, form)
          ElMessage.success(t('user.updateSuccess'))
        } else {
          await usersAPI.create(form)
          ElMessage.success(t('user.createSuccess'))
        }
        dialogVisible.value = false
        loadUsers()
      } catch (error) {
        ElMessage.error(error.message || t('common.operationFailed'))
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`${t('user.confirmDelete')}"${row.username}"${t('user.questionMark')}`, t('common.prompt'), { type: 'warning' })
    await usersAPI.delete(row._id)
    ElMessage.success(t('user.deleteSuccess'))
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || t('common.deleteFailed'))
    }
  }
}

const handleResetPwd = (row) => {
  resetPwdTargetUser.value = row
  resetPwdForm.new_password = ''
  resetPwdForm.confirm_password = ''
  resetPwdVisible.value = true
}

const handleResetPwdSubmit = async () => {
  if (!resetPwdFormRef.value) return
  await resetPwdFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await usersAPI.resetPassword(resetPwdTargetUser.value._id, { new_password: resetPwdForm.new_password })
        ElMessage.success(t('user.resetPwdSuccess'))
        resetPwdVisible.value = false
      } catch (error) {
        ElMessage.error(error.message || t('user.resetPwdFailed'))
      } finally {
        submitLoading.value = false
      }
    }
  })
}

const handleToggleStatus = async (row) => {
  try {
    const action = row.is_active ? t('user.disable') : t('user.enable')
    await ElMessageBox.confirm(`${t('user.confirmToggleStatus')}"${row.username}"${t('user.questionMark')}`, t('common.prompt'), { type: 'warning' })
    await usersAPI.toggleStatus(row._id)
    ElMessage.success(`${action}${t('common.success')}`)
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || t('common.operationFailed'))
    }
  }
}

onMounted(() => {
  loadUsers()
  loadRoles()
})
</script>

<style scoped lang="scss">
.user-management {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;

    h2 { margin: 0; }
  }

  .filter-card { margin-bottom: 16px; }

  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>
