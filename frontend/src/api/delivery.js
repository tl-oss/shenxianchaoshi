import request from '@/utils/request'

export function getDeliveryList(params) {
  return request({
    url: '/deliveries',
    method: 'get',
    params
  })
}

export function getDeliveryById(id) {
  return request({
    url: `/deliveries/${id}`,
    method: 'get'
  })
}

export function createDelivery(data) {
  return request({
    url: '/deliveries',
    method: 'post',
    data
  })
}

export function updateDelivery(id, data) {
  return request({
    url: `/deliveries/${id}`,
    method: 'put',
    data
  })
}

export function deleteDelivery(id) {
  return request({
    url: `/deliveries/${id}`,
    method: 'delete'
  })
}

export function updateDeliveryStatus(id, status, remark) {
  return request({
    url: `/deliveries/${id}/status`,
    method: 'put',
    data: { status, remark }
  })
}

export function getMyDeliveryTasks(params) {
  return request({
    url: '/deliveries/myTasks',
    method: 'get',
    params
  })
}

export function acceptDelivery(id) {
  return request({
    url: `/deliveries/${id}/accept`,
    method: 'put'
  })
}

export function pickUpDelivery(id) {
  return request({
    url: `/deliveries/${id}/pickUp`,
    method: 'put'
  })
}

export function completeDelivery(id, signImage) {
  return request({
    url: `/deliveries/${id}/complete`,
    method: 'put',
    data: { signImage }
  })
}

export function getDeliveryRoute(id) {
  return request({
    url: `/deliveries/${id}/route`,
    method: 'get'
  })
}

export function getDeliveryStatistics(params) {
  return request({
    url: '/deliveries/statistics',
    method: 'get',
    params
  })
}
