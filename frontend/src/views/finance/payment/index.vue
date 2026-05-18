<template>
  <div class="payment-verify-page">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card class="stat-card warning">
          <div class="stat-item">
            <div class="stat-label">待确认还款</div>
            <div class="stat-value">{{ stats.pendingCount }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-label">待确认金额</div>
            <div class="stat-value">{{ formatMoney(stats.pendingAmount) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card info">
          <div class="stat-item">
            <div class="stat-label">今日待确认</div>
            <div class="stat-value">{{ stats.todayCount }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>待确认还款列表</span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="handleBatchVerify" :disabled="selectedIds.length === 0">
              批量确认
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="还款类型">
            <el-select v-model="queryParams.paymentType" placeholder="全部" clearable style="width: 120px">
              <el-option label="催收还款" value="催收还款" />
              <el-option label="法院划款" value="法院划款" />
            </el-select>
          </el-form-item>
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 150px" />
          </el-form-item>
          <el-form-item label="催收员">
            <el-select v-model="queryParams.collectorId" placeholder="全部" clearable filterable style="width: 120px">
              <el-option v-for="item in collectorList" :key="item.id" :label="item.realName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="登记日期">
            <el-date-picker v-model="queryParams.dateRange" type="daterange" range-separator="至" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" style="width: 240px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="paymentList" v-loading="loading" border stripe @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="paymentNo" label="还款单号" width="180" />
        <el-table-column prop="paymentDate" label="还款日期" width="110" />
        <el-table-column prop="caseNo" label="案件编号" width="150" />
        <el-table-column prop="debtorName" label="客户姓名" width="100" />
        <el-table-column prop="paymentType" label="还款类型" width="100" />
        <el-table-column label="还款金额" width="120" align="right">
          <template #default="{ row }">
            <span style="color: #409eff; font-weight: bold;">{{ formatMoney(row.paymentAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="凭证" width="80">
          <template #default="{ row }">
            <el-button v-if="row.paymentVoucher" type="primary" link size="small" @click="previewVoucher(row.paymentVoucher)">查看</el-button>
            <span v-else style="color: #909399;">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="collectorName" label="催收员" width="90" />
        <el-table-column prop="createdAt" label="登记时间" width="160" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleVerify(row)">查看</el-button>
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
        @current-change="fetchData"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </el-card>
    
    <el-dialog v-model="verifyDialogVisible" title="还款详情" width="600px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="还款单号">{{ currentPayment?.paymentNo }}</el-descriptions-item>
        <el-descriptions-item label="案件编号">{{ currentPayment?.caseNo }}</el-descriptions-item>
        <el-descriptions-item label="客户姓名">{{ currentPayment?.debtorName }}</el-descriptions-item>
        <el-descriptions-item label="还款类型">{{ currentPayment?.paymentType }}</el-descriptions-item>
        <el-descriptions-item label="还款日期">{{ currentPayment?.paymentDate }}</el-descriptions-item>
        <el-descriptions-item label="还款方式">{{ currentPayment?.paymentMethod || '-' }}</el-descriptions-item>
        <el-descriptions-item label="还款账户">{{ currentPayment?.paymentAccount || '-' }}</el-descriptions-item>
        <el-descriptions-item label="催收员">{{ currentPayment?.collectorName }}</el-descriptions-item>
      </el-descriptions>
      
      <el-divider content-position="left">金额明细</el-divider>
      
      <el-row :gutter="20" style="margin-bottom: 16px;">
        <el-col :span="6">
          <el-card shadow="never" style="text-align: center;">
            <div style="color: #909399; font-size: 12px;">还款总额</div>
            <div style="font-size: 20px; font-weight: bold; color: #409eff;">{{ formatMoney(currentPayment?.paymentAmount) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="never" style="text-align: center;">
            <div style="color: #909399; font-size: 12px;">本金</div>
            <div style="font-size: 20px; font-weight: bold; color: #67c23a;">{{ formatMoney(currentPayment?.principalAmount) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="never" style="text-align: center;">
            <div style="color: #909399; font-size: 12px;">利息</div>
            <div style="font-size: 20px; font-weight: bold; color: #e6a23c;">{{ formatMoney(currentPayment?.interestAmount) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="never" style="text-align: center;">
            <div style="color: #909399; font-size: 12px;">罚息</div>
            <div style="font-size: 20px; font-weight: bold; color: #f56c6c;">{{ formatMoney(currentPayment?.penaltyAmount) }}</div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-row :gutter="20" style="margin-bottom: 16px;">
        <el-col :span="12">
          <el-card shadow="never" style="text-align: center;">
            <div style="color: #909399; font-size: 12px;">诉讼费</div>
            <div style="font-size: 18px; font-weight: bold;">{{ formatMoney(currentPayment?.lawsuitFee) }}</div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card shadow="never" style="text-align: center;">
            <div style="color: #909399; font-size: 12px;">其他费用</div>
            <div style="font-size: 18px; font-weight: bold;">{{ formatMoney(currentPayment?.otherFee) }}</div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-divider content-position="left">确认入账</el-divider>
      
      <el-form :model="verifyForm" label-width="80px">
        <el-form-item label="确认备注">
          <el-input v-model="verifyForm.remark" type="textarea" :rows="3" placeholder="请输入确认备注（可选）" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="verifyDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitVerify" :loading="verifyLoading">确认入账</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const paymentList = ref([])
const total = ref(0)
const selectedIds = ref([])

const stats = ref({
  pendingCount: 0,
  pendingAmount: 0,
  todayCount: 0
})

const queryParams = reactive({
  paymentType: '',
  caseNo: '',
  collectorId: '',
  dateRange: [],
  page: 1,
  perPage: 20
})

const collectorList = ref([])

const verifyDialogVisible = ref(false)
const verifyLoading = ref(false)
const currentPayment = ref(null)
const verifyForm = reactive({
  remark: ''
})

const formatMoney = (value) => {
  if (!value && value !== 0) return '0.00'
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: queryParams.page,
      perPage: queryParams.perPage,
      verifyStatus: 0,
      paymentType: queryParams.paymentType,
      caseNo: queryParams.caseNo,
      collectorId: queryParams.collectorId
    }
    if (queryParams.dateRange && queryParams.dateRange.length === 2) {
      params.startDate = queryParams.dateRange[0]
      params.endDate = queryParams.dateRange[1]
    }
    
    const res = await request({
      url: '/finance/payment/list',
      method: 'get',
      params
    })
    paymentList.value = res.data?.list || []
    total.value = res.data?.total || 0
    stats.value = res.data?.stats || stats.value
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchCollectorList = async () => {
  try {
    const res = await request({
      url: '/user/list',
      method: 'get',
      params: { pageSize: 1000 }
    })
    collectorList.value = res.data?.list || res.data || []
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.paymentType = ''
  queryParams.caseNo = ''
  queryParams.collectorId = ''
  queryParams.dateRange = []
  queryParams.page = 1
  fetchData()
}

const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.id)
}

const previewVoucher = (url) => {
  if (url) {
    window.open(url, '_blank')
  }
}

const handleVerify = (row) => {
  currentPayment.value = row
  verifyForm.remark = ''
  verifyDialogVisible.value = true
}

const submitVerify = async () => {
  verifyLoading.value = true
  try {
    await request({
      url: `/case/payment/${currentPayment.value.id}/verify`,
      method: 'post',
      data: { remark: verifyForm.remark }
    })
    ElMessage.success('还款确认成功')
    verifyDialogVisible.value = false
    fetchData()
  } catch (e) {
    console.error(e)
    ElMessage.error('确认失败')
  } finally {
    verifyLoading.value = false
  }
}

const handleBatchVerify = async () => {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请选择要确认的还款记录')
    return
  }
  
  try {
    await ElMessageBox.confirm(`确定要批量确认 ${selectedIds.value.length} 条还款记录吗？`, '批量确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request({
      url: '/finance/payment/batch-verify',
      method: 'post',
      data: { ids: selectedIds.value }
    })
    ElMessage.success('批量确认成功')
    selectedIds.value = []
    fetchData()
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
      ElMessage.error('批量确认失败')
    }
  }
}

onMounted(() => {
  fetchData()
  fetchCollectorList()
})
</script>

<style scoped>
.payment-verify-page {
  padding: 20px;
}

.stat-card {
  margin-bottom: 20px;
}

.stat-card :deep(.el-card__body) {
  padding: 20px;
}

.stat-item {
  text-align: center;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-card.success .stat-value {
  color: #67c23a;
}

.stat-card.warning .stat-value {
  color: #e6a23c;
}

.stat-card.info .stat-value {
  color: #409eff;
}

.table-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 16px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
</style>
