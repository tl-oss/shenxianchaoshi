<template>
  <div class="inventory-list-wrapper">
    <div class="filter-card">
      <el-form :model="queryParams" :inline="true" label-width="80px">
        <el-form-item label="商品名称">
          <el-input
            v-model="queryParams.productName"
            placeholder="请输入商品名称"
            clearable
            style="width: 200px"
            @keyup.enter="handleQuery"
          />
        </el-form-item>
        <el-form-item label="库存状态">
          <el-select
            v-model="queryParams.status"
            placeholder="请选择状态"
            clearable
            style="width: 150px"
          >
            <el-option label="正常" :value="0" />
            <el-option label="库存不足" :value="1" />
            <el-option label="库存预警" :value="2" />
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
          <el-icon><Box /></el-icon>
          <span>库存列表</span>
        </div>
        <div class="table-actions">
          <el-button type="primary" @click="showStockIn = true">
            <el-icon><Plus /></el-icon>
            入库
          </el-button>
          <el-button type="warning" @click="showStockOut = true">
            <el-icon><Minus /></el-icon>
            出库
          </el-button>
          <el-button type="success" @click="handleExport">
            <el-icon><Download /></el-icon>
            导出
          </el-button>
        </div>
      </div>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column label="商品图片" width="80" align="center">
          <template #default="{ row }">
            <el-image
              :src="row.productImage || 'https://placehold.co/60x60'"
              fit="cover"
              class="product-image"
            />
          </template>
        </el-table-column>
        <el-table-column prop="productName" label="商品名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="categoryName" label="分类" width="120" />
        <el-table-column label="当前库存" width="100" align="center">
          <template #default="{ row }">
            <span :class="getStockClass(row)">{{ row.stock }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="unit" label="单位" width="60" align="center" />
        <el-table-column label="预警阈值" width="100" align="center">
          <template #default="{ row }">
            <span class="threshold">{{ row.minStock || 10 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <StatusTag :status="getStockStatus(row)" type="inventory" />
          </template>
        </el-table-column>
        <el-table-column prop="lastUpdateTime" label="最后更新时间" width="160" />
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleSetThreshold(row)">
              设置预警
            </el-button>
            <el-button type="primary" link size="small" @click="handleViewLog(row)">
              库存流水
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

    <el-dialog v-model="showStockIn" title="商品入库" width="400px">
      <el-form :model="stockInForm" label-width="80px">
        <el-form-item label="商品">
          <el-input v-model="stockInForm.productName" disabled />
        </el-form-item>
        <el-form-item label="入库数量">
          <el-input-number v-model="stockInForm.quantity" :min="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="入库单价">
          <el-input-number v-model="stockInForm.price" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="stockInForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showStockIn = false">取消</el-button>
        <el-button type="primary" @click="handleStockIn">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showStockOut" title="商品出库" width="400px">
      <el-form :model="stockOutForm" label-width="80px">
        <el-form-item label="商品">
          <el-input v-model="stockOutForm.productName" disabled />
        </el-form-item>
        <el-form-item label="出库数量">
          <el-input-number v-model="stockOutForm.quantity" :min="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="出库原因">
          <el-select v-model="stockOutForm.reason" style="width: 100%">
            <el-option label="订单出货" value="order" />
            <el-option label="报损" value="damage" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="stockOutForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showStockOut = false">取消</el-button>
        <el-button type="primary" @click="handleStockOut">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showThreshold" title="设置预警阈值" width="400px">
      <el-form :model="thresholdForm" label-width="80px">
        <el-form-item label="商品">
          <el-input v-model="thresholdForm.productName" disabled />
        </el-form-item>
        <el-form-item label="最低库存">
          <el-input-number v-model="thresholdForm.minStock" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="最高库存">
          <el-input-number v-model="thresholdForm.maxStock" :min="0" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showThreshold = false">取消</el-button>
        <el-button type="primary" @click="handleSaveThreshold">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Search,
  Plus,
  Minus,
  Download,
  Box
} from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import Pagination from '@/components/Pagination.vue'
import {
  getInventoryList,
  stockIn,
  stockOut,
  setWarningThreshold
} from '@/api/inventory'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const showStockIn = ref(false)
const showStockOut = ref(false)
const showThreshold = ref(false)

const queryParams = reactive({
  page: 1,
  size: 10,
  productName: '',
  status: ''
})

const stockInForm = reactive({
  productId: '',
  productName: '',
  quantity: 10,
  price: 0,
  remark: ''
})

const stockOutForm = reactive({
  productId: '',
  productName: '',
  quantity: 1,
  reason: 'order',
  remark: ''
})

const thresholdForm = reactive({
  productId: '',
  productName: '',
  minStock: 10,
  maxStock: 1000
})

const getStockStatus = (row) => {
  if (row.stock <= 0) return 2
  if (row.stock <= (row.minStock || 10)) return 1
  return 0
}

const getStockClass = (row) => {
  const status = getStockStatus(row)
  if (status === 2) return 'stock-danger'
  if (status === 1) return 'stock-warning'
  return 'stock-normal'
}

const getList = async () => {
  loading.value = true
  try {
    const res = await getInventoryList(queryParams)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
  } catch (error) {
    console.error('Get inventory list error:', error)
  } finally {
    loading.value = false
  }
}

const handleQuery = () => {
  queryParams.page = 1
  getList()
}

const resetQuery = () => {
  queryParams.productName = ''
  queryParams.status = ''
  handleQuery()
}

const handleStockIn = async () => {
  try {
    await stockIn(stockInForm)
    ElMessage.success('入库成功')
    showStockIn.value = false
    getList()
  } catch (error) {
    ElMessage.error('入库失败')
  }
}

const handleStockOut = async () => {
  try {
    await stockOut(stockOutForm)
    ElMessage.success('出库成功')
    showStockOut.value = false
    getList()
  } catch (error) {
    ElMessage.error(error.message || '出库失败')
  }
}

const handleSetThreshold = (row) => {
  thresholdForm.productId = row.productId
  thresholdForm.productName = row.productName
  thresholdForm.minStock = row.minStock || 10
  thresholdForm.maxStock = row.maxStock || 1000
  showThreshold.value = true
}

const handleSaveThreshold = async () => {
  try {
    await setWarningThreshold(
      thresholdForm.productId,
      thresholdForm.minStock,
      thresholdForm.maxStock
    )
    ElMessage.success('设置成功')
    showThreshold.value = false
    getList()
  } catch (error) {
    ElMessage.error('设置失败')
  }
}

const handleViewLog = (row) => {
  router.push(`/product/inventory-log?productId=${row.productId}`)
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
.inventory-list-wrapper {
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

      .table-actions {
        display: flex;
        gap: 8px;
      }
    }
  }

  .product-image {
    width: 50px;
    height: 50px;
    border-radius: 4px;
  }

  .stock-normal {
    color: #67c23a;
    font-weight: 600;
  }

  .stock-warning {
    color: #e6a23c;
    font-weight: 600;
  }

  .stock-danger {
    color: #f56c6c;
    font-weight: 600;
  }

  .threshold {
    color: #909399;
  }
}
</style>
