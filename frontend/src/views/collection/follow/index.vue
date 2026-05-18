<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>跟进管理</span>
          <div class="header-actions">
            <el-button size="small" @click="handleExport">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
          </div>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="客户姓名">
            <el-input v-model="queryParams.debtorName" placeholder="请输入" clearable style="width: 100px" />
          </el-form-item>
          <el-form-item label="跟进方式">
            <el-select v-model="queryParams.followType" placeholder="全部" clearable style="width: 100px">
              <el-option label="电话" value="电话" />
              <el-option label="短信" value="短信" />
              <el-option label="外访" value="外访" />
              <el-option label="微信" value="微信" />
            </el-select>
          </el-form-item>
          <el-form-item label="跟进结果">
            <el-select v-model="queryParams.followResult" placeholder="全部" clearable style="width: 120px">
              <el-option label="承诺还款" value="承诺还款" />
              <el-option label="部分还款" value="部分还款" />
              <el-option label="拒绝还款" value="拒绝还款" />
              <el-option label="无人接听" value="无人接听" />
              <el-option label="已失联" value="已失联" />
            </el-select>
          </el-form-item>
          <el-form-item label="处理人">
            <el-select v-model="queryParams.handlerId" placeholder="全部" clearable filterable style="width: 100px">
              <el-option v-for="item in handlerList" :key="item.id" :label="item.realName" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="跟进时间">
            <el-date-picker
              v-model="queryParams.dateRange"
              type="daterange"
              range-separator="-"
              start-placeholder="开始"
              end-placeholder="结束"
              value-format="YYYY-MM-DD"
              style="width: 200px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="followList" v-loading="loading" border stripe>
        <el-table-column prop="caseNo" label="案件编号" width="140" />
        <el-table-column prop="debtorName" label="客户姓名" width="80" />
        <el-table-column prop="debtorPhone" label="手机号" width="110" />
        <el-table-column prop="followType" label="跟进方式" width="80">
          <template #default="{ row }">
            <el-tag :type="getFollowTypeStyle(row.followType)" size="small">{{ row.followType }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="followCategory" label="跟进类型" width="80" />
        <el-table-column prop="followResult" label="跟进结果" width="90">
          <template #default="{ row }">
            <el-tag :type="getResultType(row.followResult)" size="small">{{ row.followResult }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="followContent" label="跟进内容" min-width="180" show-overflow-tooltip />
        <el-table-column label="承诺金额" width="100" align="right">
          <template #default="{ row }">
            <span v-if="row.promiseAmount" class="text-warning">{{ formatMoney(row.promiseAmount) }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="承诺日期" width="100">
          <template #default="{ row }">
            {{ row.promiseDate || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="handlerName" label="处理人" width="80" />
        <el-table-column label="跟进时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.createdAt) }}
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.perPage"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchData"
        @current-change="fetchData" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import request from '@/utils/request'

const loading = ref(false)
const followList = ref([])
const total = ref(0)
const handlerList = ref([])

const queryParams = reactive({
  page: 1,
  perPage: 20,
  caseNo: '',
  debtorName: '',
  followType: '',
  followResult: '',
  handlerId: null,
  dateRange: []
})

const formatMoney = (value) => {
  if (!value) return '¥0'
  if (value >= 10000) {
    return '¥' + (value / 10000).toFixed(2) + '万'
  }
  return '¥' + Number(value).toLocaleString('zh-CN')
}

const formatDateTime = (value) => {
  if (!value) return '-'
  return value.replace('T', ' ').substring(0, 19)
}

const getFollowTypeStyle = (type) => {
  const map = {
    '电话': 'primary',
    '短信': 'success',
    '外访': 'warning',
    '微信': 'info'
  }
  return map[type] || 'info'
}

const getResultType = (result) => {
  const map = {
    '承诺还款': 'success',
    '部分还款': 'warning',
    '拒绝还款': 'danger',
    '无人接听': 'info',
    '已失联': 'danger'
  }
  return map[result] || 'info'
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = { ...queryParams }
    if (params.dateRange && params.dateRange.length === 2) {
      params.startDate = params.dateRange[0]
      params.endDate = params.dateRange[1]
    }
    delete params.dateRange
    
    const res = await request({ url: '/follow/list', method: 'get', params })
    if (res.code === 0) {
      followList.value = res.data.items
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const fetchHandlers = async () => {
  try {
    const res = await request({ url: '/user/list', method: 'get', params: { pageSize: 1000 } })
    if (res.code === 0) {
      handlerList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  }
}

const handleSearch = () => {
  queryParams.page = 1
  fetchData()
}

const handleReset = () => {
  Object.assign(queryParams, {
    page: 1,
    perPage: 20,
    caseNo: '',
    debtorName: '',
    followType: '',
    followResult: '',
    handlerId: null,
    dateRange: []
  })
  fetchData()
}

const handleExport = () => {
  ElMessage.info('导出功能开发中')
}

onMounted(() => {
  fetchData()
  fetchHandlers()
})
</script>

<style scoped>
.page-container {
  padding: 16px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 16px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.text-warning {
  color: #E6A23C;
  font-weight: 500;
}
</style>
