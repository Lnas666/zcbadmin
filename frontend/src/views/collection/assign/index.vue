<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <span>案件分配</span>
      </template>
      
      <el-alert type="info" :closable="false" style="margin-bottom: 16px;">
        <template #title>
          <span>选择待分配的案件，然后选择处理人进行分配。支持按数量平均分配、按金额分配、按地区分配。</span>
        </template>
      </el-alert>
      
      <el-row :gutter="20">
        <el-col :span="18">
          <el-card shadow="never">
            <template #header>
              <div class="card-header">
                <span>待分配案件</span>
                <div>
                  <el-button type="primary" :disabled="!selectedCases.length" @click="handleBatchAssign">
                    批量分配 ({{ selectedCases.length }})
                  </el-button>
                </div>
              </div>
            </template>
            
            <el-form :inline="true" :model="queryParams" class="search-form">
              <el-form-item label="项目">
                <el-select v-model="queryParams.projectId" placeholder="请选择" clearable>
                  <el-option v-for="item in projectList" :key="item.id" :label="item.projectName" :value="item.id" />
                </el-select>
              </el-form-item>
              <el-form-item label="案件状态">
                <el-select v-model="queryParams.caseStatus" placeholder="请选择" clearable>
                  <el-option label="待分配" :value="0" />
                  <el-option label="催收中" :value="1" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="fetchCases">查询</el-button>
              </el-form-item>
            </el-form>
            
            <el-table
              :data="caseList"
              v-loading="loading"
              border
              stripe
              max-height="400"
              @selection-change="handleSelectionChange">
              <el-table-column type="selection" width="50" />
              <el-table-column prop="caseNo" label="案件编号" width="140" />
              <el-table-column prop="debtorName" label="客户姓名" width="100" />
              <el-table-column prop="debtorPhone" label="手机号" width="120" />
              <el-table-column prop="debtAmount" label="欠款金额" width="120" align="right">
                <template #default="{ row }">
                  {{ formatMoney(row.debtAmount) }}
                </template>
              </el-table-column>
              <el-table-column prop="province" label="省份" width="100" />
              <el-table-column prop="city" label="城市" width="100" />
              <el-table-column prop="caseStatus" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.caseStatus === 0 ? 'info' : 'primary'">
                    {{ row.caseStatus === 0 ? '待分配' : '催收中' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="currentHandlerName" label="当前处理人" width="100" />
            </el-table>
            
            <el-pagination
              v-model:current-page="queryParams.page"
              v-model:page-size="queryParams.perPage"
              :total="total"
              :page-sizes="[20, 50, 100]"
              layout="total, sizes, prev, pager, next"
              @size-change="fetchCases"
              @current-change="fetchCases" />
          </el-card>
        </el-col>
        
        <el-col :span="6">
          <el-card shadow="never">
            <template #header>
              <span>处理人列表</span>
            </template>
            
            <el-input v-model="handlerSearch" placeholder="搜索处理人" clearable style="margin-bottom: 12px;" />
            
            <div class="handler-list">
              <div
                v-for="item in filteredHandlers"
                :key="item.id"
                :class="['handler-item', { active: selectedHandler === item.id }]"
                @click="selectedHandler = item.id">
                <div class="handler-info">
                  <span class="name">{{ item.realName }}</span>
                  <span class="dept">{{ item.deptName }}</span>
                </div>
                <div class="handler-stats">
                  <span>案件: {{ item.caseCount || 0 }}</span>
                  <span>金额: {{ formatMoney(item.totalAmount || 0) }}</span>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
    
    <el-dialog v-model="assignDialogVisible" title="批量分配" width="500px">
      <el-form :model="assignForm" label-width="100px">
        <el-form-item label="已选案件">
          <span>{{ selectedCases.length }} 个</span>
        </el-form-item>
        <el-form-item label="分配方式">
          <el-radio-group v-model="assignForm.assignType">
            <el-radio value="manual">手动分配</el-radio>
            <el-radio value="auto">自动分配</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="assignForm.assignType === 'manual'" label="处理人">
          <el-select v-model="assignForm.handlerId" placeholder="请选择处理人" filterable>
            <el-option v-for="item in handlerList" :key="item.id" :label="item.realName" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="assignForm.assignType === 'auto'" label="分配规则">
          <el-radio-group v-model="assignForm.rule">
            <el-radio value="count">按数量平均</el-radio>
            <el-radio value="amount">按金额平均</el-radio>
            <el-radio value="region">按地区分配</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="assignForm.assignType === 'auto'" label="分配给">
          <el-select v-model="assignForm.handlerIds" multiple placeholder="请选择处理人" filterable>
            <el-option v-for="item in handlerList" :key="item.id" :label="item.realName" :value="item.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确定分配</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const caseList = ref([])
const total = ref(0)
const projectList = ref([])
const handlerList = ref([])
const selectedCases = ref([])
const selectedHandler = ref(null)
const handlerSearch = ref('')
const assignDialogVisible = ref(false)

const queryParams = reactive({
  page: 1,
  perPage: 20,
  projectId: null,
  caseStatus: 0
})

const assignForm = reactive({
  assignType: 'manual',
  handlerId: null,
  handlerIds: [],
  rule: 'count'
})

const formatMoney = (value) => {
  if (!value) return '¥0'
  return '¥' + Number(value).toLocaleString('zh-CN', { maximumFractionDigits: 0 })
}

const filteredHandlers = computed(() => {
  if (!handlerSearch.value) return handlerList.value
  return handlerList.value.filter(h => 
    h.realName.includes(handlerSearch.value) || 
    h.deptName?.includes(handlerSearch.value)
  )
})

const fetchCases = async () => {
  loading.value = true
  try {
    const res = await request({ url: '/case/list', method: 'get', params: queryParams })
    if (res.code === 0) {
      caseList.value = res.data.items
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchProjectList = async () => {
  try {
    const res = await request({ url: '/project/all', method: 'get' })
    if (res.code === 0) {
      projectList.value = res.data || []
    }
  } catch (e) {}
}

const fetchHandlerList = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, workStatus: 1 } })
    if (res.code === 0) {
      handlerList.value = res.data.items
    }
  } catch (e) {}
}

const handleSelectionChange = (rows) => {
  selectedCases.value = rows
}

const handleBatchAssign = () => {
  if (!selectedCases.value.length) {
    ElMessage.warning('请选择要分配的案件')
    return
  }
  assignForm.handlerId = selectedHandler.value
  assignForm.handlerIds = selectedHandler.value ? [selectedHandler.value] : []
  assignDialogVisible.value = true
}

const submitAssign = async () => {
  const caseIds = selectedCases.value.map(c => c.id)
  
  if (assignForm.assignType === 'manual') {
    if (!assignForm.handlerId) {
      ElMessage.warning('请选择处理人')
      return
    }
    
    try {
      const res = await request({
        url: '/case/assign',
        method: 'post',
        data: {
          case_ids: caseIds,
          handler_id: assignForm.handlerId
        }
      })
      if (res.code === 0) {
        ElMessage.success(res.message || '分配成功')
        assignDialogVisible.value = false
        fetchCases()
        fetchHandlerList()
      }
    } catch (e) {
      console.error(e)
    }
  } else {
    if (!assignForm.handlerIds.length) {
      ElMessage.warning('请选择处理人')
      return
    }
    
    try {
      const res = await request({
        url: '/case/auto-assign',
        method: 'post',
        data: {
          case_ids: caseIds,
          handler_ids: assignForm.handlerIds,
          rule: assignForm.rule
        }
      })
      if (res.code === 0) {
        ElMessage.success(res.message || '分配成功')
        assignDialogVisible.value = false
        fetchCases()
        fetchHandlerList()
      }
    } catch (e) {
      console.error(e)
    }
  }
}

onMounted(() => {
  fetchCases()
  fetchProjectList()
  fetchHandlerList()
})
</script>

<style scoped>
.page-container {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 12px;
}

.handler-list {
  max-height: 450px;
  overflow-y: auto;
}

.handler-item {
  padding: 12px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.handler-item:hover {
  border-color: #409EFF;
}

.handler-item.active {
  border-color: #409EFF;
  background: #ecf5ff;
}

.handler-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.handler-info .name {
  font-weight: bold;
  color: #303133;
}

.handler-info .dept {
  color: #909399;
  font-size: 12px;
}

.handler-stats {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #606266;
}

.el-pagination {
  margin-top: 12px;
  justify-content: flex-end;
}
</style>
