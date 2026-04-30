<template>
  <div ref="chartRef" class="sales-chart"></div>
</template>

<script setup>
/**
 * 销售趋势图表组件
 * 使用按需加载的ECharts，减小包体积
 * 使用动态导入优化首屏加载
 *
 * @component SalesTrendChart
 */
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'

// 动态导入 ECharts 以减小初始 bundle 大小
let echarts = null

const { t } = useI18n()

const props = defineProps({
  // 历史销量数据
  historicalData: {
    type: Array,
    default: () => []
  },
  // 预测销量数据
  predictedData: {
    type: Array,
    default: () => []
  }
})

const chartRef = ref(null)
let chart = null

/**
 * 初始化图表
 */
const initChart = async () => {
  if (!chartRef.value) return

  // 动态导入 ECharts
  if (!echarts) {
    echarts = (await import('@/plugins/echarts')).default
  }

  // 销毁旧实例防止内存泄漏
  if (chart) {
    chart.dispose()
    chart = null
  }

  // 创建新图表实例
  chart = echarts.init(chartRef.value)

  // Apple 极简风格配色
  const appleBlue = '#0071E3'
  const applePurple = '#5E5CE6'
  const appleGray = '#86868B'
  const lightGray = '#E5E5EA'
  const bgGray = '#F5F5F7'
  const textPrimary = '#1D1D1F'

  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: lightGray,
      borderWidth: 1,
      borderRadius: 8,
      padding: [12, 16],
      textStyle: {
        color: textPrimary,
        fontSize: 13,
        fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif'
      },
      extraCssText: 'box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);',
      axisPointer: {
        type: 'line',
        lineStyle: {
          color: lightGray,
          width: 1,
          type: 'dashed'
        }
      }
    },
    legend: {
      data: [t('dashboard.historicalSales'), t('dashboard.predictedSales')],
      top: 10,
      right: 10,
      textStyle: {
        color: appleGray,
        fontSize: 12,
        fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif'
      },
      itemWidth: 20,
      itemHeight: 3,
      itemGap: 24
    },
    grid: {
      top: 60,
      right: 20,
      bottom: 40,
      left: 40,
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: props.historicalData.map(d => d.period),
      boundaryGap: false,
      axisLine: {
        show: true,
        lineStyle: {
          color: lightGray,
          width: 1
        }
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        color: appleGray,
        fontSize: 12,
        fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif',
        margin: 12
      },
      splitLine: {
        show: false
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        color: appleGray,
        fontSize: 12,
        fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif',
        margin: 12
      },
      splitLine: {
        show: true,
        lineStyle: {
          color: bgGray,
          width: 1,
          type: 'dashed'
        }
      }
    },
    series: [
      {
        name: t('dashboard.historicalSales'),
        type: 'line',
        data: props.historicalData.map(d => d.quantity),
        smooth: 0.4,
        symbol: 'circle',
        symbolSize: 6,
        showSymbol: false,
        lineStyle: {
          width: 3,
          color: appleBlue,
          cap: 'round',
          join: 'round'
        },
        itemStyle: {
          color: appleBlue,
          borderColor: '#FFFFFF',
          borderWidth: 2
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(0, 113, 227, 0.15)' },
              { offset: 1, color: 'rgba(0, 113, 227, 0)' }
            ]
          }
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderColor: appleBlue,
            borderWidth: 3,
            shadowBlur: 10,
            shadowColor: 'rgba(0, 113, 227, 0.3)'
          }
        }
      },
      {
        name: t('dashboard.predictedSales'),
        type: 'line',
        data: props.predictedData.map(d => d.quantity),
        smooth: 0.4,
        symbol: 'circle',
        symbolSize: 6,
        showSymbol: false,
        lineStyle: {
          width: 3,
          color: applePurple,
          type: 'dashed',
          cap: 'round',
          join: 'round'
        },
        itemStyle: {
          color: applePurple,
          borderColor: '#FFFFFF',
          borderWidth: 2
        },
        emphasis: {
          focus: 'series',
          itemStyle: {
            borderColor: applePurple,
            borderWidth: 3,
            shadowBlur: 10,
            shadowColor: 'rgba(94, 92, 230, 0.3)'
          }
        }
      }
    ]
  }

  chart.setOption(option)
}

/**
 * 处理窗口大小变化
 */
const handleResize = () => {
  if (chart) {
    chart.resize()
  }
}

// 组件挂载时初始化图表
onMounted(async () => {
  await initChart()

  // 响应窗口大小变化
  window.addEventListener('resize', handleResize)
})

// 组件卸载时清理资源
onUnmounted(() => {
  // 移除事件监听
  window.removeEventListener('resize', handleResize)

  // 销毁ECharts实例释放内存
  if (chart) {
    chart.dispose()
    chart = null
  }
})

// 监听数据变化重新渲染
watch(() => [props.historicalData, props.predictedData], () => {
  initChart()
}, { deep: true })
</script>

<style scoped>
.sales-chart {
  width: 100%;
  height: 400px;
}
</style>
