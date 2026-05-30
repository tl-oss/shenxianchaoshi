import request from '@/utils/request'

export function getCartList() {
  return request({
    url: '/cart',
    method: 'get'
  })
}

export function addToCart(data) {
  return request({
    url: '/cart',
    method: 'post',
    data
  })
}

export function updateCartItem(id, data) {
  return request({
    url: `/cart/${id}`,
    method: 'put',
    data
  })
}

export function removeCartItem(id) {
  return request({
    url: `/cart/${id}`,
    method: 'delete'
  })
}

export function clearCart() {
  return request({
    url: '/cart/clear',
    method: 'delete'
  })
}

export function batchRemoveItems(ids) {
  return request({
    url: '/cart/batch',
    method: 'delete',
    data: { ids }
  })
}

export function getCartCount() {
  return request({
    url: '/cart/count',
    method: 'get'
  })
}
