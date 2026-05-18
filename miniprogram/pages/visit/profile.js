const { request, showToast, showLoading, hideLoading, showConfirm } = require('../../utils/util')

Page({
  data: {
    userInfo: {},
    monthStats: {
      visitCount: 0,
      customerCount: 0,
      successRate: 0,
      clockDays: 0
    }
  },

  onLoad() {
    this.loadUserInfo()
  },

  onShow() {
    this.loadMonthStats()
  },

  loadUserInfo() {
    const userInfo = wx.getStorageSync('visitUserInfo') || {}
    this.setData({ userInfo })
  },

  async loadMonthStats() {
    try {
      const res = await request({
        url: '/visit/month-stats',
        method: 'GET'
      })
      
      if (res.code === 0) {
        this.setData({ monthStats: res.data })
      }
    } catch (err) {
      console.error(err)
    }
  },

  editProfile() {
    showToast('功能开发中')
  },

  goToHistory() {
    wx.navigateTo({ url: '/pages/visit/history' })
  },

  goToClockHistory() {
    wx.navigateTo({ url: '/pages/visit/history?tab=clock' })
  },

  goToDelay() {
    wx.navigateTo({ url: '/pages/visit/delay-list' })
  },

  goToReturn() {
    wx.navigateTo({ url: '/pages/visit/return-list' })
  },

  goToSettings() {
    showToast('功能开发中')
  },

  goToHelp() {
    wx.navigateTo({ url: '/pages/webview/index?type=help' })
  },

  goToAbout() {
    wx.navigateTo({ url: '/pages/webview/index?type=about' })
  },

  async handleLogout() {
    const confirm = await showConfirm('确定要退出登录吗？')
    if (!confirm) return
    
    wx.removeStorageSync('visitToken')
    wx.removeStorageSync('visitUserInfo')
    
    wx.reLaunch({ url: '/pages/visit/login' })
  }
})
