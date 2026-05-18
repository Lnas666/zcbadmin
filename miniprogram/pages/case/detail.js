const { request, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    caseId: null,
    caseInfo: {}
  },

  onLoad(options) {
    this.setData({ caseId: options.id })
    this.loadCaseDetail()
  },

  async loadCaseDetail() {
    showLoading()
    try {
      const res = await request({
        url: `/mini/case/${this.data.caseId}`,
        method: 'GET'
      })
      if (res.code === 0) {
        this.setData({ caseInfo: res.data })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      hideLoading()
    }
  },

  makeCall(e) {
    const { phone } = e.currentTarget.dataset
    if (phone) {
      wx.makePhoneCall({ phoneNumber: phone, fail: () => {} })
    }
  },

  addFollow() {
    wx.navigateTo({ url: `/pages/follow/add?caseId=${this.data.caseId}` })
  },

  addRepayment() {
    wx.navigateTo({ url: `/pages/repayment/add?caseId=${this.data.caseId}` })
  }
})
