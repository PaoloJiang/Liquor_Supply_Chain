<template>
  <div class="skeleton-loader" :class="{ 'skeleton-active': loading }">
    <slot v-if="!loading">
      <!-- Content will be rendered here when not loading -->
    </slot>
    <template v-else>
      <!-- Card skeleton -->
      <div v-if="type === 'card'" class="skeleton-card">
        <div v-if="showHeader" class="skeleton-header">
          <el-skeleton-item variant="text" width="40%" />
          <el-skeleton-item variant="text" width="20%" />
        </div>
        <div class="skeleton-body">
          <el-skeleton :rows="rows" animated />
        </div>
      </div>

      <!-- Table skeleton -->
      <div v-else-if="type === 'table'" class="skeleton-table">
        <el-skeleton :rows="rows" animated />
      </div>

      <!-- List skeleton -->
      <div v-else-if="type === 'list'" class="skeleton-list">
        <div v-for="i in rows" :key="i" class="skeleton-list-item">
          <el-skeleton-item variant="circle" width="40px" height="40px" />
          <div class="skeleton-list-content">
            <el-skeleton-item variant="text" width="60%" />
            <el-skeleton-item variant="text" width="40%" />
          </div>
        </div>
      </div>

      <!-- KPI skeleton -->
      <div v-else-if="type === 'kpi'" class="skeleton-kpi">
        <el-row :gutter="20">
          <el-col v-for="i in 4" :key="i" :span="6">
            <div class="skeleton-kpi-card">
              <el-skeleton-item variant="text" width="30%" />
              <el-skeleton-item variant="h1" width="50%" />
              <el-skeleton-item variant="text" width="40%" />
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- Chart skeleton -->
      <div v-else-if="type === 'chart'" class="skeleton-chart">
        <div class="skeleton-chart-header">
          <el-skeleton-item variant="text" width="25%" />
          <el-skeleton-item variant="text" width="15%" />
        </div>
        <div class="skeleton-chart-body">
          <div class="skeleton-bar-group">
            <div v-for="i in 7" :key="i" class="skeleton-bar" :style="{ height: `${30 + Math.random() * 60}%` }" />
          </div>
        </div>
      </div>

      <!-- Default skeleton -->
      <el-skeleton v-else :rows="rows" animated />
    </template>
  </div>
</template>

<script setup>
defineProps({
  loading: {
    type: Boolean,
    default: true
  },
  type: {
    type: String,
    default: 'default',
    validator: (v) => ['default', 'card', 'table', 'list', 'kpi', 'chart'].includes(v)
  },
  rows: {
    type: Number,
    default: 3
  },
  showHeader: {
    type: Boolean,
    default: false
  }
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.skeleton-loader {
  width: 100%;
  transition: opacity $transition-normal;

  &.skeleton-active {
    opacity: 1;
  }

  &:not(.skeleton-active) {
    opacity: 0;
  }
}

.skeleton-card {
  background: $bg-card;
  border-radius: $border-radius-lg;
  padding: $spacing-xl;

  .skeleton-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: $spacing-lg;
    padding-bottom: $spacing-lg;
    border-bottom: 1px solid $border-light;
  }

  .skeleton-body {
    padding: $spacing-md 0;
  }
}

.skeleton-table {
  background: $bg-card;
  border-radius: $border-radius-lg;
  padding: $spacing-xl;
}

.skeleton-list {
  .skeleton-list-item {
    display: flex;
    align-items: center;
    gap: $spacing-lg;
    padding: $spacing-lg 0;
    border-bottom: 1px solid $border-light;

    &:last-child {
      border-bottom: none;
    }
  }

  .skeleton-list-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: $spacing-sm;
  }
}

.skeleton-kpi {
  .skeleton-kpi-card {
    background: $bg-card;
    border-radius: $border-radius-2xl;
    padding: $spacing-xl;
    display: flex;
    flex-direction: column;
    gap: $spacing-md;
  }
}

.skeleton-chart {
  background: $bg-card;
  border-radius: $border-radius-lg;
  padding: $spacing-xl;

  .skeleton-chart-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: $spacing-xl;
  }

  .skeleton-chart-body {
    height: 250px;
    display: flex;
    align-items: flex-end;
    padding-top: $spacing-xl;

    .skeleton-bar-group {
      display: flex;
      align-items: flex-end;
      gap: $spacing-base;
      width: 100%;
      height: 100%;

      .skeleton-bar {
        flex: 1;
        background: linear-gradient(180deg, $hover-bg 0%, darken($hover-bg, 5%) 100%);
        border-radius: $border-radius-sm $border-radius-sm 0 0;
        animation: pulse 1.5s ease-in-out infinite;
      }
    }
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}
</style>