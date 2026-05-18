const { request, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    userInfo: {},
    totalDebt: '0.00'
  },

  onLoad() {
    this.loadData()
  },

  onShow() {
    this.loadData()
  },

  async loadData() {
    showLoading()
    try {
      const res = await request({ url: '/mini/debtor/info', method: 'GET' })
      if (res.code === 0) {
        this.setData({
          userInfo: res.data.userInfo || {},
          totalDebt: res.data.totalDebt || '0.00'
        })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  },

  goToPay() {
    wx.navigateTo({ url: '/packageDebtor/pages/pay/index' })
  },

  goToDebt() {
    wx.navigateTo({ url: '/pages/debtor/debt' })
  },

  goToRepayment() {
    wx.navigateTo({ url: '/pages/debtor/repayment' })
  }
})
