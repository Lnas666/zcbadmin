<template>
  <div class="budget-page">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card success">
          <div class="stat-item">
            <div class="stat-label">总收入</div>
            <div class="stat-value">{{ formatMoney(stats.totalIncome) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card danger">
          <div class="stat-item">
            <div class="stat-label">总支出</div>
            <div class="stat-value">{{ formatMoney(stats.totalExpense) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <div class="stat-label">净收益</div>
            <div class="stat-value">{{ formatMoney(stats.netProfit) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card info">
          <div class="stat-item">
            <div class="stat-label">本月收入</div>
            <div class="stat-value">{{ formatMoney(stats.monthIncome) }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>收支管理</span>
          <div class="header-actions">
            <el-radio-group v-model="activeTab" @change="handleTabChange" size="small">
              <el-radio-button value="all">全部</el-radio-button>
              <el-radio-button value="income">收入</el-radio-button>
              <el-radio-button value="expense">支出</el-radio-button>
            </el-radio-group>
            <el-button type="primary" size="small" @click="handleAdd">
              <el-icon><Plus /></el-icon>新增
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
          <el-form-item label="类型">
            <el-select v-model="queryParams.budgetType" placeholder="全部" clearable style="width: 120px">
              <el-option label="项目收款" value="项目收款" />
              <el-option label="外访费用" value="外访费用" />
              <el-option label="诉讼费用" value="诉讼费用" />
              <el-option label="人员提成" value="人员提成" />
              <el-option label="其他支出" value="其他支出" />
            </el-select>
          </el-form-item>
          <el-form-item label="日期">
            <el-date-picker v-model="queryParams.dateRange" type="daterange" range-separator="至" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" style="width: 240px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="budgetList" v-loading="loading" border stripe>
        <el-table-column prop="budgetNo" label="单号" width="180" />
        <el-table-column prop="budgetDate" label="日期" width="110" />
        <el-table-column prop="projectName" label="项目" width="150" show-overflow-tooltip />
        <el-table-column prop="budgetType" label="类型" width="100" />
        <el-table-column label="金额" width="120" align="right">
          <template #default="{ row }">
            <span :style="{ color: row.direction === 'income' ? '#67c23a' : '#f56c6c', fontWeight: 'bold' }">
              {{ row.direction === 'income' ? '+' : '-' }}{{ formatMoney(row.amount) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="100" />
        <el-table-column prop="operatorName" label="经办人" width="90" />
        <el-table-column prop="remark" label="备注" min-width="150" show-overflow-tooltip />
        <el-table-column prop="createdAt" label="创建时间" width="160" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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
    
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑收支' : '新增收支'" width="550px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="收支方向" prop="direction">
          <el-radio-group v-model="form.direction">
            <el-radio value="income">收入</el-radio>
            <el-radio value="expense">支出</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="项目" prop="projectId">
          <el-select v-model="form.projectId" placeholder="请选择项目" style="width: 100%" filterable>
            <el-option v-for="item in projectList" :key="item.id" :label="item.projectName" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型" prop="budgetType">
          <el-select v-model="form.budgetType" placeholder="请选择类型" style="width: 100%">
            <el-option v-if="form.direction === 'income'" label="项目收款" value="项目收款" />
            <el-option v-if="form.direction === 'income'" label="其他收入" value="其他收入" />
            <el-option v-if="form.direction === 'expense'" label="外访费用" value="外访费用" />
            <el-option v-if="form.direction === 'expense'" label="诉讼费用" value="诉讼费用" />
            <el-option v-if="form.direction === 'expense'" label="人员提成" value="人员提成" />
            <el-option v-if="form.direction === 'expense'" label="其他支出" value="其他支出" />
          </el-select>
        </el-form-item>
        <el-form-item label="金额" prop="amount">
          <el-input-number v-model="form.amount" :min="0" :precision="2" :controls="false" style="width: 100%" placeholder="请输入金额" />
        </el-form-item>
        <el-form-item label="日期" prop="budgetDate">
          <el-date-picker v-model="form.budgetDate" type="date" placeholder="请选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" placeholder="请输入分类（可选）" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" />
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
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/utils/request'

const loading = ref(false)
const budgetList = ref([])
const total = ref(0)
const activeTab = ref('all')

const stats = ref({
  totalIncome: 0,
  totalExpense: 0,
  netProfit: 0,
  monthIncome: 0
})

const queryParams = reactive({
  projectId: '',
  budgetType: '',
  dateRange: [],
  page: 1,
  perPage: 20
})

const projectList = ref([])

const dialogVisible = ref(false)
const submitLoading = ref(false)
const formRef = ref(null)

const form = reactive({
  id: null,
  direction: 'income',
  projectId: null,
  budgetType: '',
  amount: null,
  budgetDate: '',
  category: '',
  remark: ''
})

const rules = {
  direction: [{ required: true, message: '请选择收支方向', trigger: 'change' }],
  projectId: [{ required: true, message: '请选择项目', trigger: 'change' }],
  budgetType: [{ required: true, message: '请选择类型', trigger: 'change' }],
  amount: [{ required: true, message: '请输入金额', trigger: 'blur' }],
  budgetDate: [{ required: true, message: '请选择日期', trigger: 'change' }]
}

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
      projectId: queryParams.projectId,
      budgetType: queryParams.budgetType,
      direction: activeTab.value === 'all' ? '' : activeTab.value
    }
    if (queryParams.dateRange && queryParams.dateRange.length === 2) {
      params.startDate = queryParams.dateRange[0]
      params.endDate = queryParams.dateRange[1]
    }
    
    const res = await request({
      url: '/finance/budget/list',
      method: 'get',
      params
    })
    budgetList.value = res.data?.list || []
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

const handleTabChange = () => {
  queryParams.page = 1
  fetchData()
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.projectId = ''
  queryParams.budgetType = ''
  queryParams.dateRange = []
  queryParams.page = 1
  fetchData()
}

const handleAdd = () => {
  form.id = null
  form.direction = 'income'
  form.projectId = null
  form.budgetType = ''
  form.amount = null
  form.budgetDate = new Date().toISOString().split('T')[0]
  form.category = ''
  form.remark = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  form.id = row.id
  form.direction = row.direction
  form.projectId = row.projectId
  form.budgetType = row.budgetType
  form.amount = row.amount
  form.budgetDate = row.budgetDate
  form.category = row.category
  form.remark = row.remark
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitLoading.value = true
    try {
      const url = form.id ? `/finance/budget/${form.id}` : '/finance/budget'
      const method = form.id ? 'put' : 'post'
      
      await request({
        url,
        method,
        data: form
      })
      ElMessage.success(form.id ? '编辑成功' : '新增成功')
      dialogVisible.value = false
      fetchData()
    } catch (e) {
      console.error(e)
      ElMessage.error('操作失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该条记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await request({
      url: `/finance/budget/${row.id}`,
      method: 'delete'
    })
    ElMessage.success('删除成功')
    fetchData()
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchData()
  fetchProjectList()
})
</script>

<style scoped>
.budget-page {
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

.stat-card.danger .stat-value {
  color: #f56c6c;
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
  gap: 12px;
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
