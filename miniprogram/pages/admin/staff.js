const { request, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    keyword: '',
    list: []
  },

  onLoad() {
    this.loadList()
  },

  onSearchInput(e) {
    this.setData({ keyword: e.detail.value })
    this.loadList()
  },

  async loadList() {
    showLoading()
    try {
      const res = await request({
        url: '/mini/staff/list',
        method: 'GET',
        data: { keyword: this.data.keyword }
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
