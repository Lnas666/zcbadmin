import request from '@/utils/request'

export function getCaseList(params) {
  return request({
    url: '/case/list',
    method: 'get',
    params
  })
}

export function getCaseDetail(id) {
  return request({
    url: `/case/${id}`,
    method: 'get'
  })
}

export function assignCase(data) {
  return request({
    url: '/case/assign',
    method: 'post',
    data
  })
}

export function importCase(formData) {
  return request({
    url: '/case/import',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export function exportCase(params) {
  return request({
    url: '/case/export',
    method: 'get',
    params,
    responseType: 'blob'
  })
}
