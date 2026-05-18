<template>
  <div class="user-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>员工管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增员工
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="queryParams" class="search-form">
        <el-form-item label="姓名/工号/账号">
          <el-input v-model="queryParams.keyword" placeholder="请输入" clearable style="width: 180px" />
        </el-form-item>
        <el-form-item label="部门">
          <el-tree-select
            v-model="queryParams.deptId"
            :data="deptTree"
            :props="{ label: 'deptName', value: 'id' }"
            placeholder="请选择"
            clearable
            check-strictly />
        </el-form-item>
        <el-form-item label="在职状态">
          <el-select v-model="queryParams.workStatus" placeholder="请选择" clearable>
            <el-option label="在职" :value="1" />
            <el-option label="试用期" :value="2" />
            <el-option label="实习" :value="3" />
            <el-option label="离职" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="userList" v-loading="loading" border stripe>
        <el-table-column prop="userCode" label="工号" width="120" />
        <el-table-column prop="userName" label="登录账号" width="120" />
        <el-table-column prop="realName" label="姓名" width="100" />
        <el-table-column prop="deptName" label="部门" width="120" />
        <el-table-column prop="postName" label="岗位" width="120" />
        <el-table-column label="角色" width="150">
          <template #default="{ row }">
            <template v-if="row.roles && row.roles.length > 0">
              <el-tag v-for="role in row.roles" :key="role.id" size="small" style="margin-right: 4px;">{{ role.roleName }}</el-tag>
            </template>
            <span v-else style="color: #909399;">-</span>
          </template>
        </el-table-column>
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
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="info" link @click="handleViewProjects(row)">项目</el-button>
            <el-button type="warning" link @click="handleResetPwd(row)">重置密码</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.perPage"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSearch"
        @current-change="handleSearch" />
    </el-card>
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="650px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row>
          <el-col :span="12">
            <el-form-item label="工号" prop="userCode">
              <el-input v-model="form.userCode" placeholder="留空自动生成" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="姓名" prop="realName">
              <el-input v-model="form.realName" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="登录账号" prop="userName">
              <el-input v-model="form.userName" placeholder="留空则使用手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="登录密码" prop="password">
              <el-input 
                v-model="form.password" 
                type="password" 
                show-password
                :placeholder="form.id ? '留空保持原密码' : '留空默认123456'" 
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="form.phone" placeholder="请输入手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="部门" prop="deptId">
              <el-tree-select
                v-model="form.deptId"
                :data="deptTree"
                :props="{ label: 'deptName', value: 'id' }"
                placeholder="请选择部门" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="岗位" prop="postId">
              <el-select v-model="form.postId" placeholder="请选择岗位" style="width: 100%">
                <el-option
                  v-for="post in postList"
                  :key="post.id"
                  :label="post.postName"
                  :value="post.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="入职日期" prop="entryDate">
              <el-date-picker
                v-model="form.entryDate"
                type="date"
                placeholder="请选择"
                value-format="YYYY-MM-DD"
                style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="在职状态" prop="workStatus">
              <el-select v-model="form.workStatus" placeholder="请选择" style="width: 100%">
                <el-option label="在职" :value="1" />
                <el-option label="试用期" :value="2" />
                <el-option label="实习" :value="3" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="账号状态" prop="status">
              <el-radio-group v-model="form.status">
                <el-radio :value="1">正常</el-radio>
                <el-radio :value="0">禁用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="角色">
              <el-select v-model="form.roleIds" multiple placeholder="请选择角色" style="width: 100%">
                <el-option v-for="role in roleList" :key="role.id" :label="role.roleName" :value="role.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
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
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUserList, createUser, updateUser, deleteUser, resetPassword } from '@/api/user'
import { getDeptTree } from '@/api/dept'
import request from '@/utils/request'
import log from '@/utils/log'

const loading = ref(false)
const userList = ref([])
const total = ref(0)
const deptTree = ref([])
const postList = ref([])
const roleList = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增员工')
const formRef = ref()

const queryParams = reactive({
  page: 1,
  perPage: 20,
  keyword: '',
  deptId: null,
  workStatus: null
})

const form = reactive({
  id: null,
  userCode: '',
  userName: '',
  password: '',
  realName: '',
  phone: '',
  deptId: null,
  postId: null,
  roleIds: [],
  entryDate: '',
  workStatus: 2,
  email: '',
  status: 1
})

const rules = {
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式错误', trigger: 'blur' }
  ],
  deptId: [{ required: true, message: '请选择部门', trigger: 'change' }],
  postId: [{ required: true, message: '请选择岗位', trigger: 'change' }]
}

const getWorkStatusText = (status) => {
  const map = { 1: '在职', 2: '试用期', 3: '实习', 4: '离职' }
  return map[status] || '未知'
}

const getWorkStatusType = (status) => {
  const map = { 1: 'success', 2: 'warning', 3: 'info', 4: 'danger' }
  return map[status] || 'info'
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await getUserList(queryParams)
    if (res.code === 0) {
      userList.value = res.data.items
      total.value = res.data.total
    }
  } catch (e) {
    log.error('获取用户列表失败', e)
  } finally {
    loading.value = false
  }
}

const fetchDeptTree = async () => {
  try {
    const res = await getDeptTree()
    if (res.code === 0) {
      deptTree.value = res.data
    }
  } catch (e) {
    log.error('获取部门树失败', e)
  }
}

const fetchPostList = async () => {
  try {
    const res = await request({ url: '/post/list', method: 'get', params: { perPage: 1000, status: 1 } })
    if (res.code === 0) {
      postList.value = res.data.items || []
    }
  } catch (e) {
    log.error('获取岗位列表失败', e)
  }
}

const fetchRoleList = async () => {
  try {
    const res = await request({ url: '/role/list', method: 'get', params: { perPage: 1000 } })
    if (res.code === 0) {
      roleList.value = res.data?.items || []
    }
  } catch (e) {
    log.error('获取角色列表失败', e)
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.keyword = ''
  queryParams.deptId = null
  queryParams.workStatus = null
  handleSearch()
}

const handleAdd = () => {
  dialogTitle.value = '新增员工'
  Object.assign(form, {
    id: null,
    userCode: '',
    userName: '',
    password: '',
    realName: '',
    phone: '',
    deptId: null,
    postId: null,
    roleIds: [],
    entryDate: '',
    workStatus: 2,
    email: '',
    status: 1
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogTitle.value = '编辑员工'
  Object.assign(form, {
    id: row.id,
    userCode: row.userCode || '',
    userName: row.userName || '',
    password: '',
    realName: row.realName,
    phone: row.phone,
    deptId: row.deptId,
    postId: row.postId,
    roleIds: row.roles ? row.roles.map(r => r.id) : [],
    entryDate: row.entryDate,
    workStatus: row.workStatus,
    email: row.email || '',
    status: row.status
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate()
  if (!valid) return
  
  const submitData = {
    user_code: form.userCode,
    user_name: form.userName,
    password: form.password,
    real_name: form.realName,
    phone: form.phone,
    dept_id: form.deptId,
    post_id: form.postId,
    role_ids: form.roleIds,
    entry_date: form.entryDate,
    work_status: form.workStatus,
    email: form.email,
    status: form.status
  }
  
  if (!submitData.user_code) delete submitData.user_code
  if (!submitData.user_name) delete submitData.user_name
  if (!submitData.password) delete submitData.password
  
  try {
    if (form.id) {
      await updateUser({ id: form.id, ...submitData })
      ElMessage.success('更新成功')
    } else {
      await createUser(submitData)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (e) {
    log.error('保存用户失败', e)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该员工吗？', '提示', { type: 'warning' })
    await deleteUser(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (e) {
    log.error('删除用户失败', e)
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
    log.error('重置密码失败', e)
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
    log.error('获取用户项目失败', e)
  } finally {
    projectLoading.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchDeptTree()
  fetchPostList()
  fetchRoleList()
})
</script>

<style scoped>
.user-container {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 16px;
}

.el-pagination {
  margin-top: 16px;
  justify-content: flex-end;
}
</style>
