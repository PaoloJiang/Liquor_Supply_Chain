<template>
  <aside class="sidebar" :class="{ collapsed: isCollapsed }">
    <div class="logo">
      <el-icon class="logo-icon" :size="28">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M8 2L6 8H18L16 2H8Z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M6 8L5 14C5 14 5 20 12 20C19 20 19 14 19 14L18 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M9 12C9 12 10 14 12 14C14 14 15 12 15 12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </el-icon>
      <span v-if="!isCollapsed" class="logo-text">{{ $t('menu.dashboard') }}</span>
    </div>
    <el-menu
      :default-active="currentRoute"
      :collapse="isCollapsed"
      :collapse-transition="false"
      router
      class="sidebar-menu"
      background-color="transparent"
      text-color="#86868B"
      active-text-color="#007AFF"
    >
      <el-menu-item index="/" class="menu-item">
        <el-icon><Odometer /></el-icon>
        <template #title>{{ $t('menu.dashboard') }}</template>
      </el-menu-item>

      <el-menu-item index="/products" class="menu-item">
        <el-icon><Goods /></el-icon>
        <template #title>{{ $t('menu.products') }}</template>
      </el-menu-item>

      <el-sub-menu index="inventory" class="sub-menu">
        <template #title>
          <el-icon><Box /></el-icon>
          <span>{{ $t('menu.inventory') }}</span>
        </template>
        <el-menu-item index="/inventory/in" class="sub-menu-item">{{ $t('inventory.inbound') }}</el-menu-item>
        <el-menu-item index="/inventory/out" class="sub-menu-item">{{ $t('inventory.outbound') }}</el-menu-item>
        <el-menu-item index="/inventory/transfer" class="sub-menu-item">{{ $t('menu.transfers') }}</el-menu-item>
        <el-menu-item index="/inventory/batch" class="sub-menu-item">{{ $t('sales.batch') }}</el-menu-item>
      </el-sub-menu>

      <el-menu-item index="/sales" class="menu-item">
        <el-icon><Sell /></el-icon>
        <template #title>{{ $t('menu.sales') }}</template>
      </el-menu-item>

      <el-menu-item index="/warehouses" class="menu-item">
        <el-icon><Box /></el-icon>
        <template #title>{{ $t('menu.warehouses') }}</template>
      </el-menu-item>

      <el-sub-menu index="partner" class="sub-menu">
        <template #title>
          <el-icon><UserFilled /></el-icon>
          <span>{{ $t('menu.partners') }}</span>
        </template>
        <el-menu-item index="/suppliers" class="sub-menu-item">{{ $t('menu.suppliers') }}</el-menu-item>
        <el-menu-item index="/customers" class="sub-menu-item">{{ $t('menu.customers') }}</el-menu-item>
      </el-sub-menu>

      <el-sub-menu index="system" class="sub-menu">
        <template #title>
          <el-icon><Setting /></el-icon>
          <span>{{ $t('menu.settings') }}</span>
        </template>
        <el-menu-item index="/users" class="sub-menu-item">{{ $t('menu.users') }}</el-menu-item>
        <el-menu-item index="/activity-logs" class="sub-menu-item">{{ $t('menu.activityLogs') }}</el-menu-item>
        <el-menu-item index="/data" class="sub-menu-item">{{ $t('menu.data') }}</el-menu-item>
        <el-menu-item index="/ml-admin" class="sub-menu-item">{{ $t('menu.mlAdmin') }}</el-menu-item>
        <el-menu-item index="/replenishment" class="sub-menu-item">{{ $t('menu.replenishment') }}</el-menu-item>
        <el-menu-item index="/settings" class="sub-menu-item">{{ $t('menu.settings') }}</el-menu-item>
      </el-sub-menu>
    </el-menu>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { Odometer, Box, Sell, UserFilled, Setting } from '@element-plus/icons-vue'

const route = useRoute()
const appStore = useAppStore()

const isCollapsed = computed(() => appStore.sidebarCollapsed)
const currentRoute = computed(() => route.path)
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  width: $sidebar-width;
  background: $bg-card;
  transition: all $transition-smooth;
  z-index: $z-index-fixed;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-right: 1px solid $border-light;

  &.collapsed {
    width: $sidebar-collapsed-width;

    .logo-text {
      display: none;
    }
  }
}

.logo {
  height: $header-height;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $spacing-sm;
  background: $bg-card;
  border-bottom: 1px solid $border-light;
  padding: 0 $spacing-lg;
  flex-shrink: 0;

  .logo-icon {
    color: $color-primary;
    flex-shrink: 0;
  }

  .logo-text {
    color: $text-primary;
    font-size: $font-size-xl;
    font-weight: $font-weight-semibold;
    white-space: nowrap;
    letter-spacing: $letter-spacing-tight;
  }
}

.sidebar-menu {
  flex: 1;
  border-right: none !important;
  overflow-y: auto;
  overflow-x: hidden;
  padding: $spacing-xs 0;

  &::-webkit-scrollbar {
    width: 0;
  }

  :deep(.el-menu) {
    background: transparent !important;
    border: none !important;
  }

  // 基础菜单项样式 - Apple 胶囊布局
  :deep(.el-menu-item),
  :deep(.el-sub-menu__title) {
    display: flex;
    align-items: center;
    height: 44px !important;
    line-height: 44px !important;
    margin: $spacing-xs $spacing-sm !important;
    width: auto !important;
    border-radius: $border-radius-lg !important;
    transition: all $transition-base;
    background: transparent !important;
    color: $text-secondary;
    padding: 0 $spacing-base !important;
    font-size: $font-size-md;
    font-weight: $font-weight-medium;

    &:hover {
      background-color: $hover-bg !important;
      color: $text-primary;
    }

    // 图标样式
    .el-icon {
      width: 24px;
      text-align: center;
      margin-right: $spacing-sm !important;
      font-size: 18px;
      flex-shrink: 0;
    }
  }

  // 选中状态 - Apple 蓝色强调
  :deep(.el-menu-item.is-active) {
    background-color: $selected-bg !important;
    color: $color-primary !important;
    font-weight: $font-weight-semibold;
    box-shadow: 0 1px 3px rgba($color-primary, 0.1);

    .el-icon {
      color: $color-primary;
    }
  }

  :deep(.el-sub-menu__title.is-active) {
    color: $color-primary !important;
    font-weight: $font-weight-semibold;

    .el-icon {
      color: $color-primary;
    }
  }

  // 子菜单样式
  :deep(.el-sub-menu) {
    .el-menu {
      background: transparent !important;
      border: none !important;

      .el-menu-item {
        display: flex;
        align-items: center;
        height: 40px !important;
        line-height: 40px !important;
        font-size: $font-size-base;
        margin: 2px $spacing-sm !important;
        padding: 0 $spacing-base !important;
        border-radius: $border-radius-md !important;
        width: auto !important;
        background: transparent !important;
        color: $text-secondary;
        transition: all $transition-base;

        &:hover {
          background-color: $hover-bg !important;
          color: $text-primary;
        }

        &.is-active {
          background-color: $selected-bg !important;
          color: $color-primary !important;
          font-weight: $font-weight-medium;
        }

        // 子菜单小圆点
        &::before {
          content: '';
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: currentColor;
          opacity: 0.3;
          margin-right: $spacing-sm;
          flex-shrink: 0;
          transition: opacity $transition-fast;
        }

        &.is-active::before {
          opacity: 1;
        }
      }
    }

    // 子菜单标题
    .el-sub-menu__title {
      .el-icon {
        margin-right: $spacing-sm !important;
      }
    }

    // 展开箭头
    .el-sub-menu__icon-arrow {
      color: $text-placeholder;
      transition: all $transition-base;

      &:hover {
        color: $text-secondary;
      }
    }
  }

  // 折叠状态样式
  &.el-menu--collapse {
    :deep(.el-menu-item),
    :deep(.el-sub-menu__title) {
      justify-content: center;
      padding: 0 !important;
      margin: $spacing-xs $spacing-sm !important;

      .el-icon {
        margin-right: 0 !important;
      }

      span {
        display: none;
      }
    }

    :deep(.el-sub-menu) {
      .el-menu {
        display: none !important;
      }
    }
  }
}

@media screen and (max-width: $breakpoint-md) {
  .sidebar {
    transform: translateX(-100%);
    transition: transform $transition-smooth;

    &:not(.collapsed) {
      transform: translateX(0);
      width: 280px;
    }
  }
}
</style>
