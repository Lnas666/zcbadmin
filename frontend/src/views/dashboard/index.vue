<template>
  <div class="dashboard-container">
    <div class="welcome-section">
      <div class="welcome-left">
        <h2>{{ getGreeting() }}，{{ userInfo?.realName || '用户' }}</h2>
        <p>{{ currentDate }}</p>
      </div>
      <div class="welcome-right">
        <span class="online-info">
          <span class="online-dot"></span>
          当前在线 {{ stats.onlineCount }} 人
        </span>
      </div>
    </div>
    
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon blue">
          <el-icon :size="24"><Folder /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.myCases }}</div>
          <div class="stat-label">我的案件</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon orange">
          <el-icon :size="24"><Money /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ formatMoney(stats.totalAmount) }}</div>
          <div class="stat-label">欠款总额</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon green">
          <el-icon :size="24"><Wallet /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ formatMoney(stats.collectedAmount) }}</div>
          <div class="stat-label">累计回款</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon purple">
          <el-icon :size="24"><TrendCharts /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.collectionRate }}%</div>
          <div class="stat-label">回款率</div>
        </div>
      </div>
    </div>
    
    <div class="charts-row">
      <div class="chart-card">
        <div class="card-header">
          <h3>回款趋势</h3>
          <el-radio-group v-model="paymentTrendType" size="small" @change="updatePaymentTrendChart">
            <el-radio-button value="week">近7天</el-radio-button>
            <el-radio-button value="month">近30天</el-radio-button>
          </el-radio-group>
        </div>
        <div ref="paymentTrendChart" class="chart-container"></div>
      </div>
      
      <div class="chart-card">
        <div class="card-header">
          <h3>案件状态分布</h3>
        </div>
        <div ref="caseStatusChart" class="chart-container"></div>
      </div>
      
      <div class="chart-card">
        <div class="card-header">
          <h3>催收员业绩排行</h3>
        </div>
        <div ref="collectorRankChart" class="chart-container"></div>
      </div>
    </div>
    
    <div class="main-content">
      <div class="left-section">
        <div class="content-card">
          <el-tabs v-model="activeTab" class="work-tabs">
            <el-tab-pane name="todo">
              <template #label>
                <span class="tab-label">
                  <el-icon><EditPen /></el-icon>
                  待办事项
                  <el-badge v-if="pending.todo > 0" :value="pending.todo" :max="99" class="tab-badge" />
                </span>
              </template>
              <div class="tab-content">
                <div v-if="recentTodos.length === 0" class="empty-state">
                  <el-icon :size="32"><Document /></el-icon>
                  <p>暂无待办事项</p>
                </div>
                <div v-else class="list-content">
                  <div v-for="item in recentTodos" :key="item.id" class="list-item" @click="goTo('/workflow/todo')">
                    <div class="item-priority" :class="'priority-' + item.priority"></div>
                    <div class="item-content">
                      <div class="item-title">{{ item.title }}</div>
                      <div class="item-meta">
                        <el-tag :type="getTodoType(item.type)" size="small">{{ getTodoTypeLabel(item.type) }}</el-tag>
                        <span v-if="item.planTime" class="item-time">{{ formatDate(item.planTime) }}</span>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="tab-footer">
                  <el-button text type="primary" @click="goTo('/workflow/todo')">查看全部</el-button>
                </div>
              </div>
            </el-tab-pane>
            
            <el-tab-pane name="order">
              <template #label>
                <span class="tab-label">
                  <el-icon><Document /></el-icon>
                  待处理工单
                  <el-badge v-if="pending.workOrder > 0" :value="pending.workOrder" :max="99" class="tab-badge" />
                </span>
              </template>
              <div class="tab-content">
                <div v-if="recentOrders.length === 0" class="empty-state">
                  <el-icon :size="32"><Document /></el-icon>
                  <p>暂无待处理工单</p>
                </div>
                <div v-else class="list-content">
                  <div v-for="item in recentOrders" :key="item.id" class="list-item" @click="goTo('/workflow/order')">
                    <div class="item-content">
                      <div class="item-title">{{ item.title }}</div>
                      <div class="item-meta">
                        <el-tag :type="getOrderTypeColor(item.type)" size="small">{{ getOrderTypeLabel(item.type) }}</el-tag>
                        <span class="item-time">{{ formatDate(item.applyTime) }}</span>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="tab-footer">
                  <el-button text type="primary" @click="goTo('/workflow/order')">查看全部</el-button>
                </div>
              </div>
            </el-tab-pane>
            
            <el-tab-pane name="notify">
              <template #label>
                <span class="tab-label">
                  <el-icon><Bell /></el-icon>
                  通知公告
                  <el-badge v-if="pending.notification > 0" :value="pending.notification" :max="99" class="tab-badge" />
                </span>
              </template>
              <div class="tab-content">
                <div v-if="recentNotify.length === 0" class="empty-state">
                  <el-icon :size="32"><Bell /></el-icon>
                  <p>暂无新通知</p>
                </div>
                <div v-else class="list-content">
                  <div v-for="item in recentNotify" :key="item.id" class="list-item" @click="goTo('/workflow/todo?tab=notification')">
                    <div class="item-dot"></div>
                    <div class="item-content">
                      <div class="item-title">{{ item.title }}</div>
                      <div class="item-meta">
                        <span class="item-text">{{ item.content }}</span>
                        <span class="item-time">{{ formatDate(item.time) }}</span>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="tab-footer">
                  <el-button text type="primary" @click="goTo('/workflow/todo?tab=notification')">查看全部</el-button>
                </div>
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </div>
      
      <div class="right-section">
        <div class="content-card">
          <div class="card-header">
            <h3>最近案件</h3>
            <el-button text type="primary" @click="goTo('/collection/case')">查看全部</el-button>
          </div>
          <div class="card-body">
            <div v-if="recentCases.length === 0" class="empty-state">
              <el-icon :size="32"><Folder /></el-icon>
              <p>暂无案件数据</p>
            </div>
            <div v-else class="case-list">
              <div v-for="item in recentCases" :key="item.id" class="case-item" @click="goToCase(item.id)">
                <div class="case-info">
                  <div class="case-no">{{ item.caseNo }}</div>
                  <div class="case-debtor">{{ item.debtorName }}</div>
                </div>
                <div class="case-right">
                  <div class="case-amount">{{ formatMoney(item.oweAmount) }}</div>
                  <el-tag :type="getCaseStatusType(item.status)" size="small">{{ getCaseStatusLabel(item.status) }}</el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="content-card quick-actions">
          <div class="card-header">
            <h3>快捷操作</h3>
          </div>
          <div class="card-body">
            <div class="action-grid">
              <div class="action-item" @click="goTo('/collection/case')">
                <el-icon :size="20"><Folder /></el-icon>
                <span>案件管理</span>
              </div>
              <div class="action-item" @click="goTo('/collection/my-case')">
                <el-icon :size="20"><User /></el-icon>
                <span>我的案件</span>
              </div>
              <div class="action-item" @click="goTo('/collection/follow')">
                <el-icon :size="20"><ChatDotRound /></el-icon>
                <span>跟进管理</span>
              </div>
              <div class="action-item" @click="goTo('/collection/payment')">
                <el-icon :size="20"><Wallet /></el-icon>
                <span>还款登记</span>
              </div>
              <div class="action-item" @click="goTo('/workflow/todo')">
                <el-icon :size="20"><EditPen /></el-icon>
                <span>待办事项</span>
              </div>
              <div class="action-item" @click="goTo('/workflow/order')">
                <el-icon :size="20"><Document /></el-icon>
                <span>工单管理</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store'
import request from '@/utils/request'
import * as echarts from 'echarts'
import { 
  Folder, Money, Wallet, User, Phone, EditPen, Document, Bell, ChatDotRound, TrendCharts
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const userInfo = computed(() => userStore.userInfo || {})
const activeTab = ref('todo')
const paymentTrendType = ref('week')

const currentDate = ref('')
const stats = ref({
  totalCases: 0,
  myCases: 0,
  totalAmount: 0,
  collectedAmount: 0,
  collectionRate: 0,
  todayFollow: 0,
  todayPayment: 0,
  onlineCount: 0
})

const pending = ref({
  todo: 0,
  workOrder: 0,
  notification: 0,
  total: 0
})

const recentTodos = ref([])
const recentOrders = ref([])
const recentNotify = ref([])
const recentCases = ref([])
const recentRecords = ref([])
const chartData = ref({
  paymentTrend: [],
  caseStatus: [],
  collectorRank: []
})

const paymentTrendChart = ref(null)
const caseStatusChart = ref(null)
const collectorRankChart = ref(null)

let paymentTrendChartInstance = null
let caseStatusChartInstance = null
let collectorRankChartInstance = null

const updateDate = () => {
  const now = new Date()
  const weekDays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const weekDay = weekDays[now.getDay()]
  currentDate.value = `${year}年${month}月${day}日 ${weekDay}`
}

const getGreeting = () => {
  const hour = new Date().getHours()
  if (hour < 6) return '凌晨好'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  if (hour < 22) return '晚上好'
  return '夜深了'
}

const formatMoney = (value) => {
  if (!value) return '0'
  if (value >= 10000) {
    return (value / 10000).toFixed(2) + '万'
  }
  return Number(value).toLocaleString('zh-CN')
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${month}-${day}`
}

const getTodoType = (type) => {
  const types = { 'follow': 'warning', 'payment': 'success', 'other': 'info' }
  return types[type] || 'info'
}

const getTodoTypeLabel = (type) => {
  const labels = { 'follow': '跟进', 'payment': '还款', 'other': '其他' }
  return labels[type] || '其他'
}

const getOrderTypeLabel = (type) => {
  const labels = {
    'case_assign': '案件分配',
    'visit': '外访派单',
    'lawsuit': '起诉申请',
    'reduction': '减免申请',
    'expense': '费用报销',
    'special': '特殊处理',
    'other': '其他'
  }
  return labels[type] || type
}

const getOrderTypeColor = (type) => {
  const colors = {
    'case_assign': 'primary',
    'visit': 'warning',
    'lawsuit': 'danger',
    'reduction': 'success',
    'expense': 'info',
    'special': 'warning',
    'other': 'info'
  }
  return colors[type] || 'info'
}

const getCaseStatusType = (status) => {
  const types = { 0: 'info', 1: 'warning', 2: 'success', 3: 'danger' }
  return types[status] || 'info'
}

const getCaseStatusLabel = (status) => {
  const labels = { 0: '待分配', 1: '催收中', 2: '已结清', 3: '已关闭' }
  return labels[status] || '未知'
}

const goTo = (path) => {
  router.push(path)
}

const goToCase = (id) => {
  router.push(`/collection/case/${id}`)
}

const initPaymentTrendChart = () => {
  if (!paymentTrendChart.value) return
  
  paymentTrendChartInstance = echarts.init(paymentTrendChart.value)
  
  const trendData = chartData.value.paymentTrend || []
  const dates = trendData.map(item => item.date)
  const values = trendData.map(item => item.amount)
  
  if (dates.length === 0) {
    const today = new Date()
    for (let i = 6; i >= 0; i--) {
      const date = new Date(today)
      date.setDate(date.getDate() - i)
      dates.push(`${date.getMonth() + 1}/${date.getDate()}`)
      values.push(0)
    }
  }
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>回款: ¥{c}'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: {
        color: '#666',
        formatter: (val) => val >= 10000 ? (val / 10000) + '万' : val
      }
    },
    series: [{
      name: '回款金额',
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2, color: '#409EFF' },
      itemStyle: { color: '#409EFF' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
          { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
        ])
      },
      data: values
    }]
  }
  
  paymentTrendChartInstance.setOption(option)
}

const initCaseStatusChart = () => {
  if (!caseStatusChart.value) return
  
  caseStatusChartInstance = echarts.init(caseStatusChart.value)
  
  const statusData = chartData.value.caseStatus || []
  
  if (statusData.length === 0) {
    statusData.push(
      { value: 0, name: '催收中', itemStyle: { color: '#E6A23C' } },
      { value: 0, name: '已结清', itemStyle: { color: '#67C23A' } },
      { value: 0, name: '待分配', itemStyle: { color: '#909399' } },
      { value: 0, name: '已关闭', itemStyle: { color: '#F56C6C' } }
    )
  }
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center',
      itemWidth: 10,
      itemHeight: 10
    },
    series: [{
      name: '案件状态',
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: false,
      label: { show: false },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: 'bold' }
      },
      labelLine: { show: false },
      data: statusData
    }]
  }
  
  caseStatusChartInstance.setOption(option)
}

const initCollectorRankChart = () => {
  if (!collectorRankChart.value) return
  
  collectorRankChartInstance = echarts.init(collectorRankChart.value)
  
  const rankData = chartData.value.collectorRank || []
  const names = rankData.map(item => item.name).reverse()
  const amounts = rankData.map(item => item.amount).reverse()
  
  if (names.length === 0) {
    names.push('暂无数据')
    amounts.push(0)
  }
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: '{b}<br/>回款: ¥{c}'
    },
    grid: {
      left: '3%',
      right: '10%',
      bottom: '3%',
      top: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: {
        color: '#666',
        formatter: (val) => val >= 10000 ? (val / 10000) + '万' : val
      }
    },
    yAxis: {
      type: 'category',
      data: names,
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' }
    },
    series: [{
      name: '回款金额',
      type: 'bar',
      barWidth: 16,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#409EFF' },
          { offset: 1, color: '#67C23A' }
        ]),
        borderRadius: [0, 4, 4, 0]
      },
      data: amounts
    }]
  }
  
  collectorRankChartInstance.setOption(option)
}

const updatePaymentTrendChart = () => {
  initPaymentTrendChart()
}

const handleResize = () => {
  paymentTrendChartInstance?.resize()
  caseStatusChartInstance?.resize()
  collectorRankChartInstance?.resize()
}

const fetchDashboard = async () => {
  const token = localStorage.getItem('case_token')
  if (!token) return
  try {
    const res = await request({ url: '/auth/dashboard', method: 'get' })
    if (res.code === 0) {
      stats.value = res.data.stats
      pending.value = res.data.pending
      recentTodos.value = res.data.recentTodos
      recentOrders.value = res.data.recentOrders
      recentNotify.value = res.data.recentNotify
      recentCases.value = res.data.recentCases
      recentRecords.value = res.data.recentRecords
      if (res.data.chartData) {
        chartData.value = res.data.chartData
      }
    }
  } catch (e) {
    console.error(e)
  }
}

let refreshTimer = null

onMounted(async () => {
  updateDate()
  await fetchDashboard()
  
  await nextTick()
  
  initPaymentTrendChart()
  initCaseStatusChart()
  initCollectorRankChart()
  
  window.addEventListener('resize', handleResize)
  
  refreshTimer = setInterval(() => {
    fetchDashboard()
  }, 30000)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  paymentTrendChartInstance?.dispose()
  caseStatusChartInstance?.dispose()
  collectorRankChartInstance?.dispose()
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
})
</script>

<style scoped>
.dashboard-container {
  padding: 0;
  background: #f5f7fa;
  min-height: calc(100vh - 100px);
}

.welcome-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  background: #fff;
  margin: -20px -20px 20px -20px;
  border-bottom: 1px solid #ebeef5;
}

.welcome-left h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 500;
  color: #303133;
}

.welcome-left p {
  margin: 6px 0 0;
  font-size: 14px;
  color: #909399;
}

.welcome-right {
  display: flex;
  align-items: center;
}

.online-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.online-dot {
  width: 8px;
  height: 8px;
  background: #67C23A;
  border-radius: 50%;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 1px solid #ebeef5;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.stat-icon.blue { background: #1890ff; }
.stat-icon.orange { background: #fa8c16; }
.stat-icon.green { background: #52c41a; }
.stat-icon.purple { background: #722ed1; }

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}

.charts-row {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}

.chart-card {
  background: #fff;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  overflow: hidden;
}

.chart-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #ebeef5;
}

.chart-card .card-header h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 500;
  color: #303133;
}

.chart-container {
  height: 280px;
  padding: 16px;
}

.main-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.left-section,
.right-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.content-card {
  background: #fff;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #ebeef5;
}

.card-header h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 500;
  color: #303133;
}

.card-body {
  padding: 16px 20px;
}

.work-tabs {
  height: 100%;
}

.work-tabs :deep(.el-tabs__header) {
  margin: 0;
  padding: 0 20px;
  background: #fff;
  border-bottom: 1px solid #ebeef5;
}

.work-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.work-tabs :deep(.el-tabs__item) {
  height: 48px;
  line-height: 48px;
  padding: 0 20px;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

.tab-badge {
  margin-left: 4px;
}

.tab-content {
  min-height: 280px;
  display: flex;
  flex-direction: column;
}

.list-content {
  flex: 1;
  overflow-y: auto;
}

.list-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 20px;
  cursor: pointer;
  transition: background 0.2s;
}

.list-item:hover {
  background: #f5f7fa;
}

.item-priority {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  margin-top: 8px;
  flex-shrink: 0;
}

.priority-1 { background: #F56C6C; }
.priority-2 { background: #E6A23C; }
.priority-3 { background: #409EFF; }

.item-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #409EFF;
  margin-top: 7px;
  flex-shrink: 0;
}

.item-content {
  flex: 1;
  min-width: 0;
}

.item-title {
  font-size: 14px;
  color: #303133;
  line-height: 1.4;
  margin-bottom: 6px;
}

.item-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.item-time {
  font-size: 12px;
  color: #909399;
}

.item-text {
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}

.tab-footer {
  padding: 12px 20px;
  text-align: center;
  border-top: 1px solid #ebeef5;
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: #c0c4cc;
}

.empty-state p {
  margin: 10px 0 0;
  font-size: 14px;
}

.case-list {
  display: flex;
  flex-direction: column;
}

.case-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
}

.case-item:last-child {
  border-bottom: none;
}

.case-item:hover .case-no {
  color: #409EFF;
}

.case-no {
  font-size: 14px;
  color: #303133;
  margin-bottom: 4px;
}

.case-debtor {
  font-size: 12px;
  color: #909399;
}

.case-right {
  text-align: right;
}

.case-amount {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px 12px;
  border-radius: 8px;
  background: #f5f7fa;
  cursor: pointer;
  transition: all 0.2s;
}

.action-item:hover {
  background: #e6f0ff;
  color: #409EFF;
}

.action-item span {
  font-size: 13px;
  color: #606266;
}

.action-item:hover span {
  color: #409EFF;
}
</style>
