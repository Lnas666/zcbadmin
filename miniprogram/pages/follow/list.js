const { request, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    caseId: null,
    list: []
  },

  onLoad(options) {
    this.setData({ caseId: options.caseId })
    this.loadList()
  },

  async loadList() {
    showLoading()
    try {
      const res = await request({
        url: `/mini/follow/list/${this.data.caseId}`,
        method: 'GET'
      })
      if (res.code === 0) {
        this.setData({ list: res.data || [] })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  }
})
