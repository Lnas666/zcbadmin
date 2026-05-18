<template>
  <div class="workflow-container">
    <div class="workflow-header">
      <div class="header-left">
        <h2>工作中心</h2>
        <span class="total-badge">共 {{ totalCount }} 项待处理</span>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="handleAddTodo">
          <el-icon><Plus /></el-icon>新增待办
        </el-button>
        <el-button @click="handleAddOrder">
          <el-icon><Document /></el-icon>提交工单
        </el-button>
      </div>
    </div>
    
    <div class="quick-stats">
      <div class="stat-card" :class="{ active: activeType === 'all' }" @click="activeType = 'all'">
        <div class="stat-icon all"><el-icon><List /></el-icon></div>
        <div class="stat-info">
          <span class="stat-num">{{ totalCount }}</span>
          <span class="stat-label">全部待办</span>
        </div>
      </div>
      <div class="stat-card" :class="{ active: activeType === 'todo' }" @click="activeType = 'todo'">
        <div class="stat-icon todo"><el-icon><EditPen /></el-icon></div>
        <div class="stat-info">
          <span class="stat-num">{{ todoCount }}</span>
          <span class="stat-label">待办事项</span>
        </div>
      </div>
      <div class="stat-card" :class="{ active: activeType === 'order' }" @click="activeType = 'order'">
        <div class="stat-icon order"><el-icon><Document /></el-icon></div>
        <div class="stat-info">
          <span class="stat-num">{{ orderCount }}</span>
          <span class="stat-label">待处理工单</span>
        </div>
      </div>
      <div class="stat-card" :class="{ active: activeType === 'notify' }" @click="activeType = 'notify'">
        <div class="stat-icon notify"><el-icon><Bell /></el-icon></div>
        <div class="stat-info">
          <span class="stat-num">{{ notifyCount }}</span>
          <span class="stat-label">未读通知</span>
        </div>
      </div>
    </div>
    
    <div class="workflow-content">
      <div class="content-card">
        <div class="card-toolbar">
          <div class="filter-group">
            <el-select v-model="priorityFilter" placeholder="优先级" clearable size="small" style="width: 100px">
              <el-option label="高" :value="3" />
              <el-option label="中" :value="2" />
              <el-option label="低" :value="1" />
            </el-select>
            <el-select v-model="statusFilter" placeholder="状态" clearable size="small" style="width: 100px" v-if="activeType === 'order'">
              <el-option label="待审批" :value="0" />
              <el-option label="待处理" :value="1" />
            </el-select>
          </div>
          <el-button size="small" @click="refreshData"><el-icon><Refresh /></el-icon>刷新</el-button>
        </div>
        
        <div class="task-list" v-loading="loading">
          <template v-if="filteredTasks.length > 0">
            <div 
              v-for="item in filteredTasks" 
              :key="item.id + item.type" 
              class="task-item"
              :class="'priority-' + (item.priority || 1)"
            >
              <div class="task-type-icon">
                <el-icon v-if="item.type === 'todo'" :size="20"><EditPen /></el-icon>
                <el-icon v-else-if="item.type === 'order'" :size="20"><Document /></el-icon>
                <el-icon v-else :size="20"><Bell /></el-icon>
              </div>
              <div class="task-content">
                <div class="task-title">
                  <el-tag v-if="item.priority === 3" type="danger" size="small">高</el-tag>
                  <el-tag v-else-if="item.priority === 2" type="warning" size="small">中</el-tag>
                  <el-tag v-else type="info" size="small">低</el-tag>
                  <span class="title-text">{{ item.title }}</span>
                </div>
                <div class="task-meta">
                  <span v-if="item.relatedNo" class="meta-item">
                    <el-icon><Folder /></el-icon>{{ item.relatedNo }}
                  </span>
                  <span v-if="item.time" class="meta-item">
                    <el-icon><Clock /></el-icon>{{ item.time }}
                  </span>
                  <span v-if="item.applicantName" class="meta-item">
                    <el-icon><User /></el-icon>{{ item.applicantName }}
                  </span>
                </div>
              </div>
              <div class="task-status">
                <el-tag v-if="item.type === 'order'" :type="getOrderStatusType(item.status)" size="small">
                  {{ getOrderStatusLabel(item.status) }}
                </el-tag>
                <el-tag v-else-if="item.type === 'notify'" :type="item.isRead ? 'info' : 'primary'" size="small">
                  {{ item.isRead ? '已读' : '未读' }}
                </el-tag>
              </div>
              <div class="task-actions">
                <template v-if="item.type === 'todo'">
                  <el-button type="success" size="small" plain @click="handleFinishTodo(item)">完成</el-button>
                </template>
                <template v-else-if="item.type === 'order'">
                  <el-button type="primary" size="small" plain @click="handleViewOrder(item)">查看</el-button>
                  <el-button v-if="item.status === 0" type="success" size="small" plain @click="handleApproveOrder(item)">审批</el-button>
                  <el-button v-if="item.status === 1 && item.handlerId === currentUserId" type="warning" size="small" plain @click="handleCompleteOrder(item)">完成</el-button>
                </template>
                <template v-else>
                  <el-button type="primary" size="small" plain @click="handleReadNotify(item)">标记已读</el-button>
                </template>
              </div>
            </div>
          </template>
          <el-empty v-else description="暂无待处理事项" />
        </div>
      </div>
    </div>
    
    <el-dialog v-model="todoDialogVisible" title="新增待办" width="500px" :close-on-click-modal="false">
      <el-form :model="todoForm" :rules="todoRules" ref="todoFormRef" label-width="80px">
        <el-form-item label="标题" prop="todoTitle">
          <el-input v-model="todoForm.todoTitle" placeholder="请输入待办标题" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="todoForm.todoType" style="width: 100%">
            <el-option label="跟进提醒" value="follow" />
            <el-option label="还款提醒" value="payment" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="todoForm.priority" style="width: 100%">
            <el-option label="高" :value="3" />
            <el-option label="中" :value="2" />
            <el-option label="低" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="计划时间">
          <el-date-picker v-model="todoForm.planTime" type="datetime" placeholder="选择计划时间" style="width: 100%" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="todoForm.todoContent" type="textarea" :rows="3" placeholder="请输入待办内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="todoDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTodo" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="orderDialogVisible" title="提交工单" width="600px" :close-on-click-modal="false">
      <el-form :model="orderForm" :rules="orderRules" ref="orderFormRef" label-width="90px">
        <el-form-item label="工单类型" prop="orderType">
          <el-select v-model="orderForm.orderType" placeholder="请选择" style="width: 100%">
            <el-option label="案件分配" value="case_assign" />
            <el-option label="外访派单" value="visit" />
            <el-option label="起诉申请" value="lawsuit" />
            <el-option label="减免申请" value="reduction" />
            <el-option label="费用报销" value="expense" />
            <el-option label="特殊处理" value="special" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="工单标题" prop="orderTitle">
          <el-input v-model="orderForm.orderTitle" placeholder="请输入工单标题" />
        </el-form-item>
        <el-form-item label="关联案件">
          <el-input v-model="orderForm.caseNo" placeholder="案件编号（可选）" />
        </el-form-item>
        <el-form-item label="工单内容" prop="orderContent">
          <el-input v-model="orderForm.orderContent" type="textarea" :rows="3" placeholder="请输入工单内容" />
        </el-form-item>
        <el-form-item label="处理人">
          <el-select v-model="orderForm.handlerId" placeholder="请选择" filterable style="width: 100%">
            <el-option v-for="user in handlerList" :key="user.id" :label="user.realName" :value="user.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="orderForm.priority" style="width: 100%">
            <el-option label="高" :value="3" />
            <el-option label="中" :value="2" />
            <el-option label="低" :value="1" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="orderDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitOrder" :loading="submitLoading">提交</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="approveDialogVisible" title="审批工单" width="500px">
      <el-form :model="approveForm" ref="approveFormRef" label-width="80px">
        <el-form-item label="审批结果">
          <el-radio-group v-model="approveForm.approveStatus">
            <el-radio :value="1">通过</el-radio>
            <el-radio :value="2">驳回</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审批意见">
          <el-input v-model="approveForm.approveRemark" type="textarea" :rows="3" placeholder="请输入审批意见" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitApprove" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="completeDialogVisible" title="完成工单" width="500px">
      <el-form :model="completeForm" ref="completeFormRef" label-width="80px">
        <el-form-item label="处理结果">
          <el-input v-model="completeForm.result" type="textarea" :rows="3" placeholder="请输入处理结果" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitComplete" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="orderDetailVisible" title="工单详情" width="650px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="工单编号">{{ currentOrder.orderNo }}</el-descriptions-item>
        <el-descriptions-item label="工单类型">
          <el-tag>{{ getOrderTypeLabel(currentOrder.orderType) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="工单标题" :span="2">{{ currentOrder.orderTitle }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{ currentOrder.applicantName }}</el-descriptions-item>
        <el-descriptions-item label="处理人">{{ currentOrder.handlerName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getOrderStatusType(currentOrder.status)">{{ getOrderStatusLabel(currentOrder.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="优先级">
          <el-tag :type="getPriorityType(currentOrder.priority)">{{ getPriorityLabel(currentOrder.priority) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ currentOrder.applyTime }}</el-descriptions-item>
        <el-descriptions-item label="关联案件">{{ currentOrder.caseNo || '-' }}</el-descriptions-item>
        <el-descriptions-item label="工单内容" :span="2">{{ currentOrder.orderContent || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Document, List, EditPen, Bell, Refresh, Folder, Clock, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import request from '@/utils/request'

const userStore = useUserStore()
const currentUserId = computed(() => userStore.userInfo?.id)

const loading = ref(false)
const submitLoading = ref(false)
const activeType = ref('all')
const priorityFilter = ref(null)
const statusFilter = ref(null)

const todoList = ref([])
const orderList = ref([])
const notifyList = ref([])

const todoCount = ref(0)
const orderCount = ref(0)
const notifyCount = ref(0)
const totalCount = computed(() => todoCount.value + orderCount.value + notifyCount.value)

const handlerList = ref([])

const todoDialogVisible = ref(false)
const orderDialogVisible = ref(false)
const approveDialogVisible = ref(false)
const completeDialogVisible = ref(false)
const orderDetailVisible = ref(false)

const todoFormRef = ref()
const orderFormRef = ref()
const approveFormRef = ref()
const completeFormRef = ref()

const todoForm = reactive({
  todoTitle: '',
  todoType: 'other',
  priority: 2,
  planTime: '',
  todoContent: ''
})

const orderForm = reactive({
  orderType: '',
  orderTitle: '',
  caseNo: '',
  orderContent: '',
  handlerId: '',
  priority: 2
})

const approveForm = reactive({
  approveStatus: 1,
  approveRemark: ''
})

const completeForm = reactive({
  result: ''
})

const currentOrder = ref({})
const currentOrderId = ref(null)

const todoRules = {
  todoTitle: [{ required: true, message: '请输入标题', trigger: 'blur' }]
}

const orderRules = {
  orderType: [{ required: true, message: '请选择类型', trigger: 'change' }],
  orderTitle: [{ required: true, message: '请输入标题', trigger: 'blur' }]
}

const filteredTasks = computed(() => {
  let list = []
  
  if (activeType.value === 'all' || activeType.value === 'todo') {
    todoList.value.forEach(item => {
      list.push({
        ...item,
        type: 'todo',
        title: item.todoTitle,
        time: item.planTime || item.createdAt,
        relatedNo: item.relatedNo
      })
    })
  }
  
  if (activeType.value === 'all' || activeType.value === 'order') {
    orderList.value.forEach(item => {
      list.push({
        ...item,
        type: 'order',
        title: item.orderTitle,
        time: item.applyTime
      })
    })
  }
  
  if (activeType.value === 'all' || activeType.value === 'notify') {
    notifyList.value.forEach(item => {
      list.push({
        ...item,
        type: 'notify',
        title: item.notifyTitle,
        time: item.createdAt,
        isRead: item.isRead === 1
      })
    })
  }
  
  if (priorityFilter.value) {
    list = list.filter(item => item.priority === priorityFilter.value)
  }
  
  if (statusFilter.value !== null && activeType.value === 'order') {
    list = list.filter(item => item.status === statusFilter.value)
  }
  
  return list.sort((a, b) => (b.priority || 0) - (a.priority || 0))
})

const fetchData = async () => {
  loading.value = true
  try {
    const [todoRes, orderRes, notifyRes, countRes] = await Promise.all([
      request({ url: '/workflow/todo/list', method: 'get', params: { status: 0, perPage: 50 } }),
      request({ url: '/workflow/order/list', method: 'get', params: { status: '0,1', perPage: 50 } }),
      request({ url: '/workflow/notification/list', method: 'get', params: { isRead: 0, perPage: 50 } }),
      request({ url: '/workflow/todo/count', method: 'get' })
    ])
    
    if (todoRes.code === 0) todoList.value = todoRes.data.list || []
    if (orderRes.code === 0) orderList.value = orderRes.data.list || []
    if (notifyRes.code === 0) notifyList.value = notifyRes.data.list || []
    if (countRes.code === 0) {
      todoCount.value = countRes.data.todoCount || 0
      orderCount.value = countRes.data.workOrderCount || 0
      notifyCount.value = countRes.data.notifyCount || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchHandlers = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { pageSize: 100 } })
    if (res.code === 0) {
      handlerList.value = res.data.list || []
    }
  } catch (e) {}
}

const refreshData = () => {
  fetchData()
}

const handleAddTodo = () => {
  Object.assign(todoForm, { todoTitle: '', todoType: 'other', priority: 2, planTime: '', todoContent: '' })
  todoDialogVisible.value = true
}

const handleAddOrder = () => {
  Object.assign(orderForm, { orderType: '', orderTitle: '', caseNo: '', orderContent: '', handlerId: '', priority: 2 })
  orderDialogVisible.value = true
}

const submitTodo = async () => {
  const valid = await todoFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const res = await request({
      url: '/workflow/todo',
      method: 'post',
      data: {
        ...todoForm,
        planTime: todoForm.planTime ? new Date(todoForm.planTime).toISOString() : null
      }
    })
    if (res.code === 0) {
      ElMessage.success('创建成功')
      todoDialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const submitOrder = async () => {
  const valid = await orderFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const res = await request({ url: '/workflow/order', method: 'post', data: orderForm })
    if (res.code === 0) {
      ElMessage.success('提交成功')
      orderDialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const handleFinishTodo = async (item) => {
  try {
    const res = await request({ url: `/workflow/todo/${item.id}/finish`, method: 'post' })
    if (res.code === 0) {
      ElMessage.success('已完成')
      fetchData()
    }
  } catch (e) {}
}

const handleViewOrder = (item) => {
  currentOrder.value = item
  orderDetailVisible.value = true
}

const handleApproveOrder = (item) => {
  currentOrderId.value = item.id
  approveForm.approveStatus = 1
  approveForm.approveRemark = ''
  approveDialogVisible.value = true
}

const submitApprove = async () => {
  submitLoading.value = true
  try {
    const res = await request({
      url: `/workflow/order/${currentOrderId.value}/approve`,
      method: 'post',
      data: approveForm
    })
    if (res.code === 0) {
      ElMessage.success('审批成功')
      approveDialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const handleCompleteOrder = (item) => {
  currentOrderId.value = item.id
  completeForm.result = ''
  completeDialogVisible.value = true
}

const submitComplete = async () => {
  submitLoading.value = true
  try {
    const res = await request({
      url: `/workflow/order/${currentOrderId.value}/complete`,
      method: 'post',
      data: completeForm
    })
    if (res.code === 0) {
      ElMessage.success('处理成功')
      completeDialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const handleReadNotify = async (item) => {
  try {
    const res = await request({ url: `/workflow/notification/${item.id}/read`, method: 'post' })
    if (res.code === 0) {
      ElMessage.success('已标记已读')
      fetchData()
    }
  } catch (e) {}
}

const getOrderStatusType = (status) => {
  const map = { 0: 'warning', 1: 'primary', 3: 'success', 4: 'danger' }
  return map[status] || 'info'
}

const getOrderStatusLabel = (status) => {
  const map = { 0: '待审批', 1: '待处理', 3: '已完成', 4: '已驳回' }
  return map[status] || '未知'
}

const getOrderTypeLabel = (type) => {
  const map = {
    'case_assign': '案件分配',
    'visit': '外访派单',
    'lawsuit': '起诉申请',
    'reduction': '减免申请',
    'expense': '费用报销',
    'special': '特殊处理',
    'other': '其他'
  }
  return map[type] || type
}

const getPriorityType = (priority) => {
  const map = { 3: 'danger', 2: 'warning', 1: 'info' }
  return map[priority] || 'info'
}

const getPriorityLabel = (priority) => {
  const map = { 3: '高', 2: '中', 1: '低' }
  return map[priority] || '低'
}

onMounted(() => {
  fetchData()
  fetchHandlers()
})
</script>

<style scoped>
.workflow-container {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 100px);
}

.workflow-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.total-badge {
  background: #1e3a5f;
  color: #fff;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 13px;
}

.header-right {
  display: flex;
  gap: 10px;
}

.quick-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-card.active {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-icon.all { background: #1e3a5f; }
.stat-icon.todo { background: #fa8c16; }
.stat-icon.order { background: #1890ff; }
.stat-icon.notify { background: #52c41a; }

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-num {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 13px;
  color: #909399;
}

.workflow-content {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
}

.content-card {
  padding: 0;
}

.card-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #ebeef5;
}

.filter-group {
  display: flex;
  gap: 10px;
}

.task-list {
  min-height: 400px;
}

.task-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  transition: background-color 0.2s;
}

.task-item:hover {
  background-color: #fafafa;
}

.task-item.priority-3 {
  border-left: 3px solid #f56c6c;
}

.task-item.priority-2 {
  border-left: 3px solid #e6a23c;
}

.task-item.priority-1 {
  border-left: 3px solid #909399;
}

.task-type-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  color: #606266;
}

.task-content {
  flex: 1;
  min-width: 0;
}

.task-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.title-text {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.task-meta {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #909399;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.task-status {
  margin-right: 16px;
}

.task-actions {
  display: flex;
  gap: 8px;
}
</style>
