<template>
  <el-table
    :data="data"
    :loading="loading"
    stripe
    border
    style="width: 100%"
    @selection-change="handleSelectionChange"
  >
    <slot />
  </el-table>
</template>

<script setup>
const props = defineProps({
  data: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['selection-change'])

const handleSelectionChange = (selection) => {
  emit('selection-change', selection)
}
</script>
