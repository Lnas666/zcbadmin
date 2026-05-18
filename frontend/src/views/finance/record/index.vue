<template>
  <div class="payment-record-page">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-label">累计还款</div>
            <div class="stat-value">{{ stats.totalCount }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card success">
          <div class="stat-item">
            <div class="stat-label">累计金额</div>
            <div class="stat-value">{{ formatMoney(stats.totalAmount) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card info">
          <div class="stat-item">
            <div class="stat-label">本月还款</div>
            <div class="stat-value">{{ formatMoney(stats.monthAmount) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card warning">
          <div class="stat-item">
            <div class="stat-label">今日还款</div>
            <div class="stat-value">{{ formatMoney(stats.todayAmount) }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>还款记录</span>
          <div class="header-actions">
            <el-button type="success" size="small" @click="handleExport">
              <el-icon><Download /></el-icon>导出
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="项目">
            <el-select v-model="queryParams.projectId" placeholder="全部" clearable filterable style="width: 150px">
              <el-option v-for="item in projectList" :key="item.id" :label="item.projectName" :value="item.id" />
            </el-select>
          </el-form-item>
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
          <el-form-item label="还款日期">
            <el-date-picker v-model="queryParams.dateRange" type="daterange" range-separator="至" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" style="width: 240px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="paymentList" v-loading="loading" border stripe>
        <el-table-column prop="paymentNo" label="还款单号" width="180" />
        <el-table-column prop="paymentDate" label="还款日期" width="110" />
        <el-table-column prop="projectName" label="项目" width="120" show-overflow-tooltip />
        <el-table-column prop="caseNo" label="案件编号" width="150" />
        <el-table-column prop="debtorName" label="客户姓名" width="100" />
        <el-table-column prop="paymentType" label="还款类型" width="100" />
        <el-table-column label="还款金额" width="120" align="right">
          <template #default="{ row }">
            <span style="color: #409eff; font-weight: bold;">{{ formatMoney(row.paymentAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="本金" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.principalAmount) }}
          </template>
        </el-table-column>
        <el-table-column label="利息" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.interestAmount) }}
          </template>
        </el-table-column>
        <el-table-column label="违约金" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.penaltyAmount) }}
          </template>
        </el-table-column>
        <el-table-column prop="collectorName" label="催收员" width="90" />
        <el-table-column prop="verifyUserName" label="确认人" width="90" />
        <el-table-column prop="verifyTime" label="确认时间" width="160" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">详情</el-button>
            <el-button type="success" link size="small" @click="handleCommission(row)">提成</el-button>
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
    
    <el-dialog v-model="detailDialogVisible" title="还款详情" width="650px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="还款单号">{{ currentPayment?.paymentNo }}</el-descriptions-item>
        <el-descriptions-item label="案件编号">{{ currentPayment?.caseNo }}</el-descriptions-item>
        <el-descriptions-item label="客户姓名">{{ currentPayment?.debtorName }}</el-descriptions-item>
        <el-descriptions-item label="还款日期">{{ currentPayment?.paymentDate }}</el-descriptions-item>
        <el-descriptions-item label="还款类型">{{ currentPayment?.paymentType }}</el-descriptions-item>
        <el-descriptions-item label="还款方式">{{ currentPayment?.paymentMethod }}</el-descriptions-item>
        <el-descriptions-item label="还款金额">
          <span style="color: #409eff; font-weight: bold;">{{ formatMoney(currentPayment?.paymentAmount) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="抵扣本金">{{ formatMoney(currentPayment?.principalAmount) }}</el-descriptions-item>
        <el-descriptions-item label="抵扣利息">{{ formatMoney(currentPayment?.interestAmount) }}</el-descriptions-item>
        <el-descriptions-item label="抵扣违约金">{{ formatMoney(currentPayment?.penaltyAmount) }}</el-descriptions-item>
        <el-descriptions-item label="诉讼费">{{ formatMoney(currentPayment?.lawsuitFee) }}</el-descriptions-item>
        <el-descriptions-item label="催收员">{{ currentPayment?.collectorName }}</el-descriptions-item>
        <el-descriptions-item label="确认人">{{ currentPayment?.verifyUserName }}</el-descriptions-item>
        <el-descriptions-item label="确认时间">{{ currentPayment?.verifyTime }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentPayment?.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
      <div v-if="currentPayment?.paymentVoucher" style="margin-top: 16px;">
        <div style="margin-bottom: 8px; font-weight: bold;">还款凭证：</div>
        <el-image :src="currentPayment?.paymentVoucher" :preview-src-list="[currentPayment?.paymentVoucher]" style="max-width: 300px; max-height: 200px;" fit="contain" />
      </div>
    </el-dialog>
    
    <el-dialog v-model="commissionDialogVisible" title="提成分配" width="650px">
      <div style="margin-bottom: 16px;">
        <span>还款金额：<strong style="color: #409eff;">{{ formatMoney(currentPayment?.paymentAmount) }}</strong></span>
        <span style="margin-left: 24px;">还款单号：{{ currentPayment?.paymentNo }}</span>
      </div>
      <el-table :data="commissionList" size="small" border>
        <el-table-column label="人员" width="150">
          <template #default="{ row }">
            <el-select v-model="row.userId" placeholder="选择人员" style="width: 100%" filterable>
              <el-option v-for="user in commissionUserList" :key="user.id" :label="user.realName" :value="user.id" />
            </el-select>
          </template>
        </el-table-column>
        <el-table-column label="提成比例(%)" width="150">
          <template #default="{ row }">
            <el-input-number v-model="row.commissionRate" :min="0" :max="100" :precision="2" :controls="false" style="width: 100%" @change="calculateCommissionAmount(row)" />
          </template>
        </el-table-column>
        <el-table-column label="提成金额">
          <template #default="{ row }">
            <span style="color: #67c23a; font-weight: bold;">{{ formatMoney(row.commissionAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ $index }">
            <el-button type="danger" link size="small" @click="removeCommissionRow($index)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 12px;">
        <el-button type="primary" plain size="small" @click="addCommissionRow">添加人员</el-button>
        <span style="margin-left: 16px; color: #909399;">合计比例：{{ totalCommissionRate }}%</span>
      </div>
      <template #footer>
        <el-button @click="commissionDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCommission" :loading="commissionLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import request from '@/utils/request'

const loading = ref(false)
const paymentList = ref([])
const total = ref(0)

const stats = ref({
  totalCount: 0,
  totalAmount: 0,
  monthAmount: 0,
  todayAmount: 0
})

const queryParams = reactive({
  projectId: '',
  paymentType: '',
  caseNo: '',
  collectorId: '',
  dateRange: [],
  page: 1,
  perPage: 20
})

const projectList = ref([])
const collectorList = ref([])

const detailDialogVisible = ref(false)
const currentPayment = ref(null)

const commissionDialogVisible = ref(false)
const commissionLoading = ref(false)
const commissionList = ref([])
const commissionUserList = ref([])

const totalCommissionRate = computed(() => {
  return commissionList.value.reduce((sum, item) => sum + (item.commissionRate || 0), 0).toFixed(2)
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
      verifyStatus: 1,
      paymentType: queryParams.paymentType,
      caseNo: queryParams.caseNo,
      collectorId: queryParams.collectorId,
      projectId: queryParams.projectId
    }
    if (queryParams.dateRange && queryParams.dateRange.length === 2) {
      params.startDate = queryParams.dateRange[0]
      params.endDate = queryParams.dateRange[1]
    }
    
    const res = await request({
      url: '/finance/payment/record',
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

const fetchProjectList = async () => {
  try {
    const res = await request({
      url: '/project/list',
      method: 'get',
      params: { pageSize: 1000 }
    })
    projectList.value = res.data?.list || res.data || []
  } catch (e) {
    console.error(e)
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
  queryParams.projectId = ''
  queryParams.paymentType = ''
  queryParams.caseNo = ''
  queryParams.collectorId = ''
  queryParams.dateRange = []
  queryParams.page = 1
  fetchData()
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

const handleDetail = (row) => {
  currentPayment.value = row
  detailDialogVisible.value = true
}

const handleCommission = async (row) => {
  currentPayment.value = row
  commissionList.value = []
  
  try {
    const res = await request({
      url: '/system/user/list',
      method: 'get',
      params: { pageSize: 1000 }
    })
    commissionUserList.value = res.data?.list || res.data || []
  } catch (e) {
    console.error(e)
  }
  
  try {
    const res = await request({
      url: `/case/payment/${row.id}/commissions`,
      method: 'get'
    })
    if (res.data && res.data.length > 0) {
      commissionList.value = res.data.map(item => ({
        userId: item.userId,
        userName: item.userName,
        commissionRate: parseFloat(item.commissionRate),
        commissionAmount: parseFloat(item.commissionAmount)
      }))
    }
  } catch (e) {
    console.error(e)
  }
  
  commissionDialogVisible.value = true
}

const addCommissionRow = () => {
  commissionList.value.push({
    userId: null,
    commissionRate: 0,
    commissionAmount: 0
  })
}

const removeCommissionRow = (index) => {
  commissionList.value.splice(index, 1)
}

const calculateCommissionAmount = (row) => {
  if (currentPayment.value && row.commissionRate) {
    row.commissionAmount = (parseFloat(currentPayment.value.paymentAmount) * row.commissionRate / 100).toFixed(2)
  } else {
    row.commissionAmount = 0
  }
}

const submitCommission = async () => {
  if (commissionList.value.length === 0) {
    ElMessage.warning('请添加提成分配人员')
    return
  }
  
  const validList = commissionList.value.filter(item => item.userId && item.commissionRate > 0)
  if (validList.length === 0) {
    ElMessage.warning('请选择人员并设置提成比例')
    return
  }
  
  commissionLoading.value = true
  try {
    await request({
      url: `/case/payment/${currentPayment.value.id}/commission`,
      method: 'post',
      data: { commissionList: validList }
    })
    ElMessage.success('提成分配成功')
    commissionDialogVisible.value = false
    fetchData()
  } catch (e) {
    console.error(e)
    ElMessage.error('提成分配失败')
  } finally {
    commissionLoading.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchProjectList()
  fetchCollectorList()
})
</script>

<style scoped>
.payment-record-page {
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
