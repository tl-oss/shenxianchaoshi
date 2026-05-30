<template>
  <div class="delivery-task-wrapper">
    <div class="stats-row">
      <el-row :gutter="16">
        <el-col :span="6">
          <div class="stat-item pending">
            <p class="stat-label">待接单</p>
            <p class="stat-value">{{ taskStats.pending || 0 }}</p>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item pickup">
            <p class="stat-label">待取货</p>
            <p class="stat-value">{{ taskStats.pickup || 0 }}</p>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item delivering">
            <p class="stat-label">配送中</p>
            <p class="stat-value">{{ taskStats.delivering || 0 }}</p>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item completed">
            <p class="stat-label">今日完成</p>
            <p class="stat-value">{{ taskStats.completed || 0 }}</p>
          </div>
        </el-col>
      </el-row>
    </div>

    <div class="filter-card">
      <el-tabs v-model="activeTab" class="task-tabs" @tab-change="handleTabChange">
        <el-tab-pane label="待接单" name="0" />
        <el-tab-pane label="待取货" name="1" />
        <el-tab-pane label="配送中" name="2" />
        <el-tab-pane label="已完成" name="3" />
      </el-tabs>
    </div>

    <div class="task-list">
      <div
        v-for="item in tableData"
        :key="item.id"
        class="task-card"
        @click="handleDetail(item)"
      >
        <div class="task-header">
          <div class="task-no">
            <el-icon><Van /></el-icon>
            <span>{{ item.deliveryNo }}</span>
          </div>
          <StatusTag :status="item.status" type="delivery" />
        </div>
        <div class="task-content">
          <div class="receiver-info">
            <div class="receiver-name">
              <el-icon><User /></el-icon>
              <span>{{ item.receiverName }}</span>
              <span class="phone">{{ item.receiverPhone }}</span>
            </div>
            <div class="receiver-address">
              <el-icon><Location /></el-icon>
              <span>{{ item.address }}</span>
            </div>
          </div>
          <div class="goods-info">
            <div class="goods-count">
              <el-icon><Goods /></el-icon>
              <span>共{{ item.goodsCount }}件商品</span>
            </div>
            <div class="delivery-fee">
              配送费: <span class="fee">¥{{ item.deliveryFee?.toFixed(2) }}</span>
            </div>
          </div>
        </div>
        <div class="task-footer">
          <span class="time">{{ item.createTime }}</span>
          <div class="task-actions">
            <el-button
              v-if="item.status === 0"
              type="primary"
              size="small"
              @click.stop="handleAccept(item)"
            >
              立即接单
            </el-button>
            <el-button
              v-if="item.status === 1"
              type="success"
              size="small"
              @click.stop="handlePickUp(item)"
            >
              确认取货
            </el-button>
            <el-button
              v-if="item.status === 2"
              type="primary"
              size="small"
              @click.stop="handleComplete(item)"
            >
              确认送达
            </el-button>
            <el-button
              type="default"
              size="small"
              @click.stop="handleCall(item)"
            >
              <el-icon><Phone /></el-icon>
              联系
            </el-button>
          </div>
        </div>
      </div>

      <Empty v-if="tableData.length === 0 && !loading" type="data" description="暂无配送任务" />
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
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Van, User, Location, Goods, Phone } from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import Empty from '@/components/Empty.vue'
import {
  getMyDeliveryTasks,
  acceptDelivery,
  pickUpDelivery,
  completeDelivery
} from '@/api/delivery'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const activeTab = ref('0')
const hasMore = ref(true)

const taskStats = ref({
  pending: 0,
  pickup: 0,
  delivering: 0,
  completed: 0
})

const queryParams = reactive({
  page: 1,
  size: 10,
  status: '0'
})

const getList = async (isRefresh = false) => {
  loading.value = true
  try {
    if (isRefresh) {
      queryParams.page = 1
      tableData.value = []
    }
    const res = await getMyDeliveryTasks(queryParams)
    const list = res.data.list || []
    if (isRefresh) {
      tableData.value = list
    } else {
      tableData.value = [...tableData.value, ...list]
    }
    hasMore.value = tableData.value.length < (res.data.total || 0)

    if (isRefresh) {
      taskStats.value = {
        pending: res.data.pendingCount || 0,
        pickup: res.data.pickupCount || 0,
        delivering: res.data.deliveringCount || 0,
        completed: res.data.completedCount || 0
      }
    }
  } catch (error) {
    console.error('Get delivery tasks error:', error)
  } finally {
    loading.value = false
  }
}

const handleTabChange = (name) => {
  queryParams.status = name
  queryParams.page = 1
  getList(true)
}

const loadMore = () => {
  queryParams.page++
  getList()
}

const handleDetail = (item) => {
  router.push(`/delivery/detail?id=${item.id}`)
}

const handleAccept = async (item) => {
  try {
    await acceptDelivery(item.id)
    ElMessage.success('接单成功')
    getList(true)
  } catch (error) {
    ElMessage.error('接单失败')
  }
}

const handlePickUp = async (item) => {
  try {
    await pickUpDelivery(item.id)
    ElMessage.success('取货成功')
    getList(true)
  } catch (error) {
    ElMessage.error('取货失败')
  }
}

const handleComplete = async (item) => {
  try {
    await completeDelivery(item.id)
    ElMessage.success('配送完成')
    getList(true)
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleCall = (item) => {
  if (item.receiverPhone) {
    window.location.href = `tel:${item.receiverPhone}`
  }
}

onMounted(() => {
  getList(true)
})
</script>

<style lang="scss" scoped>
.delivery-task-wrapper {
  .stats-row {
    margin-bottom: 16px;
  }

  .stat-item {
    background: #fff;
    padding: 20px;
    border-radius: 8px;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    &.pending {
      border-top: 3px solid #e6a23c;
      .stat-value { color: #e6a23c; }
    }
    &.pickup {
      border-top: 3px solid #409eff;
      .stat-value { color: #409eff; }
    }
    &.delivering {
      border-top: 3px solid #06b6d4;
      .stat-value { color: #06b6d4; }
    }
    &.completed {
      border-top: 3px solid #67c23a;
      .stat-value { color: #67c23a; }
    }

    .stat-label {
      font-size: 14px;
      color: #999;
      margin: 0 0 8px 0;
    }

    .stat-value {
      font-size: 28px;
      font-weight: 600;
      margin: 0;
    }
  }

  .filter-card {
    background: #fff;
    padding: 0 20px;
    border-radius: 8px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .task-tabs {
      :deep(.el-tabs__nav-wrap::after) {
        background-color: #e4e7ed;
      }
    }
  }

  .task-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .task-card {
    background: #fff;
    border-radius: 8px;
    padding: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }

    .task-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 12px;
      margin-bottom: 12px;
      border-bottom: 1px dashed #eee;

      .task-no {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 14px;
        font-weight: 500;
        color: #333;

        .el-icon {
          color: #67c23a;
        }
      }
    }

    .task-content {
      margin-bottom: 12px;
    }

    .receiver-info {
      margin-bottom: 12px;

      .receiver-name,
      .receiver-address {
        display: flex;
        align-items: flex-start;
        gap: 6px;
        font-size: 14px;
        color: #333;
        margin: 0 0 6px 0;

        .el-icon {
          flex-shrink: 0;
          margin-top: 2px;
          color: #999;
        }

        .phone {
          color: #666;
          margin-left: 8px;
        }
      }

      .receiver-address {
        color: #666;
        font-size: 13px;
        line-height: 1.5;

        span {
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }
      }
    }

    .goods-info {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 13px;
      color: #666;

      .goods-count {
        display: flex;
        align-items: center;
        gap: 6px;

        .el-icon {
          color: #999;
        }
      }

      .delivery-fee {
        .fee {
          color: #f56c6c;
          font-weight: 500;
        }
      }
    }

    .task-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 12px;
      border-top: 1px dashed #eee;

      .time {
        font-size: 12px;
        color: #999;
      }

      .task-actions {
        display: flex;
        gap: 8px;
      }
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
