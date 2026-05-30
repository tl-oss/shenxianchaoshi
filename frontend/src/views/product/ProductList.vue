<template>
  <div class="product-list-wrapper">
    <div class="filter-card">
      <el-form :model="queryParams" :inline="true" label-width="80px">
        <el-form-item label="商品名称">
          <el-input
            v-model="queryParams.name"
            placeholder="请输入商品名称"
            clearable
            style="width: 200px"
            @keyup.enter="handleQuery"
          />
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
        <el-form-item label="商品状态">
          <el-select
            v-model="queryParams.status"
            placeholder="请选择状态"
            clearable
            style="width: 150px"
          >
            <el-option label="上架" :value="1" />
            <el-option label="下架" :value="0" />
            <el-option label="审核中" :value="2" />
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
          <el-icon><Goods /></el-icon>
          <span>商品列表</span>
        </div>
        <div class="table-actions">
          <el-button
            type="success"
            :disabled="multiple"
            @click="handleBatchUpdateStatus(1)"
          >
            <el-icon><CircleCheck /></el-icon>
            批量上架
          </el-button>
          <el-button
            type="warning"
            :disabled="multiple"
            @click="handleBatchUpdateStatus(0)"
          >
            <el-icon><Warning /></el-icon>
            批量下架
          </el-button>
          <el-button
            type="danger"
            :disabled="multiple"
            @click="handleBatchDelete"
          >
            <el-icon><Delete /></el-icon>
            批量删除
          </el-button>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增商品
          </el-button>
        </div>
      </div>

      <el-table
        ref="tableRef"
        :data="tableData"
        v-loading="loading"
        border
        stripe
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column label="商品图片" width="100" align="center">
          <template #default="{ row }">
            <el-image
              :src="row.images?.[0] || 'https://placehold.co/80x80'"
              :preview-src-list="row.images"
              fit="cover"
              class="product-image"
            />
          </template>
        </el-table-column>
        <el-table-column prop="name" label="商品名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="categoryName" label="分类" width="120" />
        <el-table-column label="价格" width="120" align="right">
          <template #default="{ row }">
            <span class="price">¥{{ row.price?.toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="80" align="center" />
        <el-table-column prop="sales" label="销量" width="80" align="center" />
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <StatusTag :status="row.status" type="product" />
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="160" />
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button
              v-if="row.status === 1"
              type="warning"
              link
              size="small"
              @click="handleUpdateStatus(row, 0)"
            >
              下架
            </el-button>
            <el-button
              v-else
              type="success"
              link
              size="small"
              @click="handleUpdateStatus(row, 1)"
            >
              上架
            </el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">
              <el-icon><Delete /></el-icon>
              删除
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
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Search,
  Plus,
  Edit,
  Delete,
  Warning,
  CircleCheck,
  Goods
} from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import Pagination from '@/components/Pagination.vue'
import {
  getProductList,
  deleteProduct,
  batchDeleteProducts,
  updateProductStatus,
  batchUpdateStatus
} from '@/api/product'
import { getCategoryTree } from '@/api/category'

const tableRef = ref(null)
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const selectedIds = ref([])
const categoryOptions = ref([])

const queryParams = reactive({
  page: 1,
  size: 10,
  name: '',
  categoryId: '',
  status: ''
})

const multiple = computed(() => selectedIds.value.length === 0)

const getList = async () => {
  loading.value = true
  try {
    const res = await getProductList(queryParams)
    tableData.value = res.data.list || []
    total.value = res.data.total || 0
  } catch (error) {
    console.error('Get product list error:', error)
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
  queryParams.name = ''
  queryParams.categoryId = ''
  queryParams.status = ''
  handleQuery()
}

const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.id)
}

const handleAdd = () => {
  router.push('/product/form')
}

const handleEdit = (row) => {
  router.push(`/product/form?id=${row.id}`)
}

const handleUpdateStatus = async (row, status) => {
  const action = status === 1 ? '上架' : '下架'
  try {
    await ElMessageBox.confirm(`确定要${action}该商品吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await updateProductStatus(row.id, status)
    ElMessage.success(`${action}成功`)
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(`${action}失败`)
    }
  }
}

const handleBatchUpdateStatus = async (status) => {
  const action = status === 1 ? '上架' : '下架'
  try {
    await ElMessageBox.confirm(`确定要${action}选中的${selectedIds.value.length}个商品吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await batchUpdateStatus(selectedIds.value, status)
    ElMessage.success(`批量${action}成功`)
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(`批量${action}失败`)
    }
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该商品吗？删除后不可恢复！', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteProduct(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleBatchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定要删除选中的${selectedIds.value.length}个商品吗？删除后不可恢复！`, '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await batchDeleteProducts(selectedIds.value)
    ElMessage.success('批量删除成功')
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('批量删除失败')
    }
  }
}

onMounted(() => {
  getList()
  getCategories()
})
</script>

<style lang="scss" scoped>
.product-list-wrapper {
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
    width: 60px;
    height: 60px;
    border-radius: 4px;
    object-fit: cover;
  }

  .price {
    color: #f56c6c;
    font-weight: 600;
  }
}
</style>
