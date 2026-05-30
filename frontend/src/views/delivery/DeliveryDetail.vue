<template>
  <div class="delivery-detail-wrapper">
    <div class="detail-header">
      <el-button @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h2>配送详情</h2>
      <div class="header-actions">
        <el-button
          v-if="deliveryInfo.status === 0"
          type="primary"
          @click="handleAccept"
        >
          <el-icon><Check /></el-icon>
          接单
        </el-button>
        <el-button
          v-if="deliveryInfo.status === 1"
          type="success"
          @click="handlePickUp"
        >
          <el-icon><Van /></el-icon>
          取货
        </el-button>
        <el-button
          v-if="deliveryInfo.status === 2"
          type="primary"
          @click="handleComplete"
        >
          <el-icon><CircleCheck /></el-icon>
          完成配送
        </el-button>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :lg="16" :md="24">
        <div class="detail-card">
          <div class="card-title">
            <el-icon><Van /></el-icon>
            <span>配送信息</span>
          </div>
          <div class="status-bar" :class="`status-${deliveryInfo.status}`">
            <div class="status-info">
              <el-icon class="status-icon">
                <component :is="getStatusIcon(deliveryInfo.status)" />
              </el-icon>
              <div>
                <p class="status-text">{{ getStatusText(deliveryInfo.status) }}</p>
                <p class="status-desc">{{ getStatusDesc(deliveryInfo.status) }}</p>
              </div>
            </div>
            <div class="delivery-no">
              配送单号: {{ deliveryInfo.deliveryNo }}
            </div>
          </div>

          <div class="map-container">
            <div class="map-placeholder">
              <el-icon><Location /></el-icon>
              <p>配送路线地图</p>
              <div class="route-info">
                <div class="route-point">
                  <span class="point-icon start"></span>
                  <div class="point-info">
                    <p class="point-label">发货点</p>
                    <p class="point-address">{{ deliveryInfo.storeAddress || '生鲜市场配送中心' }}</p>
                  </div>
                </div>
                <div class="route-line"></div>
                <div class="route-point">
                  <span class="point-icon end"></span>
                  <div class="point-info">
                    <p class="point-label">收货点</p>
                    <p class="point-address">{{ deliveryInfo.address }}</p>
                  </div>
                </div>
              </div>
              <p class="distance">预计距离: {{ deliveryInfo.distance || '3.5' }}公里 | 预计时间: {{ deliveryInfo.estimatedTime || '25' }}分钟</p>
            </div>
          </div>

          <el-steps :active="getStepActive(deliveryInfo.status)" finish-status="success" class="delivery-steps" direction="vertical">
            <el-step title="订单创建" :description="deliveryInfo.createTime">
              <template #icon>
                <el-icon><Document /></el-icon>
              </template>
            </el-step>
            <el-step title="配送接单" :description="deliveryInfo.acceptTime || '待接单'">
              <template #icon>
                <el-icon><User /></el-icon>
              </template>
            </el-step>
            <el-step title="商品取货" :description="deliveryInfo.pickUpTime || '待取货'">
              <template #icon>
                <el-icon><Box /></el-icon>
              </template>
            </el-step>
            <el-step title="配送中" :description="deliveryInfo.deliverTime || '待配送'">
              <template #icon>
                <el-icon><Van /></el-icon>
              </template>
            </el-step>
            <el-step title="配送完成" :description="deliveryInfo.completeTime || '待完成'">
              <template #icon>
                <el-icon><CircleCheck /></el-icon>
              </template>
            </el-step>
          </el-steps>
        </div>
      </el-col>

      <el-col :lg="8" :md="24">
        <div class="detail-card">
          <div class="card-title">
            <el-icon><Location /></el-icon>
            <span>收货信息</span>
          </div>
          <div class="receiver-info">
            <p><span class="label">收货人:</span> {{ deliveryInfo.receiverName }}</p>
            <p><span class="label">联系电话:</span> {{ deliveryInfo.receiverPhone }}</p>
            <p><span class="label">收货地址:</span> {{ deliveryInfo.address }}</p>
          </div>
        </div>

        <div class="detail-card">
          <div class="card-title">
            <el-icon><User /></el-icon>
            <span>配送员信息</span>
          </div>
          <div class="delivery-info" v-if="deliveryInfo.deliveryName">
            <el-avatar :size="48" :src="deliveryInfo.deliveryAvatar">
              {{ deliveryInfo.deliveryName?.charAt(0) }}
            </el-avatar>
            <div class="info">
              <p class="name">{{ deliveryInfo.deliveryName }}</p>
              <p class="phone">{{ deliveryInfo.deliveryPhone }}</p>
              <div class="rating">
                <el-rate v-model="deliveryInfo.deliveryRating" disabled size="small" />
                <span>{{ deliveryInfo.deliveryRating || '5.0' }}分</span>
              </div>
            </div>
            <el-button type="primary" size="small" circle @click="callDelivery">
              <el-icon><Phone /></el-icon>
            </el-button>
          </div>
          <el-empty v-else description="暂未分配配送员" :image-size="60" />
        </div>

        <div class="detail-card">
          <div class="card-title">
            <el-icon><Goods /></el-icon>
            <span>商品信息</span>
          </div>
          <div class="goods-list">
            <div class="goods-item" v-for="item in deliveryInfo.items" :key="item.id">
              <el-image
                :src="item.productImage || 'https://placehold.co/60x60'"
                fit="cover"
                class="goods-image"
              />
              <div class="goods-detail">
                <p class="goods-name">{{ item.productName }}</p>
                <p class="goods-spec">x{{ item.quantity }}</p>
              </div>
              <p class="goods-price">¥{{ item.price?.toFixed(2) }}</p>
            </div>
          </div>
        </div>

        <div class="detail-card">
          <div class="card-title">
            <el-icon><Money /></el-icon>
            <span>费用信息</span>
          </div>
          <div class="fee-info">
            <div class="fee-item">
              <span class="label">商品金额</span>
              <span class="value">¥{{ deliveryInfo.goodsAmount?.toFixed(2) }}</span>
            </div>
            <div class="fee-item">
              <span class="label">配送费</span>
              <span class="value">¥{{ deliveryInfo.deliveryFee?.toFixed(2) }}</span>
            </div>
            <div class="fee-item total">
              <span class="label">订单总额</span>
              <span class="value">¥{{ deliveryInfo.totalAmount?.toFixed(2) }}</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  Check,
  Van,
  CircleCheck,
  Location,
  Document,
  User,
  Box,
  Goods,
  Money,
  Phone
} from '@element-plus/icons-vue'
import {
  getDeliveryById,
  acceptDelivery,
  pickUpDelivery,
  completeDelivery
} from '@/api/delivery'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const deliveryInfo = ref({
  items: []
})

const getStatusText = (status) => {
  const statusMap = {
    0: '待接单',
    1: '待取货',
    2: '配送中',
    3: '已完成',
    4: '已取消'
  }
  return statusMap[status] || '未知'
}

const getStatusDesc = (status) => {
  const descMap = {
    0: '等待配送员接单',
    1: '配送员正在前往取货',
    2: '商品正在配送途中',
    3: '商品已送达',
    4: '配送已取消'
  }
  return descMap[status] || ''
}

const getStatusIcon = (status) => {
  const iconMap = {
    0: 'Clock',
    1: 'User',
    2: 'Van',
    3: 'CircleCheck',
    4: 'Close'
  }
  return iconMap[status] || 'InfoFilled'
}

const getStepActive = (status) => {
  if (status >= 3) return 5
  if (status >= 2) return 4
  if (status >= 1) return 2
  return 1
}

const getDetail = async (id) => {
  loading.value = true
  try {
    const res = await getDeliveryById(id)
    deliveryInfo.value = res.data || {}
  } catch (error) {
    console.error('Get delivery detail error:', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.back()
}

const handleAccept = async () => {
  try {
    await acceptDelivery(deliveryInfo.value.id)
    ElMessage.success('接单成功')
    getDetail(route.query.id)
  } catch (error) {
    ElMessage.error('接单失败')
  }
}

const handlePickUp = async () => {
  try {
    await pickUpDelivery(deliveryInfo.value.id)
    ElMessage.success('取货成功')
    getDetail(route.query.id)
  } catch (error) {
    ElMessage.error('取货失败')
  }
}

const handleComplete = async () => {
  try {
    await completeDelivery(deliveryInfo.value.id)
    ElMessage.success('配送完成')
    getDetail(route.query.id)
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const callDelivery = () => {
  if (deliveryInfo.value.deliveryPhone) {
    window.location.href = `tel:${deliveryInfo.value.deliveryPhone}`
  }
}

onMounted(() => {
  if (route.query.id) {
    getDetail(route.query.id)
  }
})
</script>

<style lang="scss" scoped>
.delivery-detail-wrapper {
  .detail-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    padding: 16px 20px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    h2 {
      margin: 0;
      font-size: 18px;
      font-weight: 600;
      color: #333;
    }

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

  .status-bar {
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

    .delivery-no {
      font-size: 14px;
      color: #999;
    }
  }

  .map-container {
    height: 250px;
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    border-radius: 8px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    overflow: hidden;

    .map-placeholder {
      text-align: center;

      > .el-icon {
        font-size: 48px;
        color: #409eff;
        margin-bottom: 8px;
      }

      > p {
        font-size: 14px;
        color: #666;
        margin: 0 0 20px 0;
      }
    }
  }

  .route-info {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0;
    padding: 16px;
    background: rgba(255, 255, 255, 0.8);
    border-radius: 8px;

    .route-point {
      display: flex;
      align-items: flex-start;
      gap: 12px;

      .point-icon {
        width: 16px;
        height: 16px;
        border-radius: 50%;
        flex-shrink: 0;
        margin-top: 4px;

        &.start {
          background: #67c23a;
          box-shadow: 0 0 0 4px rgba(103, 194, 58, 0.2);
        }

        &.end {
          background: #f56c6c;
          box-shadow: 0 0 0 4px rgba(245, 108, 108, 0.2);
        }
      }

      .point-info {
        .point-label {
          font-size: 12px;
          color: #999;
          margin: 0 0 2px 0;
        }

        .point-address {
          font-size: 14px;
          color: #333;
          margin: 0;
          max-width: 280px;
        }
      }
    }

    .route-line {
      width: 2px;
      height: 40px;
      background: linear-gradient(180deg, #67c23a 0%, #f56c6c 100%);
      margin-left: 7px;
    }
  }

  .distance {
    font-size: 12px;
    color: #666;
    margin: 12px 0 0 0;
  }

  .delivery-steps {
    padding: 20px 0;
  }

  .receiver-info,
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

  .delivery-info {
    display: flex;
    align-items: center;
    gap: 16px;

    .info {
      flex: 1;

      .name {
        font-size: 16px;
        font-weight: 500;
        color: #333;
        margin: 0 0 4px 0;
      }

      .phone {
        font-size: 14px;
        color: #666;
        margin: 0 0 4px 0;
      }

      .rating {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 12px;
        color: #999;
      }
    }
  }

  .goods-list {
    .goods-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px 0;
      border-bottom: 1px dashed #eee;

      &:last-child {
        border-bottom: none;
      }

      .goods-image {
        width: 50px;
        height: 50px;
        border-radius: 4px;
        flex-shrink: 0;
      }

      .goods-detail {
        flex: 1;

        .goods-name {
          font-size: 14px;
          color: #333;
          margin: 0 0 4px 0;
        }

        .goods-spec {
          font-size: 12px;
          color: #999;
          margin: 0;
        }
      }

      .goods-price {
        font-size: 14px;
        color: #f56c6c;
        font-weight: 500;
        margin: 0;
      }
    }
  }

  .fee-info {
    .fee-item {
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

      &.total {
        padding-top: 12px;
        margin-top: 8px;
        border-top: 1px dashed #eee;
        font-weight: 600;

        .value {
          color: #f56c6c;
          font-size: 18px;
        }
      }
    }
  }
}
</style>
