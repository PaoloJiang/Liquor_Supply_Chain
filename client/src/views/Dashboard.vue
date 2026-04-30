<template>
  <div class="dashboard">
    <div class="page-header">
      <div class="page-title-group">
        <h2 class="page-title">{{ $t('pageTitle.dashboard') }}</h2>
        <p class="page-desc">{{ $t('dashboard.welcomeDesc') }}</p>
      </div>
    </div>

    <DashboardFilters
      v-model:dateRange="dateRange"
      v-model:selectedWarehouse="selectedWarehouse"
      :warehouseList="warehouseList"
      :warehouseLoading="warehouseLoading"
      @change="handleFilterChange"
    />

    <DashboardKPICards
      :statCards="statCards"
      :loading="loading"
    />

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="24" :md="16" :lg="16" :xl="16">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">{{ $t('dashboard.salesTrend') }}</span>
              <el-radio-group v-model="chartPeriod" size="small">
                <el-radio-button value="week">{{ $t('dashboard.week') }}</el-radio-button>
                <el-radio-button value="month">{{ $t('dashboard.month') }}</el-radio-button>
                <el-radio-button value="year">{{ $t('dashboard.year') }}</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <el-skeleton v-if="loading" :rows="3" animated />
          <SalesTrendChart
            v-else
            :historical-data="historicalData"
            :predicted-data="predictedData"
          />
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="24" :md="8" :lg="8" :xl="8">
        <DashboardLowStock
          :products="lowStockProducts"
          :loading="loading"
        />
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
        <DashboardNearExpiry
          :products="nearExpiryProducts"
          :loading="loading"
        />
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="24" :md="24" :lg="24" :xl="24">
        <DashboardReplenishment
          :suggestions="replenishmentSuggestions"
          :loading="replenishmentLoading"
          @refresh="loadReplenishment"
          @createOrder="createPurchaseOrder"
        />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { useDashboard } from '@/composables/useDashboard'
import SalesTrendChart from '@/components/charts/SalesTrendChart.vue'
import {
  DashboardFilters,
  DashboardKPICards,
  DashboardLowStock,
  DashboardNearExpiry,
  DashboardReplenishment
} from './dashboard'

const {
  historicalData,
  predictedData,
  lowStockProducts,
  nearExpiryProducts,
  chartPeriod,
  loading,
  replenishmentLoading,
  dateRange,
  selectedWarehouse,
  warehouseList,
  warehouseLoading,
  replenishmentSuggestions,
  statCards,
  handleFilterChange,
  createPurchaseOrder,
  loadReplenishment,
  loadSalesTrendData,
  init
} = useDashboard()

onMounted(init)

watch(chartPeriod, () => {
  loadSalesTrendData()
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.dashboard {
  .page-header {
    .page-actions {
      gap: $spacing-sm;
    }
  }

  .chart-row {
    margin-top: 0;
    margin-bottom: $spacing-xl;
  }
}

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

@media screen and (max-width: $breakpoint-md) {
  .dashboard {
    .page-header {
      flex-direction: column;
      align-items: flex-start;
      gap: $spacing-base;

      .page-actions {
        width: 100%;
      }
    }
  }

  .chart-row {
    .el-col {
      margin-bottom: $spacing-base;
    }
  }
}
</style>
