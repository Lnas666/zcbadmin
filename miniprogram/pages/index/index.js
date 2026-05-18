const { statisticsApi, followApi, caseApi } = require('../../api/index')
const { formatDate, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    userInfo: {},
    roleText: '',
    currentDate: '',
    currentWeek: '',
    stats: {
      myCases: 0,
      todayFollow: 0,
      todayRepayment: 0,
      todayVisit: 0,
      todayAmount: '0.00'
    },
    todoList: [],
    recentFollows: []
  },

  onLoad() {
    this.initPage()
  },

  onShow() {
    this.loadData()
  },

  onPullDownRefresh() {
    this.loadData().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  initPage() {
    const userInfo = wx.getStorageSync('userInfo') || {}
    const roleMap = {
      'collector': '催收员',
      'admin': '管理员',
      'debtor': '债务人'
    }
    
    const now = new Date()
    const weekDays = ['日', '一', '二', '三', '四', '五', '六']
    
    this.setData({
      userInfo,
      roleText: roleMap[userInfo.userType] || '催收员',
      currentDate: formatDate(now, 'MM月DD日'),
      currentWeek: `星期${weekDays[now.getDay()]}`
    })
  },

  async loadData() {
    showLoading()
    
    try {
      await Promise.all([
        this.loadStats(),
        this.loadTodoList(),
        this.loadRecentFollows()
      ])
    } catch (err) {
      console.error(err)
    } finally {
      hideLoading()
    }
  },

  async loadStats() {
    try {
      const res = await statisticsApi.getOverview()
      this.setData({
        stats: {
          myCases: res.data.myCases || 0,
          todayFollow: res.data.todayFollow || 0,
          todayRepayment: res.data.todayRepayment || 0,
          todayVisit: res.data.todayVisit || 0,
          todayAmount: res.data.todayAmount || '0.00'
        }
      })
    } catch (err) {
      console.error('加载统计数据失败', err)
    }
  },

  async loadTodoList() {
    try {
      const res = await caseApi.getMyCases({ status: 1, pageSize: 5 })
      const todoList = (res.data.list || []).map(item => ({
        id: item.id,
        caseId: item.id,
        debtorName: item.debtorName,
        content: `欠款金额：¥${item.debtAmount}`,
        time: formatDate(item.nextFollowTime, 'MM-DD HH:mm')
      }))
      
      this.setData({ todoList })
    } catch (err) {
      console.error('加载待办事项失败', err)
    }
  },

  async loadRecentFollows() {
    try {
      const res = await followApi.getList({ pageSize: 5 })
      const typeMap = {
        'phone': { text: '电话', class: 'tag-phone' },
        'visit': { text: '外访', class: 'tag-visit' },
        'message': { text: '短信', class: 'tag-message' }
      }
      
      const recentFollows = (res.data.list || []).map(item => {
        const typeInfo = typeMap[item.followType] || { text: '其他', class: '' }
        return {
          id: item.id,
          caseId: item.caseId,
          debtorName: item.debtorName,
          content: item.followContent,
          handlerName: item.handlerName,
          createTime: formatDate(item.createdAt, 'MM-DD HH:mm'),
          typeText: typeInfo.text,
          typeClass: typeInfo.class
        }
      })
      
      this.setData({ recentFollows })
    } catch (err) {
      console.error('加载跟进记录失败', err)
    }
  },

  goToMyCases() {
    wx.switchTab({ url: '/pages/case/list' })
  },

  goToFollowList() {
    wx.navigateTo({ url: '/pages/follow/list' })
  },

  goToRepayment() {
    wx.navigateTo({ url: '/pages/repayment/add' })
  },

  goToVisit() {
    wx.navigateTo({ url: '/pages/visit/list' })
  },

  goToAddFollow() {
    wx.navigateTo({ url: '/pages/follow/add' })
  },

  goToAddRepayment() {
    wx.navigateTo({ url: '/pages/repayment/add' })
  },

  goToVisitClock() {
    wx.navigateTo({ url: '/pages/visit/clock' })
  },

  scanCase() {
    wx.scanCode({
      success: (res) => {
        const caseNo = res.result
        wx.navigateTo({
          url: `/pages/case/detail?caseNo=${caseNo}`
        })
      }
    })
  },

  goToTodoList() {
    wx.navigateTo({ url: '/pages/case/list?status=1' })
  },

  goToCaseDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/case/detail?id=${id}`
    })
  }
})
