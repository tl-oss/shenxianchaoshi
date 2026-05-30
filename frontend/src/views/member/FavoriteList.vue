<template>
  <div class="coupon-list-wrapper">
    <div class="tabs-card">
      <el-tabs v-model="activeTab" class="coupon-tabs" @tab-change="handleTabChange">
        <el-tab-pane label="可使用" name="available" />
        <el-tab-pane label="已使用" name="used" />
        <el-tab-pane label="已过期" name="expired" />
        <el-tab-pane label="优惠券广场" name="all" />
      </el-tabs>
    </div>

    <div class="coupon-grid">
      <div
        v-for="item in tableData"
        :key="item.id"
        class="coupon-card"
        :class="getCouponClass(item)"
      >
        <div class="coupon-left">
          <p class="coupon-amount">
            <span class="currency">¥</span>
            <span class="value">{{ item.discountAmount }}</span>
          </p>
          <p class="coupon-condition" v-if="item.minAmount > 0">
            满{{ item.minAmount }}可用
          </p>
          <p class="coupon-condition" v-else>
            无门槛
          </p>
        </div>
        <div class="coupon-right">
          <h3 class="coupon-name">{{ item.name }}</h3>
          <p class="coupon-type">{{ getCouponType(item.type) }}</p>
          <p class="coupon-time">
            {{ item.startTime }} 至 {{ item.endTime }}
          </p>
          <div class="coupon-actions">
            <el-button
              v-if="activeTab === 'available'"
              type="primary"
              size="small"
              @click="handleUse(item)"
            >
              立即使用
            </el-button>
            <el-button
              v-if="activeTab === 'all' && !item.received"
              type="success"
              size="small"
              @click="handleReceive(item)"
            >
              立即领取
            </el-button>
            <el-tag v-if="activeTab === 'used'" type="info" size="small">已使用</el-tag>
            <el-tag v-if="activeTab === 'expired'" type="danger" size="small">已过期</el-tag>
            <el-tag v-if="activeTab === 'all' && item.received" type="success" size="small">已领取</el-tag>
          </div>
        </div>
        <div class="coupon-dashed-border"></div>
      </div>

      <Empty v-if="tableData.length === 0 && !loading" type="data" :description="getEmptyDesc()" />
    </div>

    <div v-if="tableData.length > 0" class="load-more">
      <el-button type="primary" plain :loading="loading" @click="loadMore" v-if="hasMore">
        加载更多
      </el-button>
      <p v-else class="no-more">没有更多了</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import Empty from '@/components/Empty.vue'
import { getMyCoupons, getCouponList, receiveCoupon } from '@/api/coupon'

const loading = ref(false)
const tableData = ref([])
const activeTab = ref('available')
const hasMore = ref(true)

const queryParams = reactive({
  page: 1,
  size: 10,
  status: 'available'
})

const getCouponType = (type) => {
  const types = { 1: '满减券', 2: '折扣券', 3: '无门槛券' }
  return types[type] || '优惠券'
}

const getCouponClass = (item) => {
  if (activeTab.value === 'used') return 'used'
  if (activeTab.value === 'expired') return 'expired'
  return 'available'
}

const getEmptyDesc = () => {
  const descs = {
    available: '暂无可用优惠券',
    used: '暂无已使用优惠券',
    expired: '暂无已过期优惠券',
    all: '暂无优惠券可领取'
  }
  return descs[activeTab.value] || '暂无数据'
}

const getList = async (isRefresh = false) => {
  loading.value = true
  try {
    if (isRefresh) {
      queryParams.page = 1
      tableData.value = []
    }

    let res
    if (activeTab.value === 'all') {
      res = await getCouponList(queryParams)
    } else {
      res = await getMyCoupons({
        ...queryParams,
        status: activeTab.value
      })
    }

    const list = res.data.list || []
    if (isRefresh) {
      tableData.value = list
    } else {
      tableData.value = [...tableData.value, ...list]
    }
    hasMore.value = tableData.value.length < (res.data.total || 0)
  } catch (error) {
    console.error('Get coupon list error:', error)
  } finally {
    loading.value = false
  }
}

const handleTabChange = () => {
  getList(true)
}

const loadMore = () => {
  queryParams.page++
  getList()
}

const handleUse = (item) => {
  ElMessage.info('去购物使用优惠券')
}

const handleReceive = async (item) => {
  try {
    await receiveCoupon(item.id)
    ElMessage.success('领取成功')
    item.received = true
  } catch (error) {
    ElMessage.error(error.message || '领取失败')
  }
}

onMounted(() => {
  getList(true)
})
</script>

<style lang="scss" scoped>
.coupon-list-wrapper {
  .tabs-card {
    background: #fff;
    border-radius: 8px;
    padding: 0 20px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .coupon-tabs {
      :deep(.el-tabs__nav-wrap::after) {
        background-color: #e4e7ed;
      }
    }
  }

  .coupon-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 16px;
  }

  .coupon-card {
    display: flex;
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    transition: all 0.2s;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }

    &.available {
      .coupon-left {
        background: linear-gradient(135deg, #f56c6c 0%, #e64340 100%);
      }
    }

    &.used {
      opacity: 0.6;

      .coupon-left {
        background: linear-gradient(135deg, #909399 0%, #606266 100%);
      }
    }

    &.expired {
      opacity: 0.6;

      .coupon-left {
        background: linear-gradient(135deg, #c0c4cc 0%, #909399 100%);
      }
    }

    .coupon-left {
      width: 120px;
      padding: 20px 16px;
      color: #fff;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;

      .coupon-amount {
        display: flex;
        align-items: flex-start;
        margin: 0;

        .currency {
          font-size: 16px;
          font-weight: 500;
        }

        .value {
          font-size: 36px;
          font-weight: 700;
          line-height: 1;
        }
      }

      .coupon-condition {
        font-size: 12px;
        opacity: 0.9;
        margin: 4px 0 0 0;
      }
    }

    .coupon-right {
      flex: 1;
      padding: 16px;
      display: flex;
      flex-direction: column;

      .coupon-name {
        font-size: 16px;
        font-weight: 600;
        color: #333;
        margin: 0 0 4px 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .coupon-type {
        font-size: 12px;
        color: #67c23a;
        margin: 0 0 8px 0;
      }

      .coupon-time {
        font-size: 12px;
        color: #999;
        margin: 0 0 12px 0;
      }

      .coupon-actions {
        margin-top: auto;
      }
    }

    .coupon-dashed-border {
      position: absolute;
      left: 120px;
      top: 0;
      bottom: 0;
      width: 0;
      border-left: 2px dashed #fff;
    }
  }

  .load-more {
    margin-top: 20px;
    text-align: center;

    .no-more {
      font-size: 14px;
      color: #999;
      margin: 0;
    }
  }
}
</style>
