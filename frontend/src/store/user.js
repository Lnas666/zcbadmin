import { defineStore } from 'pinia'
import { login, logout, getUserInfo, getUserMenus, sendSmsCode, smsLogin, resetPassword } from '@/api/auth'
import { getToken, setToken, removeToken } from '@/utils/auth'
import log from '@/utils/log'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken() || '',
    userInfo: null,
    roles: [],
    menus: []
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    username: (state) => state.userInfo?.realName || state.userInfo?.userName || '',
    userId: (state) => state.userInfo?.id || null
  },

  actions: {
    async loginAction(loginForm) {
      try {
        const res = await login(loginForm)
        
        if (res.code === 0) {
          if (res.data.need_change_pwd) {
            return { needChangePwd: true, tempToken: res.data.temp_token, msg: res.data.msg }
          }
          
          this.token = res.data.token
          setToken(res.data.token)
          this.userInfo = res.data.user
          return res
        } else {
          throw new Error(res.message || '登录失败')
        }
      } catch (error) {
        throw error
      }
    },

    async getUserInfoAction() {
      if (this.userInfo) {
        return { code: 0, data: { user: this.userInfo, roles: this.roles } }
      }
      try {
        const res = await getUserInfo()
        if (res.code === 0) {
          this.userInfo = res.data.user
          this.roles = res.data.roles || []
        }
        return res
      } catch (error) {
        throw error
      }
    },

    async getUserMenusAction() {
      if (this.menus && this.menus.length > 0) {
        return { code: 0, data: this.menus }
      }
      try {
        const res = await getUserMenus()
        if (res.code === 0) {
          this.menus = res.data || []
        }
        return res
      } catch (error) {
        throw error
      }
    },

    async logoutAction() {
      try {
        await logout()
      } catch (e) {
        log.error('Logout API error:', e)
      } finally {
        this.resetState()
      }
    },

    resetState() {
      this.token = ''
      this.userInfo = null
      this.roles = []
      this.menus = []
      removeToken()
    },

    async sendSmsCode(phone) {
      try {
        const res = await sendSmsCode(phone)
        if (res.code !== 0) {
          throw new Error(res.message || '发送验证码失败')
        }
        return res
      } catch (error) {
        throw error
      }
    },

    async smsLoginAction(data) {
      try {
        const res = await smsLogin(data)
        if (res.code === 0) {
          this.token = res.data.token
          setToken(res.data.token)
          this.userInfo = res.data.user
          return res
        } else {
          throw new Error(res.message || '登录失败')
        }
      } catch (error) {
        throw error
      }
    },

    async resetPassword(data) {
      try {
        const res = await resetPassword(data)
        if (res.code !== 0) {
          throw new Error(res.message || '重置密码失败')
        }
        return res
      } catch (error) {
        throw error
      }
    }
  }
})
