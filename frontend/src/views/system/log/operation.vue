<template>
  <div class="log-container">
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="操作模块">
          <el-input v-model="searchForm.title" placeholder="请输入操作模块" clearable />
        </el-form-item>
        <el-form-item label="操作人员">
          <el-input v-model="searchForm.operatorName" placeholder="请输入操作人员" clearable />
        </el-form-item>
        <el-form-item label="业务类型">
          <el-select v-model="searchForm.businessType" placeholder="请选择" clearable>
            <el-option label="其他" :value="0" />
            <el-option label="新增" :value="1" />
            <el-option label="修改" :value="2" />
            <el-option label="删除" :value="3" />
            <el-option label="授权" :value="4" />
            <el-option label="导出" :value="5" />
            <el-option label="导入" :value="6" />
            <el-option label="登录" :value="9" />
            <el-option label="退出" :value="10" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="成功" :value="0" />
            <el-option label="失败" :value="1" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作时间">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button type="danger" @click="handleClean">清空日志</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table :data="logList" v-loading="loading" stripe>
        <el-table-column prop="title" label="操作模块" min-width="120" />
        <el-table-column prop="businessTypeText" label="业务类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getBusinessTypeTag(row.businessType)">{{ row.businessTypeText }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="requestMethod" label="请求方式" width="80">
          <template #default="{ row }">
            <el-tag :type="getMethodTag(row.requestMethod)">{{ row.requestMethod }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="operatorName" label="操作人员" width="100" />
        <el-table-column prop="operIp" label="操作IP" width="130" />
        <el-table-column prop="operUrl" label="操作地址" min-width="150" show-overflow-tooltip />
        <el-table-column prop="status" label="操作状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 0 ? 'success' : 'danger'">
              {{ row.status === 0 ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="costTime" label="耗时(ms)" width="90" />
        <el-table-column prop="operTime" label="操作时间" width="160" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadLogList"
        @current-change="loadLogList"
      />
    </el-card>

    <el-dialog v-model="detailVisible" title="操作日志详情" width="800px">
      <el-descriptions :column="2" border v-if="currentLog">
        <el-descriptions-item label="操作模块">{{ currentLog.title }}</el-descriptions-item>
        <el-descriptions-item label="业务类型">{{ currentLog.businessTypeText }}</el-descriptions-item>
        <el-descriptions-item label="请求方式">{{ currentLog.requestMethod }}</el-descriptions-item>
        <el-descriptions-item label="操作人员">{{ currentLog.operatorName }}</el-descriptions-item>
        <el-descriptions-item label="部门名称">{{ currentLog.deptName }}</el-descriptions-item>
        <el-descriptions-item label="操作IP">{{ currentLog.operIp }}</el-descriptions-item>
        <el-descriptions-item label="操作地址" :span="2">{{ currentLog.operUrl }}</el-descriptions-item>
        <el-descriptions-item label="操作状态">
          <el-tag :type="currentLog.status === 0 ? 'success' : 'danger'">
            {{ currentLog.status === 0 ? '成功' : '失败' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="耗时">{{ currentLog.costTime }}ms</el-descriptions-item>
        <el-descriptions-item label="操作时间" :span="2">{{ currentLog.operTime }}</el-descriptions-item>
        <el-descriptions-item label="请求参数" :span="2">
          <el-input type="textarea" :rows="4" :model-value="formatJson(currentLog.operParam)" readonly />
        </el-descriptions-item>
        <el-descriptions-item label="返回结果" :span="2">
          <el-input type="textarea" :rows="4" :model-value="formatJson(currentLog.jsonResult)" readonly />
        </el-descriptions-item>
        <el-descriptions-item label="错误信息" :span="2" v-if="currentLog.errorMsg">
          <el-input type="textarea" :rows="2" :model-value="currentLog.errorMsg" readonly />
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const logList = ref([])
const detailVisible = ref(false)
const currentLog = ref(null)

const searchForm = reactive({
  title: '',
  operatorName: '',
  businessType: '',
  status: '',
  dateRange: []
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const getBusinessTypeTag = (type) => {
  const map = {
    0: 'info', 1: 'success', 2: 'warning', 3: 'danger',
    4: 'primary', 5: 'info', 6: 'info', 9: 'success', 10: 'info'
  }
  return map[type] || 'info'
}

const getMethodTag = (method) => {
  const map = {
    'GET': 'success',
    'POST': 'primary',
    'PUT': 'warning',
    'DELETE': 'danger'
  }
  return map[method] || 'info'
}

const formatJson = (str) => {
  if (!str) return ''
  try {
    return JSON.stringify(JSON.parse(str), null, 2)
  } catch {
    return str
  }
}

const loadLogList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      pageSize: pagination.pageSize,
      title: searchForm.title,
      operatorName: searchForm.operatorName,
      businessType: searchForm.businessType,
      status: searchForm.status
    }
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.startTime = searchForm.dateRange[0]
      params.endTime = searchForm.dateRange[1]
    }
    
    const res = await request({
      url: '/log/operation/list',
      method: 'get',
      params
    })
    
    logList.value = res.data.list
    pagination.total = res.data.total
  } catch (err) {
    ElMessage.error(err.message || '加载失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  loadLogList()
}

const handleReset = () => {
  searchForm.title = ''
  searchForm.operatorName = ''
  searchForm.businessType = ''
  searchForm.status = ''
  searchForm.dateRange = []
  handleSearch()
}

const handleClean = async () => {
  try {
    await ElMessageBox.confirm('确定要清空30天前的操作日志吗？', '提示', {
      type: 'warning'
    })
    
    await request({
      url: '/log/operation/clean',
      method: 'delete',
      params: { days: 30 }
    })
    
    ElMessage.success('清理成功')
    loadLogList()
  } catch (err) {
    if (err !== 'cancel') {
      ElMessage.error(err.message || '清理失败')
    }
  }
}

const handleDetail = async (row) => {
  try {
    const res = await request({
      url: `/log/operation/${row.id}`,
      method: 'get'
    })
    currentLog.value = res.data
    detailVisible.value = true
  } catch (err) {
    ElMessage.error(err.message || '加载详情失败')
  }
}

onMounted(() => {
  loadLogList()
})
</script>

<style scoped>
.log-container {
  padding: 20px;
}

.search-card {
  margin-bottom: 20px;
}

.table-card {
  margin-bottom: 20px;
}

.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
