const { request, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    userInfo: null,
    summary: {
      totalTasks: 0,
      pendingTasks: 0,
      completedTasks: 0,
      todayVisits: 0
    },
    taskList: [],
    loading: false,
    location: null
  },

  onLoad() {
    this.getUserInfo()
    this.getSummary()
    this.getTaskList()
    this.getLocation()
  },

  onShow() {
    this.getSummary()
    this.getTaskList()
  },

  getUserInfo() {
    const userInfo = wx.getStorageSync('userInfo')
    if (userInfo) {
      this.setData({ userInfo })
    }
  },

  async getLocation() {
    try {
      const res = await wx.getLocation({
        type: 'gcj02'
      })
      this.setData({
        location: {
          latitude: res.latitude,
          longitude: res.longitude
        }
      })
    } catch (err) {
      console.error('获取位置失败', err)
    }
  },

  async getSummary() {
    try {
      const res = await request({
        url: '/visit_app/statistics/summary',
        method: 'GET'
      })
      if (res.code === 0) {
        this.setData({ summary: res.data })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async getTaskList() {
    this.setData({ loading: true })
    try {
      const res = await request({
        url: '/visit_app/task/list',
        method: 'GET',
        data: { status: '0,1,2', pageSize: 5 }
      })
      if (res.code === 0) {
        this.setData({ taskList: res.data.list || [] })
      }
    } catch (err) {
      console.error(err)
    } finally {
      this.setData({ loading: false })
    }
  },

  goToTaskList() {
    wx.navigateTo({
      url: '/pages/visitApp/taskList/taskList'
    })
  },

  goToTask(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/visitApp/taskDetail/taskDetail?id=${id}`
    })
  },

  goToCaseSearch() {
    wx.navigateTo({
      url: '/pages/visitApp/caseSearch/caseSearch'
    })
  },

  goToEmergency() {
    wx.showModal({
      title: '紧急求助',
      content: '确定要发送紧急求助吗？',
      success: (res) => {
        if (res.confirm) {
          this.sendEmergency()
        }
      }
    })
  },

  async sendEmergency() {
    showLoading('发送中...')
    try {
      const location = this.data.location || {}
      const res = await request({
        url: '/visit_app/emergency/create',
        method: 'POST',
        data: {
          latitude: location.latitude,
          longitude: location.longitude,
          helpType: 'emergency',
          description: '一键求助'
        }
      })
      if (res.code === 0) {
        showToast('求助已发送', 'success')
      }
    } catch (err) {
      showToast(err.message || '发送失败')
    } finally {
      hideLoading()
    }
  },

  goToRecord() {
    wx.navigateTo({
      url: '/pages/visitApp/recordList/recordList'
    })
  },

  goToEvidence() {
    wx.chooseMedia({
      count: 9,
      mediaType: ['image', 'video'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFiles = res.tempFiles
        this.uploadEvidence(tempFiles)
      }
    })
  },

  async uploadEvidence(files) {
    showLoading('上传中...')
    try {
      for (const file of files) {
        await wx.uploadFile({
          url: getApp().globalData.baseUrl + '/visit_app/evidence/upload',
          filePath: file.tempFilePath,
          name: 'file',
          formData: {
            evidenceType: file.fileType === 'image' ? 'photo' : 'video'
          },
          header: {
            'Authorization': `Bearer ${wx.getStorageSync('token')}`
          }
        })
      }
      showToast('上传成功', 'success')
    } catch (err) {
      showToast(err.message || '上传失败')
    } finally {
      hideLoading()
    }
  },

  startLocationReport() {
    const interval = 300000
    this.locationTimer = setInterval(() => {
      this.reportLocation()
    }, interval)
    showToast('位置上报已开启')
  },

  stopLocationReport() {
    if (this.locationTimer) {
      clearInterval(this.locationTimer)
      this.locationTimer = null
      showToast('位置上报已关闭')
    }
  },

  async reportLocation() {
    try {
      const res = await wx.getLocation({ type: 'gcj02' })
      const batteryInfo = await wx.getBatteryInfo()
      
      await request({
        url: '/visit_app/location/report',
        method: 'POST',
        data: {
          latitude: res.latitude,
          longitude: res.longitude,
          batteryLevel: batteryInfo.level ? Math.round(batteryInfo.level * 100) : null,
          isCharging: batteryInfo.isCharging ? 1 : 0,
          reportType: 'auto'
        }
      })
    } catch (err) {
      console.error('位置上报失败', err)
    }
  },

  onUnload() {
    this.stopLocationReport()
  }
})
