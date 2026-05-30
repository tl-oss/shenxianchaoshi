<template>
  <div class="image-upload-wrapper">
    <el-upload
      :action="uploadUrl"
      :headers="uploadHeaders"
      :file-list="fileList"
      :multiple="multiple"
      :limit="limit"
      :accept="accept"
      list-type="picture-card"
      :auto-upload="autoUpload"
      :before-upload="beforeUpload"
      :on-success="handleSuccess"
      :on-remove="handleRemove"
      :on-change="handleChange"
      :on-preview="handlePreview"
      :disabled="disabled"
    >
      <el-icon v-if="fileList.length < limit"><Plus /></el-icon>
      <template #tip>
        <div class="el-upload__tip" v-if="showTip">
          只能上传 {{ accept }} 文件，且不超过 {{ maxSize }}MB
        </div>
      </template>
    </el-upload>

    <el-dialog v-model="previewVisible" title="图片预览" width="600px" append-to-body>
      <img w-full :src="previewImage" alt="预览图片" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getToken } from '@/utils/auth'

const props = defineProps({
  modelValue: {
    type: [String, Array],
    default: ''
  },
  action: {
    type: String,
    default: '/api/products/upload'
  },
  multiple: {
    type: Boolean,
    default: false
  },
  limit: {
    type: Number,
    default: 5
  },
  accept: {
    type: String,
    default: 'image/*'
  },
  maxSize: {
    type: Number,
    default: 5
  },
  autoUpload: {
    type: Boolean,
    default: true
  },
  showTip: {
    type: Boolean,
    default: true
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'success', 'change'])

const fileList = ref([])
const previewVisible = ref(false)
const previewImage = ref('')

const uploadUrl = computed(() => props.action)

const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${getToken()}`
}))

watch(() => props.modelValue, (val) => {
  if (val) {
    if (Array.isArray(val)) {
      fileList.value = val.map((url, index) => ({
        name: `image-${index}`,
        url: url,
        uid: index
      }))
    } else {
      fileList.value = [{
        name: 'image',
        url: val,
        uid: 1
      }]
    }
  } else {
    fileList.value = []
  }
}, { immediate: true })

const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  const isLtSize = file.size / 1024 / 1024 < props.maxSize
  if (!isLtSize) {
    ElMessage.error(`图片大小不能超过 ${props.maxSize}MB!`)
    return false
  }
  return true
}

const handleSuccess = (response, file) => {
  if (response.code === 200 || response.code === 0) {
    const url = response.data.url || response.data
    file.url = url
    updateModelValue()
    emit('success', url, file)
    ElMessage.success('上传成功')
  } else {
    ElMessage.error(response.message || '上传失败')
    return false
  }
}

const handleRemove = (file, fileList) => {
  updateModelValue()
  emit('change', fileList)
}

const handleChange = (file, fileList) => {
  emit('change', fileList)
}

const handlePreview = (file) => {
  previewImage.value = file.url
  previewVisible.value = true
}

const updateModelValue = () => {
  const urls = fileList.value.map(item => item.url).filter(Boolean)
  if (props.multiple) {
    emit('update:modelValue', urls)
  } else {
    emit('update:modelValue', urls[0] || '')
  }
}

const submit = () => {
  return new Promise((resolve, reject) => {
    const files = fileList.value.filter(item => item.raw)
    if (files.length > 0) {
      const uploadPromises = files.map(file => {
        return new Promise((res, rej) => {
          const formData = new FormData()
          formData.append('file', file.raw)
          fetch(props.action, {
            method: 'POST',
            headers: {
              'Authorization': `Bearer ${getToken()}`
            },
            body: formData
          })
          .then(response => response.json())
          .then(data => {
            if (data.code === 200 || data.code === 0) {
              file.url = data.data.url || data.data
              res(file.url)
            } else {
              rej(data.message || '上传失败')
            }
          })
          .catch(rej)
        })
      })
      Promise.all(uploadPromises).then(() => {
        updateModelValue()
        resolve()
      }).catch(reject)
    } else {
      resolve()
    }
  })
}

defineExpose({ submit, fileList })
</script>

<style lang="scss" scoped>
.image-upload-wrapper {
  :deep(.el-upload--picture-card) {
    width: 100px;
    height: 100px;
  }

  :deep(.el-upload-list--picture-card .el-upload-list__item) {
    width: 100px;
    height: 100px;
  }
}
</style>
