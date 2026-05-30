<template>
  <div class="member-info-wrapper">
    <div class="member-card">
      <div class="member-header">
        <div class="member-avatar">
          <el-avatar :size="80" :src="memberInfo.avatar">
            {{ memberInfo.nickname?.charAt(0)?.toUpperCase() }}
          </el-avatar>
          <div class="member-info">
            <h2 class="member-name">{{ memberInfo.nickname || memberInfo.username }}</h2>
            <div class="member-level">
              <el-tag :type="getLevelType(memberInfo.level)" effect="dark" size="small">
                {{ getLevelName(memberInfo.level) }}
              </el-tag>
              <span class="growth">成长值: {{ memberInfo.growth || 0 }}</span>
            </div>
            <p class="member-phone">{{ memberInfo.phone }}</p>
          </div>
        </div>
        <div class="member-stats">
          <div class="stat-item">
            <p class="stat-value">{{ memberInfo.points || 0 }}</p>
            <p class="stat-label">积分</p>
          </div>
          <div class="stat-item">
            <p class="stat-value">¥{{ memberInfo.balance?.toFixed(2) || '0.00' }}</p>
            <p class="stat-label">余额</p>
          </div>
          <div class="stat-item">
            <p class="stat-value">{{ memberInfo.couponCount || 0 }}</p>
            <p class="stat-label">优惠券</p>
          </div>
          <div class="stat-item">
            <p class="stat-value">{{ memberInfo.orderCount || 0 }}</p>
            <p class="stat-label">订单数</p>
          </div>
        </div>
      </div>
      <div class="level-progress">
        <div class="progress-info">
          <span>距离下一等级</span>
          <span>{{ memberInfo.nextLevelGrowth || 0 }} 成长值</span>
        </div>
        <el-progress
          :percentage="getLevelProgress(memberInfo.growth, memberInfo.nextLevelGrowth)"
          :color="levelProgressColor"
          :stroke-width="8"
        />
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :lg="12" :md="24">
        <div class="info-card">
          <div class="card-header">
            <h3><el-icon><User /></el-icon> 基本信息</h3>
            <el-button type="primary" link @click="showEditDialog = true">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
          </div>
          <div class="info-list">
            <div class="info-item">
              <span class="label">用户名</span>
              <span class="value">{{ memberInfo.username }}</span>
            </div>
            <div class="info-item">
              <span class="label">昵称</span>
              <span class="value">{{ memberInfo.nickname || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="label">手机号</span>
              <span class="value">{{ memberInfo.phone }}</span>
            </div>
            <div class="info-item">
              <span class="label">邮箱</span>
              <span class="value">{{ memberInfo.email || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="label">性别</span>
              <span class="value">{{ memberInfo.gender === 1 ? '男' : memberInfo.gender === 2 ? '女' : '保密' }}</span>
            </div>
            <div class="info-item">
              <span class="label">生日</span>
              <span class="value">{{ memberInfo.birthday || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="label">注册时间</span>
              <span class="value">{{ memberInfo.createTime }}</span>
            </div>
          </div>
        </div>
      </el-col>

      <el-col :lg="12" :md="24">
        <div class="info-card">
          <div class="card-header">
            <h3><el-icon><Wallet /></el-icon> 账户操作</h3>
          </div>
          <div class="action-buttons">
            <el-button type="primary" size="large" @click="showRechargeDialog = true">
              <el-icon><Top /></el-icon>
              余额充值
            </el-button>
            <el-button type="success" size="large" @click="showExchangeDialog = true">
              <el-icon><Goods /></el-icon>
              积分兑换
            </el-button>
          </div>
          <div class="quick-links">
            <div class="link-item" @click="goToOrders">
              <el-icon><Document /></el-icon>
              <span>我的订单</span>
            </div>
            <div class="link-item" @click="goToCoupons">
              <el-icon><Ticket /></el-icon>
              <span>我的优惠券</span>
            </div>
            <div class="link-item" @click="goToFavorites">
              <el-icon><Star /></el-icon>
              <span>我的收藏</span>
            </div>
            <div class="link-item" @click="goToPoints">
              <el-icon><Medal /></el-icon>
              <span>积分记录</span>
            </div>
            <div class="link-item" @click="goToBalance">
              <el-icon><Money /></el-icon>
              <span>余额记录</span>
            </div>
          </div>
        </div>

        <div class="info-card">
          <div class="card-header">
            <h3><el-icon><DataLine /></el-icon> 会员权益</h3>
          </div>
          <div class="benefits-list">
            <div class="benefit-item">
              <el-icon><Discount /></el-icon>
              <div>
                <p class="benefit-title">专属折扣</p>
                <p class="benefit-desc">享受{{ getDiscount(memberInfo.level) }}折购物优惠</p>
              </div>
            </div>
            <div class="benefit-item">
              <el-icon><Present /></el-icon>
              <div>
                <p class="benefit-title">生日礼包</p>
                <p class="benefit-desc">生日当月获得专属优惠券礼包</p>
              </div>
            </div>
            <div class="benefit-item">
              <el-icon><Van /></el-icon>
              <div>
                <p class="benefit-title">免配送费</p>
                <p class="benefit-desc">每月{{ getFreeDeliveryCount(memberInfo.level) }}次免配送费</p>
              </div>
            </div>
            <div class="benefit-item">
              <el-icon><Service /></el-icon>
              <div>
                <p class="benefit-title">专属客服</p>
                <p class="benefit-desc">优先处理您的售后问题</p>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-dialog v-model="showEditDialog" title="编辑资料" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="昵称">
          <el-input v-model="editForm.nickname" placeholder="请输入昵称" />
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="editForm.gender">
            <el-radio :value="1">男</el-radio>
            <el-radio :value="2">女</el-radio>
            <el-radio :value="0">保密</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="生日">
          <el-date-picker
            v-model="editForm.birthday"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择生日"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="头像">
          <ImageUpload v-model="editForm.avatar" :limit="1" :auto-upload="true" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSave">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showRechargeDialog" title="余额充值" width="400px">
      <el-form :model="rechargeForm" label-width="80px">
        <el-form-item label="充值金额">
          <el-radio-group v-model="rechargeForm.amount">
            <el-radio :value="50">¥50</el-radio>
            <el-radio :value="100">¥100</el-radio>
            <el-radio :value="200">¥200</el-radio>
            <el-radio :value="500">¥500</el-radio>
            <el-radio :value="1000">¥1000</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="自定义">
          <el-input-number v-model="rechargeForm.customAmount" :min="1" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="支付方式">
          <el-radio-group v-model="rechargeForm.payMethod">
            <el-radio :value="1">微信支付</el-radio>
            <el-radio :value="2">支付宝</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRechargeDialog = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">充值</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showExchangeDialog" title="积分兑换" width="400px">
      <el-form :model="exchangeForm" label-width="80px">
        <el-form-item label="当前积分">
          <el-input :model-value="memberInfo.points || 0" disabled />
        </el-form-item>
        <el-form-item label="兑换余额">
          <el-input-number
            v-model="exchangeForm.points"
            :min="100"
            :step="100"
            :max="memberInfo.points || 0"
            style="width: 100%"
          />
          <p class="tip">100积分 = ¥1，可兑换 ¥{{ (exchangeForm.points / 100).toFixed(2) }}</p>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showExchangeDialog = false">取消</el-button>
        <el-button type="primary" @click="handleExchange">兑换</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  User,
  Edit,
  Wallet,
  Top,
  Goods,
  Document,
  Star,
  Medal,
  Money,
  DataLine,
  Discount,
  Present,
  Van,
  Service
} from '@element-plus/icons-vue'
import ImageUpload from '@/components/ImageUpload.vue'
import {
  getMemberInfo,
  updateMemberInfo,
  rechargeBalance,
  exchangePoints
} from '@/api/member'

const router = useRouter()
const loading = ref(false)
const memberInfo = ref({})
const showEditDialog = ref(false)
const showRechargeDialog = ref(false)
const showExchangeDialog = ref(false)

const editForm = reactive({
  nickname: '',
  gender: 0,
  birthday: '',
  avatar: ''
})

const rechargeForm = reactive({
  amount: 100,
  customAmount: null,
  payMethod: 1
})

const exchangeForm = reactive({
  points: 100
})

const levelProgressColor = ref('#67c23a')

const getLevelType = (level) => {
  const types = ['info', '', 'warning', 'danger']
  return types[level] || 'info'
}

const getLevelName = (level) => {
  const names = ['普通会员', '银卡会员', '金卡会员', '钻石会员']
  return names[level] || '普通会员'
}

const getLevelProgress = (current, next) => {
  if (!next || next === 0) return 100
  return Math.min(Math.round((current / next) * 100), 100)
}

const getDiscount = (level) => {
  const discounts = [10, 9.8, 9.5, 9]
  return discounts[level] || 10
}

const getFreeDeliveryCount = (level) => {
  const counts = [2, 5, 10, 99]
  return counts[level] || 2
}

const loadMemberInfo = async () => {
  loading.value = true
  try {
    const res = await getMemberInfo()
    memberInfo.value = res.data || {}
    Object.assign(editForm, {
      nickname: memberInfo.value.nickname || '',
      gender: memberInfo.value.gender || 0,
      birthday: memberInfo.value.birthday || '',
      avatar: memberInfo.value.avatar || ''
    })
  } catch (error) {
    console.error('Get member info error:', error)
  } finally {
    loading.value = false
  }
}

const handleSave = async () => {
  try {
    await updateMemberInfo(editForm)
    ElMessage.success('保存成功')
    showEditDialog.value = false
    loadMemberInfo()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const handleRecharge = async () => {
  try {
    const amount = rechargeForm.customAmount || rechargeForm.amount
    await rechargeBalance({ amount, payMethod: rechargeForm.payMethod })
    ElMessage.success('充值成功')
    showRechargeDialog.value = false
    loadMemberInfo()
  } catch (error) {
    ElMessage.error('充值失败')
  }
}

const handleExchange = async () => {
  try {
    await exchangePoints({ points: exchangeForm.points })
    ElMessage.success('兑换成功')
    showExchangeDialog.value = false
    loadMemberInfo()
  } catch (error) {
    ElMessage.error('兑换失败')
  }
}

const goToOrders = () => router.push('/order/list')
const goToCoupons = () => router.push('/member/coupons')
const goToFavorites = () => router.push('/member/favorites')
const goToPoints = () => router.push('/member/points')
const goToBalance = () => router.push('/member/balance')

onMounted(() => {
  loadMemberInfo()
})
</script>

<style lang="scss" scoped>
.member-info-wrapper {
  .member-card {
    background: linear-gradient(135deg, #67c23a 0%, #529b2e 100%);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 16px;
    color: #fff;

    .member-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 20px;
    }

    .member-avatar {
      display: flex;
      gap: 16px;

      .member-info {
        .member-name {
          font-size: 24px;
          font-weight: 600;
          margin: 0 0 8px 0;
        }

        .member-level {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-bottom: 8px;

          .growth {
            font-size: 13px;
            opacity: 0.9;
          }
        }

        .member-phone {
          font-size: 14px;
          opacity: 0.85;
          margin: 0;
        }
      }
    }

    .member-stats {
      display: flex;
      gap: 40px;

      .stat-item {
        text-align: center;

        .stat-value {
          font-size: 28px;
          font-weight: 600;
          margin: 0 0 4px 0;
        }

        .stat-label {
          font-size: 13px;
          opacity: 0.85;
          margin: 0;
        }
      }
    }

    .level-progress {
      background: rgba(255, 255, 255, 0.15);
      border-radius: 8px;
      padding: 16px;

      .progress-info {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;
        font-size: 13px;
      }
    }
  }

  .info-card {
    background: #fff;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid #eee;

      h3 {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: #333;
        margin: 0;

        .el-icon {
          color: #67c23a;
        }
      }
    }
  }

  .info-list {
    .info-item {
      display: flex;
      justify-content: space-between;
      padding: 10px 0;
      border-bottom: 1px dashed #f0f0f0;

      &:last-child {
        border-bottom: none;
      }

      .label {
        color: #999;
        font-size: 14px;
      }

      .value {
        color: #333;
        font-size: 14px;
      }
    }
  }

  .action-buttons {
    display: flex;
    gap: 16px;
    margin-bottom: 20px;

    .el-button {
      flex: 1;
    }
  }

  .quick-links {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px;

    .link-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
      padding: 16px 8px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s;

      &:hover {
        background: #f5f7fa;
      }

      .el-icon {
        font-size: 24px;
        color: #67c23a;
      }

      span {
        font-size: 13px;
        color: #666;
      }
    }
  }

  .benefits-list {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;

    .benefit-item {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 12px;
      background: #f8f9fa;
      border-radius: 8px;

      .el-icon {
        font-size: 24px;
        color: #67c23a;
        flex-shrink: 0;
      }

      .benefit-title {
        font-size: 14px;
        font-weight: 500;
        color: #333;
        margin: 0 0 4px 0;
      }

      .benefit-desc {
        font-size: 12px;
        color: #999;
        margin: 0;
      }
    }
  }

  .tip {
    font-size: 12px;
    color: #999;
    margin: 8px 0 0 0;
  }

  :deep(.el-progress__text) {
    color: #fff;
    font-size: 12px;
  }
}
</style>
