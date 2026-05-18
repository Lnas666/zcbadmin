<template>
  <div class="business-management">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="never" class="stat-card">
          <template #header>
            <span>案件阶段分布</span>
          </template>
          <div ref="stageChartRef" style="height: 280px;"></div>
        </el-card>
      </el-col>
      
      <el-col :span="10">
        <el-card shadow="never" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>回款趋势</span>
              <el-date-picker 
                v-model="trendDateRange" 
                type="daterange" 
                range-separator="至" 
                start-placeholder="开始" 
                end-placeholder="结束" 
                value-format="YYYY-MM-DD" 
                style="width: 240px" 
                @change="fetchTrendData" 
              />
            </div>
          </template>
          <div ref="trendChartRef" style="height: 280px;"></div>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card shadow="never" class="chart-card">
          <template #header>
            <div class="card-header">
              <span>催收效率分析</span>
              <el-select v-model="efficiencyType" size="small" style="width: 100px" @change="fetchEfficiencyData">
                <el-option label="按周" value="week" />
                <el-option label="按月" value="month" />
              </el-select>
            </div>
          </template>
          <div ref="efficiencyChartRef" style="height: 280px;"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>人员业绩排行</span>
              <el-date-picker 
                v-model="rankDate" 
                type="date" 
                placeholder="选择日期" 
                value-format="YYYY-MM-DD" 
                style="width: 150px" 
                @change="fetchRankData" 
              />
            </div>
          </template>
          <el-table :data="rankList" size="small" border stripe max-height="320">
            <el-table-column type="index" label="排名" width="60">
              <template #default="{ $index }">
                <el-tag v-if="$index < 3" :type="['danger', 'warning', 'success'][$index]" size="small">
                  {{ $index + 1 }}
                </el-tag>
                <span v-else>{{ $index + 1 }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="userName" label="姓名" width="100" />
            <el-table-column prop="followCount" label="跟进数" width="80" align="center" />
            <el-table-column prop="recordCount" label="催记数" width="80" align="center" />
            <el-table-column label="还款金额" width="120" align="right">
              <template #default="{ row }">
                <span style="color: #67c23a; font-weight: 500;">{{ formatMoney(row.paymentAmount) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="回款率" width="100" align="center">
              <template #default="{ row }">
                <el-progress 
                  :percentage="row.collectRate || 0" 
                  :stroke-width="8"
                  :color="row.collectRate >= 50 ? '#67c23a' : row.collectRate >= 30 ? '#e6a23c' : '#f56c6c'"
                />
              </template>
            </el-table-column>
            <el-table-column label="出勤" align="center">
              <template #default="{ row }">
                <el-progress :percentage="row.attendanceRate || 0" :stroke-width="8" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>重点客户</span>
              <el-tag type="danger" size="small">{{ keyCustomerList.length }}户</el-tag>
            </div>
          </template>
          <el-table :data="keyCustomerList" size="small" border stripe max-height="320">
            <el-table-column prop="caseNo" label="案件编号" width="130" />
            <el-table-column prop="debtorName" label="客户" width="80" />
            <el-table-column label="欠款金额" width="100" align="right">
              <template #default="{ row }">
                {{ formatMoney(row.debtAmount) }}
              </template>
            </el-table-column>
            <el-table-column prop="collectorName" label="催收员" width="80" />
            <el-table-column label="逾期" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="row.overdueDays > 180 ? 'danger' : row.overdueDays > 90 ? 'warning' : 'info'" size="small">
                  {{ row.overdueDays }}天
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="lastFollowTime" label="最近跟进" width="150" />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewCase(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card shadow="never" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>预计还款列表</span>
          <div style="display: flex; gap: 10px; align-items: center;">
            <span style="color: #67c23a; font-weight: 600;">预计总额: {{ formatMoney(totalExpected) }}</span>
            <el-button type="primary" size="small" @click="fetchExpectedPayments">刷新</el-button>
          </div>
        </div>
      </template>
      <el-table :data="expectedPaymentList" size="small" border stripe>
        <el-table-column prop="caseNo" label="案件编号" width="130" />
        <el-table-column prop="debtorName" label="客户" width="100" />
        <el-table-column label="欠款金额" width="120" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.debtAmount) }}
          </template>
        </el-table-column>
        <el-table-column label="预计还款" width="120" align="right">
          <template #default="{ row }">
            <span style="color: #67c23a; font-weight: bold;">{{ formatMoney(row.expectedAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="expectedDate" label="预计日期" width="110" />
        <el-table-column prop="collectorName" label="催收员" width="90" />
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
        <el-table-column prop="createdAt" label="登记时间" width="160" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import request from '@/utils/request'
import * as echarts from 'echarts'
import log from '@/utils/log'

const props = defineProps({
  projectId: {
    type: [Number, String],
    default: null
  }
})

const rankDate = ref(new Date().toISOString().split('T')[0])
const rankList = ref([])
const keyCustomerList = ref([])
const trendDateRange = ref([])
const efficiencyType = ref('week')
const expectedPaymentList = ref([])

const stageChartRef = ref(null)
const trendChartRef = ref(null)
const efficiencyChartRef = ref(null)
let stageChart = null
let trendChart = null
let efficiencyChart = null

const totalExpected = computed(() => {
  return expectedPaymentList.value.reduce((sum, item) => sum + (item.expectedAmount || 0), 0)
})

const formatMoney = (value) => {
  if (!value && value !== 0) return '0.00'
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const fetchRankData = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/business/rank',
      method: 'get',
      params: { projectId: props.projectId, date: rankDate.value }
    })
    rankList.value = res.data || []
  } catch (e) {
    log.error('获取排名数据失败', e)
  }
}

const fetchKeyCustomers = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/business/key-customers',
      method: 'get',
      params: { projectId: props.projectId }
    })
    keyCustomerList.value = res.data || []
  } catch (e) {
    log.error('获取重点客户失败', e)
  }
}

const fetchTrendData = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/business/trend',
      method: 'get',
      params: { projectId: props.projectId, type: efficiencyType.value }
    })
    renderTrendChart(res.data || {})
  } catch (e) {
    log.error('获取趋势数据失败', e)
  }
}

const fetchStageData = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/business/stage-stats',
      method: 'get',
      params: { projectId: props.projectId }
    })
    renderStageChart(res.data || {})
  } catch (e) {
    log.error('获取阶段统计失败', e)
  }
}

const fetchEfficiencyData = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/business/efficiency',
      method: 'get',
      params: { projectId: props.projectId, type: efficiencyType.value }
    })
    renderEfficiencyChart(res.data || {})
  } catch (e) {
    log.error('获取效率数据失败', e)
  }
}

const fetchExpectedPayments = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/business/expected-payments',
      method: 'get',
      params: { projectId: props.projectId }
    })
    expectedPaymentList.value = res.data || []
  } catch (e) {
    log.error('获取预计还款失败', e)
  }
}

const renderStageChart = (data) => {
  if (!stageChartRef.value) return
  if (!stageChart) {
    stageChart = echarts.init(stageChartRef.value)
  }
  
  const option = {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', left: 'left', top: 'center', textStyle: { fontSize: 11 } },
    series: [
      {
        name: '案件阶段',
        type: 'pie',
        radius: ['35%', '65%'],
        center: ['60%', '50%'],
        data: data.list || [
          { value: 10, name: '待分配', itemStyle: { color: '#909399' } },
          { value: 50, name: '催收中', itemStyle: { color: '#e6a23c' } },
          { value: 20, name: '已结案', itemStyle: { color: '#67c23a' } },
          { value: 5, name: '已起诉', itemStyle: { color: '#f56c6c' } }
        ],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        label: { show: false },
        labelLine: { show: false }
      }
    ]
  }
  stageChart.setOption(option)
}

const renderTrendChart = (data) => {
  if (!trendChartRef.value) return
  if (!trendChart) {
    trendChart = echarts.init(trendChartRef.value)
  }
  
  const dates = data.dates || []
  const followCounts = data.followCounts || []
  const paymentCounts = data.paymentCounts || []
  const paymentAmounts = data.paymentAmounts || []
  
  const option = {
    tooltip: { 
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: { data: ['跟进数', '还款笔数', '还款金额'], bottom: 0, textStyle: { fontSize: 11 } },
    grid: { left: '3%', right: '8%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: { 
      type: 'category', 
      data: dates, 
      axisLabel: { rotate: 30, fontSize: 10 },
      boundaryGap: false
    },
    yAxis: [
      { type: 'value', name: '数量', position: 'left' },
      { type: 'value', name: '金额', position: 'right' }
    ],
    series: [
      { 
        name: '跟进数', 
        type: 'line', 
        data: followCounts, 
        smooth: true, 
        itemStyle: { color: '#409eff' },
        areaStyle: { color: 'rgba(64, 158, 255, 0.1)' }
      },
      { 
        name: '还款笔数', 
        type: 'line', 
        data: paymentCounts, 
        smooth: true, 
        itemStyle: { color: '#67c23a' }
      },
      { 
        name: '还款金额', 
        type: 'bar', 
        yAxisIndex: 1,
        data: paymentAmounts, 
        itemStyle: { color: 'rgba(103, 194, 58, 0.5)' }
      }
    ]
  }
  trendChart.setOption(option)
}

const renderEfficiencyChart = (data) => {
  if (!efficiencyChartRef.value) return
  if (!efficiencyChart) {
    efficiencyChart = echarts.init(efficiencyChartRef.value)
  }
  
  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['跟进次数', '有效跟进', '回款笔数'], bottom: 0, textStyle: { fontSize: 11 } },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: { 
      type: 'category', 
      data: data.labels || ['第1周', '第2周', '第3周', '第4周'],
      axisLabel: { fontSize: 10 }
    },
    yAxis: { type: 'value' },
    series: [
      { 
        name: '跟进次数', 
        type: 'bar', 
        data: data.followCounts || [120, 150, 180, 160],
        itemStyle: { color: '#409eff' }
      },
      { 
        name: '有效跟进', 
        type: 'bar', 
        data: data.validCounts || [80, 100, 120, 110],
        itemStyle: { color: '#67c23a' }
      },
      { 
        name: '回款笔数', 
        type: 'bar', 
        data: data.paymentCounts || [20, 30, 35, 28],
        itemStyle: { color: '#e6a23c' }
      }
    ]
  }
  efficiencyChart.setOption(option)
}

const viewCase = (row) => {
  window.open(`/case/detail/${row.caseId}`, '_blank')
}

const fetchData = () => {
  fetchRankData()
  fetchKeyCustomers()
  fetchTrendData()
  fetchStageData()
  fetchEfficiencyData()
  fetchExpectedPayments()
}

watch(() => props.projectId, () => {
  if (props.projectId) {
    fetchData()
  }
})

onMounted(() => {
  if (props.projectId) {
    fetchData()
  }
})
</script>

<style scoped>
.business-management {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-card :deep(.el-card__body),
.stat-card :deep(.el-card__body) {
  padding: 16px;
}
</style>
