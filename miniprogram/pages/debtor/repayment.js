const { request, showLoading, hideLoading, formatDate } = require('../../utils/util')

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
      const res = await request({ url: '/mini/debtor/repayments', method: 'GET' })
      if (res.code === 0) {
        const list = (res.data || []).map(item => ({
          ...item,
          payTime: formatDate(new Date(item.payTime), 'YYYY-MM-DD HH:mm'),
          statusText: ['待确认', '已确认', '已取消'][item.status] || '未知'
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
