const { request, showToast, showLoading, hideLoading } = require('../../../utils/util')

Page({
  data: {
    taskId: null,
    caseId: null,
    location: null,
    form: {
      contactName: '',
      contactRelation: '',
      contactPhone: '',
      visitResult: '',
      resultDetail: '',
      promiseAmount: '',
      promiseDate: '',
      repayAbility: '',
      followContent: ''
    },
    visitResults: ['见到本人', '未见到本人', '见到其他人', '拒绝配合'],
    repayAbilities: ['良好', '一般', '较差'],
    visitResultIndex: -1,
    repayAbilityIndex: -1,
    showDatePicker: false
  },

  onLoad(options) {
    this.setData({
      taskId: options.taskId,
      caseId: options.caseId
    })
    this.getLocation()
  },

  async getLocation() {
    try {
      const res = await wx.getLocation({ type: 'gcj02' })
      this.setData({
        location: {
          latitude: res.latitude,
          longitude: res.longitude
        }
      })
    } catch (err) {
      console.error('获取位置失败', err)
    }
  },

  onInputChange(e) {
    const field = e.currentTarget.dataset.field
    const value = e.detail.value
    this.setData({
      [`form.${field}`]: value
    })
  },

  onVisitResultChange(e) {
    const index = e.detail.value
    this.setData({
      visitResultIndex: index,
      'form.visitResult': this.data.visitResults[index]
    })
  },

  onRepayAbilityChange(e) {
    const index = e.detail.value
    this.setData({
      repayAbilityIndex: index,
      'form.repayAbility': this.data.repayAbilities[index]
    })
  },

  onDateChange(e) {
    this.setData({
      'form.promiseDate': e.detail.value
    })
  },

  async submit() {
    const { form } = this.data
    
    if (!form.visitResult) {
      showToast('请选择外访结果')
      return
    }
    
    if (!form.followContent) {
      showToast('请填写跟进内容')
      return
    }

    showLoading('提交中...')
    try {
      const location = this.data.location || {}
      const res = await request({
        url: '/visit_app/record/create',
        method: 'POST',
        data: {
          taskId: this.data.taskId,
          caseId: this.data.caseId,
          ...form,
          promiseAmount: parseFloat(form.promiseAmount) || 0,
          latitude: location.latitude,
          longitude: location.longitude
        }
      })
      
      if (res.code === 0) {
        showToast('保存成功', 'success')
        setTimeout(() => {
          wx.navigateBack()
        }, 1500)
      }
    } catch (err) {
      showToast(err.message || '保存失败')
    } finally {
      hideLoading()
    }
  }
})
