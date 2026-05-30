<template>
  <div class="order-list-wrapper">
    <div class="filter-card">
      <el-form :model="queryParams" :inline="true" label-width="80px">
        <el-form-item label="订单号">
          <el-input
            v-model="queryParams.orderNo"
            placeholder="请输入订单号"
            clearable
            style="width: 200px"
            @keyup.enter="handleQuery"
          />
        </el-form-item>
        <el-form-item label="下单人">
          <el-input
            v-model="queryParams.customerName"
            placeholder="请输入下单人"
            clearable
            style="width: 150px"
            @keyup.enter="handleQuery"
          />
        </el-form-item>
        <el-form-item label="下单时间">
          <el-date-picker
            v-model="queryParams.dateRange"
            type="daterange"
            value-format="YYYY-MM-DD"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 280px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleQuery">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="table-card">
      <div class="table-header">
        <div class="table-title">
          <el-icon><Document /></el-icon>
          <span>订单管理</span>
        </div>
        <div class="table-actions">
          <el-button type="success" @click="handleExport">
            <el-icon><Download /></el-icon>
            导出订单
          </el-button>
        </div>
      </div>

      <el-tabs v-model="activeTab" class="order-tabs" @tab-change="handleTabChange">
        <el-tab-pane label="全部订单" name="all" />
        <el-tab-pane label="待支付" name="0" />
        <el-tab-pane label="待发货" name="1" />
        <el-tab-pane label="待收货" name="2" />
        <el-tab-pane label="已完成" name="3" />
        <el-tab-pane label="已取消" name="4" />
        <el-tab-pane label="退款中" name="5" />
      </el-tabs>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="orderNo" label="订单号" width="160" />
        <el-table-column label="商品信息" min-width="280">
          <template #default="{ row }">
            <div class="product-info" v-for="item in row.items" :key="item.id">
              <el-image
                :src="item.productImage || 'https://placehold.co/50x50'"
                fit="cover"
                class="product-image"
              />
              <div class="product-detail">
                <p class="product-name">{{ item.productName }}</p>
                <p class="product-spec">
                  <span>¥{{ item.price?.toFixed(2) }}</span>
                  <span>x{{ item.quantity }}</span>
                </p>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="customerName" label="下单人" width="100" />
        <el-table-column label="订单金额" width="110" align="right">
          <template #default="{ row }">
            <span class="amount">¥{{ row.totalAmount?.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="支付方式" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.payMethod === 1">微信支付</span>
            <span v-else-if="row.payMethod === 2">支付宝</span>
            <span v-else-if="row.payMethod === 3">余额支付</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <StatusTag :status="row.status" type="order" />
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="下单时间" width="160" />
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">
              详情
            </el-button>
            <el-button
              v-if="row.status === 0"
              type="warning"
              link
              size="small"
              @click="handleUpdateStatus(row, 1)"
            >
              确认支付
            </el-button>
            <el-button
              v-if="row.status === 1"
              type="primary"
              link
              size="small"
              @click="handleDeliver(row)"
            >
              发货
            </el-button>
            <el-button
              v-if="row.status === 2"
              type="success"
              link
              size="small"
              @click="handleUpdateStatus(row, 3)"
            >
              完成
            </el-button>
            <el-button
              v-if="row.status === 0 || row.status === 1"
              type="danger"
              link
              size="small"
              @click="handleCancel(row)"
            >
              取消
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <Pagination
        v-model:page="queryParams.page"
        v-model:size="queryParams.size"
        :total="total"
        @change="getList"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Download, Document } from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import Pagination from '@/components/Pagination.vue'
import {
  getOrderList,
  updateOrderStatus,
  cancelOrder,
  exportOrders
} from '@/api/order'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const activeTab = ref('all')

const queryParams = reactive({
  page: 1,
  size: 10,
  orderNo: '',
  customerName: '',
  status: '',
  dateRange: []
})

const getList = async () => {
  loading.value = true
  try {
    const params = {
      ...queryParams,
      startDate: queryParams.dateRange?.[0] || '',
      endDate: queryParams.dateRange?.[1] || ''
    }
    delete params.dateRange
    const res = await getOrderList(params)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
  } catch (error) {
    console.error('Get order list error:', error)
  } finally {
    loading.value = false
  }
}

const handleTabChange = (name) => {
  queryParams.status = name === 'all' ? '' : name
  queryParams.page = 1
  getList()
}

const handleQuery = () => {
  queryParams.page = 1
  getList()
}

const resetQuery = () => {
  queryParams.orderNo = ''
  queryParams.customerName = ''
  queryParams.dateRange = []
  activeTab.value = 'all'
  queryParams.status = ''
  handleQuery()
}

const handleDetail = (row) => {
  router.push(`/order/detail?id=${row.id}`)
}

const handleUpdateStatus = async (row, status) => {
  const statusText = {
    1: '确认支付',
    3: '确认收货'
  }
  try {
    await ElMessageBox.confirm(`确定要${statusText[status]}该订单吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await updateOrderStatus(row.id, status)
    ElMessage.success('操作成功')
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleDeliver = (row) => {
  ElMessageBox.prompt('请输入物流单号', '发货', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    inputPattern: /^\S+$/,
    inputErrorMessage: '物流单号不能为空'
  }).then(async ({ value }) => {
    try {
      await updateOrderStatus(row.id, 2, `物流单号: ${value}`)
      ElMessage.success('发货成功')
      getList()
    } catch (error) {
      ElMessage.error('发货失败')
    }
  }).catch(() => {})
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.prompt('请输入取消原因', '取消订单', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      inputPattern: /^\S+$/,
      inputErrorMessage: '取消原因不能为空'
    }).then(async ({ value }) => {
      await cancelOrder(row.id, value)
      ElMessage.success('取消成功')
      getList()
    })
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('取消失败')
    }
  }
}

const handleExport = async () => {
  try {
    ElMessage.info('导出中...')
    const res = await exportOrders(queryParams)
    const blob = new Blob([res.data], { type: 'application/vnd.ms-excel' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `订单列表_${new Date().getTime()}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
.order-list-wrapper {
  .filter-card {
    background: #fff;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  }

  .table-card {
    background: #fff;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .table-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;

      .table-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: #333;

        .el-icon {
          color: #67c23a;
          font-size: 20px;
        }
      }
    }
  }

  .order-tabs {
    margin-bottom: 16px;

    :deep(.el-tabs__nav-wrap::after) {
      background-color: #e4e7ed;
    }
  }

  .product-info {
    display: flex;
    gap: 12px;
    padding: 8px 0;
    border-bottom: 1px dashed #eee;

    &:last-child {
      border-bottom: none;
    }

    .product-image {
      width: 50px;
      height: 50px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    .product-detail {
      flex: 1;
      min-width: 0;

      .product-name {
        font-size: 14px;
        color: #333;
        margin: 0 0 4px 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .product-spec {
        font-size: 12px;
        color: #999;
        display: flex;
        gap: 12px;
      }
    }
  }

  .amount {
    color: #f56c6c;
    font-weight: 600;
    font-size: 14px;
  }
}
</style>
