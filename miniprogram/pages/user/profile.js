const { authApi, caseApi } = require('../../api/index')
const { showToast, showLoading, hideLoading, showConfirm } = require('../../utils/util')

const app = getApp()

Page({
  data: {
    userInfo: {},
    roleText: '',
    myCaseCount: 0
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadMyCaseCount()
  },

  initPage() {
    const userInfo = wx.getStorageSync('userInfo') || {}
    const roleMap = {
      'collector': '催收员',
      'admin': '管理员',
      'debtor': '债务人'
    }
    
    this.setData({
      userInfo,
      roleText: roleMap[userInfo.userType] || '催收员'
    })
  },

  async loadMyCaseCount() {
    try {
      const res = await caseApi.getMyCases({ pageSize: 1 })
      this.setData({
        myCaseCount: res.data.total || 0
      })
    } catch (err) {
      console.error(err)
    }
  },

  goToProfile() {
    wx.navigateTo({ url: '/pages/user/edit-profile' })
  },

  goToPassword() {
    wx.navigateTo({ url: '/pages/user/change-password' })
  },

  bindPhone() {
    wx.navigateTo({ url: '/pages/user/bind-phone' })
  },

  goToMyCases() {
    wx.switchTab({ url: '/pages/case/list' })
  },

  goToMyFollows() {
    wx.navigateTo({ url: '/pages/follow/list' })
  },

  goToMyRepayments() {
    wx.navigateTo({ url: '/pages/repayment/list' })
  },

  async clearCache() {
    const confirm = await showConfirm('确定要清除缓存吗？')
    if (confirm) {
      try {
        const token = wx.getStorageSync('token')
        const userInfo = wx.getStorageSync('userInfo')
        
        wx.clearStorageSync()
        
        if (token) wx.setStorageSync('token', token)
        if (userInfo) wx.setStorageSync('userInfo', userInfo)
        
        showToast('清除成功')
      } catch (err) {
        showToast('清除失败')
      }
    }
  },

  showAbout() {
    wx.showModal({
      title: '关于我们',
      content: '催收管理系统小程序\n版本：1.0.0\n\n专业的催收管理工具，助力高效催收工作。',
      showCancel: false
    })
  },

  async handleLogout() {
    const confirm = await showConfirm('确定要退出登录吗？')
    if (confirm) {
      showLoading('退出中...')
      
      try {
        await authApi.logout()
      } catch (err) {
        console.error(err)
      }
      
      wx.removeStorageSync('token')
      wx.removeStorageSync('userInfo')
      
      hideLoading()
      
      wx.reLaunch({ url: '/pages/login/login' })
    }
  }
})
