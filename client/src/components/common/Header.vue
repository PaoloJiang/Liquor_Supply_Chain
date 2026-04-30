<template>
  <header class="header">
    <div class="header-left">
      <el-button text @click="toggleSidebar" class="collapse-btn">
        <el-icon size="20">
          <Fold v-if="!isCollapsed" />
          <Expand v-else />
        </el-icon>
      </el-button>
      <el-breadcrumb separator="/" class="apple-breadcrumb">
        <el-breadcrumb-item :to="{ path: '/' }">{{ $t('common.home') }}</el-breadcrumb-item>
        <el-breadcrumb-item v-if="currentRoute !== '/'">{{ getPageTitle }}</el-breadcrumb-item>
      </el-breadcrumb>
    </div>
    <div class="header-right">
      <!-- Language Switcher -->
      <el-dropdown @command="handleLanguageChange" trigger="click" class="language-dropdown">
        <span class="language-trigger">
          <el-icon><Document /></el-icon>
          <span class="language-text">{{ currentLanguage === 'zh-CN' ? '中文' : 'EN' }}</span>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="zh-CN" :class="{ 'is-active': currentLanguage === 'zh-CN' }">
              中文
            </el-dropdown-item>
            <el-dropdown-item command="en-US" :class="{ 'is-active': currentLanguage === 'en-US' }">
              English
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>

      <el-dropdown @command="handleCommand" trigger="click">
        <span class="user-info">
          <el-avatar :size="32" class="user-avatar">
            {{ user?.username?.[0]?.toUpperCase() || 'U' }}
          </el-avatar>
          <span class="username">{{ user?.username }}</span>
          <el-icon class="dropdown-icon"><ArrowDown /></el-icon>
        </span>
        <template #dropdown>
          <el-dropdown-menu class="apple-dropdown-menu">
            <el-dropdown-item command="profile" class="dropdown-item">
              <el-icon><User /></el-icon>
              <span>{{ $t('profile.title') }}</span>
            </el-dropdown-item>
            <el-dropdown-item command="settings" class="dropdown-item">
              <el-icon><Setting /></el-icon>
              <span>{{ $t('menu.settings') }}</span>
            </el-dropdown-item>
            <el-dropdown-item command="logout" divided class="dropdown-item logout-item">
              <el-icon><SwitchButton /></el-icon>
              <span>{{ $t('system.logout') }}</span>
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Fold, Expand, ArrowDown, User, Setting, SwitchButton, Document } from '@element-plus/icons-vue'
import { useAppStore } from '@/stores/app'
import { useAuthStore } from '@/stores/auth'
import { setLanguage, getLanguage } from '@/locales'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()
const authStore = useAuthStore()

const isCollapsed = computed(() => appStore.sidebarCollapsed)
const currentRoute = computed(() => route.path)
const user = computed(() => authStore.user)
const currentLanguage = computed(() => getLanguage())

const routeMap = {
  '/': { zh: '智能看板', en: 'Dashboard' },
  '/products': { zh: '商品管理', en: 'Products' },
  '/inventory/in': { zh: '入库管理', en: 'Inbound' },
  '/inventory/out': { zh: '出库管理', en: 'Outbound' },
  '/inventory/transfer': { zh: '调拨管理', en: 'Transfers' },
  '/inventory/batch': { zh: '大批量销售', en: 'Batch Sales' },
  '/sales': { zh: '零售记录', en: 'Sales' },
  '/warehouses': { zh: '仓库管理', en: 'Warehouses' },
  '/suppliers': { zh: '供应商管理', en: 'Suppliers' },
  '/customers': { zh: '客户管理', en: 'Customers' },
  '/users': { zh: '用户管理', en: 'Users' },
  '/activity-logs': { zh: '活动日志', en: 'Activity Logs' },
  '/data': { zh: '数据导入导出', en: 'Data Import/Export' },
  '/ml-admin': { zh: 'ML模型管理', en: 'ML Models' },
  '/replenishment': { zh: '智能补货', en: 'Replenishment' },
  '/settings': { zh: '系统设置', en: 'Settings' }
}

const getPageTitle = computed(() => {
  const title = routeMap[currentRoute.value]
  if (!title) return ''
  return currentLanguage.value === 'zh-CN' ? title.zh : title.en
})

const toggleSidebar = () => {
  appStore.toggleSidebar()
}

const handleLanguageChange = (lang) => {
  setLanguage(lang)
}

const handleCommand = async (command) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm(
        currentLanguage.value === 'zh-CN' ? '确定要退出登录吗？' : 'Are you sure you want to logout?',
        currentLanguage.value === 'zh-CN' ? '提示' : 'Confirm',
        {
          confirmButtonText: currentLanguage.value === 'zh-CN' ? '确定' : 'Confirm',
          cancelButtonText: currentLanguage.value === 'zh-CN' ? '取消' : 'Cancel',
          type: 'warning'
        }
      )
      authStore.logout()
      router.push('/login')
      ElMessage.success(currentLanguage.value === 'zh-CN' ? '已退出登录' : 'Logged out successfully')
    } catch {
      // User cancelled
    }
  } else if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'settings') {
    router.push('/settings')
  }
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.header {
  height: $header-height;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 $spacing-xl;
  position: sticky;
  top: 0;
  z-index: $z-index-sticky;

  // Apple 毛玻璃效果
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  background: rgba(255, 255, 255, 0.85);
  border-bottom: 1px solid $border-light;
  transition: all $transition-base;
}

.header-left {
  display: flex;
  align-items: center;
  gap: $spacing-base;

  .collapse-btn {
    padding: 8px;
    border-radius: $border-radius-base;
    transition: all $transition-base;
    color: $text-primary;

    &:hover {
      background-color: $hover-bg;
    }

    &:active {
      transform: scale(0.95);
    }

    :deep(.el-icon) {
      color: $text-primary;
      transition: color $transition-fast;
    }
  }

  .apple-breadcrumb {
    font-size: $font-size-md;

    :deep(.el-breadcrumb__inner) {
      color: $text-secondary;
      font-weight: $font-weight-normal;
      transition: color $transition-fast;

      &.is-link:hover {
        color: $color-primary;
        font-weight: $font-weight-medium;
      }
    }

    :deep(.el-breadcrumb__separator) {
      color: $text-placeholder;
    }
  }
}

.header-right {
  display: flex;
  align-items: center;
  gap: $spacing-base;

  .language-dropdown {
    .language-trigger {
      display: flex;
      align-items: center;
      gap: 4px;
      padding: 6px 12px;
      border-radius: $border-radius-base;
      cursor: pointer;
      transition: all $transition-base;
      color: $text-secondary;
      font-size: $font-size-sm;

      &:hover {
        background: $hover-bg;
        color: $text-primary;
      }

      .language-text {
        font-weight: $font-weight-medium;
      }
    }
  }

  .user-info {
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    cursor: pointer;
    padding: $spacing-xs $spacing-base;
    border-radius: $border-radius-lg;
    transition: all $transition-base;
    user-select: none;

    &:hover {
      background: $hover-bg;

      .username {
        color: $color-primary;
      }

      .dropdown-icon {
        color: $color-primary;
      }
    }

    &:active {
      transform: scale(0.98);
    }

    .user-avatar {
      background: linear-gradient(135deg, $color-primary, #3395FF);
      font-weight: $font-weight-semibold;
      font-size: $font-size-md;
      transition: all $transition-base;

      &:hover {
        transform: scale(1.05);
        box-shadow: 0 2px 8px rgba($color-primary, 0.3);
      }
    }

    .username {
      color: $text-primary;
      font-weight: $font-weight-medium;
      font-size: $font-size-md;
      transition: all $transition-fast;

      @media screen and (max-width: $breakpoint-md) {
        display: none;
      }
    }

    .dropdown-icon {
      color: $text-secondary;
      font-size: $font-size-xs;
      transition: all $transition-fast;

      @media screen and (max-width: $breakpoint-md) {
        display: none;
      }
    }
  }
}

.apple-dropdown-menu {
  min-width: 180px;
  border-radius: $border-radius-lg;
  box-shadow: $shadow-lg;
  border: none;
  background: $bg-card;
  padding: $spacing-xs;

  :deep(.el-dropdown-menu__item) {
    border-radius: $border-radius-md;
    padding: 10px 12px;
    color: $text-primary;
    font-size: $font-size-md;
    font-weight: $font-weight-normal;
    transition: all $transition-fast;

    &:hover {
      background-color: $hover-bg;
      color: $text-primary;
    }

    .el-icon {
      margin-right: $spacing-sm;
      color: $text-secondary;
      transition: color $transition-fast;
    }

    &:hover .el-icon {
      color: $color-primary;
    }

    &.logout-item:hover .el-icon {
      color: $color-danger;
    }
  }
}

@media screen and (max-width: $breakpoint-md) {
  .header {
    padding: 0 $spacing-base;
  }

  .apple-breadcrumb {
    display: none;
  }
}
</style>
