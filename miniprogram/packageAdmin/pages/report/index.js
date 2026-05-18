const { request, showLoading, hideLoading, formatDate } = require('../../../utils/util')

Page({
  data: {
    selectedMonth: '',
    stats: {
      totalCases: 0,
      newCases: 0,
      closedCases: 0,
      totalAmount: '0.00',
      paidAmount: '0.00',
      rate: 0
    }
  },

  onLoad() {
    const now = new Date()
    this.setData({ selectedMonth: formatDate(now, 'YYYY-MM') })
    this.loadStats()
  },

  onMonthChange(e) {
    this.setData({ selectedMonth: e.detail.value })
    this.loadStats()
  },

  async loadStats() {
    showLoading()
    try {
      const res = await request({
        url: '/mini/report/stats',
        method: 'GET',
        data: { month: this.data.selectedMonth }
      })
      if (res.code === 0) {
        this.setData({ stats: res.data })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  }
})
