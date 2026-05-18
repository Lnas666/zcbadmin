<template>
  <div class="lawsuit-pool">
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>起诉公海 <el-tag type="info" size="small">共 {{ total }} 条</el-tag></span>
        </div>
      </template>
      
      <div class="filter-section">
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="公海编号">
            <el-input v-model="queryParams.poolNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="案件编号">
            <el-input v-model="queryParams.caseNo" placeholder="请输入" clearable style="width: 140px" />
          </el-form-item>
          <el-form-item label="债务人">
            <el-input v-model="queryParams.debtorName" placeholder="请输入" clearable style="width: 120px" />
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="queryParams.status" placeholder="全部" clearable style="width: 120px">
              <el-option label="待接案" :value="0" />
              <el-option label="已接案" :value="1" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
      
      <el-table :data="poolList" v-loading="loading" border stripe>
        <el-table-column prop="poolNo" label="公海编号" width="150" show-overflow-tooltip />
        <el-table-column prop="caseNo" label="案件编号" width="150" show-overflow-tooltip />
        <el-table-column prop="debtorName" label="债务人" width="100" />
        <el-table-column prop="debtorPhone" label="电话" width="120" />
        <el-table-column prop="debtAmount" label="欠款金额" width="120" align="right">
          <template #default="{ row }">
            <span class="amount">¥{{ formatMoney(row.debtAmount) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="overdueDays" label="逾期天数" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.overdueDays > 180 ? 'danger' : row.overdueDays > 90 ? 'warning' : 'info'">
              {{ row.overdueDays }}天
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="submitterName" label="提交人" width="100" />
        <el-table-column prop="submitReason" label="提交原因" min-width="150" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 0 ? 'warning' : 'success'">
              {{ row.status === 0 ? '待接案' : '已接案' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="紧急程度" width="90" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.urgentLevel === 'P0'" type="danger" size="small">P0</el-tag>
            <el-tag v-else-if="row.urgentLevel === 'P1'" type="warning" size="small">P1</el-tag>
            <el-tag v-else-if="row.urgentLevel === 'P2'" type="primary" size="small">P2</el-tag>
            <el-tag v-else type="info" size="small">P3</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="lawyerName" label="接案律师" width="100" />
        <el-table-column prop="createdAt" label="提交时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button 
              v-if="row.status === 0" 
              type="success" 
              link 
              size="small" 
              @click="handleTake(row)">
              接案
            </el-button>
            <el-button 
              v-if="row.status === 1 && row.lawsuitId" 
              type="primary" 
              link 
              size="small" 
              @click="viewLawsuit(row)">
              查看诉讼
            </el-button>
            <el-button 
              v-if="row.status === 0" 
              type="danger" 
              link 
              size="small" 
              @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.perPage"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const poolList = ref([])
const total = ref(0)

const queryParams = ref({
  page: 1,
  perPage: 20,
  poolNo: '',
  caseNo: '',
  debtorName: '',
  status: ''
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/lawsuit-pool/list',
      method: 'get',
      params: queryParams.value
    })
    if (res.code === 0) {
      poolList.value = res.data.list
      total.value = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  queryParams.value.page = 1
  fetchData()
}

const handleReset = () => {
  queryParams.value.poolNo = ''
  queryParams.value.caseNo = ''
  queryParams.value.debtorName = ''
  queryParams.value.status = ''
  handleSearch()
}

const handleTake = async (row) => {
  try {
    await ElMessageBox.confirm('确定要接手该案件吗？接案后将自动创建诉讼案件。', '接案确认', {
      type: 'warning'
    })
    
    const res = await request({
      url: `/lawsuit-pool/${row.id}/take`,
      method: 'post'
    })
    
    if (res.code === 0) {
      ElMessage.success('接案成功')
      fetchData()
    } else {
      ElMessage.error(res.message || '接案失败')
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

const viewLawsuit = (row) => {
  router.push(`/lawsuit/case/detail/${row.lawsuitId}`)
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该公海案件吗？', '删除确认', {
      type: 'warning'
    })
    
    const res = await request({
      url: `/lawsuit-pool/${row.id}`,
      method: 'delete'
    })
    
    if (res.code === 0) {
      ElMessage.success('删除成功')
      fetchData()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (e) {
    if (e !== 'cancel') {
      console.error(e)
    }
  }
}

const formatMoney = (value) => {
  if (!value && value !== 0) return '0.00'
  return Number(value).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.lawsuit-pool {
  padding: 0;
}

.table-card {
  background: #fff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 16px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pagination-wrapper {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}

.amount {
  color: #f56c6c;
  font-weight: 500;
}
</style>
