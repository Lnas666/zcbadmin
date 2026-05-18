const { request, formatDate, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    currentTab: 'clock',
    currentMonth: '',
    currentYear: 0,
    currentMonthNum: 0,
    
    clockStats: {
      totalDays: 0,
      lateDays: 0,
      earlyDays: 0,
      totalHours: 0
    },
    clockRecords: [],
    
    filterDate: '',
    visitRecords: [],
    loading: false
  },

  onLoad() {
    const now = new Date()
    this.setData({
      currentYear: now.getFullYear(),
      currentMonthNum: now.getMonth() + 1,
      currentMonth: formatDate(now, 'YYYY年MM月')
    })
    
    this.loadClockRecords()
  },

  onPullDownRefresh() {
    if (this.data.currentTab === 'clock') {
      this.loadClockRecords().then(() => wx.stopPullDownRefresh())
    } else {
      this.loadVisitRecords().then(() => wx.stopPullDownRefresh())
    }
  },

  changeTab(e) {
    const { tab } = e.currentTarget.dataset
    this.setData({ currentTab: tab })
    
    if (tab === 'visit') {
      this.loadVisitRecords()
    }
  },

  prevMonth() {
    let { currentYear, currentMonthNum } = this.data
    
    if (currentMonthNum === 1) {
      currentYear -= 1
      currentMonthNum = 12
    } else {
      currentMonthNum -= 1
    }
    
    this.setData({
      currentYear,
      currentMonthNum,
      currentMonth: `${currentYear}年${String(currentMonthNum).padStart(2, '0')}月`
    })
    
    this.loadClockRecords()
  },

  nextMonth() {
    let { currentYear, currentMonthNum } = this.data
    const now = new Date()
    
    if (currentYear === now.getFullYear() && currentMonthNum === now.getMonth() + 1) {
      return
    }
    
    if (currentMonthNum === 12) {
      currentYear += 1
      currentMonthNum = 1
    } else {
      currentMonthNum += 1
    }
    
    this.setData({
      currentYear,
      currentMonthNum,
      currentMonth: `${currentYear}年${String(currentMonthNum).padStart(2, '0')}月`
    })
    
    this.loadClockRecords()
  },

  async loadClockRecords() {
    showLoading()
    
    try {
      const res = await request({
        url: '/visit/clock-records',
        method: 'GET',
        data: {
          year: this.data.currentYear,
          month: this.data.currentMonthNum
        }
      })
      
      if (res.code === 0) {
        const weekDays = ['日', '一', '二', '三', '四', '五', '六']
        const records = (res.data.records || []).map(item => {
          const date = new Date(item.clockInTime)
          return {
            ...item,
            day: date.getDate(),
            week: `周${weekDays[date.getDay()]}`,
            clockInTime: item.clockInTime ? formatDate(new Date(item.clockInTime), 'HH:mm') : '',
            clockOutTime: item.clockOutTime ? formatDate(new Date(item.clockOutTime), 'HH:mm') : '',
            workHours: item.workHours || 0
          }
        })
        
        this.setData({
          clockStats: res.data.stats || {},
          clockRecords: records
        })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      hideLoading()
    }
  },

  onDateChange(e) {
    this.setData({ filterDate: e.detail.value })
    this.loadVisitRecords()
  },

  clearFilter() {
    this.setData({ filterDate: '' })
    this.loadVisitRecords()
  },

  async loadVisitRecords() {
    this.setData({ loading: true })
    
    try {
      const res = await request({
        url: '/visit/visit-records',
        method: 'GET',
        data: { date: this.data.filterDate }
      })
      
      if (res.code === 0) {
        const records = (res.data || []).map(item => ({
          ...item,
          visitTime: formatDate(new Date(item.visitTime), 'MM-DD HH:mm'),
          contactResultText: this.getContactResultText(item.contactResult)
        }))
        
        this.setData({ visitRecords: records })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      this.setData({ loading: false })
    }
  },

  getContactResultText(result) {
    const map = {
      'success': '成功接触',
      'fail': '未接触',
      'pending': '待跟进'
    }
    return map[result] || result
  },

  goToDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({ url: `/pages/visit/customer-detail?id=${id}` })
  }
})
