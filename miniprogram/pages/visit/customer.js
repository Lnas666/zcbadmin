const { request, formatMoney, showToast, showLoading, hideLoading, showConfirm } = require('../../utils/util')

Page({
  data: {
    keyword: '',
    currentTab: 'all',
    counts: {
      all: 0,
      pending: 0,
      processing: 0,
      completed: 0
    },
    customerList: [],
    loading: false,
    hasMore: true,
    page: 1,
    pageSize: 10,
    
    showFilter: false,
    filter: {
      priority: '',
      minAmount: '',
      maxAmount: ''
    },
    
    showDelay: false,
    selectedCustomer: null,
    delayDays: [
      { label: '1天', value: 1 },
      { label: '2天', value: 2 },
      { label: '3天', value: 3 },
      { label: '5天', value: 5 },
      { label: '7天', value: 7 },
      { label: '自定义', value: 0 }
    ],
    selectedDelayDays: '',
    delayReason: '',
    
    showReturn: false,
    returnReasons: [
      '客户已还款',
      '客户失联',
      '地址错误',
      '客户拒绝沟通',
      '案件已转移',
      '其他'
    ],
    returnReason: '',
    returnDetail: ''
  },

  onLoad() {
    this.loadCounts()
    this.loadCustomers()
  },

  onShow() {
    this.loadCounts()
  },

  onPullDownRefresh() {
    this.refreshList().then(() => {
      wx.stopPullDownRefresh()
    })
  },

  onReachBottom() {
    if (this.data.hasMore && !this.data.loading) {
      this.loadMore()
    }
  },

  async loadCounts() {
    try {
      const res = await request({
        url: '/visit/customer-counts',
        method: 'GET'
      })
      
      if (res.code === 0) {
        this.setData({ counts: res.data })
      }
    } catch (err) {
      console.error(err)
    }
  },

  async loadCustomers() {
    this.setData({ loading: true })
    
    try {
      const params = {
        page: this.data.page,
        pageSize: this.data.pageSize,
        keyword: this.data.keyword,
        status: this.data.currentTab === 'all' ? '' : this.data.currentTab,
        ...this.data.filter
      }
      
      Object.keys(params).forEach(key => {
        if (params[key] === '' || params[key] === null || params[key] === undefined) {
          delete params[key]
        }
      })
      
      const res = await request({
        url: '/visit/customers',
        method: 'GET',
        data: params
      })
      
      if (res.code === 0) {
        const list = (res.data.list || []).map(item => ({
          ...item,
          amount: formatMoney(item.amount),
          priorityText: this.getPriorityText(item.priority),
          statusText: this.getStatusText(item.status),
          statusClass: this.getStatusClass(item.status)
        }))
        
        this.setData({
          customerList: this.data.page === 1 ? list : [...this.data.customerList, ...list],
          hasMore: list.length >= this.data.pageSize
        })
      }
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      this.setData({ loading: false })
    }
  },

  getPriorityText(priority) {
    const map = { 1: '高优先', 2: '中优先', 3: '低优先' }
    return map[priority] || '普通'
  },

  getStatusText(status) {
    const map = { 0: '待处理', 1: '进行中', 2: '已完成' }
    return map[status] || '未知'
  },

  getStatusClass(status) {
    const map = { 0: 'status-pending', 1: 'status-processing', 2: 'status-completed' }
    return map[status] || ''
  },

  async refreshList() {
    this.setData({ page: 1, hasMore: true })
    await this.loadCustomers()
  },

  async loadMore() {
    this.setData({ page: this.data.page + 1 })
    await this.loadCustomers()
  },

  onSearchInput(e) {
    this.setData({ keyword: e.detail.value })
  },

  onSearch() {
    this.refreshList()
  },

  changeTab(e) {
    const { tab } = e.currentTarget.dataset
    this.setData({ currentTab: tab, page: 1 })
    this.loadCustomers()
  },

  showFilterPopup() {
    this.setData({ showFilter: true })
  },

  hideFilter() {
    this.setData({ showFilter: false })
  },

  stopPropagation() {},

  selectPriority(e) {
    const { value } = e.currentTarget.dataset
    this.setData({ 'filter.priority': value ? parseInt(value) : '' })
  },

  onMinAmountInput(e) {
    this.setData({ 'filter.minAmount': e.detail.value })
  },

  onMaxAmountInput(e) {
    this.setData({ 'filter.maxAmount': e.detail.value })
  },

  resetFilter() {
    this.setData({
      filter: { priority: '', minAmount: '', maxAmount: '' }
    })
  },

  applyFilter() {
    this.setData({ showFilter: false, page: 1 })
    this.loadCustomers()
  },

  goToDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({ url: `/pages/visit/customer-detail?id=${id}` })
  },

  makeCall(e) {
    const { phone } = e.currentTarget.dataset
    if (phone) {
      wx.makePhoneCall({ phoneNumber: phone, fail: () => {} })
    }
  },

  navigate(e) {
    const { item } = e.currentTarget.dataset
    if (item.latitude && item.longitude) {
      wx.openLocation({
        latitude: item.latitude,
        longitude: item.longitude,
        name: item.customerName,
        address: item.address,
        scale: 18
      })
    } else {
      showToast('暂无位置信息')
    }
  },

  showDelayPopup(e) {
    const { item } = e.currentTarget.dataset
    this.setData({
      showDelay: true,
      selectedCustomer: item,
      selectedDelayDays: '',
      delayReason: ''
    })
  },

  hideDelayPopup() {
    this.setData({ showDelay: false })
  },

  selectDelayDays(e) {
    const index = e.detail.value
    const days = this.data.delayDays[index]
    this.setData({ selectedDelayDays: days.label })
  },

  onDelayReasonInput(e) {
    this.setData({ delayReason: e.detail.value })
  },

  async submitDelay() {
    const { selectedCustomer, selectedDelayDays, delayReason } = this.data
    
    if (!selectedDelayDays) {
      showToast('请选择延迟天数')
      return
    }
    
    if (!delayReason) {
      showToast('请输入延迟原因')
      return
    }
    
    showLoading('提交中...')
    
    try {
      const res = await request({
        url: '/visit/delay',
        method: 'POST',
        data: {
          customerId: selectedCustomer.id,
          delayDays: selectedDelayDays,
          reason: delayReason
        }
      })
      
      if (res.code === 0) {
        showToast('提交成功', 'success')
        this.setData({ showDelay: false })
        this.refreshList()
      } else {
        showToast(res.message || '提交失败')
      }
    } catch (err) {
      showToast(err.message || '网络错误')
    } finally {
      hideLoading()
    }
  },

  showReturnPopup(e) {
    const { item } = e.currentTarget.dataset
    this.setData({
      showReturn: true,
      selectedCustomer: item,
      returnReason: '',
      returnDetail: ''
    })
  },

  hideReturnPopup() {
    this.setData({ showReturn: false })
  },

  selectReturnReason(e) {
    const { reason } = e.currentTarget.dataset
    this.setData({ returnReason: reason })
  },

  onReturnDetailInput(e) {
    this.setData({ returnDetail: e.detail.value })
  },

  async submitReturn() {
    const { selectedCustomer, returnReason, returnDetail } = this.data
    
    if (!returnReason) {
      showToast('请选择退单原因')
      return
    }
    
    if (returnReason === '其他' && !returnDetail) {
      showToast('请输入详细说明')
      return
    }
    
    const confirm = await showConfirm('确认退单？退单后案件将重新分配')
    if (!confirm) return
    
    showLoading('提交中...')
    
    try {
      const res = await request({
        url: '/visit/return',
        method: 'POST',
        data: {
          customerId: selectedCustomer.id,
          reason: returnReason,
          detail: returnDetail
        }
      })
      
      if (res.code === 0) {
        showToast('退单成功', 'success')
        this.setData({ showReturn: false })
        this.refreshList()
        this.loadCounts()
      } else {
        showToast(res.message || '退单失败')
      }
    } catch (err) {
      showToast(err.message || '网络错误')
    } finally {
      hideLoading()
    }
  }
})
