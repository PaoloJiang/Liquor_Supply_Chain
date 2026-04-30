<template>
  <el-card class="chart-card">
    <template #header>
      <span class="card-title">{{ $t('dashboard.lowStockAlert') }}</span>
    </template>
    <el-skeleton v-if="loading" :rows="4" animated />
    <template v-else>
      <div v-if="products.length > 0" class="low-stock-list">
        <div
          v-for="item in products"
          :key="item.product_code"
          class="low-stock-item"
        >
          <div class="product-info">
            <span class="product-code">{{ item.product_code }}</span>
            <span class="product-name">{{ item.product_name }}</span>
          </div>
          <div class="stock-info">
            <el-tag :type="item.status === 'danger' ? 'danger' : 'warning'" size="small">
              {{ item.stock }} {{ $t('product.unit') }}
            </el-tag>
          </div>
        </div>
      </div>
      <EmptyState v-else :description="$t('common.noData')" />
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

.low-stock-list {
  .low-stock-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: $spacing-base 0;
    border-bottom: 1px solid $border-light;
    transition: background $transition-fast;

    &:last-child {
      border-bottom: none;
    }

    &:hover {
      background: $hover-bg;
      margin: 0 (-$spacing-base);
      padding: $spacing-base;
      border-radius: $border-radius-md;
    }

    .product-info {
      display: flex;
      flex-direction: column;
      gap: $spacing-xs;

      .product-code {
        font-size: $font-size-xs;
        color: $text-secondary;
        font-weight: $font-weight-medium;
      }

      .product-name {
        font-size: $font-size-md;
        color: $text-primary;
        font-weight: $font-weight-medium;
      }
    }
  }
}
</style>
