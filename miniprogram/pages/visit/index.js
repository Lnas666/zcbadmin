const { request, formatDate, showToast, showLoading, hideLoading, showConfirm } = require('../../utils/util')

Page({
  data: {
    userInfo: {},
    currentDate: '',
    currentWeek: '',
    
    weather: {
      temperature: '--',
      text: '获取中...',
      feelsLike: '--',
      humidity: '--',
      wind: '--',
      emoji: '🌤️',
      tips: ''
    },
    
    location: {
      latitude: null,
      longitude: null,
      address: ''
    },
    
    clockInfo: {
      todayClocked: false,
      clockInTime: '',
      clockOutTime: '',
      onTime: true,
      earlyLeave: false
    },
    
    clockBtnText: '上班打卡',
    
    routeCount: 0,
    customerCount: 0,
    delayCount: 0,
    returnCount: 0,
    
    taskList: []
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadData()
  },

  onPullDownRefresh() {
    this.loadData().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  initPage() {
    const userInfo = wx.getStorageSync('visitUserInfo') || {}
    const now = new Date()
    const weekDays = ['日', '一', '二', '三', '四', '五', '六']
    
    this.setData({
      userInfo,
      currentDate: formatDate(now, 'MM月DD日'),
      currentWeek: `星期${weekDays[now.getDay()]}`
    })
    
    this.getLocation()
  },

  async loadData() {
    showLoading()
    
    try {
      await Promise.all([
        this.loadClockInfo(),
        this.loadStatistics(),
        this.loadTaskList()
      ])
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  },

  async getLocation() {
    try {
      const res = await wx.getLocation({
        type: 'gcj02'
      })
      
      this.setData({
        'location.latitude': res.latitude,
        'location.longitude': res.longitude
      })
      
      this.reverseGeocode(res.latitude, res.longitude)
      this.getWeather(res.latitude, res.longitude)
    } catch (err) {
      console.error('获取位置失败', err)
      this.setData({
        'location.address': '获取位置失败，请授权'
      })
    }
  },

  async reverseGeocode(latitude, longitude) {
    try {
      const res = await request({
        url: '/visit/geocode',
        method: 'GET',
        data: { latitude, longitude }
      })
      
      if (res.code === 0) {
        this.setData({
          'location.address': res.data.address
        })
      }
    } catch (err) {
      console.error('逆地理编码失败', err)
    }
  },

  async getWeather(latitude, longitude) {
    try {
      const res = await request({
        url: '/visit/weather',
        method: 'GET',
        data: { latitude, longitude }
      })
      
      if (res.code === 0) {
        const weatherData = res.data
        let tips = ''
        
        if (weatherData.temperature > 35) {
          tips = '高温天气，注意防暑降温'
        } else if (weatherData.temperature < 5) {
          tips = '气温较低，注意保暖'
        } else if (weatherData.text.includes('雨')) {
          tips = '雨天路滑，出行注意安全'
        } else if (weatherData.text.includes('雪')) {
          tips = '雪天路滑，谨慎驾驶'
        }
        
        this.setData({
          weather: {
            temperature: weatherData.temperature,
            text: weatherData.text,
            feelsLike: weatherData.feelsLike || weatherData.temperature,
            humidity: weatherData.humidity || '--',
            wind: weatherData.wind || '--',
            emoji: this.getWeatherIcon(weatherData.text),
            tips
          }
        })
      }
    } catch (err) {
      console.error('获取天气失败', err)
    }
  },

  getWeatherIcon(text) {
    const iconMap = {
      '晴': '☀️',
      '多云': '⛅',
      '阴': '☁️',
      '雨': '🌧️',
      '雪': '❄️'
    }
    
    for (const key in iconMap) {
      if (text.includes(key)) {
        return iconMap[key]
      }
    }
    
    return '🌤️'
  },

  refreshLocation() {
    this.getLocation()
  },

  async loadClockInfo() {
    try {
      const res = await request({
        url: '/visit/clock-info',
        method: 'GET'
      })
      
      if (res.code === 0) {
        const info = res.data
        let clockBtnText = '上班打卡'
        
        if (info.todayClocked) {
          if (info.clockOutTime) {
            clockBtnText = '已打卡'
          } else {
            clockBtnText = '下班打卡'
          }
        }
        
        this.setData({
          clockInfo: info,
          clockBtnText
        })
      }
    } catch (err) {
      console.error('加载打卡信息失败', err)
    }
  },

  async loadStatistics() {
    try {
      const res = await request({
        url: '/visit/statistics',
        method: 'GET'
      })
      
      if (res.code === 0) {
        this.setData({
          routeCount: res.data.routeCount || 0,
          customerCount: res.data.customerCount || 0,
          delayCount: res.data.delayCount || 0,
          returnCount: res.data.returnCount || 0
        })
      }
    } catch (err) {
      console.error('加载统计失败', err)
    }
  },

  async loadTaskList() {
    try {
      const res = await request({
        url: '/visit/today-tasks',
        method: 'GET',
        data: { pageSize: 5 }
      })
      
      if (res.code === 0) {
        const taskList = (res.data.list || []).map(item => ({
          ...item,
          statusText: this.getStatusText(item.status),
          statusClass: this.getStatusClass(item.status)
        }))
        
        this.setData({ taskList })
      }
    } catch (err) {
      console.error('加载任务列表失败', err)
    }
  },

  getStatusText(status) {
    const map = {
      0: '待处理',
      1: '进行中',
      2: '已完成'
    }
    return map[status] || '未知'
  },

  getStatusClass(status) {
    const map = {
      0: 'pending',
      1: 'processing',
      2: 'completed'
    }
    return map[status] || ''
  },

  async handleClock() {
    const { clockInfo, location } = this.data
    
    if (clockInfo.todayClocked && clockInfo.clockOutTime) {
      showToast('今日已完成打卡')
      return
    }
    
    if (!location.latitude || !location.longitude) {
      showToast('请先获取位置信息')
      this.getLocation()
      return
    }
    
    const isClockOut = clockInfo.todayClocked && !clockInfo.clockOutTime
    const confirmText = isClockOut ? '确认下班打卡？' : '确认上班打卡？'
    
    const confirm = await showConfirm(confirmText)
    if (!confirm) return
    
    showLoading('打卡中...')
    
    try {
      const res = await request({
        url: '/visit/clock',
        method: 'POST',
        data: {
          type: isClockOut ? 'clock_out' : 'clock_in',
          latitude: location.latitude,
          longitude: location.longitude,
          address: location.address
        }
      })
      
      if (res.code === 0) {
        showToast('打卡成功', 'success')
        this.loadClockInfo()
      } else {
        showToast(res.message || '打卡失败')
      }
    } catch (err) {
      showToast(err.message || '网络错误')
    } finally {
      hideLoading()
    }
  },

  goToRoute() {
    wx.navigateTo({ url: '/pages/visit/route' })
  },

  goToCustomer() {
    wx.switchTab({ url: '/pages/visit/customer' })
  },

  goToDelay() {
    wx.navigateTo({ url: '/pages/visit/delay' })
  },

  goToReturn() {
    wx.navigateTo({ url: '/pages/visit/return' })
  },

  goToCustomerDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/visit/customer-detail?id=${id}`
    })
  }
})
