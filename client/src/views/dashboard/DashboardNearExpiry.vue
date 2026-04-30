<template>
  <el-card class="chart-card">
    <template #header>
      <span class="card-title">{{ $t('dashboard.nearExpiryAlert') }}</span>
    </template>
    <el-skeleton v-if="loading" :rows="3" animated />
    <template v-else>
      <div v-if="products.length > 0" class="near-expiry-list">
        <el-table :data="products" stripe style="width: 100%">
          <el-table-column prop="product_code" :label="$t('product.code')" width="120" />
          <el-table-column prop="product_name" :label="$t('product.name')" min-width="150" />
          <el-table-column prop="warehouse_name" :label="$t('inventory.warehouse')" width="120" />
          <el-table-column prop="expiry_date" :label="$t('inventory.expiryDate')" width="120" />
          <el-table-column prop="days_remaining" :label="$t('dashboard.daysRemaining')" width="100">
            <template #default="{ row }">
              <el-tag :type="row.days_remaining <= 7 ? 'danger' : 'warning'" size="small">
                {{ row.days_remaining }} {{ $t('dashboard.days') }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="current_stock" :label="$t('inventory.currentStock')" width="100" />
        </el-table>
      </div>
      <EmptyState v-else :description="$t('dashboard.noNearExpiryProducts')" />
    </template>
  </el-card>
</template>

<script setup>
import EmptyState from '@/components/common/EmptyState.vue'

defineProps({
  products: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false }
})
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

.near-expiry-list {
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
