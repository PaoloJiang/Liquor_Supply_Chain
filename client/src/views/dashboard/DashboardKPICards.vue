<template>
  <el-row :gutter="20" class="kpi-row">
    <el-col :xs="24" :sm="12" :lg="6" v-for="(stat, index) in statCards" :key="index">
      <el-card class="kpi-card" shadow="never" v-if="!loading">
        <div class="kpi-content">
          <div class="kpi-header">
            <span class="card-title">{{ stat.title }}</span>
            <div class="kpi-icon-wrapper">
              <el-icon class="kpi-icon" :style="{ color: stat.color }">
                <component :is="stat.icon" />
              </el-icon>
            </div>
          </div>
          <div class="card-value">{{ stat.value }}</div>
          <div class="card-trend" :class="stat.changeType">
            <el-icon v-if="stat.changeType === 'up'"><Top /></el-icon>
            <el-icon v-else-if="stat.changeType === 'down'"><Bottom /></el-icon>
            {{ stat.change }}
          </div>
        </div>
      </el-card>
      <el-skeleton :rows="2" animated v-else />
    </el-col>
  </el-row>
</template>

<script setup>
defineProps({
  statCards: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false }
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.kpi-row {
  margin-bottom: $spacing-xl;
}

.kpi-card {
  background-color: $bg-card !important;
  border-radius: $border-radius-2xl !important;
  border: none !important;
  box-shadow: $shadow-base !important;
  padding: $spacing-xl;
  transition: all $transition-smooth;

  &:hover {
    box-shadow: $shadow-hover !important;
    transform: translateY(-2px);
  }

  .kpi-content {
    .kpi-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: $spacing-md;

      .card-title {
        font-size: $font-size-md;
        color: $text-secondary;
        font-weight: $font-weight-medium;
      }

      .kpi-icon-wrapper {
        width: 40px;
        height: 40px;
        border-radius: $border-radius-lg;
        background: $hover-bg;
        display: flex;
        align-items: center;
        justify-content: center;

        .kpi-icon {
          font-size: 22px;
        }
      }
    }

    .card-value {
      font-size: $font-size-5xl;
      font-weight: $font-weight-bold;
      color: $text-primary;
      letter-spacing: $letter-spacing-tightest;
      margin-bottom: $spacing-sm;
      font-family: $font-family-number;
      line-height: $line-height-tight;
    }

    .card-trend {
      font-size: $font-size-base;
      color: $text-secondary;
      display: flex;
      align-items: center;
      gap: $spacing-xs;
      transition: color $transition-fast;

      &.up {
        color: $color-success;
      }

      &.down {
        color: $color-danger;
      }
    }
  }
}

@media screen and (max-width: $breakpoint-md) {
  .kpi-card {
    margin-bottom: $spacing-base;
  }
}
</style>
