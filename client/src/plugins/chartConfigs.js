/**
 * ECharts图表配置模板
 * 提供常用的图表配置，简化图表创建
 *
 * @module chartConfigs
 */

import echarts from './echarts'

/**
 * 获取销售趋势图配置
 *
 * @param {Object} data - 图表数据
 * @param {Object} options - 配置选项
 * @param {string} options.title - 图表标题
 * @param {Array} options.xAxisData - X轴数据
 * @param {Array} options.seriesData - 系列数据
 * @param {string} options.seriesName - 系列名称
 * @returns {Object} ECharts配置对象
 */
export function getSalesTrendConfig(data, options = {}) {
  const {
    title = '销售趋势',
    xAxisData = [],
    seriesData = [],
    seriesName = '销售额'
  } = options

  return {
    title: {
      text: title,
      textStyle: {
        fontSize: 16,
        fontWeight: 600,
        color: '#1D1D1F'
      },
      left: 'left'
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: 'rgba(0, 0, 0, 0.06)',
      borderWidth: 1,
      textStyle: {
        color: '#1D1D1F',
        fontSize: 13
      },
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#007AFF'
        }
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: xAxisData,
      axisLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.06)'
        }
      },
      axisLabel: {
        color: '#86868B',
        fontSize: 12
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
        color: '#86868B',
        fontSize: 12
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.04)'
        }
      }
    },
    series: [
      {
        name: seriesName,
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: {
          width: 2,
          color: '#007AFF'
        },
        itemStyle: {
          color: '#007AFF',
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
              { offset: 0, color: 'rgba(0, 122, 255, 0.15)' },
              { offset: 1, color: 'rgba(0, 122, 255, 0)' }
            ]
          }
        },
        data: seriesData
      }
    ]
  }
}

/**
 * 获取饼图配置
 *
 * @param {Object} data - 图表数据
 * @param {Object} options - 配置选项
 * @param {string} options.title - 图表标题
 * @param {Array} options.seriesData - 系列数据
 * @param {Array} options.radius - 饼图半径
 * @returns {Object} ECharts配置对象
 */
export function getPieChartConfig(data, options = {}) {
  const {
    title = '数据分布',
    seriesData = [],
    radius = ['40%', '70%']
  } = options

  return {
    title: {
      text: title,
      textStyle: {
        fontSize: 16,
        fontWeight: 600,
        color: '#1D1D1F'
      },
      left: 'left'
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: 'rgba(0, 0, 0, 0.06)',
      borderWidth: 1,
      textStyle: {
        color: '#1D1D1F'
      },
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center',
      textStyle: {
        color: '#86868B'
      }
    },
    series: [
      {
        type: 'pie',
        radius: radius,
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 4,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold',
            color: '#1D1D1F'
          }
        },
        labelLine: {
          show: false
        },
        data: seriesData
      }
    ]
  }
}

/**
 * 获取柱状图配置
 *
 * @param {Object} data - 图表数据
 * @param {Object} options - 配置选项
 * @param {string} options.title - 图表标题
 * @param {Array} options.xAxisData - X轴数据
 * @param {Array} options.seriesData - 系列数据
 * @param {string} options.seriesName - 系列名称
 * @returns {Object} ECharts配置对象
 */
export function getBarChartConfig(data, options = {}) {
  const {
    title = '数据对比',
    xAxisData = [],
    seriesData = [],
    seriesName = '数量'
  } = options

  return {
    title: {
      text: title,
      textStyle: {
        fontSize: 16,
        fontWeight: 600,
        color: '#1D1D1F'
      },
      left: 'left'
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: 'rgba(0, 0, 0, 0.06)',
      textStyle: {
        color: '#1D1D1F'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: xAxisData,
      axisLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.06)'
        }
      },
      axisLabel: {
        color: '#86868B'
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
        color: '#86868B'
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.04)'
        }
      }
    },
    series: [
      {
        name: seriesName,
        type: 'bar',
        barWidth: '60%',
        itemStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: '#007AFF' },
              { offset: 1, color: '#0077ED' }
            ]
          },
          borderRadius: [4, 4, 0, 0]
        },
        data: seriesData
      }
    ]
  }
}

/**
 * 获取仪表盘配置
 *
 * @param {Object} options - 配置选项
 * @param {number} options.value - 当前值
 * @param {string} options.name - 指标名称
 * @param {Array} options.range - 范围区间
 * @returns {Object} ECharts配置对象
 */
export function getGaugeChartConfig(options = {}) {
  const {
    value = 0,
    name = '完成率',
    range = [
      { min: 0, max: 30, color: '#FF3B30' },
      { min: 30, max: 70, color: '#FF9500' },
      { min: 70, max: 100, color: '#34C759' }
    ]
  } = options

  return {
    series: [
      {
        type: 'gauge',
        startAngle: 180,
        endAngle: 0,
        center: ['50%', '75%'],
        radius: '90%',
        min: 0,
        max: 100,
        splitNumber: 8,
        axisLine: {
          lineStyle: {
            width: 6,
            color: range.map((item) => [
              item.max / 100,
              item.color
            ])
          }
        },
        pointer: {
          icon: 'path://M12.8,0.7l12,40.1H0.7L12.8,0.7z',
          length: '12%',
          width: 20,
          offsetCenter: [0, '-60%'],
          itemStyle: {
            color: 'auto'
          }
        },
        axisTick: {
          length: 12,
          lineStyle: {
            color: 'auto',
            width: 2
          }
        },
        splitLine: {
          length: 20,
          lineStyle: {
            color: 'auto',
            width: 5
          }
        },
        axisLabel: {
          color: '#464646',
          fontSize: 12,
          distance: -60
        },
        title: {
          offsetCenter: [0, '-10%'],
          fontSize: 16,
          color: '#1D1D1F'
        },
        detail: {
          fontSize: 30,
          offsetCenter: [0, '-35%'],
          valueAnimation: true,
          formatter: function (value) {
            return Math.round(value) + '%'
          },
          color: 'auto'
        },
        data: [
          {
            value: value,
            name: name
          }
        ]
      }
    ]
  }
}

/**
 * 获取散点图配置
 *
 * @param {Object} options - 配置选项
 * @param {Array} options.data - 散点数据
 * @param {string} options.title - 图表标题
 * @returns {Object} ECharts配置对象
 */
export function getScatterChartConfig(options = {}) {
  const {
    data = [],
    title = '数据分布'
  } = options

  return {
    title: {
      text: title,
      textStyle: {
        fontSize: 16,
        fontWeight: 600,
        color: '#1D1D1F'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: 'rgba(0, 0, 0, 0.06)',
      textStyle: {
        color: '#1D1D1F'
      }
    },
    xAxis: {
      type: 'value',
      axisLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.06)'
        }
      },
      axisLabel: {
        color: '#86868B'
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.04)'
        }
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.06)'
        }
      },
      axisLabel: {
        color: '#86868B'
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(0, 0, 0, 0.04)'
        }
      }
    },
    series: [
      {
        type: 'scatter',
        symbolSize: 10,
        itemStyle: {
          color: '#007AFF',
          opacity: 0.8
        },
        data: data
      }
    ]
  }
}

/**
 * 创建图表的工厂函数
 *
 * @param {HTMLElement} dom - DOM元素
 * @param {Object} config - ECharts配置
 * @returns {Object} 图表实例
 */
export function createChartInstance(dom, config) {
  const chart = echarts.init(dom)
  chart.setOption(config)
  return chart
}

/**
 * 响应式调整图表大小
 *
 * @param {Object} chart - 图表实例
 */
export function resizeChart(chart) {
  if (chart && !chart.isDisposed()) {
    chart.resize()
  }
}

/**
 * 销毁图表实例
 *
 * @param {Object} chart - 图表实例
 */
export function disposeChart(chart) {
  if (chart && !chart.isDisposed()) {
    chart.dispose()
  }
}

/**
 * 批量更新图表选项
 *
 * @param {Object} chart - 图表实例
 * @param {Object} options - 新配置
 * @param {boolean} notMerge - 是否不合并
 */
export function updateChartOptions(chart, options, notMerge = false) {
  if (chart && !chart.isDisposed()) {
    chart.setOption(options, notMerge)
  }
}

/**
 * 获取图表实例
 *
 * @param {HTMLElement} dom - DOM元素
 * @returns {Object|null} 图表实例
 */
export function getChartInstance(dom) {
  return echarts.getInstanceByDom(dom)
}
