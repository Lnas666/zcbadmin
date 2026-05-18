import request from '@/utils/request'

export function login(data) {
  return request({
    url: '/auth/login',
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
    url: '/auth/info',
    method: 'get'
  })
}

export function getUserMenus() {
  return request({
    url: '/auth/menus',
    method: 'get'
  })
}

export function changePassword(data) {
  return request({
    url: '/auth/change-password',
    method: 'post',
    data
  })
}

export function forceChangePassword(data) {
  return request({
    url: '/auth/force-change-password',
    method: 'post',
    data
  })
}

export function refreshToken(refreshToken) {
  return request({
    url: '/auth/refresh',
    method: 'post',
    data: { refresh_token: refreshToken }
  })
}

export function sendSmsCode(phone) {
  return request({
    url: '/auth/send-sms',
    method: 'post',
    data: { phone }
  })
}

export function smsLogin(data) {
  return request({
    url: '/auth/sms-login',
    method: 'post',
    data
  })
}

export function resetPassword(data) {
  return request({
    url: '/auth/reset-password',
    method: 'post',
    data
  })
}
