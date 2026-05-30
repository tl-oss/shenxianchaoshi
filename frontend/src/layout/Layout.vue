<template>
  <div class="layout-wrapper" :class="{ 'sidebar-collapsed': !appStore.sidebar.opened }">
    <el-container class="layout-container">
      <el-aside :width="appStore.sidebar.opened ? '220px' : '64px'" class="layout-aside">
        <Sidebar />
      </el-aside>
      <el-container class="layout-main">
        <el-header class="layout-header">
          <Header />
        </el-header>
        <el-main class="layout-content">
          <Breadcrumb />
          <router-view v-slot="{ Component }">
            <transition name="fade-transform" mode="out-in">
              <keep-alive :include="cachedViews">
                <component :is="Component" :key="$route.fullPath" />
              </keep-alive>
            </transition>
          </router-view>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import Sidebar from './components/Sidebar.vue'
import Header from './components/Header.vue'
import Breadcrumb from './components/Breadcrumb.vue'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()

const cachedViews = computed(() => {
  return []
})
</script>

<style lang="scss" scoped>
.layout-wrapper {
  height: 100%;
  width: 100%;
  transition: all 0.28s;

  &.sidebar-collapsed {
    .layout-aside {
      width: 64px !important;
    }
  }
}

.layout-container {
  height: 100%;
}

.layout-aside {
  background: linear-gradient(180deg, #001529 0%, #002140 100%);
  transition: width 0.28s;
  overflow: hidden;
  box-shadow: 2px 0 6px rgba(0, 21, 41, 0.15);
}

.layout-main {
  background: #f0f2f5;
  overflow: hidden;
}

.layout-header {
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  padding: 0;
  height: 60px !important;
  line-height: 60px;
}

.layout-content {
  padding: 16px;
  overflow-y: auto;
  height: calc(100vh - 60px);
  background: #f0f2f5;
}

.fade-transform-enter-active,
.fade-transform-leave-active {
  transition: all 0.3s;
}

.fade-transform-enter-from {
  opacity: 0;
  transform: translateX(-30px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>
