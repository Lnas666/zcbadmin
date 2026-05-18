App({
  globalData: {
    userInfo: null,
    token: '',
    role: '',
    baseUrl: 'http://192.168.9.105:5000/api/mini'
  },

  onLaunch() {
    const token = wx.getStorageSync('token')
    const userInfo = wx.getStorageSync('userInfo')
    
    if (token) {
      this.globalData.token = token
      this.globalData.userInfo = userInfo
      this.globalData.role = userInfo?.userType || ''
    }
    
    this.checkUpdate()
  },

  checkUpdate() {
    const updateManager = wx.getUpdateManager()
    
    updateManager.onCheckForUpdate((res) => {
      if (res.hasUpdate) {
        console.log('检测到新版本')
      }
    })
    
    updateManager.onUpdateReady(() => {
      wx.showModal({
        title: '更新提示',
        content: '新版本已经准备好，是否重启应用？',
        success: (res) => {
          if (res.confirm) {
            updateManager.applyUpdate()
          }
        }
      })
    })
    
    updateManager.onUpdateFailed(() => {
      wx.showToast({
        title: '更新失败，请重试',
        icon: 'none'
      })
    })
  },

  login() {
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          if (res.code) {
            this.request({
              url: '/auth/wechat-login',
              method: 'POST',
              data: { code: res.code }
            }).then((data) => {
              this.globalData.token = data.token
              this.globalData.userInfo = data.userInfo
              this.globalData.role = data.userInfo.userType
              
              wx.setStorageSync('token', data.token)
              wx.setStorageSync('userInfo', data.userInfo)
              
              resolve(data)
            }).catch(reject)
          } else {
            reject(new Error('wx.login failed'))
          }
        },
        fail: reject
      })
    })
  },

  logout() {
    this.globalData.token = ''
    this.globalData.userInfo = null
    this.globalData.role = ''
    
    wx.removeStorageSync('token')
    wx.removeStorageSync('userInfo')
    
    wx.reLaunch({
      url: '/pages/login/login'
    })
  },

  request(options) {
    return new Promise((resolve, reject) => {
      const header = {
        'Content-Type': 'application/json'
      }
      
      if (this.globalData.token) {
        header['Authorization'] = `Bearer ${this.globalData.token}`
      }
      
      wx.request({
        url: this.globalData.baseUrl + options.url,
        method: options.method || 'GET',
        data: options.data || {},
        header,
        success: (res) => {
          if (res.statusCode === 200) {
            if (res.data.code === 0) {
              resolve(res.data.data)
            } else if (res.data.code === 401) {
              this.logout()
              reject(new Error('登录已过期'))
            } else {
              reject(new Error(res.data.message || '请求失败'))
            }
          } else if (res.statusCode === 401) {
            this.logout()
            reject(new Error('登录已过期'))
          } else {
            reject(new Error(`请求失败: ${res.statusCode}`))
          }
        },
        fail: (err) => {
          reject(new Error(err.errMsg || '网络错误'))
        }
      })
    })
  },

  checkAuth() {
    return !!this.globalData.token
  },

  hasRole(role) {
    return this.globalData.role === role
  }
})
