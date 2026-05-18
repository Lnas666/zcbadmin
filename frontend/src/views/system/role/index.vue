<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>权限管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增角色
          </el-button>
        </div>
      </template>
      
      <div v-loading="loading" class="role-list">
        <div v-for="group in groupedRoles" :key="group.deptId" class="dept-group">
          <div class="dept-header">
            <el-icon><OfficeBuilding /></el-icon>
            <span>{{ group.deptName }}</span>
            <el-tag size="small" type="info">{{ group.roles.length }}个角色</el-tag>
          </div>
          
          <div class="role-cards">
            <div 
              v-for="role in group.roles" 
              :key="role.id" 
              class="role-card"
              @click="handlePermission(role)">
              <div class="role-icon">
                <el-icon :size="32"><Avatar /></el-icon>
              </div>
              <div class="role-info">
                <div class="role-name">{{ role.roleName }}</div>
                <div class="role-code">{{ role.roleCode }}</div>
              </div>
              <div class="role-status">
                <el-tag :type="role.status === 1 ? 'success' : 'danger'" size="small">
                  {{ role.status === 1 ? '正常' : '停用' }}
                </el-tag>
              </div>
              <div class="role-actions" @click.stop>
                <el-button type="primary" link size="small" @click="handleEdit(role, group.deptId)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDelete(role)" :disabled="role.roleCode === 'admin'">删除</el-button>
              </div>
            </div>
          </div>
        </div>
        
        <el-empty v-if="!groupedRoles.length" description="暂无角色数据" />
      </div>
    </el-card>
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="所属部门" prop="deptId">
          <el-tree-select
            v-model="form.deptId"
            :data="deptTreeData"
            :props="{ label: 'deptName', value: 'id', children: 'children' }"
            placeholder="请选择所属部门"
            check-strictly
            clearable
            style="width: 100%" />
        </el-form-item>
        <el-form-item label="角色名称" prop="roleName">
          <el-input v-model="form.roleName" placeholder="请输入角色名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="权限字符">
          <el-input v-model="form.roleKey" placeholder="留空自动生成" disabled />
          <div class="form-tip">权限字符将根据部门自动生成</div>
        </el-form-item>
        <el-form-item label="角色状态">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">正常</el-radio>
            <el-radio :value="0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" maxlength="200" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="permDialogVisible" title="分配菜单权限" width="600px" destroy-on-close>
      <div class="perm-header">
        <div class="perm-role-info">
          <el-icon class="role-icon"><Avatar /></el-icon>
          <span class="role-name">{{ currentRole.roleName }}</span>
          <el-tag size="small" type="info">{{ currentRole.roleCode }}</el-tag>
        </div>
      </div>
      
      <div class="perm-actions">
        <el-button size="small" @click="handleTreeAction('expand')">展开全部</el-button>
        <el-button size="small" @click="handleTreeAction('collapse')">收起全部</el-button>
        <el-button size="small" @click="handleTreeAction('checkAll')">全选</el-button>
        <el-button size="small" @click="handleTreeAction('uncheckAll')">取消全选</el-button>
      </div>
      
      <el-scrollbar class="perm-tree-scrollbar">
        <el-tree
          ref="menuTreeRef"
          :data="menuTree"
          :props="{ label: 'menuName', children: 'children' }"
          show-checkbox
          node-key="id"
          :default-checked-keys="checkedMenuIds"
          :default-expand-all="false">
          <template #default="{ data }">
            <span class="menu-node">
              <el-icon v-if="!data.children || data.children.length === 0"><Document /></el-icon>
              <span>{{ data.menuName }}</span>
              <el-tag v-if="data.permission" size="small" type="info" effect="plain">{{ data.permission }}</el-tag>
            </span>
          </template>
        </el-tree>
      </el-scrollbar>
      
      <template #footer>
        <el-button @click="permDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPermission" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { OfficeBuilding, Avatar, Plus, Document } from '@element-plus/icons-vue'
import request from '@/utils/request'
import log from '@/utils/log'

const loading = ref(false)
const submitLoading = ref(false)
const groupedRoles = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('新增角色')
const permDialogVisible = ref(false)
const currentRole = ref({})
const menuTree = ref([])
const checkedMenuIds = ref([])
const menuTreeRef = ref()
const formRef = ref()
const deptTreeData = ref([])

const form = reactive({
  id: null,
  deptId: null,
  roleName: '',
  roleKey: '',
  status: 1,
  remark: ''
})

const rules = {
  roleName: [{ required: true, message: '请输入角色名称', trigger: 'blur' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({ url: '/role/group-by-dept', method: 'get' })
    if (res.code === 0) {
      groupedRoles.value = res.data || []
    }
  } catch (e) {
    log.error('获取角色分组失败', e)
  } finally {
    loading.value = false
  }
}

const fetchDeptTree = async () => {
  try {
    const res = await request({ url: '/dept/tree', method: 'get' })
    if (res.code === 0) {
      deptTreeData.value = res.data || []
    }
  } catch (e) {
    log.error('获取部门树失败', e)
  }
}

const fetchMenuTree = async () => {
  try {
    const res = await request({ url: '/menu/tree', method: 'get' })
    if (res.code === 0) {
      menuTree.value = res.data || []
    }
  } catch (e) {}
}

const handleAdd = () => {
  dialogTitle.value = '新增角色'
  Object.assign(form, {
    id: null,
    deptId: null,
    roleName: '',
    roleKey: '',
    status: 1,
    remark: ''
  })
  dialogVisible.value = true
}

const handleEdit = (row, deptId) => {
  dialogTitle.value = '编辑角色'
  Object.assign(form, {
    id: row.id,
    deptId: deptId || null,
    roleName: row.roleName,
    roleKey: row.roleCode,
    status: row.status,
    remark: row.remark
  })
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  submitLoading.value = true
  const submitData = {
    role_name: form.roleName,
    dept_id: form.deptId,
    status: form.status,
    remark: form.remark
  }
  
  try {
    if (form.id) {
      await request({ url: `/role/${form.id}`, method: 'put', data: submitData })
      ElMessage.success('更新成功')
    } else {
      await request({ url: '/role', method: 'post', data: submitData })
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    fetchData()
  } catch (e) {
    log.error('保存角色失败', e)
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该角色吗？', '提示', { type: 'warning' })
    await request({ url: `/role/${row.id}`, method: 'delete' })
    ElMessage.success('删除成功')
    fetchData()
  } catch (e) {
    log.error('删除角色失败', e)
  }
}

const handlePermission = async (role) => {
  currentRole.value = role
  try {
    const res = await request({ url: `/role/${role.id}/menus`, method: 'get' })
    if (res.code === 0) {
      checkedMenuIds.value = res.data || []
    }
  } catch (e) {}
  permDialogVisible.value = true
}

const handleTreeAction = (action) => {
  const tree = menuTreeRef.value
  if (!tree) return
  
  const nodes = tree.store._getAllNodes()
  
  switch (action) {
    case 'expand':
      nodes.forEach(node => node.expand())
      break
    case 'collapse':
      nodes.forEach(node => node.collapse())
      break
    case 'checkAll':
      nodes.forEach(node => {
        if (!node.data.children || node.data.children.length === 0) {
          node.setChecked(true)
        }
      })
      break
    case 'uncheckAll':
      tree.setCheckedKeys([])
      break
  }
}

const submitPermission = async () => {
  submitLoading.value = true
  const menuIds = menuTreeRef.value.getCheckedKeys()
  try {
    await request({
      url: `/role/${currentRole.value.id}/menus`,
      method: 'post',
      data: { menuIds }
    })
    ElMessage.success('分配成功')
    permDialogVisible.value = false
  } catch (e) {
    log.error('分配权限失败', e)
  } finally {
    submitLoading.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchDeptTree()
  fetchMenuTree()
})
</script>

<style scoped>
.page-container { padding: 0; }
.card-header { display: flex; justify-content: space-between; align-items: center; }

.role-list { min-height: 400px; }

.dept-group { margin-bottom: 24px; }
.dept-group:last-child { margin-bottom: 0; }

.dept-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 16px;
  font-weight: 600;
  color: #303133;
}

.dept-header .el-icon { color: #409EFF; }

.role-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }

.role-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.role-card:hover {
  border-color: #67c23a;
  box-shadow: 0 2px 12px rgba(103, 194, 58, 0.2);
}

.role-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #1e3a5f;
  border-radius: 50%;
  color: #fff;
  flex-shrink: 0;
}

.role-info { flex: 1; min-width: 0; }
.role-name { font-size: 15px; font-weight: 600; color: #303133; margin-bottom: 4px; }
.role-code { font-size: 12px; color: #909399; }

.role-status { flex-shrink: 0; }

.role-actions { 
  display: flex; 
  gap: 8px; 
  flex-shrink: 0;
  opacity: 0;
  transition: opacity 0.3s;
}

.role-card:hover .role-actions { opacity: 1; }

.form-tip { font-size: 12px; color: #909399; margin-top: 4px; }

.perm-header { margin-bottom: 16px; }
.perm-role-info { display: flex; align-items: center; gap: 8px; }
.perm-role-info .role-icon { color: #67c23a; font-size: 24px; }
.perm-role-info .role-name { font-size: 16px; font-weight: 600; }

.perm-actions { display: flex; gap: 8px; margin-bottom: 12px; }
.perm-tree-scrollbar { height: 400px; border: 1px solid #e4e7ed; border-radius: 4px; padding: 8px; }
.menu-node { display: flex; align-items: center; gap: 6px; }
</style>
