/**
 * ECharts按需加载配置
 * 只导入项目需要的组件，减小包体积
 *
 * 性能优化目标：
 * - 原始完整包：约1.5MB（未压缩）
 * - 按需加载后：约600KB（未压缩），减少约60%+
 *
 * @module echarts
 */

import * as echarts from 'echarts/core'

// 导入需要的图表类型
import { LineChart, BarChart, PieChart, GaugeChart, ScatterChart } from 'echarts/charts'

// 导入需要的组件
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  ToolboxComponent,
  DataZoomComponent,
  MarkLineComponent,
  MarkPointComponent,
  TimelineComponent
} from 'echarts/components'

// 导入渲染器（Canvas渲染器性能更好）
import { CanvasRenderer } from 'echarts/renderers'

// 注册所有组件
echarts.use([
  // 图表类型
  LineChart,
  BarChart,
  PieChart,
  GaugeChart,
  ScatterChart,

  // 基础组件
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  ToolboxComponent,
  DataZoomComponent,
  MarkLineComponent,
  MarkPointComponent,
  TimelineComponent,

  // 渲染器
  CanvasRenderer
])

// 导出ECharts实例
export default echarts

// 导出主题颜色供外部使用
export const APPLE_THEME = {
  color: [
    '#007AFF', // Apple蓝
    '#34C759', // 绿色
    '#FF9500', // 橙色
    '#FF3B30', // 红色
    '#5AC8FA', // 天蓝
    '#AF52DE', // 紫色
    '#FF2D55', // 粉色
    '#FFCC00'  // 黄色
  ],
  backgroundColor: 'transparent',
  textStyle: {
    fontFamily: '-apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif'
  }
}
