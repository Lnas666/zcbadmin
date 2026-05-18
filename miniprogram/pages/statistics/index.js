const { statisticsApi } = require('../../api/index')
const { formatMoney, formatDate, showLoading, hideLoading, showToast } = require('../../utils/util')

Page({
  data: {
    dateRange: '本月',
    monthAmount: '0.00',
    compareText: '持平',
    compareClass: '',
    stats: {
      caseCount: 0,
      followCount: 0,
      repaymentCount: 0,
      visitCount: 0
    },
    chartType: 'week',
    rankingList: [],
    ec: {}
  },

  onLoad() {
    this.loadData()
  },

  onShow() {
    this.loadData()
  },

  onPullDownRefresh() {
    this.loadData().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  async loadData() {
    showLoading()
    
    try {
      await Promise.all([
        this.loadOverview(),
        this.loadStats(),
        this.loadRanking()
      ])
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  },

  async loadOverview() {
    try {
      const now = new Date()
      const startDate = formatDate(new Date(now.getFullYear(), now.getMonth(), 1), 'YYYY-MM-DD')
      const endDate = formatDate(now, 'YYYY-MM-DD')
      
      const res = await statisticsApi.getMyPerformance({ startDate, endDate })
      
      let totalAmount = 0
      if (res.data && res.data.length > 0) {
        totalAmount = res.data.reduce((sum, item) => sum + (item.amount || 0), 0)
      }
      
      this.setData({
        monthAmount: formatMoney(totalAmount)
      })
    } catch (err) {
      console.error('加载概览失败', err)
    }
  },

  async loadStats() {
    try {
      const res = await statisticsApi.getOverview()
      
      this.setData({
        stats: {
          caseCount: res.data.myCases || 0,
          followCount: res.data.todayFollow || 0,
          repaymentCount: res.data.todayRepayment || 0,
          visitCount: res.data.todayVisit || 0
        }
      })
    } catch (err) {
      console.error('加载统计失败', err)
    }
  },

  async loadRanking() {
    try {
      const res = await statisticsApi.getRanking({ type: 'amount' })
      
      const rankingList = (res.data || []).slice(0, 5).map(item => ({
        ...item,
        amount: formatMoney(item.value)
      }))
      
      this.setData({ rankingList })
    } catch (err) {
      console.error('加载排行失败', err)
    }
  },

  showDatePicker() {
    wx.showActionSheet({
      itemList: ['本月', '上月', '本季度', '自定义'],
      success: (res) => {
        const items = ['本月', '上月', '本季度', '自定义']
        this.setData({ dateRange: items[res.tapIndex] })
        this.loadData()
      }
    })
  },

  changeChartType(e) {
    const { type } = e.currentTarget.dataset
    this.setData({ chartType: type })
  },

  goToRanking() {
    wx.navigateTo({ url: '/pages/statistics/ranking' })
  }
})
