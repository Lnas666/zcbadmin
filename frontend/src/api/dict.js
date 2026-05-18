import request from '@/utils/request'

export function getDictTypeList(params) {
  return request({ url: '/dict/type/list', method: 'get', params })
}

export function getDictTypeById(id) {
  return request({ url: `/dict/type/${id}`, method: 'get' })
}

export function createDictType(data) {
  return request({ url: '/dict/type/create', method: 'post', data })
}

export function updateDictType(data) {
  return request({ url: `/dict/type/update/${data.id}`, method: 'put', data })
}

export function deleteDictType(id) {
  return request({ url: `/dict/type/delete/${id}`, method: 'delete' })
}

export function getDictDataList(params) {
  return request({ url: '/dict/data/list', method: 'get', params })
}

export function getDictDataById(id) {
  return request({ url: `/dict/data/${id}`, method: 'get' })
}

export function createDictData(data) {
  return request({ url: '/dict/data/create', method: 'post', data })
}

export function updateDictData(data) {
  return request({ url: `/dict/data/update/${data.id}`, method: 'put', data })
}

export function deleteDictData(id) {
  return request({ url: `/dict/data/delete/${id}`, method: 'delete' })
}

export function getDictByType(dictType) {
  return request({ url: `/dict/data/by-type/${dictType}`, method: 'get' })
}

export function getAllDict() {
  return request({ url: '/dict/data/all', method: 'get' })
}
