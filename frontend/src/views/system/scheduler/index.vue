<template>
  <div class="scheduler-container">
    <el-card class="header-card">
      <div class="header-content">
        <h3>定时任务管理</h3>
        <el-button type="primary" @click="handleRunAll">执行所有任务</el-button>
      </div>
    </el-card>

    <el-card class="table-card">
      <el-table :data="taskList" v-loading="loading" stripe>
        <el-table-column prop="name" label="任务名称" min-width="150" />
        <el-table-column prop="description" label="任务描述" min-width="200" />
        <el-table-column prop="trigger" label="触发方式" width="100">
          <template #default="{ row }">
            <el-tag>{{ row.trigger === 'interval' ? '定时' : '其他' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="interval" label="执行间隔" width="100">
          <template #default="{ row }">
            {{ row.interval }}{{ row.intervalUnit === 'hours' ? '小时' : '分钟' }}
          </template>
        </el-table-column>
        <el-table-column prop="lastRunTime" label="上次执行时间" width="160" />
        <el-table-column prop="lastRunResult" label="上次执行结果" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.lastRunResult" :type="row.lastRunResult === 'success' ? 'success' : 'danger'">
              {{ row.lastRunResult === 'success' ? '成功' : '失败' }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="isRunning" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.isRunning ? 'warning' : 'success'">
              {{ row.isRunning ? '运行中' : '空闲' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button 
              type="primary" 
              link 
              @click="handleRun(row)"
              :disabled="row.isRunning"
            >
              执行
            </el-button>
            <el-button type="primary" link @click="handleStatus(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="history-card">
      <template #header>
        <div class="card-header">
          <span>执行历史</span>
          <el-button type="primary" link @click="loadHistory">刷新</el-button>
        </div>
      </template>
      <el-table :data="historyList" v-loading="historyLoading" stripe max-height="400">
        <el-table-column prop="taskName" label="任务名称" min-width="150" />
        <el-table-column prop="runTime" label="执行时间" width="160" />
        <el-table-column prop="result" label="执行结果" width="100">
          <template #default="{ row }">
            <el-tag :type="row.result === 'success' ? 'success' : 'danger'">
              {{ row.result === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="isRunning" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.isRunning ? 'warning' : 'info'" size="small">
              {{ row.isRunning ? '运行中' : '已完成' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="statusVisible" title="任务详情" width="500px">
      <el-descriptions :column="1" border v-if="currentTask">
        <el-descriptions-item label="任务ID">{{ currentTask.id }}</el-descriptions-item>
        <el-descriptions-item label="任务名称">{{ currentTask.name }}</el-descriptions-item>
        <el-descriptions-item label="上次执行时间">{{ currentTask.lastRunTime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="上次执行结果">
          <el-tag v-if="currentTask.lastRunResult" :type="currentTask.lastRunResult === 'success' ? 'success' : 'danger'">
            {{ currentTask.lastRunResult === 'success' ? '成功' : '失败' }}
          </el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="当前状态">
          <el-tag :type="currentTask.isRunning ? 'warning' : 'success'">
            {{ currentTask.isRunning ? '运行中' : '空闲' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="执行结果" v-if="currentTask.result !== undefined">
          {{ currentTask.result }}
        </el-descriptions-item>
        <el-descriptions-item label="错误信息" v-if="currentTask.error">
          <span style="color: #f56c6c;">{{ currentTask.error }}</span>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const historyLoading = ref(false)
const taskList = ref([])
const historyList = ref([])
const statusVisible = ref(false)
const currentTask = ref(null)

const loadTaskList = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/scheduler/list',
      method: 'get'
    })
    taskList.value = res.data
  } catch (err) {
    ElMessage.error(err.message || '加载失败')
  } finally {
    loading.value = false
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const res = await request({
      url: '/scheduler/history',
      method: 'get',
      params: { pageSize: 50 }
    })
    historyList.value = res.data.list
  } catch (err) {
    ElMessage.error(err.message || '加载失败')
  } finally {
    historyLoading.value = false
  }
}

const handleRun = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要执行任务"${row.name}"吗？`, '提示', {
      type: 'warning'
    })
    
    const res = await request({
      url: `/scheduler/run/${row.id}`,
      method: 'post'
    })
    
    ElMessage.success(res.message)
    loadTaskList()
    loadHistory()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '执行失败')
    }
  }
}

const handleRunAll = async () => {
  try {
    await ElMessageBox.confirm('确定要执行所有任务吗？', '提示', {
      type: 'warning'
    })
    
    const res = await request({
      url: '/scheduler/run-all',
      method: 'post'
    })
    
    ElMessage.success(res.message)
    loadTaskList()
    loadHistory()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '执行失败')
    }
  }
}

const handleStatus = async (row) => {
  try {
    const res = await request({
      url: `/scheduler/status/${row.id}`,
      method: 'get'
    })
    currentTask.value = res.data
    statusVisible.value = true
  } catch (err) {
    ElMessage.error(err.message || '加载详情失败')
  }
}

onMounted(() => {
  loadTaskList()
  loadHistory()
})
</script>

<style scoped>
.scheduler-container {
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

.header-content h3 {
  margin: 0;
}

.table-card {
  margin-bottom: 20px;
}

.history-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
