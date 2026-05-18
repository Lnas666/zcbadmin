const { request, showToast, showLoading, hideLoading } = require('../../../utils/util')

Page({
  data: {
    keyword: '',
    caseList: [],
    loading: false,
    searched: false
  },

  onInputChange(e) {
    this.setData({ keyword: e.detail.value })
  },

  async search() {
    const { keyword } = this.data
    if (!keyword.trim()) {
      showToast('请输入搜索关键词')
      return
    }

    this.setData({ loading: true, searched: true })
    try {
      const res = await request({
        url: '/visit_app/case/search',
        method: 'GET',
        data: { keyword }
      })
      if (res.code === 0) {
        this.setData({ caseList: res.data || [] })
      }
    } catch (err) {
      showToast(err.message || '搜索失败')
    } finally {
      this.setData({ loading: false })
    }
  },

  clearSearch() {
    this.setData({
      keyword: '',
      caseList: [],
      searched: false
    })
  },

  goToCase(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/case/detail?id=${id}`
    })
  },

  createTask(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/visitApp/createTask/createTask?caseId=${id}`
    })
  },

  makeCall(e) {
    const { phone } = e.currentTarget.dataset
    if (phone) {
      wx.makePhoneCall({ phoneNumber: phone })
    }
  }
})
