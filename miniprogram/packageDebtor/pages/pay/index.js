const { request, showToast, showLoading, hideLoading } = require('../../../utils/util')

Page({
  data: {
    debtInfo: {
      totalAmount: '0.00'
    },
    amount: '',
    payType: '',
    payTypes: [
      { label: '微信支付', value: 'wechat' },
      { label: '支付宝', value: 'alipay' },
      { label: '银行转账', value: 'bank' }
    ]
  },

  onLoad() {
    this.loadDebtInfo()
  },

  async loadDebtInfo() {
    try {
      const res = await request({ url: '/mini/debtor/info', method: 'GET' })
      if (res.code === 0) {
        this.setData({ debtInfo: res.data })
      }
    } catch (err) {
      console.error(err)
    }
  },

  onAmountInput(e) {
    this.setData({ amount: e.detail.value })
  },

  onPayTypeChange(e) {
    const index = e.detail.value
    this.setData({ payType: this.data.payTypes[index].label })
  },

  async submitPay() {
    const { amount, payType } = this.data
    
    if (!amount) {
      showToast('请输入还款金额')
      return
    }
    if (!payType) {
      showToast('请选择还款方式')
      return
    }
    
    showLoading('提交中...')
    try {
      const res = await request({
        url: '/mini/debtor/pay',
        method: 'POST',
        data: { amount, payType }
      })
      if (res.code === 0) {
        wx.redirectTo({ url: '/packageDebtor/pages/pay/result?status=success' })
      }
    } catch (err) {
      wx.redirectTo({ url: '/packageDebtor/pages/pay/result?status=fail' })
    } finally {
      hideLoading()
    }
  }
})
