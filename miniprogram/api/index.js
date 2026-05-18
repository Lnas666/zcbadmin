const { request } = require('../utils/util')

const authApi = {
  login: (data) => request({ url: '/auth/login', method: 'POST', data }),
  
  wechatLogin: (data) => request({ url: '/auth/wechat-login', method: 'POST', data }),
  
  logout: () => request({ url: '/auth/logout', method: 'POST' }),
  
  getUserInfo: () => request({ url: '/user/info' }),
  
  updateUserInfo: (data) => request({ url: '/user/info', method: 'PUT', data }),
  
  bindPhone: (data) => request({ url: '/user/bind-phone', method: 'POST', data }),
  
  changePassword: (data) => request({ url: '/user/change-password', method: 'POST', data })
}

const caseApi = {
  getList: (params) => request({ url: '/case/list', data: params }),
  
  getDetail: (id) => request({ url: `/case/${id}` }),
  
  getMyCases: (params) => request({ url: '/case/my-cases', data: params }),
  
  updateStatus: (id, data) => request({ url: `/case/${id}/status`, method: 'PUT', data }),
  
  searchByPhone: (phone) => request({ url: '/case/search', data: { phone } })
}

const followApi = {
  getList: (params) => request({ url: '/follow/list', data: params }),
  
  getDetail: (id) => request({ url: `/follow/${id}` }),
  
  create: (data) => request({ url: '/follow/create', method: 'POST', data }),
  
  update: (id, data) => request({ url: `/follow/${id}`, method: 'PUT', data }),
  
  delete: (id) => request({ url: `/follow/${id}`, method: 'DELETE' })
}

const repaymentApi = {
  getList: (params) => request({ url: '/repayment/list', data: params }),
  
  create: (data) => request({ url: '/repayment/create', method: 'POST', data }),
  
  update: (id, data) => request({ url: `/repayment/${id}`, method: 'PUT', data }),
  
  delete: (id) => request({ url: `/repayment/${id}`, method: 'DELETE' })
}

const visitApi = {
  getList: (params) => request({ url: '/visit/list', data: params }),
  
  create: (data) => request({ url: '/visit/create', method: 'POST', data }),
  
  clockIn: (data) => request({ url: '/visit/clock-in', method: 'POST', data }),
  
  clockOut: (data) => request({ url: '/visit/clock-out', method: 'POST', data })
}

const projectApi = {
  getList: (params) => request({ url: '/project/list', data: params }),
  
  getAll: () => request({ url: '/project/all' }),
  
  getDetail: (id) => request({ url: `/project/${id}` }),
  
  getStatistics: (id) => request({ url: `/project/${id}/statistics` })
}

const statisticsApi = {
  getOverview: () => request({ url: '/statistics/overview' }),
  
  getMyPerformance: (params) => request({ url: '/statistics/my-performance', data: params }),
  
  getRanking: (params) => request({ url: '/statistics/ranking', data: params }),
  
  getCollectionReport: (params) => request({ url: '/statistics/collection-report', data: params })
}

const debtorApi = {
  getDebtInfo: (phone) => request({ url: '/debtor/debt-info', data: { phone } }),
  
  getRepaymentRecords: (phone) => request({ url: '/debtor/repayment-records', data: { phone } }),
  
  createPayment: (data) => request({ url: '/debtor/create-payment', method: 'POST', data }),
  
  getPaymentResult: (orderNo) => request({ url: '/debtor/payment-result', data: { orderNo } })
}

const approvalApi = {
  getList: (params) => request({ url: '/approval/list', data: params }),
  
  approve: (id, data) => request({ url: `/approval/${id}/approve`, method: 'POST', data }),
  
  reject: (id, data) => request({ url: `/approval/${id}/reject`, method: 'POST', data })
}

const staffApi = {
  getList: (params) => request({ url: '/user/handlers', data: params }),
  
  getDetail: (id) => request({ url: `/user/${id}` }),
  
  getPerformance: (id, params) => request({ url: `/user/${id}/performance`, data: params })
}

module.exports = {
  authApi,
  caseApi,
  followApi,
  repaymentApi,
  visitApi,
  projectApi,
  statisticsApi,
  debtorApi,
  approvalApi,
  staffApi
}
