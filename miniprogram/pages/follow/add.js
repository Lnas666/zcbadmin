const { request, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    caseId: null,
    followType: '',
    followResult: '',
    content: '',
    nextTime: '',
    followTypes: [
      { label: '电话', value: 'phone' },
      { label: '外访', value: 'visit' },
      { label: '短信', value: 'sms' },
      { label: '其他', value: 'other' }
    ],
    followResults: [
      { label: '已联系本人', value: 'contacted' },
      { label: '已联系亲友', value: 'contacted_relative' },
      { label: '无人接听', value: 'no_answer' },
      { label: '号码错误', value: 'wrong_number' },
      { label: '承诺还款', value: 'promise_pay' },
      { label: '拒绝还款', value: 'refuse_pay' }
    ]
  },

  onLoad(options) {
    this.setData({ caseId: options.caseId })
  },

  onTypeChange(e) {
    const index = e.detail.value
    this.setData({ followType: this.data.followTypes[index].label })
  },

  onResultChange(e) {
    const index = e.detail.value
    this.setData({ followResult: this.data.followResults[index].label })
  },

  onContentInput(e) {
    this.setData({ content: e.detail.value })
  },

  onNextTimeChange(e) {
    this.setData({ nextTime: e.detail.value })
  },

  async submit() {
    const { caseId, followType, followResult, content, nextTime } = this.data
    
    if (!followType) {
      showToast('请选择跟进方式')
      return
    }
    if (!followResult) {
      showToast('请选择跟进结果')
      return
    }
    if (!content) {
      showToast('请输入跟进内容')
      return
    }
    
    showLoading('提交中...')
    try {
      const res = await request({
        url: '/mini/follow',
        method: 'POST',
        data: { caseId, followType, followResult, content, nextTime }
      })
      if (res.code === 0) {
        showToast('提交成功', 'success')
        setTimeout(() => wx.navigateBack(), 1500)
      }
    } catch (err) {
      showToast(err.message || '提交失败')
    } finally {
      hideLoading()
    }
  }
})
