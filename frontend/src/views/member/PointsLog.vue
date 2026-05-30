<template>
  <div class="points-log-wrapper">
    <div class="stats-card">
      <div class="stat-item">
        <p class="stat-label">当前积分</p>
        <p class="stat-value current">{{ pointsInfo.currentPoints || 0 }}</p>
      </div>
      <div class="stat-item">
        <p class="stat-label">累计获得</p>
        <p class="stat-value earned">{{ pointsInfo.totalEarned || 0 }}</p>
      </div>
      <div class="stat-item">
        <p class="stat-label">累计使用</p>
        <p class="stat-value used">{{ pointsInfo.totalUsed || 0 }}</p>
      </div>
      <div class="stat-item">
        <p class="stat-label">即将过期</p>
        <p class="stat-value expiring">{{ pointsInfo.expiringCount || 0 }}</p>
      </div>
    </div>

    <div class="filter-card">
      <el-form :model="queryParams" :inline="true" label-width="80px">
        <el-form-item label="变动类型">
          <el-select
            v-model="queryParams.type"
            placeholder="请选择类型"
            clearable
            style="width: 150px"
          >
            <el-option label="全部" value="" />
            <el-option label="获得" value="1" />
            <el-option label="使用" value="2" />
            <el-option label="过期" value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="变动时间">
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
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column label="变动类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.type)" size="small">
              {{ getTypeName(row.type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="变动积分" width="120" align="right">
          <template #default="{ row }">
            <span :class="row.type === 1 ? 'text-success' : 'text-danger'">
              {{ row.type === 1 ? '+' : '-' }}{{ Math.abs(row.points) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="变动后积分" width="120" align="center">
          {{ row.balance }}
        </el-table-column>
        <el-table-column prop="source" label="来源/用途" min-width="180" />
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
        <el-table-column prop="createTime" label="变动时间" width="160" />
        <el-table-column label="有效期" width="160">
          <template #default="{ row }">
            <span v-if="row.expireTime">{{ row.expireTime }}</span>
            <span v-else class="no-expire">永久有效</span>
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
import { Search } from '@element-plus/icons-vue'
import Pagination from '@/components/Pagination.vue'
import { getPointsLog } from '@/api/member'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)

const pointsInfo = ref({
  currentPoints: 0,
  totalEarned: 0,
  totalUsed: 0,
  expiringCount: 0
})

const queryParams = reactive({
  page: 1,
  size: 10,
  type: '',
  dateRange: []
})

const getTypeName = (type) => {
  const names = { 1: '获得', 2: '使用', 3: '过期' }
  return names[type] || '其他'
}

const getTypeTag = (type) => {
  const types = { 1: 'success', 2: 'danger', 3: 'info' }
  return types[type] || 'info'
}

const getList = async () => {
  loading.value = true
  try {
    const params = {
      ...queryParams,
      startDate: queryParams.dateRange?.[0] || '',
      endDate: queryParams.dateRange?.[1] || ''
    }
    delete params.dateRange
    const res = await getPointsLog(params)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
    pointsInfo.value = {
      currentPoints: res.data.currentPoints || 0,
      totalEarned: res.data.totalEarned || 0,
      totalUsed: res.data.totalUsed || 0,
      expiringCount: res.data.expiringCount || 0
    }
  } catch (error) {
    console.error('Get points log error:', error)
  } finally {
    loading.value = false
  }
}

const handleQuery = () => {
  queryParams.page = 1
  getList()
}

const resetQuery = () => {
  queryParams.type = ''
  queryParams.dateRange = []
  handleQuery()
}

onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
.points-log-wrapper {
  .stats-card {
    display: flex;
    gap: 0;
    background: #fff;
    border-radius: 8px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    overflow: hidden;

    .stat-item {
      flex: 1;
      padding: 20px;
      text-align: center;
      border-right: 1px solid #f0f0f0;

      &:last-child {
        border-right: none;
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

        &.current { color: #67c23a; }
        &.earned { color: #409eff; }
        &.used { color: #f56c6c; }
        &.expiring { color: #e6a23c; }
      }
    }
  }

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
  }

  .text-success {
    color: #67c23a;
    font-weight: 600;
  }

  .text-danger {
    color: #f56c6c;
    font-weight: 600;
  }

  .no-expire {
    color: #999;
  }
}
</style>
