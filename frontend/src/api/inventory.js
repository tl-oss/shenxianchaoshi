import request from '@/utils/request'

export function getInventoryList(params) {
  return request({
    url: '/inventories',
    method: 'get',
    params
  })
}

export function getInventoryById(id) {
  return request({
    url: `/inventories/${id}`,
    method: 'get'
  })
}

export function updateInventory(id, data) {
  return request({
    url: `/inventories/${id}`,
    method: 'put',
    data
  })
}

export function getInventoryLog(params) {
  return request({
    url: '/inventories/log',
    method: 'get',
    params
  })
}

export function getInventoryWarning(params) {
  return request({
    url: '/inventories/warning',
    method: 'get',
    params
  })
}

export function stockIn(data) {
  return request({
    url: '/inventories/stockIn',
    method: 'post',
    data
  })
}

export function stockOut(data) {
  return request({
    url: '/inventories/stockOut',
    method: 'post',
    data
  })
}

export function batchStockIn(data) {
  return request({
    url: '/inventories/batch/stockIn',
    method: 'post',
    data
  })
}

export function setWarningThreshold(productId, minStock, maxStock) {
  return request({
    url: `/inventories/${productId}/threshold`,
    method: 'put',
    data: { minStock, maxStock }
  })
}

export function getInventoryStatistics(params) {
  return request({
    url: '/inventories/statistics',
    method: 'get',
    params
  })
}
