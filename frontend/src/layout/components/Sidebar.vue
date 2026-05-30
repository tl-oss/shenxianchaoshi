<template>
  <div class="sidebar-wrapper">
    <div class="logo">
      <img src="@/assets/images/logo.png" alt="logo" class="logo-img" />
      <h1 v-show="appStore.sidebar.opened" class="logo-title">生鲜市场</h1>
    </div>
    <el-scrollbar class="sidebar-scrollbar">
      <el-menu
        :default-active="activeMenu"
        :collapse="!appStore.sidebar.opened"
        :collapse-transition="false"
        :unique-opened="true"
        background-color="transparent"
        text-color="#bfcbd9"
        active-text-color="#67c23a"
        router
        class="sidebar-menu"
      >
        <template v-for="route in menuRoutes" :key="route.path">
          <el-sub-menu
            v-if="route.children && route.children.length > 0 && !route.hidden"
            :index="route.path"
          >
            <template #title>
              <el-icon v-if="route.meta.icon">
                <component :is="route.meta.icon" />
              </el-icon>
              <span>{{ route.meta.title }}</span>
            </template>
            <template v-for="child in route.children" :key="child.path">
              <el-menu-item
                v-if="!child.hidden"
                :index="resolvePath(route.path, child.path)"
              >
                <el-icon v-if="child.meta.icon">
                  <component :is="child.meta.icon" />
                </el-icon>
                <template #title>{{ child.meta.title }}</template>
              </el-menu-item>
            </template>
          </el-sub-menu>
          <el-menu-item
            v-else-if="!route.hidden"
            :index="route.path === '/' ? '/dashboard' : route.path"
          >
            <el-icon v-if="route.meta.icon">
              <component :is="route.meta.icon" />
            </el-icon>
            <template #title>{{ route.meta.title }}</template>
          </el-menu-item>
        </template>
      </el-menu>
    </el-scrollbar>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { useUserStore } from '@/stores/user'
import {
  Home,
  Goods,
  List,
  Menu,
  ShoppingCart,
  User,
  UserFilled,
  Setting,
  Box,
  Document,
  Location,
  Van,
  DataAnalysis,
  TrendCharts,
  User,
  Wallet,
  GoldMedal,
  Star,
  Tools
} from '@element-plus/icons-vue'

const route = useRoute()
const appStore = useAppStore()
const userStore = useUserStore()

const iconMap = {
  Home,
  Goods,
  List,
  Menu,
  ShoppingCart,
  User,
  UserFilled,
  Setting,
  Box,
  Document,
  Location,
  Van,
  DataAnalysis,
  TrendCharts,
  Wallet,
  GoldMedal,
  Star,
  Tools
}

const menuRoutes = computed(() => {
  return userStore.routes.filter(route => !route.hidden)
})

const activeMenu = computed(() => {
  return route.path
})

const resolvePath = (parentPath, childPath) => {
  if (childPath.startsWith('/')) {
    return childPath
  }
  return `${parentPath}/${childPath}`.replace(/\/+/g, '/')
}
</script>

<style lang="scss" scoped>
.sidebar-wrapper {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16px;
  background: rgba(255, 255, 255, 0.02);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);

  .logo-img {
    width: 32px;
    height: 32px;
  }

  .logo-title {
    margin-left: 12px;
    font-size: 18px;
    font-weight: 600;
    color: #fff;
    white-space: nowrap;
    transition: opacity 0.3s;
  }
}

.sidebar-scrollbar {
  flex: 1;
  height: calc(100% - 60px);
}

.sidebar-menu {
  border-right: none;
  background: transparent;

  :deep(.el-menu-item),
  :deep(.el-sub-menu__title) {
    height: 50px;
    line-height: 50px;
    margin: 4px 8px;
    border-radius: 4px;

    &:hover {
      background: rgba(103, 194, 58, 0.1);
      color: #67c23a;
    }
  }

  :deep(.el-menu-item.is-active) {
    background: linear-gradient(90deg, rgba(103, 194, 58, 0.2) 0%, rgba(103, 194, 58, 0.05) 100%);
    color: #67c23a;
    border-left: 3px solid #67c23a;
  }

  :deep(.el-sub-menu__icon-arrow) {
    color: #bfcbd9;
  }
}
</style>
