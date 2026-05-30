import request from '@/utils/request'

export function getSystemConfig() {
  return request({
    url: '/config/system',
    method: 'get'
  })
}

export function updateSystemConfig(data) {
  return request({
    url: '/config/system',
    method: 'put',
    data
  })
}

export function getHomeConfig() {
  return request({
    url: '/config/home',
    method: 'get'
  })
}

export function updateHomeConfig(data) {
  return request({
    url: '/config/home',
    method: 'put',
    data
  })
}

export function getPaymentConfig() {
  return request({
    url: '/config/payment',
    method: 'get'
  })
}

export function updatePaymentConfig(data) {
  return request({
    url: '/config/payment',
    method: 'put',
    data
  })
}

export function getDeliveryConfig() {
  return request({
    url: '/config/delivery',
    method: 'get'
  })
}

export function updateDeliveryConfig(data) {
  return request({
    url: '/config/delivery',
    method: 'put',
    data
  })
}

export function getMemberConfig() {
  return request({
    url: '/config/member',
    method: 'get'
  })
}

export function updateMemberConfig(data) {
  return request({
    url: '/config/member',
    method: 'put',
    data
  })
}

export function uploadConfigImage(data) {
  return request({
    url: '/config/upload',
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
