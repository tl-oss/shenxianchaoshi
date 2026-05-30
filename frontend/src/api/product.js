import request from '@/utils/request'

export function getProductList(params) {
  return request({
    url: '/products',
    method: 'get',
    params
  })
}

export function getProductById(id) {
  return request({
    url: `/products/${id}`,
    method: 'get'
  })
}

export function createProduct(data) {
  return request({
    url: '/products',
    method: 'post',
    data
  })
}

export function updateProduct(id, data) {
  return request({
    url: `/products/${id}`,
    method: 'put',
    data
  })
}

export function deleteProduct(id) {
  return request({
    url: `/products/${id}`,
    method: 'delete'
  })
}

export function batchDeleteProducts(ids) {
  return request({
    url: '/products/batch',
    method: 'delete',
    data: { ids }
  })
}

export function updateProductStatus(id, status) {
  return request({
    url: `/products/${id}/status`,
    method: 'put',
    data: { status }
  })
}

export function batchUpdateStatus(ids, status) {
  return request({
    url: '/products/batch/status',
    method: 'put',
    data: { ids, status }
  })
}

export function uploadProductImage(data) {
  return request({
    url: '/products/upload',
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
