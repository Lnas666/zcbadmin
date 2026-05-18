<template>
  <div class="notification-container">
    <el-card class="header-card">
      <div class="header-content">
        <div class="title-area">
          <h3>消息通知</h3>
          <el-badge :value="unreadCount" :max="99" v-if="unreadCount > 0" />
        </div>
        <div class="action-area">
          <el-button type="primary" @click="handleReadAll" :disabled="unreadCount === 0">
            全部已读
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="filter-card">
      <el-radio-group v-model="filterType" @change="loadNotifications">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="system">系统通知</el-radio-button>
        <el-radio-button label="case">案件通知</el-radio-button>
        <el-radio-button label="visit">外访通知</el-radio-button>
        <el-radio-button label="announcement">公告</el-radio-button>
      </el-radio-group>
      <el-radio-group v-model="filterRead" @change="loadNotifications" style="margin-left: 20px;">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="0">未读</el-radio-button>
        <el-radio-button label="1">已读</el-radio-button>
      </el-radio-group>
    </el-card>

    <el-card class="list-card">
      <div class="notification-list" v-loading="loading">
        <div v-if="notificationList.length === 0" class="empty-state">
          <el-empty description="暂无消息" />
        </div>
        <div 
          v-for="item in notificationList" 
          :key="item.id" 
          class="notification-item"
          :class="{ unread: item.isRead === 0 }"
          @click="handleDetail(item)"
        >
          <div class="item-icon">
            <el-icon :size="24">
              <component :is="getIcon(item.notificationType)" />
            </el-icon>
          </div>
          <div class="item-content">
            <div class="item-header">
              <span class="item-title">{{ item.title }}</span>
              <el-tag :type="getTypeTag(item.notificationType)" size="small">
                {{ getTypeText(item.notificationType) }}
              </el-tag>
            </div>
            <div class="item-body">{{ item.content }}</div>
            <div class="item-footer">
              <span class="sender" v-if="item.senderName">发送人：{{ item.senderName }}</span>
              <span class="time">{{ item.createdAt }}</span>
            </div>
          </div>
          <div class="item-action">
            <el-button type="danger" link @click.stop="handleDelete(item)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next"
        @size-change="loadNotifications"
        @current-change="loadNotifications"
      />
    </el-card>

    <el-dialog v-model="detailVisible" title="消息详情" width="600px">
      <el-descriptions :column="1" border v-if="currentNotification">
        <el-descriptions-item label="消息标题">{{ currentNotification.title }}</el-descriptions-item>
        <el-descriptions-item label="消息类型">
          <el-tag :type="getTypeTag(currentNotification.notificationType)">
            {{ getTypeText(currentNotification.notificationType) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="发送人">{{ currentNotification.senderName || '系统' }}</el-descriptions-item>
        <el-descriptions-item label="发送时间">{{ currentNotification.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="消息内容">
          <div style="white-space: pre-wrap;">{{ currentNotification.content }}</div>
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button 
          type="primary" 
          v-if="currentNotification?.extraData?.caseId"
          @click="goToCase"
        >
          查看案件
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Bell, Document, Location, ChatDotSquare, Delete } from '@element-plus/icons-vue'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const notificationList = ref([])
const detailVisible = ref(false)
const currentNotification = ref(null)
const unreadCount = ref(0)

const filterType = ref('')
const filterRead = ref('')

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const getIcon = (type) => {
  const map = {
    'system': Bell,
    'case': Document,
    'visit': Location,
    'announcement': ChatDotSquare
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
    'emergency': 'danger'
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
    'emergency': '紧急通知'
  }
  return map[type] || '通知'
}

const loadNotifications = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/log/notification/list',
      method: 'get',
      params: {
        page: pagination.page,
        pageSize: pagination.pageSize,
        type: filterType.value,
        isRead: filterRead.value
      }
    })
    
    notificationList.value = res.data.list
    pagination.total = res.data.total
    unreadCount.value = res.data.unreadCount
  } catch (err) {
    ElMessage.error(err.message || '加载失败')
  } finally {
    loading.value = false
  }
}

const handleDetail = async (item) => {
  try {
    const res = await request({
      url: `/log/notification/${item.id}`,
      method: 'get'
    })
    currentNotification.value = res.data
    detailVisible.value = true
    
    if (item.isRead === 0) {
      loadNotifications()
    }
  } catch (err) {
    ElMessage.error(err.message || '加载详情失败')
  }
}

const handleReadAll = async () => {
  try {
    await request({
      url: '/log/notification/read-all',
      method: 'post'
    })
    ElMessage.success('已全部标记为已读')
    loadNotifications()
  } catch (err) {
    ElMessage.error(err.message || '操作失败')
  }
}

const handleDelete = async (item) => {
  try {
    await ElMessageBox.confirm('确定要删除这条消息吗？', '提示', {
      type: 'warning'
    })
    
    await request({
      url: `/log/notification/${item.id}`,
      method: 'delete'
    })
    
    ElMessage.success('删除成功')
    loadNotifications()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '删除失败')
    }
  }
}

const goToCase = () => {
  if (currentNotification.value?.extraData?.caseId) {
    router.push(`/case/detail/${currentNotification.value.extraData.caseId}`)
    detailVisible.value = false
  }
}

onMounted(() => {
  loadNotifications()
})
</script>

<style scoped>
.notification-container {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title-area {
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-area h3 {
  margin: 0;
}

.filter-card {
  margin-bottom: 20px;
}

.list-card {
  margin-bottom: 20px;
}

.notification-list {
  min-height: 400px;
}

.empty-state {
  padding: 60px 0;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  padding: 16px;
  border-bottom: 1px solid #ebeef5;
  cursor: pointer;
  transition: background-color 0.3s;
}

.notification-item:hover {
  background-color: #f5f7fa;
}

.notification-item.unread {
  background-color: #ecf5ff;
}

.item-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #e6f7ff;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
}

.item-content {
  flex: 1;
  min-width: 0;
}

.item-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.item-title {
  font-weight: 500;
  font-size: 15px;
  color: #303133;
}

.item-body {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-footer {
  display: flex;
  align-items: center;
  gap: 20px;
  font-size: 12px;
  color: #909399;
}

.item-action {
  flex-shrink: 0;
  margin-left: 16px;
}

.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
