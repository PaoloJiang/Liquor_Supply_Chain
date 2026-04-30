<template>
  <div class="not-found">
    <el-result
      icon="warning"
      :title="$t('common.notFound')"
      :sub-title="$t('common.notFoundDesc')"
    >
      <template #extra>
        <el-button type="primary" @click="$router.push('/')">
          {{ $t('common.backHome') }}
        </el-button>
      </template>
    </el-result>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.not-found {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
}
</style>
