<template>
  <div class="profile-page">
    <div class="page-header">
      <h2 class="page-title">{{ t('profile.title') }}</h2>
      <p class="page-desc">{{ t('profile.desc') }}</p>
    </div>

    <el-row :gutter="24">
      <el-col :xs="24" :lg="8">
        <el-card class="profile-card avatar-card">
          <div class="avatar-section">
            <div class="avatar-wrapper">
              <el-avatar :size="120" :src="userInfo.avatar" class="user-avatar">
                {{ userInfo.username?.[0]?.toUpperCase() || 'U' }}
              </el-avatar>
              <el-upload
                class="avatar-upload"
                action="#"
                :show-file-list="false"
                :before-upload="beforeAvatarUpload"
              >
                <el-button size="small" type="primary" circle>
                  <el-icon><Camera /></el-icon>
                </el-button>
              </el-upload>
            </div>
            <h3 class="username">{{ userInfo.username || t('profile.admin') }}</h3>
            <el-tag :type="getRoleTagType(userInfo.role)" size="large">
              {{ getRoleLabel(userInfo.role) }}
            </el-tag>
          </div>

          <el-divider />

          <div class="user-stats">
            <div class="stat-item">
              <div class="stat-value">{{ userInfo.login_count || 0 }}</div>
              <div class="stat-label">{{ t('profile.loginCount') }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ formatDate(userInfo.created_at) }}</div>
              <div class="stat-label">{{ t('profile.registerDate') }}</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="16">
        <el-card class="profile-card">
          <el-tabs v-model="activeTab" class="profile-tabs">
            <el-tab-pane :label="t('profile.basicInfo')" name="basic">
              <template #label>
                <span class="tab-label">
                  <el-icon><User /></el-icon>
                  {{ t('profile.basicInfo') }}
                </span>
              </template>

              <el-form
                :model="profileForm"
                :rules="profileRules"
                ref="profileFormRef"
                label-width="100px"
                class="profile-form"
              >
                <el-form-item :label="t('profile.username')" prop="username">
                  <el-input v-model="profileForm.username" :placeholder="t('profile.enterUsername')" />
                </el-form-item>

                <el-form-item :label="t('profile.email')" prop="email">
                  <el-input v-model="profileForm.email" :placeholder="t('profile.enterEmail')">
                    <template #append>
                      <el-button v-if="!userInfo.email_verified" @click="sendVerifyEmail">
                        {{ t('profile.verify') }}
                      </el-button>
                      <el-tag v-else type="success" size="small">{{ t('profile.verified') }}</el-tag>
                    </template>
                  </el-input>
                </el-form-item>

                <el-form-item :label="t('profile.phone')" prop="phone">
                  <el-input v-model="profileForm.phone" :placeholder="t('profile.enterPhone')" />
                </el-form-item>

                <el-form-item :label="t('profile.department')" prop="department">
                  <el-input v-model="profileForm.department" :placeholder="t('profile.enterDepartment')" />
                </el-form-item>

                <el-form-item :label="t('profile.employeeId')" prop="employee_id">
                  <el-input v-model="profileForm.employee_id" :placeholder="t('profile.enterEmployeeId')" />
                </el-form-item>

                <el-form-item :label="t('profile.bio')">
                  <el-input
                    v-model="profileForm.bio"
                    type="textarea"
                    :rows="3"
                    :placeholder="t('profile.enterBio')"
                    maxlength="200"
                    show-word-limit
                  />
                </el-form-item>

                <el-form-item>
                  <el-button type="primary" :loading="saving" @click="saveProfile">
                    <el-icon v-if="!saving"><Check /></el-icon>
                    {{ t('profile.saveChanges') }}
                  </el-button>
                  <el-button @click="resetForm">{{ t('common.reset') }}</el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <el-tab-pane :label="t('profile.changePassword')" name="password">
              <template #label>
                <span class="tab-label">
                  <el-icon><Lock /></el-icon>
                  {{ t('profile.changePassword') }}
                </span>
              </template>

              <el-form
                :model="passwordForm"
                :rules="passwordRules"
                ref="passwordFormRef"
                label-width="100px"
                class="profile-form"
              >
                <el-form-item :label="t('profile.currentPassword')" prop="currentPassword">
                  <el-input
                    v-model="passwordForm.currentPassword"
                    type="password"
                    :placeholder="t('profile.enterCurrentPassword')"
                    show-password
                  />
                </el-form-item>

                <el-form-item :label="t('profile.newPassword')" prop="newPassword">
                  <el-input
                    v-model="passwordForm.newPassword"
                    type="password"
                    :placeholder="t('profile.enterNewPassword')"
                    show-password
                  />
                  <div class="password-strength">
                    <span>{{ t('profile.passwordStrength') }}:</span>
                    <el-progress
                      :percentage="passwordStrength"
                      :status="getPasswordStrengthStatus()"
                      :stroke-width="8"
                      style="width: 200px; display: inline-block;"
                    />
                  </div>
                </el-form-item>

                <el-form-item :label="t('profile.confirmPassword')" prop="confirmPassword">
                  <el-input
                    v-model="passwordForm.confirmPassword"
                    type="password"
                    :placeholder="t('profile.confirmNewPassword')"
                    show-password
                  />
                </el-form-item>

                <el-form-item>
                  <el-button type="primary" :loading="changingPassword" @click="changePassword">
                    <el-icon v-if="!changingPassword"><Key /></el-icon>
                    {{ t('profile.changePassword') }}
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <el-tab-pane :label="t('profile.roleSwitch')" name="roles">
              <template #label>
                <span class="tab-label">
                  <el-icon><Key /></el-icon>
                  {{ t('profile.roleSwitch') }}
                </span>
              </template>

              <div class="role-switch-section">
                <el-alert
                  type="info"
                  :closable="false"
                  show-icon
                >
                  <template #title>
                    <strong>{{ t('profile.roleSimFeature') }}</strong>
                  </template>
                  <template #default>
                    {{ t('profile.roleSimDesc') }}
                  </template>
                </el-alert>

                <div class="current-role">
                  <span class="label">{{ t('profile.currentRole') }}:</span>
                  <el-tag :type="getRoleTagType(userInfo.role)" size="large">
                    {{ getRoleLabel(userInfo.role) }}
                  </el-tag>
                </div>

                <div class="role-grid">
                  <el-card
                    v-for="role in availableRoles"
                    :key="role.value"
                    class="role-card"
                    :class="{ 'is-active': role.value === userInfo.role }"
                    @click="switchRole(role.value)"
                  >
                    <div class="role-icon">
                      <el-icon :size="32"><component :is="role.icon" /></el-icon>
                    </div>
                    <div class="role-name">{{ role.label }}</div>
                    <div class="role-desc">{{ role.description }}</div>
                    <el-tag v-if="role.value === userInfo.role" type="success" size="small" class="active-tag">
                      {{ t('profile.current') }}
                    </el-tag>
                  </el-card>
                </div>

                <div class="role-permissions">
                  <h4>{{ t('profile.currentPermissions') }}</h4>
                  <el-tag
                    v-for="perm in currentPermissions"
                    :key="perm"
                    size="small"
                    class="permission-tag"
                  >
                    {{ perm }}
                  </el-tag>
                </div>
              </div>
            </el-tab-pane>

            <el-tab-pane :label="t('profile.loginHistory')" name="history">
              <template #label>
                <span class="tab-label">
                  <el-icon><Clock /></el-icon>
                  {{ t('profile.loginHistory') }}
                </span>
              </template>

              <el-table :data="loginHistory" stripe style="width: 100%">
                <el-table-column prop="login_time" :label="t('profile.loginTime')" width="180">
                  <template #default="{ row }">
                    {{ formatDateTime(row.login_time) }}
                  </template>
                </el-table-column>
                <el-table-column prop="ip_address" :label="t('profile.ipAddress')" width="150" />
                <el-table-column prop="device" :label="t('profile.device')" min-width="150" />
                <el-table-column prop="location" :label="t('profile.loginLocation')" min-width="150" />
                <el-table-column prop="status" :label="t('common.status')" width="100" align="center">
                  <template #default="{ row }">
                    <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
                      {{ row.status === 'success' ? t('profile.success') : t('profile.failed') }}
                    </el-tag>
                  </template>
                </el-table-column>
              </el-table>

              <div class="pagination-wrapper">
                <el-pagination
                  v-model:current-page="currentPage"
                  :page-size="pageSize"
                  :total="totalLoginHistory"
                  layout="prev, pager, next"
                  @current-change="loadLoginHistory"
                />
              </div>
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import {
  User,
  Lock,
  Clock,
  Camera,
  Check,
  Key,
  UserFilled,
  Setting,
  Document,
  View
} from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const { t } = useI18n()

const authStore = useAuthStore()

const activeTab = ref('basic')
const saving = ref(false)
const changingPassword = ref(false)
const profileFormRef = ref(null)
const passwordFormRef = ref(null)

const userInfo = computed(() => authStore.user || {})

const profileForm = reactive({
  username: '',
  email: '',
  phone: '',
  department: '',
  employee_id: '',
  bio: ''
})

const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const profileRules = {
  username: [
    { required: true, message: t('profile.enterUsername'), trigger: 'blur' },
    { min: 3, max: 20, message: t('profile.usernameLength'), trigger: 'blur' }
  ],
  email: [
    { required: true, message: t('profile.enterEmail'), trigger: 'blur' },
    { type: 'email', message: t('profile.emailFormat'), trigger: 'blur' }
  ]
}

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.newPassword) {
    callback(new Error(t('profile.passwordMismatch')))
  } else {
    callback()
  }
}

const passwordRules = {
  currentPassword: [
    { required: true, message: t('profile.enterCurrentPassword'), trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: t('profile.enterNewPassword'), trigger: 'blur' },
    { min: 8, message: t('profile.passwordMinLength'), trigger: 'blur' },
    {
      pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
      message: t('profile.passwordPattern'),
      trigger: 'blur'
    }
  ],
  confirmPassword: [
    { required: true, message: t('profile.confirmPassword'), trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const loginHistory = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const totalLoginHistory = ref(0)

const passwordStrength = computed(() => {
  const pwd = passwordForm.newPassword
  if (!pwd) return 0

  let strength = 0
  if (pwd.length >= 8) strength += 25
  if (pwd.length >= 12) strength += 25
  if (/[a-z]/.test(pwd)) strength += 15
  if (/[A-Z]/.test(pwd)) strength += 15
  if (/\d/.test(pwd)) strength += 10
  if (/[^a-zA-Z0-9]/.test(pwd)) strength += 10

  return Math.min(strength, 100)
})

const getRoleLabel = (role) => {
  const labels = {
    admin: t('profile.roleAdmin'),
    operator: t('profile.roleOperator'),
    staff: t('profile.roleStaff'),
    readonly: t('profile.roleReadonly')
  }
  return labels[role] || role
}

const getRoleTagType = (role) => {
  const types = {
    admin: 'danger',
    operator: 'warning',
    staff: 'primary',
    readonly: 'info'
  }
  return types[role] || 'info'
}

const availableRoles = [
  {
    value: 'admin',
    label: t('profile.roleAdmin'),
    description: t('profile.roleAdminDesc'),
    icon: 'UserFilled'
  },
  {
    value: 'operator',
    label: t('profile.roleOperator'),
    description: t('profile.roleOperatorDesc'),
    icon: 'Setting'
  },
  {
    value: 'staff',
    label: t('profile.roleStaff'),
    description: t('profile.roleStaffDesc'),
    icon: 'Document'
  },
  {
    value: 'readonly',
    label: t('profile.roleReadonly'),
    description: t('profile.roleReadonlyDesc'),
    icon: 'View'
  }
]

const ROLE_PERMISSIONS = {
  admin: [t('profile.permUserMgmt'), t('profile.permProductMgmt'), t('profile.permInventoryMgmt'), t('profile.permSalesMgmt'), t('profile.permPurchaseMgmt'), t('profile.permWarehouseMgmt'), t('profile.permReports'), t('profile.permSettings'), t('profile.permMLModels'), t('profile.permDataImport')],
  operator: [t('profile.permProductMgmt'), t('profile.permInventoryMgmt'), t('profile.permSalesMgmt'), t('profile.permPurchaseMgmt'), t('profile.permWarehouseMgmt'), t('profile.permReports'), t('profile.permDataImport')],
  staff: [t('profile.permProductView'), t('profile.permInventoryOps'), t('profile.permSalesEntry'), t('profile.permReports')],
  readonly: [t('profile.permProductView'), t('profile.permInventoryView'), t('profile.permSalesView'), t('profile.permReports')]
}

const currentPermissions = computed(() => {
  const role = userInfo.value.role || 'readonly'
  return ROLE_PERMISSIONS[role] || []
})

const switchRole = (role) => {
  const updatedUser = {
    ...userInfo.value,
    role: role
  }
  authStore.setUser(updatedUser)
  ElMessage.success(t('profile.roleSwitched', { role: getRoleLabel(role) }))
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const getPasswordStrengthStatus = () => {
  if (passwordStrength.value < 40) return 'exception'
  if (passwordStrength.value < 70) return 'warning'
  return 'success'
}

const beforeAvatarUpload = (file) => {
  const isJPG = file.type === 'image/jpeg' || file.type === 'image/png'
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isJPG) {
    ElMessage.error(t('profile.avatarFormatError'))
    return false
  }
  if (!isLt2M) {
    ElMessage.error(t('profile.avatarSizeError'))
    return false
  }
  ElMessage.success(t('profile.avatarUploadDeveloping'))
  return false
}

const sendVerifyEmail = () => {
  ElMessage.success(t('profile.verifyEmailSent'))
}

const saveProfile = async () => {
  if (!profileFormRef.value) return

  await profileFormRef.value.validate(async (valid) => {
    if (valid) {
      saving.value = true
      try {
        await new Promise(resolve => setTimeout(resolve, 1000))
        ElMessage.success(t('profile.profileSaved'))
      } catch (error) {
        ElMessage.error(t('profile.saveFailed'))
      } finally {
        saving.value = false
      }
    }
  })
}

const resetForm = () => {
  profileForm.username = userInfo.value.username || ''
  profileForm.email = userInfo.value.email || ''
  profileForm.phone = userInfo.value.phone || ''
  profileForm.department = userInfo.value.department || ''
  profileForm.employee_id = userInfo.value.employee_id || ''
  profileForm.bio = ''
}

const changePassword = async () => {
  if (!passwordFormRef.value) return

  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      changingPassword.value = true
      try {
        await new Promise(resolve => setTimeout(resolve, 1000))
        ElMessage.success(t('profile.passwordChanged'))
        passwordForm.currentPassword = ''
        passwordForm.newPassword = ''
        passwordForm.confirmPassword = ''
      } catch (error) {
        ElMessage.error(t('profile.passwordChangeFailed'))
      } finally {
        changingPassword.value = false
      }
    }
  })
}

const loadLoginHistory = async () => {
  try {
    loginHistory.value = [
      {
        login_time: '2026-03-30 10:23:45',
        ip_address: '192.168.1.100',
        device: 'Chrome on Windows',
        location: '北京市',
        status: 'success'
      },
      {
        login_time: '2026-03-29 14:56:23',
        ip_address: '192.168.1.101',
        device: 'Safari on macOS',
        location: '上海市',
        status: 'success'
      }
    ]
    totalLoginHistory.value = 2
  } catch (error) {
    console.error('Failed to load login history:', error)
  }
}

onMounted(() => {
  if (userInfo.value) {
    profileForm.username = userInfo.value.username || ''
    profileForm.email = userInfo.value.email || ''
    profileForm.phone = userInfo.value.phone || ''
    profileForm.department = userInfo.value.department || ''
    profileForm.employee_id = userInfo.value.employee_id || ''
  }
  loadLoginHistory()
})
</script>

<style scoped lang="scss">
.profile-page {
  .page-header {
    margin-bottom: var(--spacing-lg);

    h2 {
      font-size: var(--font-size-xxl);
      font-weight: 600;
      color: var(--text-primary);
      margin: 0 0 var(--spacing-xs) 0;
    }

    .page-desc {
      font-size: var(--font-size-sm);
      color: var(--text-secondary);
      margin: 0;
    }
  }

  .profile-card {
    border-radius: var(--border-radius);
    box-shadow: var(--box-shadow);
    height: 100%;
  }

  .avatar-card {
    .avatar-section {
      text-align: center;
      padding: var(--spacing-lg) 0;

      .avatar-wrapper {
        position: relative;
        display: inline-block;
        margin-bottom: var(--spacing-md);

        .user-avatar {
          border: 4px solid var(--gold-accent);
          box-shadow: 0 4px 12px rgba(212, 175, 55, 0.3);
        }

        .avatar-upload {
          position: absolute;
          bottom: 0;
          right: 0;

          :deep(.el-button) {
            padding: 8px;
          }
        }
      }

      .username {
        font-size: var(--font-size-xl);
        font-weight: 600;
        color: var(--text-primary);
        margin: var(--spacing-sm) 0;
      }
    }

    .user-stats {
      display: flex;
      justify-content: space-around;
      padding: var(--spacing-md) 0;

      .stat-item {
        text-align: center;

        .stat-value {
          font-size: var(--font-size-lg);
          font-weight: 600;
          color: var(--gold-accent);
          margin-bottom: var(--spacing-xs);
        }

        .stat-label {
          font-size: var(--font-size-xs);
          color: var(--text-secondary);
        }
      }
    }
  }

  .profile-tabs {
    :deep(.el-tabs__header) {
      margin-bottom: var(--spacing-lg);
    }

    :deep(.el-tabs__item) {
      font-size: var(--font-size-base);
      color: var(--text-secondary);

      &:hover {
        color: var(--gold-accent);
      }

      &.is-active {
        color: var(--gold-accent);
        font-weight: 600;
      }
    }

    :deep(.el-tabs__active-bar) {
      background-color: var(--gold-accent);
    }
  }

  .tab-label {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);

    .el-icon {
      font-size: 18px;
    }
  }

  .profile-form {
    max-width: 600px;

    .password-strength {
      margin-top: var(--spacing-sm);
      font-size: var(--font-size-sm);
      color: var(--text-secondary);
    }
  }

  .pagination-wrapper {
    margin-top: var(--spacing-lg);
    display: flex;
    justify-content: flex-end;
  }

  :deep(.el-divider) {
    margin: var(--spacing-md) 0;
  }

  .role-switch-section {
    max-width: 800px;

    .current-role {
      margin: 20px 0;
      display: flex;
      align-items: center;
      gap: 12px;

      .label {
        font-weight: 500;
        color: var(--text-primary);
      }
    }

    .role-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
      margin: 20px 0;

      @media screen and (max-width: 1200px) {
        grid-template-columns: repeat(2, 1fr);
      }

      @media screen and (max-width: 768px) {
        grid-template-columns: 1fr;
      }

      .role-card {
        cursor: pointer;
        text-align: center;
        padding: 20px;
        border: 2px solid transparent;
        transition: all 0.3s ease;

        &:hover {
          border-color: var(--apple-blue);
          transform: translateY(-4px);
        }

        &.is-active {
          border-color: var(--apple-blue);
          background: rgba(0, 113, 227, 0.05);
        }

        .role-icon {
          margin-bottom: 12px;
          color: var(--apple-blue);
        }

        .role-name {
          font-size: 16px;
          font-weight: 600;
          color: var(--text-primary);
          margin-bottom: 8px;
        }

        .role-desc {
          font-size: 12px;
          color: var(--text-secondary);
        }

        .active-tag {
          margin-top: 12px;
        }
      }
    }

    .role-permissions {
      margin-top: 24px;
      padding: 16px;
      background: var(--bg-secondary);
      border-radius: 12px;

      h4 {
        margin: 0 0 12px 0;
        font-size: 14px;
        color: var(--text-primary);
      }

      .permission-tag {
        margin: 4px;
      }
    }
  }
}

@media screen and (max-width: 768px) {
  .profile-page {
    .el-col {
      margin-bottom: var(--spacing-lg);

      &:last-child {
        margin-bottom: 0;
      }
    }
  }
}
</style>
