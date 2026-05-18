<template>
  <div class="roster-container">
    <el-card class="search-card">
      <el-form :inline="true" :model="queryParams">
        <el-form-item label="姓名">
          <el-input v-model="queryParams.realName" placeholder="请输入姓名" clearable style="width: 120px" />
        </el-form-item>
        <el-form-item label="工号">
          <el-input v-model="queryParams.employeeNo" placeholder="请输入工号" clearable style="width: 120px" />
        </el-form-item>
        <el-form-item label="部门">
          <el-cascader
            v-model="queryParams.deptId"
            :options="deptTree"
            :props="{ value: 'id', label: 'deptName', children: 'children', checkStrictly: true, emitPath: false }"
            placeholder="请选择部门"
            clearable
            style="width: 180px"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="全部" clearable style="width: 100px">
            <el-option label="在职" :value="1" />
            <el-option label="离职" :value="2" />
            <el-option label="试用" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleQuery">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>员工列表</span>
          <div class="header-actions">
            <el-button type="warning" @click="showContractRemind" v-if="contractRemindCount > 0">
              合同到期提醒 ({{ contractRemindCount }})
            </el-button>
            <el-button type="primary" @click="handleAdd">新增员工</el-button>
            <el-button @click="handleExport">导出</el-button>
          </div>
        </div>
      </template>

      <el-table :data="employeeList" v-loading="loading" border stripe>
        <el-table-column prop="employeeNo" label="工号" width="100" />
        <el-table-column prop="realName" label="姓名" width="100">
          <template #default="{ row }">
            <div class="name-cell">
              <el-avatar :size="28" :src="row.photo">{{ row.realName?.charAt(0) }}</el-avatar>
              <span>{{ row.realName }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="gender" label="性别" width="60">
          <template #default="{ row }">
            {{ row.gender === 1 ? '男' : '女' }}
          </template>
        </el-table-column>
        <el-table-column prop="deptName" label="部门" width="120" show-overflow-tooltip />
        <el-table-column prop="position" label="职位" width="100" />
        <el-table-column prop="roleName" label="角色" width="100" />
        <el-table-column prop="phone" label="手机号" width="120" />
        <el-table-column prop="entryDate" label="入职日期" width="100" />
        <el-table-column prop="contractEndDate" label="合同到期" width="100">
          <template #default="{ row }">
            <span :class="{ 'text-danger': isContractExpiring(row.contractEndDate) }">
              {{ row.contractEndDate }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="warning" link @click="handleRenew(row)" v-if="row.status === 1">续签</el-button>
            <el-button type="danger" link @click="handleLeave(row)" v-if="row.status === 1">离职</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.pageSize"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="loadEmployees"
        @current-change="loadEmployees"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="800px" destroy-on-close>
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="100px">
        <el-tabs v-model="formTab">
          <el-tab-pane label="基本信息" name="basic">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="工号" prop="employeeNo">
                  <el-input v-model="formData.employeeNo" placeholder="请输入工号" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="姓名" prop="realName">
                  <el-input v-model="formData.realName" placeholder="请输入姓名" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="性别" prop="gender">
                  <el-radio-group v-model="formData.gender">
                    <el-radio :label="1">男</el-radio>
                    <el-radio :label="2">女</el-radio>
                  </el-radio-group>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="出生日期" prop="birthDate">
                  <el-date-picker v-model="formData.birthDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="身份证号" prop="idCard">
                  <el-input v-model="formData.idCard" placeholder="请输入身份证号" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="手机号" prop="phone">
                  <el-input v-model="formData.phone" placeholder="请输入手机号" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="邮箱" prop="email">
                  <el-input v-model="formData.email" placeholder="请输入邮箱" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="学历" prop="education">
                  <el-select v-model="formData.education" placeholder="请选择" style="width: 100%">
                    <el-option label="高中" value="高中" />
                    <el-option label="大专" value="大专" />
                    <el-option label="本科" value="本科" />
                    <el-option label="硕士" value="硕士" />
                    <el-option label="博士" value="博士" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="毕业院校" prop="school">
                  <el-input v-model="formData.school" placeholder="请输入毕业院校" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="专业" prop="major">
                  <el-input v-model="formData.major" placeholder="请输入专业" />
                </el-form-item>
              </el-col>
              <el-col :span="24">
                <el-form-item label="家庭住址" prop="address">
                  <el-input v-model="formData.address" placeholder="请输入家庭住址" />
                </el-form-item>
              </el-col>
            </el-row>
          </el-tab-pane>

          <el-tab-pane label="工作信息" name="work">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="部门" prop="deptId">
                  <el-cascader
                    v-model="formData.deptId"
                    :options="deptTree"
                    :props="{ value: 'id', label: 'deptName', children: 'children', checkStrictly: true, emitPath: false }"
                    placeholder="请选择部门"
                    style="width: 100%"
                    @change="handleDeptChange"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="职位" prop="position">
                  <el-input v-model="formData.position" placeholder="请输入职位" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="角色" prop="roleId">
                  <el-select v-model="formData.roleId" placeholder="请选择角色" style="width: 100%" @change="handleRoleChange">
                    <el-option v-for="item in roleList" :key="item.id" :label="item.roleName" :value="item.id" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="入职日期" prop="entryDate">
                  <el-date-picker v-model="formData.entryDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="员工状态" prop="status">
                  <el-select v-model="formData.status" placeholder="请选择" style="width: 100%">
                    <el-option label="在职" :value="1" />
                    <el-option label="离职" :value="2" />
                    <el-option label="试用" :value="3" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="试用期结束">
                  <el-date-picker v-model="formData.probationEndDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
                </el-form-item>
              </el-col>
            </el-row>
          </el-tab-pane>

          <el-tab-pane label="合同信息" name="contract">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="合同类型" prop="contractType">
                  <el-radio-group v-model="formData.contractType">
                    <el-radio :label="1">固定期限</el-radio>
                    <el-radio :label="2">无固定期限</el-radio>
                  </el-radio-group>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="签订次数" prop="contractCount">
                  <el-input-number v-model="formData.contractCount" :min="1" :max="10" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="合同开始" prop="contractStartDate">
                  <el-date-picker v-model="formData.contractStartDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="合同结束" prop="contractEndDate">
                  <el-date-picker v-model="formData.contractEndDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
                </el-form-item>
              </el-col>
            </el-row>
          </el-tab-pane>

          <el-tab-pane label="其他信息" name="other">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="紧急联系人" prop="emergencyContact">
                  <el-input v-model="formData.emergencyContact" placeholder="请输入紧急联系人" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="紧急联系电话" prop="emergencyPhone">
                  <el-input v-model="formData.emergencyPhone" placeholder="请输入紧急联系电话" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="开户银行" prop="bankName">
                  <el-input v-model="formData.bankName" placeholder="请输入开户银行" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="银行账号" prop="bankAccount">
                  <el-input v-model="formData.bankAccount" placeholder="请输入银行账号" />
                </el-form-item>
              </el-col>
              <el-col :span="24">
                <el-form-item label="备注" prop="remark">
                  <el-input v-model="formData.remark" type="textarea" :rows="3" placeholder="请输入备注" />
                </el-form-item>
              </el-col>
            </el-row>
          </el-tab-pane>
        </el-tabs>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" title="员工详情" width="800px">
      <el-descriptions :column="2" border v-if="currentEmployee">
        <el-descriptions-item label="工号">{{ currentEmployee.employeeNo }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentEmployee.realName }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ currentEmployee.gender === 1 ? '男' : '女' }}</el-descriptions-item>
        <el-descriptions-item label="出生日期">{{ currentEmployee.birthDate }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentEmployee.idCard }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ currentEmployee.phone }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ currentEmployee.email }}</el-descriptions-item>
        <el-descriptions-item label="学历">{{ currentEmployee.education }}</el-descriptions-item>
        <el-descriptions-item label="部门">{{ currentEmployee.deptName }}</el-descriptions-item>
        <el-descriptions-item label="职位">{{ currentEmployee.position }}</el-descriptions-item>
        <el-descriptions-item label="角色">{{ currentEmployee.roleName }}</el-descriptions-item>
        <el-descriptions-item label="入职日期">{{ currentEmployee.entryDate }}</el-descriptions-item>
        <el-descriptions-item label="合同开始">{{ currentEmployee.contractStartDate }}</el-descriptions-item>
        <el-descriptions-item label="合同结束">
          <span :class="{ 'text-danger': isContractExpiring(currentEmployee.contractEndDate) }">
            {{ currentEmployee.contractEndDate }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentEmployee.status)">{{ getStatusText(currentEmployee.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="紧急联系人">{{ currentEmployee.emergencyContact }}</el-descriptions-item>
        <el-descriptions-item label="紧急联系电话">{{ currentEmployee.emergencyPhone }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <el-dialog v-model="renewVisible" title="合同续签" width="500px">
      <el-form :model="renewForm" :rules="renewRules" ref="renewFormRef" label-width="100px">
        <el-form-item label="当前结束日期">
          <el-input :value="renewForm.currentEndDate" disabled />
        </el-form-item>
        <el-form-item label="新结束日期" prop="newEndDate">
          <el-date-picker v-model="renewForm.newEndDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="renewVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRenewSubmit" :loading="renewLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="leaveVisible" title="办理离职" width="500px">
      <el-form :model="leaveForm" :rules="leaveRules" ref="leaveFormRef" label-width="100px">
        <el-form-item label="离职日期" prop="leaveDate">
          <el-date-picker v-model="leaveForm.leaveDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="离职原因" prop="leaveReason">
          <el-input v-model="leaveForm.leaveReason" type="textarea" :rows="3" placeholder="请输入离职原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="leaveVisible = false">取消</el-button>
        <el-button type="primary" @click="handleLeaveSubmit" :loading="leaveLoading">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="remindVisible" title="合同到期提醒" width="800px">
      <el-table :data="remindList" v-loading="remindLoading" border>
        <el-table-column prop="employeeNo" label="工号" width="100" />
        <el-table-column prop="realName" label="姓名" width="100" />
        <el-table-column prop="deptName" label="部门" width="120" />
        <el-table-column prop="contractEndDate" label="合同到期" width="100">
          <template #default="{ row }">
            <span class="text-danger">{{ row.contractEndDate }}</span>
          </template>
        </el-table-column>
        <el-table-column label="剩余天数" width="100">
          <template #default="{ row }">
            <el-tag type="danger">{{ getRemainDays(row.contractEndDate) }}天</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleQuickRenew(row)">续签</el-button>
            <el-button type="info" link @click="handleIgnoreRemind(row)">忽略</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import log from '@/utils/log'

const loading = ref(false)
const employeeList = ref([])
const total = ref(0)
const contractRemindCount = ref(0)

const queryParams = reactive({
  page: 1,
  pageSize: 20,
  realName: '',
  employeeNo: '',
  deptId: null,
  status: null
})

const deptTree = ref([])
const roleList = ref([])

const dialogVisible = ref(false)
const dialogTitle = ref('')
const formTab = ref('basic')
const formRef = ref()
const submitLoading = ref(false)
const isEdit = ref(false)

const formData = reactive({
  id: null,
  employeeNo: '',
  realName: '',
  gender: 1,
  birthDate: '',
  idCard: '',
  phone: '',
  email: '',
  deptId: null,
  deptName: '',
  position: '',
  roleId: null,
  roleName: '',
  entryDate: '',
  probationEndDate: '',
  contractType: 1,
  contractCount: 1,
  contractStartDate: '',
  contractEndDate: '',
  status: 1,
  education: '',
  school: '',
  major: '',
  address: '',
  emergencyContact: '',
  emergencyPhone: '',
  bankName: '',
  bankAccount: '',
  remark: ''
})

const formRules = {
  employeeNo: [{ required: true, message: '请输入工号', trigger: 'blur' }],
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  deptId: [{ required: true, message: '请选择部门', trigger: 'change' }],
  entryDate: [{ required: true, message: '请选择入职日期', trigger: 'change' }]
}

const detailVisible = ref(false)
const currentEmployee = ref(null)

const renewVisible = ref(false)
const renewFormRef = ref()
const renewLoading = ref(false)
const renewForm = reactive({
  employeeId: null,
  currentEndDate: '',
  newEndDate: ''
})
const renewRules = {
  newEndDate: [{ required: true, message: '请选择新结束日期', trigger: 'change' }]
}

const leaveVisible = ref(false)
const leaveFormRef = ref()
const leaveLoading = ref(false)
const leaveForm = reactive({
  employeeId: null,
  leaveDate: '',
  leaveReason: ''
})
const leaveRules = {
  leaveDate: [{ required: true, message: '请选择离职日期', trigger: 'change' }],
  leaveReason: [{ required: true, message: '请输入离职原因', trigger: 'blur' }]
}

const remindVisible = ref(false)
const remindList = ref([])
const remindLoading = ref(false)

const loadDeptTree = async () => {
  try {
    const res = await request({ url: '/system/dept/tree', method: 'get' })
    deptTree.value = res.data || []
  } catch (e) {
    log.error('加载部门树失败', e)
  }
}

const loadRoleList = async () => {
  try {
    const res = await request({ url: '/system/role/list', method: 'get' })
    roleList.value = res.data || []
  } catch (e) {
    log.error('加载角色列表失败', e)
  }
}

const loadEmployees = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/hr/employee/list',
      method: 'get',
      params: queryParams
    })
    employeeList.value = res.data.list || []
    total.value = res.data.total || 0
    contractRemindCount.value = res.data.remindCount || 0
  } catch (e) {
    ElMessage.error(e.message || '加载失败')
  } finally {
    loading.value = false
  }
}

const handleQuery = () => {
  queryParams.page = 1
  loadEmployees()
}

const handleReset = () => {
  queryParams.realName = ''
  queryParams.employeeNo = ''
  queryParams.deptId = null
  queryParams.status = null
  queryParams.page = 1
  loadEmployees()
}

const resetForm = () => {
  Object.assign(formData, {
    id: null,
    employeeNo: '',
    realName: '',
    gender: 1,
    birthDate: '',
    idCard: '',
    phone: '',
    email: '',
    deptId: null,
    deptName: '',
    position: '',
    roleId: null,
    roleName: '',
    entryDate: '',
    probationEndDate: '',
    contractType: 1,
    contractCount: 1,
    contractStartDate: '',
    contractEndDate: '',
    status: 1,
    education: '',
    school: '',
    major: '',
    address: '',
    emergencyContact: '',
    emergencyPhone: '',
    bankName: '',
    bankAccount: '',
    remark: ''
  })
  formTab.value = 'basic'
}

const handleAdd = () => {
  resetForm()
  isEdit.value = false
  dialogTitle.value = '新增员工'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  resetForm()
  isEdit.value = true
  dialogTitle.value = '编辑员工'
  Object.keys(formData).forEach(key => {
    if (row[key] !== undefined) {
      formData[key] = row[key]
    }
  })
  dialogVisible.value = true
}

const handleView = (row) => {
  currentEmployee.value = row
  detailVisible.value = true
}

const handleDeptChange = (val) => {
  const findDept = (tree, id) => {
    for (const node of tree) {
      if (node.id === id) return node
      if (node.children) {
        const found = findDept(node.children, id)
        if (found) return found
      }
    }
    return null
  }
  const dept = findDept(deptTree.value, val)
  formData.deptName = dept?.deptName || ''
}

const handleRoleChange = (val) => {
  const role = roleList.value.find(r => r.id === val)
  formData.roleName = role?.roleName || ''
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    submitLoading.value = true
    const url = isEdit.value ? '/hr/employee/update' : '/hr/employee/add'
    await request({
      url,
      method: 'post',
      data: formData
    })
    ElMessage.success(isEdit.value ? '修改成功' : '新增成功')
    dialogVisible.value = false
    loadEmployees()
  } catch (e) {
    if (e !== false) {
      ElMessage.error(e.message || '操作失败')
    }
  } finally {
    submitLoading.value = false
  }
}

const handleRenew = (row) => {
  renewForm.employeeId = row.id
  renewForm.currentEndDate = row.contractEndDate
  renewForm.newEndDate = ''
  renewVisible.value = true
}

const handleRenewSubmit = async () => {
  try {
    await renewFormRef.value.validate()
    renewLoading.value = true
    await request({
      url: '/hr/employee/renew',
      method: 'post',
      data: renewForm
    })
    ElMessage.success('续签成功')
    renewVisible.value = false
    loadEmployees()
  } catch (e) {
    if (e !== false) {
      ElMessage.error(e.message || '操作失败')
    }
  } finally {
    renewLoading.value = false
  }
}

const handleLeave = (row) => {
  leaveForm.employeeId = row.id
  leaveForm.leaveDate = ''
  leaveForm.leaveReason = ''
  leaveVisible.value = true
}

const handleLeaveSubmit = async () => {
  try {
    await leaveFormRef.value.validate()
    leaveLoading.value = true
    await request({
      url: '/hr/employee/leave',
      method: 'post',
      data: leaveForm
    })
    ElMessage.success('离职办理成功')
    leaveVisible.value = false
    loadEmployees()
  } catch (e) {
    if (e !== false) {
      ElMessage.error(e.message || '操作失败')
    }
  } finally {
    leaveLoading.value = false
  }
}

const handleExport = async () => {
  try {
    const res = await request({
      url: '/hr/employee/export',
      method: 'get',
      params: queryParams,
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', '员工花名册.xlsx')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

const showContractRemind = async () => {
  remindVisible.value = true
  remindLoading.value = true
  try {
    const res = await request({ url: '/hr/employee/contract-remind', method: 'get' })
    remindList.value = res.data || []
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    remindLoading.value = false
  }
}

const handleQuickRenew = (row) => {
  remindVisible.value = false
  handleRenew(row)
}

const handleIgnoreRemind = async (row) => {
  try {
    await request({
      url: '/hr/employee/ignore-remind',
      method: 'post',
      data: { employeeId: row.id }
    })
    ElMessage.success('已忽略')
    showContractRemind()
    loadEmployees()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const isContractExpiring = (endDate) => {
  if (!endDate) return false
  const end = new Date(endDate)
  const now = new Date()
  const diff = (end - now) / (1000 * 60 * 60 * 24)
  return diff <= 30 && diff >= 0
}

const getRemainDays = (endDate) => {
  if (!endDate) return 0
  const end = new Date(endDate)
  const now = new Date()
  return Math.ceil((end - now) / (1000 * 60 * 60 * 24))
}

const getStatusType = (status) => {
  const map = { 1: 'success', 2: 'info', 3: 'warning' }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = { 1: '在职', 2: '离职', 3: '试用' }
  return map[status] || '未知'
}

onMounted(() => {
  loadDeptTree()
  loadRoleList()
  loadEmployees()
})
</script>

<style scoped>
.roster-container {
  padding: 20px;
}

.search-card {
  margin-bottom: 20px;
}

.table-card {
  margin-bottom: 20px;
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

.name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.text-danger {
  color: #f56c6c;
}

.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
