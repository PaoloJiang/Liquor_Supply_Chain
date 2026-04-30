<template>
  <div class="layout" :class="{ 'sidebar-collapsed': isCollapsed }">
    <Sidebar />
    <div class="main-wrapper">
      <Header />
      <div class="content-area">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * 布局组件
 * 提供全局布局结构，包括侧边栏、头部和内容区域
 *
 * @component Layout
 */
import { computed, onMounted, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
import { prefetchTasks } from '@/services/dataPrefetch'
import { warehouseAPI } from '@/api/warehouse'
import { authAPI } from '@/api/auth'
import Sidebar from '@/components/common/Sidebar.vue'
import Header from '@/components/common/Header.vue'

const appStore = useAppStore()
const authStore = useAuthStore()

// 侧边栏折叠状态
const isCollapsed = computed(() => appStore.sidebarCollapsed)

/**
 * 预取全局数据
 * 在用户登录后预先获取常用数据，提升页面加载速度
 */
const prefetchGlobalData = async () => {
  if (!authStore.isLoggedIn) return

  try {
    console.log('Starting global data prefetch...')
    
    // 静默预取，不阻塞渲染
    const [warehousesResult, userResult] = await Promise.allSettled([
      prefetchTasks.warehouses(() => warehouseAPI.getAll()),
      prefetchTasks.currentUser(() => authAPI.getCurrentUser())
    ])
    
    if (warehousesResult.status === 'fulfilled') {
      console.log('Warehouses prefetched successfully:', warehousesResult.value)
    } else {
      console.warn('Warehouses prefetch failed:', warehousesResult.reason)
    }
    
    if (userResult.status === 'fulfilled') {
      console.log('Current user prefetched successfully:', userResult.value)
    } else {
      console.warn('Current user prefetch failed:', userResult.reason)
    }
  } catch (error) {
    console.warn('预取数据失败:', error)
  }
}

// 监听登录状态变化
watch(
  () => authStore.isLoggedIn,
  (isLoggedIn) => {
    if (isLoggedIn) {
      prefetchGlobalData()
    }
  },
  { immediate: true }
)

// 组件挂载时预取数据
onMounted(() => {
  prefetchGlobalData()
})
</script>

<style scoped lang="scss">
.layout {
  display: flex;
  height: 100vh;
  --sidebar-width: 220px;
  --sidebar-collapsed-width: 64px;
  transition: all var(--transition-duration) var(--transition-function);

  &.sidebar-collapsed {
    --sidebar-width: 64px;
  }
}

.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  margin-left: var(--sidebar-width);
  transition: margin-left var(--transition-duration) var(--transition-function);
  min-width: 0;
  overflow: hidden;
}

.sidebar-collapsed .main-wrapper {
  margin-left: var(--sidebar-collapsed-width);
}

.content-area {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-lg);
  background-color: var(--bg-color);
}

@media screen and (max-width: 768px) {
  .layout {
    --sidebar-width: 0px;
  }

  .main-wrapper {
    margin-left: 0;
  }
}
</style>
