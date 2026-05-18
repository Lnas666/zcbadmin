<template>
  <div class="export-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>案件导出</span>
        </div>
      </template>
      
      <el-alert type="info" :closable="false" style="margin-bottom: 20px;">
        <template #title>
          <div class="alert-content">
            <span>导出说明：支持按条件筛选导出案件数据，可选择导出格式和关联数据。</span>
          </div>
        </template>
      </el-alert>
      
      <el-row :gutter="20">
        <el-col :span="16">
          <el-card shadow="never" class="filter-card">
            <template #header>
              <div class="section-header">
                <span class="section-title">
                  <el-icon><Filter /></el-icon>
                  筛选条件
                </span>
                <el-button type="primary" link @click="resetFilters">重置条件</el-button>
              </div>
            </template>
            
            <el-form :model="filterForm" label-width="100px" class="filter-form">
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="项目">
                    <el-select v-model="filterForm.projectId" placeholder="全部项目" clearable style="width: 100%">
                      <el-option v-for="item in projectList" :key="item.id" :label="item.projectName" :value="item.id" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="案件状态">
                    <el-select v-model="filterForm.caseStatus" placeholder="全部状态" clearable style="width: 100%">
                      <el-option label="待分配" :value="0" />
                      <el-option label="进行中" :value="1" />
                      <el-option label="已结案" :value="2" />
                      <el-option label="已关闭" :value="3" />
                    </el-select>
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="案件阶段">
                    <el-select v-model="filterForm.caseStage" placeholder="全部阶段" clearable style="width: 100%">
                      <el-option label="催收阶段" value="催收阶段" />
                      <el-option label="法务阶段" value="法务阶段" />
                      <el-option label="诉讼阶段" value="诉讼阶段" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="催收员">
                    <el-select v-model="filterForm.handlerId" placeholder="全部催收员" clearable filterable style="width: 100%">
                      <el-option v-for="item in handlerList" :key="item.id" :label="item.realName" :value="item.id" />
                    </el-select>
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="客户姓名">
                    <el-input v-model="filterForm.debtorName" placeholder="请输入客户姓名" clearable />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="手机号">
                    <el-input v-model="filterForm.debtorPhone" placeholder="请输入手机号" clearable />
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="欠款金额">
                    <div style="display: flex; align-items: center; gap: 8px;">
                      <el-input-number v-model="filterForm.debtAmountMin" :min="0" :controls="false" placeholder="最小" style="width: 100%" />
                      <span>-</span>
                      <el-input-number v-model="filterForm.debtAmountMax" :min="0" :controls="false" placeholder="最大" style="width: 100%" />
                    </div>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="逾期天数">
                    <div style="display: flex; align-items: center; gap: 8px;">
                      <el-input-number v-model="filterForm.overdueDaysMin" :min="0" :controls="false" placeholder="最小" style="width: 100%" />
                      <span>-</span>
                      <el-input-number v-model="filterForm.overdueDaysMax" :min="0" :controls="false" placeholder="最大" style="width: 100%" />
                    </div>
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-form-item label="分配时间">
                    <el-date-picker
                      v-model="filterForm.assignTimeRange"
                      type="daterange"
                      range-separator="至"
                      start-placeholder="开始日期"
                      end-placeholder="结束日期"
                      value-format="YYYY-MM-DD"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="创建时间">
                    <el-date-picker
                      v-model="filterForm.createdAtRange"
                      type="daterange"
                      range-separator="至"
                      start-placeholder="开始日期"
                      end-placeholder="结束日期"
                      value-format="YYYY-MM-DD"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
              </el-row>
            </el-form>
            
            <div class="filter-actions">
              <el-button type="primary" @click="fetchPreviewData" :loading="previewLoading">
                <el-icon><Search /></el-icon>
                查询预览
              </el-button>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="8">
          <el-card shadow="never">
            <template #header>
              <div class="section-header">
                <span class="section-title">
                  <el-icon><Document /></el-icon>
                  导出设置
                </span>
              </div>
            </template>
            
            <el-form :model="exportForm" label-width="100px">
              <el-form-item label="文件格式">
                <el-radio-group v-model="exportForm.fileFormat">
                  <el-radio value="xlsx">Excel (.xlsx)</el-radio>
                  <el-radio value="xls">Excel (.xls)</el-radio>
                  <el-radio value="json">JSON (.json)</el-radio>
                </el-radio-group>
              </el-form-item>
              
              <el-form-item v-if="exportForm.fileFormat === 'json'">
                <el-checkbox v-model="exportForm.jsonAllFields">包含所有字段</el-checkbox>
                <div class="field-tip">
                  <el-text size="small" type="info">
                    勾选后导出所有可用字段；不勾选则仅导出下方选择的字段
                  </el-text>
                </div>
              </el-form-item>
              
              <el-divider content-position="left">案件字段</el-divider>
              
              <el-form-item label="选择字段" v-if="exportForm.fileFormat !== 'json' || !exportForm.jsonAllFields">
                <div class="field-actions">
                  <el-button type="primary" link size="small" @click="selectAllFields">全选</el-button>
                  <el-button link size="small" @click="clearAllFields">清空</el-button>
                </div>
                <el-checkbox-group v-model="exportForm.selectedFields" class="field-checkbox-group">
                  <el-checkbox v-for="field in exportFields" :key="field.value" :label="field.value">
                    {{ field.label }}
                  </el-checkbox>
                </el-checkbox-group>
              </el-form-item>
              
              <el-divider content-position="left">关联数据</el-divider>
              
              <el-form-item label="跟进记录">
                <el-checkbox v-model="exportForm.includeFollow">导出跟进记录</el-checkbox>
                <div v-if="exportForm.includeFollow" class="sub-options">
                  <el-checkbox-group v-model="exportForm.followFields" size="small">
                    <el-checkbox label="followType">跟进方式</el-checkbox>
                    <el-checkbox label="followResult">跟进结果</el-checkbox>
                    <el-checkbox label="followContent">跟进内容</el-checkbox>
                    <el-checkbox label="followTime">跟进时间</el-checkbox>
                    <el-checkbox label="operatorName">操作人</el-checkbox>
                  </el-checkbox-group>
                </div>
              </el-form-item>
              
              <el-form-item label="还款记录">
                <el-checkbox v-model="exportForm.includeRepayment">导出还款记录</el-checkbox>
                <div v-if="exportForm.includeRepayment" class="sub-options">
                  <el-checkbox-group v-model="exportForm.repaymentFields" size="small">
                    <el-checkbox label="amount">还款金额</el-checkbox>
                    <el-checkbox label="repaymentDate">还款日期</el-checkbox>
                    <el-checkbox label="repaymentType">还款方式</el-checkbox>
                    <el-checkbox label="payerName">付款人</el-checkbox>
                    <el-checkbox label="operatorName">操作人</el-checkbox>
                  </el-checkbox-group>
                </div>
              </el-form-item>
              
              <el-form-item label="起诉进度">
                <el-checkbox v-model="exportForm.includeLawsuit">导出起诉进度</el-checkbox>
                <div v-if="exportForm.includeLawsuit" class="sub-options">
                  <el-checkbox-group v-model="exportForm.lawsuitFields" size="small">
                    <el-checkbox label="lawsuitStage">诉讼阶段</el-checkbox>
                    <el-checkbox label="lawsuitStatus">诉讼状态</el-checkbox>
                    <el-checkbox label="courtName">法院名称</el-checkbox>
                    <el-checkbox label="caseNo">案号</el-checkbox>
                    <el-checkbox label="filingDate">立案日期</el-checkbox>
                    <el-checkbox label="updateTime">更新时间</el-checkbox>
                  </el-checkbox-group>
                </div>
              </el-form-item>
            </el-form>
            
            <div class="export-stats">
              <div class="stat-item">
                <span class="stat-label">预计导出数量：</span>
                <span class="stat-value">{{ previewTotal }} 条</span>
              </div>
            </div>
            
            <div class="export-actions">
              <el-button 
                type="primary" 
                size="large" 
                :disabled="previewTotal === 0" 
                :loading="exporting" 
                @click="handleExport">
                <el-icon><Download /></el-icon>
                开始导出
              </el-button>
              <el-button size="large" @click="saveTemplateDialogVisible = true">
                <el-icon><FolderChecked /></el-icon>
                保存为模板
              </el-button>
            </div>
          </el-card>
          
          <el-card shadow="never" style="margin-top: 16px;">
            <template #header>
              <div class="section-header">
                <span>导出模板</span>
              </div>
            </template>
            <div v-if="exportTemplates.length > 0" class="template-list">
              <div 
                v-for="tpl in exportTemplates" 
                :key="tpl.id" 
                class="template-item"
                @click="applyTemplate(tpl)">
                <div class="template-info">
                  <span class="template-name">{{ tpl.templateName }}</span>
                  <el-tag size="small" :type="tpl.isDefault ? 'success' : 'info'">
                    {{ tpl.format.toUpperCase() }}
                  </el-tag>
                </div>
                <div class="template-meta">
                  <span>使用{{ tpl.useCount }}次</span>
                  <el-button type="danger" link size="small" @click.stop="deleteTemplate(tpl.id)">删除</el-button>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无保存的模板" :image-size="40" />
          </el-card>
        </el-col>
      </el-row>
      
      <el-card shadow="never" style="margin-top: 20px;" v-if="previewData.length > 0">
        <template #header>
          <div class="section-header">
            <span class="section-title">
              <el-icon><List /></el-icon>
              数据预览
            </span>
            <el-tag type="info" size="small">显示前 100 条</el-tag>
          </div>
        </template>
        
        <el-table :data="previewData" border stripe max-height="400" v-loading="previewLoading">
          <el-table-column prop="caseNo" label="案件编号" width="140" />
          <el-table-column prop="projectName" label="项目" width="120" show-overflow-tooltip />
          <el-table-column prop="debtorName" label="客户姓名" width="100" />
          <el-table-column prop="debtorPhone" label="手机号" width="120" />
          <el-table-column prop="debtAmount" label="欠款金额" width="100" align="right">
            <template #default="{ row }">
              {{ formatMoney(row.debtAmount) }}
            </template>
          </el-table-column>
          <el-table-column prop="overdueDays" label="逾期天数" width="90" align="center" />
          <el-table-column prop="caseStatus" label="状态" width="90" align="center">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.caseStatus)" size="small">
                {{ getStatusText(row.caseStatus) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="handlerName" label="催收员" width="100" />
          <el-table-column prop="createdAt" label="创建时间" width="160" />
        </el-table>
      </el-card>
    </el-card>
    
    <el-dialog v-model="saveTemplateDialogVisible" title="保存导出模板" width="400px">
      <el-form :model="templateForm" label-width="80px">
        <el-form-item label="模板名称" required>
          <el-input v-model="templateForm.templateName" placeholder="请输入模板名称" />
        </el-form-item>
        <el-form-item label="设为默认">
          <el-checkbox v-model="templateForm.isDefault">设为默认模板</el-checkbox>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveTemplateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveTemplate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Filter, Search, Download, Document, List, FolderChecked } from '@element-plus/icons-vue'
import request from '@/utils/request'

const projectList = ref([])
const handlerList = ref([])
const previewData = ref([])
const previewTotal = ref(0)
const previewLoading = ref(false)
const exporting = ref(false)
const exportTemplates = ref([])
const saveTemplateDialogVisible = ref(false)
const templateForm = reactive({
  templateName: '',
  isDefault: false
})

const filterForm = reactive({
  projectId: null,
  caseStatus: null,
  caseStage: '',
  handlerId: null,
  debtorName: '',
  debtorPhone: '',
  debtAmountMin: null,
  debtAmountMax: null,
  overdueDaysMin: null,
  overdueDaysMax: null,
  assignTimeRange: null,
  createdAtRange: null
})

const exportForm = reactive({
  selectedFields: ['caseNo', 'projectName', 'debtorName', 'debtorPhone', 'debtAmount', 'overdueDays', 'caseStatus', 'handlerName', 'createdAt'],
  fileFormat: 'xlsx',
  jsonAllFields: false,
  includeFollow: false,
  followFields: ['followType', 'followResult', 'followContent', 'followTime', 'operatorName'],
  includeRepayment: false,
  repaymentFields: ['amount', 'repaymentDate', 'repaymentType', 'payerName', 'operatorName'],
  includeLawsuit: false,
  lawsuitFields: ['lawsuitStage', 'lawsuitStatus', 'courtName', 'caseNo', 'filingDate', 'updateTime']
})

const exportFields = [
  { label: '案件编号', value: 'caseNo' },
  { label: '项目名称', value: 'projectName' },
  { label: '债务人姓名', value: 'debtorName' },
  { label: '身份证号', value: 'debtorIdCard' },
  { label: '手机号', value: 'debtorPhone' },
  { label: '欠款金额', value: 'debtAmount' },
  { label: '本金', value: 'debtPrincipal' },
  { label: '利息', value: 'debtInterest' },
  { label: '违约金', value: 'debtPenalty' },
  { label: '逾期天数', value: 'overdueDays' },
  { label: '案件状态', value: 'caseStatus' },
  { label: '案件阶段', value: 'caseStage' },
  { label: '催收员', value: 'handlerName' },
  { label: '家庭地址', value: 'homeAddress' },
  { label: '工作单位', value: 'workUnit' },
  { label: '省份', value: 'province' },
  { label: '城市', value: 'city' },
  { label: '备注', value: 'remark' },
  { label: '创建时间', value: 'createdAt' },
  { label: '分配时间', value: 'assignTime' }
]

const fetchProjectList = async () => {
  try {
    const res = await request({ url: '/project/all', method: 'get' })
    if (res.code === 0) {
      projectList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchHandlerList = async () => {
  try {
    const res = await request({ url: '/user/handlers', method: 'get' })
    if (res.code === 0) {
      handlerList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchPreviewData = async () => {
  previewLoading.value = true
  try {
    const params = buildQueryParams()
    params.page = 1
    params.pageSize = 100
    
    const res = await request({
      url: '/case/list',
      method: 'get',
      params
    })
    
    if (res.code === 0) {
      previewData.value = res.data.list || []
      previewTotal.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('查询失败')
  } finally {
    previewLoading.value = false
  }
}

const buildQueryParams = () => {
  const params = {}
  
  if (filterForm.projectId) params.project_id = filterForm.projectId
  if (filterForm.caseStatus !== null && filterForm.caseStatus !== '') params.case_status = filterForm.caseStatus
  if (filterForm.caseStage) params.case_stage = filterForm.caseStage
  if (filterForm.handlerId) params.handler_id = filterForm.handlerId
  if (filterForm.debtorName) params.debtor_name = filterForm.debtorName
  if (filterForm.debtorPhone) params.debtor_phone = filterForm.debtorPhone
  if (filterForm.debtAmountMin !== null) params.debt_amount_min = filterForm.debtAmountMin
  if (filterForm.debtAmountMax !== null) params.debt_amount_max = filterForm.debtAmountMax
  if (filterForm.overdueDaysMin !== null) params.overdue_days_min = filterForm.overdueDaysMin
  if (filterForm.overdueDaysMax !== null) params.overdue_days_max = filterForm.overdueDaysMax
  
  if (filterForm.assignTimeRange && filterForm.assignTimeRange.length === 2) {
    params.assign_start = filterForm.assignTimeRange[0]
    params.assign_end = filterForm.assignTimeRange[1]
  }
  
  if (filterForm.createdAtRange && filterForm.createdAtRange.length === 2) {
    params.created_start = filterForm.createdAtRange[0]
    params.created_end = filterForm.createdAtRange[1]
  }
  
  return params
}

const selectAllFields = () => {
  exportForm.selectedFields = exportFields.map(f => f.value)
}

const clearAllFields = () => {
  exportForm.selectedFields = []
}

const handleExport = async () => {
  if (exportForm.fileFormat !== 'json' || !exportForm.jsonAllFields) {
    if (exportForm.selectedFields.length === 0) {
      ElMessage.warning('请至少选择一个导出字段')
      return
    }
  }
  
  exporting.value = true
  
  try {
    const params = buildQueryParams()
    params.format = exportForm.fileFormat
    
    if (exportForm.fileFormat === 'json' && exportForm.jsonAllFields) {
      params.all_fields = 'true'
    } else {
      params.fields = exportForm.selectedFields.join(',')
    }
    
    if (exportForm.includeFollow) {
      params.include_follow = 'true'
      params.follow_fields = exportForm.followFields.join(',')
    }
    
    if (exportForm.includeRepayment) {
      params.include_repayment = 'true'
      params.repayment_fields = exportForm.repaymentFields.join(',')
    }
    
    if (exportForm.includeLawsuit) {
      params.include_lawsuit = 'true'
      params.lawsuit_fields = exportForm.lawsuitFields.join(',')
    }
    
    const queryString = Object.entries(params)
      .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value)}`)
      .join('&')
    
    const token = localStorage.getItem('case_token')
    const url = `${import.meta.env.VITE_API_URL || '/api'}/case/export?${queryString}`
    
    const response = await fetch(url, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    
    if (!response.ok) {
      throw new Error('导出失败')
    }
    
    const blob = await response.blob()
    const downloadUrl = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = downloadUrl
    const ext = exportForm.fileFormat === 'json' ? 'json' : exportForm.fileFormat
    a.download = `案件导出_${new Date().toISOString().slice(0, 10)}.${ext}`
    a.click()
    window.URL.revokeObjectURL(downloadUrl)
    
    ElMessage.success('导出成功')
  } catch (e) {
    console.error(e)
    ElMessage.error('导出失败')
  } finally {
    exporting.value = false
  }
}

const resetFilters = () => {
  Object.assign(filterForm, {
    projectId: null,
    caseStatus: null,
    caseStage: '',
    handlerId: null,
    debtorName: '',
    debtorPhone: '',
    debtAmountMin: null,
    debtAmountMax: null,
    overdueDaysMin: null,
    overdueDaysMax: null,
    assignTimeRange: null,
    createdAtRange: null
  })
  previewData.value = []
  previewTotal.value = 0
}

const formatMoney = (value) => {
  if (!value && value !== 0) return '-'
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getStatusType = (status) => {
  const types = { 0: 'info', 1: 'primary', 2: 'success', 3: 'danger' }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = { 0: '待分配', 1: '进行中', 2: '已结案', 3: '已关闭' }
  return texts[status] || '未知'
}

const fetchExportTemplates = async () => {
  try {
    const res = await request({ url: '/case/export-template', method: 'get' })
    if (res.code === 0) {
      exportTemplates.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const applyTemplate = (tpl) => {
  if (tpl.filterConfig) {
    Object.assign(filterForm, tpl.filterConfig)
  }
  if (tpl.fieldConfig) {
    Object.assign(exportForm, tpl.fieldConfig)
  }
  ElMessage.success(`已应用模板：${tpl.templateName}`)
  fetchPreviewData()
}

const deleteTemplate = async (id) => {
  try {
    await request({ url: `/case/export-template/${id}`, method: 'delete' })
    ElMessage.success('删除成功')
    fetchExportTemplates()
  } catch (e) {
    ElMessage.error('删除失败')
  }
}

const saveTemplate = async () => {
  if (!templateForm.templateName) {
    ElMessage.warning('请输入模板名称')
    return
  }
  
  try {
    await request({
      url: '/case/export-template',
      method: 'post',
      data: {
        templateName: templateForm.templateName,
        exportType: 'case',
        filterConfig: { ...filterForm },
        fieldConfig: { ...exportForm },
        format: exportForm.fileFormat,
        isDefault: templateForm.isDefault
      }
    })
    ElMessage.success('保存成功')
    saveTemplateDialogVisible.value = false
    templateForm.templateName = ''
    templateForm.isDefault = false
    fetchExportTemplates()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

onMounted(() => {
  fetchProjectList()
  fetchHandlerList()
  fetchExportTemplates()
})
</script>

<style scoped>
.export-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.alert-content {
  display: flex;
  align-items: center;
  gap: 8px;
}

.filter-card {
  margin-bottom: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
}

.filter-form {
  margin-bottom: 0;
}

.filter-actions {
  display: flex;
  justify-content: center;
  margin-top: 16px;
}

.field-actions {
  margin-bottom: 8px;
}

.field-checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.field-tip {
  margin-top: 4px;
}

.sub-options {
  margin-top: 8px;
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.sub-options .el-checkbox {
  margin-right: 12px;
}

.export-stats {
  margin: 16px 0;
  padding: 12px;
  background: #f0f9eb;
  border-radius: 4px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-label {
  color: #606266;
}

.stat-value {
  font-weight: bold;
  color: #67C23A;
}

.export-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
}

.template-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.template-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.template-item:hover {
  background: #e9ecef;
}

.template-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.template-name {
  font-weight: 500;
  color: #303133;
}

.template-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #909399;
  font-size: 12px;
}
</style>
