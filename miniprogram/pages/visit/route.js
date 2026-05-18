const { request, showToast, showLoading, hideLoading, showConfirm } = require('../../utils/util')

Page({
  data: {
    routeList: [],
    selectedRoute: null,
    selectedRouteName: '',
    selectedCustomerCount: 0,
    loading: false,
    
    showCustomerPopup: false,
    customerList: []
  },

  onLoad() {
    this.loadRouteList()
  },

  onPullDownRefresh() {
    this.loadRouteList().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  async loadRouteList() {
    this.setData({ loading: true })
    
    try {
      const res = await request({
        url: '/visit/routes',
        method: 'GET'
      })
      
      if (res.code === 0) {
        const routeList = (res.data || []).map(item => ({
          ...item,
          statusText: this.getRouteStatusText(item.status),
          statusClass: this.getRouteStatusClass(item.status)
        }))
        
        this.setData({ routeList })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      this.setData({ loading: false })
    }
  },

  getRouteStatusText(status) {
    const map = {
      0: '待执行',
      1: '进行中',
      2: '已完成'
    }
    return map[status] || ''
  },

  getRouteStatusClass(status) {
    const map = {
      0: 'pending',
      1: 'processing',
      2: 'completed'
    }
    return map[status] || ''
  },

  selectRoute(e) {
    const { id } = e.currentTarget.dataset
    const route = this.data.routeList.find(r => r.id === id)
    
    if (route) {
      this.setData({
        selectedRoute: id,
        selectedRouteName: route.routeName,
        selectedCustomerCount: route.customerCount
      })
    }
  },

  async confirmRoute() {
    const { selectedRoute, selectedRouteName } = this.data
    
    if (!selectedRoute) {
      showToast('请先选择路线')
      return
    }
    
    const confirm = await showConfirm(`确认选择"${selectedRouteName}"路线？`)
    if (!confirm) return
    
    showLoading('加载中...')
    
    try {
      const res = await request({
        url: '/visit/select-route',
        method: 'POST',
        data: { routeId: selectedRoute }
      })
      
      if (res.code === 0) {
        const customerList = (res.data.customers || []).map(item => ({
          ...item,
          priorityText: this.getPriorityText(item.priority)
        }))
        
        this.setData({
          showCustomerPopup: true,
          customerList
        })
      } else {
        showToast(res.message || '选择失败')
      }
    } catch (err) {
      showToast(err.message || '网络错误')
    } finally {
      hideLoading()
    }
  },

  getPriorityText(priority) {
    const map = {
      1: '高优先',
      2: '中优先',
      3: '低优先'
    }
    return map[priority] || '普通'
  },

  hideCustomerPopup() {
    this.setData({ showCustomerPopup: false })
  },

  stopPropagation() {},

  goToCustomerDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/visit/customer-detail?id=${id}`
    })
  },

  async startVisit() {
    const confirm = await showConfirm('确认开始外访？系统将为您导航至第一个客户位置')
    if (!confirm) return
    
    const firstCustomer = this.data.customerList[0]
    
    if (firstCustomer && firstCustomer.latitude && firstCustomer.longitude) {
      wx.openLocation({
        latitude: firstCustomer.latitude,
        longitude: firstCustomer.longitude,
        name: firstCustomer.customerName,
        address: firstCustomer.address,
        scale: 18
      })
    }
    
    this.setData({ showCustomerPopup: false })
    
    wx.switchTab({ url: '/pages/visit/customer' })
  }
})
