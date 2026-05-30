import request from '@/utils/request'

export function getDashboardData() {
  return request({
    url: '/statistics/dashboard',
    method: 'get'
  })
}

export function getSalesTrend(params) {
  return request({
    url: '/statistics/sales/trend',
    method: 'get',
    params
  })
}

export function getHotProducts(params) {
  return request({
    url: '/statistics/products/hot',
    method: 'get',
    params
  })
}

export function getUserGrowth(params) {
  return request({
    url: '/statistics/users/growth',
    method: 'get',
    params
  })
}

export function getOrderStatistics(params) {
  return request({
    url: '/statistics/orders',
    method: 'get',
    params
  })
}

export function getSalesReport(params) {
  return request({
    url: '/statistics/sales/report',
    method: 'get',
    params
  })
}

export function getProductRank(params) {
  return request({
    url: '/statistics/products/rank',
    method: 'get',
    params
  })
}

export function getMerchantIncome(params) {
  return request({
    url: '/statistics/merchant/income',
    method: 'get',
    params
  })
}

export function getCategorySales(params) {
  return request({
    url: '/statistics/categories/sales',
    method: 'get',
    params
  })
}

export function getRegionSales(params) {
  return request({
    url: '/statistics/regions/sales',
    method: 'get',
    params
  })
}

export function getDeliveryStatistics(params) {
  return request({
    url: '/statistics/deliveries',
    method: 'get',
    params
  })
}

export function exportReport(params) {
  return request({
    url: '/statistics/export',
    method: 'get',
    params,
    responseType: 'blob'
  })
}
