<template>
  <div class="org-selector">
    <el-input
      v-model="searchKeyword"
      placeholder="搜索部门或人员"
      clearable
      style="margin-bottom: 12px"
    >
      <template #prefix>
        <el-icon><Search /></el-icon>
      </template>
    </el-input>
    
    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane label="按部门" name="dept">
        <el-tree
          ref="treeRef"
          :data="deptTree"
          :props="treeProps"
          :filter-node-method="filterNode"
          :expand-on-click-node="false"
          :highlight-current="!multiple"
          :show-checkbox="multiple"
          :check-strictly="true"
          node-key="id"
          default-expand-all
          @node-click="handleDeptClick"
          @check="handleTreeCheck"
        >
          <template #default="{ node, data }">
            <div class="tree-node">
              <el-icon v-if="data.type === 'dept'"><Folder /></el-icon>
              <el-icon v-else><User /></el-icon>
              <span class="node-label">{{ node.label }}</span>
              <el-tag v-if="data.type === 'user'" size="small" type="info" style="margin-left: 8px">
                {{ data.roleName || '员工' }}
              </el-tag>
            </div>
          </template>
        </el-tree>
      </el-tab-pane>
      
      <el-tab-pane label="按人员" name="user">
        <div class="user-list">
          <div
            v-for="user in filteredUsers"
            :key="user.id"
            :class="['user-item', { selected: isUserSelected(user.id) }]"
            @click="handleUserClick(user)">
            <el-avatar :size="32">{{ user.realName?.charAt(0) || 'U' }}</el-avatar>
            <div class="user-info">
              <span class="user-name">{{ user.realName }}</span>
              <span class="user-dept">{{ user.deptName || '-' }}</span>
            </div>
            <el-tag size="small" type="info">{{ user.roleName || '员工' }}</el-tag>
            <el-icon v-if="isUserSelected(user.id)" class="check-icon"><CircleCheckFilled /></el-icon>
          </div>
          <el-empty v-if="filteredUsers.length === 0" description="暂无数据" :image-size="60" />
        </div>
      </el-tab-pane>
    </el-tabs>
    
    <div v-if="showSelected && (selectedUser || selectedUsers.length > 0)" class="selected-info">
      <el-divider />
      <div class="selected-user" v-if="!multiple && selectedUser">
        <span>已选择：</span>
        <el-tag type="success">
          <el-icon><User /></el-icon>
          {{ selectedUser.realName }} ({{ selectedUser.deptName || '未分配部门' }})
        </el-tag>
      </div>
      <div class="selected-users" v-if="multiple && selectedUsers.length > 0">
        <span>已选择 {{ selectedUsers.length }} 人：</span>
        <div class="selected-tags">
          <el-tag 
            v-for="user in selectedUsers" 
            :key="user.id" 
            type="success"
            closable
            @close="removeSelectedUser(user.id)"
          >
            {{ user.realName }}
          </el-tag>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { Search, Folder, User, CircleCheckFilled } from '@element-plus/icons-vue'
import request from '@/utils/request'
import log from '@/utils/log'

const props = defineProps({
  modelValue: {
    type: [Number, String, Array],
    default: null
  },
  multiple: {
    type: Boolean,
    default: false
  },
  showSelected: {
    type: Boolean,
    default: true
  },
  roleType: {
    type: String,
    default: ''
  },
  includeDept: {
    type: Boolean,
    default: true
  },
  selectedUsers: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:modelValue', 'update:selectedUsers', 'change'])

const searchKeyword = ref('')
const activeTab = ref('dept')
const treeRef = ref()
const deptTree = ref([])
const userList = ref([])
const selectedUserId = ref(props.modelValue)
const selectedUser = ref(null)
const selectedUsers = ref([...(props.selectedUsers || [])])

const treeProps = {
  children: 'children',
  label: 'name'
}

const filteredUsers = computed(() => {
  let users = userList.value
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    users = users.filter(u => 
      u.realName?.toLowerCase().includes(keyword) ||
      u.deptName?.toLowerCase().includes(keyword)
    )
  }
  return users
})

const filterNode = (value, data) => {
  if (!value) return true
  return data.name?.toLowerCase().includes(value.toLowerCase())
}

const isUserSelected = (userId) => {
  if (props.multiple) {
    return selectedUsers.value.some(u => u.id === userId)
  }
  return selectedUserId.value === userId
}

const fetchDeptTree = async () => {
  try {
    const res = await request({ url: '/dept/tree', method: 'get' })
    if (res.code === 0) {
      deptTree.value = res.data || []
    }
  } catch (e) {
    log.error('获取部门树失败', e)
  }
}

const fetchTreeWithUsers = async () => {
  try {
    const userParams = { perPage: 1000, workStatus: 1 }
    if (props.roleType) {
      userParams.roleType = props.roleType
    }
    
    const [deptRes, userRes] = await Promise.all([
      request({ url: '/dept/tree', method: 'get' }),
      request({ url: '/user/list', method: 'get', params: userParams })
    ])
    
    if (deptRes.code === 0 && userRes.code === 0) {
      const depts = deptRes.data || []
      const users = userRes.data.items || []
      userList.value = users
      
      const deptMap = {}
      const buildDeptMap = (items, parentId = null) => {
        items.forEach(item => {
          deptMap[Number(item.id)] = { ...item, children: [], parentId }
          if (item.children?.length) {
            buildDeptMap(item.children, item.id)
          }
        })
      }
      buildDeptMap(depts)
      
      users.forEach(user => {
        const deptId = Number(user.deptId)
        if (deptId && deptMap[deptId]) {
          deptMap[deptId].children.push({
            id: user.id,
            name: user.realName,
            type: 'user',
            deptName: user.deptName,
            roleName: user.roleName,
            deptId: user.deptId
          })
        }
      })
      
      const convertToTree = (items) => {
        return items.map(item => {
          const deptNode = deptMap[Number(item.id)]
          const node = {
            id: item.id,
            name: item.name || item.deptName,
            type: 'dept',
            children: []
          }
          const userChildren = deptNode?.children?.filter(c => c.type === 'user') || []
          const subDeptChildren = item.children?.length ? convertToTree(item.children) : []
          node.children = [...subDeptChildren, ...userChildren]
          return node
        })
      }
      
      deptTree.value = convertToTree(depts)
      
      if (selectedUserId.value) {
        selectedUser.value = users.find(u => u.id === selectedUserId.value)
      }
    }
  } catch (e) {
    log.error('获取组织架构数据失败', e)
  }
}

const toggleUserSelection = (user) => {
  const index = selectedUsers.value.findIndex(u => u.id === user.id)
  if (index > -1) {
    selectedUsers.value.splice(index, 1)
  } else {
    selectedUsers.value.push({
      id: user.id,
      realName: user.realName,
      deptName: user.deptName,
      roleName: user.roleName,
      deptId: user.deptId
    })
  }
  emit('update:selectedUsers', [...selectedUsers.value])
  emit('change', [...selectedUsers.value])
}

const removeSelectedUser = (userId) => {
  selectedUsers.value = selectedUsers.value.filter(u => u.id !== userId)
  emit('update:selectedUsers', [...selectedUsers.value])
  emit('change', [...selectedUsers.value])
}

const handleDeptClick = (data, node) => {
  if (data.type === 'user') {
    if (props.multiple) {
      toggleUserSelection({
        id: data.id,
        realName: data.name,
        deptName: data.deptName,
        roleName: data.roleName
      })
    } else {
      selectedUserId.value = data.id
      selectedUser.value = {
        id: data.id,
        realName: data.name,
        deptName: data.deptName,
        roleName: data.roleName
      }
      emit('update:modelValue', data.id)
      emit('change', selectedUser.value)
    }
  } else if (props.multiple && (data.type === 'dept' || !data.type)) {
    const deptId = Number(data.id)
    const deptUsers = userList.value.filter(u => Number(u.deptId) === deptId)
    deptUsers.forEach(user => {
      if (!selectedUsers.value.some(u => u.id === user.id)) {
        selectedUsers.value.push({
          id: user.id,
          realName: user.realName,
          deptName: user.deptName,
          roleName: user.roleName,
          deptId: user.deptId
        })
      }
    })
    if (deptUsers.length > 0) {
      emit('update:selectedUsers', [...selectedUsers.value])
      emit('change', [...selectedUsers.value])
    }
  }
}

const handleTreeCheck = (data, { checkedNodes }) => {
  if (data.type === 'user') {
    const user = userList.value.find(u => u.id === data.id)
    if (user) {
      const isChecked = checkedNodes.some(n => n.id === data.id)
      if (isChecked) {
        if (!selectedUsers.value.some(u => u.id === user.id)) {
          selectedUsers.value.push({
            id: user.id,
            realName: user.realName,
            deptName: user.deptName,
            roleName: user.roleName,
            deptId: user.deptId
          })
        }
      } else {
        selectedUsers.value = selectedUsers.value.filter(u => u.id !== user.id)
      }
      emit('update:selectedUsers', [...selectedUsers.value])
      emit('change', [...selectedUsers.value])
    }
  }
}

const handleUserClick = (user) => {
  if (props.multiple) {
    toggleUserSelection(user)
  } else {
    selectedUserId.value = user.id
    selectedUser.value = user
    emit('update:modelValue', user.id)
    emit('change', user)
  }
}

watch(searchKeyword, (val) => {
  treeRef.value?.filter(val)
})

watch(() => props.modelValue, (val) => {
  selectedUserId.value = val
  if (val && userList.value.length > 0) {
    selectedUser.value = userList.value.find(u => u.id === val)
  }
})

watch(() => props.selectedUsers, (val) => {
  selectedUsers.value = [...(val || [])]
}, { deep: true })

watch(() => props.roleType, (newVal, oldVal) => {
  if (newVal !== oldVal && oldVal !== undefined) {
    selectedUsers.value = []
    selectedUser.value = null
    selectedUserId.value = null
    emit('update:selectedUsers', [])
    emit('update:modelValue', null)
  }
  if (props.includeDept) {
    fetchTreeWithUsers()
  } else {
    fetchUserList()
  }
}, { immediate: true })

onMounted(() => {
})

defineExpose({
  refresh: () => {
    if (props.includeDept) {
      fetchTreeWithUsers()
    } else {
      fetchUserList()
    }
  }
})
</script>

<style scoped>
.org-selector {
  min-height: 300px;
}

.tree-node {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 100%;
}

.node-label {
  flex: 1;
}

.user-list {
  max-height: 300px;
  overflow-y: auto;
}

.user-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 8px;
  border: 1px solid #ebeef5;
}

.user-item:hover {
  background: #f5f7fa;
}

.user-item.selected {
  background: #ecf5ff;
  border-color: #409eff;
}

.user-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.user-dept {
  font-size: 12px;
  color: #909399;
}

.check-icon {
  color: #67c23a;
  font-size: 18px;
}

.selected-info {
  margin-top: 12px;
}

.selected-user {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.selected-users {
  font-size: 14px;
  color: #606266;
}

.selected-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}
</style>
