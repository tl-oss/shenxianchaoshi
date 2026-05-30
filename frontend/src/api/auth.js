import request from '@/utils/request'

export function login(data) {
  return request({
    url: '/auth/login',
    method: 'post',
    data
  })
}

export function register(data) {
  return request({
    url: '/auth/register',
    method: 'post',
    data
  })
}

export function logout() {
  return request({
    url: '/auth/logout',
    method: 'post'
  })
}

export function getUserInfo() {
  return request({
    url: '/auth/userinfo',
    method: 'get'
  })
}

export function changePassword(data) {
  return request({
    url: '/auth/password/change',
    method: 'post',
    data
  })
}

export function sendSmsCode(phone) {
  return request({
    url: '/auth/sendSmsCode',
    method: 'post',
    data: { phone }
  })
}

export function resetPassword(data) {
  return request({
    url: '/auth/resetPassword',
    method: 'post',
    data
  })
}
