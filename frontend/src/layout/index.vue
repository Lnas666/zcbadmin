<template>
  <el-container class="layout-container">
    <el-aside :width="isCollapse ? '64px' : '180px'" class="layout-aside">
      <div class="logo">
        <span v-if="!isCollapse">案件管理系统</span>
        <span v-else>CMS</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :unique-opened="true"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
        router>
        <template v-for="menu in menuList" :key="menu.id">
          <template v-if="!menu.children || menu.children.length === 0">
            <el-menu-item :index="menu.path">
              <el-icon><component :is="getIcon(menu.icon)" /></el-icon>
              <span>{{ menu.menuName }}</span>
            </el-menu-item>
          </template>
          <template v-else>
            <el-sub-menu :index="String(menu.id)">
              <template #title>
                <el-icon><component :is="getIcon(menu.icon)" /></el-icon>
                <span>{{ menu.menuName }}</span>
              </template>
              <el-menu-item 
                v-for="child in menu.children" 
                :key="child.id" 
                :index="child.path">
                <el-icon><component :is="getIcon(child.icon)" /></el-icon>
                <span>{{ child.menuName }}</span>
              </el-menu-item>
            </el-sub-menu>
          </template>
        </template>
      </el-menu>
    </el-aside>
    
    <el-container class="layout-content">
      <div class="layout-header">
        <div class="layout-breadcrumb-row">
          <el-icon class="collapse-btn-header" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/" class="layout-breadcrumb">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-for="item in breadcrumbs" :key="item.path">
              {{ item.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
          <div class="header-stats">
            <el-badge :value="messageUnreadCount" :max="99" :hidden="messageUnreadCount === 0" class="notification-badge">
              <el-icon class="notification-icon" @click="handleMessageClick"><Bell /></el-icon>
            </el-badge>
            <el-badge :value="todoCount" :hidden="todoCount === 0" class="todo-badge">
              <el-icon class="notification-icon" @click="handleTodoClick"><Document /></el-icon>
            </el-badge>
            <span class="stat-item">
              <el-icon><UserFilled /></el-icon>
              <span>在线人数: {{ onlineCount }}</span>
            </span>
            <span class="stat-item">
              <el-icon><Document /></el-icon>
              <span>碰案个数: {{ touchCaseCount }}</span>
            </span>
          </div>
          <div class="header-right">
            <span class="header-datetime">{{ currentDateTime }}</span>
            <el-dropdown @command="handleCommand">
              <span class="user-info">
                <el-avatar :size="28" :src="userInfo?.avatar">
                  {{ userInfo?.realName?.charAt(0) || 'U' }}
                </el-avatar>
                <span class="user-name">{{ userInfo?.realName || '用户' }}</span>
                <el-icon><ArrowDown /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="password">修改密码</el-dropdown-item>
                  <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
        <el-divider class="header-divider" />
        <div v-if="tabsStore.tabs.length > 0" class="layout-tabs">
          <div 
            v-for="tab in tabsStore.tabs" 
            :key="tab.path"
            :class="['tab-item', { active: tabsStore.activeTab === tab.path }]"
            @click="handleTabClick(tab)">
            <span class="tab-title">{{ tab.title }}</span>
            <el-icon 
              v-if="tab.closable" 
              class="tab-close" 
              @click.stop="handleTabClose(tab.path)">
              <Close />
            </el-icon>
          </div>
        </div>
      </div>
      
      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <keep-alive>
            <component :is="Component" :key="$route.fullPath" />
          </keep-alive>
        </router-view>
      </el-main>
    </el-container>
    
    <el-dialog v-model="passwordDialogVisible" title="修改密码" width="400px">
      <el-form :model="passwordForm" :rules="passwordRules" ref="passwordFormRef" label-width="80px">
        <el-form-item label="旧密码" prop="oldPassword">
          <el-input v-model="passwordForm.oldPassword" type="password" show-password placeholder="请输入旧密码" />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="passwordForm.newPassword" type="password" show-password placeholder="请输入新密码" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="passwordForm.confirmPassword" type="password" show-password placeholder="请再次输入新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="passwordDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleChangePassword" :loading="passwordLoading">确定</el-button>
      </template>
    </el-dialog>

    <NotificationDrawer 
      v-model="notificationDrawerVisible" 
      v-model:unread-count="messageUnreadCount"
      ref="notificationDrawerRef"
    />
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { 
  HomeFilled, Folder, UserFilled, Upload, Download,
  Phone, Document, ChatDotRound, Money, Files,
  Setting, User, OfficeBuilding, ArrowDown, Fold, Expand,
  DataBoard, Notebook, DataAnalysis, Close, Bell, Location, Stamp, FolderOpened,
  Tickets, DocumentCopy, List, Menu, Grid, Calendar, PieChart, Tools,
  Monitor, Key, UserFilled as UserFilledIcon, Promotion, Finished
} from '@element-plus/icons-vue'
import { useUserStore, useTabsStore, useDictStore } from '@/store'
import request from '@/utils/request'
import log from '@/utils/log'
import NotificationDrawer from '@/components/NotificationDrawer.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const tabsStore = useTabsStore()
const dictStore = useDictStore()

const isCollapse = ref(false)
const menuList = ref([])

const iconMap = {
  'HomeFilled': HomeFilled,
  'Folder': Folder,
  'Phone': Phone,
  'Document': Document,
  'ChatDotRound': ChatDotRound,
  'Money': Money,
  'Location': Location,
  'Upload': Upload,
  'Download': Download,
  'Setting': Setting,
  'OfficeBuilding': OfficeBuilding,
  'Notebook': Notebook,
  'DataBoard': DataBoard,
  'DataAnalysis': DataAnalysis,
  'Stamp': Stamp,
  'FolderOpened': FolderOpened,
  'Tickets': Tickets,
  'DocumentCopy': DocumentCopy,
  'List': List,
  'Menu': Menu,
  'Grid': Grid,
  'Calendar': Calendar,
  'PieChart': PieChart,
  'Tools': Tools,
  'Monitor': Monitor,
  'Key': Key,
  'Promotion': Promotion,
  'Finished': Finished,
  'Files': Files,
  'Bell': Bell
}

const getIcon = (iconName) => {
  if (!iconName) return Menu
  return iconMap[iconName] || Menu
}

const currentDateTime = ref('')
let dateTimeTimer = null
let statsTimer = null
let todoTimer = null

const onlineCount = ref(0)
const touchCaseCount = ref(0)
const todoCount = ref(0)
const messageUnreadCount = ref(0)
const notificationDrawerVisible = ref(false)
const notificationDrawerRef = ref()

const updateDateTime = () => {
  const now = new Date()
  const weekDays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const weekDay = weekDays[now.getDay()]
  const hours = String(now.getHours()).padStart(2, '0')
  const minutes = String(now.getMinutes()).padStart(2, '0')
  currentDateTime.value = `${year}-${month}-${day} ${weekDay} ${hours}:${minutes}`
}

const fetchStats = async () => {
  const token = localStorage.getItem('case_token')
  if (!token) return
  try {
    const res = await request({ url: '/auth/stats', method: 'get' })
    if (res.code === 0) {
      onlineCount.value = res.data.onlineCount
      touchCaseCount.value = res.data.touchCaseCount
    }
  } catch (e) {
    log.error('获取统计数据失败', e)
  }
}

const fetchTodoCount = async () => {
  const token = localStorage.getItem('case_token')
  if (!token) return
  try {
    const res = await request({ url: '/workflow/todo/count', method: 'get' })
    if (res.code === 0) {
      todoCount.value = res.data.total
    }
  } catch (e) {
    log.error('获取待办数量失败', e)
  }
}

const handleNotificationClick = () => {
  router.push('/workflow/todo')
}

const handleMessageClick = () => {
  notificationDrawerVisible.value = true
}

const handleTodoClick = () => {
  router.push('/workflow/todo')
}

const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/case/detail')) {
    const from = route.query.from
    if (from === 'my-case') {
      return '/collection/my-case'
    }
    return '/case'
  }
  return path
})

const userInfo = computed(() => userStore.userInfo)

const menuMap = {
  '/dashboard': { title: '工作台', parent: null },
  '/case': { title: '案件管理', parent: null },
  '/collection/my-case': { title: '我的案件', parent: '催收管理' },
  '/collection/follow': { title: '跟进管理', parent: '催收管理' },
  '/collection/visit': { title: '外访管理', parent: '催收管理' },
  '/collection/import': { title: '案件导入', parent: '催收管理' },
  '/collection/export': { title: '案件导出', parent: '催收管理' },
  '/finance/commission': { title: '提成管理', parent: '催收管理' },
  '/lawsuit/pool': { title: '起诉公海', parent: '诉讼管理' },
  '/lawsuit/case': { title: '诉讼案件', parent: '诉讼管理' },
  '/document/template': { title: '文书模板', parent: '文书管理' },
  '/document/record': { title: '文书记录', parent: '文书管理' },
  '/project': { title: '项目管理', parent: null },
  '/finance/payment': { title: '回款登记', parent: '财务管理' },
  '/finance/repayment': { title: '回款记录', parent: '财务管理' },
  '/finance/report': { title: '财务报表', parent: '财务管理' },
  '/workflow/todo': { title: '我的待办', parent: '工作流' },
  '/workflow/order': { title: '工单管理', parent: '工作流' },
  '/system/org': { title: '组织架构', parent: '人事管理' },
  '/system/dict': { title: '字典管理', parent: '系统管理' },
  '/system/log/operation': { title: '操作日志', parent: '人事管理' },
  '/system/notification': { title: '消息通知', parent: '人事管理' },
  '/hr/roster': { title: '花名册', parent: '人事管理' }
}

const breadcrumbs = computed(() => {
  const path = route.path
  const crumbs = []
  
  if (path.startsWith('/case/detail')) {
    let from = 'case'
    try {
      const navData = sessionStorage.getItem('caseNavList')
      if (navData) {
        const data = JSON.parse(navData)
        if (data.timestamp && Date.now() - data.timestamp < 3600000) {
          from = data.from || 'case'
        }
      }
    } catch (e) {}
    
    if (from === 'my-case') {
      crumbs.push({ path: '', title: '催收管理' })
      crumbs.push({ path: '/collection/my-case', title: '我的案件' })
    } else {
      crumbs.push({ path: '/case', title: '案件管理' })
    }
    crumbs.push({ path: path, title: route.query.name || '案件详情' })
  } else {
    const menuInfo = menuMap[path]
    if (menuInfo) {
      if (menuInfo.parent) {
        crumbs.push({ path: '', title: menuInfo.parent })
      }
      crumbs.push({ path: path, title: menuInfo.title })
    }
  }
  
  return crumbs
})

const handleTabClick = (tab) => {
  tabsStore.setActiveTab(tab.path)
  if (tab.path === '/case/detail' && tab.params?.id) {
    const targetPath = `/case/detail/${tab.params.id}`
    if (route.path !== targetPath) {
      router.push({ path: targetPath, query: tab.query || {} })
    }
  } else if (tab.path !== route.path) {
    router.push({ path: tab.path, query: tab.query || {} })
  }
}

const handleTabClose = (path) => {
  const newPath = tabsStore.removeTab(path)
  if (newPath !== route.path) {
    router.push(newPath)
  }
}

const passwordDialogVisible = ref(false)
const passwordLoading = ref(false)
const passwordFormRef = ref()
const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})
const passwordRules = {
  oldPassword: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度6-20位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { 
      validator: (rule, value, callback) => {
        if (value !== passwordForm.value.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const handleCommand = async (command) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        type: 'warning'
      })
      await userStore.logoutAction()
      router.push('/login')
    } catch (e) {}
  } else if (command === 'password') {
    passwordForm.value = { oldPassword: '', newPassword: '', confirmPassword: '' }
    passwordDialogVisible.value = true
  } else if (command === 'profile') {
    ElMessage.info('个人中心功能开发中')
  }
}

const handleChangePassword = async () => {
  const valid = await passwordFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  passwordLoading.value = true
  try {
    await request({
      url: '/user/change-password',
      method: 'post',
      data: {
        old_password: passwordForm.value.oldPassword,
        new_password: passwordForm.value.newPassword
      }
    })
    ElMessage.success('密码修改成功，请重新登录')
    passwordDialogVisible.value = false
    await userStore.logoutAction()
    router.push('/login')
  } catch (e) {
    log.error('修改密码失败', e)
  } finally {
    passwordLoading.value = false
  }
}

const fetchUserMenus = async () => {
  try {
    const res = await userStore.getUserMenusAction()
    if (res.code === 0 && res.data) {
      menuList.value = res.data
    }
  } catch (e) {
    log.error('获取菜单失败', e)
  }
}

watch(() => route.path, (path) => {
  if (path.startsWith('/case/detail')) {
    const from = route.query.from
    let title = '案件详情'
    if (route.query.name) {
      title = `案件详情 - ${route.query.name}`
    }
    if (from === 'my-case') {
      title = `[我的案件] ${title}`
    }
    tabsStore.addTab({
      path: '/case/detail',
      title: title,
      closable: true,
      query: route.query,
      params: route.params
    })
  }
}, { immediate: true })

onMounted(async () => {
  updateDateTime()
  dateTimeTimer = setInterval(updateDateTime, 60000)
  
  statsTimer = setInterval(fetchStats, 5000)
  todoTimer = setInterval(fetchTodoCount, 10000)
  
  const promises = []
  
  promises.push(fetchStats())
  promises.push(fetchTodoCount())
  
  if (!userStore.userInfo) {
    promises.push(userStore.getUserInfoAction().catch(e => {
      log.error('获取用户信息失败', e)
    }))
  }
  
  promises.push(fetchUserMenus())
  promises.push(dictStore.loadDict())
  
  await Promise.all(promises).catch(e => {
    log.error('初始化数据加载失败', e)
  })
})

onUnmounted(() => {
  if (dateTimeTimer) {
    clearInterval(dateTimeTimer)
    dateTimeTimer = null
  }
  if (statsTimer) {
    clearInterval(statsTimer)
    statsTimer = null
  }
  if (todoTimer) {
    clearInterval(todoTimer)
    todoTimer = null
  }
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.layout-aside {
  background-color: #304156;
  transition: width 0.3s;
  overflow: hidden;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  background-color: #263445;
}

.layout-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.layout-header {
  background: #fff;
  border-bottom: 1px solid #ebeef5;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  padding: 0 20px;
  width: 100%;
}

.layout-breadcrumb-row {
  display: flex;
  align-items: center;
  padding: 12px 0;
  justify-content: space-between;
}

.header-stats {
  display: flex;
  align-items: center;
  gap: 20px;
  margin: 0 20px;
}

.notification-badge {
  cursor: pointer;
}

.notification-icon {
  font-size: 20px;
  color: #606266;
  cursor: pointer;
  transition: color 0.3s;
}

.notification-icon:hover {
  color: #409EFF;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;
  padding: 4px 12px;
  background: #f5f7fa;
  border-radius: 12px;
}

.stat-item :deep(el-icon) {
  font-size: 14px;
  color: #409EFF;
}

.collapse-btn-header {
  font-size: 20px;
  cursor: pointer;
  margin-right: 16px;
  color: #606266;
}

.collapse-btn-header:hover {
  color: #409eff;
}

.layout-breadcrumb {
  flex: 1;
  margin: 0 16px;
}

.header-divider {
  margin: 0;
  border-top: 1px solid #e4e7ed;
}

.layout-tabs {
  display: flex;
  align-items: center;
  padding: 0 0 12px;
  overflow-x: auto;
  margin-left: 44px;
}

.layout-tabs::-webkit-scrollbar {
  height: 4px;
}

.layout-tabs::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 2px;
}

.tab-item {
  display: flex;
  align-items: center;
  padding: 0 10px;
  height: 26px;
  margin-right: 4px;
  background: #f4f4f5;
  border-radius: 3px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
  font-size: 12px;
}

.tab-item:hover {
  background: #e9e9eb;
}

.tab-item.active {
  background: #409eff;
  color: #fff;
}

.tab-close {
  margin-left: 6px;
  font-size: 12px;
  border-radius: 50%;
}

.tab-close:hover {
  background: rgba(0, 0, 0, 0.1);
}

.tab-item.active .tab-close:hover {
  background: rgba(255, 255, 255, 0.3);
}

.header-right {
  display: flex;
  align-items: center;
}

.header-datetime {
  font-size: 13px;
  color: #606266;
  margin-right: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.user-name {
  margin: 0 6px;
  font-size: 13px;
}

.layout-main {
  background: #f0f2f5;
  padding: 20px;
  min-height: calc(100vh - 60px);
  overflow-y: auto;
}

:deep(.el-menu) {
  border-right: none;
}
</style>
