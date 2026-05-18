const { request, showToast, showLoading, hideLoading, formatDate } = require('../../utils/util')

Page({
  data: {
    currentTime: '',
    currentDate: '',
    hasClocked: false,
    location: {
      latitude: null,
      longitude: null,
      address: ''
    }
  },

  onLoad() {
    this.updateTime()
    this.getLocation()
    this.checkClockStatus()
    setInterval(() => this.updateTime(), 1000)
  },

  updateTime() {
    const now = new Date()
    this.setData({
      currentTime: formatDate(now, 'HH:mm:ss'),
      currentDate: formatDate(now, 'YYYY年MM月DD日')
    })
  },

  async getLocation() {
    try {
      const res = await wx.getLocation({ type: 'gcj02' })
      this.setData({
        'location.latitude': res.latitude,
        'location.longitude': res.longitude
      })
      this.reverseGeocode(res.latitude, res.longitude)
    } catch (err) {
      this.setData({ 'location.address': '获取位置失败' })
    }
  },

  async reverseGeocode(lat, lng) {
    try {
      const res = await request({
        url: '/visit/geocode',
        method: 'GET',
        data: { latitude: lat, longitude: lng }
      })
      if (res.code === 0) {
        this.setData({ 'location.address': res.data.address })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async checkClockStatus() {
    try {
      const res = await request({ url: '/visit/clock-info', method: 'GET' })
      if (res.code === 0) {
        this.setData({ hasClocked: res.data.todayClocked })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async handleClock() {
    if (this.data.hasClocked) return
    
    const { location } = this.data
    if (!location.latitude) {
      showToast('请先获取位置')
      return
    }
    
    showLoading('打卡中...')
    try {
      const res = await request({
        url: '/visit/clock',
        method: 'POST',
        data: {
          type: 'clock_in',
          latitude: location.latitude,
          longitude: location.longitude,
          address: location.address
        }
      })
      if (res.code === 0) {
        showToast('打卡成功', 'success')
        this.setData({ hasClocked: true })
      }
    } catch (err) {
      showToast(err.message || '打卡失败')
    } finally {
      hideLoading()
    }
  }
})
