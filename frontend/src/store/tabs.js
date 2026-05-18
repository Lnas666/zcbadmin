import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useTabsStore = defineStore('tabs', () => {
  const tabs = ref([])
  const activeTab = ref('/dashboard')
  
  const currentTab = computed(() => {
    return tabs.value.find(t => t.path === activeTab.value)
  })
  
  const addTab = (tab) => {
    const exists = tabs.value.find(t => t.path === tab.path)
    if (!exists) {
      tabs.value.push({
        path: tab.path,
        title: tab.title,
        closable: tab.closable !== false,
        query: tab.query || {},
        params: tab.params || {}
      })
    } else {
      exists.title = tab.title
      exists.query = tab.query || {}
      exists.params = tab.params || {}
    }
    activeTab.value = tab.path
  }
  
  const removeTab = (path) => {
    const index = tabs.value.findIndex(t => t.path === path)
    if (index > -1 && tabs.value[index].closable) {
      tabs.value.splice(index, 1)
      if (activeTab.value === path) {
        const lastTab = tabs.value[tabs.value.length - 1]
        activeTab.value = lastTab ? lastTab.path : '/case'
      }
    }
    return activeTab.value
  }
  
  const setActiveTab = (path) => {
    if (path) {
      activeTab.value = path
    }
  }
  
  const closeOtherTabs = (path) => {
    tabs.value = tabs.value.filter(t => t.path === path || !t.closable)
    if (!tabs.value.find(t => t.path === activeTab.value)) {
      activeTab.value = path
    }
  }
  
  const closeAllTabs = () => {
    tabs.value = tabs.value.filter(t => !t.closable)
    activeTab.value = '/case'
    return activeTab.value
  }
  
  const updateTabTitle = (path, title) => {
    const tab = tabs.value.find(t => t.path === path)
    if (tab) {
      tab.title = title
    }
  }
  
  const updateTab = (path, updates) => {
    const tab = tabs.value.find(t => t.path === path)
    if (tab) {
      Object.assign(tab, updates)
    }
  }
  
  return {
    tabs,
    activeTab,
    currentTab,
    addTab,
    removeTab,
    setActiveTab,
    closeOtherTabs,
    closeAllTabs,
    updateTabTitle,
    updateTab
  }
})
