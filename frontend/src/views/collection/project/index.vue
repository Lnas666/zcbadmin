<template>
  <div class="project-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>项目管理</span>
          <el-button type="primary" @click="showCreateWizard = true">
            <el-icon><Plus /></el-icon>
            新增项目
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="queryParams" class="search-form">
        <el-form-item label="项目名称">
          <el-input v-model="queryParams.projectName" placeholder="请输入" clearable style="width: 180px" />
        </el-form-item>
        <el-form-item label="负责人">
          <el-select v-model="queryParams.managerId" placeholder="全部" clearable filterable style="width: 150px">
            <el-option v-for="m in managerList" :key="m.id" :label="m.realName" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="项目状态">
          <el-select v-model="queryParams.projectStatus" placeholder="全部" clearable style="width: 100px">
            <el-option label="进行中" :value="1" />
            <el-option label="已结束" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="projectList" v-loading="loading" border stripe>
        <el-table-column prop="projectName" label="项目名称" min-width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="handleViewDetail(row)">{{ row.projectName }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="projectCode" label="项目编码" width="120" />
        <el-table-column prop="managerName" label="负责人" width="100" />
        <el-table-column label="项目组员" width="200">
          <template #default="{ row }">
            <template v-if="row.memberIds && row.memberIds.length > 0">
              <el-tag v-for="id in row.memberIds.slice(0, 3)" :key="id" size="small" style="margin-right: 4px">
                {{ getMemberName(id) }}
              </el-tag>
              <el-tag v-if="row.memberIds.length > 3" size="small" type="info">
                +{{ row.memberIds.length - 3 }}
              </el-tag>
            </template>
          </template>
        </el-table-column>
        <el-table-column prop="totalCases" label="案件数" width="80" align="center" />
        <el-table-column prop="totalAmount" label="总金额" width="120" align="right">
          <template #default="{ row }">
            {{ formatMoney(row.totalAmount) }}
          </template>
        </el-table-column>
        <el-table-column prop="collectedAmount" label="已回款" width="110" align="right">
          <template #default="{ row }">
            <span style="color: #67C23A">{{ formatMoney(row.collectedAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="projectStatus" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.projectStatus === 1 ? 'success' : 'info'" size="small">
              {{ row.projectStatus === 1 ? '进行中' : '已结束' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="startDate" label="开始日期" width="100" />
        <el-table-column prop="endDate" label="结束日期" width="100" />
        <el-table-column label="操作" width="150" fixed="right">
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
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchData"
        @current-change="fetchData" />
    </el-card>
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="800px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row>
          <el-col :span="12">
            <el-form-item label="项目名称" prop="projectName">
              <el-input v-model="form.projectName" placeholder="请输入项目名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目编码">
              <el-input v-model="form.projectCode" disabled placeholder="自动生成" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="负责人" prop="managerId">
              <el-select v-model="form.managerId" placeholder="请选择负责人" filterable style="width: 100%">
                <el-option v-for="m in managerList" :key="m.id" :label="m.realName" :value="m.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目类型" prop="projectType">
              <el-select v-model="form.projectType" placeholder="请选择" style="width: 100%">
                <el-option label="信用卡" value="信用卡" />
                <el-option label="贷款" value="贷款" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="项目组员" prop="memberIds">
          <el-select v-model="form.memberIds" multiple placeholder="请选择组员" filterable style="width: 100%">
            <el-option v-for="m in memberList" :key="m.id" :label="m.realName" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-row>
          <el-col :span="12">
            <el-form-item label="开始日期" prop="startDate">
              <el-date-picker v-model="form.startDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="endDate">
              <el-date-picker v-model="form.endDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="项目状态" prop="projectStatus">
          <el-radio-group v-model="form.projectStatus">
            <el-radio :value="1">进行中</el-radio>
            <el-radio :value="2">已结束</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailVisible" title="项目详情" width="900px" top="5vh">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="基本信息" name="info">
          <el-descriptions :column="3" border>
            <el-descriptions-item label="项目名称">{{ currentProject.projectName }}</el-descriptions-item>
            <el-descriptions-item label="项目编码">{{ currentProject.projectCode }}</el-descriptions-item>
            <el-descriptions-item label="负责人">{{ currentProject.managerName }}</el-descriptions-item>
            <el-descriptions-item label="项目类型">{{ currentProject.projectType }}</el-descriptions-item>
            <el-descriptions-item label="项目状态">
              <el-tag :type="currentProject.projectStatus === 1 ? 'success' : 'info'" size="small">
                {{ currentProject.projectStatus === 1 ? '进行中' : '已结束' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="案件数">{{ currentProject.totalCases }}</el-descriptions-item>
            <el-descriptions-item label="开始日期">{{ currentProject.startDate }}</el-descriptions-item>
            <el-descriptions-item label="结束日期">{{ currentProject.endDate }}</el-descriptions-item>
            <el-descriptions-item label="总金额">{{ formatMoney(currentProject.totalAmount) }}</el-descriptions-item>
            <el-descriptions-item label="项目组员" :span="3">
              <el-tag v-for="id in currentProject.memberIds" :key="id" size="small" style="margin-right: 4px">
                {{ getMemberName(id) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="备注" :span="3">{{ currentProject.remark }}</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        
        <el-tab-pane label="导入模板" name="template">
          <div class="template-header">
            <el-button type="primary" size="small" @click="handleAddTemplate">
              <el-icon><Plus /></el-icon>
              新增模板
            </el-button>
          </div>
          <el-table :data="templateList" border stripe size="small">
            <el-table-column prop="templateName" label="模板名称" min-width="150" />
            <el-table-column prop="templateCode" label="模板编码" width="120" />
            <el-table-column label="字段映射" min-width="200">
              <template #default="{ row }">
                <template v-if="row.fieldMapping">
                  <el-tag v-for="(val, key) in Object.keys(row.fieldMapping).slice(0, 4)" :key="key" size="small" style="margin-right: 4px">
                    {{ val }}
                  </el-tag>
                  <span v-if="Object.keys(row.fieldMapping).length > 4">...</span>
                </template>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
                  {{ row.status === 1 ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="handleEditTemplate(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteTemplate(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
    
    <el-dialog v-model="templateDialogVisible" :title="templateDialogTitle" width="700px">
      <el-form ref="templateFormRef" :model="templateForm" :rules="templateRules" label-width="100px">
        <el-row>
          <el-col :span="12">
            <el-form-item label="模板名称" prop="templateName">
              <el-input v-model="templateForm.templateName" placeholder="请输入模板名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模板编码" prop="templateCode">
              <el-input v-model="templateForm.templateCode" placeholder="请输入模板编码" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="字段映射" prop="fieldMapping">
          <div class="field-mapping">
            <div v-for="(mapping, index) in fieldMappings" :key="index" class="mapping-row">
              <el-input v-model="mapping.excelCol" placeholder="Excel列名" style="width: 150px" />
              <span style="margin: 0 10px">→</span>
              <el-select v-model="mapping.systemField" placeholder="系统字段" style="width: 180px">
                <el-option label="案件编号" value="caseNo" />
                <el-option label="债务人姓名" value="debtorName" />
                <el-option label="身份证号" value="debtorIdCard" />
                <el-option label="联系电话" value="debtorPhone" />
                <el-option label="地址" value="debtorAddress" />
                <el-option label="欠款金额" value="debtAmount" />
                <el-option label="本金" value="debtPrincipal" />
                <el-option label="利息" value="debtInterest" />
                <el-option label="违约金" value="debtPenalty" />
                <el-option label="逾期天数" value="overdueDays" />
                <el-option label="欠款开始日期" value="debtStartDate" />
                <el-option label="欠款结束日期" value="debtEndDate" />
              </el-select>
              <el-button type="danger" link @click="removeMapping(index)" v-if="fieldMappings.length > 1">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button type="primary" link @click="addMapping">
              <el-icon><Plus /></el-icon>
              添加字段
            </el-button>
          </div>
        </el-form-item>
        <el-row>
          <el-col :span="12">
            <el-form-item label="表头行号" prop="headerRow">
              <el-input-number v-model="templateForm.headerRow" :min="1" :max="10" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="数据起始行" prop="dataStartRow">
              <el-input-number v-model="templateForm.dataStartRow" :min="1" :max="10" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitTemplate">确定</el-button>
      </template>
    </el-dialog>
    
    <CreateWizard v-model="showCreateWizard" @success="fetchData" />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import CreateWizard from './CreateWizard.vue'

const loading = ref(false)
const projectList = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const formRef = ref()
const managerList = ref([])
const memberList = ref([])
const submitting = ref(false)
const showCreateWizard = ref(false)

const queryParams = reactive({
  page: 1,
  perPage: 20,
  projectName: '',
  managerId: null,
  projectStatus: null
})

const form = reactive({
  id: null,
  projectName: '',
  projectCode: '',
  managerId: null,
  memberIds: [],
  projectType: '',
  startDate: '',
  endDate: '',
  projectStatus: 1,
  remark: ''
})

const rules = {
  projectName: [{ required: true, message: '请输入项目名称', trigger: 'blur' }]
}

const dialogTitle = computed(() => form.id ? '编辑项目' : '新增项目')

const formatMoney = (value) => {
  if (!value) return '¥0'
  return '¥' + Number(value).toLocaleString('zh-CN', { maximumFractionDigits: 0 })
}

const getMemberName = (id) => {
  const member = memberList.value.find(m => m.id === id)
  return member ? member.realName : id
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({ url: '/project/list', method: 'get', params: queryParams })
    if (res.code === 0) {
      projectList.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchManagers = async () => {
  try {
    const res = await request({ url: '/project/managers', method: 'get' })
    if (res.code === 0) {
      managerList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchMembers = async () => {
  try {
    const res = await request({ url: '/project/members', method: 'get' })
    if (res.code === 0) {
      memberList.value = res.data || []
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
  queryParams.projectName = ''
  queryParams.managerId = null
  queryParams.projectStatus = null
  handleSearch()
}

const handleAdd = () => {
  const timestamp = Date.now().toString().slice(-10)
  Object.assign(form, {
    id: null,
    projectName: '',
    projectCode: `PROJ${timestamp}`,
    managerId: null,
    memberIds: [],
    projectType: '',
    startDate: '',
    endDate: '',
    projectStatus: 1,
    remark: ''
  })
  dialogVisible.value = true
}

const handleEdit = async (row) => {
  Object.assign(form, {
    id: row.id,
    projectName: row.projectName,
    projectCode: row.projectCode,
    managerId: row.managerId,
    memberIds: row.memberIds || [],
    projectType: row.projectType,
    startDate: row.startDate,
    endDate: row.endDate,
    projectStatus: row.projectStatus,
    remark: row.remark || ''
  })
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该项目吗？', '提示', { type: 'warning' })
    const res = await request({ url: `/project/delete/${row.id}`, method: 'delete' })
    if (res.code === 0) {
      ElMessage.success('删除成功')
      fetchData()
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return
  
  submitting.value = true
  try {
    if (form.id) {
      await request({ url: `/project/update/${form.id}`, method: 'put', data: form })
      ElMessage.success('更新成功')
    } else {
      await request({ url: '/project/create', method: 'post', data: form })
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (e) {
    console.error(e)
  } finally {
    submitting.value = false
  }
}

const detailVisible = ref(false)
const activeTab = ref('info')
const currentProject = ref({})
const templateList = ref([])

const handleViewDetail = async (row) => {
  try {
    const res = await request({ url: `/project/${row.id}`, method: 'get' })
    if (res.code === 0) {
      currentProject.value = res.data
      templateList.value = res.data.templates || []
      activeTab.value = 'info'
      detailVisible.value = true
    }
  } catch (e) {
    console.error(e)
  }
}

const templateDialogVisible = ref(false)
const templateDialogTitle = computed(() => templateForm.id ? '编辑模板' : '新增模板')
const templateFormRef = ref()
const templateForm = reactive({
  id: null,
  templateName: '',
  templateCode: '',
  fieldMapping: {},
  requiredFields: [],
  headerRow: 1,
  dataStartRow: 2
})

const templateRules = {
  templateName: [{ required: true, message: '请输入模板名称', trigger: 'blur' }]
}

const fieldMappings = ref([{ excelCol: '', systemField: '' }])

const handleAddTemplate = () => {
  Object.assign(templateForm, {
    id: null,
    templateName: '',
    templateCode: '',
    fieldMapping: {},
    requiredFields: [],
    headerRow: 1,
    dataStartRow: 2
  })
  fieldMappings.value = [{ excelCol: '', systemField: '' }]
  templateDialogVisible.value = true
}

const handleEditTemplate = (row) => {
  Object.assign(templateForm, {
    id: row.id,
    templateName: row.templateName,
    templateCode: row.templateCode,
    fieldMapping: row.fieldMapping || {},
    requiredFields: row.requiredFields || [],
    headerRow: row.headerRow || 1,
    dataStartRow: row.dataStartRow || 2
  })
  
  if (row.fieldMapping && Object.keys(row.fieldMapping).length > 0) {
    fieldMappings.value = Object.entries(row.fieldMapping).map(([excelCol, systemField]) => ({
      excelCol,
      systemField
    }))
  } else {
    fieldMappings.value = [{ excelCol: '', systemField: '' }]
  }
  
  templateDialogVisible.value = true
}

const handleDeleteTemplate = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该模板吗？', '提示', { type: 'warning' })
    const res = await request({ url: `/project/templates/${row.id}`, method: 'delete' })
    if (res.code === 0) {
      ElMessage.success('删除成功')
      templateList.value = templateList.value.filter(t => t.id !== row.id)
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const addMapping = () => {
  fieldMappings.value.push({ excelCol: '', systemField: '' })
}

const removeMapping = (index) => {
  fieldMappings.value.splice(index, 1)
}

const handleSubmitTemplate = async () => {
  const valid = await templateFormRef.value.validate()
  if (!valid) return
  
  const mapping = {}
  fieldMappings.value.forEach(m => {
    if (m.excelCol && m.systemField) {
      mapping[m.excelCol] = m.systemField
    }
  })
  templateForm.fieldMapping = mapping
  
  try {
    if (templateForm.id) {
      await request({ url: `/project/templates/${templateForm.id}`, method: 'put', data: templateForm })
      ElMessage.success('更新成功')
    } else {
      const res = await request({ 
        url: `/project/${currentProject.value.id}/templates`, 
        method: 'post', 
        data: templateForm 
      })
      if (res.code === 0) {
        ElMessage.success('创建成功')
        templateList.value.push(res.data)
      }
    }
    templateDialogVisible.value = false
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  fetchData()
  fetchManagers()
  fetchMembers()
})
</script>

<style scoped>
.project-management {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 16px;
}

.template-header {
  margin-bottom: 16px;
}

.field-mapping {
  width: 100%;
}

.mapping-row {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.field-template-section {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 12px;
  background: #fafafa;
}

.field-template-section .empty-fields {
  padding: 10px 0;
}

.field-template-section .field-list {
  max-height: 300px;
  overflow-y: auto;
}

.field-template-section .field-header {
  display: flex;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #e4e7ed;
  font-weight: bold;
  color: #606266;
  font-size: 13px;
}

.field-template-section .field-header .col-label {
  width: 150px;
  padding-left: 8px;
}

.field-template-section .field-header .col-type {
  width: 100px;
  margin-left: 10px;
}

.field-template-section .field-header .col-required {
  width: 50px;
  text-align: center;
  margin-left: 10px;
}

.field-template-section .field-header .col-action {
  width: 50px;
  text-align: center;
  margin-left: 10px;
}

.field-template-section .field-row {
  display: flex;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px dashed #ebeef5;
}

.field-template-section .field-row:last-child {
  border-bottom: none;
}

.field-template-section .field-row .col-label-input {
  width: 150px;
}

.field-template-section .field-row .col-type-input {
  width: 100px;
  margin-left: 10px;
}

.field-template-section .field-row .col-required-check {
  width: 50px;
  justify-content: center;
  margin-left: 10px;
}

.field-template-section .field-row .col-action-btn {
  width: 50px;
  justify-content: center;
  margin-left: 10px;
}

.field-template-section .quick-add {
  text-align: center;
  padding: 10px 0;
}
</style>
