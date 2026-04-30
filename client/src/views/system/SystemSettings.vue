<template>
  <div class="system-settings">
    <div class="page-header">
      <h2 class="page-title">{{ $t('systemSettings.title') }}</h2>
      <p class="page-desc">{{ $t('systemSettings.desc') }}</p>
    </div>

    <el-card class="settings-card" v-loading="loading">
      <el-tabs v-model="activeTab" class="settings-tabs" @tab-change="handleTabChange">
        <el-tab-pane name="basic">
          <template #label>
            <span class="tab-label">
              <el-icon><Document /></el-icon>
              {{ $t('systemSettings.basicInfo') }}
            </span>
          </template>
          <el-form :model="settings" label-width="140px" class="settings-form">
            <el-form-item :label="$t('systemSettings.systemName')">
              <el-input v-model="settings.system_name" :placeholder="$t('systemSettings.enterSystemName')" clearable>
                <template #prefix>
                  <el-icon><Monitor /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.systemDescription')">
              <el-input
                v-model="settings.system_description"
                type="textarea"
                :rows="3"
                :placeholder="$t('systemSettings.enterSystemDescription')"
                maxlength="200"
                show-word-limit
              />
            </el-form-item>
            <el-form-item :label="$t('systemSettings.contactEmail')">
              <el-input v-model="settings.contact_email" :placeholder="$t('systemSettings.enterContactEmail')" clearable>
                <template #prefix>
                  <el-icon><Message /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.contactPhone')">
              <el-input v-model="settings.contact_phone" :placeholder="$t('systemSettings.enterContactPhone')" clearable>
                <template #prefix>
                  <el-icon><Phone /></el-icon>
                </template>
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveSettings('basic')">
                <el-icon v-if="!saving"><Check /></el-icon>
                {{ $t('systemSettings.saveSettings') }}
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane name="inventory">
          <template #label>
            <span class="tab-label">
              <el-icon><Warning /></el-icon>
              {{ $t('systemSettings.inventoryAlert') }}
            </span>
          </template>
          <el-form :model="settings" label-width="140px" class="settings-form">
            <el-form-item :label="$t('systemSettings.lowStockThreshold')">
              <el-input-number
                v-model="settings.low_stock_threshold"
                :min="0"
                :max="10000"
                controls-position="right"
              />
              <span class="unit-hint">{{ $t('systemSettings.unit') }}</span>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.alertNotification')">
              <el-switch
                v-model="settings.enable_low_stock_alert"
                :active-text="$t('systemSettings.enabled')"
                :inactive-text="$t('systemSettings.disabled')"
              />
            </el-form-item>
            <el-form-item :label="$t('systemSettings.emailNotification')">
              <el-switch
                v-model="settings.enable_email_alert"
                :active-text="$t('systemSettings.enabled')"
                :inactive-text="$t('systemSettings.disabled')"
              />
            </el-form-item>
            <el-form-item :label="$t('systemSettings.smsNotification')">
              <el-switch
                v-model="settings.enable_sms_alert"
                :active-text="$t('systemSettings.enabled')"
                :inactive-text="$t('systemSettings.disabled')"
              />
            </el-form-item>
            <el-divider />
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveSettings('inventory')">
                <el-icon v-if="!saving"><Check /></el-icon>
                {{ $t('systemSettings.saveSettings') }}
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane name="forecast">
          <template #label>
            <span class="tab-label">
              <el-icon><DataAnalysis /></el-icon>
              {{ $t('systemSettings.forecastSettings') }}
            </span>
          </template>
          <el-form :model="settings" label-width="140px" class="settings-form">
            <el-form-item :label="$t('systemSettings.defaultForecastModel')">
              <el-select
                v-model="settings.default_forecast_model"
                :placeholder="$t('systemSettings.selectForecastModel')"
                style="width: 100%"
              >
                <el-option :label="$t('systemSettings.linearRegression')" value="linear_regression">
                  <div class="model-option">
                    <span>{{ $t('systemSettings.linearRegression') }}</span>
                    <span class="model-desc">{{ $t('systemSettings.linearRegressionDesc') }}</span>
                  </div>
                </el-option>
                <el-option :label="$t('systemSettings.randomForest')" value="random_forest">
                  <div class="model-option">
                    <span>{{ $t('systemSettings.randomForest') }}</span>
                    <span class="model-desc">{{ $t('systemSettings.randomForestDesc') }}</span>
                  </div>
                </el-option>
              </el-select>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.forecastPeriod')">
              <el-input-number
                v-model="settings.forecast_periods"
                :min="1"
                :max="12"
                controls-position="right"
              />
              <span class="unit-hint">{{ $t('systemSettings.months') }}</span>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.autoForecast')">
              <el-switch
                v-model="settings.auto_forecast"
                :active-text="$t('systemSettings.enabled')"
                :inactive-text="$t('systemSettings.disabled')"
              />
              <div class="setting-hint">{{ $t('systemSettings.autoForecastHint') }}</div>
            </el-form-item>
            <el-divider />
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveSettings('forecast')">
                <el-icon v-if="!saving"><Check /></el-icon>
                {{ $t('systemSettings.saveSettings') }}
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <el-tab-pane name="security">
          <template #label>
            <span class="tab-label">
              <el-icon><Lock /></el-icon>
              {{ $t('systemSettings.securitySettings') }}
            </span>
          </template>
          <el-form :model="settings" label-width="140px" class="settings-form">
            <el-form-item :label="$t('systemSettings.jwtExpiration')">
              <el-input-number
                v-model="settings.jwt_expiration_hours"
                :min="1"
                :max="168"
                controls-position="right"
              />
              <span class="unit-hint">{{ $t('systemSettings.hours') }}</span>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.passwordStrengthCheck')">
              <el-switch
                v-model="settings.password_strength_check"
                :active-text="$t('systemSettings.enabled')"
                :inactive-text="$t('systemSettings.disabled')"
              />
              <div class="setting-hint">{{ $t('systemSettings.passwordStrengthHint') }}</div>
            </el-form-item>
            <el-form-item :label="$t('systemSettings.loginAttemptLimit')">
              <el-input-number
                v-model="settings.max_login_attempts"
                :min="3"
                :max="10"
                controls-position="right"
              />
              <span class="unit-hint">{{ $t('systemSettings.times') }}</span>
            </el-form-item>
            <el-divider content-position="left">
              <el-icon><InfoFilled /></el-icon> {{ $t('systemSettings.securityTips') }}
            </el-divider>
            <div class="security-tips">
              <el-alert type="info" :closable="false" show-icon>
                <template #title>
                  <strong>{{ $t('systemSettings.securityAdvice') }}</strong>
                </template>
                <template #default>
                  <ul class="tips-list">
                    <li>{{ $t('systemSettings.tip1') }}</li>
                    <li>{{ $t('systemSettings.tip2') }}</li>
                    <li>{{ $t('systemSettings.tip3') }}</li>
                    <li>{{ $t('systemSettings.tip4') }}</li>
                  </ul>
                </template>
              </el-alert>
            </div>
            <el-form-item>
              <el-button type="primary" :loading="saving" @click="saveSettings('security')">
                <el-icon v-if="!saving"><Check /></el-icon>
                {{ $t('systemSettings.saveSettings') }}
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import {
  Document,
  Monitor,
  Message,
  Phone,
  Warning,
  Check,
  DataAnalysis,
  Lock,
  InfoFilled
} from '@element-plus/icons-vue'
import { configAPI } from '@/api/config'

const { t } = useI18n()

const activeTab = ref('basic')
const loading = ref(false)
const saving = ref(false)

const settings = reactive({
  system_name: '',
  system_description: '',
  contact_email: 'admin@liquor-system.com',
  contact_phone: '400-123-4567',
  low_stock_threshold: 20,
  enable_low_stock_alert: true,
  enable_email_alert: false,
  enable_sms_alert: false,
  default_forecast_model: 'random_forest',
  forecast_periods: 3,
  auto_forecast: false,
  jwt_expiration_hours: 24,
  password_strength_check: true,
  max_login_attempts: 5
})

const loadConfig = async () => {
  loading.value = true
  try {
    const res = await configAPI.getAll()
    const { configs } = res

    // Set default values from translations if not provided by API
    if (!configs.system_name) {
      settings.system_name = t('systemSettings.title')
    }
    if (!configs.system_description) {
      settings.system_description = t('systemSettings.desc')
    }

    if (configs) {
      if (configs.low_stock_threshold !== undefined) {
        settings.low_stock_threshold = configs.low_stock_threshold
      }
      if (configs.default_forecast_period !== undefined) {
        settings.forecast_periods = configs.default_forecast_period
      }
      if (configs.system_name) {
        settings.system_name = configs.system_name
      }
      if (configs.system_description) {
        settings.system_description = configs.system_description
      }
    }
  } catch (error) {
    console.error(t('systemSettings.loadConfigFailed'), error)
    ElMessage.error(t('systemSettings.loadConfigFailed'))
  } finally {
    loading.value = false
  }
}

const saveSettings = async (section) => {
  saving.value = true
  try {
    const updateData = {}

    if (section === 'basic') {
      updateData.system_name = settings.system_name
      updateData.system_description = settings.system_description
      updateData.contact_email = settings.contact_email
      updateData.contact_phone = settings.contact_phone
    } else if (section === 'inventory') {
      updateData.low_stock_threshold = settings.low_stock_threshold
      updateData.enable_low_stock_alert = settings.enable_low_stock_alert
      updateData.enable_email_alert = settings.enable_email_alert
      updateData.enable_sms_alert = settings.enable_sms_alert
    } else if (section === 'forecast') {
      updateData.default_forecast_model = settings.default_forecast_model
      updateData.default_forecast_period = settings.forecast_periods
      updateData.auto_forecast = settings.auto_forecast
    } else if (section === 'security') {
      updateData.jwt_expiration_hours = settings.jwt_expiration_hours
      updateData.password_strength_check = settings.password_strength_check
      updateData.max_login_attempts = settings.max_login_attempts
    }

    await configAPI.update(updateData)
    const sectionName = section === 'basic' ? t('systemSettings.basicInfo') : section === 'inventory' ? t('systemSettings.inventoryAlert') : section === 'forecast' ? t('systemSettings.forecastSettings') : t('systemSettings.securitySettings')
    ElMessage.success(t('systemSettings.saveSuccess', { name: sectionName }))
  } catch (error) {
    console.error(t('systemSettings.saveFailed'), error)
    ElMessage.error(t('systemSettings.saveFailed'))
  } finally {
    saving.value = false
  }
}

const handleTabChange = (tabName) => {
  console.log('Tab changed to:', tabName)
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped lang="scss">
.system-settings {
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

  .settings-card {
    border-radius: var(--border-radius);
    box-shadow: var(--box-shadow);
    border: 1px solid var(--border-color);

    :deep(.el-card__body) {
      padding: 0;
    }
  }

  .settings-tabs {
    :deep(.el-tabs__header) {
      margin: 0;
      padding: 0 var(--spacing-lg);
      background: var(--bg-secondary);
      border-bottom: 1px solid var(--border-color);
    }

    :deep(.el-tabs__nav-wrap::after) {
      display: none;
    }

    :deep(.el-tabs__item) {
      height: 56px;
      line-height: 56px;
      padding: 0 24px;
      font-size: var(--font-size-base);
      color: var(--text-secondary);
      transition: all var(--transition-duration);

      &:hover {
        color: var(--gold-accent);
      }

      &.is-active {
        color: var(--gold-accent);
        font-weight: 600;
      }
    }

    :deep(.el-tabs__content) {
      padding: var(--spacing-xl);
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

  .settings-form {
    max-width: 600px;

    :deep(.el-form-item__label) {
      font-weight: 500;
      color: var(--text-primary);
    }

    .unit-hint {
      margin-left: var(--spacing-sm);
      color: var(--text-secondary);
      font-size: var(--font-size-sm);
    }

    .setting-hint {
      margin-left: var(--spacing-sm);
      color: var(--text-muted);
      font-size: var(--font-size-xs);
    }

    .model-option {
      display: flex;
      flex-direction: column;
      gap: 2px;

      .model-desc {
        font-size: 12px;
        color: var(--text-secondary);
      }
    }

    .security-tips {
      margin-bottom: var(--spacing-lg);

      .tips-list {
        margin: var(--spacing-sm) 0 0 var(--spacing-lg);
        padding: 0;
        list-style: disc;

        li {
          margin-bottom: var(--spacing-xs);
          color: var(--text-secondary);
        }
      }
    }

    :deep(.el-divider) {
      margin: var(--spacing-lg) 0;

      .el-divider__text {
        color: var(--text-secondary);
        font-size: var(--font-size-sm);
      }
    }
  }

  :deep(.el-input-number) {
    width: 150px;

    .el-input__inner {
      text-align: left;
    }
  }

  :deep(.el-switch) {
    .el-switch__label {
      color: var(--text-secondary);

      &.is-active {
        color: var(--gold-accent);
      }
    }
  }
}

@media screen and (max-width: 768px) {
  .system-settings {
    .settings-tabs {
      :deep(.el-tabs__header) {
        padding: 0 var(--spacing-base);
      }

      :deep(.el-tabs__item) {
        padding: 0 12px;
        font-size: var(--font-size-sm);
      }
    }

    .settings-form {
      :deep(.el-form-item) {
        margin-bottom: var(--spacing-md);
      }
    }
  }
}
</style>
