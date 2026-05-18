const { request, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    currentTab: 0,
    list: []
  },

  onLoad() {
    this.loadList()
  },

  onShow() {
    this.loadList()
  },

  changeTab(e) {
    const tab = parseInt(e.currentTarget.dataset.tab)
    this.setData({ currentTab: tab })
    this.loadList()
  },

  async loadList() {
    showLoading()
    try {
      const res = await request({
        url: '/mini/approval/list',
        method: 'GET',
        data: { status: this.data.currentTab }
      })
      if (res.code === 0) {
        this.setData({ list: res.data || [] })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  },

  async approve(e) {
    const { id } = e.currentTarget.dataset
    showLoading('处理中...')
    try {
      const res = await request({
        url: '/mini/approval/approve',
        method: 'POST',
        data: { id, status: 1 }
      })
      if (res.code === 0) {
        showToast('审批通过', 'success')
        this.loadList()
      }
    } catch (err) {
      showToast(err.message || '操作失败')
    } finally {
      hideLoading()
    }
  },

  async reject(e) {
    const { id } = e.currentTarget.dataset
    showLoading('处理中...')
    try {
      const res = await request({
        url: '/mini/approval/approve',
        method: 'POST',
        data: { id, status: 2 }
      })
      if (res.code === 0) {
        showToast('已拒绝', 'success')
        this.loadList()
      }
    } catch (err) {
      showToast(err.message || '操作失败')
    } finally {
      hideLoading()
    }
  }
})
