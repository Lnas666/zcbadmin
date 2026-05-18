<template>
  <div class="finance-report">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>财务报表</span>
        </div>
      </template>
      
      <el-form :inline="true" :model="queryParams" class="search-form">
        <el-form-item label="项目">
          <el-select v-model="queryParams.projectId" placeholder="全部" clearable style="width: 200px">
            <el-option v-for="p in projectList" :key="p.id" :label="p.projectName" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="queryParams.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 260px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button type="success" @click="handleExport">导出</el-button>
        </el-form-item>
      </el-form>
      
      <el-row :gutter="20" class="stat-cards">
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-title">回款总额</div>
            <div class="stat-value">{{ formatMoney(statData.totalAmount) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-title">回款笔数</div>
            <div class="stat-value">{{ statData.totalCount }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-title">本月回款</div>
            <div class="stat-value">{{ formatMoney(statData.monthAmount) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-title">今日回款</div>
            <div class="stat-value">{{ formatMoney(statData.todayAmount) }}</div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-table :data="reportList" v-loading="loading" border stripe style="margin-top: 20px">
        <el-table-column prop="paymentDate" label="回款日期" width="120" />
        <el-table-column prop="projectName" label="项目" width="150" />
        <el-table-column prop="caseNo" label="案件编号" width="150" />
        <el-table-column prop="debtorName" label="债务人" width="100" />
        <el-table-column prop="amount" label="回款金额" width="120" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="paymentType" label="回款方式" width="100" />
        <el-table-column prop="collectorName" label="催收员" width="100" />
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '@/utils/request'

const loading = ref(false)
const reportList = ref([])
const total = ref(0)
const projectList = ref([])

const queryParams = reactive({
  page: 1,
  perPage: 20,
  projectId: null,
  dateRange: []
})

const statData = reactive({
  totalAmount: 0,
  totalCount: 0,
  monthAmount: 0,
  todayAmount: 0
})

const formatMoney = (value) => {
  if (!value && value !== 0) return '¥0.00'
  return '¥' + Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const fetchProjects = async () => {
  try {
    const res = await request({ url: '/project/list', method: 'get', params: { perPage: 1000 } })
    if (res.code === 0) {
      projectList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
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
    
    const res = await request({ url: '/payment/report', method: 'get', params })
    if (res.code === 0) {
      reportList.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchStatData = async () => {
  try {
    const res = await request({ url: '/payment/stat', method: 'get' })
    if (res.code === 0) {
      Object.assign(statData, res.data)
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
  fetchStatData()
}

const handleReset = () => {
  queryParams.projectId = null
  queryParams.dateRange = []
  handleSearch()
}

const handleExport = () => {
  alert('导出功能开发中')
}

onMounted(() => {
  fetchProjects()
  fetchData()
  fetchStatData()
})
</script>

<style scoped>
.finance-report {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 0;
}

.stat-cards {
  margin-top: 20px;
}

.stat-card {
  text-align: center;
}

.stat-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
}

.el-pagination {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
