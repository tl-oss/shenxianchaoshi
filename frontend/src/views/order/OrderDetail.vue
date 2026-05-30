<template>
  <div class="order-detail-wrapper">
    <div class="detail-header">
      <el-button @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回列表
      </el-button>
      <div class="header-actions">
        <el-button type="primary" @click="handlePrint">
          <el-icon><Printer /></el-icon>
          打印订单
        </el-button>
        <el-button
          v-if="orderInfo.status === 1"
          type="success"
          @click="handleDeliver"
        >
          <el-icon><Van /></el-icon>
          发货
        </el-button>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :lg="16" :md="24">
        <div class="detail-card">
          <div class="card-title">
            <el-icon><Document /></el-icon>
            <span>订单信息</span>
          </div>
          <div class="order-status-bar" :class="`status-${orderInfo.status}`">
            <div class="status-info">
              <el-icon class="status-icon"><CircleCheck /></el-icon>
              <div>
                <p class="status-text">{{ getStatusText(orderInfo.status) }}</p>
                <p class="status-desc">{{ getStatusDesc(orderInfo.status) }}</p>
              </div>
            </div>
            <div class="order-no">
              订单号: {{ orderInfo.orderNo }}
            </div>
          </div>

          <el-steps :active="getStepActive(orderInfo.status)" finish-status="success" class="order-steps">
            <el-step title="提交订单" :description="orderInfo.createTime" />
            <el-step title="支付成功" :description="orderInfo.payTime || '待支付'" />
            <el-step title="商品发货" :description="orderInfo.deliverTime || '待发货'" />
            <el-step title="确认收货" :description="orderInfo.completeTime || '待收货'" />
            <el-step title="订单完成" :description="orderInfo.status === 3 ? orderInfo.completeTime : ''" />
          </el-steps>

          <div class="info-section">
            <h4>商品信息</h4>
            <el-table :data="orderInfo.items || []" border>
              <el-table-column label="商品" min-width="280">
                <template #default="{ row }">
                  <div class="product-info">
                    <el-image
                      :src="row.productImage || 'https://placehold.co/60x60'"
                      fit="cover"
                      class="product-image"
                    />
                    <div class="product-detail">
                      <p class="product-name">{{ row.productName }}</p>
                      <p class="product-spec">{{ row.spec || '默认规格' }}</p>
                    </div>
                  </div>
                </template>
              </el-table-column>
              <el-table-column label="单价" width="120" align="right">
                <template #default="{ row }">
                  ¥{{ row.price?.toFixed(2) }}
                </template>
              </el-table-column>
              <el-table-column label="数量" width="80" align="center">
                {{ row.quantity }}
              </el-table-column>
              <el-table-column label="小计" width="120" align="right">
                <template #default="{ row }">
                  <span class="amount">¥{{ (row.price * row.quantity)?.toFixed(2) }}</span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
      </el-col>

      <el-col :lg="8" :md="24">
        <div class="detail-card">
          <div class="card-title">
            <el-icon><User /></el-icon>
            <span>收货信息</span>
          </div>
          <div class="address-info">
            <p><span class="label">收货人:</span> {{ orderInfo.receiverName }}</p>
            <p><span class="label">联系电话:</span> {{ orderInfo.receiverPhone }}</p>
            <p><span class="label">收货地址:</span> {{ orderInfo.address }}</p>
            <p v-if="orderInfo.remark"><span class="label">买家留言:</span> {{ orderInfo.remark }}</p>
          </div>
        </div>

        <div class="detail-card">
          <div class="card-title">
            <el-icon><Money /></el-icon>
            <span>费用明细</span>
          </div>
          <div class="price-detail">
            <div class="price-item">
              <span class="label">商品总额</span>
              <span class="value">¥{{ orderInfo.goodsAmount?.toFixed(2) }}</span>
            </div>
            <div class="price-item">
              <span class="label">运费</span>
              <span class="value">{{ orderInfo.freight > 0 ? `¥${orderInfo.freight?.toFixed(2)}` : '免运费' }}</span>
            </div>
            <div class="price-item" v-if="orderInfo.discountAmount > 0">
              <span class="label">优惠金额</span>
              <span class="value discount">-¥{{ orderInfo.discountAmount?.toFixed(2) }}</span>
            </div>
            <div class="price-item" v-if="orderInfo.couponAmount > 0">
              <span class="label">优惠券</span>
              <span class="value discount">-¥{{ orderInfo.couponAmount?.toFixed(2) }}</span>
            </div>
            <div class="price-item total">
              <span class="label">实付金额</span>
              <span class="value">¥{{ orderInfo.totalAmount?.toFixed(2) }}</span>
            </div>
          </div>
          <div class="pay-info" v-if="orderInfo.payMethod">
            <p><span class="label">支付方式:</span> {{ getPayMethod(orderInfo.payMethod) }}</p>
            <p><span class="label">支付时间:</span> {{ orderInfo.payTime || '-' }}</p>
            <p v-if="orderInfo.transactionId"><span class="label">交易流水:</span> {{ orderInfo.transactionId }}</p>
          </div>
        </div>

        <div class="detail-card" v-if="orderInfo.deliveryId">
          <div class="card-title">
            <el-icon><Van /></el-icon>
            <span>配送信息</span>
          </div>
          <div class="delivery-info">
            <p><span class="label">配送单号:</span> {{ orderInfo.deliveryNo || '-' }}</p>
            <p><span class="label">配送员:</span> {{ orderInfo.deliveryName || '-' }}</p>
            <p><span class="label">联系电话:</span> {{ orderInfo.deliveryPhone || '-' }}</p>
            <p><span class="label">发货时间:</span> {{ orderInfo.deliverTime || '-' }}</p>
            <el-button type="primary" link @click="viewDelivery">查看配送详情</el-button>
          </div>
        </div>

        <div class="detail-card" v-if="orderLogs.length > 0">
          <div class="card-title">
            <el-icon><Clock /></el-icon>
            <span>订单日志</span>
          </div>
          <el-timeline>
            <el-timeline-item
              v-for="(log, index) in orderLogs"
              :key="index"
              :timestamp="log.createTime"
              placement="top"
            >
              <el-card shadow="never">
                <p class="log-content">{{ log.content }}</p>
                <p class="log-operator">操作人: {{ log.operator || '系统' }}</p>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowLeft,
  Printer,
  Van,
  Document,
  User,
  Money,
  Clock,
  CircleCheck
} from '@element-plus/icons-vue'
import { getOrderById, updateOrderStatus } from '@/api/order'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const orderInfo = ref({
  items: []
})
const orderLogs = ref([])

const getStatusText = (status) => {
  const statusMap = {
    0: '待支付',
    1: '待发货',
    2: '待收货',
    3: '已完成',
    4: '已取消',
    5: '退款中',
    6: '已退款'
  }
  return statusMap[status] || '未知'
}

const getStatusDesc = (status) => {
  const descMap = {
    0: '请尽快完成支付',
    1: '商品正在准备中，请耐心等待',
    2: '商品已发出，请注意查收',
    3: '感谢您的购买，欢迎再次光临',
    4: '订单已取消',
    5: '退款申请处理中',
    6: '退款已完成'
  }
  return descMap[status] || ''
}

const getStepActive = (status) => {
  if (status >= 3) return 4
  if (status >= 2) return 3
  if (status >= 1) return 2
  if (status >= 0) return 1
  return 0
}

const getPayMethod = (method) => {
  const methodMap = {
    1: '微信支付',
    2: '支付宝',
    3: '余额支付'
  }
  return methodMap[method] || '-'
}

const getOrderDetail = async (id) => {
  loading.value = true
  try {
    const res = await getOrderById(id)
    orderInfo.value = res.data || {}
    orderLogs.value = res.data.logs || []
  } catch (error) {
    console.error('Get order detail error:', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.push('/order/list')
}

const handlePrint = () => {
  window.print()
}

const handleDeliver = () => {
  ElMessageBox.prompt('请输入物流单号', '发货', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    inputPattern: /^\S+$/,
    inputErrorMessage: '物流单号不能为空'
  }).then(async ({ value }) => {
    try {
      await updateOrderStatus(orderInfo.value.id, 2, `物流单号: ${value}`)
      ElMessage.success('发货成功')
      getOrderDetail(route.query.id)
    } catch (error) {
      ElMessage.error('发货失败')
    }
  }).catch(() => {})
}

const viewDelivery = () => {
  router.push(`/delivery/detail?id=${orderInfo.value.deliveryId}`)
}

onMounted(() => {
  if (route.query.id) {
    getOrderDetail(route.query.id)
  }
})
</script>

<style lang="scss" scoped>
.order-detail-wrapper {
  .detail-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    padding: 16px 20px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .header-actions {
      display: flex;
      gap: 12px;
    }
  }

  .detail-card {
    background: #fff;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    margin-bottom: 16px;

    .card-title {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 16px;
      font-weight: 600;
      color: #333;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid #eee;

      .el-icon {
        color: #67c23a;
        font-size: 18px;
      }
    }
  }

  .order-status-bar {
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;

    &.status-0 {
      background: linear-gradient(135deg, #fff7e6 0%, #ffedd5 100%);
      .status-icon { color: #e6a23c; }
      .status-text { color: #e6a23c; }
    }
    &.status-1 {
      background: linear-gradient(135deg, #ecf5ff 0%, #dbeafe 100%);
      .status-icon { color: #409eff; }
      .status-text { color: #409eff; }
    }
    &.status-2 {
      background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
      .status-icon { color: #06b6d4; }
      .status-text { color: #06b6d4; }
    }
    &.status-3 {
      background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
      .status-icon { color: #67c23a; }
      .status-text { color: #67c23a; }
    }
    &.status-4 {
      background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
      .status-icon { color: #f56c6c; }
      .status-text { color: #f56c6c; }
    }

    .status-info {
      display: flex;
      align-items: center;
      gap: 12px;

      .status-icon {
        font-size: 36px;
      }

      .status-text {
        font-size: 20px;
        font-weight: 600;
        margin: 0 0 4px 0;
      }

      .status-desc {
        font-size: 14px;
        color: #666;
        margin: 0;
      }
    }

    .order-no {
      font-size: 14px;
      color: #999;
    }
  }

  .order-steps {
    margin-bottom: 24px;
  }

  .info-section {
    h4 {
      font-size: 14px;
      font-weight: 600;
      color: #333;
      margin: 0 0 12px 0;
    }
  }

  .product-info {
    display: flex;
    gap: 12px;

    .product-image {
      width: 60px;
      height: 60px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    .product-detail {
      flex: 1;

      .product-name {
        font-size: 14px;
        color: #333;
        margin: 0 0 4px 0;
      }

      .product-spec {
        font-size: 12px;
        color: #999;
        margin: 0;
      }
    }
  }

  .amount {
    color: #f56c6c;
    font-weight: 600;
  }

  .address-info,
  .delivery-info {
    p {
      font-size: 14px;
      color: #333;
      margin: 0 0 8px 0;

      &:last-child {
        margin-bottom: 0;
      }

      .label {
        color: #999;
        margin-right: 8px;
      }
    }
  }

  .price-detail {
    .price-item {
      display: flex;
      justify-content: space-between;
      padding: 8px 0;
      font-size: 14px;

      .label {
        color: #666;
      }

      .value {
        color: #333;
      }

      &.discount .value {
        color: #67c23a;
      }

      &.total {
        padding-top: 12px;
        margin-top: 8px;
        border-top: 1px dashed #eee;
        font-size: 16px;
        font-weight: 600;

        .value {
          color: #f56c6c;
          font-size: 20px;
        }
      }
    }
  }

  .pay-info {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px dashed #eee;

    p {
      font-size: 14px;
      color: #333;
      margin: 0 0 8px 0;

      &:last-child {
        margin-bottom: 0;
      }

      .label {
        color: #999;
        margin-right: 8px;
      }
    }
  }

  .log-content {
    font-size: 14px;
    color: #333;
    margin: 0 0 4px 0;
  }

  .log-operator {
    font-size: 12px;
    color: #999;
    margin: 0;
  }

  :deep(.el-card__body) {
    padding: 12px 16px;
  }
}
</style>
