<template>
  <div class="dict-management">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>字典类型</span>
              <el-button type="primary" size="small" @click="handleAddType">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
          </template>
          
          <el-input
            v-model="typeSearch"
            placeholder="搜索字典类型"
            clearable
            style="margin-bottom: 15px"
          />
          
          <el-table :data="filteredTypeList" v-loading="typeLoading" highlight-current-row @current-change="handleTypeSelect" max-height="500">
            <el-table-column prop="dictName" label="字典名称" />
            <el-table-column prop="dictType" label="字典类型" width="120" />
            <el-table-column prop="status" label="状态" width="70">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
                  {{ row.status === 1 ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click.stop="handleEditType(row)">编辑</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>字典数据 {{ currentType ? `- ${currentType.dictName}` : '' }}</span>
              <el-button type="primary" size="small" @click="handleAddData" :disabled="!currentType">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
          </template>
          
          <el-table :data="dataList" v-loading="dataLoading" border stripe>
            <el-table-column prop="dictLabel" label="字典标签" width="120" />
            <el-table-column prop="dictValue" label="字典键值" width="100" />
            <el-table-column prop="dictSort" label="排序" width="70" />
            <el-table-column prop="isDefault" label="默认" width="70">
              <template #default="{ row }">
                <el-tag v-if="row.isDefault === 1" type="success" size="small">是</el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="70">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
                  {{ row.status === 1 ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="remark" label="备注" show-overflow-tooltip />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="handleEditData(row)">编辑</el-button>
                <el-button type="danger" link size="small" @click="handleDeleteData(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
    
    <el-dialog v-model="typeDialogVisible" :title="typeDialogTitle" width="500px">
      <el-form ref="typeFormRef" :model="typeForm" :rules="typeRules" label-width="100px">
        <el-form-item label="字典名称" prop="dictName">
          <el-input v-model="typeForm.dictName" placeholder="请输入字典名称" />
        </el-form-item>
        <el-form-item label="字典类型" prop="dictType">
          <el-input v-model="typeForm.dictType" placeholder="请输入字典类型" :disabled="!!typeForm.id" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="typeForm.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="typeForm.remark" type="textarea" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="typeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTypeForm">确定</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="dataDialogVisible" :title="dataDialogTitle" width="500px">
      <el-form ref="dataFormRef" :model="dataForm" :rules="dataRules" label-width="100px">
        <el-form-item label="字典标签" prop="dictLabel">
          <el-input v-model="dataForm.dictLabel" placeholder="请输入字典标签" />
        </el-form-item>
        <el-form-item label="字典键值" prop="dictValue">
          <el-input v-model="dataForm.dictValue" placeholder="请输入字典键值" />
        </el-form-item>
        <el-form-item label="排序" prop="dictSort">
          <el-input-number v-model="dataForm.dictSort" :min="0" />
        </el-form-item>
        <el-form-item label="是否默认" prop="isDefault">
          <el-radio-group v-model="dataForm.isDefault">
            <el-radio :value="1">是</el-radio>
            <el-radio :value="0">否</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="dataForm.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="dataForm.remark" type="textarea" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dataDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitDataForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDictTypeList, createDictType, updateDictType, getDictDataList, createDictData, updateDictData, deleteDictData } from '@/api/dict'
import { useDictStore } from '@/store'

const dictStore = useDictStore()

const typeLoading = ref(false)
const typeList = ref([])
const typeSearch = ref('')
const currentType = ref(null)
const typeDialogVisible = ref(false)
const typeFormRef = ref()

const dataLoading = ref(false)
const dataList = ref([])
const dataDialogVisible = ref(false)
const dataFormRef = ref()

const typeForm = reactive({
  id: null,
  dictName: '',
  dictType: '',
  status: 1,
  remark: ''
})

const dataForm = reactive({
  id: null,
  dictType: '',
  dictLabel: '',
  dictValue: '',
  dictSort: 0,
  isDefault: 0,
  status: 1,
  remark: ''
})

const typeRules = {
  dictName: [{ required: true, message: '请输入字典名称', trigger: 'blur' }],
  dictType: [{ required: true, message: '请输入字典类型', trigger: 'blur' }]
}

const dataRules = {
  dictLabel: [{ required: true, message: '请输入字典标签', trigger: 'blur' }],
  dictValue: [{ required: true, message: '请输入字典键值', trigger: 'blur' }]
}

const typeDialogTitle = computed(() => typeForm.id ? '编辑字典类型' : '新增字典类型')
const dataDialogTitle = computed(() => dataForm.id ? '编辑字典数据' : '新增字典数据')

const filteredTypeList = computed(() => {
  if (!typeSearch.value) return typeList.value
  const keyword = typeSearch.value.toLowerCase()
  return typeList.value.filter(item => 
    item.dictName.toLowerCase().includes(keyword) ||
    item.dictType.toLowerCase().includes(keyword)
  )
})

const fetchTypeList = async () => {
  typeLoading.value = true
  try {
    const res = await getDictTypeList({ perPage: 1000 })
    if (res.code === 0) {
      typeList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  } finally {
    typeLoading.value = false
  }
}

const fetchDataList = async () => {
  if (!currentType.value) return
  
  dataLoading.value = true
  try {
    const res = await getDictDataList({ dictType: currentType.value.dictType, perPage: 1000 })
    if (res.code === 0) {
      dataList.value = res.data.items || []
    }
  } catch (e) {
    console.error(e)
  } finally {
    dataLoading.value = false
  }
}

const handleTypeSelect = (row) => {
  currentType.value = row
  fetchDataList()
}

const handleAddType = () => {
  Object.assign(typeForm, { id: null, dictName: '', dictType: '', status: 1, remark: '' })
  typeDialogVisible.value = true
}

const handleEditType = (row) => {
  Object.assign(typeForm, { id: row.id, dictName: row.dictName, dictType: row.dictType, status: row.status, remark: row.remark || '' })
  typeDialogVisible.value = true
}

const submitTypeForm = async () => {
  const valid = await typeFormRef.value.validate()
  if (!valid) return
  
  try {
    if (typeForm.id) {
      await updateDictType(typeForm)
      ElMessage.success('更新成功')
    } else {
      await createDictType(typeForm)
      ElMessage.success('创建成功')
    }
    typeDialogVisible.value = false
    fetchTypeList()
    dictStore.refreshDict()
  } catch (e) {
    console.error(e)
  }
}

const handleAddData = () => {
  Object.assign(dataForm, { id: null, dictType: currentType.value.dictType, dictLabel: '', dictValue: '', dictSort: 0, isDefault: 0, status: 1, remark: '' })
  dataDialogVisible.value = true
}

const handleEditData = (row) => {
  Object.assign(dataForm, { id: row.id, dictType: row.dictType, dictLabel: row.dictLabel, dictValue: row.dictValue, dictSort: row.dictSort, isDefault: row.isDefault, status: row.status, remark: row.remark || '' })
  dataDialogVisible.value = true
}

const handleDeleteData = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该字典数据吗？', '提示', { type: 'warning' })
    await deleteDictData(row.id)
    ElMessage.success('删除成功')
    fetchDataList()
    dictStore.refreshDict()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const submitDataForm = async () => {
  const valid = await dataFormRef.value.validate()
  if (!valid) return
  
  try {
    if (dataForm.id) {
      await updateDictData(dataForm)
      ElMessage.success('更新成功')
    } else {
      await createDictData(dataForm)
      ElMessage.success('创建成功')
    }
    dataDialogVisible.value = false
    fetchDataList()
    dictStore.refreshDict()
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  fetchTypeList()
})
</script>

<style scoped>
.dict-management {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
