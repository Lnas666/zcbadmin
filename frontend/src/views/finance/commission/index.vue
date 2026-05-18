<template>
  <div class="commission-page">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-label">提成总额</div>
            <div class="stat-value">{{ formatMoney(stats.totalAmount) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card success">
          <div class="stat-item">
            <div class="stat-label">已确认</div>
            <div class="stat-value">{{ formatMoney(stats.confirmedAmount) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card warning">
          <div class="stat-item">
            <div class="stat-label">待确认</div>
            <div class="stat-value">{{ formatMoney(stats.pendingAmount) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card info">
          <div class="stat-item">
            <div class="stat-label">提成笔数</div>
            <div class="stat-value">{{ stats.totalCount }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>提成记录列表</span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="openCreateDialog">
              <el-icon><Plus /></el-icon>新增提成
            </el-button>
            <el-button type="success" size="small" @click="handleBatchConfirm" :disabled="selectedIds.length === 0">
              批量确认
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="催收员">
            <el-select v-model="queryParams.userId" placeholder="全部" clearable filterable style="width: 120px">
              <el-option v-for="item in collectorList" :key="item.id" :label="item.realName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="确认状态">
            <el-select v-model="queryParams.confirmStatus" placeholder="全部" clearable style="width: 100px">
              <el-option label="待确认" :value="0" />
              <el-option label="已确认" :value="1" />
            </el-select>
          </el-form-item>
          <el-form-item label="工资月份">
            <el-date-picker v-model="queryParams.salaryMonth" type="month" placeholder="选择月份" value-format="YYYY-MM" style="width: 120px" />
          </el-form-item>
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 120px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="commissionList" v-loading="loading" border stripe @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="commissionNo" label="提成编号" width="150" show-overflow-tooltip />
        <el-table-column prop="userName" label="催收员" width="90" />
        <el-table-column prop="caseNo" label="案件编号" width="150" show-overflow-tooltip />
        <el-table-column label="回款金额" width="120" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.paymentAmount) }}
          </template>
        </el-table-column>
        <el-table-column label="提成比例" width="90" align="center">
          <template #default="{ row }">
            {{ (row.commissionRate * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column label="提成金额" width="120" align="right">
          <template #default="{ row }">
            <span class="amount-text">{{ formatMoney(row.commissionAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="commissionType" label="提成类型" width="100" />
        <el-table-column label="确认状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.confirmStatus === 1 ? 'success' : 'warning'" size="small">
              {{ row.confirmStatus === 1 ? '已确认' : '待确认' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="salaryMonth" label="工资月份" width="100" />
        <el-table-column prop="createdAt" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.confirmStatus === 0" type="primary" link size="small" @click="handleConfirm(row)">确认</el-button>
            <el-button type="primary" link size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button v-if="row.confirmStatus === 0" type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.perPage"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" destroy-on-close>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="关联回款" prop="paymentId">
          <el-select v-model="form.paymentId" placeholder="请选择回款记录" filterable style="width: 100%" :disabled="isEdit" @change="onPaymentChange">
            <el-option v-for="item in paymentList" :key="item.id" :label="`${item.paymentNo} - ¥${item.paymentAmount}`" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="催收员" prop="userId">
          <el-select v-model="form.userId" placeholder="请选择" filterable style="width: 100%">
            <el-option v-for="item in collectorList" :key="item.id" :label="item.realName" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="回款金额">
              <el-input :value="formatMoney(selectedPayment?.paymentAmount || 0)" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="提成比例" prop="commissionRate">
              <el-input-number v-model="form.commissionRate" :min="0" :max="1" :step="0.01" :precision="4" style="width: 100%" @change="calculateCommission" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="提成金额">
              <el-input :value="formatMoney(form.commissionAmount)" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="提成类型">
              <el-select v-model="form.commissionType" placeholder="请选择" style="width: 100%">
                <el-option label="催收提成" value="催收提成" />
                <el-option label="外访提成" value="外访提成" />
                <el-option label="诉讼提成" value="诉讼提成" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const submitLoading = ref(false)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const commissionList = ref([])
const collectorList = ref([])
const paymentList = ref([])
const selectedIds = ref([])
const selectedPayment = ref(null)

const stats = ref({
  totalCount: 0,
  totalAmount: 0,
  confirmedAmount: 0,
  pendingAmount: 0
})

const queryParams = reactive({
  page: 1,
  perPage: 20,
  userId: '',
  confirmStatus: '',
  salaryMonth: '',
  caseNo: ''
})

const form = reactive({
  id: null,
  paymentId: null,
  userId: null,
  commissionRate: 0.05,
  commissionAmount: 0,
  commissionType: '催收提成',
  remark: ''
})

const rules = {
  paymentId: [{ required: true, message: '请选择回款记录', trigger: 'change' }],
  userId: [{ required: true, message: '请选择催收员', trigger: 'change' }],
  commissionRate: [{ required: true, message: '请输入提成比例', trigger: 'blur' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑提成' : '新增提成')

const formatMoney = (val) => {
  if (!val && val !== 0) return '-'
  return '¥' + Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

const formatDateTime = (val) => {
  if (!val) return '-'
  return val.replace('T', ' ').substring(0, 16)
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/finance/expense/commission/list',
      method: 'get',
      params: queryParams
    })
    if (res.code === 0) {
      commissionList.value = res.data.list
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchStats = async () => {
  try {
    const res = await request({
      url: '/finance/expense/commission/stats',
      method: 'get',
      params: queryParams
    })
    if (res.code === 0) {
      stats.value = res.data
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchCollectors = async () => {
  try {
    const res = await request({
      url: '/finance/expense/collectors',
      method: 'get'
    })
    if (res.code === 0) {
      collectorList.value = res.data
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchPayments = async () => {
  try {
    const res = await request({
      url: '/payment/list',
      method: 'get',
      params: { page: 1, perPage: 500 }
    })
    if (res.code === 0) {
      paymentList.value = res.data.list
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
  fetchStats()
}

const handleReset = () => {
  queryParams.userId = ''
  queryParams.confirmStatus = ''
  queryParams.salaryMonth = ''
  queryParams.caseNo = ''
  handleSearch()
}

const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.id)
}

const openCreateDialog = () => {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    paymentId: null,
    userId: null,
    commissionRate: 0.05,
    commissionAmount: 0,
    commissionType: '催收提成',
    remark: ''
  })
  selectedPayment.value = null
  dialogVisible.value = true
}

const openEditDialog = async (row) => {
  isEdit.value = true
  try {
    const res = await request({
      url: `/finance/expense/commission/${row.id}`,
      method: 'get'
    })
    if (res.code === 0) {
      Object.assign(form, {
        id: res.data.id,
        paymentId: res.data.paymentId,
        userId: res.data.userId,
        commissionRate: res.data.commissionRate,
        commissionAmount: res.data.commissionAmount,
        commissionType: res.data.commissionType,
        remark: res.data.remark
      })
      selectedPayment.value = res.data.paymentDetail
      dialogVisible.value = true
    }
  } catch (e) {
    console.error(e)
  }
}

const onPaymentChange = (val) => {
  selectedPayment.value = paymentList.value.find(p => p.id === val)
  if (selectedPayment.value) {
    form.userId = selectedPayment.value.collectorId
    calculateCommission()
  }
}

const calculateCommission = () => {
  if (selectedPayment.value && form.commissionRate) {
    form.commissionAmount = Number(selectedPayment.value.paymentAmount) * form.commissionRate
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const url = isEdit.value ? `/finance/expense/commission/${form.id}` : '/finance/expense/commission/create'
    const method = isEdit.value ? 'put' : 'post'
    
    const res = await request({
      url,
      method,
      data: form
    })
    
    if (res.code === 0) {
      ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
      dialogVisible.value = false
      fetchData()
      fetchStats()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const handleConfirm = async (row) => {
  try {
    await ElMessageBox.confirm('确定要确认该提成吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const res = await request({
      url: `/finance/expense/commission/${row.id}/confirm`,
      method: 'post'
    })
    
    if (res.code === 0) {
      ElMessage.success('确认成功')
      fetchData()
      fetchStats()
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

const handleBatchConfirm = async () => {
  try {
    await ElMessageBox.confirm(`确定要批量确认选中的 ${selectedIds.value.length} 条提成吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const res = await request({
      url: '/finance/expense/commission/batch-confirm',
      method: 'post',
      data: { ids: selectedIds.value }
    })
    
    if (res.code === 0) {
      ElMessage.success(res.message)
      fetchData()
      fetchStats()
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该提成记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const res = await request({
      url: `/finance/expense/commission/${row.id}`,
      method: 'delete'
    })
    
    if (res.code === 0) {
      ElMessage.success('删除成功')
      fetchData()
      fetchStats()
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

onMounted(() => {
  fetchData()
  fetchStats()
  fetchCollectors()
  fetchPayments()
})
</script>

<style scoped>
.commission-page {
  padding: 20px;
}

.stat-card {
  background: #fff;
  margin-bottom: 20px;
}

.stat-card.success {
  border-left: 4px solid #67c23a;
}

.stat-card.warning {
  border-left: 4px solid #e6a23c;
}

.stat-card.info {
  border-left: 4px solid #409eff;
}

.stat-item {
  text-align: center;
  padding: 10px 0;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.table-card {
  background: #fff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.filter-section {
  margin-bottom: 16px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
}

.pagination-wrapper {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}

.amount-text {
  color: #67c23a;
  font-weight: 600;
}
</style>
