<template>
  <div class="loading-wrapper">
    <div v-if="loading" class="loading-overlay" :style="{ backgroundColor: overlayColor }">
      <div class="loading-content">
        <el-skeleton
          v-if="skeleton"
          :rows="skeletonRows"
          :animated="animated"
          :loading="true"
          class="skeleton-loader"
        >
          <template #template>
            <div v-for="(item, index) in skeletonItems" :key="index" class="skeleton-item">
              <el-skeleton-item :variant="item.variant" class="skeleton-block" />
            </div>
          </template>
        </el-skeleton>
        <div v-else class="spinner-container">
          <div class="liquor-spinner">
            <div class="spinner-ring"></div>
            <div class="spinner-ring"></div>
            <div class="spinner-ring"></div>
            <div class="spinner-ring"></div>
          </div>
          <p v-if="text" class="loading-text">{{ text }}</p>
        </div>
      </div>
    </div>
    <slot />
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false
  },
  skeleton: {
    type: Boolean,
    default: false
  },
  skeletonRows: {
    type: Number,
    default: 3
  },
  animated: {
    type: Boolean,
    default: true
  },
  text: {
    type: String,
    default: '加载中...'
  },
  skeletonItems: {
    type: Array,
    default: () => [
      { variant: 'text', width: '60%' },
      { variant: 'text', width: '100%' },
      { variant: 'text', width: '80%' }
    ]
  }
})

const overlayColor = computed(() => 'rgba(13, 13, 13, 0.85)')
</script>

<style scoped lang="scss">
.loading-wrapper {
  position: relative;
  width: 100%;
  min-height: 200px;
}

.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  border-radius: inherit;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-lg);
}

.skeleton-loader {
  width: 100%;
  max-width: 400px;
  padding: var(--spacing-lg);
  background: var(--bg-card);
  border-radius: var(--border-radius);

  :deep(.el-skeleton__item) {
    background: linear-gradient(90deg, var(--bg-secondary) 25%, var(--border-light) 50%, var(--bg-secondary) 75%);
    background-size: 400% 100%;
    animation: skeleton-loading 1.4s ease infinite;
  }

  :deep(.el-skeleton__text) {
    height: 14px;
    border-radius: var(--border-radius-sm);
  }

  :deep(.el-skeleton__button) {
    height: 32px;
    border-radius: var(--border-radius-sm);
  }

  :deep(.el-skeleton__card) {
    border-radius: var(--border-radius);
  }
}

@keyframes skeleton-loading {
  0% {
    background-position: 100% 50%;
  }
  100% {
    background-position: 0 50%;
  }
}

.spinner-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-lg);
}

.liquor-spinner {
  position: relative;
  width: 50px;
  height: 50px;

  .spinner-ring {
    position: absolute;
    width: 100%;
    height: 100%;
    border: 3px solid transparent;
    border-top-color: var(--gold-accent);
    border-radius: 50%;
    animation: liquor-spin 1.2s cubic-bezier(0.5, 0, 0.5, 1) infinite;

    &:nth-child(1) {
      animation-delay: -0.45s;
    }

    &:nth-child(2) {
      animation-delay: -0.3s;
      border-top-color: var(--primary-color);
    }

    &:nth-child(3) {
      animation-delay: -0.15s;
      border-top-color: var(--gold-light);
    }

    &:nth-child(4) {
      border-top-color: var(--primary-light);
    }
  }
}

@keyframes liquor-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}

.loading-text {
  color: var(--gold-accent);
  font-size: var(--font-size-sm);
  margin: 0;
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.6;
  }
  50% {
    opacity: 1;
  }
}
</style>
