import { ElMessageBox, ElMessage } from 'element-plus'

/**
 * 确认对话框封装
 * @param {Object} options - 配置选项
 * @param {string} options.title - 对话框标题
 * @param {string} options.message - 对话框内容
 * @param {string} options.confirmText - 确认按钮文字
 * @param {string} options.cancelText - 取消按钮文字
 * @param {string} options.type - 对话框类型：warning/danger/info/success
 * @param {Function} options.onConfirm - 确认回调
 * @param {Function} options.onCancel - 取消回调
 * @returns {Promise}
 */
export function confirmDialog(options = {}) {
  const {
    title = '提示',
    message = '确定要执行此操作吗？',
    confirmText = '确定',
    cancelText = '取消',
    type = 'warning',
    onConfirm,
    onCancel
  } = options

  return ElMessageBox.confirm(message, title, {
    confirmButtonText: confirmText,
    cancelButtonText: cancelText,
    type: type,
    distinguishCancelAndClose: true
  }).then(() => {
    if (onConfirm) {
      onConfirm()
    }
    return true
  }).catch((action) => {
    if (action === 'cancel' && onCancel) {
      onCancel()
    }
    return false
  })
}

/**
 * 删除确认对话框
 * @param {Object} options - 配置选项
 * @param {string} options.name - 要删除的项目名称
 * @param {Function} options.onConfirm - 确认删除回调
 * @returns {Promise}
 */
export function deleteConfirm(options = {}) {
  const { name = '此项目', onConfirm } = options

  return confirmDialog({
    title: '删除确认',
    message: `确定要删除"${name}"吗？此操作不可恢复！`,
    confirmText: '删除',
    cancelText: '取消',
    type: 'danger',
    onConfirm
  })
}

/**
 * 批量操作确认对话框
 * @param {Object} options - 配置选项
 * @param {number} options.count - 操作数量
 * @param {string} options.action - 操作名称
 * @param {Function} options.onConfirm - 确认回调
 * @returns {Promise}
 */
export function batchConfirm(options = {}) {
  const { count = 0, action = '操作', onConfirm } = options

  return confirmDialog({
    title: '批量操作确认',
    message: `确定要对选中的 ${count} 条记录执行${action}吗？`,
    confirmText: '确定',
    cancelText: '取消',
    type: 'warning',
    onConfirm
  })
}

/**
 * 成功提示
 * @param {string} message - 提示消息
 */
export function success(message = '操作成功') {
  ElMessage.success(message)
}

/**
 * 错误提示
 * @param {string} message - 提示消息
 */
export function error(message = '操作失败') {
  ElMessage.error(message)
}

/**
 * 警告提示
 * @param {string} message - 提示消息
 */
export function warning(message = '请注意') {
  ElMessage.warning(message)
}

/**
 * 信息提示
 * @param {string} message - 提示消息
 */
export function info(message = '提示信息') {
  ElMessage.info(message)
}

/**
 * 异步操作包装器（自动显示加载状态和结果提示）
 * @param {Function} action - 异步操作函数
 * @param {Object} options - 配置选项
 * @param {string} options.loadingText - 加载提示文字
 * @param {string} options.successText - 成功提示文字
 * @param {string} options.errorText - 错误提示文字
 * @returns {Promise}
 */
export async function withLoading(action, options = {}) {
  const {
    loadingText = '操作中...',
    successText = '操作成功',
    errorText = '操作失败'
  } = options

  try {
    const loading = ElMessage({
      message: loadingText,
      type: 'info',
      duration: 0
    })

    const result = await action()
    loading.close()
    success(successText)
    return result
  } catch (err) {
    error(err.message || errorText)
    throw err
  }
}
