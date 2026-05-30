<template>
  <div class="favorite-list-wrapper">
    <div class="filter-card">
      <div class="filter-left">
        <el-input
          v-model="queryParams.keyword"
          placeholder="搜索收藏的商品"
          clearable
          style="width: 250px"
          prefix-icon="Search"
          @keyup.enter="handleQuery"
        />
      </div>
      <div class="filter-right">
        <el-button type="danger" :disabled="selectedIds.length === 0" @click="handleBatchRemove">
          <el-icon><Delete /></el-icon>
          批量删除
        </el-button>
      </div>
    </div>

    <div v-if="tableData.length > 0" class="product-grid">
      <div
        v-for="item in tableData"
        :key="item.id"
        class="product-card"
      >
        <el-checkbox
          v-model="selectedIds"
          :value="item.id"
          class="product-checkbox"
        />
        <el-image
          :src="item.productImage || 'https://placehold.co/200x200'"
          fit="cover"
          class="product-image"
          @click="goToDetail(item)"
        />
        <div class="product-info" @click="goToDetail(item)">
          <h3 class="product-name">{{ item.productName }}</h3>
          <p class="product-category">{{ item.categoryName }}</p>
          <div class="product-bottom">
            <span class="product-price">¥{{ item.price?.toFixed(2) }}</span>
            <span class="product-sales">已售{{ item.sales || 0 }}</span>
          </div>
        </div>
        <div class="product-actions">
          <el-button type="primary" size="small" @click="handleAddCart(item)">
            <el-icon><ShoppingCart /></el-icon>
            加入购物车
          </el-button>
          <el-button type="danger" text size="small" @click="handleRemove(item)">
            <el-icon><Star /></el-icon>
            取消收藏
          </el-button>
        </div>
      </div>
    </div>

    <Empty v-if="tableData.length === 0 && !loading" type="favorite" description="暂无收藏商品" show-action action-text="去逛逛" @action="goToProduct" />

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
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, ShoppingCart, Star, Search } from '@element-plus/icons-vue'
import Empty from '@/components/Empty.vue'
import { getFavoriteList, removeFavorite, batchRemoveFavorites } from '@/api/favorite'
import { useCartStore } from '@/stores/cart'

const router = useRouter()
const cartStore = useCartStore()
const loading = ref(false)
const tableData = ref([])
const selectedIds = ref([])
const hasMore = ref(true)

const queryParams = reactive({
  page: 1,
  size: 12,
  keyword: ''
})

const getList = async (isRefresh = false) => {
  loading.value = true
  try {
    if (isRefresh) {
      queryParams.page = 1
      tableData.value = []
      selectedIds.value = []
    }
    const res = await getFavoriteList(queryParams)
    const list = res.data.list || []
    if (isRefresh) {
      tableData.value = list
    } else {
      tableData.value = [...tableData.value, ...list]
    }
    hasMore.value = tableData.value.length < (res.data.total || 0)
  } catch (error) {
    console.error('Get favorite list error:', error)
  } finally {
    loading.value = false
  }
}

const handleQuery = () => {
  getList(true)
}

const loadMore = () => {
  queryParams.page++
  getList()
}

const goToDetail = (item) => {
  router.push(`/product/form?id=${item.productId}`)
}

const goToProduct = () => {
  router.push('/product/list')
}

const handleAddCart = async (item) => {
  try {
    await cartStore.addToCart(item.productId, 1)
    ElMessage.success('已加入购物车')
  } catch (error) {
    ElMessage.error('加入购物车失败')
  }
}

const handleRemove = async (item) => {
  try {
    await ElMessageBox.confirm('确定要取消收藏该商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await removeFavorite(item.id)
    ElMessage.success('已取消收藏')
    getList(true)
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const handleBatchRemove = async () => {
  try {
    await ElMessageBox.confirm(`确定要取消收藏选中的${selectedIds.value.length}个商品吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await batchRemoveFavorites(selectedIds.value)
    ElMessage.success('批量取消成功')
    getList(true)
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(() => {
  getList(true)
})
</script>

<style lang="scss" scoped>
.favorite-list-wrapper {
  .filter-card {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #fff;
    padding: 16px 20px;
    border-radius: 8px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  }

  .product-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 16px;
  }

  .product-card {
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    transition: all 0.2s;

    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }

    .product-checkbox {
      position: absolute;
      top: 12px;
      left: 12px;
      z-index: 10;
    }

    .product-image {
      width: 100%;
      height: 200px;
      cursor: pointer;
    }

    .product-info {
      padding: 12px;
      cursor: pointer;

      .product-name {
        font-size: 14px;
        color: #333;
        margin: 0 0 4px 0;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        height: 40px;
        line-height: 20px;
      }

      .product-category {
        font-size: 12px;
        color: #999;
        margin: 0 0 8px 0;
      }

      .product-bottom {
        display: flex;
        justify-content: space-between;
        align-items: center;

        .product-price {
          font-size: 18px;
          color: #f56c6c;
          font-weight: 600;
        }

        .product-sales {
          font-size: 12px;
          color: #999;
        }
      }
    }

    .product-actions {
      display: flex;
      padding: 0 12px 12px 12px;
      gap: 8px;

      .el-button {
        flex: 1;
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
