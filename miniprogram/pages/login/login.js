const { authApi } = require('../../api/index')
const { showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    username: '',
    password: '',
    loading: false
  },

  onLoad() {
    const token = wx.getStorageSync('token')
    if (token) {
      this.redirectToHome()
    }
  },

  onUsernameInput(e) {
    this.setData({ username: e.detail.value })
  },

  onPasswordInput(e) {
    this.setData({ password: e.detail.value })
  },

  async handleLogin() {
    const { username, password } = this.data
    
    if (!username) {
      showToast('请输入用户名')
      return
    }
    
    if (!password) {
      showToast('请输入密码')
      return
    }
    
    this.setData({ loading: true })
    showLoading('登录中...')
    
    try {
      const res = await authApi.login({
        username,
        password
      })
      
      wx.setStorageSync('token', res.data.token)
      wx.setStorageSync('userInfo', res.data.userInfo)
      
      showToast('登录成功', 'success')
      
      setTimeout(() => {
        this.redirectToHome()
      }, 1000)
    } catch (err) {
      showToast(err.message || '登录失败')
    } finally {
      hideLoading()
      this.setData({ loading: false })
    }
  },

  async handleWechatLogin(e) {
    if (e.detail.errMsg !== 'getPhoneNumber:ok') {
      showToast('授权失败')
      return
    }
    
    showLoading('登录中...')
    
    try {
      const loginRes = await wx.login()
      
      const res = await authApi.wechatLogin({
        code: loginRes.code,
        encryptedData: e.detail.encryptedData,
        iv: e.detail.iv
      })
      
      wx.setStorageSync('token', res.data.token)
      wx.setStorageSync('userInfo', res.data.userInfo)
      
      showToast('登录成功', 'success')
      
      setTimeout(() => {
        this.redirectToHome()
      }, 1000)
    } catch (err) {
      showToast(err.message || '登录失败')
    } finally {
      hideLoading()
    }
  },

  redirectToHome() {
    const userInfo = wx.getStorageSync('userInfo')
    const userType = userInfo?.userType || 'collector'
    
    if (userType === 'debtor') {
      wx.reLaunch({ url: '/pages/debtor/index' })
    } else if (userType === 'admin') {
      wx.reLaunch({ url: '/pages/admin/index' })
    } else {
      wx.reLaunch({ url: '/pages/index/index' })
    }
  },

  showAgreement(e) {
    const { type } = e.currentTarget.dataset
    wx.showModal({
      title: type === 'user' ? '用户协议' : '隐私政策',
      content: '协议内容...',
      showCancel: false
    })
  }
})
