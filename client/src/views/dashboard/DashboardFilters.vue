<template>
  <el-card class="filter-card">
    <el-row :gutter="20" align="middle">
      <el-col :xs="24" :sm="24" :md="10" :lg="10" :xl="10">
        <span class="filter-label">{{ $t('dashboard.timeRange') }}</span>
        <el-date-picker
          v-model="localDateRange"
          type="datetimerange"
          range-separator="~"
          :start-placeholder="$t('common.startDate')"
          :end-placeholder="$t('common.endDate')"
          format="YYYY-MM-DD HH:mm"
          value-format="YYYY-MM-DD HH:mm:ss"
          :shortcuts="dateShortcuts"
          @change="handleChange"
          style="width: 100%"
        />
      </el-col>
      <el-col :xs="24" :sm="24" :md="8" :lg="8" :xl="8">
        <span class="filter-label">{{ $t('inventory.warehouse') }}</span>
        <el-select
          v-model="localWarehouse"
          :placeholder="$t('dashboard.selectWarehouse')"
          clearable
          filterable
          @change="handleChange"
          style="width: 100%"
          :loading="warehouseLoading"
          popper-class="warehouse-select-dropdown"
        >
          <el-option
            v-for="wh in warehouseList"
            :key="wh.warehouse_code"
            :label="`${wh.name} (${wh.warehouse_code})`"
            :value="wh.warehouse_code"
          >
            <div class="warehouse-option">
              <span class="warehouse-name">{{ wh.name }}</span>
              <span class="warehouse-id">{{ wh.warehouse_code }}</span>
            </div>
          </el-option>
        </el-select>
      </el-col>
    </el-row>
  </el-card>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { useI18n } from 'vue-i18n'

const props = defineProps({
  dateRange: { type: Array, default: () => [] },
  selectedWarehouse: { type: String, default: '' },
  warehouseList: { type: Array, default: () => [] },
  warehouseLoading: { type: Boolean, default: false }
})

const emit = defineEmits(['change', 'update:dateRange', 'update:selectedWarehouse'])

const { t } = useI18n()

const localDateRange = ref([...props.dateRange])
const localWarehouse = ref(props.selectedWarehouse)

watch(() => props.dateRange, (val) => { localDateRange.value = [...val] })
watch(() => props.selectedWarehouse, (val) => { localWarehouse.value = val })

const dateShortcuts = computed(() => [
  {
    text: t('dashboard.lastWeek'),
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    }
  },
  {
    text: t('dashboard.lastMonth'),
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
      return [start, end]
    }
  },
  {
    text: t('dashboard.lastThreeMonths'),
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 90)
      return [start, end]
    }
  }
])

const handleChange = () => {
  emit('update:dateRange', localDateRange.value)
  emit('update:selectedWarehouse', localWarehouse.value)
  emit('change')
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables.scss';

.filter-card {
  margin-bottom: $spacing-xl;

  :deep(.el-card__body) {
    padding: $spacing-xl;
  }
}

.warehouse-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;

  .warehouse-name {
    font-weight: $font-weight-medium;
    color: $text-primary;
  }

  .warehouse-id {
    font-size: $font-size-xs;
    color: $text-secondary;
  }
}

:deep(.warehouse-select-dropdown) {
  .el-select-dropdown__item {
    height: auto !important;
    padding: $spacing-sm $spacing-md !important;
    line-height: 1.5 !important;
  }
}
</style>
