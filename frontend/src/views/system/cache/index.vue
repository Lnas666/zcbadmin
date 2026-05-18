<template>
  <div class="cache-container">
    <el-card class="status-card">
      <template #header>
        <div class="card-header">
          <span>缓存状态</span>
          <el-button type="primary" link @click="loadStatus">刷新</el-button>
        </div>
      </template>
      <el-descriptions :column="4" border v-if="status">
        <el-descriptions-item label="状态">
          <el-tag :type="status.enabled ? 'success' : 'info'">
            {{ status.enabled ? '已启用' : '未启用' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="连接数">{{ status.connected_clients || '-' }}</el-descriptions-item>
        <el-descriptions-item label="内存使用">{{ status.used_memory_human || '-' }}</el-descriptions-item>
        <el-descriptions-item label="键总数">{{ status.total_keys || 0 }}</el-descriptions-item>
        <el-descriptions-item label="运行时间" :span="4">
          {{ formatUptime(status.uptime_in_seconds) }}
        </el-descriptions-item>
      </el-descriptions>
      <el-alert v-if="status && !status.enabled" type="info" :closable="false" style="margin-top: 16px;">
        {{ status.message || 'Redis未配置，缓存功能不可用' }}
      </el-alert>
    </el-card>

    <el-card class="keys-card">
      <template #header>
        <div class="card-header">
          <span>缓存键列表</span>
          <div class="header-actions">
            <el-input v-model="searchPattern" placeholder="输入匹配模式" style="width: 200px; margin-right: 10px;" />
            <el-button type="primary" @click="loadKeys">查询</el-button>
          </div>
        </div>
      </template>
      <el-table :data="keysList" v-loading="keysLoading" stripe>
        <el-table-column prop="key" label="键名" min-width="200" show-overflow-tooltip />
        <el-table-column prop="type" label="类型" width="100" />
        <el-table-column prop="ttl" label="TTL(秒)" width="100">
          <template #default="{ row }">
            <span v-if="row.ttl === -1">永不过期</span>
            <span v-else-if="row.ttl === -2">已过期</span>
            <span v-else>{{ row.ttl }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleViewValue(row)">查看</el-button>
            <el-button type="danger" link @click="handleDeleteKey(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="actions-card">
      <template #header>
        <span>缓存操作</span>
      </template>
      <el-space wrap>
        <el-button type="warning" @click="handleClearCase">清空案件缓存</el-button>
        <el-button type="warning" @click="handleClearDashboard">清空仪表盘缓存</el-button>
        <el-button type="warning" @click="handleClearDict">清空字典缓存</el-button>
        <el-button type="danger" @click="handleClearAll">清空所有缓存</el-button>
      </el-space>
    </el-card>

    <el-dialog v-model="valueVisible" title="缓存值" width="600px">
      <el-input
        type="textarea"
        :rows="15"
        :model-value="currentValue"
        readonly
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const status = ref(null)
const keysList = ref([])
const keysLoading = ref(false)
const searchPattern = ref('*')
const valueVisible = ref(false)
const currentValue = ref('')

const formatUptime = (seconds) => {
  if (!seconds) return '-'
  const days = Math.floor(seconds / 86400)
  const hours = Math.floor((seconds % 86400) / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  return `${days}天 ${hours}小时 ${minutes}分钟`
}

const loadStatus = async () => {
  try {
    const res = await request({
      url: '/cache/status',
      method: 'get'
    })
    status.value = res.data
  } catch (err) {
    ElMessage.error(err.message || '加载失败')
  }
}

const loadKeys = async () => {
  keysLoading.value = true
  try {
    const res = await request({
      url: '/cache/keys',
      method: 'get',
      params: { pattern: searchPattern.value }
    })
    keysList.value = res.data
  } catch (err) {
    ElMessage.error(err.message || '加载失败')
  } finally {
    keysLoading.value = false
  }
}

const handleViewValue = async (row) => {
  try {
    const res = await request({
      url: `/cache/get/${encodeURIComponent(row.key)}`,
      method: 'get'
    })
    currentValue.value = JSON.stringify(res.data.value, null, 2)
    valueVisible.value = true
  } catch (err) {
    ElMessage.error(err.message || '获取失败')
  }
}

const handleDeleteKey = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除缓存键"${row.key}"吗？`, '提示', {
      type: 'warning'
    })
    
    await request({
      url: `/cache/delete/${encodeURIComponent(row.key)}`,
      method: 'delete'
    })
    
    ElMessage.success('删除成功')
    loadKeys()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '删除失败')
    }
  }
}

const handleClearCase = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有案件缓存吗？', '提示', {
      type: 'warning'
    })
    
    await request({
      url: '/cache/clear/case',
      method: 'delete'
    })
    
    ElMessage.success('清空成功')
    loadKeys()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '清空失败')
    }
  }
}

const handleClearDashboard = async () => {
  try {
    await ElMessageBox.confirm('确定要清空仪表盘缓存吗？', '提示', {
      type: 'warning'
    })
    
    await request({
      url: '/cache/clear/dashboard',
      method: 'delete'
    })
    
    ElMessage.success('清空成功')
    loadKeys()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '清空失败')
    }
  }
}

const handleClearDict = async () => {
  try {
    await ElMessageBox.confirm('确定要清空字典缓存吗？', '提示', {
      type: 'warning'
    })
    
    await request({
      url: '/cache/clear/dict',
      method: 'delete'
    })
    
    ElMessage.success('清空成功')
    loadKeys()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '清空失败')
    }
  }
}

const handleClearAll = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有缓存吗？此操作不可恢复！', '警告', {
      type: 'warning',
      confirmButtonText: '确定清空',
      cancelButtonText: '取消'
    })
    
    await request({
      url: '/cache/clear/all',
      method: 'delete'
    })
    
    ElMessage.success('所有缓存已清空')
    loadStatus()
    loadKeys()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '清空失败')
    }
  }
}

onMounted(() => {
  loadStatus()
  loadKeys()
})
</script>

<style scoped>
.cache-container {
  padding: 20px;
}

.status-card {
  margin-bottom: 20px;
}

.keys-card {
  margin-bottom: 20px;
}

.actions-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}
</style>
