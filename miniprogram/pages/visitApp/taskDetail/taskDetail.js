const { request, showToast, showLoading, hideLoading } = require('../../../utils/util')

Page({
  data: {
    taskId: null,
    task: null,
    tracks: [],
    evidences: [],
    records: [],
    activeTab: 'info',
    location: null
  },

  onLoad(options) {
    this.setData({ taskId: options.id })
    this.loadTaskDetail()
    this.getLocation()
  },

  async getLocation() {
    try {
      const res = await wx.getLocation({ type: 'gcj02' })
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

  async loadTaskDetail() {
    showLoading('加载中...')
    try {
      const res = await request({
        url: `/visit_app/task/${this.data.taskId}`,
        method: 'GET'
      })
      if (res.code === 0) {
        this.setData({
          task: res.data.task,
          tracks: res.data.tracks || [],
          evidences: res.data.evidences || [],
          records: res.data.records || []
        })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      hideLoading()
    }
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab
    this.setData({ activeTab: tab })
  },

  async acceptTask() {
    showLoading('处理中...')
    try {
      const res = await request({
        url: `/visit_app/task/${this.data.taskId}/accept`,
        method: 'POST'
      })
      if (res.code === 0) {
        showToast('任务已接收', 'success')
        this.loadTaskDetail()
      }
    } catch (err) {
      showToast(err.message || '操作失败')
    } finally {
      hideLoading()
    }
  },

  async startTask() {
    showLoading('处理中...')
    try {
      const res = await request({
        url: `/visit_app/task/${this.data.taskId}/start`,
        method: 'POST'
      })
      if (res.code === 0) {
        showToast('任务已开始', 'success')
        this.loadTaskDetail()
        this.startTrackReport()
      }
    } catch (err) {
      showToast(err.message || '操作失败')
    } finally {
      hideLoading()
    }
  },

  async completeTask() {
    wx.showModal({
      title: '完成任务',
      content: '确定要完成此任务吗？',
      success: async (res) => {
        if (res.confirm) {
          showLoading('处理中...')
          try {
            const result = await request({
              url: `/visit_app/task/${this.data.taskId}/complete`,
              method: 'POST',
              data: {}
            })
            if (result.code === 0) {
              showToast('任务已完成', 'success')
              this.stopTrackReport()
              this.loadTaskDetail()
            }
          } catch (err) {
            showToast(err.message || '操作失败')
          } finally {
            hideLoading()
          }
        }
      }
    })
  },

  startTrackReport() {
    this.trackTimer = setInterval(() => {
      this.reportTrack()
    }, 60000)
  },

  stopTrackReport() {
    if (this.trackTimer) {
      clearInterval(this.trackTimer)
      this.trackTimer = null
    }
  },

  async reportTrack() {
    try {
      const location = this.data.location
      if (!location) return

      await request({
        url: '/visit_app/track/add',
        method: 'POST',
        data: {
          taskId: this.data.taskId,
          latitude: location.latitude,
          longitude: location.longitude,
          trackType: 'location'
        }
      })
    } catch (err) {
      console.error('轨迹上报失败', err)
    }
  },

  makeCall() {
    const phone = this.data.task?.debtorPhone
    if (phone) {
      wx.makePhoneCall({ phoneNumber: phone })
    }
  },

  openMap() {
    const task = this.data.task
    if (task?.latitude && task?.longitude) {
      wx.openLocation({
        latitude: parseFloat(task.latitude),
        longitude: parseFloat(task.longitude),
        name: task.debtorName || '目的地',
        address: task.fullAddress || task.address || ''
      })
    } else {
      showToast('暂无位置信息')
    }
  },

  chooseEvidence() {
    wx.chooseMedia({
      count: 9,
      mediaType: ['image', 'video'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        this.uploadEvidence(res.tempFiles)
      }
    })
  },

  async uploadEvidence(files) {
    showLoading('上传中...')
    try {
      const location = this.data.location || {}
      for (const file of files) {
        await wx.uploadFile({
          url: getApp().globalData.baseUrl + '/visit_app/evidence/upload',
          filePath: file.tempFilePath,
          name: 'file',
          formData: {
            taskId: this.data.taskId,
            caseId: this.data.task?.caseId,
            evidenceType: file.fileType === 'image' ? 'photo' : 'video',
            latitude: location.latitude,
            longitude: location.longitude
          },
          header: {
            'Authorization': `Bearer ${wx.getStorageSync('token')}`
          }
        })
      }
      showToast('上传成功', 'success')
      this.loadTaskDetail()
    } catch (err) {
      showToast(err.message || '上传失败')
    } finally {
      hideLoading()
    }
  },

  startRecord() {
    wx.navigateTo({
      url: `/pages/visitApp/addRecord/addRecord?taskId=${this.data.taskId}&caseId=${this.data.task?.caseId}`
    })
  },

  previewEvidence(e) {
    const { url, type } = e.currentTarget.dataset
    if (type === 'photo') {
      const urls = this.data.evidences
        .filter(e => e.evidenceType === 'photo')
        .map(e => e.filePath)
      wx.previewImage({
        current: url,
        urls: urls
      })
    }
  },

  onUnload() {
    this.stopTrackReport()
  }
})
