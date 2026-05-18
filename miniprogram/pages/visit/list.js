const { request, showLoading, hideLoading, formatDate } = require('../../utils/util')

Page({
  data: {
    list: []
  },

  onLoad() {
    this.loadList()
  },

  onShow() {
    this.loadList()
  },

  async loadList() {
    showLoading()
    try {
      const res = await request({ url: '/visit/visit-records', method: 'GET' })
      if (res.code === 0) {
        const list = (res.data || []).map(item => ({
          ...item,
          visitTime: formatDate(new Date(item.visitTime), 'MM-DD HH:mm'),
          statusText: ['待处理', '进行中', '已完成'][item.status] || '未知'
        }))
        this.setData({ list })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  },

  goToDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({ url: `/pages/visit/customer-detail?id=${id}` })
  }
})
