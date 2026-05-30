import request from '@/utils/request'

export function getMemberInfo() {
  return request({
    url: '/members/info',
    method: 'get'
  })
}

export function updateMemberInfo(data) {
  return request({
    url: '/members/info',
    method: 'put',
    data
  })
}

export function getPointsLog(params) {
  return request({
    url: '/members/points/log',
    method: 'get',
    params
  })
}

export function getBalanceLog(params) {
  return request({
    url: '/members/balance/log',
    method: 'get',
    params
  })
}

export function getMemberLevelList() {
  return request({
    url: '/members/levels',
    method: 'get'
  })
}

export function exchangePoints(data) {
  return request({
    url: '/members/points/exchange',
    method: 'post',
    data
  })
}

export function rechargeBalance(data) {
  return request({
    url: '/members/balance/recharge',
    method: 'post',
    data
  })
}

export function getMemberStatistics(params) {
  return request({
    url: '/members/statistics',
    method: 'get',
    params
  })
}

export function getMemberList(params) {
  return request({
    url: '/members',
    method: 'get',
    params
  })
}

export function getMemberById(id) {
  return request({
    url: `/members/${id}`,
    method: 'get'
  })
}

export function adjustPoints(id, points, reason) {
  return request({
    url: `/members/${id}/points`,
    method: 'put',
    data: { points, reason }
  })
}

export function adjustBalance(id, balance, reason) {
  return request({
    url: `/members/${id}/balance`,
    method: 'put',
    data: { balance, reason }
  })
}
