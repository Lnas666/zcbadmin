<template>
  <div class="project-management">
    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane label="提成设置" name="commission">
        <el-card shadow="never">
          <el-form :model="commissionForm" label-width="120px">
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="基础提成比例">
                  <el-input-number v-model="commissionForm.commissionRate" :min="0" :max="100" :precision="2" :step="1" style="width: 100%" />
                  <span style="margin-left: 8px; color: #909399;">%</span>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="起诉扣减比例">
                  <el-input-number v-model="commissionForm.lawsuitCommissionReduce" :min="0" :max="100" :precision="2" :step="1" style="width: 100%" />
                  <span style="margin-left: 8px; color: #909399;">%</span>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="说明">
                  <span style="color: #909399; font-size: 12px;">起诉案件提成 = 基础提成 - 起诉扣减</span>
                </el-form-item>
              </el-col>
            </el-row>
            <el-divider content-position="left">利息提成设置</el-divider>
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="启用利息提成">
                  <el-switch v-model="commissionForm.interestCommissionEnabled" :active-value="1" :inactive-value="0" />
                  <span style="margin-left: 8px; color: #909399; font-size: 12px;">开启后可单独设置利息提成比例</span>
                </el-form-item>
              </el-col>
              <el-col :span="8" v-if="commissionForm.interestCommissionEnabled === 1">
                <el-form-item label="利息提成比例">
                  <el-input-number v-model="commissionForm.interestCommissionRate" :min="0" :max="100" :precision="2" :step="1" style="width: 100%" />
                  <span style="margin-left: 8px; color: #909399;">%</span>
                </el-form-item>
              </el-col>
              <el-col :span="8" v-if="commissionForm.interestCommissionEnabled === 1">
                <el-form-item label="说明">
                  <span style="color: #909399; font-size: 12px;">本息分离时：本金提成 + 利息提成</span>
                </el-form-item>
              </el-col>
            </el-row>
            <el-divider content-position="left">提成规则配置</el-divider>
            <el-table :data="commissionForm.commissionRules" size="small" border>
              <el-table-column label="规则名称" width="150">
                <template #default="{ row }">
                  <el-input v-model="row.name" placeholder="规则名称" />
                </template>
              </el-table-column>
              <el-table-column label="适用条件" width="200">
                <template #default="{ row }">
                  <el-select v-model="row.condition" placeholder="选择条件" style="width: 100%">
                    <el-option label="正常催收" value="normal" />
                    <el-option label="已起诉" value="lawsuit" />
                    <el-option label="外访回款" value="visit" />
                    <el-option label="全额回款" value="full" />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column label="提成比例(%)" width="120">
                <template #default="{ row }">
                  <el-input-number v-model="row.rate" :min="0" :max="100" :precision="2" :controls="false" style="width: 100%" />
                </template>
              </el-table-column>
              <el-table-column label="说明">
                <template #default="{ row }">
                  <el-input v-model="row.description" placeholder="规则说明" />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80">
                <template #default="{ $index }">
                  <el-button type="danger" link size="small" @click="removeCommissionRule($index)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <el-button type="primary" link size="small" style="margin-top: 10px" @click="addCommissionRule">
              <el-icon><Plus /></el-icon>添加规则
            </el-button>
          </el-form>
          <div style="margin-top: 20px; text-align: right;">
            <el-button type="primary" @click="handleSaveCommission" :loading="commissionLoading">保存提成设置</el-button>
          </div>
        </el-card>
      </el-tab-pane>
      
      <el-tab-pane label="人员管理" name="members">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>项目人员 ({{ memberList.length }}人)</span>
              <div>
                <el-button type="primary" size="small" @click="handleAddMember"><el-icon><Plus /></el-icon>添加人员</el-button>
              </div>
            </div>
          </template>
          <el-table :data="memberList" size="small" border stripe>
            <el-table-column prop="userName" label="姓名" width="100" />
            <el-table-column prop="deptName" label="部门" width="120" />
            <el-table-column prop="roleName" label="角色" width="100" />
            <el-table-column prop="caseCount" label="负责案件" width="90" align="center" />
            <el-table-column label="还款金额" width="120" align="right">
              <template #default="{ row }">
                {{ formatMoney(row.paymentAmount) }}
              </template>
            </el-table-column>
            <el-table-column label="出勤率" width="120" align="center">
              <template #default="{ row }">
                <el-progress :percentage="row.attendanceRate || 0" :stroke-width="10" />
              </template>
            </el-table-column>
            <el-table-column prop="joinTime" label="加入时间" width="110" />
            <el-table-column label="状态" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
                  {{ row.status === 1 ? '在职' : '离职' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="handleEditMember(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleRemoveMember(row)">移除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>
      
      <el-tab-pane label="案件列表" name="cases">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span>案件列表</span>
              <div style="display: flex; gap: 10px;">
                <el-input v-model="searchKeyword" placeholder="搜索案件" style="width: 200px" clearable @keyup.enter="fetchCaseList" />
                <el-select v-model="caseStatus" placeholder="状态" style="width: 120px" clearable @change="fetchCaseList">
                  <el-option label="待处理" :value="0" />
                  <el-option label="跟进中" :value="1" />
                  <el-option label="已还款" :value="2" />
                  <el-option label="已结案" :value="3" />
                </el-select>
                <el-button type="primary" size="small" @click="fetchCaseList">查询</el-button>
              </div>
            </div>
          </template>
          <el-table :data="caseList" size="small" border stripe v-loading="caseLoading">
            <el-table-column prop="caseNo" label="案件编号" width="130" />
            <el-table-column prop="debtorName" label="客户" width="100" />
            <el-table-column label="欠款金额" width="120" align="right">
              <template #default="{ row }">
                {{ formatMoney(row.debtAmount) }}
              </template>
            </el-table-column>
            <el-table-column label="已还款" width="120" align="right">
              <template #default="{ row }">
                <span style="color: #67c23a;">{{ formatMoney(row.paidAmount) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="collectorName" label="催收员" width="90" />
            <el-table-column label="状态" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small">{{ getStatusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="lastFollowTime" label="最近跟进" width="150" />
            <el-table-column prop="assignTime" label="分配时间" width="150" />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewCase(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <el-pagination
            v-model:current-page="casePage"
            v-model:page-size="casePageSize"
            :total="caseTotal"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            style="margin-top: 15px; justify-content: flex-end;"
            @size-change="fetchCaseList"
            @current-change="fetchCaseList"
          />
        </el-card>
      </el-tab-pane>
      
      <el-tab-pane label="案件统计" name="stats">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-card shadow="never">
              <template #header>
                <span>案件状态分布</span>
              </template>
              <div ref="caseChartRef" style="height: 350px;"></div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card shadow="never">
              <template #header>
                <span>案件阶段统计</span>
              </template>
              <div ref="stageChartRef" style="height: 350px;"></div>
            </el-card>
          </el-col>
        </el-row>
      </el-tab-pane>
    </el-tabs>
    
    <el-dialog v-model="memberDialogVisible" :title="memberForm.id ? '编辑人员' : '添加人员'" width="500px" destroy-on-close>
      <el-form :model="memberForm" label-width="80px">
        <el-form-item label="用户" v-if="!memberForm.id">
          <el-select v-model="memberForm.userId" placeholder="选择用户" filterable style="width: 100%">
            <el-option v-for="item in userOptions" :key="item.id" :label="item.realName" :value="item.id">
              <span>{{ item.realName }}</span>
              <span style="color: #909399; font-size: 12px; margin-left: 8px;">{{ item.deptName }}</span>
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="memberForm.role" placeholder="选择角色" style="width: 100%">
            <el-option label="催收员" value="collector" />
            <el-option label="组长" value="leader" />
            <el-option label="外访员" value="visitor" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="memberForm.status">
            <el-radio :value="1">在职</el-radio>
            <el-radio :value="0">离职</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="memberDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveMember">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/utils/request'
import * as echarts from 'echarts'
import log from '@/utils/log'

const props = defineProps({
  projectId: {
    type: [Number, String],
    default: null
  },
  projectData: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['refresh'])

const activeTab = ref('commission')
const memberList = ref([])
const caseList = ref([])
const caseLoading = ref(false)
const casePage = ref(1)
const casePageSize = ref(20)
const caseTotal = ref(0)
const searchKeyword = ref('')
const caseStatus = ref('')

const caseChartRef = ref(null)
const stageChartRef = ref(null)
let caseChart = null
let stageChart = null

const memberDialogVisible = ref(false)
const memberForm = ref({
  id: null,
  userId: null,
  role: 'collector',
  status: 1
})
const userOptions = ref([])

const commissionLoading = ref(false)
const commissionForm = ref({
  commissionRate: 0,
  lawsuitCommissionReduce: 0,
  commissionRules: [],
  interestCommissionEnabled: 0,
  interestCommissionRate: 0
})

const formatMoney = (value) => {
  if (!value && value !== 0) return '0.00'
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getStatusType = (status) => {
  const types = { 0: 'info', 1: 'warning', 2: 'success', 3: 'default' }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = { 0: '待处理', 1: '跟进中', 2: '已还款', 3: '已结案' }
  return texts[status] || '未知'
}

const fetchMembers = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/project/members',
      method: 'get',
      params: { projectId: props.projectId }
    })
    memberList.value = res.data || []
  } catch (e) {
    log.error('获取项目成员失败', e)
  }
}

const fetchCaseList = async () => {
  if (!props.projectId) return
  caseLoading.value = true
  try {
    const res = await request({
      url: '/management/project/cases',
      method: 'get',
      params: {
        projectId: props.projectId,
        page: casePage.value,
        pageSize: casePageSize.value,
        keyword: searchKeyword.value,
        status: caseStatus.value
      }
    })
    caseList.value = res.data?.list || []
    caseTotal.value = res.data?.total || 0
  } catch (e) {
    log.error('获取案件列表失败', e)
  } finally {
    caseLoading.value = false
  }
}

const fetchCaseStats = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: '/management/project/case-stats',
      method: 'get',
      params: { projectId: props.projectId }
    })
    renderCaseChart(res.data || {})
  } catch (e) {
    log.error('获取案件统计失败', e)
  }
}

const renderCaseChart = (data) => {
  if (!caseChartRef.value) return
  if (!caseChart) {
    caseChart = echarts.init(caseChartRef.value)
  }
  
  const option = {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', left: 'left', top: 'center' },
    series: [
      {
        name: '案件状态',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['60%', '50%'],
        data: data.list || [],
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
  caseChart.setOption(option)
}

const fetchUserOptions = async () => {
  try {
    const res = await request({
      url: '/user/list',
      method: 'get',
      params: { perPage: 1000 }
    })
    userOptions.value = res.data?.items || res.data?.list || res.data || []
  } catch (e) {
    log.error('获取用户列表失败', e)
  }
}

const handleAddMember = () => {
  memberForm.value = { id: null, userId: null, role: 'collector', status: 1 }
  fetchUserOptions()
  memberDialogVisible.value = true
}

const handleEditMember = (row) => {
  memberForm.value = { ...row }
  memberDialogVisible.value = true
}

const handleSaveMember = async () => {
  try {
    const url = memberForm.value.id 
      ? `/management/project/member/${memberForm.value.id}`
      : '/management/project/member'
    const method = memberForm.value.id ? 'put' : 'post'
    
    await request({
      url,
      method,
      data: { ...memberForm.value, projectId: props.projectId }
    })
    
    ElMessage.success(memberForm.value.id ? '编辑成功' : '添加成功')
    memberDialogVisible.value = false
    fetchMembers()
    emit('refresh')
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const handleRemoveMember = async (row) => {
  try {
    await ElMessageBox.confirm('确定要移除该人员吗？', '提示', { type: 'warning' })
    
    await request({
      url: `/management/project/member/${row.id}`,
      method: 'delete'
    })
    
    ElMessage.success('移除成功')
    fetchMembers()
    emit('refresh')
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '移除失败')
    }
  }
}

const viewCase = (row) => {
  window.open(`/case/detail/${row.id}`, '_blank')
}

const fetchCommissionSettings = async () => {
  if (!props.projectId) return
  try {
    const res = await request({
      url: `/project/${props.projectId}`,
      method: 'get'
    })
    if (res.code === 0 && res.data) {
      commissionForm.value.commissionRate = res.data.commissionRate || 0
      commissionForm.value.lawsuitCommissionReduce = res.data.lawsuitCommissionReduce || 0
      commissionForm.value.commissionRules = res.data.commissionRules || []
      commissionForm.value.interestCommissionEnabled = res.data.interestCommissionEnabled || 0
      commissionForm.value.interestCommissionRate = res.data.interestCommissionRate || 0
    }
  } catch (e) {
    log.error('获取提成设置失败', e)
  }
}

const handleSaveCommission = async () => {
  if (!props.projectId) {
    ElMessage.warning('项目ID不存在')
    return
  }
  commissionLoading.value = true
  try {
    const res = await request({
      url: `/project/${props.projectId}/commission`,
      method: 'put',
      data: {
        commissionRate: commissionForm.value.commissionRate,
        lawsuitCommissionReduce: commissionForm.value.lawsuitCommissionReduce,
        commissionRules: commissionForm.value.commissionRules,
        interestCommissionEnabled: commissionForm.value.interestCommissionEnabled,
        interestCommissionRate: commissionForm.value.interestCommissionRate
      }
    })
    if (res.code === 0) {
      ElMessage.success('提成设置保存成功')
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (e) {
    log.error('保存提成设置失败', e)
    ElMessage.error(e.message || '保存失败')
  } finally {
    commissionLoading.value = false
  }
}

const addCommissionRule = () => {
  commissionForm.value.commissionRules.push({
    name: '',
    condition: 'normal',
    rate: 0,
    description: ''
  })
}

const removeCommissionRule = (index) => {
  commissionForm.value.commissionRules.splice(index, 1)
}

const fetchData = () => {
  fetchMembers()
  fetchCaseList()
  fetchCaseStats()
  fetchCommissionSettings()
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
.project-management {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
