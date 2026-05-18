<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>回款登记</span>
          <div class="header-actions">
            <el-radio-group v-model="activeTab" @change="handleTabChange" size="small">
              <el-radio-button value="pending">待审核</el-radio-button>
              <el-radio-button value="all">全部记录</el-radio-button>
            </el-radio-group>
            <el-button size="small" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="summary-row" v-if="summary.totalAmount > 0">
        <div class="summary-item">
          <span class="summary-label">总回款金额</span>
          <span class="summary-value success">{{ formatMoney(summary.totalAmount) }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">待审核</span>
          <span class="summary-value warning">{{ formatMoney(summary.pendingAmount) }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">已通过</span>
          <span class="summary-value success">{{ formatMoney(summary.passedAmount) }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">已驳回</span>
          <span class="summary-value danger">{{ formatMoney(summary.rejectedAmount) }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">回款笔数</span>
          <span class="summary-value">{{ summary.totalCount }} 笔</span>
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
          <el-form-item label="回款人">
            <el-select v-model="queryParams.collectorId" placeholder="全部" clearable filterable style="width: 100px">
              <el-option v-for="item in collectorList" :key="item.id" :label="item.realName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="回款方式">
            <el-select v-model="queryParams.paymentMethod" placeholder="全部" clearable style="width: 100px">
              <el-option label="银行转账" value="银行转账" />
              <el-option label="支付宝" value="支付宝" />
              <el-option label="微信" value="微信" />
              <el-option label="现金" value="现金" />
              <el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>
          <el-form-item label="回款日期">
            <el-date-picker
              v-model="queryParams.dateRange"
              type="daterange"
              range-separator="-"
              start-placeholder="开始"
              end-placeholder="结束"
              value-format="YYYY-MM-DD"
              style="width: 200px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="paymentList" v-loading="loading" border stripe @row-dblclick="viewDetail">
        <el-table-column prop="paymentNo" label="回款单号" width="140" />
        <el-table-column prop="caseNo" label="案件编号" width="130">
          <template #default="{ row }">
            <el-link type="primary" @click="goToCase(row.caseId)">{{ row.caseNo }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="debtorName" label="客户姓名" width="80" />
        <el-table-column prop="paymentAmount" label="回款金额" width="100" align="right">
          <template #default="{ row }">
            <span class="amount-success">{{ formatMoney(row.paymentAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="paymentType" label="回款类型" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.paymentType === '本金' ? 'primary' : 'success'">
              {{ row.paymentType || '还款' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="paymentMethod" label="回款方式" width="80" />
        <el-table-column prop="paymentDate" label="回款日期" width="100" />
        <el-table-column prop="collectorName" label="回款人" width="80" />
        <el-table-column prop="verifyStatus" label="审核状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.verifyStatus)" size="small">
              {{ getStatusText(row.verifyStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="verifyName" label="审核人" width="70" />
        <el-table-column prop="createdAt" label="登记时间" width="150" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewDetail(row)">详情</el-button>
            <template v-if="row.verifyStatus === 0 && canAudit">
              <el-button type="success" link size="small" @click="handleAudit(row, 1)">通过</el-button>
              <el-button type="danger" link size="small" @click="handleAudit(row, 2)">驳回</el-button>
            </template>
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
    
    <el-dialog v-model="auditDialogVisible" title="审核回款" width="400px">
      <el-form :model="auditForm" label-width="80px">
        <el-form-item label="审核结果">
          <el-tag :type="auditForm.status === 1 ? 'success' : 'danger'">
            {{ auditForm.status === 1 ? '通过' : '驳回' }}
          </el-tag>
        </el-form-item>
        <el-form-item label="审核备注">
          <el-input v-model="auditForm.remark" type="textarea" :rows="3" placeholder="请输入审核备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="auditDialogVisible = false">取消</el-button>
        <el-button :type="auditForm.status === 1 ? 'success' : 'danger'" @click="submitAudit">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailVisible" title="回款详情" width="650px">
      <el-descriptions :column="2" border v-if="currentPayment">
        <el-descriptions-item label="回款单号">{{ currentPayment.paymentNo }}</el-descriptions-item>
        <el-descriptions-item label="案件编号">
          <el-link type="primary" @click="goToCase(currentPayment.caseId)">{{ currentPayment.caseNo }}</el-link>
        </el-descriptions-item>
        <el-descriptions-item label="客户姓名">{{ currentPayment.debtorName }}</el-descriptions-item>
        <el-descriptions-item label="回款金额">
          <span class="amount-success">{{ formatMoney(currentPayment.paymentAmount) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="回款类型">{{ currentPayment.paymentType || '还款' }}</el-descriptions-item>
        <el-descriptions-item label="回款方式">{{ currentPayment.paymentMethod }}</el-descriptions-item>
        <el-descriptions-item label="回款日期">{{ currentPayment.paymentDate }}</el-descriptions-item>
        <el-descriptions-item label="回款人">{{ currentPayment.collectorName }}</el-descriptions-item>
        <el-descriptions-item label="付款人">{{ currentPayment.payerName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="审核状态">
          <el-tag :type="getStatusType(currentPayment.verifyStatus)" size="small">
            {{ getStatusText(currentPayment.verifyStatus) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="审核人">{{ currentPayment.verifyName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="审核时间">{{ currentPayment.verifyTime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="登记时间" :span="2">{{ currentPayment.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentPayment.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import request from '@/utils/request'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const paymentList = ref([])
const total = ref(0)
const activeTab = ref('pending')
const auditDialogVisible = ref(false)
const detailVisible = ref(false)
const currentPayment = ref(null)
const collectorList = ref([])

const summary = ref({
  totalAmount: 0,
  pendingAmount: 0,
  passedAmount: 0,
  rejectedAmount: 0,
  totalCount: 0
})

const queryParams = reactive({
  page: 1,
  perPage: 20,
  caseNo: '',
  debtorName: '',
  collectorId: null,
  paymentMethod: '',
  verifyStatus: 0,
  dateRange: []
})

const auditForm = reactive({
  paymentId: null,
  status: 1,
  remark: ''
})

const canAudit = computed(() => {
  const roles = userStore.roles || []
  return roles.some(r => r.roleKey === 'admin' || r.roleKey === 'finance')
})

const formatMoney = (value) => {
  if (!value) return '¥0'
  if (value >= 10000) {
    return '¥' + (value / 10000).toFixed(2) + '万'
  }
  return '¥' + Number(value).toLocaleString('zh-CN')
}

const getStatusText = (status) => {
  const map = { 0: '待审核', 1: '已通过', 2: '已驳回' }
  return map[status] || '未知'
}

const getStatusType = (status) => {
  const map = { 0: 'warning', 1: 'success', 2: 'danger' }
  return map[status] || 'info'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = { ...queryParams }
    if (params.dateRange && params.dateRange.length === 2) {
      params.startDate = params.dateRange[0]
      params.endDate = params.dateRange[1]
    }
    delete params.dateRange
    
    const res = await request({ url: '/payment/list', method: 'get', params })
    if (res.code === 0) {
      paymentList.value = res.data.items
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchSummary = async () => {
  try {
    const res = await request({ url: '/payment/summary', method: 'get' })
    if (res.code === 0) {
      summary.value = res.data || {}
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchCollectors = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { pageSize: 1000 } })
    if (res.code === 0) {
      collectorList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const handleTabChange = () => {
  queryParams.verifyStatus = activeTab.value === 'pending' ? 0 : null
  queryParams.page = 1
  fetchData()
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  Object.assign(queryParams, {
    page: 1,
    perPage: 20,
    caseNo: '',
    debtorName: '',
    collectorId: null,
    paymentMethod: '',
    verifyStatus: activeTab.value === 'pending' ? 0 : null,
    dateRange: []
  })
  fetchData()
}

const handleAudit = (row, status) => {
  auditForm.paymentId = row.id
  auditForm.status = status
  auditForm.remark = ''
  auditDialogVisible.value = true
}

const submitAudit = async () => {
  try {
    const res = await request({
      url: `/payment/${auditForm.paymentId}/audit`,
      method: 'post',
      data: {
        status: auditForm.status,
        remark: auditForm.remark
      }
    })
    if (res.code === 0) {
      ElMessage.success('审核成功')
      auditDialogVisible.value = false
      fetchData()
      fetchSummary()
    }
  } catch (e) {
    console.error(e)
  }
}

const viewDetail = (row) => {
  currentPayment.value = row
  detailVisible.value = true
}

const goToCase = (caseId) => {
  router.push(`/case/${caseId}`)
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

onMounted(() => {
  fetchData()
  fetchSummary()
  fetchCollectors()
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
  gap: 12px;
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

.summary-value.danger {
  color: #F56C6C;
}

.filter-section {
  margin-bottom: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.amount-success {
  color: #67C23A;
  font-weight: bold;
}
</style>
