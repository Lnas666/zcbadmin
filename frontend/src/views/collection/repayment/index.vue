<template>
  <div class="repayment-management">
    <el-row :gutter="20">
      <el-col :span="18">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>回款记录</span>
              <el-button type="primary" @click="handleAdd">
                <el-icon><Plus /></el-icon>
                新增回款
              </el-button>
            </div>
          </template>
          
          <el-form :inline="true" :model="queryParams" class="search-form">
            <el-form-item label="项目">
              <el-select v-model="queryParams.projectId" placeholder="全部" clearable filterable style="width: 180px">
                <el-option v-for="p in projectList" :key="p.id" :label="p.projectName" :value="p.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="回款日期">
              <el-date-picker
                v-model="dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                value-format="YYYY-MM-DD"
                style="width: 240px"
              />
            </el-form-item>
            <el-form-item label="回款方式">
              <el-select v-model="queryParams.repaymentType" placeholder="全部" clearable style="width: 120px">
                <el-option label="银行转账" value="bank_transfer" />
                <el-option label="现金" value="cash" />
                <el-option label="线上支付" value="online" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="fetchData">搜索</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
          
          <el-table :data="repaymentList" v-loading="loading" border stripe>
            <el-table-column prop="repaymentNo" label="回款编号" width="150" />
            <el-table-column prop="projectName" label="项目" min-width="120" show-overflow-tooltip />
            <el-table-column prop="caseNo" label="案件编号" width="130" />
            <el-table-column prop="debtorName" label="债务人" width="100" />
            <el-table-column prop="amount" label="回款金额" width="120" align="right">
              <template #default="{ row }">
                <span style="color: #67C23A; font-weight: bold">{{ formatMoney(row.amount) }}</span>
              </template>
            </el-table-column>
            <el-table-column label="金额构成" width="180">
              <template #default="{ row }">
                <div class="amount-detail">
                  <span v-if="row.principalAmount > 0">本金: {{ formatMoney(row.principalAmount) }}</span>
                  <span v-if="row.interestAmount > 0">利息: {{ formatMoney(row.interestAmount) }}</span>
                  <span v-if="row.penaltyAmount > 0">罚息: {{ formatMoney(row.penaltyAmount) }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="repaymentDate" label="回款日期" width="100" />
            <el-table-column prop="repaymentType" label="方式" width="90">
              <template #default="{ row }">
                <el-tag size="small" :type="getTypeTagType(row.repaymentType)">
                  {{ getTypeText(row.repaymentType) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="payerName" label="付款人" width="100" />
            <el-table-column prop="operatorName" label="操作人" width="90" />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="handleView(row)">详情</el-button>
                <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <el-pagination
            v-model:current-page="queryParams.page"
            v-model:page-size="queryParams.perPage"
            :total="total"
            :page-sizes="[20, 50, 100]"
            layout="total, sizes, prev, pager, next"
            @size-change="fetchData"
            @current-change="fetchData"
          />
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stats-card">
          <template #header>
            <span>回款统计</span>
          </template>
          
          <div class="stats-item">
            <div class="stats-label">回款总笔数</div>
            <div class="stats-value">{{ statistics.totalCount || 0 }}</div>
          </div>
          
          <el-divider />
          
          <div class="stats-item">
            <div class="stats-label">回款总金额</div>
            <div class="stats-value highlight">{{ formatMoney(statistics.totalAmount) }}</div>
          </div>
          
          <el-divider />
          
          <div class="stats-item">
            <div class="stats-label">本金回款</div>
            <div class="stats-value">{{ formatMoney(statistics.totalPrincipal) }}</div>
          </div>
          
          <div class="stats-item">
            <div class="stats-label">利息回款</div>
            <div class="stats-value">{{ formatMoney(statistics.totalInterest) }}</div>
          </div>
          
          <div class="stats-item">
            <div class="stats-label">罚息回款</div>
            <div class="stats-value">{{ formatMoney(statistics.totalPenalty) }}</div>
          </div>
          
          <el-divider />
          
          <div class="chart-title">月度回款趋势</div>
          <div ref="chartRef" style="height: 200px"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="关联案件" prop="caseId">
          <el-select 
            v-model="form.caseId" 
            placeholder="请选择案件" 
            filterable 
            style="width: 100%"
            @change="handleCaseChange"
          >
            <el-option 
              v-for="c in caseList" 
              :key="c.id" 
              :label="`${c.caseNo} - ${c.debtorName}`" 
              :value="c.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="回款金额" prop="amount">
          <el-input-number v-model="form.amount" :min="0.01" :precision="2" style="width: 200px" />
          <span style="margin-left: 10px; color: #909399">元</span>
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="本金">
              <el-input-number v-model="form.principalAmount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="利息">
              <el-input-number v-model="form.interestAmount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="罚息">
              <el-input-number v-model="form.penaltyAmount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="回款日期" prop="repaymentDate">
              <el-date-picker v-model="form.repaymentDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="回款方式" prop="repaymentType">
              <el-select v-model="form.repaymentType" placeholder="请选择" style="width: 100%">
                <el-option label="银行转账" value="bank_transfer" />
                <el-option label="现金" value="cash" />
                <el-option label="线上支付" value="online" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="付款人">
              <el-input v-model="form.payerName" placeholder="付款人姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="付款账号">
              <el-input v-model="form.payerAccount" placeholder="付款账号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="收据编号">
          <el-input v-model="form.receiptNo" placeholder="收据编号" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailVisible" title="回款详情" width="500px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="回款编号">{{ currentRecord.repaymentNo }}</el-descriptions-item>
        <el-descriptions-item label="回款金额">
          <span style="color: #67C23A; font-weight: bold">{{ formatMoney(currentRecord.amount) }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="项目">{{ currentRecord.projectName }}</el-descriptions-item>
        <el-descriptions-item label="案件编号">{{ currentRecord.caseNo }}</el-descriptions-item>
        <el-descriptions-item label="债务人">{{ currentRecord.debtorName }}</el-descriptions-item>
        <el-descriptions-item label="回款日期">{{ currentRecord.repaymentDate }}</el-descriptions-item>
        <el-descriptions-item label="回款方式">{{ getTypeText(currentRecord.repaymentType) }}</el-descriptions-item>
        <el-descriptions-item label="付款人">{{ currentRecord.payerName }}</el-descriptions-item>
        <el-descriptions-item label="本金">{{ formatMoney(currentRecord.principalAmount) }}</el-descriptions-item>
        <el-descriptions-item label="利息">{{ formatMoney(currentRecord.interestAmount) }}</el-descriptions-item>
        <el-descriptions-item label="罚息">{{ formatMoney(currentRecord.penaltyAmount) }}</el-descriptions-item>
        <el-descriptions-item label="操作人">{{ currentRecord.operatorName }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentRecord.remark }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import * as echarts from 'echarts'

const loading = ref(false)
const repaymentList = ref([])
const total = ref(0)
const projectList = ref([])
const caseList = ref([])
const dialogVisible = ref(false)
const detailVisible = ref(false)
const formRef = ref()
const submitting = ref(false)
const chartRef = ref()
let chartInstance = null

const queryParams = reactive({
  page: 1,
  perPage: 20,
  projectId: null,
  repaymentType: null
})

const dateRange = ref([])

const statistics = ref({
  totalCount: 0,
  totalAmount: 0,
  totalPrincipal: 0,
  totalInterest: 0,
  totalPenalty: 0,
  chartData: []
})

const form = reactive({
  id: null,
  caseId: null,
  amount: null,
  principalAmount: 0,
  interestAmount: 0,
  penaltyAmount: 0,
  repaymentDate: '',
  repaymentType: 'bank_transfer',
  payerName: '',
  payerAccount: '',
  receiptNo: '',
  remark: ''
})

const rules = {
  caseId: [{ required: true, message: '请选择案件', trigger: 'change' }],
  amount: [{ required: true, message: '请输入回款金额', trigger: 'blur' }],
  repaymentDate: [{ required: true, message: '请选择回款日期', trigger: 'change' }],
  repaymentType: [{ required: true, message: '请选择回款方式', trigger: 'change' }]
}

const dialogTitle = computed(() => form.id ? '编辑回款' : '新增回款')
const currentRecord = ref({})

const formatMoney = (value) => {
  if (!value) return '¥0'
  return '¥' + Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getTypeText = (type) => {
  const texts = {
    bank_transfer: '银行转账',
    cash: '现金',
    online: '线上支付',
    other: '其他'
  }
  return texts[type] || type
}

const getTypeTagType = (type) => {
  const types = {
    bank_transfer: 'primary',
    cash: 'warning',
    online: 'success',
    other: 'info'
  }
  return types[type] || 'info'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = { ...queryParams }
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    
    const res = await request({ url: '/repayment/list', method: 'get', params })
    if (res.code === 0) {
      repaymentList.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchStatistics = async () => {
  try {
    const params = {}
    if (queryParams.projectId) {
      params.projectId = queryParams.projectId
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    
    const res = await request({ url: '/repayment/statistics', method: 'get', params })
    if (res.code === 0) {
      statistics.value = res.data
      nextTick(() => {
        renderChart()
      })
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchProjects = async () => {
  try {
    const res = await request({ url: '/project/all', method: 'get' })
    if (res.code === 0) {
      projectList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchCases = async () => {
  try {
    const params = { perPage: 100 }
    if (queryParams.projectId) {
      params.projectId = queryParams.projectId
    }
    const res = await request({ url: '/case/list', method: 'get', params })
    if (res.code === 0) {
      caseList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const renderChart = () => {
  if (!chartRef.value) return
  
  if (chartInstance) {
    chartInstance.dispose()
  }
  
  chartInstance = echarts.init(chartRef.value)
  
  const chartData = statistics.value.chartData || []
  const xData = chartData.map(d => d.month).reverse()
  const yData = chartData.map(d => d.amount).reverse()
  
  chartInstance.setOption({
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>回款金额: ¥{c}'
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
      data: xData,
      axisLabel: { fontSize: 10 }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        fontSize: 10,
        formatter: v => v >= 10000 ? (v / 10000) + '万' : v
      }
    },
    series: [{
      type: 'bar',
      data: yData,
      itemStyle: { color: '#67C23A' },
      barWidth: '60%'
    }]
  })
}

const handleReset = () => {
  queryParams.projectId = null
  queryParams.repaymentType = null
  dateRange.value = []
  fetchData()
  fetchStatistics()
}

const handleAdd = () => {
  form.id = null
  form.caseId = null
  form.amount = null
  form.principalAmount = 0
  form.interestAmount = 0
  form.penaltyAmount = 0
  form.repaymentDate = new Date().toISOString().slice(0, 10)
  form.repaymentType = 'bank_transfer'
  form.payerName = ''
  form.payerAccount = ''
  form.receiptNo = ''
  form.remark = ''
  dialogVisible.value = true
}

const handleCaseChange = (caseId) => {
  const caseItem = caseList.value.find(c => c.id === caseId)
  if (caseItem) {
    form.payerName = caseItem.debtorName
  }
}

const handleView = async (row) => {
  try {
    const res = await request({ url: `/repayment/${row.id}`, method: 'get' })
    if (res.code === 0) {
      currentRecord.value = res.data
      detailVisible.value = true
    }
  } catch (e) {
    console.error(e)
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该回款记录吗？删除后将恢复案件和项目的回款金额。', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await request({ url: `/repayment/${row.id}`, method: 'delete' })
      if (res.code === 0) {
        ElMessage.success('删除成功')
        fetchData()
        fetchStatistics()
      } else {
        ElMessage.error(res.message || '删除失败')
      }
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handleSubmit = async () => {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitting.value = true
  try {
    const url = form.id ? `/repayment/${form.id}` : '/repayment/create'
    const method = form.id ? 'put' : 'post'
    
    const res = await request({ url, method, data: form })
    if (res.code === 0) {
      ElMessage.success(form.id ? '更新成功' : '添加成功')
      dialogVisible.value = false
      fetchData()
      fetchStatistics()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (e) {
    ElMessage.error('操作失败')
  } finally {
    submitting.value = false
  }
}

watch(queryParams, () => {
  fetchStatistics()
}, { deep: true })

watch(dateRange, () => {
  fetchStatistics()
})

onMounted(() => {
  fetchProjects()
  fetchCases()
  fetchData()
  fetchStatistics()
})
</script>

<style scoped>
.repayment-management {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 15px;
}

.amount-detail {
  font-size: 12px;
  color: #909399;
  line-height: 1.6;
}

.amount-detail span {
  display: block;
}

.stats-card {
  position: sticky;
  top: 20px;
}

.stats-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 5px 0;
}

.stats-label {
  color: #606266;
  font-size: 14px;
}

.stats-value {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.stats-value.highlight {
  color: #67C23A;
  font-size: 22px;
}

.chart-title {
  font-size: 14px;
  color: #606266;
  margin-bottom: 10px;
}
</style>
