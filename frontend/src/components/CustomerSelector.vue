<template>
  <div class="customer-selector">
    <el-form-item :label="label">
      <div class="selector-content">
        <el-radio-group v-model="relationType" @change="handleRelationTypeChange" class="relation-type">
          <el-radio :value="0">不关联客户</el-radio>
          <el-radio :value="1">关联单个客户</el-radio>
          <el-radio :value="2">关联多个客户</el-radio>
        </el-radio-group>
        
        <div v-if="relationType > 0" class="customer-select-area">
          <div v-if="relationType === 1" class="single-select">
            <el-select
              v-model="selectedCustomer"
              placeholder="请选择客户"
              filterable
              remote
              :remote-method="searchCustomer"
              :loading="loading"
              @change="handleSingleSelect"
              style="width: 100%">
              <el-option
                v-for="item in customerList"
                :key="item.id"
                :label="item.customerName"
                :value="item.id">
                <div class="customer-option">
                  <span class="customer-name">{{ item.customerName }}</span>
                  <span class="customer-info">{{ item.phone || '-' }} | {{ item.idCard || '-' }}</span>
                </div>
              </el-option>
            </el-select>
          </div>
          
          <div v-if="relationType === 2" class="multi-select">
            <div class="selected-customers">
              <el-tag
                v-for="customer in selectedCustomers"
                :key="customer.id"
                closable
                @close="handleRemoveCustomer(customer)"
                class="customer-tag">
                {{ customer.customerName }}
              </el-tag>
            </div>
            
            <el-input
              v-model="searchKeyword"
              placeholder="输入客户姓名、手机号或身份证号搜索"
              @input="handleSearch"
              clearable
              class="search-input">
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            
            <div class="customer-list">
              <div
                v-for="item in customerList"
                :key="item.id"
                :class="['customer-item', { selected: isSelected(item.id) }]"
                @click="handleToggleCustomer(item)">
                <div class="customer-info-row">
                  <el-checkbox :model-value="isSelected(item.id)" @click.stop />
                  <span class="customer-name">{{ item.customerName }}</span>
                  <span class="customer-phone">{{ item.phone || '-' }}</span>
                  <span class="customer-idcard">{{ item.idCard || '-' }}</span>
                </div>
              </div>
              <el-empty v-if="customerList.length === 0" description="暂无客户数据" :image-size="60" />
            </div>
            
            <el-pagination
              v-model:current-page="pagination.page"
              v-model:page-size="pagination.perPage"
              :total="pagination.total"
              :page-sizes="[10, 20, 50]"
              layout="total, prev, pager, next"
              small
              @current-change="handlePageChange"
              class="pagination"
            />
          </div>
        </div>
      </div>
    </el-form-item>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import request from '@/utils/request'

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => []
  },
  label: {
    type: String,
    default: '关联客户'
  }
})

const emit = defineEmits(['update:modelValue'])

const relationType = ref(0) // 0-不关联, 1-单个, 2-多个
const selectedCustomer = ref(null)
const selectedCustomers = ref([])
const customerList = ref([])
const loading = ref(false)
const searchKeyword = ref('')

const pagination = ref({
  page: 1,
  perPage: 10,
  total: 0
})

const fetchCustomerList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.value.page,
      perPage: pagination.value.perPage,
      keyword: searchKeyword.value
    }
    
    const res = await request({ url: '/case/customer/list', method: 'get', params })
    if (res.code === 0) {
      customerList.value = res.data.list
      pagination.value.total = res.data.total
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const searchCustomer = async (query) => {
  if (!query) {
    customerList.value = []
    return
  }
  
  loading.value = true
  try {
    const res = await request({
      url: '/case/customer/list',
      method: 'get',
      params: { keyword: query, perPage: 20 }
    })
    if (res.code === 0) {
      customerList.value = res.data.list
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.value.page = 1
  fetchCustomerList()
}

const handlePageChange = () => {
  fetchCustomerList()
}

const handleRelationTypeChange = () => {
  selectedCustomer.value = null
  selectedCustomers.value = []
  emitValue()
}

const handleSingleSelect = (value) => {
  if (value) {
    const customer = customerList.value.find(item => item.id === value)
    if (customer) {
      emit('update:modelValue', [customer.id])
    }
  } else {
    emit('update:modelValue', [])
  }
}

const handleToggleCustomer = (customer) => {
  const index = selectedCustomers.value.findIndex(item => item.id === customer.id)
  if (index > -1) {
    selectedCustomers.value.splice(index, 1)
  } else {
    selectedCustomers.value.push(customer)
  }
  emitValue()
}

const handleRemoveCustomer = (customer) => {
  const index = selectedCustomers.value.findIndex(item => item.id === customer.id)
  if (index > -1) {
    selectedCustomers.value.splice(index, 1)
    emitValue()
  }
}

const isSelected = (id) => {
  return selectedCustomers.value.some(item => item.id === id)
}

const emitValue = () => {
  const ids = selectedCustomers.value.map(item => item.id)
  emit('update:modelValue', ids)
}

watch(() => props.modelValue, (newVal) => {
  if (!newVal || newVal.length === 0) {
    relationType.value = 0
    selectedCustomer.value = null
    selectedCustomers.value = []
  } else if (newVal.length === 1) {
    relationType.value = 1
    selectedCustomer.value = newVal[0]
  } else {
    relationType.value = 2
  }
}, { immediate: true })

onMounted(() => {
  if (relationType.value === 2) {
    fetchCustomerList()
  }
})
</script>

<style scoped>
.customer-selector {
  width: 100%;
}

.selector-content {
  width: 100%;
}

.relation-type {
  margin-bottom: 15px;
}

.customer-select-area {
  margin-top: 10px;
}

.single-select {
  width: 100%;
}

.customer-option {
  display: flex;
  flex-direction: column;
}

.customer-name {
  font-size: 14px;
  color: #303133;
}

.customer-info {
  font-size: 12px;
  color: #909399;
  margin-top: 2px;
}

.multi-select {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 15px;
  background: #fafafa;
}

.selected-customers {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 15px;
  min-height: 32px;
}

.customer-tag {
  margin: 0;
}

.search-input {
  margin-bottom: 15px;
}

.customer-list {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  background: #fff;
}

.customer-item {
  padding: 10px 15px;
  border-bottom: 1px solid #ebeef5;
  cursor: pointer;
  transition: background-color 0.3s;
}

.customer-item:hover {
  background-color: #f5f7fa;
}

.customer-item.selected {
  background-color: #ecf5ff;
}

.customer-item:last-child {
  border-bottom: none;
}

.customer-info-row {
  display: flex;
  align-items: center;
  gap: 15px;
}

.customer-name {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
  min-width: 80px;
}

.customer-phone,
.customer-idcard {
  font-size: 13px;
  color: #606266;
}

.pagination {
  margin-top: 15px;
  display: flex;
  justify-content: center;
}
</style>
