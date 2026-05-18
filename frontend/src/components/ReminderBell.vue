<template>
  <el-popover 
    placement="bottom" 
    :width="400" 
    trigger="click"
    @before-enter="fetchReminders"
  >
    <template #reference>
      <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99">
        <el-button :icon="Bell" circle />
      </el-badge>
    </template>
    
    <div class="reminder-popover">
      <div class="reminder-header">
        <span>消息提醒</span>
        <el-button type="primary" link size="small" @click="markAllAsRead" v-if="unreadCount > 0">
          全部已读
        </el-button>
      </div>
      
      <el-tabs v-model="activeTab" class="reminder-tabs">
        <el-tab-pane label="全部" name="all">
          <div class="reminder-list">
            <div 
              v-for="item in reminderList" 
              :key="item.id" 
              class="reminder-item"
              :class="{ unread: !item.isRead }"
              @click="handleReminderClick(item)"
            >
              <div class="reminder-icon">
                <el-icon :color="getIconColor(item.reminderType)">
                  <component :is="getIcon(item.reminderType)" />
                </el-icon>
              </div>
              <div class="reminder-content">
                <div class="reminder-title">{{ item.title }}</div>
                <div class="reminder-text">{{ item.content }}</div>
                <div class="reminder-time">{{ item.createdAt }}</div>
              </div>
            </div>
            <el-empty v-if="reminderList.length === 0" description="暂无提醒" :image-size="60" />
          </div>
        </el-tab-pane>
        
        <el-tab-pane :label="`跟进(${followCount})`" name="follow">
          <div class="reminder-list">
            <div 
              v-for="item in followReminders" 
              :key="item.id" 
              class="reminder-item"
              :class="{ unread: !item.isRead }"
              @click="handleReminderClick(item)"
            >
              <div class="reminder-icon">
                <el-icon color="#e6a23c"><Clock /></el-icon>
              </div>
              <div class="reminder-content">
                <div class="reminder-title">{{ item.title }}</div>
                <div class="reminder-text">{{ item.content }}</div>
                <div class="reminder-time">{{ item.createdAt }}</div>
              </div>
            </div>
            <el-empty v-if="followReminders.length === 0" description="暂无跟进提醒" :image-size="60" />
          </div>
        </el-tab-pane>
        
        <el-tab-pane :label="`还款(${paymentCount})`" name="payment">
          <div class="reminder-list">
            <div 
              v-for="item in paymentReminders" 
              :key="item.id" 
              class="reminder-item"
              :class="{ unread: !item.isRead }"
              @click="handleReminderClick(item)"
            >
              <div class="reminder-icon">
                <el-icon color="#67c23a"><Money /></el-icon>
              </div>
              <div class="reminder-content">
                <div class="reminder-title">{{ item.title }}</div>
                <div class="reminder-text">{{ item.content }}</div>
                <div class="reminder-time">{{ item.createdAt }}</div>
              </div>
            </div>
            <el-empty v-if="paymentReminders.length === 0" description="暂无还款提醒" :image-size="60" />
          </div>
        </el-tab-pane>
      </el-tabs>
      
      <div class="reminder-footer">
        <el-button type="primary" link @click="openReminderConfig">提醒设置</el-button>
      </div>
    </div>
  </el-popover>
  
  <el-dialog v-model="configDialogVisible" title="提醒设置" width="500px">
    <el-form :model="configForm" label-width="100px">
      <el-form-item label="跟进提醒">
        <el-input-number v-model="configForm.followDays" :min="1" :max="30" />
        <span style="margin-left: 10px; color: #909399;">天未跟进时提醒</span>
      </el-form-item>
      
      <el-form-item label="还款提醒">
        <el-input-number v-model="configForm.paymentDays" :min="0" :max="7" />
        <span style="margin-left: 10px; color: #909399;">天前提醒</span>
      </el-form-item>
      
      <el-form-item label="提醒方式">
        <el-checkbox v-model="configForm.enablePush">站内消息</el-checkbox>
        <el-checkbox v-model="configForm.enableSms">短信</el-checkbox>
        <el-checkbox v-model="configForm.enableEmail">邮件</el-checkbox>
      </el-form-item>
    </el-form>
    
    <template #footer>
      <el-button @click="configDialogVisible = false">取消</el-button>
      <el-button type="primary" @click="saveConfig">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Bell, Clock, Money, Document, User } from '@element-plus/icons-vue'
import request from '@/utils/request'
import log from '@/utils/log'

const router = useRouter()

let pollTimer = null

const activeTab = ref('all')
const reminderList = ref([])
const unreadCount = ref(0)
const followCount = ref(0)
const paymentCount = ref(0)
const configDialogVisible = ref(false)

const configForm = ref({
  followDays: 3,
  paymentDays: 1,
  enablePush: true,
  enableSms: false,
  enableEmail: false
})

const followReminders = computed(() => {
  return reminderList.value.filter(r => r.reminderType === 'follow')
})

const paymentReminders = computed(() => {
  return reminderList.value.filter(r => r.reminderType === 'payment')
})

const getIcon = (type) => {
  const icons = {
    follow: Clock,
    payment: Money,
    assign: User,
    lawsuit: Document
  }
  return icons[type] || Bell
}

const getIconColor = (type) => {
  const colors = {
    follow: '#e6a23c',
    payment: '#67c23a',
    assign: '#409eff',
    lawsuit: '#f56c6c'
  }
  return colors[type] || '#909399'
}

const fetchReminders = async () => {
  try {
    const res = await request({
      url: '/reminder/list',
      method: 'get'
    })
    reminderList.value = res.data || []
  } catch (e) {
    log.error('获取提醒列表失败', e)
  }
}

const fetchUnreadCount = async () => {
  try {
    const res = await request({
      url: '/reminder/unread-count',
      method: 'get'
    })
    unreadCount.value = res.data?.total || 0
    followCount.value = res.data?.follow || 0
    paymentCount.value = res.data?.payment || 0
  } catch (e) {
    log.error('获取未读数量失败', e)
  }
}

const fetchConfig = async () => {
  try {
    const res = await request({
      url: '/reminder/config',
      method: 'get'
    })
    if (res.data) {
      configForm.value = { ...configForm.value, ...res.data }
    }
  } catch (e) {
    log.error('获取提醒配置失败', e)
  }
}

const handleReminderClick = async (item) => {
  if (!item.isRead) {
    try {
      await request({
        url: `/reminder/read/${item.id}`,
        method: 'put'
      })
      item.isRead = true
      fetchUnreadCount()
    } catch (e) {
      log.error('标记已读失败', e)
    }
  }
  
  if (item.caseId) {
    router.push(`/case/detail/${item.caseId}`)
  }
}

const markAllAsRead = async () => {
  try {
    await request({
      url: '/reminder/read-all',
      method: 'put'
    })
    reminderList.value.forEach(r => r.isRead = true)
    fetchUnreadCount()
    ElMessage.success('已全部标记为已读')
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

const openReminderConfig = () => {
  fetchConfig()
  configDialogVisible.value = true
}

const saveConfig = async () => {
  try {
    await request({
      url: '/reminder/config',
      method: 'put',
      data: configForm.value
    })
    ElMessage.success('保存成功')
    configDialogVisible.value = false
  } catch (e) {
    ElMessage.error(e.message || '保存失败')
  }
}

onMounted(() => {
  fetchUnreadCount()
  pollTimer = setInterval(fetchUnreadCount, 60000)
})

onUnmounted(() => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
})
</script>

<style scoped>
.reminder-popover {
  max-height: 500px;
}

.reminder-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
  font-weight: 600;
}

.reminder-tabs {
  margin-top: 10px;
}

.reminder-list {
  max-height: 300px;
  overflow-y: auto;
}

.reminder-item {
  display: flex;
  padding: 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s;
}

.reminder-item:hover {
  background: #f5f7fa;
}

.reminder-item.unread {
  background: #ecf5ff;
}

.reminder-icon {
  margin-right: 12px;
  display: flex;
  align-items: center;
}

.reminder-content {
  flex: 1;
}

.reminder-title {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
}

.reminder-text {
  font-size: 12px;
  color: #606266;
  margin-bottom: 4px;
  line-height: 1.4;
}

.reminder-time {
  font-size: 11px;
  color: #909399;
}

.reminder-footer {
  padding: 10px 0;
  border-top: 1px solid #ebeef5;
  text-align: center;
}
</style>
