<template>
  <div class="notification-drawer-container">
    <el-drawer
      v-model="visible"
      title="消息通知"
      direction="rtl"
      size="400px"
      :before-close="handleClose"
    >
      <template #header>
        <div class="drawer-header">
          <span class="title">消息通知</span>
          <el-badge :value="unreadCount" :max="99" v-if="unreadCount > 0" class="header-badge" />
          <el-button type="primary" link @click="handleReadAll" v-if="unreadCount > 0">全部已读</el-button>
        </div>
      </template>

      <div class="drawer-content">
        <el-tabs v-model="activeTab" @tab-change="handleTabChange">
          <el-tab-pane label="全部" name="all" />
          <el-tab-pane name="unread">
            <template #label>
              <span>未读</span>
              <el-badge :value="unreadCount" :max="99" v-if="unreadCount > 0" class="tab-badge" />
            </template>
          </el-tab-pane>
          <el-tab-pane label="已读" name="read" />
        </el-tabs>

        <div class="message-list" v-loading="loading">
          <div v-if="messageList.length === 0" class="empty-state">
            <el-empty description="暂无消息" :image-size="80" />
          </div>
          <div
            v-for="item in messageList"
            :key="item.id"
            class="message-item"
            :class="{ unread: item.isRead === 0 }"
          >
            <div class="item-icon">
              <el-icon :size="20">
                <component :is="getIcon(item.messageType)" />
              </el-icon>
            </div>
            <div class="item-content" @click="handleView(item)">
              <div class="item-title">{{ item.title }}</div>
              <div class="item-text">{{ item.content }}</div>
              <div class="item-time">{{ formatTime(item.createdAt) }}</div>
            </div>
            <div class="item-actions">
              <el-button type="primary" link size="small" @click="handleView(item)">查看</el-button>
              <el-button type="info" link size="small" @click="handleIgnore(item)">忽略</el-button>
            </div>
          </div>
        </div>

        <div class="drawer-footer" v-if="total > 0">
          <el-button link @click="goToNotification">查看全部消息</el-button>
        </div>
      </div>
    </el-drawer>

    <el-dialog v-model="detailVisible" title="消息详情" width="500px">
      <el-descriptions :column="1" border v-if="currentMessage">
        <el-descriptions-item label="消息标题">{{ currentMessage.title }}</el-descriptions-item>
        <el-descriptions-item label="消息类型">
          <el-tag :type="getTypeTag(currentMessage.messageType)" size="small">
            {{ getTypeText(currentMessage.messageType) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="发送时间">{{ currentMessage.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="消息内容">
          <div style="white-space: pre-wrap;">{{ currentMessage.content }}</div>
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" v-if="currentMessage?.extraData?.caseId" @click="goToCase">查看案件</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Bell, Document, Location, ChatDotSquare, Warning, Money, Tickets } from '@element-plus/icons-vue'
import request from '@/utils/request'
import log from '@/utils/log'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'update:unreadCount'])

const router = useRouter()
const visible = ref(false)
const loading = ref(false)
const messageList = ref([])
const unreadCount = ref(0)
const total = ref(0)
const activeTab = ref('all')

const detailVisible = ref(false)
const currentMessage = ref(null)

let pollTimer = null

watch(() => props.modelValue, (val) => {
  visible.value = val
  if (val) {
    loadMessages()
  }
})

watch(visible, (val) => {
  emit('update:modelValue', val)
})

const getIcon = (type) => {
  const map = {
    'system': Bell,
    'case': Document,
    'visit': Location,
    'announcement': ChatDotSquare,
    'remind': Warning,
    'payment': Money,
    'contract': Tickets
  }
  return map[type] || Bell
}

const getTypeTag = (type) => {
  const map = {
    'system': 'info',
    'case': 'primary',
    'visit': 'warning',
    'announcement': 'success',
    'remind': 'danger',
    'payment': 'success',
    'contract': 'warning'
  }
  return map[type] || 'info'
}

const getTypeText = (type) => {
  const map = {
    'system': '系统通知',
    'case': '案件通知',
    'visit': '外访通知',
    'announcement': '公告',
    'remind': '提醒',
    'payment': '回款通知',
    'contract': '合同提醒'
  }
  return map[type] || '通知'
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  const now = new Date()
  const diff = now - date
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  return time.substring(0, 10)
}

const loadMessages = async () => {
  loading.value = true
  try {
    const params = {
      page: 1,
      pageSize: 10
    }
    if (activeTab.value === 'unread') {
      params.isRead = 0
    } else if (activeTab.value === 'read') {
      params.isRead = 1
    }

    const res = await request({
      url: '/log/notification/list',
      method: 'get',
      params
    })
    messageList.value = res.data.list || []
    total.value = res.data.total || 0
    unreadCount.value = res.data.unreadCount || 0
    emit('update:unreadCount', unreadCount.value)
  } catch (e) {
    log.error('加载消息失败', e)
  } finally {
    loading.value = false
  }
}

const loadUnreadCount = async () => {
  try {
    const res = await request({
      url: '/log/notification/unread-count',
      method: 'get'
    })
    unreadCount.value = res.data || 0
    emit('update:unreadCount', unreadCount.value)
  } catch (e) {
    log.error('加载未读数量失败', e)
  }
}

const handleTabChange = () => {
  loadMessages()
}

const handleView = async (item) => {
  try {
    const res = await request({
      url: `/log/notification/${item.id}`,
      method: 'get'
    })
    currentMessage.value = res.data
    detailVisible.value = true
    if (item.isRead === 0) {
      loadMessages()
    }
  } catch (e) {
    ElMessage.error('加载详情失败')
  }
}

const handleIgnore = async (item) => {
  try {
    await request({
      url: `/log/notification/${item.id}/read`,
      method: 'post'
    })
    loadMessages()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const handleReadAll = async () => {
  try {
    await request({
      url: '/log/notification/read-all',
      method: 'post'
    })
    ElMessage.success('已全部标记为已读')
    loadMessages()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const handleClose = (done) => {
  done()
}

const goToNotification = () => {
  visible.value = false
  router.push('/system/notification')
}

const goToCase = () => {
  if (currentMessage.value?.extraData?.caseId) {
    visible.value = false
    detailVisible.value = false
    router.push(`/case/detail/${currentMessage.value.extraData.caseId}`)
  }
}

const startPoll = () => {
  loadUnreadCount()
  pollTimer = setInterval(loadUnreadCount, 30000)
}

const stopPoll = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

onMounted(() => {
  startPoll()
})

onUnmounted(() => {
  stopPoll()
})

defineExpose({
  loadUnreadCount
})
</script>

<style scoped>
.notification-drawer-container {
  position: fixed;
  right: 0;
  bottom: 0;
  z-index: 2000;
}

.drawer-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.drawer-header .title {
  font-size: 16px;
  font-weight: 600;
}

.header-badge {
  margin-left: 0;
}

.drawer-content {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.tab-badge {
  margin-left: 4px;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 10px;
}

.empty-state {
  padding: 40px 0;
}

.message-item {
  display: flex;
  align-items: flex-start;
  padding: 12px;
  border-bottom: 1px solid #ebeef5;
  transition: background-color 0.3s;
}

.message-item:hover {
  background-color: #f5f7fa;
}

.message-item.unread {
  background-color: #ecf5ff;
}

.item-icon {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background-color: #e6f7ff;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
}

.item-content {
  flex: 1;
  min-width: 0;
  cursor: pointer;
}

.item-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-text {
  font-size: 13px;
  color: #606266;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-time {
  font-size: 12px;
  color: #909399;
}

.item-actions {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-left: 8px;
}

.drawer-footer {
  padding: 12px;
  text-align: center;
  border-top: 1px solid #ebeef5;
}
</style>
