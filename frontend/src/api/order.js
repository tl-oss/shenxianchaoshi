import request from '@/utils/request'

export function getOrderList(params) {
  return request({
    url: '/orders',
    method: 'get',
    params
  })
}

export function getOrderById(id) {
  return request({
    url: `/orders/${id}`,
    method: 'get'
  })
}

export function createOrder(data) {
  return request({
    url: '/orders',
    method: 'post',
    data
  })
}

export function updateOrder(id, data) {
  return request({
    url: `/orders/${id}`,
    method: 'put',
    data
  })
}

export function deleteOrder(id) {
  return request({
    url: `/orders/${id}`,
    method: 'delete'
  })
}

export function updateOrderStatus(id, status, remark) {
  return request({
    url: `/orders/${id}/status`,
    method: 'put',
    data: { status, remark }
  })
}

export function cancelOrder(id, reason) {
  return request({
    url: `/orders/${id}/cancel`,
    method: 'put',
    data: { reason }
  })
}

export function confirmOrder(id) {
  return request({
    url: `/orders/${id}/confirm`,
    method: 'put'
  })
}

export function payOrder(id, payMethod) {
  return request({
    url: `/orders/${id}/pay`,
    method: 'post',
    data: { payMethod }
  })
}

export function getOrderStatistics(params) {
  return request({
    url: '/orders/statistics',
    method: 'get',
    params
  })
}

export function exportOrders(params) {
  return request({
    url: '/orders/export',
    method: 'get',
    params,
    responseType: 'blob'
  })
}
