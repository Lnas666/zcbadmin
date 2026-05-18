const { request, showToast, showLoading, hideLoading } = require('../../../utils/util')

Page({
  data: {
    currentTab: 0,
    tabs: [
      { key: '', name: '全部' },
      { key: '0', name: '待接收' },
      { key: '1', name: '已接收' },
      { key: '2', name: '进行中' },
      { key: '3', name: '已完成' }
    ],
    taskList: [],
    loading: false,
    page: 1,
    hasMore: true
  },

  onLoad() {
    this.loadTaskList()
  },

  onPullDownRefresh() {
    this.setData({ page: 1, hasMore: true })
    this.loadTaskList().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.loading) {
      this.loadMore()
    }
  },

  changeTab(e) {
    const index = e.currentTarget.dataset.index
    this.setData({
      currentTab: index,
      page: 1,
      hasMore: true,
      taskList: []
    })
    this.loadTaskList()
  },

  async loadTaskList() {
    this.setData({ loading: true })
    try {
      const status = this.data.tabs[this.data.currentTab].key
      const res = await request({
        url: '/visit_app/task/list',
        method: 'GET',
        data: {
          status: status,
          page: this.data.page,
          pageSize: 10
        }
      })
      if (res.code === 0) {
        const list = res.data.list || []
        this.setData({
          taskList: this.data.page === 1 ? list : [...this.data.taskList, ...list],
          hasMore: list.length >= 10
        })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      this.setData({ loading: false })
    }
  },

  async loadMore() {
    this.setData({ page: this.data.page + 1 })
    await this.loadTaskList()
  },

  goToTask(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/visitApp/taskDetail/taskDetail?id=${id}`
    })
  },

  async acceptTask(e) {
    const { id } = e.currentTarget.dataset
    showLoading('处理中...')
    try {
      const res = await request({
        url: `/visit_app/task/${id}/accept`,
        method: 'POST'
      })
      if (res.code === 0) {
        showToast('任务已接收', 'success')
        this.setData({ page: 1, taskList: [] })
        this.loadTaskList()
      }
    } catch (err) {
      showToast(err.message || '操作失败')
    } finally {
      hideLoading()
    }
  },

  async startTask(e) {
    const { id } = e.currentTarget.dataset
    showLoading('处理中...')
    try {
      const res = await request({
        url: `/visit_app/task/${id}/start`,
        method: 'POST'
      })
      if (res.code === 0) {
        showToast('任务已开始', 'success')
        this.setData({ page: 1, taskList: [] })
        this.loadTaskList()
      }
    } catch (err) {
      showToast(err.message || '操作失败')
    } finally {
      hideLoading()
    }
  },

  makeCall(e) {
    const { phone } = e.currentTarget.dataset
    if (phone) {
      wx.makePhoneCall({
        phoneNumber: phone
      })
    }
  },

  openMap(e) {
    const { lat, lng, name, address } = e.currentTarget.dataset
    if (lat && lng) {
      wx.openLocation({
        latitude: parseFloat(lat),
        longitude: parseFloat(lng),
        name: name || '目的地',
        address: address || ''
      })
    } else {
      showToast('暂无位置信息')
    }
  }
})
