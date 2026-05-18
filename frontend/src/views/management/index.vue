<template>
  <div class="management-page">
    <el-container>
      <el-aside width="320px" class="project-aside">
        <el-card shadow="never" class="project-list-card">
          <template #header>
            <div class="aside-header">
              <span class="title">项目列表</span>
              <el-button v-if="isSuperAdmin" type="primary" size="small" @click="handleAddProject">
                <el-icon><Plus /></el-icon>
              </el-button>
            </div>
          </template>
          
          <div class="project-search">
            <el-input v-model="projectSearch" placeholder="搜索项目" clearable prefix-icon="Search" />
          </div>
          
          <div class="project-list">
            <div 
              v-for="item in filteredProjectList" 
              :key="item.id" 
              class="project-item"
              :class="{ active: currentProjectId === item.id }"
              @click="selectProject(item)"
            >
              <div class="project-info">
                <div class="project-name">
                  <el-tag :type="getStatusType(item.projectStatus)" size="small" style="margin-right: 8px;">
                    {{ getStatusText(item.projectStatus) }}
                  </el-tag>
                  {{ item.projectName }}
                </div>
                <div class="project-meta">
                  <span v-if="item.managerName"><el-icon><User /></el-icon>{{ item.managerName }}</span>
                  <span v-if="item.totalCases"><el-icon><Document /></el-icon>{{ item.totalCases }}件</span>
                </div>
              </div>
              <div class="project-actions" v-if="isSuperAdmin" @click.stop>
                <el-dropdown trigger="click">
                  <el-button type="primary" link size="small">
                    <el-icon><MoreFilled /></el-icon>
                  </el-button>
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item @click="handleEditProject(item)"><el-icon><Edit /></el-icon>编辑</el-dropdown-item>
                      <el-dropdown-item @click="handleToggleStatus(item)">
                        <el-icon><Switch /></el-icon>{{ item.projectStatus === 1 ? '停用' : '启用' }}
                      </el-dropdown-item>
                      <el-dropdown-item divided @click="handleDeleteProject(item)"><el-icon><Delete /></el-icon>删除</el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
              </div>
            </div>
            
            <el-empty v-if="filteredProjectList.length === 0" description="暂无项目" :image-size="80" />
          </div>
        </el-card>
      </el-aside>
      
      <el-main class="project-main">
        <template v-if="currentProject">
          <div class="project-header">
            <div class="header-left">
              <h2 class="project-title">{{ currentProject.projectName }}</h2>
              <div class="project-tags">
                <el-tag :type="getStatusType(currentProject.projectStatus)">{{ getStatusText(currentProject.projectStatus) }}</el-tag>
                <el-tag type="info" v-if="currentProject.projectType">{{ currentProject.projectType }}</el-tag>
              </div>
            </div>
            <div class="header-right">
              <el-button-group>
                <el-button size="small" @click="activeTab = 'business'" :type="activeTab === 'business' ? 'primary' : ''">
                  <el-icon><TrendCharts /></el-icon>业务管理
                </el-button>
                <el-button size="small" @click="activeTab = 'project'" :type="activeTab === 'project' ? 'primary' : ''">
                  <el-icon><Setting /></el-icon>项目设置
                </el-button>
              </el-button-group>
            </div>
          </div>
          
          <div class="project-stats">
            <el-row :gutter="16">
              <el-col :span="4">
                <div class="stat-item">
                  <div class="stat-icon" style="background: #1e3a5f;">
                    <el-icon><Document /></el-icon>
                  </div>
                  <div class="stat-content">
                    <div class="stat-value">{{ projectStats.caseCount || 0 }}</div>
                    <div class="stat-label">案件总数</div>
                  </div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="stat-item">
                  <div class="stat-icon" style="background: #f5222d;">
                    <el-icon><Money /></el-icon>
                  </div>
                  <div class="stat-content">
                    <div class="stat-value">{{ formatMoney(projectStats.totalDebt) }}</div>
                    <div class="stat-label">总欠款</div>
                  </div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="stat-item">
                  <div class="stat-icon" style="background: #52c41a;">
                    <el-icon><Coin /></el-icon>
                  </div>
                  <div class="stat-content">
                    <div class="stat-value success">{{ formatMoney(projectStats.paidAmount) }}</div>
                    <div class="stat-label">已回款</div>
                  </div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="stat-item">
                  <div class="stat-icon" style="background: #1890ff;">
                    <el-icon><User /></el-icon>
                  </div>
                  <div class="stat-content">
                    <div class="stat-value">{{ projectStats.memberCount || 0 }}</div>
                    <div class="stat-label">项目人员</div>
                  </div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="stat-item">
                  <div class="stat-icon" style="background: #fa8c16;">
                    <el-icon><Calendar /></el-icon>
                  </div>
                  <div class="stat-content">
                    <div class="stat-value">{{ projectStats.todayFollow || 0 }}</div>
                    <div class="stat-label">今日跟进</div>
                  </div>
                </div>
              </el-col>
              <el-col :span="4">
                <div class="stat-item">
                  <div class="stat-icon" style="background: #722ed1;">
                    <el-icon><TrendCharts /></el-icon>
                  </div>
                  <div class="stat-content">
                    <div class="stat-value">{{ projectStats.collectRate || 0 }}%</div>
                    <div class="stat-label">回款率</div>
                  </div>
                </div>
              </el-col>
            </el-row>
          </div>
          
          <div class="project-content">
            <business-management v-if="activeTab === 'business'" :project-id="currentProjectId" />
            <project-management v-else :project-id="currentProjectId" :project-data="currentProject" @refresh="fetchProjectList" />
          </div>
        </template>
        
        <el-empty v-else description="请选择项目" :image-size="200">
          <el-button type="primary" @click="handleAddProject" v-if="isSuperAdmin">创建项目</el-button>
        </el-empty>
      </el-main>
    </el-container>
    
    <el-dialog v-model="projectDialogVisible" :title="projectForm.id ? '编辑项目' : '新增项目'" width="650px" destroy-on-close>
      <el-form ref="projectFormRef" :model="projectForm" :rules="projectRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="项目名称" prop="projectName">
              <el-input v-model="projectForm.projectName" placeholder="请输入项目名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目编号">
              <el-input v-model="projectForm.projectCode" placeholder="留空自动生成" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="项目经理" prop="managerId">
              <el-select v-model="projectForm.managerId" placeholder="选择项目经理" style="width: 100%" filterable>
                <el-option v-for="user in userList" :key="user.id" :label="user.realName" :value="user.id">
                  <span>{{ user.realName }}</span>
                  <span style="color: #909399; font-size: 12px; margin-left: 8px;">{{ user.deptName }}</span>
                </el-option>
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="项目类型">
              <el-select v-model="projectForm.projectType" placeholder="选择类型" style="width: 100%">
                <el-option label="催收项目" value="催收项目" />
                <el-option label="诉讼项目" value="诉讼项目" />
                <el-option label="综合项目" value="综合项目" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开始日期">
              <el-date-picker v-model="projectForm.startDate" type="date" placeholder="开始日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期">
              <el-date-picker v-model="projectForm.endDate" type="date" placeholder="结束日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="客户信息">
          <el-row :gutter="10" style="width: 100%;">
            <el-col :span="8">
              <el-input v-model="projectForm.clientName" placeholder="客户名称" />
            </el-col>
            <el-col :span="8">
              <el-input v-model="projectForm.clientContact" placeholder="联系人" />
            </el-col>
            <el-col :span="8">
              <el-input v-model="projectForm.clientPhone" placeholder="联系电话" />
            </el-col>
          </el-row>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="projectForm.remark" type="textarea" :rows="3" placeholder="备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="projectDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitProject" :loading="projectLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Switch, User, Document, Money, Coin, Calendar, TrendCharts, Setting, MoreFilled } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { useUserStore } from '@/store'
import BusinessManagement from './components/BusinessManagement.vue'
import ProjectManagement from './components/ProjectManagement.vue'
import log from '@/utils/log'

const userStore = useUserStore()
const activeTab = ref('business')
const currentProjectId = ref(null)
const projectList = ref([])
const projectSearch = ref('')
const projectStats = ref({})

const isSuperAdmin = computed(() => {
  const roles = userStore.roles || []
  return roles.some(r => r.roleCode === 'super_admin' || r.roleCode === 'admin')
})

const filteredProjectList = computed(() => {
  if (!projectSearch.value) return projectList.value
  const keyword = projectSearch.value.toLowerCase()
  return projectList.value.filter(p => 
    p.projectName?.toLowerCase().includes(keyword) ||
    p.projectCode?.toLowerCase().includes(keyword) ||
    p.managerName?.toLowerCase().includes(keyword)
  )
})

const currentProject = computed(() => {
  return projectList.value.find(p => p.id === currentProjectId.value)
})

const projectDialogVisible = ref(false)
const projectLoading = ref(false)
const projectFormRef = ref(null)
const userList = ref([])

const projectForm = reactive({
  id: null,
  projectName: '',
  projectCode: '',
  managerId: null,
  projectType: '',
  startDate: '',
  endDate: '',
  clientName: '',
  clientContact: '',
  clientPhone: '',
  remark: ''
})

const projectRules = {
  projectName: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  managerId: [{ required: true, message: '请选择项目经理', trigger: 'change' }]
}

const formatMoney = (value) => {
  if (!value && value !== 0) return '0.00'
  if (value >= 10000) {
    return (value / 10000).toFixed(2) + '万'
  }
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const getStatusType = (status) => {
  const types = { 0: 'info', 1: 'success', 2: 'warning' }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = { 0: '未开始', 1: '进行中', 2: '已结束' }
  return texts[status] || '未知'
}

const fetchProjectList = async () => {
  try {
    const res = await request({
      url: '/project/list',
      method: 'get',
      params: { perPage: 1000 }
    })
    projectList.value = res.data?.items || res.data?.list || res.data || []
    if (projectList.value.length > 0 && !currentProjectId.value) {
      currentProjectId.value = projectList.value[0].id
    }
  } catch (e) {
    log.error('获取项目列表失败', e)
  }
}

const fetchUserList = async () => {
  try {
    const res = await request({
      url: '/user/list',
      method: 'get',
      params: { perPage: 1000 }
    })
    userList.value = res.data?.items || res.data?.list || res.data || []
  } catch (e) {
    log.error('获取用户列表失败', e)
  }
}

const fetchProjectStats = async () => {
  if (!currentProjectId.value) return
  try {
    const res = await request({
      url: '/management/project/stats',
      method: 'get',
      params: { projectId: currentProjectId.value }
    })
    projectStats.value = res.data || {}
    
    if (projectStats.value.totalDebt > 0) {
      projectStats.value.collectRate = ((projectStats.value.paidAmount || 0) / projectStats.value.totalDebt * 100).toFixed(1)
    }
  } catch (e) {
    log.error('获取项目统计失败', e)
  }
}

const selectProject = (item) => {
  currentProjectId.value = item.id
}

const handleAddProject = () => {
  Object.assign(projectForm, {
    id: null,
    projectName: '',
    projectCode: '',
    managerId: null,
    projectType: '',
    startDate: '',
    endDate: '',
    clientName: '',
    clientContact: '',
    clientPhone: '',
    remark: ''
  })
  projectDialogVisible.value = true
}

const handleEditProject = (item) => {
  Object.assign(projectForm, {
    id: item.id,
    projectName: item.projectName,
    projectCode: item.projectCode,
    managerId: item.managerId,
    projectType: item.projectType,
    startDate: item.startDate,
    endDate: item.endDate,
    clientName: item.clientName,
    clientContact: item.clientContact,
    clientPhone: item.clientPhone,
    remark: item.remark
  })
  projectDialogVisible.value = true
}

const handleToggleStatus = async (item) => {
  const newStatus = item.projectStatus === 1 ? 2 : 1
  const statusText = newStatus === 1 ? '启用' : '停用'
  
  try {
    await ElMessageBox.confirm(`确定要${statusText}该项目吗？`, '提示', { type: 'warning' })
    
    await request({
      url: `/project/update/${item.id}`,
      method: 'put',
      data: { projectStatus: newStatus }
    })
    
    ElMessage.success(`${statusText}成功`)
    fetchProjectList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '操作失败')
    }
  }
}

const handleDeleteProject = async (item) => {
  try {
    await ElMessageBox.confirm('删除后数据将无法恢复，确定要删除该项目吗？', '警告', { type: 'warning' })
    
    await request({
      url: `/project/delete/${item.id}`,
      method: 'delete'
    })
    
    ElMessage.success('删除成功')
    if (currentProjectId.value === item.id) {
      currentProjectId.value = null
    }
    fetchProjectList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}

const submitProject = async () => {
  if (!projectFormRef.value) return
  
  try {
    await projectFormRef.value.validate()
  } catch (e) {
    return
  }
  
  projectLoading.value = true
  try {
    const data = {
      projectName: projectForm.projectName,
      projectCode: projectForm.projectCode,
      managerId: projectForm.managerId,
      projectType: projectForm.projectType,
      startDate: projectForm.startDate,
      endDate: projectForm.endDate,
      clientName: projectForm.clientName,
      clientContact: projectForm.clientContact,
      clientPhone: projectForm.clientPhone,
      remark: projectForm.remark
    }
    
    if (projectForm.id) {
      await request({
        url: `/project/update/${projectForm.id}`,
        method: 'put',
        data
      })
      ElMessage.success('项目更新成功')
    } else {
      await request({
        url: '/project/create',
        method: 'post',
        data
      })
      ElMessage.success('项目创建成功')
    }
    
    projectDialogVisible.value = false
    fetchProjectList()
  } catch (e) {
    log.error('保存项目失败', e)
    ElMessage.error(e.message || '操作失败')
  } finally {
    projectLoading.value = false
  }
}

watch(currentProjectId, () => {
  fetchProjectStats()
})

onMounted(() => {
  fetchProjectList()
  fetchUserList()
})
</script>

<style scoped>
.management-page {
  height: calc(100vh - 100px);
  overflow: hidden;
}

.management-page :deep(.el-container) {
  height: 100%;
}

.project-aside {
  background: #f5f7fa;
  padding: 16px;
  overflow: hidden;
}

.project-list-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.project-list-card :deep(.el-card__body) {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  padding: 12px;
}

.aside-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.aside-header .title {
  font-size: 16px;
  font-weight: 600;
}

.project-search {
  margin-bottom: 12px;
}

.project-list {
  flex: 1;
  overflow-y: auto;
}

.project-item {
  padding: 12px;
  margin-bottom: 8px;
  background: #fff;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.project-item:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.project-item.active {
  border-color: #409eff;
  background: #ecf5ff;
}

.project-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.project-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  display: flex;
  align-items: center;
}

.project-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

.project-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.project-actions {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
}

.project-item {
  position: relative;
}

.project-main {
  background: #fff;
  padding: 20px;
  overflow-y: auto;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.project-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.project-tags {
  display: flex;
  gap: 8px;
}

.project-stats {
  margin-bottom: 20px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 20px;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.stat-value.success {
  color: #67c23a;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.project-content {
  min-height: 400px;
}
</style>
