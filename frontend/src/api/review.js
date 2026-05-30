import request from '@/utils/request'

export function getReviewList(params) {
  return request({
    url: '/reviews',
    method: 'get',
    params
  })
}

export function getReviewById(id) {
  return request({
    url: `/reviews/${id}`,
    method: 'get'
  })
}

export function createReview(data) {
  return request({
    url: '/reviews',
    method: 'post',
    data
  })
}

export function updateReview(id, data) {
  return request({
    url: `/reviews/${id}`,
    method: 'put',
    data
  })
}

export function deleteReview(id) {
  return request({
    url: `/reviews/${id}`,
    method: 'delete'
  })
}

export function getProductReviews(productId, params) {
  return request({
    url: `/products/${productId}/reviews`,
    method: 'get',
    params
  })
}

export function getMyReviews(params) {
  return request({
    url: '/reviews/my',
    method: 'get',
    params
  })
}

export function getOrderReview(orderId) {
  return request({
    url: `/orders/${orderId}/review`,
    method: 'get'
  })
}

export function replyReview(id, replyContent) {
  return request({
    url: `/reviews/${id}/reply`,
    method: 'put',
    data: { replyContent }
  })
}

export function updateReviewStatus(id, status) {
  return request({
    url: `/reviews/${id}/status`,
    method: 'put',
    data: { status }
  })
}

export function likeReview(id) {
  return request({
    url: `/reviews/${id}/like`,
    method: 'post'
  })
}

export function uploadReviewImages(data) {
  return request({
    url: '/reviews/upload',
    method: 'post',
    data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
