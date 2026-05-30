<template>
  <div class="product-form-wrapper">
    <div class="form-card">
      <div class="form-header">
        <el-button @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h2>{{ isEdit ? '编辑商品' : '新增商品' }}</h2>
      </div>

      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
        class="product-form"
      >
        <el-row :gutter="24">
          <el-col :span="12">
            <el-form-item label="商品名称" prop="name">
              <el-input v-model="formData.name" placeholder="请输入商品名称" maxlength="100" show-word-limit />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品分类" prop="categoryId">
              <el-cascader
                v-model="formData.categoryId"
                :options="categoryOptions"
                :props="{ value: 'id', label: 'name', children: 'children' }"
                placeholder="请选择商品分类"
                clearable
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="销售价格" prop="price">
              <el-input-number
                v-model="formData.price"
                :min="0.01"
                :precision="2"
                :step="0.1"
                placeholder="请输入销售价格"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="成本价格" prop="costPrice">
              <el-input-number
                v-model="formData.costPrice"
                :min="0"
                :precision="2"
                :step="0.1"
                placeholder="请输入成本价格"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="库存数量" prop="stock">
              <el-input-number
                v-model="formData.stock"
                :min="0"
                placeholder="请输入库存数量"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="库存预警" prop="minStock">
              <el-input-number
                v-model="formData.minStock"
                :min="0"
                placeholder="库存低于此值时预警"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="计量单位" prop="unit">
              <el-input v-model="formData.unit" placeholder="如：斤、个、份" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="商品排序" prop="sort">
              <el-input-number
                v-model="formData.sort"
                :min="0"
                placeholder="数值越小越靠前"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="商品简介" prop="brief">
              <el-input
                v-model="formData.brief"
                type="textarea"
                :rows="2"
                placeholder="请输入商品简介"
                maxlength="200"
                show-word-limit
              />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="商品图片" prop="images">
              <ImageUpload
                v-model="formData.images"
                :multiple="true"
                :limit="5"
                :auto-upload="true"
              />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="商品详情" prop="description">
              <div style="border: 1px solid #dcdfe6; border-radius: 4px;">
                <el-input
                  v-model="formData.description"
                  type="textarea"
                  :rows="8"
                  placeholder="请输入商品详情描述"
                />
              </div>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="是否推荐">
              <el-switch v-model="formData.isRecommend" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="是否热销">
              <el-switch v-model="formData.isHot" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="商品状态">
              <el-switch
                v-model="formData.status"
                :active-value="1"
                :inactive-value="0"
                active-text="上架"
                inactive-text="下架"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            <el-icon><Check /></el-icon>
            提交
          </el-button>
          <el-button @click="goBack">
            <el-icon><Close /></el-icon>
            取消
          </el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Check, Close } from '@element-plus/icons-vue'
import ImageUpload from '@/components/ImageUpload.vue'
import { getProductById, createProduct, updateProduct } from '@/api/product'
import { getCategoryTree } from '@/api/category'

const route = useRoute()
const router = useRouter()
const formRef = ref(null)
const submitting = ref(false)
const categoryOptions = ref([])

const isEdit = computed(() => !!route.query.id)

const formData = reactive({
  name: '',
  categoryId: [],
  price: '',
  costPrice: '',
  stock: 0,
  minStock: 10,
  unit: '斤',
  sort: 0,
  brief: '',
  description: '',
  images: [],
  isRecommend: false,
  isHot: false,
  status: 1
})

const formRules = {
  name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
  categoryId: [{ required: true, message: '请选择商品分类', trigger: 'change' }],
  price: [{ required: true, message: '请输入销售价格', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存数量', trigger: 'blur' }],
  images: [{ required: true, message: '请上传商品图片', trigger: 'change' }]
}

const getCategories = async () => {
  try {
    const res = await getCategoryTree()
    categoryOptions.value = res.data || []
  } catch (error) {
    console.error('Get categories error:', error)
  }
}

const getProductDetail = async (id) => {
  try {
    const res = await getProductById(id)
    const data = res.data
    Object.assign(formData, {
      ...data,
      categoryId: data.categoryPath || [data.categoryId]
    })
  } catch (error) {
    console.error('Get product detail error:', error)
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
    submitting.value = true
    const data = {
      ...formData,
      categoryId: Array.isArray(formData.categoryId) ? formData.categoryId[formData.categoryId.length - 1] : formData.categoryId
    }
    if (isEdit.value) {
      await updateProduct(route.query.id, data)
      ElMessage.success('编辑成功')
    } else {
      await createProduct(data)
      ElMessage.success('新增成功')
    }
    goBack()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(error.message || '操作失败')
    }
  } finally {
    submitting.value = false
  }
}

const goBack = () => {
  router.push('/product/list')
}

onMounted(() => {
  getCategories()
  if (isEdit.value) {
    getProductDetail(route.query.id)
  }
})
</script>

<style lang="scss" scoped>
.product-form-wrapper {
  .form-card {
    background: #fff;
    padding: 24px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .form-header {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 1px solid #eee;

      h2 {
        margin: 0;
        font-size: 18px;
        font-weight: 600;
        color: #333;
      }
    }
  }

  .product-form {
    max-width: 1000px;
  }
}
</style>
