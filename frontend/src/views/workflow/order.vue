<template>
  <div class="work-order-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>工单管理</span>
          <el-button type="primary" size="small" @click="handleAdd">提交工单</el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="工单类型">
          <el-select v-model="searchForm.orderType" placeholder="请选择" clearable>
            <el-option v-for="item in orderTypes" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="工单状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="待审批" :value="0" />
            <el-option label="待处理" :value="1" />
            <el-option label="已完成" :value="3" />
            <el-option label="已驳回" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="orderList" style="width: 100%" v-loading="loading">
        <el-table-column prop="orderNo" label="工单编号" width="150" />
        <el-table-column prop="orderTitle" label="工单标题" min-width="200" />
        <el-table-column prop="orderType" label="工单类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getOrderTypeTag(row.orderType)">{{ getOrderTypeLabel(row.orderType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="applicantName" label="申请人" width="100" />
        <el-table-column prop="handlerName" label="处理人" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getOrderStatusType(row.status)">{{ getOrderStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80">
          <template #default="{ row }">
            <el-tag :type="getPriorityType(row.priority)" size="small">{{ getPriorityLabel(row.priority) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="applyTime" label="申请时间" width="180" />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleDetail(row)">查看</el-button>
            <el-button v-if="row.status === 0" type="success" size="small" @click="handleApprove(row)">审批</el-button>
            <el-button v-if="row.status === 1 && row.handlerId === currentUserId" type="warning" size="small" @click="handleComplete(row)">完成</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.perPage"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        class="pagination"
      />
    </el-card>
    
    <el-dialog v-model="addDialogVisible" title="提交工单" width="700px" :close-on-click-modal="false">
      <el-form :model="orderForm" :rules="orderRules" ref="orderFormRef" label-width="100px">
        <el-form-item label="工单类型" prop="orderType">
          <el-select v-model="orderForm.orderType" placeholder="请选择工单类型" @change="handleOrderTypeChange">
            <el-option v-for="item in orderTypes" :key="item.value" :label="item.label" :value="item.value">
              <div class="order-type-option">
                <span class="type-label">{{ item.label }}</span>
                <span class="type-desc">{{ item.desc }}</span>
              </div>
            </el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="工单标题" prop="orderTitle">
          <el-input v-model="orderForm.orderTitle" placeholder="请输入工单标题" />
        </el-form-item>
        
        <el-form-item label="关联案件">
          <el-input v-model="orderForm.caseNo" placeholder="请输入关联案件编号（可选）" />
        </el-form-item>
        
        <customer-selector v-model="orderForm.customerIds" />
        
        <el-divider content-position="left" v-if="orderForm.orderType">
          <el-icon><Setting /></el-icon> {{ getOrderTypeLabel(orderForm.orderType) }}详细信息
        </el-divider>
        
        <template v-if="orderForm.orderType === 'case_assign'">
          <el-form-item label="分配类型" prop="assignType">
            <el-radio-group v-model="orderForm.assignType">
              <el-radio value="phone">电催</el-radio>
              <el-radio value="visit">外访</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="分配原因" prop="assignReason">
            <el-input v-model="orderForm.assignReason" type="textarea" :rows="2" placeholder="请输入分配原因" />
          </el-form-item>
          <el-form-item label="期望处理人" prop="expectHandlerId">
            <el-select v-model="orderForm.expectHandlerId" placeholder="请选择期望处理人" filterable>
              <el-option v-for="user in collectorList" :key="user.id" :label="user.realName" :value="user.id" />
            </el-select>
          </el-form-item>
        </template>
        
        <template v-if="orderForm.orderType === 'visit'">
          <el-form-item label="外访类型" prop="visitType">
            <el-select v-model="orderForm.visitType" placeholder="请选择外访类型">
              <el-option label="上门催收" value="collect" />
              <el-option label="实地调查" value="investigate" />
              <el-option label="送达通知" value="notify" />
              <el-option label="其他" value="other" />
            </el-select>
          </el-form-item>
          <el-form-item label="计划日期" prop="visitDate">
            <el-date-picker v-model="orderForm.visitDate" type="date" placeholder="选择计划日期" style="width: 100%" />
          </el-form-item>
          <el-form-item label="外访地址" prop="visitAddress">
            <el-input v-model="orderForm.visitAddress" placeholder="请输入外访地址" />
          </el-form-item>
          <el-form-item label="外访目的" prop="visitPurpose">
            <el-input v-model="orderForm.visitPurpose" type="textarea" :rows="2" placeholder="请输入外访目的" />
          </el-form-item>
        </template>
        
        <template v-if="orderForm.orderType === 'lawsuit'">
          <el-form-item label="起诉类型" prop="lawsuitType">
            <el-select v-model="orderForm.lawsuitType" placeholder="请选择起诉类型">
              <el-option label="民事诉讼" value="civil" />
              <el-option label="刑事报案" value="criminal" />
              <el-option label="仲裁申请" value="arbitration" />
            </el-select>
          </el-form-item>
          <el-form-item label="起诉金额" prop="lawsuitAmount">
            <el-input-number v-model="orderForm.lawsuitAmount" :precision="2" :min="0" style="width: 100%" />
          </el-form-item>
          <el-form-item label="起诉原因" prop="lawsuitReason">
            <el-input v-model="orderForm.lawsuitReason" type="textarea" :rows="2" placeholder="请输入起诉原因" />
          </el-form-item>
          <el-form-item label="证据材料" prop="evidenceFiles">
            <el-upload
              action="#"
              :auto-upload="false"
              :on-change="handleEvidenceChange"
              multiple>
              <el-button type="primary">上传证据</el-button>
              <template #tip>
                <div class="el-upload__tip">支持上传多个证据文件</div>
              </template>
            </el-upload>
          </el-form-item>
        </template>
        
        <template v-if="orderForm.orderType === 'expense'">
          <el-form-item label="费用类型" prop="expenseType">
            <el-select v-model="orderForm.expenseType" placeholder="请选择费用类型">
              <el-option label="交通费" value="traffic" />
              <el-option label="住宿费" value="hotel" />
              <el-option label="餐饮费" value="meal" />
              <el-option label="通讯费" value="communication" />
              <el-option label="其他" value="other" />
            </el-select>
          </el-form-item>
          <el-form-item label="费用金额" prop="expenseAmount">
            <el-input-number v-model="orderForm.expenseAmount" :precision="2" :min="0" style="width: 100%" />
          </el-form-item>
          <el-form-item label="费用日期" prop="expenseDate">
            <el-date-picker v-model="orderForm.expenseDate" type="date" placeholder="选择费用日期" style="width: 100%" />
          </el-form-item>
          <el-form-item label="费用说明" prop="expenseDesc">
            <el-input v-model="orderForm.expenseDesc" type="textarea" :rows="2" placeholder="请输入费用说明" />
          </el-form-item>
          <el-form-item label="票据附件" prop="receiptFiles">
            <el-upload
              action="#"
              :auto-upload="false"
              :on-change="handleReceiptChange"
              multiple>
              <el-button type="primary">上传票据</el-button>
              <template #tip>
                <div class="el-upload__tip">支持上传多个票据图片</div>
              </template>
            </el-upload>
          </el-form-item>
        </template>
        
        <template v-if="orderForm.orderType === 'special'">
          <el-form-item label="处理类型" prop="specialType">
            <el-select v-model="orderForm.specialType" placeholder="请选择处理类型">
              <el-option label="减免申请" value="reduce" />
              <el-option label="分期申请" value="installment" />
              <el-option label="停催申请" value="stop" />
              <el-option label="争议处理" value="dispute" />
              <el-option label="其他" value="other" />
            </el-select>
          </el-form-item>
          <el-form-item label="处理原因" prop="specialReason">
            <el-input v-model="orderForm.specialReason" type="textarea" :rows="3" placeholder="请详细说明需要特殊处理的原因" />
          </el-form-item>
          <el-form-item label="期望方案" prop="expectScheme">
            <el-input v-model="orderForm.expectScheme" type="textarea" :rows="2" placeholder="请描述期望的处理方案" />
          </el-form-item>
        </template>
        
        <template v-if="orderForm.orderType === 'reduction'">
          <el-form-item label="减免类型" prop="reductionType">
            <el-select v-model="orderForm.reductionType" placeholder="请选择减免类型">
              <el-option label="利息减免" value="interest" />
              <el-option label="违约金减免" value="penalty" />
              <el-option label="本金减免" value="principal" />
              <el-option label="综合减免" value="total" />
            </el-select>
          </el-form-item>
          <el-form-item label="减免金额" prop="reductionAmount">
            <el-input-number v-model="orderForm.reductionAmount" :precision="2" :min="0" style="width: 100%" />
          </el-form-item>
          <el-form-item label="减免原因" prop="reductionReason">
            <el-input v-model="orderForm.reductionReason" type="textarea" :rows="3" placeholder="请输入减免原因" />
          </el-form-item>
        </template>
        
        <template v-if="orderForm.orderType === 'other'">
          <el-form-item label="工单内容" prop="orderContent">
            <el-input v-model="orderForm.orderContent" type="textarea" :rows="4" placeholder="请输入工单内容" />
          </el-form-item>
        </template>
        
        <el-divider content-position="left">
          <el-icon><User /></el-icon> 处理信息
        </el-divider>
        
        <el-form-item label="处理人" prop="handlerId">
          <el-select v-model="orderForm.handlerId" placeholder="请选择处理人" filterable>
            <el-option v-for="user in handlerList" :key="user.id" :label="`${user.realName} (${user.deptName || ''})`" :value="user.id" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="orderForm.priority" placeholder="请选择优先级">
            <el-option label="高" :value="3" />
            <el-option label="中" :value="2" />
            <el-option label="低" :value="1" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitOrder" :loading="submitLoading">提交</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="detailDialogVisible" title="工单详情" width="800px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="工单编号">{{ currentOrder.orderNo }}</el-descriptions-item>
        <el-descriptions-item label="工单类型">
          <el-tag :type="getOrderTypeTag(currentOrder.orderType)">{{ getOrderTypeLabel(currentOrder.orderType) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="工单标题" :span="2">{{ currentOrder.orderTitle }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{ currentOrder.applicantName }}</el-descriptions-item>
        <el-descriptions-item label="处理人">{{ currentOrder.handlerName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="关联案件">{{ currentOrder.caseNo || '-' }}</el-descriptions-item>
        <el-descriptions-item label="优先级">
          <el-tag :type="getPriorityType(currentOrder.priority)" size="small">{{ getPriorityLabel(currentOrder.priority) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="工单状态">
          <el-tag :type="getOrderStatusType(currentOrder.status)">{{ getOrderStatusLabel(currentOrder.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ currentOrder.applyTime }}</el-descriptions-item>
        <el-descriptions-item label="完成时间">{{ currentOrder.finishTime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="工单内容" :span="2">{{ currentOrder.orderContent || '-' }}</el-descriptions-item>
        <el-descriptions-item v-if="currentOrder.result" label="处理结果" :span="2">{{ currentOrder.result }}</el-descriptions-item>
      </el-descriptions>
      
      <div v-if="currentOrder.flows && currentOrder.flows.length > 0" class="flow-section">
        <h4>处理流程</h4>
        <el-timeline>
          <el-timeline-item v-for="flow in currentOrder.flows" :key="flow.id" :timestamp="flow.handleTime" placement="top">
            <div class="flow-item">
              <div class="flow-node">{{ flow.nodeName }}</div>
              <div class="flow-handler">处理人: {{ flow.handlerName }}</div>
              <div v-if="flow.handleRemark" class="flow-remark">备注: {{ flow.handleRemark }}</div>
            </div>
          </el-timeline-item>
        </el-timeline>
      </div>
    </el-dialog>
    
    <el-dialog v-model="approveDialogVisible" title="审批工单" width="600px">
      <el-form :model="approveForm" :rules="approveRules" ref="approveFormRef" label-width="100px">
        <el-form-item label="审批结果" prop="approveStatus">
          <el-radio-group v-model="approveForm.approveStatus">
            <el-radio :value="1">通过</el-radio>
            <el-radio :value="2">驳回</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审批意见" prop="approveRemark">
          <el-input v-model="approveForm.approveRemark" type="textarea" :rows="4" placeholder="请输入审批意见" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitApprove" :loading="approveLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="completeDialogVisible" title="完成工单" width="600px">
      <el-form :model="completeForm" ref="completeFormRef" label-width="100px">
        <el-form-item label="处理结果">
          <el-input v-model="completeForm.result" type="textarea" :rows="4" placeholder="请输入处理结果" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="completeForm.remark" type="textarea" :rows="2" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="completeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitComplete" :loading="completeLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Setting, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/store'
import request from '@/utils/request'
import CustomerSelector from '@/components/CustomerSelector.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const currentUserId = computed(() => userStore.userInfo?.id)

const loading = ref(false)
const orderList = ref([])
const userList = ref([])
const collectorList = ref([])
const handlerList = ref([])

const orderTypes = [
  { value: 'case_assign', label: '案件分配', desc: '申请将案件分配给其他催收员' },
  { value: 'visit', label: '外访派单', desc: '申请对债务人进行外访' },
  { value: 'lawsuit', label: '起诉申请', desc: '申请对案件进行起诉' },
  { value: 'reduction', label: '减免申请', desc: '申请对欠款进行减免' },
  { value: 'expense', label: '费用报销', desc: '申请报销相关费用' },
  { value: 'special', label: '特殊处理', desc: '申请对案件进行特殊处理' },
  { value: 'other', label: '其他', desc: '其他工作事项' }
]

const pagination = ref({
  page: 1,
  perPage: 20,
  total: 0
})

const searchForm = ref({
  orderType: '',
  status: ''
})

const addDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const submitLoading = ref(false)

const orderFormRef = ref()

const currentOrder = ref({})

const orderForm = ref({
  orderType: '',
  orderTitle: '',
  caseNo: '',
  caseId: '',
  customerIds: [],
  handlerId: '',
  priority: 2,
  orderContent: '',
  assignType: 'phone',
  assignReason: '',
  expectHandlerId: '',
  visitType: '',
  visitDate: '',
  visitAddress: '',
  visitPurpose: '',
  lawsuitType: '',
  lawsuitAmount: 0,
  lawsuitReason: '',
  evidenceFiles: [],
  reductionType: '',
  reductionAmount: 0,
  reductionReason: '',
  expenseType: '',
  expenseAmount: 0,
  expenseDate: '',
  expenseDesc: '',
  receiptFiles: [],
  specialType: '',
  specialReason: '',
  expectScheme: ''
})

const approveDialogVisible = ref(false)
const approveLoading = ref(false)
const approveFormRef = ref()
const approveForm = reactive({
  approveStatus: 1,
  approveRemark: ''
})
const approveRules = {
  approveStatus: [{ required: true, message: '请选择审批结果', trigger: 'change' }]
}

const completeDialogVisible = ref(false)
const completeLoading = ref(false)
const completeFormRef = ref()
const completeForm = reactive({
  result: '',
  remark: ''
})

const currentOrderId = ref(null)

const orderRules = {
  orderType: [{ required: true, message: '请选择工单类型', trigger: 'change' }],
  orderTitle: [{ required: true, message: '请输入工单标题', trigger: 'blur' }],
  handlerId: [{ required: true, message: '请选择处理人', trigger: 'change' }]
}

const fetchOrderList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      perPage: pagination.value.perPage,
      ...searchForm.value
    }
    
    const res = await request({ url: '/workflow/order/list', method: 'get', params })
    if (res.code === 0) {
      orderList.value = res.data.list
      pagination.value.total = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchUserList = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, workStatus: 1 } })
    if (res.code === 0) {
      userList.value = res.data.list
      handlerList.value = res.data.list
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchCollectorList = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, workStatus: 1, roleId: 3 } })
    if (res.code === 0) {
      collectorList.value = res.data.list
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  pagination.value.page = 1
  fetchOrderList()
}

const handleReset = () => {
  searchForm.value = {
    orderType: '',
    status: ''
  }
  handleSearch()
}

const handleSizeChange = () => {
  pagination.value.page = 1
  fetchOrderList()
}

const handlePageChange = () => {
  fetchOrderList()
}

const handleOrderTypeChange = (type) => {
  const typeConfig = orderTypes.find(t => t.value === type)
  if (typeConfig && !orderForm.value.orderTitle) {
    orderForm.value.orderTitle = typeConfig.label + '申请'
  }
}

const handleEvidenceChange = (file) => {
  orderForm.value.evidenceFiles.push(file.raw)
}

const handleReceiptChange = (file) => {
  orderForm.value.receiptFiles.push(file.raw)
}

const handleAdd = () => {
  orderForm.value = {
    orderType: '',
    orderTitle: '',
    caseNo: '',
    caseId: '',
    customerIds: [],
    handlerId: '',
    priority: 2,
    orderContent: '',
    assignType: 'phone',
    assignReason: '',
    expectHandlerId: '',
    visitType: '',
    visitDate: '',
    visitAddress: '',
    visitPurpose: '',
    lawsuitType: '',
    lawsuitAmount: 0,
    lawsuitReason: '',
    evidenceFiles: [],
    reductionType: '',
    reductionAmount: 0,
    reductionReason: '',
    expenseType: '',
    expenseAmount: 0,
    expenseDate: '',
    expenseDesc: '',
    receiptFiles: [],
    specialType: '',
    specialReason: '',
    expectScheme: ''
  }
  addDialogVisible.value = true
}

const handleSubmitOrder = async () => {
  const valid = await orderFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  try {
    const submitData = { ...orderForm.value }
    if (submitData.orderType !== 'other') {
      submitData.orderContent = buildOrderContent()
    }
    
    const res = await request({
      url: '/workflow/order',
      method: 'post',
      data: submitData
    })
    
    if (res.code === 0) {
      ElMessage.success('提交成功')
      addDialogVisible.value = false
      fetchOrderList()
    }
  } catch (e) {
    console.error(e)
  } finally {
    submitLoading.value = false
  }
}

const buildOrderContent = () => {
  const type = orderForm.value.orderType
  let content = ''
  
  if (type === 'case_assign') {
    content = `分配类型: ${orderForm.value.assignType === 'phone' ? '电催' : '外访'}\n`
    content += `分配原因: ${orderForm.value.assignReason}\n`
    content += `期望处理人: ${collectorList.value.find(u => u.id === orderForm.value.expectHandlerId)?.realName || '-'}`
  } else if (type === 'visit') {
    content = `外访类型: ${orderForm.value.visitType}\n`
    content += `计划日期: ${orderForm.value.visitDate}\n`
    content += `外访地址: ${orderForm.value.visitAddress}\n`
    content += `外访目的: ${orderForm.value.visitPurpose}`
  } else if (type === 'lawsuit') {
    content = `起诉类型: ${orderForm.value.lawsuitType}\n`
    content += `起诉金额: ${orderForm.value.lawsuitAmount}元\n`
    content += `起诉原因: ${orderForm.value.lawsuitReason}`
  } else if (type === 'expense') {
    content = `费用类型: ${orderForm.value.expenseType}\n`
    content += `费用金额: ${orderForm.value.expenseAmount}元\n`
    content += `费用日期: ${orderForm.value.expenseDate}\n`
    content += `费用说明: ${orderForm.value.expenseDesc}`
  } else if (type === 'special') {
    content = `处理类型: ${orderForm.value.specialType}\n`
    content += `处理原因: ${orderForm.value.specialReason}\n`
    content += `期望方案: ${orderForm.value.expectScheme}`
  }
  
  return content
}

const handleDetail = async (row) => {
  try {
    const res = await request({ url: `/workflow/order/${row.id}`, method: 'get' })
    if (res.code === 0) {
      currentOrder.value = res.data
      detailDialogVisible.value = true
    }
  } catch (e) {
    console.error(e)
  }
}

const handleApprove = (row) => {
  currentOrderId.value = row.id
  approveForm.approveStatus = 1
  approveForm.approveRemark = ''
  approveDialogVisible.value = true
}

const handleSubmitApprove = async () => {
  const valid = await approveFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  approveLoading.value = true
  try {
    const res = await request({
      url: `/workflow/order/${currentOrderId.value}/approve`,
      method: 'post',
      data: approveForm
    })
    
    if (res.code === 0) {
      ElMessage.success('审批成功')
      approveDialogVisible.value = false
      fetchOrderList()
    }
  } catch (e) {
    console.error(e)
  } finally {
    approveLoading.value = false
  }
}

const handleComplete = (row) => {
  currentOrderId.value = row.id
  completeForm.result = ''
  completeForm.remark = ''
  completeDialogVisible.value = true
}

const handleSubmitComplete = async () => {
  completeLoading.value = true
  try {
    const res = await request({
      url: `/workflow/order/${currentOrderId.value}/complete`,
      method: 'post',
      data: completeForm
    })
    
    if (res.code === 0) {
      ElMessage.success('工单已完成')
      completeDialogVisible.value = false
      fetchOrderList()
    }
  } catch (e) {
    console.error(e)
  } finally {
    completeLoading.value = false
  }
}

const getOrderTypeLabel = (type) => {
  const found = orderTypes.find(t => t.value === type)
  return found ? found.label : type
}

const getOrderTypeTag = (type) => {
  const tags = {
    'case_assign': 'primary',
    'visit': 'warning',
    'lawsuit': 'danger',
    'reduction': 'success',
    'expense': 'success',
    'special': 'info',
    'other': ''
  }
  return tags[type] || ''
}

const getOrderStatusLabel = (status) => {
  const labels = { 0: '待审批', 1: '待处理', 2: '处理中', 3: '已完成', 4: '已驳回', 5: '已取消' }
  return labels[status] || '未知'
}

const getOrderStatusType = (status) => {
  const types = { 0: 'warning', 1: 'primary', 2: 'info', 3: 'success', 4: 'danger', 5: 'info' }
  return types[status] || 'info'
}

const getPriorityType = (priority) => {
  const types = { 3: 'danger', 2: 'warning', 1: 'info' }
  return types[priority] || 'info'
}

const getPriorityLabel = (priority) => {
  const labels = { 3: '高', 2: '中', 1: '低' }
  return labels[priority] || '低'
}

const checkRouteParams = () => {
  const { action, orderType, caseNo, caseId, customerName, customerPhone, customerAddress, debtAmount } = route.query
  
  if (action === 'create' && orderType) {
    handleAdd()
    orderForm.value.orderType = orderType
    orderForm.value.caseNo = caseNo || ''
    orderForm.value.caseId = caseId || ''
    
    if (orderType === 'visit') {
      orderForm.value.orderTitle = '外访派单申请'
      orderForm.value.visitAddress = customerAddress || ''
      orderForm.value.visitPurpose = `对客户 ${customerName || ''} 进行外访`
    } else if (orderType === 'lawsuit') {
      orderForm.value.orderTitle = '起诉申请'
      orderForm.value.lawsuitReason = `客户 ${customerName || ''} 欠款未还`
      orderForm.value.lawsuitAmount = debtAmount ? parseFloat(debtAmount) : 0
    }
    
    router.replace({ path: '/workflow/order' })
  }
}

onMounted(() => {
  fetchOrderList()
  fetchUserList()
  fetchCollectorList()
  checkRouteParams()
})
</script>

<style scoped>
.work-order-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.order-type-option {
  display: flex;
  flex-direction: column;
}

.type-label {
  font-size: 14px;
}

.type-desc {
  font-size: 12px;
  color: #909399;
}

.flow-section {
  margin-top: 30px;
}

.flow-section h4 {
  margin-bottom: 15px;
  font-size: 14px;
  color: #303133;
}

.flow-item {
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}

.flow-node {
  font-weight: 500;
  margin-bottom: 5px;
}

.flow-handler {
  font-size: 12px;
  color: #606266;
  margin-bottom: 3px;
}

.flow-remark {
  font-size: 12px;
  color: #909399;
}

:deep(.el-divider__text) {
  display: flex;
  align-items: center;
  gap: 5px;
}
</style>
