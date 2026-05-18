import request from '@/utils/request'

export function getDeptTree() {
  return request({ url: '/dept/tree', method: 'get' })
}

export function getDeptList(params) {
  return request({ url: '/dept/list', method: 'get', params })
}

export function createDept(data) {
  return request({ url: '/dept', method: 'post', data })
}

export function updateDept(data) {
  return request({ url: `/dept/${data.id}`, method: 'put', data })
}

export function deleteDept(id) {
  return request({ url: `/dept/${id}`, method: 'delete' })
}
