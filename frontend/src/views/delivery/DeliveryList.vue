<template>
  <div class="delivery-list-wrapper">
    <div class="filter-card">
      <el-form :model="queryParams" :inline="true" label-width="80px">
        <el-form-item label="配送单号">
          <el-input
            v-model="queryParams.deliveryNo"
            placeholder="请输入配送单号"
            clearable
            style="width: 180px"
            @keyup.enter="handleQuery"
          />
        </el-form-item>
        <el-form-item label="配送员">
          <el-input
            v-model="queryParams.deliveryName"
            placeholder="请输入配送员"
            clearable
            style="width: 150px"
            @keyup.enter="handleQuery"
          />
        </el-form-item>
        <el-form-item label="配送状态">
          <el-select
            v-model="queryParams.status"
            placeholder="请选择状态"
            clearable
            style="width: 120px"
          >
            <el-option label="待接单" :value="0" />
            <el-option label="待取货" :value="1" />
            <el-option label="配送中" :value="2" />
            <el-option label="已完成" :value="3" />
            <el-option label="已取消" :value="4" />
          </el-select>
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
          <el-icon><Van /></el-icon>
          <span>配送列表</span>
        </div>
        <div class="table-actions">
          <el-button type="primary" @click="handleAssign">
            <el-icon><User /></el-icon>
            分配配送
          </el-button>
        </div>
      </div>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="deliveryNo" label="配送单号" width="160" />
        <el-table-column label="收货信息" min-width="200">
          <template #default="{ row }">
            <div class="receiver-info">
              <p class="name">{{ row.receiverName }} {{ row.receiverPhone }}</p>
              <p class="address">{{ row.address }}</p>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="商品信息" min-width="180">
          <template #default="{ row }">
            <div class="goods-info">
              <el-image
                :src="row.goodsImage || 'https://placehold.co/50x50'"
                fit="cover"
                class="goods-image"
              />
              <div>
                <p class="goods-name">{{ row.goodsName }}</p>
                <p class="goods-count">共{{ row.goodsCount }}件商品</p>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="deliveryName" label="配送员" width="100" />
        <el-table-column prop="deliveryPhone" label="联系电话" width="130" />
        <el-table-column label="配送费" width="90" align="right">
          <template #default="{ row }">
            <span>¥{{ row.deliveryFee?.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <StatusTag :status="row.status" type="delivery" />
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="160" />
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">
              详情
            </el-button>
            <el-button
              v-if="row.status === 0"
              type="success"
              link
              size="small"
              @click="handleAssignDelivery(row)"
            >
              分配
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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, Van, User } from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import Pagination from '@/components/Pagination.vue'
import { getDeliveryList } from '@/api/delivery'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const total = ref(0)

const queryParams = reactive({
  page: 1,
  size: 10,
  deliveryNo: '',
  deliveryName: '',
  status: ''
})

const getList = async () => {
  loading.value = true
  try {
    const res = await getDeliveryList(queryParams)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
  } catch (error) {
    console.error('Get delivery list error:', error)
  } finally {
    loading.value = false
  }
}

const handleQuery = () => {
  queryParams.page = 1
  getList()
}

const resetQuery = () => {
  queryParams.deliveryNo = ''
  queryParams.deliveryName = ''
  queryParams.status = ''
  handleQuery()
}

const handleDetail = (row) => {
  router.push(`/delivery/detail?id=${row.id}`)
}

const handleAssign = () => {
  ElMessage.info('分配配送功能开发中')
}

const handleAssignDelivery = (row) => {
  ElMessage.info(`分配配送单: ${row.deliveryNo}`)
}

onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
.delivery-list-wrapper {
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

  .receiver-info {
    .name {
      font-size: 14px;
      color: #333;
      margin: 0 0 4px 0;
      font-weight: 500;
    }
    .address {
      font-size: 12px;
      color: #999;
      margin: 0;
      line-height: 1.4;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
  }

  .goods-info {
    display: flex;
    gap: 8px;

    .goods-image {
      width: 48px;
      height: 48px;
      border-radius: 4px;
      flex-shrink: 0;
    }

    .goods-name {
      font-size: 14px;
      color: #333;
      margin: 0 0 4px 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      max-width: 120px;
    }

    .goods-count {
      font-size: 12px;
      color: #999;
      margin: 0;
    }
  }
}
</style>
