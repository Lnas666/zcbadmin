Page({
  data: {
    status: 'success'
  },

  onLoad(options) {
    this.setData({ status: options.status || 'success' })
  },

  goBack() {
    wx.switchTab({ url: '/pages/index/index' })
  },

  goToRecords() {
    wx.navigateTo({ url: '/pages/debtor/repayment' })
  }
})
