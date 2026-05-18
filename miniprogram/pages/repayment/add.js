const { request, showToast, showLoading, hideLoading } = require('../../utils/util')

Page({
  data: {
    caseId: null,
    amount: '',
    payType: '',
    payDate: '',
    remark: '',
    payTypes: [
      { label: '银行转账', value: 'bank' },
      { label: '微信', value: 'wechat' },
      { label: '支付宝', value: 'alipay' },
      { label: '现金', value: 'cash' }
    ]
  },

  onLoad(options) {
    this.setData({ caseId: options.caseId })
  },

  onAmountInput(e) {
    this.setData({ amount: e.detail.value })
  },

  onPayTypeChange(e) {
    const index = e.detail.value
    this.setData({ payType: this.data.payTypes[index].label })
  },

  onPayDateChange(e) {
    this.setData({ payDate: e.detail.value })
  },

  onRemarkInput(e) {
    this.setData({ remark: e.detail.value })
  },

  async submit() {
    const { caseId, amount, payType, payDate, remark } = this.data
    
    if (!amount) {
      showToast('请输入还款金额')
      return
    }
    if (!payType) {
      showToast('请选择还款方式')
      return
    }
    if (!payDate) {
      showToast('请选择还款日期')
      return
    }
    
    showLoading('提交中...')
    try {
      const res = await request({
        url: '/mini/repayment',
        method: 'POST',
        data: { caseId, amount, payType, payDate, remark }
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
