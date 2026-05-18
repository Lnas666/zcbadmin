<template>
  <div class="app-container">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>文书生成记录</span>
        </div>
      </template>
      
      <el-form :inline="true" :model="queryParams" class="search-form">
        <el-form-item label="模板类型">
          <el-select v-model="queryParams.templateType" placeholder="请选择类型" clearable style="width: 150px">
            <el-option v-for="item in templateTypes" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="案件编号">
          <el-input v-model="queryParams.caseNo" placeholder="请输入案件编号" clearable @keyup.enter="fetchData" />
        </el-form-item>
        <el-form-item label="债务人姓名">
          <el-input v-model="queryParams.debtorName" placeholder="请输入债务人姓名" clearable @keyup.enter="fetchData" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="docNo" label="文书编号" width="160" />
        <el-table-column prop="templateName" label="模板名称" width="150" />
        <el-table-column prop="templateType" label="模板类型" width="100" />
        <el-table-column prop="caseNo" label="案件编号" width="140" />
        <el-table-column prop="debtorName" label="债务人姓名" width="100" />
        <el-table-column prop="docName" label="文书名称" min-width="200" show-overflow-tooltip />
        <el-table-column prop="createdByName" label="创建人" width="100" />
        <el-table-column prop="createdAt" label="创建时间" width="160" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handlePreview(row)">查看</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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
        @current-change="fetchData"
        style="margin-top: 16px; justify-content: flex-end"
      />
    </el-card>
    
    <el-dialog v-model="previewVisible" title="文书预览" width="800px">
      <div class="preview-header">
        <span class="doc-name">{{ currentDoc.docName }}</span>
        <span class="doc-info">{{ currentDoc.caseNo }} - {{ currentDoc.debtorName }}</span>
      </div>
      <div class="preview-content" v-html="safePreviewContent"></div>
      <template #footer>
        <el-button @click="previewVisible = false">关闭</el-button>
        <el-button type="primary" @click="handlePrint">打印</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import { sanitizeHtml } from '@/utils/sanitize'
import log from '@/utils/log'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const previewVisible = ref(false)
const previewContent = ref('')
const currentDoc = ref({})

const safePreviewContent = computed(() => sanitizeHtml(previewContent.value))

const queryParams = reactive({
  page: 1,
  perPage: 20,
  templateType: '',
  caseNo: '',
  debtorName: ''
})

const templateTypes = ref([])

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/document/record/list',
      method: 'get',
      params: queryParams
    })
    if (res.code === 0) {
      tableData.value = res.data.list || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    log.error('获取文书列表失败', e)
  } finally {
    loading.value = false
  }
}

const fetchTemplateTypes = async () => {
  try {
    const res = await request({
      url: '/document/template/types',
      method: 'get'
    })
    if (res.code === 0) {
      templateTypes.value = res.data || []
    }
  } catch (e) {
    log.error('获取模板类型失败', e)
  }
}

const resetQuery = () => {
  queryParams.templateType = ''
  queryParams.caseNo = ''
  queryParams.debtorName = ''
  queryParams.page = 1
  fetchData()
}

const handlePreview = async (row) => {
  try {
    const res = await request({
      url: `/document/preview/${row.id}`,
      method: 'get'
    })
    if (res.code === 0) {
      currentDoc.value = row
      previewContent.value = res.data.content || ''
      previewVisible.value = true
    }
  } catch (e) {
    ElMessage.error('获取文书内容失败')
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该文书记录吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await request({
        url: `/document/record/${row.id}`,
        method: 'delete'
      })
      if (res.code === 0) {
        ElMessage.success('删除成功')
        fetchData()
      } else {
        ElMessage.error(res.message || '删除失败')
      }
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const handlePrint = () => {
  const printContent = document.querySelector('.preview-content')
  if (printContent) {
    const printWindow = window.open('', '_blank')
    printWindow.document.write(`
      <html>
        <head>
          <title>${currentDoc.value.docName}</title>
          <style>
            body { font-family: SimSun, serif; padding: 20px; line-height: 1.8; }
            h1 { text-align: center; }
          </style>
        </head>
        <body>
          <h1>${currentDoc.value.docName}</h1>
          ${previewContent.value}
        </body>
      </html>
    `)
    printWindow.document.close()
    printWindow.print()
  }
}

onMounted(() => {
  fetchTemplateTypes()
  fetchData()
})
</script>

<style scoped>
.app-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 16px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 16px;
}

.doc-name {
  font-size: 18px;
  font-weight: bold;
}

.doc-info {
  color: #909399;
}

.preview-content {
  padding: 20px;
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  min-height: 400px;
  white-space: pre-wrap;
  line-height: 1.8;
  max-height: 60vh;
  overflow-y: auto;
}
</style>
