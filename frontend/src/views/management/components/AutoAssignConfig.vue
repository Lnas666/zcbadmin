<template>
  <div class="auto-assign-config">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>自动分配规则配置</span>
          <el-button type="primary" size="small" @click="addRule">
            <el-icon><Plus /></el-icon>添加规则
          </el-button>
        </div>
      </template>
      
      <el-table :data="ruleList" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="ruleName" label="规则名称" width="150" />
        <el-table-column label="规则类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getRuleTypeTag(row.ruleType)">{{ getRuleTypeText(row.ruleType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="规则条件" min-width="200">
          <template #default="{ row }">
            <span v-if="row.ruleType === 'amount'">
              金额 {{ row.minAmount }} - {{ row.maxAmount }} 元
            </span>
            <span v-else-if="row.ruleType === 'overdue'">
              逾期 {{ row.minDays }} - {{ row.maxDays }} 天
            </span>
            <span v-else-if="row.ruleType === 'region'">
              {{ row.regions?.join('、') || '全部地区' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="assignTo" label="分配给" width="120">
          <template #default="{ row }">
            {{ getUserName(row.assignTo) }}
          </template>
        </el-table-column>
        <el-table-column label="优先级" width="80" align="center">
          <template #default="{ row }">
            <el-tag type="warning">{{ row.priority }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-switch v-model="row.enabled" @change="toggleRule(row)" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="editRule(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="deleteRule(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <el-dialog v-model="ruleDialogVisible" :title="ruleForm.id ? '编辑规则' : '添加规则'" width="600px">
      <el-form :model="ruleForm" :rules="ruleFormRules" ref="ruleFormRef" label-width="100px">
        <el-form-item label="规则名称" prop="ruleName">
          <el-input v-model="ruleForm.ruleName" placeholder="请输入规则名称" />
        </el-form-item>
        
        <el-form-item label="规则类型" prop="ruleType">
          <el-radio-group v-model="ruleForm.ruleType">
            <el-radio value="amount">按金额</el-radio>
            <el-radio value="overdue">按逾期天数</el-radio>
            <el-radio value="region">按地区</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item v-if="ruleForm.ruleType === 'amount'" label="金额范围">
          <el-row :gutter="10">
            <el-col :span="11">
              <el-input-number v-model="ruleForm.minAmount" :min="0" placeholder="最小金额" style="width: 100%" />
            </el-col>
            <el-col :span="2" style="text-align: center;">-</el-col>
            <el-col :span="11">
              <el-input-number v-model="ruleForm.maxAmount" :min="0" placeholder="最大金额" style="width: 100%" />
            </el-col>
          </el-row>
        </el-form-item>
        
        <el-form-item v-if="ruleForm.ruleType === 'overdue'" label="逾期天数">
          <el-row :gutter="10">
            <el-col :span="11">
              <el-input-number v-model="ruleForm.minDays" :min="0" placeholder="最小天数" style="width: 100%" />
            </el-col>
            <el-col :span="2" style="text-align: center;">-</el-col>
            <el-col :span="11">
              <el-input-number v-model="ruleForm.maxDays" :min="0" placeholder="最大天数" style="width: 100%" />
            </el-col>
          </el-row>
        </el-form-item>
        
        <el-form-item v-if="ruleForm.ruleType === 'region'" label="选择地区">
          <el-select v-model="ruleForm.regions" multiple placeholder="选择地区" style="width: 100%">
            <el-option v-for="region in regionList" :key="region" :label="region" :value="region" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="分配给" prop="assignTo">
          <el-select v-model="ruleForm.assignTo" placeholder="选择人员" style="width: 100%" filterable>
            <el-option v-for="user in memberList" :key="user.id" :label="user.realName" :value="user.id" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="优先级" prop="priority">
          <el-input-number v-model="ruleForm.priority" :min="1" :max="100" />
          <span style="color: #909399; font-size: 12px; margin-left: 10px;">数字越小优先级越高</span>
        </el-form-item>
        
        <el-form-item label="启用">
          <el-switch v-model="ruleForm.enabled" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="ruleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRule" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/utils/request'
import log from '@/utils/log'

const props = defineProps({
  projectId: {
    type: [Number, String],
    required: true
  }
})

const ruleList = ref([])
const memberList = ref([])
const ruleDialogVisible = ref(false)
const submitLoading = ref(false)
const ruleFormRef = ref(null)

const ruleForm = ref({
  id: null,
  ruleName: '',
  ruleType: 'amount',
  minAmount: 0,
  maxAmount: 0,
  minDays: 0,
  maxDays: 0,
  regions: [],
  assignTo: null,
  priority: 10,
  enabled: true
})

const ruleFormRules = {
  ruleName: [{ required: true, message: '请输入规则名称', trigger: 'blur' }],
  ruleType: [{ required: true, message: '请选择规则类型', trigger: 'change' }],
  assignTo: [{ required: true, message: '请选择分配人员', trigger: 'change' }]
}

const regionList = ref([
  '北京', '上海', '广州', '深圳', '杭州', '南京', '武汉', '成都', 
  '重庆', '西安', '苏州', '天津', '长沙', '郑州', '青岛', '大连'
])

const getRuleTypeText = (type) => {
  const map = { amount: '按金额', overdue: '按逾期', region: '按地区' }
  return map[type] || type
}

const getRuleTypeTag = (type) => {
  const map = { amount: 'primary', overdue: 'warning', region: 'success' }
  return map[type] || 'info'
}

const getUserName = (userId) => {
  const user = memberList.value.find(u => u.id === userId)
  return user?.realName || '-'
}

const fetchRules = async () => {
  try {
    const res = await request({
      url: '/assign-rule/list',
      method: 'get',
      params: { projectId: props.projectId }
    })
    ruleList.value = res.data || []
  } catch (e) {
    log.error('获取分配规则失败', e)
  }
}

const fetchMembers = async () => {
  try {
    const res = await request({
      url: '/member/list',
      method: 'get',
      params: { projectId: props.projectId }
    })
    memberList.value = res.data || []
  } catch (e) {
    log.error('获取项目成员失败', e)
  }
}

const addRule = () => {
  ruleForm.value = {
    id: null,
    ruleName: '',
    ruleType: 'amount',
    minAmount: 0,
    maxAmount: 0,
    minDays: 0,
    maxDays: 0,
    regions: [],
    assignTo: null,
    priority: 10,
    enabled: true
  }
  ruleDialogVisible.value = true
}

const editRule = (row) => {
  ruleForm.value = { ...row }
  ruleDialogVisible.value = true
}

const deleteRule = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该规则吗？', '提示', { type: 'warning' })
    
    await request({
      url: `/assign-rule/delete/${row.id}`,
      method: 'delete'
    })
    
    ElMessage.success('删除成功')
    fetchRules()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}

const toggleRule = async (row) => {
  try {
    await request({
      url: `/assign-rule/update/${row.id}`,
      method: 'put',
      data: { enabled: row.enabled }
    })
    ElMessage.success('更新成功')
  } catch (e) {
    ElMessage.error(e.message || '更新失败')
    row.enabled = !row.enabled
  }
}

const submitRule = async () => {
  if (!ruleFormRef.value) return
  
  await ruleFormRef.value.validate()
  
  submitLoading.value = true
  try {
    const url = ruleForm.value.id 
      ? `/assign-rule/update/${ruleForm.value.id}`
      : '/assign-rule/create'
    
    await request({
      url,
      method: ruleForm.value.id ? 'put' : 'post',
      data: {
        ...ruleForm.value,
        projectId: props.projectId
      }
    })
    
    ElMessage.success(ruleForm.value.id ? '更新成功' : '添加成功')
    ruleDialogVisible.value = false
    fetchRules()
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchRules()
  fetchMembers()
})
</script>

<style scoped>
.auto-assign-config {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
