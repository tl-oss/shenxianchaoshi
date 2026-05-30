<template>
  <div class="balance-log-wrapper">
    <div class="stats-card">
      <div class="stat-item">
        <p class="stat-label">当前余额</p>
        <p class="stat-value current">¥{{ balanceInfo.currentBalance?.toFixed(2) || '0.00' }}</p>
      </div>
      <div class="stat-item">
        <p class="stat-label">累计充值</p>
        <p class="stat-value earned">¥{{ balanceInfo.totalRecharged?.toFixed(2) || '0.00' }}</p>
      </div>
      <div class="stat-item">
        <p class="stat-label">累计消费</p>
        <p class="stat-value used">¥{{ balanceInfo.totalSpent?.toFixed(2) || '0.00' }}</p>
      </div>
      <div class="stat-item">
        <p class="stat-label">充值赠送</p>
        <p class="stat-value bonus">¥{{ balanceInfo.totalBonus?.toFixed(2) || '0.00' }}</p>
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
            <el-option label="充值" value="1" />
            <el-option label="消费" value="2" />
            <el-option label="退款" value="3" />
            <el-option label="赠送" value="4" />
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
          <el-button type="success" @click="showRecharge">
            <el-icon><Top /></el-icon>
            充值
          </el-button>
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
        <el-table-column label="变动金额" width="120" align="right">
          <template #default="{ row }">
            <span :class="getAmountClass(row.type)">
              {{ getAmountPrefix(row.type) }}¥{{ Math.abs(row.amount).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="变动后余额" width="130" align="center">
          ¥{{ row.balance?.toFixed(2) }}
        </el-table-column>
        <el-table-column label="支付方式" width="120" align="center">
          <template #default="{ row }">
            <span v-if="row.payMethod === 1">微信支付</span>
            <span v-else-if="row.payMethod === 2">支付宝</span>
            <span v-else-if="row.payMethod === 3">余额支付</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源/用途" min-width="180" />
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
        <el-table-column prop="transactionNo" label="交易单号" width="180" />
        <el-table-column prop="createTime" label="变动时间" width="160" />
      </el-table>

      <Pagination
        v-model:page="queryParams.page"
        v-model:size="queryParams.size"
        :total="total"
        @change="getList"
      />
    </div>

    <el-dialog v-model="showRechargeDialog" title="余额充值" width="400px">
      <el-form :model="rechargeForm" label-width="80px">
        <el-form-item label="充值金额">
          <el-radio-group v-model="rechargeForm.amount">
            <el-radio :value="50">¥50</el-radio>
            <el-radio :value="100">¥100</el-radio>
            <el-radio :value="200">¥200</el-radio>
            <el-radio :value="500">¥500</el-radio>
            <el-radio :value="1000">¥1000</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="支付方式">
          <el-radio-group v-model="rechargeForm.payMethod">
            <el-radio :value="1">微信支付</el-radio>
            <el-radio :value="2">支付宝</el-radio>
          </el-radio-group>
        </el-form-item>
        <div class="recharge-bonus">
          <p>充值优惠：充100送10，充200送25，充500送80，充1000送200</p>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="showRechargeDialog = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">立即充值</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Top } from '@element-plus/icons-vue'
import Pagination from '@/components/Pagination.vue'
import { getBalanceLog, rechargeBalance } from '@/api/member'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const showRechargeDialog = ref(false)

const balanceInfo = ref({
  currentBalance: 0,
  totalRecharged: 0,
  totalSpent: 0,
  totalBonus: 0
})

const queryParams = reactive({
  page: 1,
  size: 10,
  type: '',
  dateRange: []
})

const rechargeForm = reactive({
  amount: 100,
  payMethod: 1
})

const getTypeName = (type) => {
  const names = { 1: '充值', 2: '消费', 3: '退款', 4: '赠送' }
  return names[type] || '其他'
}

const getTypeTag = (type) => {
  const types = { 1: 'success', 2: 'danger', 3: 'warning', 4: 'primary' }
  return types[type] || 'info'
}

const getAmountClass = (type) => {
  return type === 2 ? 'text-danger' : 'text-success'
}

const getAmountPrefix = (type) => {
  return type === 2 ? '-' : '+'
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
    const res = await getBalanceLog(params)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
    balanceInfo.value = {
      currentBalance: res.data.currentBalance || 0,
      totalRecharged: res.data.totalRecharged || 0,
      totalSpent: res.data.totalSpent || 0,
      totalBonus: res.data.totalBonus || 0
    }
  } catch (error) {
    console.error('Get balance log error:', error)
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

const showRecharge = () => {
  showRechargeDialog.value = true
}

const handleRecharge = async () => {
  try {
    await rechargeBalance({
      amount: rechargeForm.amount,
      payMethod: rechargeForm.payMethod
    })
    ElMessage.success('充值成功')
    showRechargeDialog.value = false
    getList()
  } catch (error) {
    ElMessage.error('充值失败')
  }
}

onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
.balance-log-wrapper {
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
        &.bonus { color: #e6a23c; }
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

  .recharge-bonus {
    padding: 12px;
    background: #f0f9eb;
    border-radius: 4px;
    font-size: 13px;
    color: #67c23a;
  }
}
</style>
