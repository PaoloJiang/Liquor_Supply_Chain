<template>
  <el-card class="chart-card">
    <template #header>
      <div class="card-header">
        <span class="card-title">{{ $t('dashboard.replenishmentSuggestions') }}</span>
        <el-button type="primary" size="small" @click="emit('refresh')">
          <el-icon><Refresh /></el-icon> {{ $t('common.refresh') }}
        </el-button>
      </div>
    </template>
    <el-skeleton v-if="loading" :rows="3" animated />
    <template v-else>
      <div v-if="suggestions.length > 0" class="replenishment-table">
        <el-table :data="suggestions" stripe style="width: 100%">
          <el-table-column prop="product_code" :label="$t('product.code')" width="120" />
          <el-table-column prop="product_name" :label="$t('product.name')" min-width="150" />
          <el-table-column prop="current_stock" :label="$t('inventory.currentStock')" width="100" align="center" />
          <el-table-column prop="suggested_quantity" :label="$t('dashboard.suggestedQuantity')" width="120" align="center">
            <template #default="{ row }">
              <el-tag type="success" size="small">{{ row.suggested_quantity }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="priority" :label="$t('dashboard.priority')" width="100" align="center">
            <template #default="{ row }">
              <el-tag :type="getPriorityType(row.priority)" size="small">
                {{ getPriorityLabel(row.priority) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column :label="$t('common.actions')" width="120" align="center">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="emit('createOrder', row)">
                {{ $t('dashboard.createOrder') }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <EmptyState v-else :description="$t('dashboard.noReplenishmentSuggestions')" />
    </template>
  </el-card>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { Refresh } from '@element-plus/icons-vue'
import EmptyState from '@/components/common/EmptyState.vue'

const props = defineProps({
  suggestions: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false }
})

const emit = defineEmits(['refresh', 'createOrder'])

const { t } = useI18n()

const getPriorityType = (priority) => {
  const typeMap = { high: 'danger', medium: 'warning', low: 'info' }
  return typeMap[priority] || 'info'
}

const getPriorityLabel = (priority) => {
  const labelMap = {
    high: t('dashboard.high'),
    medium: t('dashboard.medium'),
    low: t('dashboard.low')
  }
  return labelMap[priority] || priority
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.chart-card {
  background-color: $bg-card !important;
  border-radius: $border-radius-lg !important;
  border: none !important;
  box-shadow: $shadow-base !important;
  overflow: hidden;
  height: 100%;

  :deep(.el-card__header) {
    padding: $spacing-lg $spacing-xl;
    border-bottom: 1px solid $border-light;
    background: $bg-card;
    color: $text-primary;
    font-weight: $font-weight-semibold;
  }

  :deep(.el-card__body) {
    padding: $spacing-xl;
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.replenishment-table {
  :deep(.el-table) {
    border-radius: $border-radius-lg;
    overflow: hidden;

    .el-table__header th {
      background-color: $bg-secondary;
      color: $text-secondary;
      font-weight: $font-weight-semibold;
      font-size: $font-size-sm;
      text-transform: uppercase;
      letter-spacing: $letter-spacing-wide;
      border-bottom: 1px solid $border-color;
    }

    .el-table__body td {
      color: $text-primary;
      border-bottom: 1px solid $border-light;
      transition: background $transition-fast;
    }

    .el-table__row:hover > td {
      background-color: $hover-bg;
    }
  }
}
</style>
