<template>
  <div class="inventory-warning-wrapper">
    <div class="warning-stats">
      <el-row :gutter="16">
        <el-col :span="8">
          <div class="stat-card danger">
            <div class="stat-icon">
              <el-icon><WarningFilled /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-label">严重缺货</p>
              <p class="stat-value">{{ warningStats.dangerCount || 0 }}</p>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card warning">
            <div class="stat-icon">
              <el-icon><BellFilled /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-label">库存预警</p>
              <p class="stat-value">{{ warningStats.warningCount || 0 }}</p>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card info">
            <div class="stat-icon">
              <el-icon><InfoFilled /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-label">库存积压</p>
              <p class="stat-value">{{ warningStats.overStockCount || 0 }}</p>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <div class="filter-card">
      <el-form :model="queryParams" :inline="true" label-width="80px">
        <el-form-item label="预警类型">
          <el-select
            v-model="queryParams.type"
            placeholder="请选择类型"
            clearable
            style="width: 150px"
          >
            <el-option label="严重缺货" value="danger" />
            <el-option label="库存预警" value="warning" />
            <el-option label="库存积压" value="overStock" />
          </el-select>
        </el-form-item>
        <el-form-item label="商品分类">
          <el-select
            v-model="queryParams.categoryId"
            placeholder="请选择分类"
            clearable
            style="width: 180px"
          >
            <el-option
              v-for="item in categoryOptions"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleQuery">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="resetQuery">重置</el-button>
          <el-button type="success" @click="handleExport">
            <el-icon><Download /></el-icon>
            导出预警清单
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="table-card">
      <div class="table-header">
        <div class="table-title">
          <el-icon><Warning /></el-icon>
          <span>库存预警列表</span>
        </div>
      </div>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column label="预警级别" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getWarningType(row).type" effect="dark" size="small">
              {{ getWarningType(row).text }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="商品图片" width="70" align="center">
          <template #default="{ row }">
            <el-image
              :src="row.productImage || 'https://placehold.co/50x50'"
              fit="cover"
              class="product-image"
            />
          </template>
        </el-table-column>
        <el-table-column prop="productName" label="商品名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="categoryName" label="分类" width="100" />
        <el-table-column label="当前库存" width="100" align="center">
          <template #default="{ row }">
            <span :class="getStockClass(row)">{{ row.stock }}</span>
          </template>
        </el-table-column>
        <el-table-column label="预警阈值" width="140" align="center">
          <template #default="{ row }">
            <span v-if="row.minStock">下限: {{ row.minStock }}</span>
            <span v-if="row.maxStock">上限: {{ row.maxStock }}</span>
          </template>
        </el-table-column>
        <el-table-column label="差值" width="80" align="center">
          <template #default="{ row }">
            <span :class="getStockClass(row)">
              {{ getDifference(row) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="lastUpdateTime" label="最后更新" width="160" />
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleQuickStockIn(row)">
              快速入库
            </el-button>
            <el-button type="primary" link size="small" @click="handleSetThreshold(row)">
              设置阈值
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

    <el-dialog v-model="showStockIn" title="快速入库" width="400px">
      <el-form :model="stockInForm" label-width="80px">
        <el-form-item label="商品">
          <el-input v-model="stockInForm.productName" disabled />
        </el-form-item>
        <el-form-item label="当前库存">
          <el-input :model-value="stockInForm.currentStock" disabled />
        </el-form-item>
        <el-form-item label="入库数量">
          <el-input-number v-model="stockInForm.quantity" :min="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="入库后库存">
          <el-input :model-value="stockInForm.currentStock + stockInForm.quantity" disabled />
        </el-form-item>
        <el-form-item label="入库单价">
          <el-input-number v-model="stockInForm.price" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showStockIn = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitStockIn">确定入库</el-button>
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
import { ElMessage } from 'element-plus'
import {
  Search,
  Download,
  Warning,
  WarningFilled,
  BellFilled,
  InfoFilled
} from '@element-plus/icons-vue'
import Pagination from '@/components/Pagination.vue'
import { getInventoryWarning, stockIn, setWarningThreshold } from '@/api/inventory'
import { getCategoryTree } from '@/api/category'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const showStockIn = ref(false)
const showThreshold = ref(false)
const categoryOptions = ref([])

const warningStats = ref({
  dangerCount: 0,
  warningCount: 0,
  overStockCount: 0
})

const queryParams = reactive({
  page: 1,
  size: 10,
  type: '',
  categoryId: ''
})

const stockInForm = reactive({
  productId: '',
  productName: '',
  currentStock: 0,
  quantity: 10,
  price: 0
})

const thresholdForm = reactive({
  productId: '',
  productName: '',
  minStock: 10,
  maxStock: 1000
})

const getWarningType = (row) => {
  if (row.stock <= 0) return { type: 'danger', text: '严重缺货' }
  if (row.stock <= (row.minStock || 10)) return { type: 'warning', text: '库存预警' }
  if (row.maxStock && row.stock >= row.maxStock) return { type: 'info', text: '库存积压' }
  return { type: 'info', text: '正常' }
}

const getStockClass = (row) => {
  const type = getWarningType(row).type
  if (type === 'danger') return 'text-danger'
  if (type === 'warning') return 'text-warning'
  if (type === 'info') return 'text-info'
  return 'text-success'
}

const getDifference = (row) => {
  if (row.stock <= 0) return -(row.minStock || 10)
  if (row.stock <= (row.minStock || 10)) return row.stock - (row.minStock || 10)
  if (row.maxStock && row.stock >= row.maxStock) return row.stock - row.maxStock
  return 0
}

const getList = async () => {
  loading.value = true
  try {
    const res = await getInventoryWarning(queryParams)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
    warningStats.value = {
      dangerCount: res.data.dangerCount || 0,
      warningCount: res.data.warningCount || 0,
      overStockCount: res.data.overStockCount || 0
    }
  } catch (error) {
    console.error('Get inventory warning error:', error)
  } finally {
    loading.value = false
  }
}

const getCategories = async () => {
  try {
    const res = await getCategoryTree()
    categoryOptions.value = res.data || []
  } catch (error) {
    console.error('Get categories error:', error)
  }
}

const handleQuery = () => {
  queryParams.page = 1
  getList()
}

const resetQuery = () => {
  queryParams.type = ''
  queryParams.categoryId = ''
  handleQuery()
}

const handleQuickStockIn = (row) => {
  stockInForm.productId = row.productId
  stockInForm.productName = row.productName
  stockInForm.currentStock = row.stock
  stockInForm.quantity = Math.max(10, (row.minStock || 10) - row.stock + 10)
  stockInForm.price = 0
  showStockIn.value = true
}

const handleSubmitStockIn = async () => {
  try {
    await stockIn({
      productId: stockInForm.productId,
      quantity: stockInForm.quantity,
      price: stockInForm.price,
      remark: '预警快速入库'
    })
    ElMessage.success('入库成功')
    showStockIn.value = false
    getList()
  } catch (error) {
    ElMessage.error('入库失败')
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

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

onMounted(() => {
  getList()
  getCategories()
})
</script>

<style lang="scss" scoped>
.inventory-warning-wrapper {
  .warning-stats {
    margin-bottom: 16px;
  }

  .stat-card {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    margin-bottom: 16px;

    &.danger {
      border-left: 4px solid #f56c6c;

      .stat-icon {
        background: rgba(245, 108, 108, 0.1);
        color: #f56c6c;
      }
    }

    &.warning {
      border-left: 4px solid #e6a23c;

      .stat-icon {
        background: rgba(230, 162, 60, 0.1);
        color: #e6a23c;
      }
    }

    &.info {
      border-left: 4px solid #409eff;

      .stat-icon {
        background: rgba(64, 158, 255, 0.1);
        color: #409eff;
      }
    }

    .stat-icon {
      width: 48px;
      height: 48px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;

      .el-icon {
        font-size: 24px;
      }
    }

    .stat-info {
      .stat-label {
        font-size: 14px;
        color: #999;
        margin-bottom: 4px;
      }

      .stat-value {
        font-size: 24px;
        font-weight: 600;
        color: #333;
        margin: 0;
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
          color: #e6a23c;
          font-size: 20px;
        }
      }
    }
  }

  .product-image {
    width: 40px;
    height: 40px;
    border-radius: 4px;
  }

  .text-danger {
    color: #f56c6c;
    font-weight: 600;
  }

  .text-warning {
    color: #e6a23c;
    font-weight: 600;
  }

  .text-info {
    color: #409eff;
    font-weight: 600;
  }

  .text-success {
    color: #67c23a;
    font-weight: 600;
  }
}
</style>
