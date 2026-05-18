<template>
  <div class="salary-page">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-label">本月工资总额</div>
            <div class="stat-value">{{ formatMoney(stats.monthTotal) }}</div>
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
            <div class="stat-label">人员数量</div>
            <div class="stat-value">{{ stats.userCount }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>工资表</span>
          <div class="header-actions">
            <el-date-picker v-model="salaryMonth" type="month" placeholder="选择月份" value-format="YYYY-MM" style="width: 120px" @change="handleMonthChange" />
            <el-button type="primary" size="small" @click="handleCalculate" :loading="calcLoading">
              <el-icon><Odometer /></el-icon>核算工资
            </el-button>
            <el-button type="success" size="small" @click="handlePush" :disabled="selectedIds.length === 0">
              <el-icon><Promotion /></el-icon>推送确认
            </el-button>
            <el-button type="info" size="small" @click="handleExport">
              <el-icon><Download /></el-icon>导出
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="人员">
            <el-select v-model="queryParams.userId" placeholder="全部" clearable filterable style="width: 150px">
              <el-option v-for="item in userList" :key="item.id" :label="item.realName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="确认状态">
            <el-select v-model="queryParams.confirmStatus" placeholder="全部" clearable style="width: 120px">
              <el-option label="待确认" :value="0" />
              <el-option label="已确认" :value="1" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="salaryList" v-loading="loading" border stripe @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="userName" label="姓名" width="100" />
        <el-table-column prop="deptName" label="部门" width="120" />
        <el-table-column label="基本工资" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.baseSalary) }}
          </template>
        </el-table-column>
        <el-table-column label="绩效工资" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.performanceSalary) }}
          </template>
        </el-table-column>
        <el-table-column label="提成金额" width="100" align="right">
          <template #default="{ row }">
            <span style="color: #67c23a;">{{ formatMoney(row.commissionAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="加班费" width="100" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.overtimePay) }}
          </template>
        </el-table-column>
        <el-table-column label="扣款" width="100" align="right">
          <template #default="{ row }">
            <span style="color: #f56c6c;">-{{ formatMoney(row.deduction) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="应发工资" width="120" align="right">
          <template #default="{ row }">
            <span style="color: #409eff; font-weight: bold;">{{ formatMoney(row.totalSalary) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag v-if="row.confirmStatus === 0" type="warning" size="small">待确认</el-tag>
            <el-tag v-else type="success" size="small">已确认</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">详情</el-button>
            <el-button v-if="row.confirmStatus === 0" type="success" link size="small" @click="handlePushOne(row)">推送</el-button>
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
    
    <el-dialog v-model="detailDialogVisible" title="工资详情" width="700px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="姓名">{{ currentSalary?.userName }}</el-descriptions-item>
        <el-descriptions-item label="部门">{{ currentSalary?.deptName }}</el-descriptions-item>
        <el-descriptions-item label="工资月份">{{ currentSalary?.salaryMonth }}</el-descriptions-item>
        <el-descriptions-item label="基本工资">{{ formatMoney(currentSalary?.baseSalary) }}</el-descriptions-item>
        <el-descriptions-item label="绩效工资">{{ formatMoney(currentSalary?.performanceSalary) }}</el-descriptions-item>
        <el-descriptions-item label="提成金额">
          <span style="color: #67c23a;">{{ formatMoney(currentSalary?.commissionAmount) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="加班费">{{ formatMoney(currentSalary?.overtimePay) }}</el-descriptions-item>
        <el-descriptions-item label="扣款">
          <span style="color: #f56c6c;">-{{ formatMoney(currentSalary?.deduction) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="应发工资" :span="2">
          <span style="color: #409eff; font-weight: bold; font-size: 18px;">{{ formatMoney(currentSalary?.totalSalary) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="确认状态">
          <el-tag v-if="currentSalary?.confirmStatus === 0" type="warning" size="small">待确认</el-tag>
          <el-tag v-else type="success" size="small">已确认</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="确认时间">{{ currentSalary?.confirmTime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentSalary?.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
      
      <div v-if="currentSalary?.commissionList && currentSalary.commissionList.length > 0" style="margin-top: 20px;">
        <div style="margin-bottom: 12px; font-weight: bold;">提成明细：</div>
        <el-table :data="currentSalary.commissionList" size="small" border>
          <el-table-column prop="paymentNo" label="还款单号" width="180" />
          <el-table-column prop="caseNo" label="案件编号" width="150" />
          <el-table-column label="还款金额" width="120" align="right">
            <template #default="{ row }">
              {{ formatMoney(row.paymentAmount) }}
            </template>
          </el-table-column>
          <el-table-column label="提成比例" width="100" align="right">
            <template #default="{ row }">
              {{ row.commissionRate }}%
            </template>
          </el-table-column>
          <el-table-column label="提成金额" width="120" align="right">
            <template #default="{ row }">
              <span style="color: #67c23a;">{{ formatMoney(row.commissionAmount) }}</span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Odometer, Promotion, Download } from '@element-plus/icons-vue'
import request from '@/utils/request'

const loading = ref(false)
const calcLoading = ref(false)
const salaryList = ref([])
const total = ref(0)
const selectedIds = ref([])

const salaryMonth = ref(new Date().toISOString().slice(0, 7))

const stats = ref({
  monthTotal: 0,
  confirmedAmount: 0,
  pendingAmount: 0,
  userCount: 0
})

const queryParams = reactive({
  userId: '',
  confirmStatus: '',
  page: 1,
  perPage: 20
})

const userList = ref([])

const detailDialogVisible = ref(false)
const currentSalary = ref(null)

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
      salaryMonth: salaryMonth.value,
      userId: queryParams.userId,
      confirmStatus: queryParams.confirmStatus
    }
    
    const res = await request({
      url: '/finance/salary/list',
      method: 'get',
      params
    })
    salaryList.value = res.data?.list || []
    total.value = res.data?.total || 0
    stats.value = res.data?.stats || stats.value
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchUserList = async () => {
  try {
    const res = await request({
      url: '/user/list',
      method: 'get',
      params: { pageSize: 1000 }
    })
    userList.value = res.data?.list || res.data || []
  } catch (e) {
    console.error(e)
  }
}

const handleMonthChange = () => {
  queryParams.page = 1
  fetchData()
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.userId = ''
  queryParams.confirmStatus = ''
  queryParams.page = 1
  fetchData()
}

const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.id)
}

const handleCalculate = async () => {
  try {
    await ElMessageBox.confirm(`确定要核算 ${salaryMonth.value} 的工资吗？`, '核算工资', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    calcLoading.value = true
    const res = await request({
      url: '/finance/salary/calculate',
      method: 'post',
      data: { salaryMonth: salaryMonth.value }
    })
    ElMessage.success(res.message || '核算完成')
    fetchData()
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
      ElMessage.error('核算失败')
    }
  } finally {
    calcLoading.value = false
  }
}

const handlePush = async () => {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请选择要推送的工资记录')
    return
  }
  
  try {
    await ElMessageBox.confirm(`确定要推送 ${selectedIds.value.length} 条工资记录吗？`, '推送确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request({
      url: '/finance/salary/push',
      method: 'post',
      data: { ids: selectedIds.value }
    })
    ElMessage.success('推送成功，请通知人员确认')
    selectedIds.value = []
    fetchData()
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
      ElMessage.error('推送失败')
    }
  }
}

const handlePushOne = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要推送 ${row.userName} 的工资吗？`, '推送确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request({
      url: '/finance/salary/push',
      method: 'post',
      data: { ids: [row.id] }
    })
    ElMessage.success('推送成功')
    fetchData()
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
      ElMessage.error('推送失败')
    }
  }
}

const handleDetail = async (row) => {
  try {
    const res = await request({
      url: `/finance/salary/${row.id}`,
      method: 'get'
    })
    currentSalary.value = res.data
    detailDialogVisible.value = true
  } catch (e) {
    console.error(e)
    ElMessage.error('获取详情失败')
  }
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

onMounted(() => {
  fetchData()
  fetchUserList()
})
</script>

<style scoped>
.salary-page {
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
  gap: 8px;
}
</style>
