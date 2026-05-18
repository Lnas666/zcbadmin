import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getAllDict } from '@/api/dict'

export const useDictStore = defineStore('dict', () => {
  const dictData = ref({})
  const loaded = ref(false)
  const loading = ref(false)

  const loadDict = async (force = false) => {
    if (loaded.value && !force) return
    if (loading.value) return
    
    loading.value = true
    try {
      const res = await getAllDict()
      if (res.code === 0) {
        const data = res.data || {}
        dictData.value = data
        loaded.value = true
      }
    } catch (e) {
      console.error('加载字典失败:', e)
    } finally {
      loading.value = false
    }
  }

  const getDictOptions = (dictType) => {
    const items = dictData.value[dictType] || []
    return items
      .filter(item => item.status === 1 && item.dictValue !== null && item.dictValue !== undefined)
      .sort((a, b) => a.dictSort - b.dictSort)
      .map(item => ({
        label: item.dictLabel,
        value: item.dictValue
      }))
  }

  const refreshDict = async () => {
    await loadDict(true)
  }

  return {
    dictData,
    loaded,
    loading,
    loadDict,
    getDictOptions,
    refreshDict
  }
})
