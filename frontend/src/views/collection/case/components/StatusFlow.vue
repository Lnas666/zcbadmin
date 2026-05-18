<template>
  <div class="case-status-flow" :class="{ 'in-tab': inTab }">
    <div class="flow-title" v-if="!inTab">案件状态流转</div>
    <div class="flow-container">
      <div 
        v-for="(step, index) in flowSteps" 
        :key="index"
        class="flow-step"
        :class="{
          active: isStepActive(step.status),
          completed: isStepCompleted(step.status),
          current: isCurrentStep(step.status)
        }"
      >
        <div class="step-icon">
          <el-icon v-if="isStepCompleted(step.status) && step.status !== currentStatus">
            <Check />
          </el-icon>
          <el-icon v-else-if="isCurrentStep(step.status)">
            <Loading />
          </el-icon>
          <span v-else>{{ index + 1 }}</span>
        </div>
        <div class="step-content">
          <div class="step-name">{{ step.name }}</div>
          <div class="step-time" v-if="getStepTime(step.status)">
            {{ getStepTime(step.status) }}
          </div>
        </div>
        <div 
          v-if="index < flowSteps.length - 1" 
          class="step-arrow"
          :class="{ active: isStepCompleted(step.status) }"
        >
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>
    </div>
    
    <div class="flow-branches" v-if="showBranches">
      <div class="branch-row">
        <div 
          class="branch-item"
          :class="{ active: caseData.lawsuitStatus >= 1 }"
          v-if="currentStatus === 1"
        >
          <el-icon><Document /></el-icon>
          <span>起诉流程</span>
          <span v-if="caseData.lawsuitStatus >= 1" class="branch-status">
            {{ getLawsuitStatusText(caseData.lawsuitStatus) }}
          </span>
        </div>
        <div 
          class="branch-item"
          :class="{ active: hasPendingVisit }"
          v-if="currentStatus === 1"
        >
          <el-icon><Location /></el-icon>
          <span>外访流程</span>
          <span v-if="hasPendingVisit" class="branch-status">进行中</span>
        </div>
      </div>
    </div>
    
    <div class="flow-info">
      <div class="info-item">
        <span class="info-label">当前状态：</span>
        <span class="info-value">{{ getStatusText(currentStatus) }}</span>
      </div>
      <div class="info-item" v-if="caseData.currentHandlerName">
        <span class="info-label">处理人：</span>
        <span class="info-value">{{ caseData.currentHandlerName }}</span>
      </div>
      <div class="info-item" v-if="caseData.lastFollowTime">
        <span class="info-label">最后跟进：</span>
        <span class="info-value">{{ formatDateTime(caseData.lastFollowTime) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Check, Loading, ArrowRight, Document, Location } from '@element-plus/icons-vue'

const props = defineProps({
  caseData: {
    type: Object,
    required: true
  },
  hasPendingVisit: {
    type: Boolean,
    default: false
  },
  inTab: {
    type: Boolean,
    default: false
  }
})

const currentStatus = computed(() => props.caseData.caseStatus)

const flowSteps = [
  { name: '待分配', status: 0 },
  { name: '催收中', status: 1 },
  { name: '已结案', status: 2 }
]

const isStepActive = (status) => {
  return currentStatus.value >= status
}

const isStepCompleted = (status) => {
  return currentStatus.value > status
}

const isCurrentStep = (status) => {
  return currentStatus.value === status
}

const getStepTime = (status) => {
  if (status === 0 && props.caseData.createdAt) {
    return '创建: ' + formatDateTime(props.caseData.createdAt)
  }
  if (status === 1 && props.caseData.assignTime) {
    return '分配: ' + formatDateTime(props.caseData.assignTime)
  }
  if (status === 2 && props.caseData.finishTime) {
    return '结案: ' + formatDateTime(props.caseData.finishTime)
  }
  return null
}

const showBranches = computed(() => {
  return currentStatus.value === 1
})

const getStatusText = (status) => {
  const texts = {
    0: '待分配',
    1: '催收中',
    2: '已结案',
    3: '已暂停',
    4: '已停催'
  }
  return texts[status] || '未知'
}

const getLawsuitStatusText = (status) => {
  const texts = {
    0: '未起诉',
    1: '待接案',
    2: '审理中',
    3: '已判决',
    4: '执行中',
    5: '已结案'
  }
  return texts[status] || '未起诉'
}

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  if (typeof datetime === 'string') {
    return datetime.replace('T', ' ').substring(0, 16)
  }
  return new Date(datetime).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<style scoped>
.case-status-flow {
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 16px;
  margin-bottom: 16px;
}

.case-status-flow.in-tab {
  background: transparent;
  border: none;
  padding: 0;
  margin-bottom: 0;
}

.flow-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 12px;
  color: #303133;
}

.flow-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.flow-step {
  display: flex;
  align-items: center;
  flex: 1;
}

.step-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  transition: all 0.3s;
  border: 2px solid #dcdfe6;
  color: #909399;
}

.flow-step.completed .step-icon {
  background: #fff;
  border-color: #67c23a;
  color: #67c23a;
}

.flow-step.current .step-icon {
  background: #409eff;
  border-color: #409eff;
  color: #fff;
}

.step-content {
  margin-left: 10px;
}

.step-name {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
}

.step-time {
  font-size: 11px;
  color: #909399;
  margin-top: 2px;
}

.step-arrow {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 6px;
  color: #dcdfe6;
  transition: all 0.3s;
}

.step-arrow.active {
  color: #67c23a;
}

.flow-branches {
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 10px;
  margin-bottom: 12px;
}

.branch-row {
  display: flex;
  gap: 16px;
}

.branch-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #f5f7fa;
  border-radius: 4px;
  font-size: 12px;
  color: #909399;
  transition: all 0.3s;
}

.branch-item.active {
  color: #409eff;
  background: #ecf5ff;
}

.branch-status {
  color: #e6a23c;
  font-weight: 500;
}

.flow-info {
  display: flex;
  gap: 20px;
  padding-top: 10px;
  border-top: 1px solid #e4e7ed;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.info-label {
  font-size: 12px;
  color: #909399;
}

.info-value {
  font-size: 12px;
  font-weight: 500;
  color: #303133;
}
</style>
