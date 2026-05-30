<template>
  <div class="order-review-wrapper">
    <div class="detail-header">
      <el-button @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h2>订单评价</h2>
    </div>

    <div class="review-card">
      <div class="order-info">
        <div class="order-title">
          <span>订单号: {{ orderInfo.orderNo }}</span>
          <StatusTag :status="orderInfo.status" type="order" />
        </div>
        <div class="order-products">
          <div
            class="product-item"
            v-for="item in orderInfo.items"
            :key="item.id"
          >
            <el-image
              :src="item.productImage || 'https://placehold.co/80x80'"
              fit="cover"
              class="product-image"
            />
            <div class="product-info">
              <p class="product-name">{{ item.productName }}</p>
              <p class="product-spec">{{ item.spec || '默认规格' }}</p>
              <p class="product-price">¥{{ item.price?.toFixed(2) }} x {{ item.quantity }}</p>
            </div>
          </div>
        </div>
      </div>

      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="80px"
        class="review-form"
      >
        <el-form-item label="整体评分" prop="overallRating">
          <el-rate
            v-model="formData.overallRating"
            :max="5"
            :show-text="true"
            text-color="#ff9900"
            size="large"
          />
        </el-form-item>
        <el-form-item label="商品评分" prop="productRating">
          <el-rate
            v-model="formData.productRating"
            :max="5"
            :show-text="true"
            text-color="#ff9900"
            size="large"
          />
        </el-form-item>
        <el-form-item label="服务评分" prop="serviceRating">
          <el-rate
            v-model="formData.serviceRating"
            :max="5"
            :show-text="true"
            text-color="#ff9900"
            size="large"
          />
        </el-form-item>
        <el-form-item label="配送评分" prop="deliveryRating">
          <el-rate
            v-model="formData.deliveryRating"
            :max="5"
            :show-text="true"
            text-color="#ff9900"
            size="large"
          />
        </el-form-item>
        <el-form-item label="评价内容" prop="content">
          <el-input
            v-model="formData.content"
            type="textarea"
            :rows="5"
            placeholder="请分享您的购物体验，帮助其他用户做出更好的选择~"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="上传图片">
          <ImageUpload
            v-model="formData.images"
            :multiple="true"
            :limit="5"
            :auto-upload="true"
          />
        </el-form-item>
        <el-form-item label="匿名评价">
          <el-switch v-model="formData.isAnonymous" active-text="是" inactive-text="否" />
          <span class="tip">匿名评价将隐藏您的个人信息</span>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" :loading="submitting" @click="handleSubmit">
            提交评价
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import ImageUpload from '@/components/ImageUpload.vue'
import { getOrderById } from '@/api/order'
import { createReview } from '@/api/review'

const route = useRoute()
const router = useRouter()
const formRef = ref(null)
const submitting = ref(false)
const orderInfo = ref({
  items: []
})

const formData = reactive({
  orderId: '',
  overallRating: 5,
  productRating: 5,
  serviceRating: 5,
  deliveryRating: 5,
  content: '',
  images: [],
  isAnonymous: false
})

const formRules = {
  overallRating: [{ required: true, message: '请选择整体评分', trigger: 'change' }],
  productRating: [{ required: true, message: '请选择商品评分', trigger: 'change' }],
  serviceRating: [{ required: true, message: '请选择服务评分', trigger: 'change' }],
  deliveryRating: [{ required: true, message: '请选择配送评分', trigger: 'change' }],
  content: [
    { required: true, message: '请输入评价内容', trigger: 'blur' },
    { min: 10, message: '评价内容至少10个字', trigger: 'blur' }
  ]
}

const getOrderDetail = async (id) => {
  try {
    const res = await getOrderById(id)
    orderInfo.value = res.data || {}
  } catch (error) {
    console.error('Get order detail error:', error)
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
    submitting.value = true
    await createReview({
      ...formData,
      orderId: route.query.id
    })
    ElMessage.success('评价提交成功')
    router.push('/order/list')
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(error.message || '提交失败')
    }
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  if (route.query.id) {
    formData.orderId = route.query.id
    getOrderDetail(route.query.id)
  }
})
</script>

<style lang="scss" scoped>
.order-review-wrapper {
  .detail-header {
    display: flex;
    align-items: center;
    gap: 16px;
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
  }

  .review-card {
    background: #fff;
    padding: 24px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    max-width: 800px;
    margin: 0 auto;
  }

  .order-info {
    padding-bottom: 20px;
    margin-bottom: 20px;
    border-bottom: 1px solid #eee;

    .order-title {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      font-size: 14px;
      color: #666;
    }

    .order-products {
      .product-item {
        display: flex;
        gap: 12px;
        padding: 12px 0;
        border-bottom: 1px dashed #eee;

        &:last-child {
          border-bottom: none;
        }

        .product-image {
          width: 80px;
          height: 80px;
          border-radius: 4px;
          flex-shrink: 0;
        }

        .product-info {
          flex: 1;

          .product-name {
            font-size: 14px;
            font-weight: 500;
            color: #333;
            margin: 0 0 4px 0;
          }

          .product-spec {
            font-size: 12px;
            color: #999;
            margin: 0 0 4px 0;
          }

          .product-price {
            font-size: 14px;
            color: #f56c6c;
            font-weight: 500;
            margin: 0;
          }
        }
      }
    }
  }

  .review-form {
    :deep(.el-form-item__label) {
      font-weight: 500;
    }
  }

  .tip {
    font-size: 12px;
    color: #999;
    margin-left: 12px;
  }
}
</style>
