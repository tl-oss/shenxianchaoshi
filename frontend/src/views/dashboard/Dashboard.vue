<template>
  <div class="dashboard-wrapper">
    <div class="dashboard-header">
      <h2 class="dashboard-title">数据概览</h2>
      <div class="dashboard-actions">
        <el-radio-group v-model="dateRange" size="default">
          <el-radio-button label="today">今日</el-radio-button>
          <el-radio-button label="week">本周</el-radio-button>
          <el-radio-button label="month">本月</el-radio-button>
          <el-radio-button label="year">本年</el-radio-button>
        </el-radio-group>
        <el-button type="primary" @click="refreshData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <el-row :gutter="16" class="stat-cards">
      <el-col :xs="12" :sm="12" :md="6" v-for="item in statCards" :key="item.title">
        <div class="stat-card" :style="{ borderLeftColor: item.color }">
          <div class="stat-icon" :style="{ background: item.bgColor, color: item.color }">
            <el-icon><component :is="item.icon" /></el-icon>
          </div>
          <div class="stat-info">
            <p class="stat-label">{{ item.title }}</p>
            <p class="stat-value">{{ item.value }}</p>
            <p class="stat-trend" :class="item.trend >= 0 ? 'up' : 'down'">
              <el-icon><component :is="item.trend >= 0 ? 'Top' : 'Bottom'" /></el-icon>
              {{ Math.abs(item.trend) }}%
              <span>较昨日</span>
            </p>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="chart-row">
      <el-col :lg="16" :md="12" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>销售额趋势</h3>
            <el-tag type="success">近30天</el-tag>
          </div>
          <div ref="salesChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :lg="8" :md="12" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>热销商品TOP10</h3>
          </div>
          <div ref="hotProductsChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="chart-row">
      <el-col :lg="8" :md="12" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>用户增长</h3>
          </div>
          <div ref="userGrowthChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :lg="8" :md="12" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>订单统计</h3>
          </div>
          <div ref="orderChartRef" class="chart-container"></div>
        </div>
      </el-col>
      <el-col :lg="8" :md="24" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>分类销售占比</h3>
          </div>
          <div ref="categoryChartRef" class="chart-container"></div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="chart-row">
      <el-col :lg="12" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>最近订单</h3>
            <el-button type="primary" link @click="goToOrders">查看全部</el-button>
          </div>
          <el-table :data="recentOrders" style="width: 100%" size="small">
            <el-table-column prop="orderNo" label="订单号" width="140" />
            <el-table-column prop="customer" label="客户" width="100" />
            <el-table-column prop="amount" label="金额" width="100">
              <template #default="{ row }">
                <span class="amount">¥{{ row.amount }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{ row }">
                <StatusTag :status="row.status" type="order" size="small" />
              </template>
            </el-table-column>
            <el-table-column prop="createTime" label="时间" />
          </el-table>
        </div>
      </el-col>
      <el-col :lg="12" :xs="24">
        <div class="chart-card">
          <div class="chart-header">
            <h3>待处理事项</h3>
          </div>
          <el-timeline>
            <el-timeline-item
              v-for="(item, index) in todoList"
              :key="index"
              :timestamp="item.time"
              :type="item.type"
            >
              <el-card class="todo-card">
                <div class="todo-content">
                  <span class="todo-title">{{ item.title }}</span>
                  <el-tag size="small" :type="item.tagType">{{ item.tag }}</el-tag>
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import {
  ShoppingCart,
  User,
  Money,
  Box,
  Refresh,
  Top,
  Bottom
} from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import { getDashboardData, getSalesTrend, getHotProducts, getUserGrowth } from '@/api/statistics'

const router = useRouter()
const dateRange = ref('week')
const loading = ref(false)

const salesChartRef = ref(null)
const hotProductsChartRef = ref(null)
const userGrowthChartRef = ref(null)
const orderChartRef = ref(null)
const categoryChartRef = ref(null)

let salesChart = null
let hotProductsChart = null
let userGrowthChart = null
let orderChart = null
let categoryChart = null

const statCards = ref([
  { title: '销售额', value: '¥128,560', trend: 12.5, icon: 'Money', color: '#67c23a', bgColor: 'rgba(103, 194, 58, 0.1)' },
  { title: '订单数', value: '1,256', trend: 8.3, icon: 'ShoppingCart', color: '#409eff', bgColor: 'rgba(64, 158, 255, 0.1)' },
  { title: '用户数', value: '8,956', trend: 15.2, icon: 'User', color: '#e6a23c', bgColor: 'rgba(230, 162, 60, 0.1)' },
  { title: '商品数', value: '3,420', trend: -2.1, icon: 'Goods', color: '#f56c6c', bgColor: 'rgba(245, 108, 108, 0.1)' }
])

const recentOrders = ref([
  { orderNo: '202405250001', customer: '张三', amount: 128.50, status: 1, createTime: '2024-05-25 10:30' },
  { orderNo: '202405250002', customer: '李四', amount: 256.00, status: 2, createTime: '2024-05-25 10:15' },
  { orderNo: '202405250003', customer: '王五', amount: 89.90, status: 3, createTime: '2024-05-25 09:45' },
  { orderNo: '202405250004', customer: '赵六', amount: 358.00, status: 0, createTime: '2024-05-25 09:30' },
  { orderNo: '202405250005', customer: '孙七', amount: 168.80, status: 4, createTime: '2024-05-25 09:00' }
])

const todoList = ref([
  { title: '您有3个新订单待处理', time: '10分钟前', type: 'primary', tag: '新订单', tagType: 'primary' },
  { title: '商品库存预警：西红柿即将缺货', time: '30分钟前', type: 'warning', tag: '库存预警', tagType: 'warning' },
  { title: '用户申请退款，请及时处理', time: '1小时前', type: 'danger', tag: '退款申请', tagType: 'danger' },
  { title: '系统将于今晚23:00进行维护', time: '2小时前', type: 'info', tag: '系统通知', tagType: 'info' }
])

const initSalesChart = () => {
  if (!salesChartRef.value) return
  salesChart = echarts.init(salesChartRef.value)
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: ['销售额', '订单数'],
      top: 0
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
      data: ['5/1', '5/5', '5/10', '5/15', '5/20', '5/25']
    },
    yAxis: [
      {
        type: 'value',
        name: '销售额(元)',
        axisLabel: { formatter: '{value}' }
      },
      {
        type: 'value',
        name: '订单数',
        axisLabel: { formatter: '{value}' }
      }
    ],
    series: [
      {
        name: '销售额',
        type: 'line',
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(103, 194, 58, 0.3)' },
            { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
          ])
        },
        lineStyle: { color: '#67c23a', width: 2 },
        itemStyle: { color: '#67c23a' },
        data: [5200, 6800, 7500, 8200, 9800, 12500]
      },
      {
        name: '订单数',
        type: 'line',
        smooth: true,
        yAxisIndex: 1,
        lineStyle: { color: '#409eff', width: 2 },
        itemStyle: { color: '#409eff' },
        data: [120, 156, 178, 192, 220, 285]
      }
    ]
  }
  salesChart.setOption(option)
}

const initHotProductsChart = () => {
  if (!hotProductsChartRef.value) return
  hotProductsChart = echarts.init(hotProductsChartRef.value)
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      axisLabel: { show: false }
    },
    yAxis: {
      type: 'category',
      data: ['西红柿', '黄瓜', '苹果', '香蕉', '白菜', '土豆', '胡萝卜', '橙子', '葡萄', '西瓜'],
      inverse: true,
      axisLabel: { width: 60, overflow: 'truncate' }
    },
    series: [
      {
        type: 'bar',
        barWidth: '60%',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#67c23a' },
            { offset: 1, color: '#95d475' }
          ]),
          borderRadius: [0, 4, 4, 0]
        },
        label: {
          show: true,
          position: 'right',
          formatter: '{c}'
        },
        data: [520, 480, 450, 420, 380, 350, 320, 290, 260, 230]
      }
    ]
  }
  hotProductsChart.setOption(option)
}

const initUserGrowthChart = () => {
  if (!userGrowthChartRef.value) return
  userGrowthChart = echarts.init(userGrowthChartRef.value)
  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['新增用户', '活跃用户'],
      top: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '18%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '新增用户',
        type: 'bar',
        itemStyle: { color: '#e6a23c', borderRadius: [4, 4, 0, 0] },
        data: [120, 132, 101, 134, 90, 230, 210]
      },
      {
        name: '活跃用户',
        type: 'line',
        smooth: true,
        lineStyle: { color: '#67c23a', width: 2 },
        itemStyle: { color: '#67c23a' },
        data: [220, 182, 191, 234, 290, 330, 310]
      }
    ]
  }
  userGrowthChart.setOption(option)
}

const initOrderChart = () => {
  if (!orderChartRef.value) return
  orderChart = echarts.init(orderChartRef.value)
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 6,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: { show: false },
        emphasis: {
          label: { show: true, fontSize: 14, fontWeight: 'bold' }
        },
        labelLine: { show: false },
        data: [
          { value: 1048, name: '已完成', itemStyle: { color: '#67c23a' } },
          { value: 735, name: '待发货', itemStyle: { color: '#409eff' } },
          { value: 580, name: '待收货', itemStyle: { color: '#e6a23c' } },
          { value: 484, name: '待支付', itemStyle: { color: '#f56c6c' } },
          { value: 300, name: '已取消', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  orderChart.setOption(option)
}

const initCategoryChart = () => {
  if (!categoryChartRef.value) return
  categoryChart = echarts.init(categoryChartRef.value)
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    series: [
      {
        type: 'pie',
        radius: '60%',
        center: ['50%', '50%'],
        itemStyle: {
          borderRadius: 6,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          formatter: '{b}\n{d}%'
        },
        data: [
          { value: 335, name: '蔬菜', itemStyle: { color: '#67c23a' } },
          { value: 310, name: '水果', itemStyle: { color: '#409eff' } },
          { value: 234, name: '肉类', itemStyle: { color: '#f56c6c' } },
          { value: 135, name: '海鲜', itemStyle: { color: '#e6a23c' } },
          { value: 148, name: '蛋奶', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }
  categoryChart.setOption(option)
}

const resizeCharts = () => {
  salesChart?.resize()
  hotProductsChart?.resize()
  userGrowthChart?.resize()
  orderChart?.resize()
  categoryChart?.resize()
}

const refreshData = async () => {
  loading.value = true
  try {
    await loadDashboardData()
    initCharts()
  } finally {
    loading.value = false
  }
}

const loadDashboardData = async () => {
  try {
    const res = await getDashboardData()
    const data = res.data
    statCards.value = [
      { title: '销售额', value: `¥${data.salesAmount?.toLocaleString() || '0'}`, trend: data.salesTrend || 0, icon: 'Money', color: '#67c23a', bgColor: 'rgba(103, 194, 58, 0.1)' },
      { title: '订单数', value: data.orderCount?.toLocaleString() || '0', trend: data.orderTrend || 0, icon: 'ShoppingCart', color: '#409eff', bgColor: 'rgba(64, 158, 255, 0.1)' },
      { title: '用户数', value: data.userCount?.toLocaleString() || '0', trend: data.userTrend || 0, icon: 'User', color: '#e6a23c', bgColor: 'rgba(230, 162, 60, 0.1)' },
      { title: '商品数', value: data.productCount?.toLocaleString() || '0', trend: data.productTrend || 0, icon: 'Goods', color: '#f56c6c', bgColor: 'rgba(245, 108, 108, 0.1)' }
    ]
  } catch (error) {
    console.error('Load dashboard data error:', error)
  }
}

const initCharts = () => {
  nextTick(() => {
    initSalesChart()
    initHotProductsChart()
    initUserGrowthChart()
    initOrderChart()
    initCategoryChart()
  })
}

const goToOrders = () => {
  router.push('/order/list')
}

watch(dateRange, () => {
  refreshData()
})

onMounted(() => {
  loadDashboardData()
  initCharts()
  window.addEventListener('resize', resizeCharts)
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeCharts)
  salesChart?.dispose()
  hotProductsChart?.dispose()
  userGrowthChart?.dispose()
  orderChart?.dispose()
  categoryChart?.dispose()
})
</script>

<style lang="scss" scoped>
.dashboard-wrapper {
  padding: 0;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;

  .dashboard-title {
    font-size: 20px;
    font-weight: 600;
    color: #333;
    margin: 0;
  }

  .dashboard-actions {
    display: flex;
    gap: 12px;
    align-items: center;
  }
}

.stat-cards {
  margin-bottom: 16px;
}

.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  border-left: 4px solid #67c23a;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s;
  margin-bottom: 16px;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  }

  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;

    .el-icon {
      font-size: 28px;
    }
  }

  .stat-info {
    flex: 1;

    .stat-label {
      font-size: 14px;
      color: #999;
      margin-bottom: 4px;
    }

    .stat-value {
      font-size: 24px;
      font-weight: 600;
      color: #333;
      margin-bottom: 4px;
    }

    .stat-trend {
      font-size: 12px;
      display: flex;
      align-items: center;
      gap: 4px;

      &.up {
        color: #67c23a;
      }

      &.down {
        color: #f56c6c;
      }

      span {
        color: #999;
      }
    }
  }
}

.chart-row {
  margin-bottom: 16px;
}

.chart-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  height: 360px;
  margin-bottom: 16px;

  .chart-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;

    h3 {
      font-size: 16px;
      font-weight: 600;
      color: #333;
      margin: 0;
    }
  }

  .chart-container {
    width: 100%;
    height: calc(100% - 50px);
  }
}

.amount {
  color: #67c23a;
  font-weight: 500;
}

.todo-card {
  border: none;
  background: #f5f7fa;

  :deep(.el-card__body) {
    padding: 12px 16px;
  }

  .todo-content {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .todo-title {
      font-size: 14px;
      color: #333;
    }
  }
}

:deep(.el-timeline-item__wrapper) {
  padding-bottom: 12px;
}
</style>
