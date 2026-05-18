const { request, showToast, showLoading, hideLoading, showConfirm } = require('../../utils/util')

Page({
  data: {
    form: {
      username: '',
      password: ''
    },
    showPassword: false,
    rememberMe: true,
    loading: false,
    
    showForgotPopup: false,
    forgotForm: {
      phone: '',
      code: '',
      newPassword: '',
      confirmPassword: ''
    },
    codeCountdown: 0
  },

  onLoad() {
    this.loadSavedCredentials()
  },

  loadSavedCredentials() {
    const savedUsername = wx.getStorageSync('savedUsername')
    const savedPassword = wx.getStorageSync('savedPassword')
    const rememberMe = wx.getStorageSync('rememberMe')
    
    if (rememberMe && savedUsername) {
      this.setData({
        'form.username': savedUsername,
        'form.password': savedPassword || '',
        rememberMe: true
      })
    }
    
    const token = wx.getStorageSync('visitToken')
    if (token) {
      this.checkToken(token)
    }
  },

  async checkToken(token) {
    try {
      const res = await request({
        url: '/visit/check-token',
        method: 'GET'
      })
      
      if (res.code === 0) {
        wx.reLaunch({ url: '/pages/visit/index' })
      }
    } catch (err) {
      console.log('Token expired')
    }
  },

  onInput(e) {
    const { field } = e.currentTarget.dataset
    this.setData({
      [`form.${field}`]: e.detail.value
    })
  },

  togglePassword() {
    this.setData({
      showPassword: !this.data.showPassword
    })
  },

  toggleRemember() {
    this.setData({
      rememberMe: !this.data.rememberMe
    })
  },

  async handleLogin() {
    const { username, password } = this.data.form
    
    if (!username) {
      showToast('请输入工号/手机号')
      return
    }
    
    if (!password) {
      showToast('请输入密码')
      return
    }
    
    this.setData({ loading: true })
    showLoading('登录中...')
    
    try {
      const res = await request({
        url: '/visit/login',
        method: 'POST',
        data: {
          username,
          password,
          rememberMe: this.data.rememberMe
        }
      })
      
      if (res.code === 0) {
        wx.setStorageSync('visitToken', res.data.token)
        wx.setStorageSync('visitUserInfo', res.data.userInfo)
        
        if (this.data.rememberMe) {
          wx.setStorageSync('savedUsername', username)
          wx.setStorageSync('savedPassword', password)
          wx.setStorageSync('rememberMe', true)
        } else {
          wx.removeStorageSync('savedUsername')
          wx.removeStorageSync('savedPassword')
          wx.setStorageSync('rememberMe', false)
        }
        
        showToast('登录成功', 'success')
        
        setTimeout(() => {
          wx.reLaunch({ url: '/pages/visit/index' })
        }, 1000)
      } else {
        showToast(res.message || '登录失败')
      }
    } catch (err) {
      showToast(err.message || '网络错误')
    } finally {
      hideLoading()
      this.setData({ loading: false })
    }
  },

  goToForgotPassword() {
    this.setData({ showForgotPopup: true })
  },

  hideForgotPopup() {
    this.setData({ showForgotPopup: false })
  },

  stopPropagation() {},

  onForgotInput(e) {
    const { field } = e.currentTarget.dataset
    this.setData({
      [`forgotForm.${field}`]: e.detail.value
    })
  },

  async sendCode() {
    const { phone } = this.data.forgotForm
    
    if (!phone || phone.length !== 11) {
      showToast('请输入正确的手机号')
      return
    }
    
    try {
      const res = await request({
        url: '/visit/send-sms',
        method: 'POST',
        data: { phone, type: 'reset_password' }
      })
      
      if (res.code === 0) {
        showToast('验证码已发送', 'success')
        this.startCountdown()
      } else {
        showToast(res.message || '发送失败')
      }
    } catch (err) {
      showToast(err.message || '发送失败')
    }
  },

  startCountdown() {
    this.setData({ codeCountdown: 60 })
    
    const timer = setInterval(() => {
      if (this.data.codeCountdown <= 1) {
        clearInterval(timer)
        this.setData({ codeCountdown: 0 })
      } else {
        this.setData({ codeCountdown: this.data.codeCountdown - 1 })
      }
    }, 1000)
  },

  async resetPassword() {
    const { phone, code, newPassword, confirmPassword } = this.data.forgotForm
    
    if (!phone || phone.length !== 11) {
      showToast('请输入正确的手机号')
      return
    }
    
    if (!code || code.length !== 6) {
      showToast('请输入6位验证码')
      return
    }
    
    if (!newPassword || newPassword.length < 6) {
      showToast('密码至少6位')
      return
    }
    
    if (newPassword !== confirmPassword) {
      showToast('两次密码不一致')
      return
    }
    
    showLoading('重置中...')
    
    try {
      const res = await request({
        url: '/visit/reset-password',
        method: 'POST',
        data: { phone, code, newPassword }
      })
      
      if (res.code === 0) {
        showToast('密码重置成功', 'success')
        this.setData({ showForgotPopup: false })
      } else {
        showToast(res.message || '重置失败')
      }
    } catch (err) {
      showToast(err.message || '网络错误')
    } finally {
      hideLoading()
    }
  },

  handlePhoneLogin() {
    wx.navigateTo({ url: '/pages/visit/phone-login' })
  },

  handleFaceLogin() {
    showToast('人脸识别功能开发中')
  },

  showAgreement(e) {
    const { type } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/webview/index?type=${type}`
    })
  }
})
