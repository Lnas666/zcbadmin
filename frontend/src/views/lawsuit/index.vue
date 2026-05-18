<template>
  <div class="lawsuit-case">
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>诉讼案件列表 <el-tag type="info" size="small">共 {{ total }} 条</el-tag></span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="openCreateDialog">
              <el-icon><Plus /></el-icon>新建诉讼
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="诉讼编号">
            <el-input v-model="queryParams.lawsuitNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="客户姓名">
            <el-input v-model="queryParams.debtorName" placeholder="请输入" clearable style="width: 100px" />
          </el-form-item>
          <el-form-item label="诉讼状态">
            <el-select v-model="queryParams.lawsuitStatus" placeholder="全部" clearable style="width: 100px">
              <el-option label="立案申请" :value="0" />
              <el-option label="已立案" :value="1" />
              <el-option label="审理中" :value="2" />
              <el-option label="已判决" :value="3" />
              <el-option label="执行中" :value="4" />
              <el-option label="已结案" :value="5" />
            </el-select>
          </el-form-item>
          <el-form-item label="承办律师">
            <el-select v-model="queryParams.lawyerId" placeholder="全部" clearable filterable style="width: 100px">
              <el-option v-for="item in lawyerList" :key="item.id" :label="item.realName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="lawsuitList" v-loading="loading" border stripe @row-dblclick="handleDetail">
        <el-table-column prop="lawsuitNo" label="诉讼编号" width="150" show-overflow-tooltip />
        <el-table-column prop="caseNo" label="案件编号" width="150" show-overflow-tooltip />
        <el-table-column prop="debtorName" label="客户姓名" width="90" />
        <el-table-column label="诉讼金额" width="120" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.lawsuitAmount) }}
          </template>
        </el-table-column>
        <el-table-column prop="courtName" label="法院" min-width="150" show-overflow-tooltip />
        <el-table-column prop="caseType" label="案件类型" width="100" />
        <el-table-column prop="lawsuitStage" label="诉讼阶段" width="100" />
        <el-table-column label="诉讼状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.lawsuitStatus)" size="small">
              {{ getStatusText(row.lawsuitStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lawyerName" label="承办律师" width="90" />
        <el-table-column prop="filingDate" label="立案日期" width="110">
          <template #default="{ row }">
            {{ formatDate(row.filingDate) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">详情</el-button>
            <el-button type="primary" link size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="700px" destroy-on-close>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="关联案件" prop="caseId">
              <el-select v-model="form.caseId" placeholder="请选择关联案件" filterable style="width: 100%" :disabled="isEdit">
                <el-option v-for="item in caseList" :key="item.id" :label="`${item.caseNo} - ${item.debtorName}`" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="案件类型">
              <el-select v-model="form.caseType" placeholder="请选择" style="width: 100%">
                <el-option label="民事案件" value="民事案件" />
                <el-option label="经济纠纷" value="经济纠纷" />
                <el-option label="借贷纠纷" value="借贷纠纷" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="诉讼金额">
              <el-input-number v-model="form.lawsuitAmount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="法院名称">
              <el-input v-model="form.courtName" placeholder="请输入法院名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="承办律师">
              <el-select v-model="form.lawyerId" placeholder="请选择" filterable style="width: 100%" @change="onLawyerChange">
                <el-option v-for="item in lawyerList" :key="item.id" :label="item.realName" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="律师助理">
              <el-select v-model="form.assistantId" placeholder="请选择" filterable style="width: 100%">
                <el-option v-for="item in lawyerList" :key="item.id" :label="item.realName" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="立案日期">
              <el-date-picker v-model="form.filingDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="开庭日期">
              <el-date-picker v-model="form.hearingDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="诉讼费">
              <el-input-number v-model="form.courtFee" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="律师费">
              <el-input-number v-model="form.lawyerFee" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="其他费用">
              <el-input-number v-model="form.otherFee" :min="0" :precision="2" style="width: 100%" />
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
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const submitLoading = ref(false)
const total = ref(0)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)

const lawsuitList = ref([])
const caseList = ref([])
const lawyerList = ref([])

const queryParams = reactive({
  page: 1,
  perPage: 20,
  lawsuitNo: '',
  caseNo: '',
  debtorName: '',
  lawsuitStatus: '',
  lawyerId: ''
})

const form = reactive({
  id: null,
  caseId: null,
  caseType: '',
  lawsuitAmount: 0,
  courtName: '',
  lawyerId: null,
  lawyerName: '',
  assistantId: null,
  assistantName: '',
  filingDate: '',
  hearingDate: '',
  courtFee: 0,
  lawyerFee: 0,
  otherFee: 0,
  remark: ''
})

const rules = {
  caseId: [{ required: true, message: '请选择关联案件', trigger: 'change' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑诉讼案件' : '新建诉讼案件')

const getStatusType = (status) => {
  const types = {
    0: 'info',
    1: 'primary',
    2: 'warning',
    3: 'success',
    4: 'danger',
    5: ''
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    0: '立案申请',
    1: '已立案',
    2: '审理中',
    3: '已判决',
    4: '执行中',
    5: '已结案'
  }
  return texts[status] || '未知'
}

const formatMoney = (val) => {
  if (!val && val !== 0) return '-'
  return '¥' + Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

const formatDate = (val) => {
  if (!val) return '-'
  return val.substring(0, 10)
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/lawsyer/case/list',
      method: 'get',
      params: queryParams
    })
    if (res.code === 0) {
      lawsuitList.value = res.data.list
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchCaseList = async () => {
  try {
    const res = await request({
      url: '/case/list',
      method: 'get',
      params: { page: 1, perPage: 1000 }
    })
    if (res.code === 0) {
      caseList.value = res.data.list
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchLawyerList = async () => {
  try {
    const res = await request({
      url: '/lawsyer/lawyers',
      method: 'get'
    })
    if (res.code === 0) {
      lawyerList.value = res.data
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.lawsuitNo = ''
  queryParams.caseNo = ''
  queryParams.debtorName = ''
  queryParams.lawsuitStatus = ''
  queryParams.lawyerId = ''
  handleSearch()
}

const handleDetail = (row) => {
  router.push(`/lawsuit/case/detail/${row.id}`)
}

const openCreateDialog = () => {
  isEdit.value = false
  Object.assign(form, {
    id: null,
    caseId: null,
    caseType: '',
    lawsuitAmount: 0,
    courtName: '',
    lawyerId: null,
    lawyerName: '',
    assistantId: null,
    assistantName: '',
    filingDate: '',
    hearingDate: '',
    courtFee: 0,
    lawyerFee: 0,
    otherFee: 0,
    remark: ''
  })
  dialogVisible.value = true
}

const openEditDialog = async (row) => {
  isEdit.value = true
  try {
    const res = await request({
      url: `/lawsyer/case/${row.id}`,
      method: 'get'
    })
    if (res.code === 0) {
      Object.assign(form, {
        id: res.data.id,
        caseId: res.data.caseId,
        caseType: res.data.caseType,
        lawsuitAmount: res.data.lawsuitAmount,
        courtName: res.data.courtName,
        lawyerId: res.data.lawyerId,
        assistantId: res.data.assistantId,
        filingDate: res.data.filingDate,
        hearingDate: res.data.hearingDate,
        courtFee: res.data.courtFee,
        lawyerFee: res.data.lawyerFee,
        otherFee: res.data.otherFee,
        remark: res.data.remark
      })
      dialogVisible.value = true
    }
  } catch (e) {
    console.error(e)
  }
}

const onLawyerChange = (val) => {
  const lawyer = lawyerList.value.find(l => l.id === val)
  if (lawyer) {
    form.lawyerName = lawyer.realName
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const url = isEdit.value ? `/lawsyer/case/${form.id}` : '/lawsyer/case/create'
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
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该诉讼案件吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    const res = await request({
      url: `/lawsyer/case/${row.id}`,
      method: 'delete'
    })
    
    if (res.code === 0) {
      ElMessage.success('删除成功')
      fetchData()
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

onMounted(() => {
  fetchData()
  fetchCaseList()
  fetchLawyerList()
})
</script>

<style scoped>
.lawsuit-case {
  padding: 20px;
}

.table-card {
  background: #fff;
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
}

.pagination-wrapper {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
</style>
