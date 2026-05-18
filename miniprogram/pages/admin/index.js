Page({
  data: {},

  goToApproval() {
    wx.navigateTo({ url: '/pages/admin/approval' })
  },

  goToStaff() {
    wx.navigateTo({ url: '/pages/admin/staff' })
  }
})
