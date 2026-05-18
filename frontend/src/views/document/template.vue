<template>
  <div class="app-container">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>文书模板管理</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            新增模板
          </el-button>
        </div>
      </template>
      
      <el-form :inline="true" :model="queryParams" class="search-form">
        <el-form-item label="模板名称">
          <el-input v-model="queryParams.templateName" placeholder="请输入模板名称" clearable @keyup.enter="fetchData" />
        </el-form-item>
        <el-form-item label="模板类型">
          <el-select v-model="queryParams.templateType" placeholder="请选择类型" clearable style="width: 150px">
            <el-option v-for="item in templateTypes" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryParams.status" placeholder="请选择状态" clearable style="width: 120px">
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
      
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="templateName" label="模板名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="templateCode" label="模板编码" width="120" />
        <el-table-column prop="templateType" label="模板类型" width="100" />
        <el-table-column prop="description" label="说明" min-width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'">{{ row.status === 1 ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="160" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="primary" link size="small" @click="handlePreview(row)">预览</el-button>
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
    
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="900px" destroy-on-close>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="模板名称" prop="templateName">
              <el-input v-model="form.templateName" placeholder="请输入模板名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模板编码" prop="templateCode">
              <el-input v-model="form.templateCode" placeholder="请输入模板编码" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="模板类型" prop="templateType">
              <el-select v-model="form.templateType" placeholder="请选择类型" style="width: 100%">
                <el-option v-for="item in templateTypes" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-switch v-model="form.status" :active-value="1" :inactive-value="0" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="模板说明">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="请输入模板说明" />
        </el-form-item>
        <el-form-item label="模板内容" prop="templateContent">
          <div class="editor-container">
            <div class="editor-toolbar">
              <el-button size="small" @click="insertVariable('debtorName')">插入债务人姓名</el-button>
              <el-button size="small" @click="insertVariable('caseNo')">插入案件编号</el-button>
              <el-button size="small" @click="insertVariable('debtAmount')">插入欠款金额</el-button>
              <el-button size="small" @click="insertVariable('debtorPhone')">插入联系电话</el-button>
              <el-button size="small" @click="insertVariable('overdueDays')">插入逾期天数</el-button>
              <el-button size="small" @click="insertVariable('currentDate')">插入当前日期</el-button>
            </div>
            <el-input
              v-model="form.templateContent"
              type="textarea"
              :rows="15"
              placeholder="请输入模板内容，使用 {{变量名}} 格式插入变量"
            />
          </div>
        </el-form-item>
        <el-form-item label="变量说明">
          <div class="variable-tips">
            <p>可用变量：{{ debtorName }} - 债务人姓名，{{ caseNo }} - 案件编号，{{ debtAmount }} - 欠款金额</p>
            <p>{{ debtorPhone }} - 联系电话，{{ overdueDays }} - 逾期天数，{{ currentDate }} - 当前日期</p>
            <p>{{ debtPrincipal }} - 本金，{{ debtInterest }} - 利息，{{ debtPenalty }} - 违约金</p>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="previewVisible" title="模板预览" width="800px">
      <div class="preview-content" v-html="safePreviewContent"></div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { sanitizeHtml } from '@/utils/sanitize'
import log from '@/utils/log'

const loading = ref(false)
const submitLoading = ref(false)
const tableData = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const dialogTitle = ref('新增模板')
const previewVisible = ref(false)
const previewContent = ref('')
const formRef = ref(null)

const safePreviewContent = computed(() => sanitizeHtml(previewContent.value))

const queryParams = reactive({
  page: 1,
  perPage: 20,
  templateName: '',
  templateType: '',
  status: ''
})

const templateTypes = ref([])

const form = reactive({
  id: null,
  templateName: '',
  templateCode: '',
  templateType: '',
  templateContent: '',
  variables: [],
  description: '',
  status: 1,
  sort: 0
})

const rules = {
  templateName: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
  templateType: [{ required: true, message: '请选择模板类型', trigger: 'change' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/document/template/list',
      method: 'get',
      params: queryParams
    })
    if (res.code === 0) {
      tableData.value = res.data.list || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    log.error('获取模板列表失败', e)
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
  queryParams.templateName = ''
  queryParams.templateType = ''
  queryParams.status = ''
  queryParams.page = 1
  fetchData()
}

const resetForm = () => {
  form.id = null
  form.templateName = ''
  form.templateCode = ''
  form.templateType = ''
  form.templateContent = ''
  form.variables = []
  form.description = ''
  form.status = 1
  form.sort = 0
}

const handleAdd = () => {
  resetForm()
  dialogTitle.value = '新增模板'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  resetForm()
  dialogTitle.value = '编辑模板'
  Object.assign(form, {
    id: row.id,
    templateName: row.templateName,
    templateCode: row.templateCode,
    templateType: row.templateType,
    templateContent: row.templateContent,
    variables: row.variables || [],
    description: row.description,
    status: row.status,
    sort: row.sort
  })
  dialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该模板吗？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await request({
        url: `/document/template/${row.id}`,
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

const handlePreview = (row) => {
  previewContent.value = row.templateContent || ''
  previewVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitLoading.value = true
    try {
      const url = form.id ? `/document/template/${form.id}` : '/document/template/create'
      const method = form.id ? 'put' : 'post'
      
      const res = await request({
        url,
        method,
        data: {
          templateName: form.templateName,
          templateCode: form.templateCode,
          templateType: form.templateType,
          templateContent: form.templateContent,
          variables: form.variables,
          description: form.description,
          status: form.status,
          sort: form.sort
        }
      })
      
      if (res.code === 0) {
        ElMessage.success(form.id ? '更新成功' : '创建成功')
        dialogVisible.value = false
        fetchData()
      } else {
        ElMessage.error(res.message || '操作失败')
      }
    } catch (e) {
      ElMessage.error('操作失败')
    } finally {
      submitLoading.value = false
    }
  })
}

const insertVariable = (varName) => {
  form.templateContent += `{{${varName}}}`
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

.editor-container {
  width: 100%;
}

.editor-toolbar {
  margin-bottom: 8px;
  padding: 8px;
  background: #f5f7fa;
  border-radius: 4px;
}

.variable-tips {
  color: #909399;
  font-size: 12px;
  line-height: 1.8;
}

.variable-tips p {
  margin: 0;
}

.preview-content {
  padding: 20px;
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  min-height: 300px;
  white-space: pre-wrap;
  line-height: 1.8;
}
</style>
