<template>
  <div class="breadcrumb-wrapper">
    <el-breadcrumb separator="/">
      <el-breadcrumb-item
        v-for="(item, index) in breadcrumbList"
        :key="item.path"
        :to="index !== breadcrumbList.length - 1 ? item.path : undefined"
      >
        <el-icon v-if="item.meta.icon && index === 0" class="breadcrumb-icon">
          <component :is="item.meta.icon" />
        </el-icon>
        <span>{{ item.meta.title }}</span>
      </el-breadcrumb-item>
    </el-breadcrumb>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const breadcrumbList = computed(() => {
  return route.matched.filter(item => item.meta && item.meta.title)
})
</script>

<style lang="scss" scoped>
.breadcrumb-wrapper {
  margin-bottom: 16px;
  padding: 12px 16px;
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}

.breadcrumb-icon {
  margin-right: 4px;
}
</style>
