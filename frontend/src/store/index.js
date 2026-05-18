import { createPinia } from 'pinia'

export { useUserStore } from './user'
export { useTabsStore } from './tabs'
export { useDictStore } from './dict'

const pinia = createPinia()

export default pinia
