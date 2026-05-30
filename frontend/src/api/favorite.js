import request from '@/utils/request'

export function getFavoriteList(params) {
  return request({
    url: '/favorites',
    method: 'get',
    params
  })
}

export function addFavorite(productId) {
  return request({
    url: '/favorites',
    method: 'post',
    data: { productId }
  })
}

export function removeFavorite(id) {
  return request({
    url: `/favorites/${id}`,
    method: 'delete'
  })
}

export function batchRemoveFavorites(ids) {
  return request({
    url: '/favorites/batch',
    method: 'delete',
    data: { ids }
  })
}

export function checkFavorite(productId) {
  return request({
    url: `/favorites/check/${productId}`,
    method: 'get'
  })
}

export function toggleFavorite(productId) {
  return request({
    url: '/favorites/toggle',
    method: 'post',
    data: { productId }
  })
}

export function getFavoriteCount() {
  return request({
    url: '/favorites/count',
    method: 'get'
  })
}
