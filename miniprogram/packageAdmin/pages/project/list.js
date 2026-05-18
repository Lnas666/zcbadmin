const { request, showLoading, hideLoading, formatDate } = require('../../../utils/util')

Page({
  data: {
    keyword: '',
    list: [],
    loading: false
  },

  onLoad() {
    this.loadList()
  },

  onSearchInput(e) {
    this.setData({ keyword: e.detail.value })
    this.loadList()
  },

  async loadList() {
    this.setData({ loading: true })
    showLoading()
    try {
      const res = await request({
        url: '/mini/project/list',
        method: 'GET',
        data: { keyword: this.data.keyword }
      })
      if (res.code === 0) {
        const list = (res.data || []).map(item => ({
          ...item,
          createdAt: formatDate(new Date(item.createdAt), 'YYYY-MM-DD'),
          statusText: ['待开始', '进行中', '已结束'][item.status] || '未知'
        }))
        this.setData({ list })
      }
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
      this.setData({ loading: false })
    }
  },

  goToDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({ url: `/packageAdmin/pages/project/detail?id=${id}` })
  }
})
