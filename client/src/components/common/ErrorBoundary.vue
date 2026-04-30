<template>
  <div class="error-boundary">
    <el-result
      v-if="!isCollapsed"
      icon="error"
      :title="title"
      :sub-title="description"
    >
      <template #extra>
        <el-button type="primary" @click="handleReload">
          {{ $t('common.refresh') }}
        </el-button>
        <el-button @click="handleCollapse">
          {{ $t('common.errorInfo.hideDetails') }}
        </el-button>
      </template>
    </el-result>
    <div v-else class="error-collapsed" @click="handleExpand">
      <el-icon><WarningFilled /></el-icon>
      <span>{{ $t('common.errorInfo.componentError') }}</span>
      <el-button size="small" text>
        {{ $t('common.errorInfo.showDetails') }}
      </el-button>
    </div>
    <pre v-if="showDetails" class="error-details">{{ errorInfo }}</pre>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { WarningFilled } from '@element-plus/icons-vue'

const props = defineProps({
  error: {
    type: Object,
    default: () => ({ message: 'Unknown error', stack: '' })
  },
  title: {
    type: String,
    default: '组件加载失败'
  },
  description: {
    type: String,
    default: '抱歉，组件发生了错误'
  }
})

const isCollapsed = ref(false)
const showDetails = ref(false)

const errorInfo = computed(() => {
  const err = props.error
  return err?.stack || err?.message || String(err)
})

const handleReload = () => {
  window.location.reload()
}

const handleCollapse = () => {
  isCollapsed.value = true
  showDetails.value = false
}

const handleExpand = () => {
  isCollapsed.value = false
  showDetails.value = true
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.error-boundary {
  padding: $spacing-xl;
  background: $bg-card;
  border-radius: $border-radius-lg;
  border: 1px solid $color-danger;
  margin: $spacing-md 0;

  .error-collapsed {
    display: flex;
    align-items: center;
    gap: $spacing-sm;
    padding: $spacing-base;
    cursor: pointer;
    color: $color-danger;
    font-size: $font-size-sm;

    &:hover {
      background: $hover-bg;
      border-radius: $border-radius-md;
    }

    .el-icon {
      font-size: 18px;
    }
  }

  .error-details {
    margin-top: $spacing-lg;
    padding: $spacing-lg;
    background: $bg-secondary;
    border-radius: $border-radius-md;
    font-family: $font-family-mono;
    font-size: $font-size-xs;
    color: $text-secondary;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 200px;
    overflow-y: auto;
  }
}
</style>