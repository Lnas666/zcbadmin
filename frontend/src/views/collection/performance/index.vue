<template>
  <div class="performance-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>催收员业绩报表</span>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true">
          <el-form-item label="统计周期">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="-"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              @change="fetchData"
            />
          </el-form-item>
          <el-form-item label="部门">
            <el-select v-model="deptId" placeholder="全部" clearable @change="fetchData">
              <el-option v-for="item in deptList" :key="item.id" :label="item.deptName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="fetchData">
              <el-icon><Search /></el-icon>
              查询
            </el-button>
            <el-button @click="exportReport">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <div class="summary-section">
        <el-row :gutter="20">
          <el-col :span="4">
            <div class="summary-item">
              <div class="summary-value">{{ totalStats.totalCases }}</div>
              <div class="summary-label">总案件数</div>
            </div>
          </el-col>
          <el-col :span="4">
            <div class="summary-item">
              <div class="summary-value">{{ totalStats.totalFollows }}</div>
              <div class="summary-label">总跟进次数</div>
            </div>
          </el-col>
          <el-col :span="4">
            <div class="summary-item success">
              <div class="summary-value">{{ formatMoney(totalStats.totalPayment) }}</div>
              <div class="summary-label">总回款金额</div>
            </div>
          </el-col>
          <el-col :span="4">
            <div class="summary-item warning">
              <div class="summary-value">{{ formatMoney(totalStats.totalPromise) }}</div>
              <div class="summary-label">总承诺金额</div>
            </div>
          </el-col>
          <el-col :span="4">
            <div class="summary-item info">
              <div class="summary-value">{{ totalStats.totalSettle }}</div>
              <div class="summary-label">总结案数</div>
            </div>
          </el-col>
          <el-col :span="4">
            <div class="summary-item">
              <div class="summary-value">{{ totalStats.totalPayment > 0 ? Math.round(totalStats.totalPayment / totalStats.totalCases) : 0 }}</div>
              <div class="summary-label">人均回款</div>
            </div>
          </el-col>
        </el-row>
      </div>
      
      <el-table :data="performanceList" v-loading="loading" border stripe>
        <el-table-column type="index" label="排名" width="60" align="center" />
        <el-table-column prop="userName" label="催收员" width="100" />
        <el-table-column prop="deptName" label="部门" width="120" show-overflow-tooltip />
        <el-table-column prop="caseCount" label="在手案件" width="80" align="center" />
        <el-table-column prop="followCount" label="跟进次数" width="90" align="center" />
        <el-table-column prop="paymentAmount" label="回款金额" width="120" align="right">
          <template #default="{ row }">
            <span class="amount-success">{{ formatMoney(row.paymentAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="promiseAmount" label="承诺金额" width="120" align="right">
          <template #default="{ row }">
            <span class="amount-warning">{{ formatMoney(row.promiseAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="settleCount" label="结案数" width="80" align="center" />
        <el-table-column prop="avgFollowPerCase" label="案均跟进" width="90" align="center">
          <template #default="{ row }">
            {{ row.avgFollowPerCase }}次
          </template>
        </el-table-column>
        <el-table-column label="回款率" width="100" align="center">
          <template #default="{ row }">
            <el-progress 
              :percentage="getPaymentRate(row)" 
              :stroke-width="8"
              :color="getProgressColor(getPaymentRate(row))"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="showDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog v-model="detailVisible" :title="`${currentUser}业绩详情`" width="900px">
      <el-row :gutter="20">
        <el-col :span="16">
          <div class="chart-container" ref="trendChart"></div>
        </el-col>
        <el-col :span="8">
          <div class="detail-stats">
            <div class="stat-item">
              <span class="label">在手案件</span>
              <span class="value">{{ detailData.caseCount }}</span>
            </div>
            <div class="stat-item">
              <span class="label">跟进次数</span>
              <span class="value">{{ detailData.followCount }}</span>
            </div>
            <div class="stat-item">
              <span class="label">回款金额</span>
              <span class="value success">{{ formatMoney(detailData.paymentAmount) }}</span>
            </div>
            <div class="stat-item">
              <span class="label">承诺金额</span>
              <span class="value warning">{{ formatMoney(detailData.promiseAmount) }}</span>
            </div>
            <div class="stat-item">
              <span class="label">结案数</span>
              <span class="value">{{ detailData.settleCount }}</span>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { Search, Download } from '@element-plus/icons-vue'
import request from '@/utils/request'
import * as echarts from 'echarts'

const loading = ref(false)
const dateRange = ref([])
const deptId = ref('')
const deptList = ref([])
const performanceList = ref([])
const totalStats = ref({
  totalCases: 0,
  totalFollows: 0,
  totalPayment: 0,
  totalPromise: 0,
  totalSettle: 0
})

const detailVisible = ref(false)
const currentUser = ref('')
const detailData = ref({})
const trendChart = ref(null)
let trendChartInstance = null

const formatMoney = (value) => {
  if (!value) return '0'
  if (value >= 10000) {
    return (value / 10000).toFixed(2) + '万'
  }
  return Number(value).toLocaleString('zh-CN')
}

const getPaymentRate = (row) => {
  if (!row.caseCount || row.caseCount === 0) return 0
  return Math.min(100, Math.round(row.paymentAmount / (row.caseCount * 1000) * 100))
}

const getProgressColor = (percentage) => {
  if (percentage >= 80) return '#67C23A'
  if (percentage >= 50) return '#E6A23C'
  return '#F56C6C'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {}
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    if (deptId.value) {
      params.deptId = deptId.value
    }
    
    const res = await request({ url: '/case/performance/report', method: 'get', params })
    if (res.code === 0) {
      performanceList.value = res.data.list || []
      totalStats.value = res.data.total || {}
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchDeptList = async () => {
  try {
    const res = await request({ url: '/dept/list', method: 'get' })
    if (res.code === 0) {
      deptList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const showDetail = async (row) => {
  currentUser.value = row.userName
  detailData.value = row
  detailVisible.value = true
  
  await nextTick()
  
  try {
    const res = await request({
      url: '/case/performance/trend',
      method: 'get',
      params: { userId: row.userId, days: 30 }
    })
    
    if (res.code === 0) {
      initTrendChart(res.data)
    }
  } catch (e) {
    console.error(e)
  }
}

const initTrendChart = (data) => {
  if (!trendChart.value) return
  
  if (trendChartInstance) {
    trendChartInstance.dispose()
  }
  
  trendChartInstance = echarts.init(trendChart.value)
  
  const dates = data.map(d => d.date.slice(5))
  const payments = data.map(d => d.paymentAmount)
  const follows = data.map(d => d.followCount)
  
  const option = {
    title: { text: '近30天业绩趋势', left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis' },
    legend: { data: ['回款金额', '跟进次数'], bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '15%', containLabel: true },
    xAxis: { type: 'category', data: dates },
    yAxis: [
      { type: 'value', name: '金额', axisLabel: { formatter: v => v >= 1000 ? (v/1000) + 'k' : v } },
      { type: 'value', name: '次数', position: 'right' }
    ],
    series: [
      { name: '回款金额', type: 'bar', data: payments, itemStyle: { color: '#67C23A' } },
      { name: '跟进次数', type: 'line', yAxisIndex: 1, data: follows, itemStyle: { color: '#409EFF' } }
    ]
  }
  
  trendChartInstance.setOption(option)
}

const exportReport = () => {
  ElMessage.info('导出功能开发中')
}

onMounted(() => {
  const today = new Date()
  const start = new Date(today)
  start.setDate(start.getDate() - 30)
  dateRange.value = [
    start.toISOString().slice(0, 10),
    today.toISOString().slice(0, 10)
  ]
  
  fetchDeptList()
  fetchData()
})

onUnmounted(() => {
  if (trendChartInstance) {
    trendChartInstance.dispose()
  }
})
</script>

<style scoped>
.performance-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 20px;
}

.summary-section {
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}

.summary-item {
  text-align: center;
}

.summary-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.summary-item.success .summary-value {
  color: #67C23A;
}

.summary-item.warning .summary-value {
  color: #E6A23C;
}

.summary-item.info .summary-value {
  color: #409EFF;
}

.summary-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.amount-success {
  color: #67C23A;
  font-weight: bold;
}

.amount-warning {
  color: #E6A23C;
  font-weight: bold;
}

.chart-container {
  height: 300px;
}

.detail-stats {
  padding: 20px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #ebeef5;
}

.stat-item .label {
  color: #606266;
}

.stat-item .value {
  font-weight: bold;
  color: #303133;
}

.stat-item .value.success {
  color: #67C23A;
}

.stat-item .value.warning {
  color: #E6A23C;
}
</style>
