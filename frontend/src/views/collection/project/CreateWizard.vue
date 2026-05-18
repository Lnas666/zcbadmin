<template>
  <el-dialog 
    v-model="visible" 
    title="创建项目" 
    width="900px" 
    :close-on-click-modal="false"
    destroy-on-close
    @closed="handleClose"
  >
    <el-steps :active="currentStep" finish-status="success" simple style="margin-bottom: 20px">
      <el-step title="基本信息" />
      <el-step title="字段选择" />
      <el-step title="编号规则" />
      <el-step title="项目成员" />
    </el-steps>
    
    <div class="step-content">
      <div v-show="currentStep === 0" class="step-form">
        <el-form ref="basicFormRef" :model="basicForm" :rules="basicRules" label-width="100px">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="项目名称" prop="projectName">
                <el-input v-model="basicForm.projectName" placeholder="请输入项目名称" maxlength="50" show-word-limit />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="项目类型" prop="projectType">
                <el-select v-model="basicForm.projectType" placeholder="请选择" style="width: 100%">
                  <el-option label="信用卡" value="信用卡" />
                  <el-option label="贷款" value="贷款" />
                  <el-option label="其他" value="其他" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="负责人" prop="managerId">
                <el-select v-model="basicForm.managerId" placeholder="请选择负责人" filterable style="width: 100%">
                  <el-option v-for="m in managerList" :key="m.id" :label="m.realName" :value="m.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="项目状态">
                <el-radio-group v-model="basicForm.projectStatus">
                  <el-radio :value="1">进行中</el-radio>
                  <el-radio :value="2">已结束</el-radio>
                </el-radio-group>
              </el-form-item>
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="开始日期" prop="startDate">
                <el-date-picker v-model="basicForm.startDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="结束日期">
                <el-date-picker v-model="basicForm.endDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="备注">
            <el-input v-model="basicForm.remark" type="textarea" :rows="2" placeholder="请输入备注" maxlength="200" show-word-limit />
          </el-form-item>
        </el-form>
      </div>
      
      <div v-show="currentStep === 1" class="step-form">
        <el-alert type="info" :closable="false" style="margin-bottom: 16px">
          <template #title>
            从全局字段库选择项目需要的字段，导入案件时将使用这些字段进行数据校验
          </template>
        </el-alert>
        
        <div class="field-toolbar">
          <el-button type="primary" size="small" @click="selectAllFields">
            <el-icon><Check /></el-icon>
            全选
          </el-button>
          <el-button size="small" @click="clearSelectedFields">
            <el-icon><Close /></el-icon>
            清空
          </el-button>
          <el-button type="success" size="small" @click="loadDefaultFields">
            <el-icon><Download /></el-icon>
            加载默认字段
          </el-button>
        </div>
        
        <div class="field-list" v-loading="fieldLoading">
          <el-checkbox-group v-model="selectedFieldCodes">
            <div class="field-category" v-for="category in fieldCategories" :key="category.name">
              <div class="category-title">{{ category.name }}</div>
              <div class="category-fields">
                <el-checkbox 
                  v-for="field in category.fields" 
                  :key="field.fieldCode" 
                  :value="field.fieldCode"
                  :label="field.fieldCode"
                  class="field-checkbox"
                >
                  <div class="field-info">
                    <span class="field-name">{{ field.fieldName }}</span>
                    <el-tag v-if="field.isRequired" type="danger" size="small">必填</el-tag>
                    <span class="field-type">{{ getFieldTypeName(field.fieldType) }}</span>
                  </div>
                </el-checkbox>
              </div>
            </div>
          </el-checkbox-group>
        </div>
        
        <div class="selected-summary">
          <span>已选择 <strong>{{ selectedFieldCodes.length }}</strong> 个字段</span>
        </div>
      </div>
      
      <div v-show="currentStep === 2" class="step-form">
        <el-form label-width="100px">
          <el-form-item label="编号规则">
            <el-select v-model="selectedNoRuleId" placeholder="自动生成（不选择规则）" style="width: 300px" clearable>
              <el-option v-for="rule in noRuleList" :key="rule.id" :label="rule.ruleName" :value="rule.id">
                <div style="display: flex; justify-content: space-between;">
                  <span>{{ rule.ruleName }}</span>
                  <el-tag size="small" type="info">{{ rule.prefix || '无前缀' }}</el-tag>
                </div>
              </el-option>
            </el-select>
          </el-form-item>
          
          <div v-if="selectedNoRule" class="rule-preview">
            <el-divider content-position="left">规则预览</el-divider>
            <el-descriptions :column="2" border size="small">
              <el-descriptions-item label="规则名称">{{ selectedNoRule.ruleName }}</el-descriptions-item>
              <el-descriptions-item label="前缀">{{ selectedNoRule.prefix || '无' }}</el-descriptions-item>
              <el-descriptions-item label="日期格式">{{ selectedNoRule.dateFormat || '无' }}</el-descriptions-item>
              <el-descriptions-item label="序号位数">{{ selectedNoRule.seqLength }}位</el-descriptions-item>
              <el-descriptions-item label="重置周期">{{ getResetCycleText(selectedNoRule.resetCycle) }}</el-descriptions-item>
              <el-descriptions-item label="分隔符">{{ selectedNoRule.sepChar || '无' }}</el-descriptions-item>
            </el-descriptions>
            <div class="preview-example">
              <span>编号示例：</span>
              <el-tag type="success" size="large">{{ buildNoRuleExample(selectedNoRule) }}</el-tag>
            </div>
          </div>
          
          <div v-else class="default-tip">
            <el-alert type="info" :closable="false">
              <template #title>
                不选择编号规则时，系统将自动生成编号（格式：项目编码+日期+序号）
              </template>
            </el-alert>
          </div>
        </el-form>
      </div>
      
      <div v-show="currentStep === 3" class="step-form">
        <el-form label-width="100px">
          <el-form-item label="项目组员">
            <el-select 
              v-model="memberIds" 
              multiple 
              placeholder="请选择项目组员" 
              filterable 
              style="width: 100%"
            >
              <el-option 
                v-for="m in memberList" 
                :key="m.id" 
                :label="m.realName" 
                :value="m.id"
                :disabled="m.id === basicForm.managerId"
              >
                <span>{{ m.realName }}</span>
                <el-tag v-if="m.id === basicForm.managerId" size="small" type="warning" style="margin-left: 8px">负责人</el-tag>
              </el-option>
            </el-select>
          </el-form-item>
          
          <el-alert type="info" :closable="false" style="margin-top: 10px">
            <template #title>
              项目负责人将自动拥有管理员权限，组员默认拥有普通成员权限
            </template>
          </el-alert>
        </el-form>
      </div>
    </div>
    
    <template #footer>
      <div style="display: flex; justify-content: space-between; width: 100%;">
        <el-button v-if="currentStep > 0" @click="prevStep">上一步</el-button>
        <div v-else></div>
        <div>
          <el-button @click="handleClose">取消</el-button>
          <el-button v-if="currentStep < 3" type="primary" @click="nextStep">下一步</el-button>
          <el-button v-else type="primary" @click="handleSubmit" :loading="submitting">创建项目</el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Check, Close, Download } from '@element-plus/icons-vue'
import request from '@/utils/request'

const props = defineProps({
  modelValue: Boolean
})

const emit = defineEmits(['update:modelValue', 'success'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const currentStep = ref(0)
const submitting = ref(false)
const managerList = ref([])
const memberList = ref([])
const noRuleList = ref([])
const allFieldList = ref([])
const fieldLoading = ref(false)

const basicFormRef = ref()

const basicForm = reactive({
  projectName: '',
  projectType: '',
  managerId: null,
  projectStatus: 1,
  startDate: '',
  endDate: '',
  remark: ''
})

const basicRules = {
  projectName: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  managerId: [{ required: true, message: '请选择负责人', trigger: 'change' }]
}

const selectedFieldCodes = ref([])
const selectedNoRuleId = ref(null)
const memberIds = ref([])

const selectedNoRule = computed(() => {
  if (!selectedNoRuleId.value) return null
  return noRuleList.value.find(r => r.id === selectedNoRuleId.value)
})

const fieldCategories = computed(() => {
  const categories = [
    { name: '基本信息', codes: ['debtor_name', 'debtor_id_card', 'debtor_phone', 'debtor_address', 'home_address', 'work_unit'] },
    { name: '金额信息', codes: ['debt_amount', 'debt_principal', 'debt_interest', 'debt_penalty'] },
    { name: '案件信息', codes: ['case_no', 'overdue_days', 'case_status', 'case_stage', 'entrust_date', 'due_date'] },
    { name: '其他信息', codes: ['remark', 'bank_name', 'bank_account', 'emergency_contact', 'emergency_phone'] }
  ]
  
  return categories.map(cat => ({
    name: cat.name,
    fields: allFieldList.value.filter(f => cat.codes.includes(f.fieldCode))
  })).filter(cat => cat.fields.length > 0)
})

const getFieldTypeName = (type) => {
  const types = {
    text: '文本',
    textarea: '多行文本',
    number: '数字',
    money: '金额',
    date: '日期',
    datetime: '时间',
    phone: '手机号',
    idcard: '身份证',
    email: '邮箱',
    bankcard: '银行卡号',
    address: '地址',
    select: '选择框',
    boolean: '布尔值'
  }
  return types[type] || '文本'
}

const getResetCycleText = (cycle) => {
  const texts = { none: '不重置', daily: '每日', monthly: '每月', yearly: '每年' }
  return texts[cycle] || '不重置'
}

const buildNoRuleExample = (rule) => {
  if (!rule) return ''
  const now = new Date()
  const seqStr = String(rule.startSeq || 1).padStart(rule.seqLength || 4, '0')
  let dateStr = ''
  if (rule.dateFormat) {
    dateStr = rule.dateFormat
      .replace('YYYY', String(now.getFullYear()))
      .replace('MM', String(now.getMonth() + 1).padStart(2, '0'))
      .replace('DD', String(now.getDate()).padStart(2, '0'))
  }
  const parts = []
  if (rule.prefix) parts.push(rule.prefix)
  if (dateStr) parts.push(dateStr)
  parts.push(seqStr)
  return rule.sepChar ? parts.join(rule.sepChar) : parts.join('')
}

const fetchManagerList = async () => {
  try {
    const res = await request({ url: '/project/managers', method: 'get' })
    if (res.code === 0) {
      managerList.value = res.data || []
      memberList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchNoRules = async () => {
  try {
    const res = await request({ url: '/case/no-rule', method: 'get' })
    if (res.code === 0) {
      noRuleList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchAllFields = async () => {
  fieldLoading.value = true
  try {
    const res = await request({ url: '/case/field-config', method: 'get' })
    if (res.code === 0) {
      allFieldList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  } finally {
    fieldLoading.value = false
  }
}

const selectAllFields = () => {
  selectedFieldCodes.value = allFieldList.value.map(f => f.fieldCode)
}

const clearSelectedFields = () => {
  selectedFieldCodes.value = []
}

const loadDefaultFields = () => {
  selectedFieldCodes.value = [
    'debtor_name', 'debtor_id_card', 'debtor_phone', 'debtor_address',
    'debt_amount', 'debt_principal', 'debt_interest', 'debt_penalty',
    'overdue_days', 'case_no', 'remark'
  ]
}

const prevStep = () => {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}

const nextStep = async () => {
  if (currentStep.value === 0) {
    if (!basicFormRef.value) return
    const valid = await basicFormRef.value.validate().catch(() => false)
    if (!valid) return
  }
  
  if (currentStep.value === 1) {
    if (selectedFieldCodes.value.length === 0) {
      ElMessage.warning('请至少选择一个字段')
      return
    }
  }
  
  currentStep.value++
}

const handleSubmit = async () => {
  submitting.value = true
  try {
    const selectedFields = allFieldList.value
      .filter(f => selectedFieldCodes.value.includes(f.fieldCode))
      .map(f => ({
        fieldCode: f.fieldCode,
        fieldName: f.fieldName,
        fieldType: f.fieldType,
        required: f.isRequired
      }))
    
    const data = {
      ...basicForm,
      memberIds: memberIds.value,
      fieldTemplate: selectedFields,
      noRuleId: selectedNoRuleId.value
    }
    
    const res = await request({
      url: '/project/create',
      method: 'post',
      data
    })
    
    if (res.code === 0) {
      ElMessage.success('项目创建成功')
      emit('success')
      handleClose()
    } else {
      ElMessage.error(res.message || '创建失败')
    }
  } catch (e) {
    ElMessage.error('创建失败')
  } finally {
    submitting.value = false
  }
}

const handleClose = () => {
  currentStep.value = 0
  basicForm.projectName = ''
  basicForm.projectType = ''
  basicForm.managerId = null
  basicForm.projectStatus = 1
  basicForm.startDate = ''
  basicForm.endDate = ''
  basicForm.remark = ''
  selectedFieldCodes.value = []
  selectedNoRuleId.value = null
  memberIds.value = []
  emit('update:modelValue', false)
}

onMounted(() => {
  fetchManagerList()
  fetchNoRules()
  fetchAllFields()
})
</script>

<style scoped>
.step-content {
  min-height: 300px;
  padding: 20px 0;
}

.step-form {
  max-height: 400px;
  overflow-y: auto;
}

.field-toolbar {
  margin-bottom: 16px;
  display: flex;
  gap: 8px;
}

.field-list {
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 16px;
  max-height: 280px;
  overflow-y: auto;
}

.field-category {
  margin-bottom: 16px;
}

.field-category:last-child {
  margin-bottom: 0;
}

.category-title {
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
  padding-bottom: 4px;
  border-bottom: 1px solid #ebeef5;
}

.category-fields {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.field-checkbox {
  margin-right: 0;
}

.field-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.field-name {
  font-weight: 500;
}

.field-type {
  color: #909399;
  font-size: 12px;
}

.selected-summary {
  margin-top: 12px;
  padding: 8px 12px;
  background: #f0f9eb;
  border-radius: 4px;
  color: #67C23A;
}

.rule-preview {
  margin-top: 16px;
}

.preview-example {
  margin-top: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.default-tip {
  margin-top: 16px;
}
</style>
