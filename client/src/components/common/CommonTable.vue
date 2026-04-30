<template>
  <div class="common-table">
    <el-table
      :data="data"
      :loading="loading"
      v-bind="$attrs"
      stripe
      border
    >
      <slot />
    </el-table>
    <div class="pagination-wrapper" v-if="showPagination">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  data: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  total: { type: Number, default: 0 },
  page: { type: Number, default: 1 },
  pageSize: { type: Number, default: 10 },
  showPagination: { type: Boolean, default: true }
})

const emit = defineEmits(['update:page', 'update:pageSize', 'page-change', 'size-change'])

const currentPage = computed({
  get: () => props.page,
  set: (val) => emit('update:page', val)
})

const pageSize = computed({
  get: () => props.pageSize,
  set: (val) => emit('update:pageSize', val)
})

const handlePageChange = (page) => emit('page-change', page)
const handleSizeChange = (size) => emit('size-change', size)
</script>

<style scoped>
.common-table { width: 100%; }
.pagination-wrapper { margin-top: 16px; display: flex; justify-content: flex-end; }
</style>
