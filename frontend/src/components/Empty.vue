<template>
  <div class="empty-wrapper" flex="dir:col items:center justify:center" p="10">
    <el-empty
      :image="image"
      :image-size="imageSize"
      :description="description"
    >
      <template #image v-if="!image">
        <el-icon :size="80" color="#c0c4cc">
          <component :is="iconComponent" />
        </el-icon>
      </template>
      <template #description>
        <span>{{ description }}</span>
      </template>
      <template #default v-if="showAction">
        <el-button type="primary" @click="$emit('action')">{{ actionText }}</el-button>
      </template>
    </el-empty>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import {
  Document,
  Goods,
  ShoppingCart,
  User,
  Bell,
  Star,
  Box,
  Search
} from '@element-plus/icons-vue'

const props = defineProps({
  type: {
    type: String,
    default: 'default'
  },
  description: {
    type: String,
    default: '暂无数据'
  },
  image: {
    type: String,
    default: ''
  },
  imageSize: {
    type: Number,
    default: 100
  },
  showAction: {
    type: Boolean,
    default: false
  },
  actionText: {
    type: String,
    default: '去添加'
  }
})

defineEmits(['action'])

const iconMap = {
  default: Document,
  data: Document,
  product: Goods,
  cart: ShoppingCart,
  user: User,
  order: Box,
  notification: Bell,
  favorite: Star,
  search: Search
}

const iconComponent = computed(() => {
  return iconMap[props.type] || iconMap.default
})
</script>

<style lang="scss" scoped>
.empty-wrapper {
  padding: 60px 20px;
  background: #fff;
  border-radius: 8px;
}
</style>
