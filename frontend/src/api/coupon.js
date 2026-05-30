import request from '@/utils/request'

export function getCouponList(params) {
  return request({
    url: '/coupons',
    method: 'get',
    params
  })
}

export function getCouponById(id) {
  return request({
    url: `/coupons/${id}`,
    method: 'get'
  })
}

export function createCoupon(data) {
  return request({
    url: '/coupons',
    method: 'post',
    data
  })
}

export function updateCoupon(id, data) {
  return request({
    url: `/coupons/${id}`,
    method: 'put',
    data
  })
}

export function deleteCoupon(id) {
  return request({
    url: `/coupons/${id}`,
    method: 'delete'
  })
}

export function updateCouponStatus(id, status) {
  return request({
    url: `/coupons/${id}/status`,
    method: 'put',
    data: { status }
  })
}

export function getMyCoupons(params) {
  return request({
    url: '/coupons/my',
    method: 'get',
    params
  })
}

export function receiveCoupon(id) {
  return request({
    url: `/coupons/${id}/receive`,
    method: 'post'
  })
}

export function useCoupon(id, orderId) {
  return request({
    url: `/coupons/${id}/use`,
    method: 'put',
    data: { orderId }
  })
}

export function getAvailableCoupons(amount) {
  return request({
    url: '/coupons/available',
    method: 'get',
    params: { amount }
  })
}

export function getCouponStatistics(params) {
  return request({
    url: '/coupons/statistics',
    method: 'get',
    params
  })
}
