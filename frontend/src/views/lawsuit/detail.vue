<template>
  <div class="lawsuit-detail">
    <div class="page-header">
      <el-button @click="goBack" :icon="ArrowLeft">返回</el-button>
      <div class="header-info">
        <span class="title">{{ lawsuitData.lawsuitNo }}</span>
        <el-tag :type="getStatusType(lawsuitData.lawsuitStatus)" size="small">
          {{ getStatusText(lawsuitData.lawsuitStatus) }}
        </el-tag>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="openEditDialog">编辑</el-button>
        <el-button type="success" @click="openProgressDialog">添加进展</el-button>
        <el-button type="warning" @click="openFeeDialog">添加费用</el-button>
      </div>
    </div>
    
    <div class="content-wrapper">
      <div class="left-section">
        <el-card class="info-card">
          <template #header>
            <div class="card-title">基本信息</div>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="诉讼编号">{{ lawsuitData.lawsuitNo }}</el-descriptions-item>
            <el-descriptions-item label="案件编号">
              <el-link type="primary" @click="goToCase">{{ lawsuitData.caseNo }}</el-link>
            </el-descriptions-item>
            <el-descriptions-item label="客户姓名">{{ lawsuitData.debtorName }}</el-descriptions-item>
            <el-descriptions-item label="联系电话">{{ lawsuitData.debtorPhone }}</el-descriptions-item>
            <el-descriptions-item label="身份证号">{{ lawsuitData.debtorIdCard }}</el-descriptions-item>
            <el-descriptions-item label="案件类型">{{ lawsuitData.caseType || '-' }}</el-descriptions-item>
            <el-descriptions-item label="诉讼金额">{{ formatMoney(lawsuitData.lawsuitAmount) }}</el-descriptions-item>
            <el-descriptions-item label="欠款金额">{{ formatMoney(lawsuitData.debtAmount) }}</el-descriptions-item>
            <el-descriptions-item label="法院名称" :span="2">{{ lawsuitData.courtName || '-' }}</el-descriptions-item>
            <el-descriptions-item label="承办律师">{{ lawsuitData.lawyerName || '-' }}</el-descriptions-item>
            <el-descriptions-item label="律师助理">{{ lawsuitData.assistantName || '-' }}</el-descriptions-item>
            <el-descriptions-item label="立案日期">{{ formatDate(lawsuitData.filingDate) }}</el-descriptions-item>
            <el-descriptions-item label="开庭日期">{{ formatDate(lawsuitData.hearingDate) }}</el-descriptions-item>
            <el-descriptions-item label="判决日期">{{ formatDate(lawsuitData.judgmentDate) }}</el-descriptions-item>
            <el-descriptions-item label="诉讼阶段">{{ lawsuitData.lawsuitStage || '-' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
        
        <el-card class="info-card">
          <template #header>
            <div class="card-title">费用信息</div>
          </template>
          <el-descriptions :column="3" border>
            <el-descriptions-item label="诉讼费">{{ formatMoney(lawsuitData.courtFee) }}</el-descriptions-item>
            <el-descriptions-item label="律师费">{{ formatMoney(lawsuitData.lawyerFee) }}</el-descriptions-item>
            <el-descriptions-item label="其他费用">{{ formatMoney(lawsuitData.otherFee) }}</el-descriptions-item>
          </el-descriptions>
          <div class="fee-summary">
            <el-row :gutter="20">
              <el-col :span="8">
                <div class="fee-item">
                  <div class="fee-label">费用总计</div>
                  <div class="fee-value">{{ formatMoney(lawsuitData.totalFee) }}</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="fee-item">
                  <div class="fee-label">已缴费</div>
                  <div class="fee-value success">{{ formatMoney(lawsuitData.paidFee) }}</div>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="fee-item">
                  <div class="fee-label">待缴费</div>
                  <div class="fee-value danger">{{ formatMoney(lawsuitData.unpaidFee) }}</div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
        
        <el-card class="info-card">
          <template #header>
            <div class="card-title">判决信息</div>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="判决结果">
              {{ lawsuitData.judgmentResult || '-' }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </div>
      
      <div class="right-section">
        <el-card class="info-card">
          <template #header>
            <div class="card-title">诉讼进展</div>
          </template>
          <el-timeline v-if="progressList.length > 0">
            <el-timeline-item
              v-for="item in progressList"
              :key="item.id"
              :timestamp="formatDateTime(item.progressTime)"
              placement="top"
            >
              <div class="timeline-content">
                <div class="timeline-header">
                  <el-tag size="small">{{ item.progressType }}</el-tag>
                  <span class="handler">{{ item.handlerName }}</span>
                </div>
                <div class="timeline-body">{{ item.progressContent }}</div>
              </div>
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="暂无进展记录" :image-size="60" />
        </el-card>
        
        <el-card class="info-card">
          <template #header>
            <div class="card-title">费用明细</div>
          </template>
          <el-table :data="feeList" border stripe size="small" v-if="feeList.length > 0">
            <el-table-column prop="feeType" label="费用类型" width="100" />
            <el-table-column label="金额" width="100" align="right">
              <template #default="{ row }">
                {{ formatMoney(row.feeAmount) }}
              </template>
            </el-table-column>
            <el-table-column label="缴费状态" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="row.payStatus === 1 ? 'success' : 'warning'" size="small">
                  {{ row.payStatus === 1 ? '已缴' : '待缴' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button v-if="row.payStatus === 0" type="primary" link size="small" @click="handlePayFee(row)">缴费</el-button>
                <el-button type="primary" link size="small" @click="handleSyncFee(row)" v-if="row.syncToDebt !== 1">同步欠款</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-else description="暂无费用记录" :image-size="60" />
        </el-card>
      </div>
    </div>
    
    <el-dialog v-model="progressDialogVisible" title="添加诉讼进展" width="500px" destroy-on-close>
      <el-form :model="progressForm" :rules="progressRules" ref="progressFormRef" label-width="100px">
        <el-form-item label="进展类型" prop="progressType">
          <el-select v-model="progressForm.progressType" placeholder="请选择" style="width: 100%">
            <el-option label="立案申请" value="立案申请" />
            <el-option label="已立案" value="已立案" />
            <el-option label="送达传票" value="送达传票" />
            <el-option label="开庭审理" value="开庭审理" />
            <el-option label="判决" value="判决" />
            <el-option label="执行申请" value="执行申请" />
            <el-option label="执行中" value="执行中" />
            <el-option label="结案" value="结案" />
          </el-select>
        </el-form-item>
        <el-form-item label="进展时间">
          <el-date-picker v-model="progressForm.progressTime" type="datetime" placeholder="选择时间" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="进展内容">
          <el-input v-model="progressForm.progressContent" type="textarea" :rows="3" placeholder="请输入进展内容" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="progressDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAddProgress" :loading="progressLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="feeDialogVisible" title="添加诉讼费用" width="500px" destroy-on-close>
      <el-form :model="feeForm" :rules="feeRules" ref="feeFormRef" label-width="100px">
        <el-form-item label="费用类型" prop="feeType">
          <el-select v-model="feeForm.feeType" placeholder="请选择" style="width: 100%">
            <el-option label="诉讼费" value="诉讼费" />
            <el-option label="律师费" value="律师费" />
            <el-option label="保全费" value="保全费" />
            <el-option label="执行费" value="执行费" />
            <el-option label="鉴定费" value="鉴定费" />
            <el-option label="其他费用" value="其他费用" />
          </el-select>
        </el-form-item>
        <el-form-item label="费用金额" prop="feeAmount">
          <el-input-number v-model="feeForm.feeAmount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="费用日期">
          <el-date-picker v-model="feeForm.feeDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="feeForm.remark" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="feeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAddFee" :loading="feeLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import request from '@/utils/request'

const route = useRoute()
const router = useRouter()

const lawsuitData = ref({})
const progressList = ref([])
const feeList = ref([])

const progressDialogVisible = ref(false)
const feeDialogVisible = ref(false)
const progressLoading = ref(false)
const feeLoading = ref(false)

const progressFormRef = ref(null)
const feeFormRef = ref(null)

const progressForm = reactive({
  lawsuitId: null,
  progressType: '',
  progressContent: '',
  progressTime: ''
})

const feeForm = reactive({
  lawsuitId: null,
  feeType: '',
  feeAmount: 0,
  feeDate: '',
  remark: ''
})

const progressRules = {
  progressType: [{ required: true, message: '请选择进展类型', trigger: 'change' }]
}

const feeRules = {
  feeType: [{ required: true, message: '请选择费用类型', trigger: 'change' }],
  feeAmount: [{ required: true, message: '请输入费用金额', trigger: 'blur' }]
}

const getStatusType = (status) => {
  const types = { 0: 'info', 1: 'primary', 2: 'warning', 3: 'success', 4: 'danger', 5: '' }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = { 0: '立案申请', 1: '已立案', 2: '审理中', 3: '已判决', 4: '执行中', 5: '已结案' }
  return texts[status] || '未知'
}

const formatMoney = (val) => {
  if (!val && val !== 0) return '-'
  return '¥' + Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

const formatDate = (val) => {
  if (!val) return '-'
  return val.substring(0, 10)
}

const formatDateTime = (val) => {
  if (!val) return '-'
  return val.substring(0, 16).replace('T', ' ')
}

const fetchDetail = async () => {
  try {
    const res = await request({
      url: `/lawsyer/case/${route.params.id}`,
      method: 'get'
    })
    if (res.code === 0) {
      lawsuitData.value = res.data
      progressList.value = res.data.progressList || []
      feeList.value = res.data.feeList || []
    }
  } catch (e) {
    console.error(e)
  }
}

const goBack = () => {
  router.push('/lawsuit/case')
}

const goToCase = () => {
  router.push(`/case/detail/${lawsuitData.value.caseId}`)
}

const openEditDialog = () => {
  router.push(`/lawsuit/case/edit/${route.params.id}`)
}

const openProgressDialog = () => {
  Object.assign(progressForm, {
    lawsuitId: route.params.id,
    progressType: '',
    progressContent: '',
    progressTime: ''
  })
  progressDialogVisible.value = true
}

const openFeeDialog = () => {
  Object.assign(feeForm, {
    lawsuitId: route.params.id,
    feeType: '',
    feeAmount: 0,
    feeDate: '',
    remark: ''
  })
  feeDialogVisible.value = true
}

const handleAddProgress = async () => {
  const valid = await progressFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  progressLoading.value = true
  try {
    const res = await request({
      url: '/lawsyer/progress/create',
      method: 'post',
      data: progressForm
    })
    if (res.code === 0) {
      ElMessage.success('添加成功')
      progressDialogVisible.value = false
      fetchDetail()
    }
  } catch (e) {
    console.error(e)
  } finally {
    progressLoading.value = false
  }
}

const handleAddFee = async () => {
  const valid = await feeFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  feeLoading.value = true
  try {
    const res = await request({
      url: '/lawsyer/fee/create',
      method: 'post',
      data: feeForm
    })
    if (res.code === 0) {
      ElMessage.success('添加成功')
      feeDialogVisible.value = false
      fetchDetail()
    }
  } catch (e) {
    console.error(e)
  } finally {
    feeLoading.value = false
  }
}

const handlePayFee = async (row) => {
  try {
    const res = await request({
      url: `/lawsyer/fee/${row.id}/pay`,
      method: 'post'
    })
    if (res.code === 0) {
      ElMessage.success('缴费成功')
      fetchDetail()
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSyncFee = async (row) => {
  try {
    const res = await request({
      url: `/lawsyer/fee/${row.id}/sync`,
      method: 'post'
    })
    if (res.code === 0) {
      ElMessage.success('同步成功')
      fetchDetail()
    }
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  fetchDetail()
})
</script>

<style scoped>
.lawsuit-detail {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 100px);
}

.page-header {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  background: #fff;
  padding: 16px 20px;
  border-radius: 4px;
}

.header-info {
  flex: 1;
  margin-left: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.title {
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.content-wrapper {
  display: flex;
  gap: 20px;
}

.left-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.right-section {
  width: 400px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.info-card {
  background: #fff;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
}

.fee-summary {
  margin-top: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}

.fee-item {
  text-align: center;
}

.fee-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.fee-value {
  font-size: 20px;
  font-weight: 600;
}

.fee-value.success {
  color: #67c23a;
}

.fee-value.danger {
  color: #f56c6c;
}

.timeline-content {
  padding: 8px 0;
}

.timeline-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.handler {
  font-size: 12px;
  color: #909399;
}

.timeline-body {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
}
</style>
