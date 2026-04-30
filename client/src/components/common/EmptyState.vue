<template>
  <div class="empty-state">
    <el-empty :description="description" :image-size="imageSize" class="apple-empty">
      <template #action>
        <slot name="action" />
      </template>
      <template #image>
        <div class="custom-empty-image">
          <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
            <circle cx="100" cy="100" r="80" fill="none" stroke="currentColor" stroke-width="2" opacity="0.2"/>
            <circle cx="100" cy="100" r="60" fill="none" stroke="currentColor" stroke-width="2" opacity="0.3"/>
            <circle cx="100" cy="100" r="40" fill="none" stroke="currentColor" stroke-width="2" opacity="0.4"/>
            <path d="M100 60 L100 100 L130 100" stroke="currentColor" stroke-width="2" fill="none" opacity="0.5"/>
          </svg>
        </div>
      </template>
    </el-empty>
  </div>
</template>

<script setup>
defineProps({
  description: {
    type: String,
    default: '暂无数据'
  },
  imageSize: {
    type: Number,
    default: 120
  }
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.empty-state {
  padding: $spacing-4xl 0;
  display: flex;
  justify-content: center;
  align-items: center;
}

.apple-empty {
  :deep(.el-empty__image) {
    opacity: 0.8;
    animation: float 3s ease-in-out infinite;

    svg {
      color: $text-placeholder;
    }
  }

  :deep(.el-empty__description) {
    color: $text-secondary;
    font-size: $font-size-md;
    font-weight: $font-weight-normal;
    margin-top: $spacing-base;
  }

  :deep(.el-empty__action) {
    margin-top: $spacing-lg;
  }
}

.custom-empty-image {
  width: 120px;
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: float 3s ease-in-out infinite;

  svg {
    width: 100%;
    height: 100%;
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-8px);
  }
}
</style>
