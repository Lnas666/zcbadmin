<template>
  <div class="template-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>导入模板管理</span>
          <div class="header-actions">
            <el-button type="success" @click="handleDownloadStandard">
              <el-icon><Download /></el-icon>
              下载标准模板
            </el-button>
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              新增模板
            </el-button>
          </div>
        </div>
      </template>
      
      <el-table :data="templateList" v-loading="loading" border stripe>
        <el-table-column prop="templateName" label="模板名称" width="180" />
        <el-table-column prop="templateCode" label="模板编码" width="130" />
        <el-table-column prop="remark" label="说明" min-width="150" show-overflow-tooltip />
        <el-table-column label="字段映射" min-width="280">
          <template #default="{ row }">
            <div class="field-tags">
              <el-tag 
                v-for="(value, key) in row.fieldMapping" 
                :key="key" 
                size="small"
                :type="row.requiredFields?.includes(value) ? 'danger' : ''"
                style="margin: 2px">
                {{ key }} → {{ getFieldLabel(value) }}
                <el-icon v-if="row.requiredFields?.includes(value)" style="margin-left: 2px"><Star /></el-icon>
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="160" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="success" link size="small" @click="handleDownload(row)">下载</el-button>
            <el-button type="info" link size="small" @click="handlePreview(row)">预览</el-button>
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
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="800px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="模板名称" prop="templateName">
              <el-input v-model="form.templateName" placeholder="请输入模板名称" maxlength="50" show-word-limit />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模板编码">
              <el-input v-model="form.templateCode" disabled placeholder="自动生成" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="模板说明">
          <el-input v-model="form.remark" type="textarea" :rows="2" placeholder="请输入模板说明" maxlength="200" show-word-limit />
        </el-form-item>
        
        <el-divider content-position="left">
          <span class="divider-title">字段映射配置</span>
          <el-button type="primary" link size="small" @click="addStandardFields" style="margin-left: 12px">
            <el-icon><Plus /></el-icon>添加标准字段
          </el-button>
        </el-divider>
        
        <div class="field-mapping-header">
          <span class="col-excel">Excel列名</span>
          <span class="col-system">系统字段</span>
          <span class="col-required">必填</span>
          <span class="col-action">操作</span>
        </div>
        
        <div class="field-mapping-list">
          <div v-for="(item, index) in fieldMappingList" :key="index" class="mapping-item">
            <el-input 
              v-model="item.excelCol" 
              placeholder="Excel列名" 
              class="col-excel-input"
              maxlength="30"
            />
            <el-select v-model="item.systemField" placeholder="系统字段" class="col-system-input" filterable>
              <el-option-group label="基本信息">
                <el-option label="债务人姓名" value="debtor_name" />
                <el-option label="身份证号" value="debtor_id_card" />
                <el-option label="联系电话" value="debtor_phone" />
                <el-option label="地址" value="debtor_address" />
              </el-option-group>
              <el-option-group label="金额信息">
                <el-option label="欠款金额" value="debt_amount" />
                <el-option label="本金" value="debt_principal" />
                <el-option label="利息" value="debt_interest" />
                <el-option label="违约金/罚息" value="debt_penalty" />
              </el-option-group>
              <el-option-group label="其他信息">
                <el-option label="逾期天数" value="overdue_days" />
                <el-option label="案件编号" value="case_no" />
                <el-option label="备注" value="remark" />
              </el-option-group>
            </el-select>
            <el-checkbox v-model="item.required" class="col-required-check" />
            <el-button type="danger" link @click="removeMapping(index)" class="col-action-btn">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
          
          <div v-if="!fieldMappingList.length" class="empty-fields">
            <el-empty description="暂无字段映射，请添加" :image-size="60" />
          </div>
        </div>
        
        <div class="add-field-btn">
          <el-button type="primary" link @click="addMapping">
            <el-icon><Plus /></el-icon>
            添加字段映射
          </el-button>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="info" @click="handlePreviewForm">预览模板</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="previewVisible" title="模板预览" width="700px">
      <div class="preview-info">
        <p><strong>模板名称：</strong>{{ previewData.templateName }}</p>
        <p><strong>模板编码：</strong>{{ previewData.templateCode }}</p>
        <p v-if="previewData.remark"><strong>说明：</strong>{{ previewData.remark }}</p>
      </div>
      <el-table :data="previewData.fields" border size="small">
        <el-table-column prop="excelCol" label="Excel列名" width="150" />
        <el-table-column prop="systemFieldLabel" label="系统字段" width="120" />
        <el-table-column prop="required" label="必填" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.required ? 'danger' : 'info'" size="small">
              {{ row.required ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sampleValue" label="示例值">
          <template #default="{ row }">
            <span :class="{ 'required-sample': row.required }">{{ row.sampleValue }}</span>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="previewVisible = false">关闭</el-button>
        <el-button type="success" @click="downloadPreviewTemplate">下载此模板</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const templateList = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const previewVisible = ref(false)
const submitting = ref(false)
const formRef = ref()

const queryParams = reactive({
  page: 1,
  perPage: 20
})

const form = reactive({
  id: null,
  templateName: '',
  templateCode: '',
  remark: ''
})

const fieldMappingList = ref([])
const previewData = ref({})

const rules = {
  templateName: [{ required: true, message: '请输入模板名称', trigger: 'blur' }]
}

const dialogTitle = computed(() => form.id ? '编辑模板' : '新增模板')

const fieldLabels = {
  debtor_name: '债务人姓名',
  debtor_id_card: '身份证号',
  debtor_phone: '联系电话',
  debtor_address: '地址',
  debt_amount: '欠款金额',
  debt_principal: '本金',
  debt_interest: '利息',
  debt_penalty: '违约金/罚息',
  overdue_days: '逾期天数',
  case_no: '案件编号',
  remark: '备注'
}

const sampleValues = {
  debtor_name: '张三',
  debtor_id_card: '110101199001011234',
  debtor_phone: '13800138000',
  debtor_address: '北京市朝阳区XX路XX号',
  debt_amount: '10000.00',
  debt_principal: '8000.00',
  debt_interest: '1500.00',
  debt_penalty: '500.00',
  overdue_days: '30',
  case_no: 'CASE2024001',
  remark: '备注信息'
}

const getFieldLabel = (field) => fieldLabels[field] || field

const generateTemplateCode = () => {
  if (!form.id) {
    const timestamp = Date.now().toString().slice(-8)
    form.templateCode = `TPL${timestamp}`
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({ url: '/template/list', method: 'get', params: queryParams })
    if (res.code === 0) {
      templateList.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  form.id = null
  form.templateName = ''
  form.templateCode = ''
  form.remark = ''
  generateTemplateCode()
  fieldMappingList.value = []
  dialogVisible.value = true
}

const addStandardFields = () => {
  const standardFields = [
    { excelCol: '债务人姓名', systemField: 'debtor_name', required: true },
    { excelCol: '身份证号', systemField: 'debtor_id_card', required: false },
    { excelCol: '联系电话', systemField: 'debtor_phone', required: true },
    { excelCol: '地址', systemField: 'debtor_address', required: false },
    { excelCol: '欠款金额', systemField: 'debt_amount', required: true },
    { excelCol: '本金', systemField: 'debt_principal', required: false },
    { excelCol: '利息', systemField: 'debt_interest', required: false },
    { excelCol: '逾期天数', systemField: 'overdue_days', required: false }
  ]
  
  standardFields.forEach(field => {
    if (!fieldMappingList.value.find(f => f.systemField === field.systemField)) {
      fieldMappingList.value.push({ ...field })
    }
  })
}

const handleEdit = (row) => {
  form.id = row.id
  form.templateName = row.templateName
  form.templateCode = row.templateCode || ''
  form.remark = row.remark || ''
  
  fieldMappingList.value = []
  if (row.fieldMapping) {
    const requiredFields = row.requiredFields || []
    for (const [excelCol, systemField] of Object.entries(row.fieldMapping)) {
      fieldMappingList.value.push({ 
        excelCol, 
        systemField,
        required: requiredFields.includes(systemField)
      })
    }
  }
  
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该模板吗？', '提示', { type: 'warning' })
    const res = await request({ url: `/template/delete/${row.id}`, method: 'delete' })
    if (res.code === 0) {
      ElMessage.success('删除成功')
      fetchData()
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const handleDownload = async (row) => {
  try {
    const token = localStorage.getItem('case_token')
    const response = await fetch(`/api/template/download/${row.id}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('下载失败')
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${row.templateName}.xlsx`
    a.click()
    window.URL.revokeObjectURL(url)
  } catch (e) {
    ElMessage.error('下载失败')
  }
}

const handleDownloadStandard = async () => {
  try {
    const token = localStorage.getItem('case_token')
    const response = await fetch('/api/template/download-standard', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('下载失败')
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = '标准导入模板.xlsx'
    a.click()
    window.URL.revokeObjectURL(url)
  } catch (e) {
    ElMessage.error('下载失败')
  }
}

const handlePreview = (row) => {
  const fields = []
  const requiredFields = row.requiredFields || []
  
  if (row.fieldMapping) {
    for (const [excelCol, systemField] of Object.entries(row.fieldMapping)) {
      fields.push({
        excelCol,
        systemField,
        systemFieldLabel: getFieldLabel(systemField),
        required: requiredFields.includes(systemField),
        sampleValue: sampleValues[systemField] || ''
      })
    }
  }
  
  previewData.value = {
    templateName: row.templateName,
    templateCode: row.templateCode,
    remark: row.remark,
    fields
  }
  previewVisible.value = true
}

const handlePreviewForm = () => {
  const fields = fieldMappingList.value
    .filter(item => item.excelCol && item.systemField)
    .map(item => ({
      excelCol: item.excelCol,
      systemField: item.systemField,
      systemFieldLabel: getFieldLabel(item.systemField),
      required: item.required,
      sampleValue: sampleValues[item.systemField] || ''
    }))
  
  if (!fields.length) {
    ElMessage.warning('请至少添加一个字段映射')
    return
  }
  
  previewData.value = {
    templateName: form.templateName || '新模板',
    templateCode: form.templateCode,
    remark: form.remark,
    fields
  }
  previewVisible.value = true
}

const downloadPreviewTemplate = async () => {
  const fieldMapping = {}
  const requiredFields = []
  
  previewData.value.fields.forEach(field => {
    fieldMapping[field.excelCol] = field.systemField
    if (field.required) {
      requiredFields.push(field.systemField)
    }
  })
  
  try {
    const token = localStorage.getItem('case_token')
    const params = new URLSearchParams()
    params.append('template_name', previewData.value.templateName)
    params.append('field_mapping', JSON.stringify(fieldMapping))
    params.append('required_fields', JSON.stringify(requiredFields))
    
    const response = await fetch(`/api/template/download-custom?${params.toString()}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('下载失败')
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${previewData.value.templateName}.xlsx`
    a.click()
    window.URL.revokeObjectURL(url)
  } catch (e) {
    ElMessage.error('下载失败')
  }
}

const addMapping = () => {
  fieldMappingList.value.push({ excelCol: '', systemField: '', required: false })
}

const removeMapping = (index) => {
  fieldMappingList.value.splice(index, 1)
}

const submitForm = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return
  
  const validFields = fieldMappingList.value.filter(item => item.excelCol && item.systemField)
  if (!validFields.length) {
    ElMessage.warning('请至少添加一个字段映射')
    return
  }
  
  const fieldMapping = {}
  const requiredFields = []
  
  validFields.forEach(item => {
    fieldMapping[item.excelCol] = item.systemField
    if (item.required) {
      requiredFields.push(item.systemField)
    }
  })
  
  submitting.value = true
  try {
    const data = {
      templateName: form.templateName,
      templateCode: form.templateCode,
      remark: form.remark,
      fieldMapping,
      requiredFields
    }
    
    const url = form.id ? `/template/update/${form.id}` : '/template/create'
    const method = form.id ? 'put' : 'post'
    
    const res = await request({ url, method, data })
    if (res.code === 0) {
      ElMessage.success(form.id ? '更新成功' : '创建成功')
      dialogVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.template-management {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.field-tags {
  display: flex;
  flex-wrap: wrap;
}

.divider-title {
  font-weight: 500;
}

.field-mapping-header {
  display: flex;
  align-items: center;
  padding: 10px 12px;
  background: #f5f7fa;
  border-radius: 4px 4px 0 0;
  font-size: 13px;
  font-weight: 500;
  color: #606266;
  border: 1px solid #ebeef5;
  border-bottom: none;
}

.col-excel {
  width: 200px;
}

.col-system {
  width: 200px;
  margin-left: 10px;
}

.col-required {
  width: 60px;
  text-align: center;
  margin-left: 10px;
}

.col-action {
  width: 60px;
  text-align: center;
  margin-left: 10px;
}

.field-mapping-list {
  border: 1px solid #ebeef5;
  border-radius: 0 0 4px 4px;
  max-height: 300px;
  overflow-y: auto;
}

.mapping-item {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  border-bottom: 1px solid #ebeef5;
}

.mapping-item:last-child {
  border-bottom: none;
}

.mapping-item:hover {
  background-color: #f5f7fa;
}

.col-excel-input {
  width: 200px;
}

.col-system-input {
  width: 200px;
  margin-left: 10px;
}

.col-required-check {
  width: 60px;
  margin-left: 10px;
  justify-content: center;
}

.col-action-btn {
  width: 60px;
  margin-left: 10px;
  justify-content: center;
}

.empty-fields {
  padding: 20px;
}

.add-field-btn {
  padding: 12px;
  border: 1px dashed #dcdfe6;
  border-radius: 4px;
  margin-top: 12px;
  text-align: center;
}

.preview-info {
  margin-bottom: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.preview-info p {
  margin: 4px 0;
}

.required-sample {
  color: #f56c6c;
  font-weight: 500;
}

.el-divider {
  margin: 20px 0;
}
</style>
