<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>外访管理</span>
          <div class="header-actions">
            <el-button size="small" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="summary-row" v-if="summary.total > 0">
        <div class="summary-item">
          <span class="summary-label">总派单</span>
          <span class="summary-value">{{ summary.total }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">待处理</span>
          <span class="summary-value primary">{{ summary.processing }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">已完成</span>
          <span class="summary-value success">{{ summary.completed }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">完成率</span>
          <span class="summary-value">{{ summary.total > 0 ? Math.round(summary.completed / summary.total * 100) : 0 }}%</span>
        </div>
      </div>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="客户姓名">
            <el-input v-model="queryParams.debtorName" placeholder="请输入" clearable style="width: 100px" />
          </el-form-item>
          <el-form-item label="申请人">
            <el-input v-model="queryParams.applicantName" placeholder="请输入" clearable style="width: 100px" />
          </el-form-item>
          <el-form-item label="外访员">
            <el-input v-model="queryParams.handlerName" placeholder="请输入" clearable style="width: 100px" />
          </el-form-item>
          <el-form-item label="外访目的">
            <el-select v-model="queryParams.visitPurpose" placeholder="全部" clearable style="width: 120px">
              <el-option label="核实居住情况" value="核实居住情况" />
              <el-option label="催收欠款" value="催收欠款" />
              <el-option label="送达通知" value="送达通知" />
              <el-option label="调查财产" value="调查财产" />
              <el-option label="协商还款" value="协商还款" />
              <el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="queryParams.status" placeholder="全部" clearable style="width: 100px">
              <el-option label="待处理" :value="0" />
              <el-option label="处理中" :value="1" />
              <el-option label="已完成" :value="2" />
              <el-option label="已撤销" :value="3" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="visitList" v-loading="loading" border stripe>
        <el-table-column prop="visitNo" label="派单编号" width="150" />
        <el-table-column prop="caseNo" label="案件编号" width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="goToCase(row.caseId)">{{ row.caseNo }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="debtorName" label="客户姓名" width="100" />
        <el-table-column label="外访地址" min-width="180">
          <template #default="{ row }">
            {{ row.fullAddress || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="外访目的" width="100">
          <template #default="{ row }">
            {{ row.visitPurpose || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="applicantName" label="申请人" width="90" />
        <el-table-column label="外访员" width="90">
          <template #default="{ row }">
            {{ row.handlerName || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
            <el-tag v-if="row.urgeCount > 0" type="warning" size="small" style="margin-left: 4px">
              催办({{ row.urgeCount }})
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="applyTime" label="申请时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.applyTime) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewDetail(row)">查看</el-button>
            <el-button v-if="row.status === 0" type="danger" link size="small" @click="cancelVisit(row)">撤销</el-button>
            <el-button v-if="row.status === 1" type="warning" link size="small" @click="urgeOrder(row)">催办</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.perPage"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchData"
        @current-change="fetchData" />
    </el-card>
    
    <el-dialog v-model="detailDialogVisible" title="外访详情" width="650px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="派单编号">{{ currentOrder.visitNo }}</el-descriptions-item>
        <el-descriptions-item label="案件编号">
          <el-link type="primary" @click="goToCase(currentOrder.caseId)">{{ currentOrder.caseNo }}</el-link>
        </el-descriptions-item>
        <el-descriptions-item label="客户姓名">{{ currentOrder.debtorName }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentOrder.status)" size="small">
            {{ getStatusText(currentOrder.status) }}
          </el-tag>
          <el-tag v-if="currentOrder.urgeCount > 0" type="warning" size="small" style="margin-left: 4px">
            已催办 {{ currentOrder.urgeCount }} 次
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请人">{{ currentOrder.applicantName }}</el-descriptions-item>
        <el-descriptions-item label="外访员">{{ currentOrder.handlerName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="地址类型">{{ currentOrder.addressType || '-' }}</el-descriptions-item>
        <el-descriptions-item label="所在地区">{{ currentOrder.province }}{{ currentOrder.city }}{{ currentOrder.district }}</el-descriptions-item>
        <el-descriptions-item label="详细地址" :span="2">{{ currentOrder.detailAddress || '-' }}</el-descriptions-item>
        <el-descriptions-item label="外访目的">{{ currentOrder.visitPurpose || '-' }}</el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ formatDateTime(currentOrder.applyTime) }}</el-descriptions-item>
        <el-descriptions-item label="审批人">{{ currentOrder.approveUserName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="审批时间">{{ formatDateTime(currentOrder.approveTime) }}</el-descriptions-item>
        <el-descriptions-item label="审批备注" :span="2">{{ currentOrder.approveRemark || '-' }}</el-descriptions-item>
        <el-descriptions-item label="外访时间">{{ formatDateTime(currentOrder.visitTime) }}</el-descriptions-item>
        <el-descriptions-item label="外访结果">{{ currentOrder.visitResult || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentOrder.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
      
      <div v-if="currentOrder.flows && currentOrder.flows.length > 0" style="margin-top: 20px">
        <div style="margin-bottom: 10px; font-weight: bold">处理进度</div>
        <el-timeline>
          <el-timeline-item
            v-for="flow in currentOrder.flows"
            :key="flow.id"
            :timestamp="formatDateTime(flow.createdAt)"
            placement="top">
            <div style="display: flex; align-items: center; gap: 8px">
              <el-tag :type="getFlowType(flow.nodeName)" size="small">{{ flow.nodeName }}</el-tag>
              <span v-if="flow.handlerName" style="color: #606266">{{ flow.handlerName }}</span>
            </div>
            <div v-if="flow.handleRemark" style="color: #909399; font-size: 12px; margin-top: 4px">{{ flow.handleRemark }}</div>
          </el-timeline-item>
        </el-timeline>
      </div>
      
      <template #footer>
        <el-button @click="goToCase(currentOrder.caseId)">查看案件</el-button>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button v-if="currentOrder.status === 0" type="danger" @click="cancelVisit(currentOrder)">撤销</el-button>
        <el-button v-if="currentOrder.status === 1" type="warning" @click="urgeOrder(currentOrder)">催办</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="cancelDialogVisible" title="撤销外访" width="400px">
      <el-form :model="cancelForm" label-width="80px">
        <el-form-item label="撤销原因">
          <el-input v-model="cancelForm.remark" type="textarea" :rows="3" placeholder="请输入撤销原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="cancelDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="submitCancel" :loading="submitLoading">确认撤销</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const submitLoading = ref(false)
const visitList = ref([])
const total = ref(0)
const isAdmin = ref(false)

const summary = ref({
  total: 0,
  processing: 0,
  completed: 0
})

const queryParams = reactive({
  page: 1,
  perPage: 20,
  caseNo: '',
  debtorName: '',
  applicantName: '',
  handlerName: '',
  visitPurpose: '',
  status: ''
})

const detailDialogVisible = ref(false)
const cancelDialogVisible = ref(false)
const currentOrder = ref({})
const cancelForm = reactive({
  remark: ''
})

const getStatusType = (status) => {
  const map = {
    '0': 'primary',
    '1': 'primary',
    '2': 'success',
    '3': 'info'
  }
  return map[String(status)] || 'info'
}

const getStatusText = (status) => {
  const map = {
    '0': '待处理',
    '1': '处理中',
    '2': '已完成',
    '3': '已撤销'
  }
  return map[String(status)] || '未知'
}

const getFlowType = (action) => {
  const map = {
    '提交申请': 'primary',
    '审批通过': 'success',
    '审批拒绝': 'danger',
    '开始处理': 'primary',
    '处理中': 'primary',
    '完成': 'success',
    '催办': 'warning',
    '撤销': 'info'
  }
  return map[action] || 'info'
}

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  return datetime.replace('T', ' ').substring(0, 19)
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: queryParams.page,
      perPage: queryParams.perPage
    }
    if (queryParams.caseNo) params.caseNo = queryParams.caseNo
    if (queryParams.debtorName) params.debtorName = queryParams.debtorName
    if (queryParams.applicantName) params.applicantName = queryParams.applicantName
    if (queryParams.handlerName) params.handlerName = queryParams.handlerName
    if (queryParams.visitPurpose) params.visitPurpose = queryParams.visitPurpose
    if (queryParams.status !== '') params.status = queryParams.status
    
    console.log('请求参数:', params)
    
    const res = await request({
      url: '/collection/visit/list',
      method: 'get',
      params
    })
    
    console.log('响应数据:', res)
    
    if (res.code === 0) {
      visitList.value = res.data.list || []
      total.value = res.data.total
      isAdmin.value = res.data.isAdmin
      console.log('列表数据:', visitList.value, '总数:', total.value)
    }
  } catch (e) {
    console.error('请求错误:', e)
  } finally {
    loading.value = false
  }
}

const fetchSummary = async () => {
  try {
    const res = await request({ url: '/collection/visit/summary', method: 'get' })
    if (res.code === 0) {
      summary.value = res.data || {}
    }
  } catch (e) {
    console.error(e)
  }
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.caseNo = ''
  queryParams.debtorName = ''
  queryParams.applicantName = ''
  queryParams.handlerName = ''
  queryParams.visitPurpose = ''
  queryParams.status = ''
  queryParams.page = 1
  fetchData()
}

const goToCase = (caseId) => {
  if (caseId) {
    router.push(`/case/detail/${caseId}`)
  }
}

const viewDetail = async (row) => {
  try {
    const res = await request({
      url: `/collection/visit/${row.id}`,
      method: 'get'
    })
    if (res.code === 0) {
      currentOrder.value = res.data
      detailDialogVisible.value = true
    }
  } catch (e) {
    console.error(e)
  }
}

const approveVisit = async (row, result) => {
  try {
    if (result === 'rejected') {
      const remark = await ElMessageBox.prompt('请输入拒绝原因', '拒绝原因', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputPattern: /.+/,
        inputErrorMessage: '请输入拒绝原因'
      }).then(({ value }) => value).catch(() => null)
      
      if (remark === null) return
      
      const res = await request({
        url: `/collection/visit/${row.id}/approve`,
        method: 'post',
        data: {
          result: result,
          remark: remark
        }
      })
      if (res.code === 0) {
        ElMessage.success('已拒绝')
        detailDialogVisible.value = false
        fetchData()
      }
    } else {
      await ElMessageBox.confirm('确定审批通过该外访派单吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      
      const res = await request({
        url: `/collection/visit/${row.id}/approve`,
        method: 'post',
        data: {
          result: result,
          remark: '审批通过，派单成功'
        }
      })
      if (res.code === 0) {
        ElMessage.success('审批通过，派单成功')
        detailDialogVisible.value = false
        fetchData()
      }
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

const cancelVisit = (row) => {
  currentOrder.value = row
  cancelForm.remark = ''
  detailDialogVisible.value = false
  cancelDialogVisible.value = true
}

const submitCancel = async () => {
  submitLoading.value = true
  try {
    const res = await request({
      url: `/collection/visit/${currentOrder.value.id}/cancel`,
      method: 'post',
      data: {
        remark: cancelForm.remark
      }
    })
    if (res.code === 0) {
      ElMessage.success('撤销成功')
      cancelDialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const urgeOrder = async (row) => {
  try {
    await ElMessageBox.confirm('确定要催办该外访任务吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const res = await request({
      url: `/collection/visit/${row.id}/urge`,
      method: 'post'
    })
    if (res.code === 0) {
      ElMessage.success('催办成功')
      detailDialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

onMounted(() => {
  fetchData()
  fetchSummary()
})
</script>

<style scoped>
.page-container {
  padding: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-row {
  display: flex;
  gap: 24px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 16px;
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.summary-label {
  font-size: 12px;
  color: #909399;
}

.summary-value {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.summary-value.success {
  color: #67C23A;
}

.summary-value.warning {
  color: #E6A23C;
}

.summary-value.primary {
  color: #409EFF;
}

.filter-section {
  margin-bottom: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}
</style>
