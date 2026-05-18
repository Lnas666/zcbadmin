<template>
  <div class="org-management">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>组织管理</span>
        </div>
      </template>
      
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="员工管理" name="user">
          <div class="tab-header">
            <el-form :inline="true" :model="userQueryParams" class="search-form">
              <el-form-item label="姓名/工号/账号">
                <el-input v-model="userQueryParams.keyword" placeholder="请输入" clearable style="width: 180px" />
              </el-form-item>
              <el-form-item label="部门">
                <el-tree-select
                  v-model="userQueryParams.deptId"
                  :data="deptTreeData"
                  :props="{ label: 'deptName', value: 'id' }"
                  placeholder="请选择"
                  clearable
                  check-strictly />
              </el-form-item>
              <el-form-item label="在职状态">
                <el-select v-model="userQueryParams.workStatus" placeholder="请选择" clearable>
                  <el-option label="在职" :value="1" />
                  <el-option label="试用期" :value="2" />
                  <el-option label="实习" :value="3" />
                  <el-option label="离职" :value="4" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="handleUserSearch">搜索</el-button>
                <el-button @click="handleUserReset">重置</el-button>
                <el-button type="primary" @click="handleAddUser">
                  <el-icon><Plus /></el-icon>
                  新增员工
                </el-button>
              </el-form-item>
            </el-form>
          </div>
          
          <el-table :data="userList" v-loading="userLoading" border stripe>
            <el-table-column prop="userCode" label="工号" width="120" />
            <el-table-column prop="userName" label="登录账号" width="120" />
            <el-table-column prop="realName" label="姓名" width="100" />
            <el-table-column prop="deptName" label="部门" width="120" />
            <el-table-column prop="phone" label="手机号" width="130" />
            <el-table-column prop="entryDate" label="入职日期" width="120" />
            <el-table-column prop="workStatus" label="在职状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getWorkStatusType(row.workStatus)">
                  {{ getWorkStatusText(row.workStatus) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="账号状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'danger'">
                  {{ row.status === 1 ? '正常' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="250" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="handleEditUser(row)">编辑</el-button>
                <el-button type="info" link @click="handleViewProjects(row)">项目</el-button>
                <el-button type="warning" link @click="handleResetPwd(row)">重置密码</el-button>
                <el-button type="danger" link @click="handleDeleteUser(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <el-pagination
            v-model:current-page="userQueryParams.page"
            v-model:page-size="userQueryParams.perPage"
            :total="userTotal"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleUserSearch"
            @current-change="handleUserSearch" />
        </el-tab-pane>
        
        <el-tab-pane label="部门管理" name="dept">
          <div class="tab-header">
            <el-button type="primary" @click="handleAddDept">
              <el-icon><Plus /></el-icon>
              新增部门
            </el-button>
          </div>
          
          <el-table
            :data="deptList"
            v-loading="deptLoading"
            row-key="id"
            border
            :tree-props="{ children: 'children' }"
            default-expand-all>
            <el-table-column prop="deptName" label="部门名称" min-width="200" />
            <el-table-column prop="deptCode" label="部门编码" width="150" />
            <el-table-column prop="leaderName" label="负责人" width="120" />
            <el-table-column prop="phone" label="联系电话" width="150" />
            <el-table-column prop="sort" label="排序" width="80" align="center" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'danger'">
                  {{ row.status === 1 ? '正常' : '停用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="createdAt" label="创建时间" width="180" />
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="handleEditDept(row)">编辑</el-button>
                <el-button type="primary" link @click="handleAddChildDept(row)">新增</el-button>
                <el-button type="danger" link @click="handleDeleteDept(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
    
    <el-dialog v-model="userDialogVisible" :title="userDialogTitle" width="650px">
      <el-form ref="userFormRef" :model="userForm" :rules="userRules" label-width="100px">
        <el-row>
          <el-col :span="12">
            <el-form-item label="工号" prop="userCode">
              <el-input v-model="userForm.userCode" placeholder="留空自动生成" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="姓名" prop="realName">
              <el-input v-model="userForm.realName" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="登录账号" prop="userName">
              <el-input v-model="userForm.userName" placeholder="留空则使用手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="登录密码" prop="password">
              <el-input 
                v-model="userForm.password" 
                type="password" 
                show-password
                :placeholder="userForm.id ? '留空保持原密码' : '留空默认123456'" 
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="userForm.phone" placeholder="请输入手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="部门" prop="deptId">
              <el-tree-select
                v-model="userForm.deptId"
                :data="deptTreeData"
                :props="{ label: 'deptName', value: 'id' }"
                placeholder="请选择部门"
                check-strictly />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="在职状态" prop="workStatus">
              <el-select v-model="userForm.workStatus" placeholder="请选择" style="width: 100%">
                <el-option label="在职" :value="1" />
                <el-option label="试用期" :value="2" />
                <el-option label="实习" :value="3" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="入职日期" prop="entryDate">
              <el-date-picker
                v-model="userForm.entryDate"
                type="date"
                placeholder="请选择"
                value-format="YYYY-MM-DD"
                style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="账号状态" prop="status">
              <el-radio-group v-model="userForm.status">
                <el-radio :value="1">正常</el-radio>
                <el-radio :value="0">禁用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="userForm.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="userDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitUser">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="deptDialogVisible" :title="deptDialogTitle" width="500px">
      <el-form ref="deptFormRef" :model="deptForm" :rules="deptRules" label-width="100px">
        <el-form-item label="上级部门">
          <el-tree-select
            v-model="deptForm.parentId"
            :data="deptTreeSelectData"
            :props="{ label: 'deptName', value: 'id' }"
            placeholder="请选择上级部门"
            check-strictly
            clearable />
        </el-form-item>
        <el-form-item label="部门名称" prop="deptName">
          <el-input v-model="deptForm.deptName" placeholder="请输入部门名称" />
        </el-form-item>
        <el-form-item label="负责人">
          <el-select v-model="deptForm.leaderId" placeholder="请选择负责人" filterable clearable style="width: 100%">
            <el-option v-for="u in userListForSelect" :key="u.id" :label="u.realName" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="deptForm.phone" placeholder="请输入联系电话" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="deptForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="显示排序" prop="sort">
          <el-input-number v-model="deptForm.sort" :min="0" :max="999" />
        </el-form-item>
        <el-form-item label="部门状态">
          <el-radio-group v-model="deptForm.status">
            <el-radio :value="1">正常</el-radio>
            <el-radio :value="0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deptDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitDept">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="projectDialogVisible" :title="projectDialogTitle" width="700px">
      <el-tabs v-model="projectActiveTab">
        <el-tab-pane label="负责的项目" name="manager">
          <el-table :data="managerProjects" border stripe size="small" v-loading="projectLoading">
            <el-table-column prop="projectName" label="项目名称" min-width="150" />
            <el-table-column prop="totalCases" label="案件数" width="80" align="center" />
            <el-table-column label="状态" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="row.projectStatus === 1 ? 'success' : 'info'" size="small">
                  {{ row.projectStatus === 1 ? '进行中' : '已结束' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="startDate" label="开始日期" width="100" />
            <el-table-column prop="endDate" label="结束日期" width="100" />
          </el-table>
          <el-empty v-if="!projectLoading && managerProjects.length === 0" description="暂无负责的项目" />
        </el-tab-pane>
        <el-tab-pane label="参与的项目" name="member">
          <el-table :data="memberProjects" border stripe size="small" v-loading="projectLoading">
            <el-table-column prop="projectName" label="项目名称" min-width="150" />
            <el-table-column prop="totalCases" label="案件数" width="80" align="center" />
            <el-table-column label="状态" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="row.projectStatus === 1 ? 'success' : 'info'" size="small">
                  {{ row.projectStatus === 1 ? '进行中' : '已结束' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="startDate" label="开始日期" width="100" />
            <el-table-column prop="endDate" label="结束日期" width="100" />
          </el-table>
          <el-empty v-if="!projectLoading && memberProjects.length === 0" description="暂无参与的项目" />
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUserList, createUser, updateUser, deleteUser, resetPassword } from '@/api/user'
import { getDeptTree, createDept, updateDept, deleteDept } from '@/api/dept'
import request from '@/utils/request'

const activeTab = ref('user')

const userLoading = ref(false)
const userList = ref([])
const userTotal = ref(0)
const deptTreeData = ref([])
const userDialogVisible = ref(false)
const userDialogTitle = ref('新增员工')
const userFormRef = ref()

const userQueryParams = reactive({
  page: 1,
  perPage: 20,
  keyword: '',
  deptId: null,
  workStatus: null
})

const userForm = reactive({
  id: null,
  userCode: '',
  userName: '',
  password: '',
  realName: '',
  phone: '',
  deptId: null,
  entryDate: '',
  workStatus: 2,
  email: '',
  status: 1
})

const userRules = {
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式错误', trigger: 'blur' }
  ],
  deptId: [{ required: true, message: '请选择部门', trigger: 'change' }]
}

const getWorkStatusText = (status) => {
  const map = { 1: '在职', 2: '试用期', 3: '实习', 4: '离职' }
  return map[status] || '未知'
}

const getWorkStatusType = (status) => {
  const map = { 1: 'success', 2: 'warning', 3: 'info', 4: 'danger' }
  return map[status] || 'info'
}

const deptLoading = ref(false)
const deptList = ref([])
const deptDialogVisible = ref(false)
const deptDialogTitle = ref('新增部门')
const deptFormRef = ref()
const userListForSelect = ref([])

const deptForm = reactive({
  id: null,
  parentId: null,
  deptName: '',
  leaderId: null,
  phone: '',
  email: '',
  sort: 0,
  status: 1
})

const deptRules = {
  deptName: [{ required: true, message: '请输入部门名称', trigger: 'blur' }]
}

const deptTreeSelectData = computed(() => {
  return [{ id: 0, deptName: '顶级部门', children: deptTreeData.value }]
})

const fetchDeptTree = async () => {
  try {
    const res = await getDeptTree()
    if (res.code === 0) {
      deptTreeData.value = res.data || []
      deptList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const fetchUserList = async () => {
  userLoading.value = true
  try {
    const res = await getUserList(userQueryParams)
    if (res.code === 0) {
      userList.value = res.data.items
      userTotal.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    userLoading.value = false
  }
}

const fetchAllUsers = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { perPage: 1000, status: 1 } })
    if (res.code === 0) {
      userListForSelect.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const handleTabChange = (tab) => {
  if (tab === 'dept') {
    fetchDeptTree()
    fetchAllUsers()
  }
}

const handleUserSearch = () => {
  userQueryParams.page = 1
  fetchUserList()
}

const handleUserReset = () => {
  userQueryParams.keyword = ''
  userQueryParams.deptId = null
  userQueryParams.workStatus = null
  handleUserSearch()
}

const handleAddUser = () => {
  userDialogTitle.value = '新增员工'
  Object.assign(userForm, {
    id: null,
    userCode: '',
    userName: '',
    password: '',
    realName: '',
    phone: '',
    deptId: null,
    entryDate: '',
    workStatus: 2,
    email: '',
    status: 1
  })
  userDialogVisible.value = true
}

const handleEditUser = (row) => {
  userDialogTitle.value = '编辑员工'
  Object.assign(userForm, {
    id: row.id,
    userCode: row.userCode || '',
    userName: row.userName || '',
    password: '',
    realName: row.realName,
    phone: row.phone,
    deptId: row.deptId,
    entryDate: row.entryDate,
    workStatus: row.workStatus,
    email: row.email || '',
    status: row.status
  })
  userDialogVisible.value = true
}

const handleSubmitUser = async () => {
  const valid = await userFormRef.value.validate()
  if (!valid) return
  
  const submitData = {
    user_code: userForm.userCode,
    user_name: userForm.userName,
    password: userForm.password,
    real_name: userForm.realName,
    phone: userForm.phone,
    dept_id: userForm.deptId,
    entry_date: userForm.entryDate || null,
    work_status: userForm.workStatus,
    email: userForm.email,
    status: userForm.status
  }
  
  if (!submitData.user_code) delete submitData.user_code
  if (!submitData.user_name) delete submitData.user_name
  if (!submitData.password) delete submitData.password
  
  try {
    if (userForm.id) {
      await updateUser({ id: userForm.id, ...submitData })
      ElMessage.success('更新成功')
    } else {
      await createUser(submitData)
      ElMessage.success('新增成功')
    }
    userDialogVisible.value = false
    fetchUserList()
  } catch (e) {
    console.error(e)
  }
}

const handleDeleteUser = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该员工吗？', '提示', { type: 'warning' })
    await deleteUser(row.id)
    ElMessage.success('删除成功')
    fetchUserList()
  } catch (e) {
    console.error(e)
  }
}

const handleResetPwd = async (row) => {
  try {
    await ElMessageBox.confirm('确定要重置该员工的密码吗？', '提示', { type: 'warning' })
    const res = await resetPassword(row.id)
    if (res.code === 0) {
      ElMessage.success(`密码已重置为：${res.data.newPassword}`)
    }
  } catch (e) {
    console.error(e)
  }
}

const handleAddDept = () => {
  deptDialogTitle.value = '新增部门'
  Object.assign(deptForm, {
    id: null,
    parentId: null,
    deptName: '',
    leaderId: null,
    phone: '',
    email: '',
    sort: 0,
    status: 1
  })
  deptDialogVisible.value = true
}

const handleAddChildDept = (row) => {
  deptDialogTitle.value = '新增部门'
  Object.assign(deptForm, {
    id: null,
    parentId: row.id,
    deptName: '',
    leaderId: null,
    phone: '',
    email: '',
    sort: 0,
    status: 1
  })
  deptDialogVisible.value = true
}

const handleEditDept = (row) => {
  deptDialogTitle.value = '编辑部门'
  Object.assign(deptForm, {
    id: row.id,
    parentId: row.parentId,
    deptName: row.deptName,
    leaderId: row.leaderId,
    phone: row.phone,
    email: row.email,
    sort: row.sort,
    status: row.status
  })
  deptDialogVisible.value = true
}

const handleSubmitDept = async () => {
  const valid = await deptFormRef.value.validate()
  if (!valid) return
  
  const submitData = {
    parent_id: deptForm.parentId,
    dept_name: deptForm.deptName,
    leader_id: deptForm.leaderId,
    phone: deptForm.phone,
    email: deptForm.email,
    sort: deptForm.sort,
    status: deptForm.status
  }
  
  try {
    if (deptForm.id) {
      await updateDept(deptForm.id, submitData)
      ElMessage.success('更新成功')
    } else {
      await createDept(submitData)
      ElMessage.success('新增成功')
    }
    deptDialogVisible.value = false
    fetchDeptTree()
  } catch (e) {
    console.error(e)
  }
}

const handleDeleteDept = async (row) => {
  if (row.children && row.children.length) {
    ElMessage.warning('存在子部门，不能删除')
    return
  }
  
  try {
    await ElMessageBox.confirm('确定要删除该部门吗？', '提示', { type: 'warning' })
    await deleteDept(row.id)
    ElMessage.success('删除成功')
    fetchDeptTree()
  } catch (e) {
    console.error(e)
  }
}

const projectDialogVisible = ref(false)
const projectDialogTitle = ref('')
const projectActiveTab = ref('manager')
const projectLoading = ref(false)
const managerProjects = ref([])
const memberProjects = ref([])

const handleViewProjects = async (row) => {
  projectDialogTitle.value = `${row.realName} 的项目`
  projectActiveTab.value = 'manager'
  projectLoading.value = true
  projectDialogVisible.value = true
  managerProjects.value = []
  memberProjects.value = []
  
  try {
    const res = await request({ url: `/user/${row.id}/projects`, method: 'get' })
    if (res.code === 0) {
      managerProjects.value = res.data.managerProjects || []
      memberProjects.value = res.data.memberProjects || []
    }
  } catch (e) {
    console.error(e)
  } finally {
    projectLoading.value = false
  }
}

onMounted(() => {
  fetchDeptTree()
  fetchUserList()
})
</script>

<style scoped>
.org-management {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tab-header {
  margin-bottom: 16px;
}

.search-form {
  margin-bottom: 0;
}

.el-pagination {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
