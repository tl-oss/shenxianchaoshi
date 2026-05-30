<template>
  <div class="header-wrapper">
    <div class="header-left">
      <div class="toggle-btn" @click="appStore.toggleSidebar()">
        <el-icon>
          <component :is="appStore.sidebar.opened ? 'Fold' : 'Expand'" />
        </el-icon>
      </div>
    </div>
    <div class="header-right">
      <el-tooltip content="全屏" placement="bottom">
        <el-icon class="header-icon" @click="toggleFullscreen">
          <FullScreen />
        </el-icon>
      </el-tooltip>
      <el-tooltip content="主题设置" placement="bottom">
        <el-dropdown trigger="click" @command="handleThemeChange">
          <el-icon class="header-icon">
            <Brush />
          </el-icon>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="light" :class="{ active: appStore.theme === 'light' }">
                <el-icon><Sunny /></el-icon> 浅色
              </el-dropdown-item>
              <el-dropdown-item command="dark" :class="{ active: appStore.theme === 'dark' }">
                <el-icon><Moon /></el-icon> 深色
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-tooltip>
      <el-tooltip content="消息通知" placement="bottom">
        <el-badge :value="3" :hidden="false" class="notification-badge">
          <el-icon class="header-icon">
            <Bell />
          </el-icon>
        </el-badge>
      </el-tooltip>
      <el-dropdown trigger="click" class="user-dropdown">
        <div class="user-info">
          <el-avatar :size="36" :src="userStore.userInfo.avatar">
            {{ userStore.userInfo.username?.charAt(0)?.toUpperCase() }}
          </el-avatar>
          <span class="username">{{ userStore.userInfo.nickname || userStore.userInfo.username }}</span>
          <el-icon class="arrow-icon"><CaretBottom /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="goToProfile">
              <el-icon><User /></el-icon> 个人中心
            </el-dropdown-item>
            <el-dropdown-item @click="goToMember">
              <el-icon><GoldMedal /></el-icon> 会员信息
            </el-dropdown-item>
            <el-dropdown-item divided @click="showChangePassword">
              <el-icon><Lock /></el-icon> 修改密码
            </el-dropdown-item>
            <el-dropdown-item divided @click="handleLogout">
              <el-icon><SwitchButton /></el-icon> 退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>

  <el-dialog
    v-model="passwordDialogVisible"
    title="修改密码"
    width="400px"
    :close-on-click-modal="false"
  >
    <el-form ref="passwordForm" :model="passwordForm" :rules="passwordRules" label-width="80px">
      <el-form-item label="原密码" prop="oldPassword">
        <el-input v-model="passwordForm.oldPassword" type="password" show-password placeholder="请输入原密码" />
      </el-form-item>
      <el-form-item label="新密码" prop="newPassword">
        <el-input v-model="passwordForm.newPassword" type="password" show-password placeholder="请输入新密码" />
      </el-form-item>
      <el-form-item label="确认密码" prop="confirmPassword">
        <el-input v-model="passwordForm.confirmPassword" type="password" show-password placeholder="请再次输入新密码" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="passwordDialogVisible = false">取消</el-button>
      <el-button type="primary" @click="handleChangePassword">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Fold,
  Expand,
  FullScreen,
  Brush,
  Sunny,
  Moon,
  Bell,
  CaretBottom,
  User,
  GoldMedal,
  Lock,
  SwitchButton
} from '@element-plus/icons-vue'
import { useAppStore } from '@/stores/app'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const appStore = useAppStore()
const userStore = useUserStore()

const passwordDialogVisible = ref(false)
const passwordForm = ref(null)
const passwordData = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordData.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const toggleFullscreen = () => {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen()
  } else {
    document.exitFullscreen()
  }
}

const handleThemeChange = (theme) => {
  appStore.setTheme(theme)
}

const goToProfile = () => {
  router.push('/user/profile')
}

const goToMember = () => {
  router.push('/member/info')
}

const showChangePassword = () => {
  passwordDialogVisible.value = true
  passwordData.oldPassword = ''
  passwordData.newPassword = ''
  passwordData.confirmPassword = ''
  passwordForm.value?.resetFields()
}

const handleChangePassword = async () => {
  if (!passwordForm.value) return
  try {
    await passwordForm.value.validate()
    await userStore.changePassword({
      oldPassword: passwordData.oldPassword,
      newPassword: passwordData.newPassword
    })
    ElMessage.success('密码修改成功')
    passwordDialogVisible.value = false
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(error.message || '密码修改失败')
    }
  }
}

const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    await userStore.logout()
    ElMessage.success('退出成功')
    router.push('/login')
  }).catch(() => {})
}
</script>

<style lang="scss" scoped>
.header-wrapper {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
}

.toggle-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    background: #f0f2f5;
  }

  .el-icon {
    font-size: 18px;
    color: #333;
  }
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-icon {
  font-size: 20px;
  color: #666;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    color: #67c23a;
  }
}

.notification-badge {
  cursor: pointer;
}

.user-dropdown {
  cursor: pointer;

  .user-info {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0 8px;
    border-radius: 4px;
    transition: all 0.2s;

    &:hover {
      background: #f0f2f5;
    }

    .username {
      font-size: 14px;
      color: #333;
      max-width: 100px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .arrow-icon {
      font-size: 12px;
      color: #999;
    }
  }
}

.active {
  color: #67c23a;
}
</style>
