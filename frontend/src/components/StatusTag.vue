<template>
  <el-tag
    :type="tagType"
    :effect="effect"
    :size="size"
    :round="round"
    :hit="hit"
  >
    {{ displayText }}
  </el-tag>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: {
    type: [String, Number],
    required: true
  },
  type: {
    type: String,
    default: 'status'
  },
  effect: {
    type: String,
    default: 'light'
  },
  size: {
    type: String,
    default: 'default'
  },
  round: {
    type: Boolean,
    default: true
  },
  hit: {
    type: Boolean,
    default: false
  }
})

const statusMap = {
  status: {
    0: { text: '禁用', type: 'danger' },
    1: { text: '启用', type: 'success' }
  },
  order: {
    0: { text: '待支付', type: 'warning' },
    1: { text: '待发货', type: 'primary' },
    2: { text: '待收货', type: 'info' },
    3: { text: '已完成', type: 'success' },
    4: { text: '已取消', type: 'danger' },
    5: { text: '退款中', type: 'warning' },
    6: { text: '已退款', type: 'info' }
  },
  payment: {
    0: { text: '未支付', type: 'warning' },
    1: { text: '已支付', type: 'success' },
    2: { text: '退款中', type: 'warning' },
    3: { text: '已退款', type: 'info' }
  },
  delivery: {
    0: { text: '待接单', type: 'warning' },
    1: { text: '待取货', type: 'primary' },
    2: { text: '配送中', type: 'info' },
    3: { text: '已完成', type: 'success' },
    4: { text: '已取消', type: 'danger' }
  },
  product: {
    0: { text: '下架', type: 'info' },
    1: { text: '上架', type: 'success' },
    2: { text: '审核中', type: 'warning' }
  },
  inventory: {
    0: { text: '正常', type: 'success' },
    1: { text: '库存不足', type: 'warning' },
    2: { text: '库存预警', type: 'danger' }
  },
  coupon: {
    0: { text: '未开始', type: 'info' },
    1: { text: '进行中', type: 'success' },
    2: { text: '已结束', type: 'warning' },
    3: { text: '已失效', type: 'danger' }
  },
  review: {
    0: { text: '待审核', type: 'warning' },
    1: { text: '已通过', type: 'success' },
    2: { text: '已拒绝', type: 'danger' }
  },
  member: {
    0: { text: '普通会员', type: 'info' },
    1: { text: '银卡会员', type: '' },
    2: { text: '金卡会员', type: 'warning' },
    3: { text: '钻石会员', type: 'danger' }
  }
}

const displayText = computed(() => {
  const map = statusMap[props.type] || statusMap.status
  return map[props.status]?.text || props.status
})

const tagType = computed(() => {
  const map = statusMap[props.type] || statusMap.status
  return map[props.status]?.type || 'info'
})
</script>
