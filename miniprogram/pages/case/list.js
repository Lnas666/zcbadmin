const { caseApi, projectApi } = require('../../api/index')
const { formatMoney, formatDate, formatPhone, getStatusText, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    keyword: '',
    caseList: [],
    loading: false,
    hasMore: true,
    page: 1,
    pageSize: 10,
    
    showFilterPopup: false,
    filter: {
      status: '',
      projectId: '',
      minAmount: '',
      maxAmount: ''
    },
    filterTags: [],
    
    statusOptions: [
      { label: '全部', value: '' },
      { label: '待分配', value: '0' },
      { label: '催收中', value: '1' },
      { label: '已结案', value: '2' },
      { label: '诉讼中', value: '4' }
    ],
    
    projectOptions: [],
    selectedProjectName: ''
  },

  onLoad(options) {
    if (options.status) {
      this.setData({ 'filter.status': options.status })
    }
    this.loadProjects()
    this.loadCases()
  },

  onShow() {
    if (this.data.caseList.length > 0) {
      this.refreshList()
    }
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

  async loadProjects() {
    try {
      const res = await projectApi.getAll()
      const projectOptions = (res.data || []).map(item => ({
        label: item.projectName,
        value: item.id
      }))
      projectOptions.unshift({ label: '全部', value: '' })
      this.setData({ projectOptions })
    } catch (err) {
      console.error('加载项目列表失败', err)
    }
  },

  async loadCases() {
    this.setData({ loading: true })
    
    try {
      const params = {
        page: this.data.page,
        pageSize: this.data.pageSize,
        keyword: this.data.keyword,
        ...this.data.filter
      }
      
      Object.keys(params).forEach(key => {
        if (params[key] === '' || params[key] === null || params[key] === undefined) {
          delete params[key]
        }
      })
      
      const res = await caseApi.getMyCases(params)
      const list = (res.data.list || []).map(item => this.formatCase(item))
      
      this.setData({
        caseList: this.data.page === 1 ? list : [...this.data.caseList, ...list],
        hasMore: list.length >= this.data.pageSize
      })
    } catch (err) {
      showToast(err.message || '加载失败')
    } finally {
      this.setData({ loading: false })
    }
  },

  formatCase(item) {
    const statusMap = {
      0: { text: '待分配', class: 'status-pending' },
      1: { text: '催收中', class: 'status-processing' },
      2: { text: '已结案', class: 'status-completed' },
      3: { text: '已核销', class: 'status-completed' },
      4: { text: '诉讼中', class: 'status-failed' }
    }
    
    const statusInfo = statusMap[item.caseStatus] || { text: '未知', class: '' }
    
    return {
      ...item,
      debtAmount: formatMoney(item.debtAmount),
      phoneDisplay: formatPhone(item.debtorPhone),
      statusText: statusInfo.text,
      statusClass: statusInfo.class,
      assignTime: formatDate(item.assignTime, 'MM-DD HH:mm')
    }
  },

  async refreshList() {
    this.setData({ page: 1, hasMore: true })
    await this.loadCases()
  },

  async loadMore() {
    this.setData({ page: this.data.page + 1 })
    await this.loadCases()
  },

  onSearchInput(e) {
    this.setData({ keyword: e.detail.value })
  },

  onSearch() {
    this.refreshList()
  },

  showFilter() {
    this.setData({ showFilterPopup: true })
  },

  hideFilter() {
    this.setData({ showFilterPopup: false })
  },

  stopPropagation() {},

  selectStatus(e) {
    const { value } = e.currentTarget.dataset
    this.setData({ 'filter.status': value })
  },

  selectProject(e) {
    const index = e.detail.value
    const project = this.data.projectOptions[index]
    this.setData({
      'filter.projectId': project.value,
      selectedProjectName: project.value ? project.label : ''
    })
  },

  onMinAmountInput(e) {
    this.setData({ 'filter.minAmount': e.detail.value })
  },

  onMaxAmountInput(e) {
    this.setData({ 'filter.maxAmount': e.detail.value })
  },

  resetFilter() {
    this.setData({
      filter: {
        status: '',
        projectId: '',
        minAmount: '',
        maxAmount: ''
      },
      selectedProjectName: '',
      filterTags: []
    })
  },

  applyFilter() {
    const tags = []
    const { filter, statusOptions, selectedProjectName } = this.data
    
    if (filter.status) {
      const status = statusOptions.find(s => s.value === filter.status)
      if (status) {
        tags.push({ label: status.label, value: 'status' })
      }
    }
    
    if (filter.projectId && selectedProjectName) {
      tags.push({ label: selectedProjectName, value: 'projectId' })
    }
    
    if (filter.minAmount || filter.maxAmount) {
      const label = filter.minAmount && filter.maxAmount 
        ? `¥${filter.minAmount}-¥${filter.maxAmount}`
        : filter.minAmount 
          ? `¥${filter.minAmount}以上`
          : `¥${filter.maxAmount}以下`
      tags.push({ label, value: 'amount' })
    }
    
    this.setData({ filterTags: tags, showFilterPopup: false })
    this.refreshList()
  },

  removeFilter(e) {
    const { value } = e.currentTarget.dataset
    const newFilter = { ...this.data.filter }
    
    if (value === 'status') {
      newFilter.status = ''
    } else if (value === 'projectId') {
      newFilter.projectId = ''
      this.setData({ selectedProjectName: '' })
    } else if (value === 'amount') {
      newFilter.minAmount = ''
      newFilter.maxAmount = ''
    }
    
    const filterTags = this.data.filterTags.filter(t => t.value !== value)
    this.setData({ filter: newFilter, filterTags })
    this.refreshList()
  },

  goToDetail(e) {
    const { id } = e.currentTarget.dataset
    wx.navigateTo({
      url: `/pages/case/detail?id=${id}`
    })
  },

  makeCall(e) {
    const { phone } = e.currentTarget.dataset
    if (phone) {
      wx.makePhoneCall({
        phoneNumber: phone.split(',')[0],
        fail: () => {}
      })
    }
  }
})
