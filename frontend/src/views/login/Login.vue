<template>
  <div class="login-container">
    <div class="login-wrapper">
      <div class="login-left">
        <div class="login-logo">
          <div class="logo-icon">
            <el-icon :size="80"><ShoppingBag /></el-icon>
          </div>
          <h1>生鲜市场管理系统</h1>
          <p>新鲜直达 · 品质保障</p>
        </div>
        <div class="login-features">
          <div class="feature-item">
            <el-icon><Goods /></el-icon>
            <span>丰富商品品类</span>
          </div>
          <div class="feature-item">
            <el-icon><Van /></el-icon>
            <span>快速配送服务</span>
          </div>
          <div class="feature-item">
            <el-icon><GoldMedal /></el-icon>
            <span>会员专属权益</span>
          </div>
        </div>
      </div>
      <div class="login-right">
        <div class="login-form-wrapper">
          <h2 class="login-title">欢迎登录</h2>
          <p class="login-subtitle">请输入您的账号信息</p>
          <el-tabs v-model="activeTab" class="login-tabs">
            <el-tab-pane label="账号登录" name="account">
              <el-form
                ref="loginFormRef"
                :model="loginForm"
                :rules="loginRules"
                class="login-form"
                @keyup.enter="handleLogin"
              >
                <el-form-item prop="account">
                  <el-input
                    v-model="loginForm.account"
                    placeholder="请输入用户名/手机号"
                    size="large"
                    :prefix-icon="User"
                  />
                </el-form-item>
                <el-form-item prop="password">
                  <el-input
                    v-model="loginForm.password"
                    type="password"
                    placeholder="请输入密码"
                    size="large"
                    :prefix-icon="Lock"
                    show-password
                  />
                </el-form-item>
                <div class="login-options">
                  <el-checkbox v-model="loginForm.rememberMe">记住我</el-checkbox>
                  <el-link type="primary" @click="showForgotPassword">忘记密码？</el-link>
                </div>
                <el-form-item>
                  <el-button
                    type="primary"
                    size="large"
                    class="login-btn"
                    :loading="loading"
                    @click="handleLogin"
                  >
                    登录
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>
            <el-tab-pane label="短信登录" name="sms">
              <el-form
                ref="smsFormRef"
                :model="smsForm"
                :rules="smsRules"
                class="login-form"
                @keyup.enter="handleSmsLogin"
              >
                <el-form-item prop="phone">
                  <el-input
                    v-model="smsForm.phone"
                    placeholder="请输入手机号"
                    size="large"
                    :prefix-icon="Iphone"
                  />
                </el-form-item>
                <el-form-item prop="code">
                  <el-input
                    v-model="smsForm.code"
                    placeholder="请输入验证码"
                    size="large"
                    :prefix-icon="Key"
                  >
                    <template #append>
                      <el-button
                        :disabled="smsCountdown > 0"
                        @click="sendSmsCode"
                      >
                        {{ smsCountdown > 0 ? `${smsCountdown}s` : '获取验证码' }}
                      </el-button>
                    </template>
                  </el-input>
                </el-form-item>
                <el-form-item>
                  <el-button
                    type="primary"
                    size="large"
                    class="login-btn"
                    :loading="loading"
                    @click="handleSmsLogin"
                  >
                    登录
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>
          </el-tabs>
          <div class="login-footer">
            <span>还没有账号？</span>
            <el-link type="primary" @click="goToRegister">立即注册</el-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  User,
  Lock,
  Iphone,
  Key,
  Goods,
  Van,
  GoldMedal,
  ShoppingBag
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { sendSmsCode as apiSendSmsCode } from '@/api/auth'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('account')
const loading = ref(false)
const loginFormRef = ref(null)
const smsFormRef = ref(null)
const smsCountdown = ref(0)
let countdownTimer = null

const loginForm = reactive({
  account: '',
  password: '',
  rememberMe: false
})

const smsForm = reactive({
  phone: '',
  code: ''
})

const validateAccount = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入用户名或手机号'))
  } else {
    callback()
  }
}

const loginRules = {
  account: [{ required: true, validator: validateAccount, trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const smsRules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  code: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    { len: 6, message: '验证码为6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  try {
    await loginFormRef.value.validate()
    loading.value = true
    await userStore.login({
      username: loginForm.account,
      password: loginForm.password,
      rememberMe: loginForm.rememberMe
    })
    ElMessage.success('登录成功')
    const redirect = route.query.redirect || '/'
    router.push(redirect)
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(error.message || '登录失败')
    }
  } finally {
    loading.value = false
  }
}

const sendSmsCode = async () => {
  if (!smsForm.phone) {
    ElMessage.warning('请先输入手机号')
    return
  }
  if (!/^1[3-9]\d{9}$/.test(smsForm.phone)) {
    ElMessage.warning('请输入正确的手机号')
    return
  }
  try {
    await apiSendSmsCode(smsForm.phone)
    ElMessage.success('验证码发送成功')
    smsCountdown.value = 60
    countdownTimer = setInterval(() => {
      smsCountdown.value--
      if (smsCountdown.value <= 0) {
        clearInterval(countdownTimer)
      }
    }, 1000)
  } catch (error) {
    ElMessage.error(error.message || '发送失败')
  }
}

const handleSmsLogin = async () => {
  if (!smsFormRef.value) return
  try {
    await smsFormRef.value.validate()
    loading.value = true
    await userStore.login({
      username: smsForm.phone,
      password: smsForm.code,
      rememberMe: true
    })
    ElMessage.success('登录成功')
    const redirect = route.query.redirect || '/'
    router.push(redirect)
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(error.message || '登录失败')
    }
  } finally {
    loading.value = false
  }
}

const showForgotPassword = () => {
  ElMessage.info('忘记密码功能开发中')
}

const goToRegister = () => {
  router.push('/register')
}

onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
})
</script>

<style lang="scss" scoped>
.login-container {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #67c23a 0%, #529b2e 50%, #409eff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-wrapper {
  width: 100%;
  max-width: 1000px;
  height: 600px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  display: flex;
  overflow: hidden;
}

.login-left {
  width: 50%;
  background: linear-gradient(135deg, #67c23a 0%, #529b2e 100%);
  padding: 60px 40px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  color: #fff;
}

.login-logo {
  .logo-icon {
    margin-bottom: 16px;
  }

  h1 {
    font-size: 32px;
    font-weight: 700;
    margin-bottom: 8px;
  }

  p {
    font-size: 16px;
    opacity: 0.9;
  }
}

.login-features {
  display: flex;
  flex-direction: column;
  gap: 24px;

  .feature-item {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 16px;

    .el-icon {
      font-size: 24px;
    }
  }
}

.login-right {
  width: 50%;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.login-form-wrapper {
  width: 100%;

  .login-title {
    font-size: 28px;
    font-weight: 600;
    color: #333;
    margin-bottom: 8px;
  }

  .login-subtitle {
    font-size: 14px;
    color: #999;
    margin-bottom: 32px;
  }
}

.login-tabs {
  :deep(.el-tabs__header) {
    margin-bottom: 24px;
  }

  :deep(.el-tabs__nav-wrap::after) {
    background-color: #e4e7ed;
  }

  :deep(.el-tabs__item) {
    font-size: 16px;
    font-weight: 500;
  }

  :deep(.el-tabs__active-bar) {
    background-color: #67c23a;
  }

  :deep(.el-tabs__item.is-active) {
    color: #67c23a;
  }
}

.login-form {
  .el-form-item {
    margin-bottom: 24px;
  }

  :deep(.el-input__wrapper) {
    padding: 12px 15px;
    border-radius: 8px;
  }

  :deep(.el-input__inner) {
    font-size: 14px;
  }
}

.login-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.login-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
  font-weight: 500;
  border-radius: 8px;
  background: linear-gradient(135deg, #67c23a 0%, #529b2e 100%);
  border: none;

  &:hover {
    background: linear-gradient(135deg, #529b2e 0%, #409eff 100%);
  }
}

.login-footer {
  margin-top: 24px;
  text-align: center;
  font-size: 14px;
  color: #999;

  .el-link {
    margin-left: 4px;
  }
}

@media (max-width: 768px) {
  .login-wrapper {
    flex-direction: column;
    height: auto;
  }

  .login-left,
  .login-right {
    width: 100%;
  }

  .login-left {
    padding: 40px 30px;
    text-align: center;
  }

  .login-features {
    flex-direction: row;
    justify-content: center;
    margin-top: 24px;
  }

  .login-right {
    padding: 40px 30px;
  }
}
</style>
