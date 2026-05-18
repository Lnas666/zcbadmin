<template>
  <div class="my-case-page">
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>我的案件 <el-tag type="info" size="small">共 {{ total }} 条</el-tag></span>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="客户姓名">
            <el-input v-model="queryParams.debtorName" placeholder="请输入" clearable style="width: 100px" />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input v-model="queryParams.debtorPhone" placeholder="请输入" clearable style="width: 120px" />
          </el-form-item>
          <el-form-item label="案件状态">
            <el-select v-model="queryParams.caseStatus" placeholder="全部" clearable style="width: 100px">
              <el-option label="催收中" :value="1" />
              <el-option label="已结案" :value="2" />
            </el-select>
          </el-form-item>
          <el-form-item label="跟进状态">
            <el-select v-model="queryParams.followStatus" placeholder="全部" clearable style="width: 100px">
              <el-option label="未跟进" value="none" />
              <el-option label="正常跟进" value="normal" />
              <el-option label="跟进警告" value="warning" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
            <el-button link @click="filterExpanded = !filterExpanded">
              {{ filterExpanded ? '收起' : '更多' }}
              <el-icon :class="{ 'is-expand': filterExpanded }"><ArrowDown /></el-icon>
            </el-button>
          </el-form-item>
        </el-form>
        <el-form :inline="true" :model="queryParams" class="filter-form" v-show="filterExpanded">
          <el-form-item label="逾期天数">
            <el-input-number v-model="queryParams.overdueDaysMin" :min="0" :controls="false" placeholder="最小" style="width: 60px" />
            <span style="margin: 0 4px">-</span>
            <el-input-number v-model="queryParams.overdueDaysMax" :min="0" :controls="false" placeholder="最大" style="width: 60px" />
          </el-form-item>
          <el-form-item label="欠款金额">
            <el-input-number v-model="queryParams.debtAmountMin" :min="0" :controls="false" placeholder="最小" style="width: 80px" />
            <span style="margin: 0 4px">-</span>
            <el-input-number v-model="queryParams.debtAmountMax" :min="0" :controls="false" placeholder="最大" style="width: 80px" />
          </el-form-item>
        </el-form>
      </div>
      
      <div class="table-wrapper">
        <el-table :data="caseList" v-loading="loading" border stripe>
        <el-table-column prop="caseNo" label="案件编号" min-width="140" />
        <el-table-column prop="projectName" label="项目" min-width="100" />
        <el-table-column prop="debtorName" label="客户姓名" min-width="80" />
        <el-table-column prop="debtorPhone" label="手机号" min-width="110" />
        <el-table-column prop="debtAmount" label="欠款金额" min-width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.debtAmount) }}
          </template>
        </el-table-column>
        <el-table-column prop="caseStatus" label="案件状态" min-width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.caseStatus)" size="small">
              {{ getStatusText(row.caseStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="caseCategory" label="案件分类" min-width="80" align="center">
          <template #default="{ row }">
            {{ row.caseCategory || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="caseArea" label="贷款发放地区" min-width="120">
          <template #default="{ row }">
            {{ formatCaseArea(row.caseArea) }}
          </template>
        </el-table-column>
        <el-table-column prop="lawsuitStatus" label="起诉状态" min-width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="getLawsuitStatusType(row.lawsuitStatus)" size="small">
              {{ getLawsuitStatusText(row.lawsuitStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="跟进状态" min-width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="getFollowStatusType(row)" size="small">
              {{ getFollowStatusText(row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lastFollowTime" label="最后跟进" min-width="140">
          <template #default="{ row }">
            {{ formatDateTime(row.lastFollowTime) }}
          </template>
        </el-table-column>
        <el-table-column prop="currentHandlerName" label="电催员" min-width="80">
          <template #default="{ row }">
            {{ row.currentHandlerName || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="visitHandlerName" label="外访员" min-width="80">
          <template #default="{ row }">
            {{ row.visitHandlerName || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="overdueDays" label="逾期天数" min-width="70" align="center" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">进入</el-button>
          </template>
        </el-table-column>
        </el-table>
      </div>
      
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.perPage"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchData"
        @current-change="fetchData" />
    </el-card>
    
    <el-dialog v-model="followVisible" title="新增跟进" width="500px">
      <el-form ref="followFormRef" :model="followForm" :rules="followRules" label-width="100px">
        <el-form-item label="跟进方式" prop="followType">
          <el-select v-model="followForm.followType" style="width: 100%">
            <el-option label="电话" value="电话" />
            <el-option label="短信" value="短信" />
            <el-option label="外访" value="外访" />
          </el-select>
        </el-form-item>
        <el-form-item label="跟进结果" prop="followResult">
          <el-select v-model="followForm.followResult" style="width: 100%">
            <el-option label="承诺还款" value="承诺还款" />
            <el-option label="部分还款" value="部分还款" />
            <el-option label="拒绝还款" value="拒绝还款" />
            <el-option label="无人接听" value="无人接听" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="承诺金额">
          <el-input-number v-model="followForm.promiseAmount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="承诺日期">
          <el-date-picker v-model="followForm.promiseDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="跟进内容" prop="followContent">
          <el-input v-model="followForm.followContent" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="followVisible = false">取消</el-button>
        <el-button type="primary" @click="submitFollow">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="paymentVisible" title="回款登记" width="500px">
      <el-form ref="paymentFormRef" :model="paymentForm" :rules="paymentRules" label-width="100px">
        <el-form-item label="回款金额" prop="paymentAmount">
          <el-input-number v-model="paymentForm.paymentAmount" :min="0" :precision="2" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="回款类型">
          <el-select v-model="paymentForm.paymentType" style="width: 100%;">
            <el-option label="本金" value="本金" />
            <el-option label="利息" value="利息" />
            <el-option label="本金+利息" value="本金+利息" />
          </el-select>
        </el-form-item>
        <el-form-item label="回款方式">
          <el-select v-model="paymentForm.paymentMethod" style="width: 100%;">
            <el-option label="银行转账" value="银行转账" />
            <el-option label="微信" value="微信" />
            <el-option label="支付宝" value="支付宝" />
            <el-option label="现金" value="现金" />
          </el-select>
        </el-form-item>
        <el-form-item label="回款日期">
          <el-date-picker v-model="paymentForm.paymentDate" type="date" value-format="YYYY-MM-DD" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="paymentForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="paymentVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPayment">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowDown } from '@element-plus/icons-vue'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const filterExpanded = ref(false)
const caseList = ref([])
const total = ref(0)
const followVisible = ref(false)
const paymentVisible = ref(false)
const followFormRef = ref()
const paymentFormRef = ref()

const queryParams = reactive({
  page: 1,
  perPage: 20,
  caseNo: '',
  debtorName: '',
  debtorPhone: '',
  caseStatus: null,
  followStatus: null,
  overdueDaysMin: null,
  overdueDaysMax: null,
  debtAmountMin: null,
  debtAmountMax: null
})

const followForm = reactive({
  caseId: null,
  followType: '电话',
  followResult: '',
  promiseAmount: 0,
  promiseDate: '',
  followContent: ''
})

const paymentForm = reactive({
  caseId: null,
  paymentAmount: 0,
  paymentType: '本金',
  paymentMethod: '银行转账',
  paymentDate: '',
  remark: ''
})

const followRules = {
  followType: [{ required: true, message: '请选择', trigger: 'change' }],
  followResult: [{ required: true, message: '请选择', trigger: 'change' }],
  followContent: [{ required: true, message: '请输入', trigger: 'blur' }]
}

const paymentRules = {
  paymentAmount: [{ required: true, message: '请输入回款金额', trigger: 'blur' }]
}

const formatMoney = (value) => {
  if (!value) return '¥0.00'
  return '¥' + Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

const getStatusText = (status) => {
  const map = { 0: '待分配', 1: '催收中', 2: '已结案', 3: '已核销' }
  return map[status] || '未知'
}

const getStatusType = (status) => {
  const map = { 0: 'info', 1: 'primary', 2: 'success', 3: 'warning' }
  return map[status] || 'info'
}

const formatCaseArea = (value) => {
  if (!value) return '-'
  return value
}

const getLawsuitStatusText = (status) => {
  const map = { 0: '未起诉', 1: '起诉中', 2: '已判决', 3: '执行中', 4: '已结案' }
  return map[status] || '未起诉'
}

const getLawsuitStatusType = (status) => {
  const map = { 0: 'info', 1: 'warning', 2: 'primary', 3: 'danger', 4: 'success' }
  return map[status] || 'info'
}

const getFollowStatusText = (row) => {
  if (!row.lastFollowTime) return '未跟进'
  const lastTime = new Date(row.lastFollowTime)
  const now = new Date()
  const diffDays = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))
  if (diffDays > 7) return '跟进警告'
  return '正常跟进'
}

const getFollowStatusType = (row) => {
  if (!row.lastFollowTime) return 'danger'
  const lastTime = new Date(row.lastFollowTime)
  const now = new Date()
  const diffDays = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))
  if (diffDays > 7) return 'warning'
  return 'success'
}

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  const d = new Date(datetime)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hour = String(d.getHours()).padStart(2, '0')
  const minute = String(d.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hour}:${minute}`
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({ url: '/case/my-list', method: 'get', params: queryParams })
    if (res.code === 0) {
      caseList.value = res.data.items
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  Object.assign(queryParams, {
    page: 1,
    caseNo: '',
    debtorName: '',
    debtorPhone: '',
    caseStatus: null,
    followStatus: null,
    overdueDaysMin: null,
    overdueDaysMax: null,
    debtAmountMin: null,
    debtAmountMax: null
  })
  fetchData()
}

const handleDetail = (row) => {
  const caseIds = caseList.value.map(c => c.id)
  const currentIndex = caseIds.indexOf(row.id)
  sessionStorage.setItem('caseNavList', JSON.stringify({
    caseIds: caseIds,
    index: currentIndex,
    from: 'my-case',
    timestamp: Date.now()
  }))
  router.push({ 
    path: `/case/detail/${row.id}`,
    query: { 
      name: row.debtorName
    }
  })
}

const handleFollow = (row) => {
  followForm.caseId = row.id
  followForm.followType = '电话'
  followForm.followResult = ''
  followForm.promiseAmount = 0
  followForm.promiseDate = ''
  followForm.followContent = ''
  followVisible.value = true
}

const submitFollow = async () => {
  const valid = await followFormRef.value.validate()
  if (!valid) return
  
  try {
    const res = await request({ url: '/follow', method: 'post', data: followForm })
    if (res.code === 0) {
      ElMessage.success('跟进成功')
      followVisible.value = false
      fetchData()
    }
  } catch (e) {}
}

const handlePayment = (row) => {
  paymentForm.caseId = row.id
  paymentForm.paymentAmount = 0
  paymentForm.paymentType = '本金'
  paymentForm.paymentMethod = '银行转账'
  paymentForm.paymentDate = new Date().toISOString().slice(0, 10)
  paymentForm.remark = ''
  paymentVisible.value = true
}

const submitPayment = async () => {
  const valid = await paymentFormRef.value.validate()
  if (!valid) return
  
  try {
    const res = await request({ url: '/payment', method: 'post', data: paymentForm })
    if (res.code === 0) {
      ElMessage.success('登记成功')
      paymentVisible.value = false
      fetchData()
    }
  } catch (e) {}
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.my-case-page {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 100px);
}

.filter-section {
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}

.filter-form {
  margin-bottom: 0;
}

.filter-form .el-form-item {
  margin-bottom: 8px;
}

.filter-form .el-icon.is-expand {
  transform: rotate(180deg);
}

.table-card {
  border-radius: 8px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-pagination {
  margin-top: 16px;
  justify-content: flex-end;
}

.table-wrapper {
  width: 100%;
  overflow-x: auto;
}

:deep(.el-table__body-wrapper) {
  overflow-x: visible;
}

:deep(.el-table__header-wrapper) {
  overflow-x: visible;
}
</style>
