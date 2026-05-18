const { request, showLoading, hideLoading, formatDate } = require('../../../utils/util')

Page({
  data: {
    projectId: null,
    project: {},
    stats: {
      totalAmount: '0.00',
      paidAmount: '0.00',
      rate: 0
    }
  },

  onLoad(options) {
    this.setData({ projectId: options.id })
    this.loadDetail()
  },

  async loadDetail() {
    showLoading()
    try {
      const res = await request({
        url: `/mini/project/${this.data.projectId}`,
        method: 'GET'
      })
      if (res.code === 0) {
        const project = {
          ...res.data,
          createdAt: formatDate(new Date(res.data.createdAt), 'YYYY-MM-DD'),
          statusText: ['待开始', '进行中', '已结束'][res.data.status] || '未知'
        }
        this.setData({
          project,
          stats: res.data.stats || this.data.stats
        })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  }
})
