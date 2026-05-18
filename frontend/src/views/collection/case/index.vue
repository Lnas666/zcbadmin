<template>
  <div class="case-management">
    <div class="page-header">
      <div class="header-left">
        <span class="page-title">案件列表</span>
        <el-tag type="info" size="small">共 {{ total }} 条</el-tag>
      </div>
      <div class="header-actions">
        <el-button type="warning" size="small" :disabled="!selectedCases.length" @click="openBatchDialog">
          <el-icon><Operation /></el-icon>批量分配 ({{ selectedCases.length }})
        </el-button>
        <el-button type="danger" size="small" :disabled="!selectedCases.length" @click="batchStopCollect">
          <el-icon><VideoPause /></el-icon>批量停催
        </el-button>
        <el-button type="danger" size="small" plain :disabled="!selectedCases.length" @click="batchDelete">
          <el-icon><Delete /></el-icon>批量删除
        </el-button>
      </div>
    </div>
    
    <el-divider />
    
    <div class="filter-section">
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="案件编号">
          <el-input 
            v-model="queryParams.caseNo" 
            placeholder="多个编号用逗号或换行分隔" 
            clearable 
            type="textarea"
            :rows="1"
            resize="none"
            style="width: 200px"
            @focus="handleCaseNoFocus"
          />
        </el-form-item>
        <el-form-item label="客户姓名">
          <el-input v-model="queryParams.debtorName" placeholder="请输入" clearable style="width: 100px" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="queryParams.debtorPhone" placeholder="请输入" clearable style="width: 120px" />
        </el-form-item>
        <el-form-item label="案件状态">
          <el-select v-model="queryParams.caseStatus" placeholder="全部" clearable style="width: 100px">
            <el-option label="待分配" :value="0" />
            <el-option label="催收中" :value="1" />
            <el-option label="已结案" :value="2" />
            <el-option label="已核销" :value="3" />
            <el-option label="停催" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item label="案件分类">
          <el-select v-model="queryParams.caseCategory" placeholder="全部" clearable filterable style="width: 100px">
            <el-option v-for="item in dictStore.getDictOptions('case_category')" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="贷款发放地区">
          <el-select v-model="queryParams.caseArea" placeholder="全部" clearable filterable style="width: 100px">
            <el-option v-for="item in areaList" :key="item" :label="item" :value="item" />
          </el-select>
        </el-form-item>
        <el-form-item label="批次号">
          <el-input v-model="queryParams.batchNo" placeholder="请输入" clearable style="width: 120px" />
        </el-form-item>
        <el-form-item label="起诉状态">
          <el-select v-model="queryParams.lawsuitStatus" placeholder="全部" clearable style="width: 100px">
            <el-option label="未起诉" :value="0" />
            <el-option label="起诉中" :value="1" />
            <el-option label="已判决" :value="2" />
            <el-option label="已执行" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="电催员">
          <el-select v-model="queryParams.currentHandlerId" placeholder="全部" clearable filterable style="width: 100px">
            <el-option v-for="item in phoneCollectorList" :key="item.id" :label="item.realName" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="外访员">
          <el-select v-model="queryParams.visitHandlerId" placeholder="全部" clearable filterable style="width: 100px">
            <el-option v-for="item in visitCollectorList" :key="item.id" :label="item.realName" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <div class="filter-more" @click="filterExpanded = !filterExpanded">
        <span class="more-text">{{ filterExpanded ? '收起筛选' : '更多筛选' }}</span>
        <el-icon :class="{ 'is-expand': filterExpanded }"><ArrowDown /></el-icon>
      </div>
      
      <el-form :inline="true" :model="queryParams" class="filter-form filter-advanced" v-show="filterExpanded">
        <el-form-item label="身份证号">
          <el-input v-model="queryParams.idCard" placeholder="请输入" clearable style="width: 160px" />
        </el-form-item>
        <el-form-item label="项目">
          <el-select v-model="queryParams.projectId" placeholder="全部" clearable filterable style="width: 120px">
            <el-option v-for="item in projectList" :key="item.id" :label="item.projectName" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="案件阶段">
          <el-select v-model="queryParams.caseStage" placeholder="全部" clearable style="width: 100px">
            <el-option label="初级催收" value="初级催收" />
            <el-option label="中级催收" value="中级催收" />
            <el-option label="高级催收" value="高级催收" />
            <el-option label="法务催收" value="法务催收" />
          </el-select>
        </el-form-item>
        <el-form-item label="逾期天数">
          <el-input-number v-model="queryParams.overdueDaysMin" :min="0" :controls="false" placeholder="最小" style="width: 60px" />
          <span style="margin: 0 4px">-</span>
          <el-input-number v-model="queryParams.overdueDaysMax" :min="0" :controls="false" placeholder="最大" style="width: 60px" />
        </el-form-item>
        <el-form-item label="案件金额">
          <el-input-number v-model="queryParams.debtAmountMin" :min="0" :controls="false" placeholder="最小" style="width: 80px" />
          <span style="margin: 0 4px">-</span>
          <el-input-number v-model="queryParams.debtAmountMax" :min="0" :controls="false" placeholder="最大" style="width: 80px" />
        </el-form-item>
        <el-form-item label="分配时间">
          <el-date-picker v-model="queryParams.assignTimeRange" type="daterange" range-separator="-" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" style="width: 200px" />
        </el-form-item>
        <el-form-item label="创建时间">
          <el-date-picker v-model="queryParams.createdAtRange" type="daterange" range-separator="-" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" style="width: 200px" />
        </el-form-item>
      </el-form>
    </div>
    
    <el-divider />
    
    <div class="table-wrapper">
      <el-table
        :data="caseList"
        v-loading="loading"
        border
        stripe
        @selection-change="handleSelectionChange"
        @row-dblclick="handleDetail"
        @sort-change="handleSortChange">
      <el-table-column type="selection" width="50" />
      <el-table-column prop="caseNo" label="案件编号" min-width="140" sortable="custom" />
      <el-table-column prop="projectName" label="项目" min-width="100" sortable="custom" />
      <el-table-column prop="debtorName" label="客户姓名" min-width="80" sortable="custom" />
      <el-table-column prop="debtorPhone" label="手机号" min-width="110" sortable="custom" />
      <el-table-column prop="debtAmount" label="案件金额" min-width="100" align="right" sortable="custom">
        <template #default="{ row }">
          {{ formatMoney(row.debtAmount) }}
        </template>
      </el-table-column>
      <el-table-column prop="caseStatus" label="案件状态" min-width="80" align="center" sortable="custom">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.caseStatus)" size="small">
            {{ getStatusText(row.caseStatus) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="caseCategory" label="案件分类" min-width="80" align="center" sortable="custom">
        <template #default="{ row }">
          {{ row.caseCategory || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="caseArea" label="贷款发放地区" min-width="120" sortable="custom">
        <template #default="{ row }">
          {{ formatCaseArea(row.caseArea) }}
        </template>
      </el-table-column>
      <el-table-column prop="batchNo" label="批次号" min-width="100" sortable="custom">
        <template #default="{ row }">
          <el-tag v-if="row.batchNo" type="info" size="small">{{ row.batchNo }}</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="lawsuitStatus" label="起诉状态" min-width="80" align="center" sortable="custom">
        <template #default="{ row }">
          <el-tag :type="getLawsuitStatusType(row.lawsuitStatus)" size="small">
            {{ getLawsuitStatusText(row.lawsuitStatus) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="跟进状态" min-width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="getFollowStatusType(row)" size="small">
            {{ getFollowStatusText(row) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="lastFollowTime" label="最后跟进" min-width="140" sortable="custom">
        <template #default="{ row }">
          {{ formatDateTime(row.lastFollowTime) }}
        </template>
      </el-table-column>
      <el-table-column prop="currentHandlerName" label="电催员" min-width="80" sortable="custom">
        <template #default="{ row }">
          {{ row.currentHandlerName || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="visitHandlerName" label="外访员" min-width="80" sortable="custom">
        <template #default="{ row }">
          {{ row.visitHandlerName || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="overdueDays" label="逾期天数" min-width="70" align="center" sortable="custom" />
      <el-table-column label="操作" width="80" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="handleDetail(row)">进入</el-button>
        </template>
      </el-table-column>
      </el-table>
    </div>
    
    <el-divider />
    
    <el-pagination
      v-model:current-page="queryParams.page"
      v-model:page-size="queryParams.perPage"
      :total="total"
      :page-sizes="[20, 50, 100]"
      layout="total, sizes, prev, pager, next, jumper"
      @size-change="fetchData"
      @current-change="fetchData" />
    
    <el-dialog v-model="assignVisible" title="案件分配" width="800px">
      <el-row :gutter="20">
        <el-col :span="10">
          <div class="selected-cases-panel">
            <div class="panel-header">
              <span>已选案件</span>
              <el-tag type="info" size="small">{{ selectedCases.length }} 个</el-tag>
            </div>
            <div class="selected-cases-list">
              <el-tag 
                v-for="item in selectedCases" 
                :key="item.id" 
                style="margin: 4px"
                type="info"
              >
                {{ item.caseNo }}
              </el-tag>
            </div>
          </div>
        </el-col>
        <el-col :span="14">
          <div class="handler-panel">
            <div class="panel-header">
              <span>选择处理人</span>
            </div>
            <OrgSelector 
              v-model="selectedHandler"
              :role-type="assignForm.assignType === 'phone' ? 'phone_collector' : assignForm.assignType === 'visit' ? 'visit_collector' : ''"
              @change="handleHandlerChange"
            />
          </div>
        </el-col>
      </el-row>
      
      <el-divider />
      
      <el-form :model="assignForm" label-width="100px">
        <el-form-item label="分配方式">
          <el-radio-group v-model="assignForm.assignType">
            <el-radio value="manual">手动分配</el-radio>
            <el-radio value="auto">自动分配</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="assignForm.assignType === 'auto'" label="分配规则">
          <el-radio-group v-model="assignForm.rule">
            <el-radio value="count">按数量平均</el-radio>
            <el-radio value="amount">按金额平均</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="assignForm.assignType === 'auto'" label="分配给">
          <OrgSelector 
            v-model="assignForm.handlerIds"
            multiple
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="followVisible" title="新增跟进" width="500px">
      <el-form ref="followFormRef" :model="followForm" :rules="followRules" label-width="100px">
        <el-form-item label="跟进方式" prop="followType">
          <el-select v-model="followForm.followType" style="width: 100%">
            <el-option label="电话" value="电话" />
            <el-option label="短信" value="短信" />
            <el-option label="外访" value="外访" />
          </el-select>
        </el-form-item>
        <el-form-item label="跟进结果" prop="followResult">
          <el-select v-model="followForm.followResult" style="width: 100%">
            <el-option label="承诺还款" value="承诺还款" />
            <el-option label="部分还款" value="部分还款" />
            <el-option label="拒绝还款" value="拒绝还款" />
            <el-option label="无人接听" value="无人接听" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="承诺金额">
          <el-input-number v-model="followForm.promiseAmount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="承诺日期">
          <el-date-picker v-model="followForm.promiseDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="跟进内容" prop="followContent">
          <el-input v-model="followForm.followContent" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="followVisible = false">取消</el-button>
        <el-button type="primary" @click="submitFollow">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="batchDialogVisible" title="批量分配案件" width="1100px" destroy-on-close top="5vh">
      <div class="batch-assign-container">
        <div class="batch-left-panel">
          <div class="panel-section">
            <div class="section-header">
              <el-icon><Document /></el-icon>
              <span>案件选择</span>
            </div>
            <div class="section-body">
              <div class="info-row">
                <div class="info-item">
                  <span class="label">已选案件</span>
                  <span class="value primary">{{ batchSelectedIds.length }}</span>
                  <span class="unit">个</span>
                </div>
                <div class="info-item">
                  <span class="label">金额合计</span>
                  <span class="value success">{{ formatMoney(batchSelectedAmount) }}</span>
                </div>
              </div>
              
              <div class="select-mode-row">
                <span class="mode-label">选择方式：</span>
                <el-radio-group v-model="batchSelectMode" size="small" @change="handleSelectModeChange">
                  <el-radio-button value="manual">手动勾选</el-radio-button>
                  <el-radio-button value="currentPage">全选当前页</el-radio-button>
                  <el-radio-button value="allPages">全选所有页</el-radio-button>
                </el-radio-group>
              </div>
              
              <div v-if="batchSelectMode === 'allPages'" class="warning-tip">
                <el-icon><WarningFilled /></el-icon>
                <span>将按当前筛选条件选择所有匹配的案件（共 {{ total }} 条）</span>
              </div>
              
              <div v-if="hasAssignedCases.length > 0" class="warning-tip warning">
                <el-icon><WarningFilled /></el-icon>
                <span>{{ assignedCasesWarning }}，重新分配将覆盖原处理人</span>
              </div>
            </div>
          </div>
          
          <div class="panel-section">
            <div class="section-header">
              <el-icon><Setting /></el-icon>
              <span>分配设置</span>
            </div>
            <div class="section-body">
              <el-form label-width="80px" size="small">
                <el-form-item label="分配类型">
                  <el-radio-group v-model="batchAssignType">
                    <el-radio value="phone">电催</el-radio>
                    <el-radio value="visit">外访</el-radio>
                  </el-radio-group>
                </el-form-item>
                <el-form-item label="分配模式">
                  <el-radio-group v-model="batchAssignMode">
                    <el-radio value="single">单人分配</el-radio>
                    <el-radio value="manual">手动分配</el-radio>
                    <el-radio value="average">平均分配</el-radio>
                    <el-radio value="smart">智能分配</el-radio>
                  </el-radio-group>
                </el-form-item>
                <el-form-item label="人员过滤">
                  <el-checkbox v-model="batchFilterByRole">仅显示对应角色</el-checkbox>
                </el-form-item>
              </el-form>
            </div>
          </div>
        </div>
        
        <div class="batch-right-panel">
          <div class="panel-section full-height">
            <div class="section-header">
              <el-icon><User /></el-icon>
              <span>选择催收员</span>
              <span v-if="batchAssignMode !== 'single'" class="multi-badge">可多选</span>
            </div>
            <div class="section-body handler-section">
              <OrgSelector 
                v-model="batchSingleHandlerId"
                v-model:selected-users="batchSelectedHandlers"
                :multiple="batchAssignMode !== 'single'"
                :show-selected="false"
                :role-type="batchFilterByRole ? (batchAssignType === 'phone' ? 'phone_collector' : 'visit_collector') : ''"
                @change="handleHandlerSelectChange"
              />
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="batchHandlerIds.length > 0" class="batch-assign-result">
        <div class="result-header">
          <el-icon><DataAnalysis /></el-icon>
          <span>分配预览</span>
          <div v-if="batchAssignMode === 'manual'" class="manual-summary">
            <span :class="{ 'valid': manualAssignValid, 'invalid': !manualAssignValid }">
              数量: {{ manualAssignTotal }}/{{ batchSelectedIds.length }}
            </span>
            <span :class="{ 'valid': ratioAssignValid, 'invalid': !ratioAssignValid }">
              比例: {{ ratioAssignTotal.toFixed(1) }}%
            </span>
          </div>
        </div>
        <div class="result-body">
          <div class="handler-cards">
            <div 
              v-for="handler in batchSelectedHandlers" 
              :key="handler.id"
              class="handler-card">
              <div class="card-header">
                <div class="avatar">{{ handler.realName?.charAt(0) }}</div>
                <div class="info">
                  <div class="name">{{ handler.realName }}</div>
                  <div class="dept">{{ handler.deptName || '-' }}</div>
                </div>
                <el-button type="danger" link size="small" @click="removeHandler(handler.id)">
                  <el-icon><Close /></el-icon>
                </el-button>
              </div>
              <div v-if="batchAssignMode === 'manual'" class="card-input">
                <div class="input-group">
                  <el-input-number 
                    v-model="batchManualAssigns[handler.id]" 
                    :min="0" 
                    :max="batchSelectedIds.length"
                    :controls="false"
                    size="small"
                    placeholder="数量"
                    @change="val => updateManualAssign(handler.id, val)"
                  />
                  <span class="unit">案</span>
                </div>
                <span class="divider">或</span>
                <div class="input-group">
                  <el-input-number 
                    v-model="batchRatioAssigns[handler.id]" 
                    :min="0" 
                    :max="100"
                    :precision="1"
                    :controls="false"
                    size="small"
                    placeholder="比例"
                    @change="val => updateRatioAssign(handler.id, val)"
                  />
                  <span class="unit">%</span>
                </div>
              </div>
              <div class="card-stats">
                <div class="stat-item" v-for="(preview, index) in assignPreview" :key="index">
                  <template v-if="preview.handlerId === handler.id">
                    <span class="stat-label">当前</span>
                    <span class="stat-value">{{ preview.currentCount }}案</span>
                    <span class="stat-arrow">→</span>
                    <span class="stat-label">分配后</span>
                    <span class="stat-value highlight">{{ preview.afterCount }}案</span>
                  </template>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="batchDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="executeBatchAssign" :loading="batchLoading" :disabled="!canExecuteAssign">
            确认分配
          </el-button>
        </div>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showSelectedCasesList" title="已选案件列表" width="600px">
      <el-table :data="selectedCasesPreview" max-height="400" size="small">
        <el-table-column prop="caseNo" label="案件编号" width="140" />
        <el-table-column prop="debtorName" label="客户姓名" width="100" />
        <el-table-column prop="debtAmount" label="案件金额" width="100" align="right">
          <template #default="{ row }">{{ formatMoney(row.debtAmount) }}</template>
        </el-table-column>
        <el-table-column prop="currentHandlerName" label="当前处理人" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import OrgSelector from '@/components/OrgSelector.vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, Document, User, DataAnalysis, WarningFilled, CircleCheckFilled, Close, Setting, VideoPause, Delete, Operation } from '@element-plus/icons-vue'
import { useUserStore, useDictStore } from '@/store'
import { getToken } from '@/utils/auth'
import request from '@/utils/request'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const dictStore = useDictStore()
const currentUserId = computed(() => userStore.userId)

const loading = ref(false)
const filterExpanded = ref(false)
const caseList = ref([])
const total = ref(0)
const handlerList = ref([])
const categoryList = ref([])
const areaList = ref([])
const selectedCases = ref([])
const selectedHandler = ref(null)
const handlerSearch = ref('')
const assignVisible = ref(false)
const followVisible = ref(false)
const followFormRef = ref()
const uploadRef = ref()

const projectList = ref([])

const batchDialogVisible = ref(false)
const batchLoading = ref(false)
const showSelectedCasesList = ref(false)
const batchSelectMode = ref('manual')
const batchAssignType = ref('phone')
const batchAssignMode = ref('single')
const batchFilterByRole = ref(false)
const batchHandlerIds = ref([])
const batchManualAssigns = ref({})
const batchRatioAssigns = ref({})
const batchSingleHandlerId = ref(null)
const batchSelectedHandlers = ref([])

const handleHandlerSelectChange = (userOrUsers) => {
  if (batchAssignMode.value === 'single') {
    if (userOrUsers) {
      batchHandlerIds.value = [userOrUsers.id]
      batchSelectedHandlers.value = [userOrUsers]
    } else {
      batchHandlerIds.value = []
      batchSelectedHandlers.value = []
    }
  } else {
    const users = Array.isArray(userOrUsers) ? userOrUsers : (userOrUsers ? [userOrUsers] : [])
    batchSelectedHandlers.value = users
    const ids = users.map(u => u.id)
    batchHandlerIds.value = ids
    batchManualAssigns.value = {}
    batchRatioAssigns.value = {}
    ids.forEach(id => {
      batchManualAssigns.value[id] = 0
      batchRatioAssigns.value[id] = 0
    })
  }
}

const removeHandler = (handlerId) => {
  const index = batchHandlerIds.value.indexOf(handlerId)
  if (index > -1) {
    batchHandlerIds.value.splice(index, 1)
  }
  batchSelectedHandlers.value = batchSelectedHandlers.value.filter(u => u.id !== handlerId)
  delete batchManualAssigns.value[handlerId]
  delete batchRatioAssigns.value[handlerId]
}

const batchSelectedIds = computed(() => {
  if (batchSelectMode.value === 'manual') {
    return selectedCases.value.map(c => c.id)
  } else if (batchSelectMode.value === 'currentPage') {
    return caseList.value.map(c => c.id)
  } else {
    return []
  }
})

const batchSelectedAmount = computed(() => {
  if (batchSelectMode.value === 'manual') {
    return selectedCases.value.reduce((sum, c) => sum + (c.debtAmount || 0), 0)
  } else if (batchSelectMode.value === 'currentPage') {
    return caseList.value.reduce((sum, c) => sum + (c.debtAmount || 0), 0)
  } else {
    return 0
  }
})

const selectedCasesPreview = computed(() => {
  if (batchSelectMode.value === 'manual') {
    return selectedCases.value
  } else if (batchSelectMode.value === 'currentPage') {
    return caseList.value
  } else {
    return []
  }
})

const availableHandlers = computed(() => {
  return handlerList.value.map(h => {
    const caseCount = caseList.value.filter(c => 
      batchAssignType.value === 'phone' 
        ? c.currentHandlerId === h.id 
        : c.visitHandlerId === h.id
    ).length
    const caseAmount = caseList.value
      .filter(c => batchAssignType.value === 'phone' 
        ? c.currentHandlerId === h.id 
        : c.visitHandlerId === h.id
      )
      .reduce((sum, c) => sum + (c.debtAmount || 0), 0)
    return { ...h, caseCount, caseAmount }
  })
})

const isHandlerSelected = (handlerId) => {
  return batchHandlerIds.value.includes(handlerId)
}

const toggleHandlerSelection = (handlerId) => {
  const index = batchHandlerIds.value.indexOf(handlerId)
  if (index > -1) {
    batchHandlerIds.value.splice(index, 1)
    delete batchManualAssigns.value[handlerId]
  } else {
    batchHandlerIds.value.push(handlerId)
    batchManualAssigns.value[handlerId] = 0
  }
}

const updateManualAssign = (handlerId, count) => {
  batchManualAssigns.value[handlerId] = parseInt(count) || 0
  const total = batchSelectedIds.value.length
  if (total > 0) {
    batchRatioAssigns.value[handlerId] = Math.round((batchManualAssigns.value[handlerId] / total) * 100 * 10) / 10
  }
}

const updateRatioAssign = (handlerId, ratio) => {
  batchRatioAssigns.value[handlerId] = parseFloat(ratio) || 0
  const total = batchSelectedIds.value.length
  if (total > 0) {
    batchManualAssigns.value[handlerId] = Math.round((batchRatioAssigns.value[handlerId] / 100) * total)
  }
}

const assignPreview = computed(() => {
  if (batchHandlerIds.value.length === 0) return []
  
  const totalCases = batchSelectedIds.value.length
  const totalAmount = batchSelectedAmount.value
  const handlerCount = batchHandlerIds.value.length
  
  return batchHandlerIds.value.map(handlerId => {
    const handler = handlerList.value.find(h => h.id === handlerId)
    const currentCount = availableHandlers.value.find(h => h.id === handlerId)?.caseCount || 0
    
    let assignCount = 0
    let assignAmount = 0
    
    if (batchAssignMode.value === 'single') {
      assignCount = totalCases
      assignAmount = totalAmount
    } else if (batchAssignMode.value === 'manual') {
      assignCount = batchManualAssigns.value[handlerId] || 0
      assignAmount = (assignCount / totalCases) * totalAmount
    } else if (batchAssignMode.value === 'average') {
      assignCount = Math.ceil(totalCases / handlerCount)
      assignAmount = totalAmount / handlerCount
    } else {
      const avgCount = totalCases / handlerCount
      assignCount = Math.max(1, Math.round(avgCount))
      assignAmount = totalAmount / handlerCount
    }
    
    return {
      handlerId,
      handlerName: handler?.realName || '',
      currentCount,
      afterCount: currentCount + assignCount,
      amount: assignAmount,
      assignCount,
      isCurrent: currentCount > 0
    }
  })
})

const manualAssignTotal = computed(() => {
  return Object.values(batchManualAssigns.value).reduce((sum, count) => sum + (count || 0), 0)
})

const ratioAssignTotal = computed(() => {
  return Object.values(batchRatioAssigns.value).reduce((sum, ratio) => sum + (ratio || 0), 0)
})

const manualAssignValid = computed(() => {
  if (batchAssignMode.value !== 'manual') return true
  return manualAssignTotal.value === batchSelectedIds.value.length
})

const ratioAssignValid = computed(() => {
  if (batchAssignMode.value !== 'manual') return true
  return Math.abs(ratioAssignTotal.value - 100) < 0.01
})

const canExecuteAssign = computed(() => {
  if (batchSelectedIds.value.length === 0) return false
  if (batchHandlerIds.value.length === 0) return false
  if (batchAssignMode.value === 'single' && batchHandlerIds.value.length !== 1) return false
  if (batchAssignMode.value !== 'single' && batchHandlerIds.value.length < 1) return false
  if (batchAssignMode.value === 'manual') {
    if (!manualAssignValid.value && !ratioAssignValid.value) return false
  }
  return true
})

const hasAssignedCases = computed(() => {
  const cases = batchSelectMode.value === 'manual' 
    ? selectedCases.value 
    : batchSelectMode.value === 'currentPage' 
      ? caseList.value 
      : []
  
  if (batchAssignType.value === 'phone') {
    return cases.filter(c => c.currentHandlerId && c.currentHandlerId > 0)
  } else {
    return cases.filter(c => c.visitHandlerId && c.visitHandlerId > 0)
  }
})

const assignedCasesWarning = computed(() => {
  if (hasAssignedCases.value.length === 0) return ''
  const names = [...new Set(hasAssignedCases.value.map(c => 
    batchAssignType.value === 'phone' ? c.currentHandlerName : c.visitHandlerName
  ))].filter(Boolean)
  return `已有 ${hasAssignedCases.value.length} 个案件分配给：${names.join('、')}`
})

const handleSelectModeChange = (mode) => {
  if (mode === 'currentPage') {
    selectedCases.value = [...caseList.value]
  } else if (mode === 'manual') {
    selectedCases.value = []
  }
}

watch(batchAssignType, () => {
  batchHandlerIds.value = []
  batchSelectedHandlers.value = []
  batchManualAssigns.value = {}
  batchRatioAssigns.value = {}
  batchSingleHandlerId.value = null
})

watch([batchAssignMode, batchFilterByRole], () => {
  batchHandlerIds.value = []
  batchSelectedHandlers.value = []
  batchManualAssigns.value = {}
  batchRatioAssigns.value = {}
  batchSingleHandlerId.value = null
})

const queryParams = reactive({
  page: 1,
  perPage: 20,
  caseNo: '',
  debtorName: '',
  debtorPhone: '',
  idCard: '',
  projectId: null,
  caseStatus: null,
  caseCategory: null,
  caseArea: null,
  batchNo: '',
  caseStage: '',
  lawsuitStatus: null,
  handlerId: null,
  currentHandlerId: null,
  visitHandlerId: null,
  overdueDaysMin: null,
  overdueDaysMax: null,
  debtAmountMin: null,
  debtAmountMax: null,
  assignTimeRange: null,
  createdAtRange: null,
  sortField: 'created_at',
  sortOrder: 'desc'
})

const handleSortChange = ({ prop, order }) => {
  if (prop && order) {
    const fieldMap = {
      caseNo: 'case_no',
      projectName: 'project_name',
      debtorName: 'debtor_name',
      debtorPhone: 'debtor_phone',
      debtAmount: 'debt_amount',
      caseStatus: 'case_status',
      caseCategory: 'case_category',
      caseArea: 'case_area',
      lawsuitStatus: 'lawsuit_status',
      lastFollowTime: 'last_follow_time',
      currentHandlerName: 'current_handler_name',
      visitHandlerName: 'visit_handler_name',
      overdueDays: 'overdue_days'
    }
    queryParams.sortField = fieldMap[prop] || prop
    queryParams.sortOrder = order === 'ascending' ? 'asc' : 'desc'
  } else {
    queryParams.sortField = 'created_at'
    queryParams.sortOrder = 'desc'
  }
  fetchData()
}

const assignForm = reactive({
  caseIds: [],
  caseCount: 0,
  assignType: 'manual',
  handlerId: null,
  handlerIds: [],
  rule: 'count'
})

const followForm = reactive({
  caseId: null,
  followType: '电话',
  followResult: '',
  promiseAmount: 0,
  promiseDate: '',
  followContent: ''
})

const followRules = {
  followType: [{ required: true, message: '请选择', trigger: 'change' }],
  followResult: [{ required: true, message: '请选择', trigger: 'change' }],
  followContent: [{ required: true, message: '请输入', trigger: 'blur' }]
}

const filteredHandlers = computed(() => {
  if (!handlerSearch.value) return handlerList.value
  return handlerList.value.filter(h => 
    h.realName.includes(handlerSearch.value) || 
    h.deptName?.includes(handlerSearch.value)
  )
})

const phoneCollectorList = ref([])
const visitCollectorList = ref([])

const filteredHandlerList = computed(() => {
  if (batchForm.assignType === 'phone') {
    return phoneCollectorList.value
  }
  return visitCollectorList.value
})

const formatMoney = (value) => {
  if (!value) return '¥0'
  return '¥' + Number(value).toLocaleString('zh-CN', { maximumFractionDigits: 0 })
}

const getStatusText = (status) => {
  const map = { 0: '待分配', 1: '催收中', 2: '已结案', 3: '已核销', 4: '停催' }
  return map[status] || '未知'
}

const getStatusType = (status) => {
  const map = { 0: 'info', 1: 'primary', 2: 'success', 3: 'warning', 4: 'danger' }
  return map[status] || 'info'
}

const formatCaseArea = (value) => {
  if (!value) return '-'
  return value
}

const getLawsuitStatusText = (status) => {
  const map = { 0: '未起诉', 1: '起诉中', 2: '已判决', 3: '执行中', 4: '已结案' }
  return map[status] || '未起诉'
}

const getLawsuitStatusType = (status) => {
  const map = { 0: 'info', 1: 'warning', 2: 'primary', 3: 'danger', 4: 'success' }
  return map[status] || 'info'
}

const getFollowStatusText = (row) => {
  if (!row.lastFollowTime) {
    return '未跟进'
  }
  
  const lastTime = new Date(row.lastFollowTime)
  const now = new Date()
  const diffDays = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))
  
  if (diffDays > 7) {
    return '跟进警告'
  }
  return '正常跟进'
}

const getFollowStatusType = (row) => {
  if (!row.lastFollowTime) {
    return 'danger'
  }
  
  const lastTime = new Date(row.lastFollowTime)
  const now = new Date()
  const diffDays = Math.floor((now - lastTime) / (1000 * 60 * 60 * 24))
  
  if (diffDays > 7) {
    return 'warning'
  }
  return 'success'
}

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  const d = new Date(datetime)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hour = String(d.getHours()).padStart(2, '0')
  const minute = String(d.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hour}:${minute}`
}

const fetchData = async (refreshFilters = false) => {
  loading.value = true
  try {
    if (refreshFilters) {
      fetchCategoryAndArea()
    }
    
    const params = { ...queryParams }
    
    if (params.caseNo) {
      const caseNos = params.caseNo
        .split(/[,，\s\n]+/)
        .map(no => no.trim())
        .filter(no => no)
      if (caseNos.length > 1) {
        params.caseNos = caseNos.join(',')
        delete params.caseNo
      } else if (caseNos.length === 1) {
        params.caseNo = caseNos[0]
      } else {
        delete params.caseNo
      }
    } else {
      delete params.caseNo
    }
    
    if (params.assignTimeRange && params.assignTimeRange.length === 2) {
      params.assignTimeStart = params.assignTimeRange[0]
      params.assignTimeEnd = params.assignTimeRange[1]
    }
    delete params.assignTimeRange
    if (params.createdAtRange && params.createdAtRange.length === 2) {
      params.createdAtStart = params.createdAtRange[0]
      params.createdAtEnd = params.createdAtRange[1]
    }
    delete params.createdAtRange
    const res = await request({ url: '/case/list', method: 'get', params })
    if (res.code === 0) {
      caseList.value = res.data.items || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchHandlerList = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, workStatus: 1 } })
    if (res.code === 0) {
      handlerList.value = res.data.items || []
    }
    
    const phoneRes = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, workStatus: 1, roleId: 3 } })
    if (phoneRes.code === 0) {
      phoneCollectorList.value = phoneRes.data.items || []
    }
    
    const visitRes = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, workStatus: 1, roleId: 4 } })
    if (visitRes.code === 0) {
      visitCollectorList.value = visitRes.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchProjectList = async () => {
  try {
    const res = await request({ url: '/project/list', method: 'get', params: { perPage: 1000 } })
    if (res.code === 0) {
      projectList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchCategoryAndArea = async () => {
  try {
    const res = await request({ url: '/case/category-area-list', method: 'get' })
    if (res.code === 0) {
      categoryList.value = res.data.categories || []
      areaList.value = res.data.areas || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchTemplateList = async () => {
  try {
    const res = await request({ url: '/template/list', method: 'get', params: { perPage: 1000 } })
    if (res.code === 0) {
      templateList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const handleCaseNoFocus = (e) => {
  const target = e.target
  if (target.tagName === 'TEXTAREA') {
    target.rows = 3
    target.addEventListener('blur', () => {
      target.rows = 1
    }, { once: true })
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchCategoryAndArea()
  fetchData()
}

const handleReset = () => {
  Object.assign(queryParams, {
    page: 1,
    caseNo: '',
    debtorName: '',
    debtorPhone: '',
    idCard: '',
    projectId: null,
    caseStatus: null,
    caseStage: '',
    handlerId: null,
    overdueDaysMin: null,
    overdueDaysMax: null,
    debtAmountMin: null,
    debtAmountMax: null,
    assignTimeRange: null,
    createdAtRange: null
  })
  fetchData()
}

const handleSelectionChange = (rows) => {
  selectedCases.value = rows
}

const handleDetail = (row) => {
  const caseIds = caseList.value.map(c => c.id)
  const currentIndex = caseIds.indexOf(row.id)
  sessionStorage.setItem('caseNavList', JSON.stringify({
    caseIds: caseIds,
    index: currentIndex,
    from: 'case',
    timestamp: Date.now()
  }))
  router.push({ 
    path: `/case/detail/${row.id}`,
    query: { 
      name: row.debtorName
    }
  })
}

const openAssignDialog = () => {
  if (!selectedCases.value.length) {
    ElMessage.warning('请选择要分配的案件')
    return
  }
  assignForm.caseIds = selectedCases.value.map(c => c.id)
  assignForm.caseCount = selectedCases.value.length
  assignForm.handlerId = null
  assignForm.handlerIds = []
  assignForm.assignType = 'manual'
  selectedHandler.value = null
  handlerSearch.value = ''
  fetchHandlerList()
  assignVisible.value = true
}

const handleAssignOne = (row) => {
  selectedCases.value = [row]
  assignForm.caseIds = [row.id]
  assignForm.caseCount = 1
  assignForm.handlerId = null
  assignForm.handlerIds = []
  assignForm.assignType = 'manual'
  selectedHandler.value = null
  handlerSearch.value = ''
  fetchHandlerList()
  assignVisible.value = true
}

const handleHandlerChange = (user) => {
  if (user) {
    assignForm.handlerId = user.id
    assignForm.handlerName = user.realName
  } else {
    assignForm.handlerId = null
    assignForm.handlerName = ''
  }
}

const submitAssign = async () => {
  if (assignForm.assignType === 'manual') {
    if (!selectedHandler.value) {
      ElMessage.warning('请选择处理人')
      return
    }
    try {
      const res = await request({
        url: '/case/assign',
        method: 'post',
        data: {
          case_ids: assignForm.caseIds,
          handler_id: selectedHandler.value
        }
      })
      if (res.code === 0) {
        ElMessage.success(res.message || '分配成功')
        assignVisible.value = false
        fetchData()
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
          case_ids: assignForm.caseIds,
          handler_ids: assignForm.handlerIds,
          rule: assignForm.rule
        }
      })
      if (res.code === 0) {
        ElMessage.success(res.message || '分配成功')
        assignVisible.value = false
        fetchData()
        fetchHandlerList()
      }
    } catch (e) {
      console.error(e)
    }
  }
}

const handleFollow = (row) => {
  followForm.caseId = row.id
  followForm.followType = '电话'
  followForm.followResult = ''
  followForm.promiseAmount = 0
  followForm.promiseDate = ''
  followForm.followContent = ''
  followVisible.value = true
}

const submitFollow = async () => {
  const valid = await followFormRef.value.validate()
  if (!valid) return
  
  try {
    const res = await request({ url: '/follow', method: 'post', data: followForm })
    if (res.code === 0) {
      ElMessage.success('跟进成功')
      followVisible.value = false
      fetchData()
    }
  } catch (e) {
    console.error(e)
  }
}

const openBatchDialog = () => {
  if (!selectedCases.value.length) {
    ElMessage.warning('请先选择要分配的案件')
    return
  }
  batchSelectMode.value = 'manual'
  batchAssignType.value = 'phone'
  batchAssignMode.value = 'single'
  batchFilterByRole.value = false
  batchHandlerIds.value = []
  batchManualAssigns.value = {}
  batchRatioAssigns.value = {}
  batchSelectedHandlers.value = []
  fetchHandlerList()
  batchDialogVisible.value = true
}

const executeBatchAssign = async () => {
  if (!canExecuteAssign.value) {
    if (batchAssignMode.value === 'manual' && !manualAssignValid.value && !ratioAssignValid.value) {
      ElMessage.warning('请确保数量或比例任一满足条件')
    } else {
      ElMessage.warning('请完成分配设置')
    }
    return
  }
  
  if (hasAssignedCases.value.length > 0) {
    try {
      await ElMessageBox.confirm(
        `${assignedCasesWarning.value}，确定要重新分配吗？`,
        '提醒',
        {
          confirmButtonText: '确定分配',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
    } catch {
      return
    }
  }
  
  batchLoading.value = true
  try {
    const caseIds = batchSelectMode.value === 'allPages' 
      ? [] 
      : batchSelectedIds.value
    
    const res = await request({
      url: '/case/batch-assign',
      method: 'post',
      data: {
        case_ids: caseIds,
        handler_ids: batchHandlerIds.value,
        assign_type: batchAssignType.value,
        assign_mode: batchAssignMode.value,
        select_mode: batchSelectMode.value,
        query_params: batchSelectMode.value === 'allPages' ? queryParams : null,
        manual_assigns: batchAssignMode.value === 'manual' ? batchManualAssigns.value : null,
        ratio_assigns: batchAssignMode.value === 'manual' ? batchRatioAssigns.value : null
      }
    })
    if (res.code === 0) {
      ElMessage.success(res.message || '分配成功')
      batchDialogVisible.value = false
      selectedCases.value = []
      fetchData()
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('分配失败')
  } finally {
    batchLoading.value = false
  }
}

const batchStopCollect = async () => {
  if (!selectedCases.value.length) {
    ElMessage.warning('请先选择要停催的案件')
    return
  }
  
  const canStopCases = selectedCases.value.filter(c => c.caseStatus === 1)
  if (canStopCases.length === 0) {
    ElMessage.warning('所选案件中没有催收中的案件，无法停催')
    return
  }
  
  if (canStopCases.length < selectedCases.value.length) {
    const skipCount = selectedCases.value.length - canStopCases.length
    try {
      await ElMessageBox.confirm(
        `所选 ${selectedCases.value.length} 个案件中有 ${skipCount} 个不在催收中，将跳过。确定对 ${canStopCases.length} 个催收中的案件执行停催吗？`,
        '提示',
        { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
      )
    } catch {
      return
    }
  } else {
    try {
      await ElMessageBox.confirm(
        `确定对选中的 ${selectedCases.value.length} 个案件执行停催吗？停催后案件将暂停催收。`,
        '确认停催',
        { confirmButtonText: '确定停催', cancelButtonText: '取消', type: 'warning' }
      )
    } catch {
      return
    }
  }
  
  try {
    const caseIds = canStopCases.map(c => c.id)
    const res = await request({
      url: '/case/batch-stop',
      method: 'post',
      data: { case_ids: caseIds }
    })
    if (res.code === 0) {
      ElMessage.success(res.message || `成功停催 ${caseIds.length} 个案件`)
      selectedCases.value = []
      fetchData()
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('停催失败')
  }
}

const batchDelete = async () => {
  if (!selectedCases.value.length) {
    ElMessage.warning('请先选择要删除的案件')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `⚠️ 危险操作！您即将永久删除 ${selectedCases.value.length} 个案件！\n\n此操作不可恢复，案件数据将从数据库中彻底删除！\n\n请输入"确认删除"以继续操作。`,
      '⚠️ 严重警告',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'error',
        dangerouslyUseHTMLString: true,
        inputPattern: /^确认删除$/,
        inputErrorMessage: '请输入"确认删除"以确认操作',
        showInput: true
      }
    )
  } catch {
    return
  }
  
  try {
    const caseIds = selectedCases.value.map(c => c.id)
    const res = await request({
      url: '/case/batch-delete',
      method: 'post',
      data: { case_ids: caseIds }
    })
    if (res.code === 0) {
      ElMessage.success(res.message || `成功删除 ${caseIds.length} 个案件`)
      selectedCases.value = []
      fetchData()
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  const needRefresh = sessionStorage.getItem('case_list_need_refresh') === '1'
  if (needRefresh) {
    sessionStorage.removeItem('case_list_need_refresh')
  }
  fetchData()
  fetchHandlerList()
  fetchProjectList()
  fetchCategoryAndArea()
})
</script>

<style scoped>
.case-management {
  padding: 20px;
  background: #fff;
  min-height: calc(100vh - 100px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.filter-section {
  padding: 16px 0;
}

.filter-form {
  margin-bottom: 0;
}

.filter-form .el-form-item {
  margin-bottom: 8px;
}

.filter-form .el-icon.is-expand {
  transform: rotate(180deg);
}

.filter-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 8px 0;
  cursor: pointer;
  user-select: none;
}

.filter-more:hover .more-text {
  text-decoration: underline;
}

.filter-more .more-text {
  color: #409eff;
  font-size: 13px;
}

.filter-more .el-icon {
  color: #409eff;
  font-size: 12px;
  transition: transform 0.3s;
}

.filter-advanced {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #ebeef5;
}

.template-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.search-form {
  margin-bottom: 0;
}

.selected-cases-panel,
.handler-panel {
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 16px;
  background: #fafafa;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 500;
  color: #303133;
}

.selected-cases-list {
  max-height: 300px;
  overflow-y: auto;
  min-height: 60px;
}

.el-divider {
  margin: 16px 0;
}

.batch-selected-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background-color: #f0f9ff;
  border-radius: 4px;
  color: #409eff;
}

.batch-selected-info strong {
  color: #409eff;
  font-size: 16px;
}

:deep(.el-checkbox-group) {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

:deep(.el-checkbox) {
  margin-right: 0;
}

.batch-assign-container {
  display: flex;
  gap: 16px;
}

.batch-left-panel {
  width: 380px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.batch-right-panel {
  flex: 1;
  min-width: 0;
}

.panel-section {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  background: #fff;
}

.panel-section.full-height {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #f5f7fa;
  font-weight: 500;
  color: #303133;
  border-bottom: 1px solid #e4e7ed;
}

.section-header .el-icon {
  color: #409eff;
}

.multi-badge {
  margin-left: auto;
  font-size: 12px;
  color: #909399;
  font-weight: normal;
  background: #f0f2f5;
  padding: 2px 8px;
  border-radius: 10px;
}

.section-body {
  padding: 16px;
}

.panel-section.full-height .section-body {
  flex: 1;
  overflow: hidden;
}

.handler-section {
  height: calc(100% - 44px);
  display: flex;
  flex-direction: column;
}

.handler-section > div {
  flex: 1;
  min-height: 0;
}

.info-row {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
}

.info-item {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.info-item .label {
  font-size: 13px;
  color: #909399;
}

.info-item .value {
  font-size: 20px;
  font-weight: 600;
}

.info-item .value.primary {
  color: #409eff;
}

.info-item .value.success {
  color: #67c23a;
}

.info-item .unit {
  font-size: 13px;
  color: #909399;
}

.select-mode-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.mode-label {
  color: #606266;
  font-size: 13px;
}

.warning-tip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 12px;
  background: #fdf6ec;
  border-radius: 6px;
  color: #e6a23c;
  font-size: 13px;
  margin-top: 12px;
}

.warning-tip.warning {
  background: #fef0f0;
  color: #f56c6c;
}

.batch-assign-result {
  margin-top: 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
}

.result-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #f0f9ff;
  font-weight: 500;
  color: #303133;
  border-bottom: 1px solid #e4e7ed;
}

.result-header .el-icon {
  color: #409eff;
}

.manual-summary {
  margin-left: auto;
  display: flex;
  gap: 16px;
  font-size: 13px;
  font-weight: normal;
}

.manual-summary .valid {
  color: #67c23a;
}

.manual-summary .invalid {
  color: #f56c6c;
}

.result-body {
  padding: 16px;
  background: #fafbfc;
}

.handler-cards {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.handler-card {
  flex: 1;
  min-width: 200px;
  max-width: 300px;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
}

.card-header .avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #1e3a5f;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 500;
  font-size: 14px;
}

.card-header .info {
  flex: 1;
}

.card-header .name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.card-header .dept {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

.card-input {
  padding: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
  border-bottom: 1px solid #ebeef5;
}

.card-input .input-group {
  display: flex;
  align-items: center;
  gap: 4px;
}

.card-input .input-group .el-input-number {
  width: 70px;
}

.card-input .unit {
  font-size: 12px;
  color: #909399;
}

.card-input .divider {
  font-size: 12px;
  color: #c0c4cc;
}

.card-stats {
  padding: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.stat-label {
  color: #909399;
}

.stat-value {
  color: #303133;
  font-weight: 500;
}

.stat-value.highlight {
  color: #67c23a;
}

.stat-arrow {
  color: #c0c4cc;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.table-wrapper {
  width: 100%;
  overflow-x: auto;
}

:deep(.el-table__body-wrapper) {
  overflow-x: visible;
}

:deep(.el-table__header-wrapper) {
  overflow-x: visible;
}
</style>
