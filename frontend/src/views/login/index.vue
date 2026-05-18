<template>
  <div class="login-container">
    <div class="tech-bg">
      <div class="grid-lines"></div>
      <div class="floating-particles">
        <div v-for="i in 30" :key="i" class="particle" :style="getParticleStyle(i)"></div>
      </div>
      <div class="glow-orb orb-1"></div>
      <div class="glow-orb orb-2"></div>
    </div>
    
    <div class="brand-section">
      <div class="brand-content">
        <div class="logo-icon">
          <svg viewBox="0 0 40 40" fill="none">
            <rect x="2" y="2" width="36" height="36" rx="8" stroke="currentColor" stroke-width="2"/>
            <path d="M12 20L18 26L28 14" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <h1>案件管理系统</h1>
        <p class="subtitle">CASE MANAGEMENT SYSTEM</p>
        
        <div class="tech-features">
          <div class="feature-item">
            <div class="feature-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 6v6l4 2"/>
              </svg>
            </div>
            <div class="feature-text">
              <span class="feature-title">智能追踪</span>
              <span class="feature-desc">实时案件状态监控</span>
            </div>
          </div>
          <div class="feature-item">
            <div class="feature-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                <circle cx="9" cy="7" r="4"/>
                <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
              </svg>
            </div>
            <div class="feature-text">
              <span class="feature-title">团队协作</span>
              <span class="feature-desc">高效多人协同办公</span>
            </div>
          </div>
          <div class="feature-item">
            <div class="feature-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                <path d="M2 17l10 5 10-5"/>
                <path d="M2 12l10 5 10-5"/>
              </svg>
            </div>
            <div class="feature-text">
              <span class="feature-title">数据分析</span>
              <span class="feature-desc">可视化报表统计</span>
            </div>
          </div>
        </div>
        
        <div class="stats-row">
          <div class="stat-box">
            <span class="stat-value">{{ animatedStats.cases.toLocaleString() }}</span>
            <span class="stat-label">案件处理</span>
          </div>
          <div class="stat-box">
            <span class="stat-value">{{ animatedStats.users.toLocaleString() }}</span>
            <span class="stat-label">活跃用户</span>
          </div>
          <div class="stat-box">
            <span class="stat-value">{{ animatedStats.rate }}%</span>
            <span class="stat-label">完成率</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="login-section">
      <div class="login-box">
        <div class="login-header">
          <div class="header-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>
              <polyline points="10 17 15 12 10 7"/>
              <line x1="15" y1="12" x2="3" y2="12"/>
            </svg>
          </div>
          <div class="header-text">
            <h2>账号登录</h2>
            <p>请输入账号信息</p>
          </div>
        </div>
        
        <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" class="login-form" @submit.prevent>
          <el-form-item prop="username">
            <div class="input-group" :class="{ focus: focusedField === 'username' }">
              <div class="input-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
              </div>
              <input v-model="loginForm.username" type="text" placeholder="用户名" autocomplete="username"
                @focus="focusedField = 'username'" @blur="focusedField = ''" @keyup.enter="handleLogin" />
            </div>
          </el-form-item>
          
          <el-form-item prop="password">
            <div class="input-group" :class="{ focus: focusedField === 'password' }">
              <div class="input-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                  <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                </svg>
              </div>
              <input v-model="loginForm.password" :type="showPassword ? 'text' : 'password'" placeholder="密码" autocomplete="current-password"
                @focus="focusedField = 'password'" @blur="focusedField = ''" @keyup.enter="handleLogin" />
              <div class="input-action" @click="showPassword = !showPassword">
                <svg v-if="showPassword" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                  <circle cx="12" cy="12" r="3"/>
                </svg>
                <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.96 9.96 0 0 1 12 4c7 0 11 8 11 8a18.45 18.45 0 0 1-5.06 5.94M1 1l22 22"/>
                </svg>
              </div>
            </div>
          </el-form-item>
          
          <div class="form-extras">
            <label class="remember-check">
              <input type="checkbox" v-model="rememberMe" />
              <span class="checkbox-mark"></span>
              <span>记住密码</span>
            </label>
            <a href="javascript:;" class="forgot-pwd" @click="showForgotPassword = true">忘记密码</a>
          </div>
          
          <el-form-item>
            <button type="button" class="submit-btn" :disabled="loading" @click="handleLogin">
              <span v-if="loading" class="loading-spinner"></span>
              <span>{{ loading ? '登录中' : '登 录' }}</span>
              <svg v-if="!loading" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M5 12h14M12 5l7 7-7 7"/>
              </svg>
            </button>
          </el-form-item>
        </el-form>
        
        <div class="login-footer">
          <div class="social-btns">
            <span class="social-label">其他方式</span>
            <button class="social-btn" title="企业微信">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.79-1.43 5.25-3.6 6.68z"/>
              </svg>
            </button>
            <button class="social-btn" title="钉钉">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 13.34c-.34.6-1.13.78-1.73.44l-2.41-1.39v2.77c0 .69-.56 1.25-1.25 1.25s-1.25-.56-1.25-1.25v-2.77l-2.41 1.39c-.6.34-1.39.16-1.73-.44-.34-.6-.16-1.39.44-1.73l2.41-1.39-2.41-1.39c-.6-.34-.78-1.13-.44-1.73.34-.6 1.13-.78 1.73-.44l2.41 1.39V7.5c0-.69.56-1.25 1.25-1.25s1.25.56 1.25 1.25v2.77l2.41-1.39c.6-.34 1.39-.16 1.73.44.34.6.16 1.39-.44 1.73l-2.41 1.39 2.41 1.39c.6.34.78 1.13.44 1.73z"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <el-dialog v-model="showForgotPassword" title="找回密码" width="420px" :close-on-click-modal="false" class="forgot-dialog">
      <el-form ref="forgotFormRef" :model="forgotForm" :rules="forgotRules" label-position="top">
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="forgotForm.phone" placeholder="请输入绑定的手机号" maxlength="11" />
        </el-form-item>
        <el-form-item label="验证码" prop="code">
          <div class="code-input">
            <el-input v-model="forgotForm.code" placeholder="请输入验证码" maxlength="6" />
            <el-button type="primary" :disabled="forgotCountdown > 0" @click="sendForgotCode">
              {{ forgotCountdown > 0 ? `${forgotCountdown}s` : '获取验证码' }}
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="forgotForm.newPassword" type="password" placeholder="请设置新密码" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForgotPassword = false">取消</el-button>
        <el-button type="primary" @click="handleResetPassword">重置密码</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showChangePassword" title="修改密码" width="400px" :close-on-click-modal="false">
      <el-form ref="changePwdFormRef" :model="changePwdForm" :rules="changePwdRules" label-width="80px">
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="changePwdForm.newPassword" type="password" placeholder="请输入新密码" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="changePwdForm.confirmPassword" type="password" placeholder="请再次输入新密码" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showChangePassword = false">取消</el-button>
        <el-button type="primary" @click="handleChangePassword">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store'
import { forceChangePassword } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const loginFormRef = ref()
const changePwdFormRef = ref()
const forgotFormRef = ref()
const loading = ref(false)
const showChangePassword = ref(false)
const showForgotPassword = ref(false)
const tempToken = ref('')
const focusedField = ref('')
const showPassword = ref(false)
const rememberMe = ref(false)

const forgotCountdown = ref(0)
let forgotTimer = null

const animatedStats = reactive({ cases: 0, users: 0, rate: 0 })

const loginForm = reactive({ username: '', password: '' })
const forgotForm = reactive({ phone: '', code: '', newPassword: '' })

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const forgotRules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  code: [{ required: true, message: '请输入验证码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const changePwdForm = reactive({ newPassword: '', confirmPassword: '' })

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== changePwdForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const changePwdRules = {
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 8, message: '密码长度不能少于8位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const getParticleStyle = (index) => {
  const size = Math.random() * 3 + 1
  const x = Math.random() * 100
  const y = Math.random() * 100
  const duration = Math.random() * 15 + 10
  const delay = Math.random() * 5
  return {
    width: `${size}px`,
    height: `${size}px`,
    left: `${x}%`,
    top: `${y}%`,
    animationDuration: `${duration}s`,
    animationDelay: `${delay}s`
  }
}

const animateStats = () => {
  const targets = { cases: 12847, users: 3256, rate: 98 }
  const duration = 2000
  const startTime = Date.now()
  const animate = () => {
    const elapsed = Date.now() - startTime
    const progress = Math.min(elapsed / duration, 1)
    const easeOut = 1 - Math.pow(1 - progress, 3)
    animatedStats.cases = Math.floor(targets.cases * easeOut)
    animatedStats.users = Math.floor(targets.users * easeOut)
    animatedStats.rate = Math.floor(targets.rate * easeOut)
    if (progress < 1) requestAnimationFrame(animate)
  }
  animate()
}

const handleLogin = async () => {
  const valid = await loginFormRef.value.validate().catch(() => false)
  if (!valid) return
  
  loading.value = true
  try {
    if (rememberMe.value) {
      localStorage.setItem('rememberedUsername', loginForm.username)
      localStorage.setItem('rememberMe', 'true')
    } else {
      localStorage.removeItem('rememberedUsername')
      localStorage.removeItem('rememberMe')
    }
    
    const res = await userStore.loginAction(loginForm)
    if (res.needChangePwd) {
      tempToken.value = res.tempToken
      showChangePassword.value = true
      loading.value = false
      ElMessage.warning(res.msg || '请修改初始密码')
    } else if (res.data && res.data.need_change_pwd) {
      tempToken.value = res.data.temp_token
      showChangePassword.value = true
      loading.value = false
      ElMessage.warning(res.data.msg || '请修改初始密码')
    } else {
      ElMessage.success('登录成功')
      router.push('/')
    }
  } catch (error) {
    loading.value = false
  }
}

const sendForgotCode = async () => {
  if (!forgotForm.phone) {
    ElMessage.warning('请输入手机号')
    return
  }
  if (!/^1[3-9]\d{9}$/.test(forgotForm.phone)) {
    ElMessage.warning('手机号格式不正确')
    return
  }
  try {
    await userStore.sendSmsCode(forgotForm.phone)
    ElMessage.success('验证码已发送')
    forgotCountdown.value = 60
    forgotTimer = setInterval(() => {
      forgotCountdown.value--
      if (forgotCountdown.value <= 0) clearInterval(forgotTimer)
    }, 1000)
  } catch (error) {
    console.error(error)
  }
}

const handleResetPassword = async () => {
  const valid = await forgotFormRef.value.validate().catch(() => false)
  if (!valid) return
  try {
    ElMessage.success('密码重置成功')
    showForgotPassword.value = false
    forgotForm.phone = ''
    forgotForm.code = ''
    forgotForm.newPassword = ''
  } catch (error) {
    console.error(error)
  }
}

const handleChangePassword = async () => {
  const valid = await changePwdFormRef.value.validate().catch(() => false)
  if (!valid) return
  try {
    await forceChangePassword({
      temp_token: tempToken.value,
      new_password: changePwdForm.newPassword,
      confirm_password: changePwdForm.confirmPassword
    })
    ElMessage.success('密码修改成功，请重新登录')
    showChangePassword.value = false
    loginForm.password = ''
    changePwdForm.newPassword = ''
    changePwdForm.confirmPassword = ''
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  animateStats()
  const remembered = localStorage.getItem('rememberMe')
  if (remembered === 'true') {
    const savedUsername = localStorage.getItem('rememberedUsername')
    if (savedUsername) {
      loginForm.username = savedUsername
      rememberMe.value = true
    }
  }
})

onUnmounted(() => {
  if (forgotTimer) clearInterval(forgotTimer)
})
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  background: linear-gradient(135deg, #0a1628 0%, #1e3a5f 50%, #0f2744 100%);
  position: relative;
  overflow: hidden;
}

.tech-bg {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
}

.grid-lines {
  position: absolute;
  inset: 0;
  background-image: 
    linear-gradient(rgba(30, 58, 95, 0.2) 1px, transparent 1px),
    linear-gradient(90deg, rgba(30, 58, 95, 0.2) 1px, transparent 1px);
  background-size: 50px 50px;
  animation: gridMove 25s linear infinite;
}

@keyframes gridMove {
  0% { transform: translate(0, 0); }
  100% { transform: translate(50px, 50px); }
}

.floating-particles {
  position: absolute;
  inset: 0;
}

.particle {
  position: absolute;
  background: rgba(100, 180, 255, 0.5);
  border-radius: 50%;
  animation: float 18s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0) scale(1); opacity: 0.4; }
  50% { transform: translateY(-40px) scale(1.3); opacity: 0.8; }
}

.glow-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  animation: pulse 10s ease-in-out infinite;
}

.orb-1 {
  width: 500px;
  height: 500px;
  background: rgba(30, 58, 95, 0.4);
  top: -150px;
  left: -150px;
}

.orb-2 {
  width: 400px;
  height: 400px;
  background: rgba(45, 90, 138, 0.3);
  bottom: -100px;
  right: -100px;
  animation-delay: 5s;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 0.4; }
  50% { transform: scale(1.15); opacity: 0.7; }
}

.brand-section {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px;
  position: relative;
  z-index: 1;
}

.brand-content {
  max-width: 420px;
}

.logo-icon {
  width: 72px;
  height: 72px;
  background: rgba(255, 255, 255, 0.08);
  border: 2px solid rgba(255, 255, 255, 0.15);
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24px;
  color: #fff;
}

.logo-icon svg {
  width: 40px;
  height: 40px;
}

.brand-content h1 {
  margin: 0 0 8px;
  font-size: 32px;
  font-weight: 600;
  color: #fff;
  letter-spacing: 3px;
}

.brand-content .subtitle {
  margin: 0 0 48px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
  letter-spacing: 4px;
}

.tech-features {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 48px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 16px;
}

.feature-icon {
  width: 44px;
  height: 44px;
  background: rgba(100, 180, 255, 0.1);
  border: 1px solid rgba(100, 180, 255, 0.2);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64b4ff;
}

.feature-icon svg {
  width: 22px;
  height: 22px;
}

.feature-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.feature-title {
  font-size: 15px;
  font-weight: 500;
  color: #fff;
}

.feature-desc {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.5);
}

.stats-row {
  display: flex;
  gap: 24px;
}

.stat-box {
  flex: 1;
  text-align: left;
}

.stat-value {
  display: block;
  font-size: 28px;
  font-weight: 600;
  color: #64b4ff;
  letter-spacing: 1px;
}

.stat-label {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.4);
  margin-top: 4px;
}

.login-section {
  width: 30%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 30px;
  position: relative;
  z-index: 10;
}

.login-box {
  width: 100%;
  max-width: 380px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 4px;
  padding: 28px 32px;
}

.login-header {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.header-icon {
  width: 40px;
  height: 40px;
  background: rgba(100, 180, 255, 0.1);
  border: 1px solid rgba(100, 180, 255, 0.2);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64b4ff;
}

.header-icon svg {
  width: 20px;
  height: 20px;
}

.header-text h2 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #fff;
  letter-spacing: 1px;
}

.header-text p {
  margin: 4px 0 0;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
}

.login-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.input-group {
  position: relative;
  display: flex;
  align-items: center;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  padding: 0 12px;
  height: 42px;
  transition: all 0.2s;
}

.input-group:hover {
  border-color: rgba(255, 255, 255, 0.2);
}

.input-group.focus {
  border-color: rgba(100, 180, 255, 0.5);
  background: rgba(255, 255, 255, 0.08);
}

.input-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  color: rgba(255, 255, 255, 0.3);
  margin-right: 10px;
}

.input-group.focus .input-icon {
  color: #64b4ff;
}

.input-icon svg {
  width: 16px;
  height: 16px;
}

.input-group input {
  flex: 1;
  height: 100%;
  background: transparent;
  border: none;
  outline: none;
  font-size: 14px;
  color: #fff;
}

.input-group input::placeholder {
  color: rgba(255, 255, 255, 0.3);
}

.input-action {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.3);
}

.input-action:hover {
  color: rgba(255, 255, 255, 0.6);
}

.input-action svg {
  width: 16px;
  height: 16px;
}

.form-extras {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.remember-check {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.remember-check input {
  display: none;
}

.checkbox-mark {
  width: 12px;
  height: 12px;
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 2px;
  position: relative;
}

.remember-check input:checked + .checkbox-mark {
  background: #64b4ff;
  border-color: #64b4ff;
}

.remember-check input:checked + .checkbox-mark::after {
  content: '';
  position: absolute;
  left: 3px;
  top: 0;
  width: 4px;
  height: 7px;
  border: solid #fff;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}

.forgot-pwd {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  text-decoration: none;
}

.forgot-pwd:hover {
  color: #64b4ff;
}

.submit-btn {
  width: 100%;
  height: 42px;
  border-radius: 2px;
  font-size: 14px;
  font-weight: 500;
  background: #1e3a5f;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #fff;
  letter-spacing: 2px;
  transition: all 0.2s;
}

.submit-btn:hover {
  background: #2d5a8a;
}

.submit-btn:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.submit-btn svg {
  width: 16px;
  height: 16px;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.2);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.login-footer {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}

.social-btns {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.social-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.3);
}

.social-btn {
  width: 32px;
  height: 32px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.5);
}

.social-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.social-btn svg {
  width: 16px;
  height: 16px;
}

.code-input {
  display: flex;
  gap: 12px;
}

.code-input :deep(.el-input) {
  flex: 1;
}

.code-input :deep(.el-button) {
  width: 120px;
}

@media (max-width: 1100px) {
  .brand-section {
    display: none;
  }
  
  .login-section {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .login-section {
    padding: 24px;
  }
  
  .login-box {
    padding: 24px;
  }
}
</style>
