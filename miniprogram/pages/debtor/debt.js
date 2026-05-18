const { request, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    list: []
  },

  onLoad() {
    this.loadList()
  },

  async loadList() {
    showLoading()
    try {
      const res = await request({ url: '/mini/debtor/debts', method: 'GET' })
      if (res.code === 0) {
        const list = (res.data || []).map(item => ({
          ...item,
          statusText: ['待处理', '进行中', '已结清'][item.status] || '未知'
        }))
        this.setData({ list })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  }
})
