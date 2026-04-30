<template>
  <div class="login-page">
    <!-- Language Switcher -->
    <div class="language-switcher">
      <el-dropdown @command="handleLanguageChange" trigger="click">
        <span class="language-trigger">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <circle cx="12" cy="12" r="10"/>
            <path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
          </svg>
          {{ currentLanguage === 'zh-CN' ? '中文' : 'EN' }}
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="zh-CN" :class="{ 'is-active': currentLanguage === 'zh-CN' }">中文</el-dropdown-item>
            <el-dropdown-item command="en-US" :class="{ 'is-active': currentLanguage === 'en-US' }">English</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>

    <!-- Left Panel - Brand Showcase -->
    <div class="brand-panel">
      <!-- Floating wine particles -->
      <div class="particles">
        <div class="particle" v-for="n in 12" :key="n" :style="particleStyle(n)"></div>
      </div>

      <!-- Wine glass SVG art -->
      <div class="wine-art">
        <svg viewBox="0 0 400 600" class="wine-illustration">
          <defs>
            <linearGradient id="wine-red" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="#8B1A2B"/>
              <stop offset="50%" stop-color="#6B1525"/>
              <stop offset="100%" stop-color="#4A0E1A"/>
            </linearGradient>
            <linearGradient id="glass-highlight" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="rgba(255,255,255,0.15)"/>
              <stop offset="100%" stop-color="rgba(255,255,255,0)"/>
            </linearGradient>
            <linearGradient id="gold-line" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#C9A96E"/>
              <stop offset="100%" stop-color="#8B7340"/>
            </linearGradient>
            <filter id="glow">
              <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
              <feMerge>
                <feMergeNode in="coloredBlur"/>
                <feMergeNode in="SourceGraphic"/>
              </feMerge>
            </filter>
          </defs>

          <!-- Wine glass -->
          <g transform="translate(200,300)" class="glass-group">
            <!-- Glass bowl -->
            <path d="M-60,-120 Q-65,-60 -40,0 Q-20,40 0,50 Q20,40 40,0 Q65,-60 60,-120 Z"
                  fill="none" stroke="rgba(255,255,255,0.2)" stroke-width="1.5"/>
            <!-- Wine liquid -->
            <path d="M-55,-80 Q-58,-50 -35,-5 Q-15,30 0,38 Q15,30 35,-5 Q58,-50 55,-80 Z"
                  fill="url(#wine-red)" opacity="0.9"/>
            <!-- Wine surface reflection -->
            <ellipse cx="0" cy="-80" rx="55" ry="8" fill="rgba(255,255,255,0.08)"/>
            <!-- Glass highlight -->
            <path d="M-40,-110 Q-45,-60 -25,0 Q-15,25 0,35"
                  fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="2"/>
            <!-- Stem -->
            <line x1="0" y1="50" x2="0" y2="140" stroke="rgba(255,255,255,0.15)" stroke-width="2"/>
            <!-- Base -->
            <ellipse cx="0" cy="140" rx="40" ry="8" fill="none" stroke="rgba(255,255,255,0.15)" stroke-width="1.5"/>
            <!-- Base highlight -->
            <ellipse cx="-10" cy="138" rx="20" ry="4" fill="rgba(255,255,255,0.05)"/>
          </g>

          <!-- Decorative grape cluster -->
          <g transform="translate(300,120)" opacity="0.3">
            <circle cx="0" cy="0" r="8" fill="#8B1A2B"/>
            <circle cx="14" cy="5" r="8" fill="#8B1A2B"/>
            <circle cx="7" cy="16" r="8" fill="#8B1A2B"/>
            <circle cx="-5" cy="12" r="7" fill="#6B1525"/>
            <circle cx="18" cy="18" r="7" fill="#6B1525"/>
            <circle cx="10" cy="28" r="6" fill="#4A0E1A"/>
            <path d="M5,-8 Q15,-25 30,-20" fill="none" stroke="#5A7247" stroke-width="1.5"/>
          </g>

          <!-- Decorative line art -->
          <line x1="50" y1="520" x2="350" y2="520" stroke="url(#gold-line)" stroke-width="0.5" opacity="0.4"/>
          <line x1="80" y1="528" x2="320" y2="528" stroke="url(#gold-line)" stroke-width="0.3" opacity="0.3"/>
        </svg>
      </div>

      <!-- Brand text overlay -->
      <div class="brand-text">
        <h1 class="brand-title">
          <span class="title-cn">酒类供应链</span>
          <span class="title-en">LIQUOR SUPPLY CHAIN</span>
        </h1>
        <div class="brand-divider"></div>
        <p class="brand-tagline">{{ $t('system.brandTagline') }}</p>
      </div>

      <!-- Bottom features -->
      <div class="brand-features">
        <div class="feature">
          <div class="feature-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M3 3v18h18"/>
              <path d="M7 16l4-8 4 4 4-6"/>
            </svg>
          </div>
          <span>{{ $t('system.featurePrediction') }}</span>
        </div>
        <div class="feature">
          <div class="feature-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z"/>
              <path d="M3.27 6.96L12 12.01l8.73-5.05M12 22.08V12"/>
            </svg>
          </div>
          <span>{{ $t('system.featureInventory') }}</span>
        </div>
        <div class="feature">
          <div class="feature-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M12 20V10M18 20V4M6 20v-4"/>
            </svg>
          </div>
          <span>{{ $t('system.featureAnalytics') }}</span>
        </div>
      </div>
    </div>

    <!-- Right Panel - Login Form -->
    <div class="form-panel">
      <div class="form-container">
        <!-- Logo mark -->
        <div class="form-logo">
          <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
            <path d="M24 4L28 14V20L34 24V42H14V24L20 20V14L24 4Z"
                  fill="none" stroke="#8B1A2B" stroke-width="1.5"/>
            <rect x="21" y="2" width="6" height="6" rx="1" fill="#C9A96E"/>
            <path d="M17 28L31 28L33 38H15L17 28Z" fill="#8B1A2B" opacity="0.6"/>
          </svg>
        </div>

        <h2 class="form-title">{{ $t('system.loginTitle') || '欢迎回来' }}</h2>
        <p class="form-subtitle">{{ $t('system.loginSubtitle') }}</p>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          class="login-form"
          @keyup.enter="handleLogin"
        >
          <el-form-item prop="username" class="form-item">
            <label class="input-label">{{ $t('system.username') }}</label>
            <el-input
              v-model="form.username"
              :placeholder="$t('system.username')"
              size="large"
              clearable
            >
              <template #prefix>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
              </template>
            </el-input>
          </el-form-item>

          <el-form-item prop="password" class="form-item">
            <label class="input-label">{{ $t('system.password') }}</label>
            <el-input
              v-model="form.password"
              type="password"
              :placeholder="$t('system.password')"
              size="large"
              show-password
            >
              <template #prefix>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                  <path d="M7 11V7a5 5 0 0110 0v4"/>
                </svg>
              </template>
            </el-input>
          </el-form-item>

          <div class="form-options">
            <el-checkbox v-model="rememberMe" class="remember-check">{{ $t('system.rememberMe') }}</el-checkbox>
            <a href="#" class="forgot-link">{{ $t('system.forgotPassword') }}</a>
          </div>

          <el-button
            type="primary"
            size="large"
            :loading="loading"
            class="login-btn"
            @click="handleLogin"
          >
            <span v-if="!loading">{{ $t('system.loginButton') }}</span>
            <span v-else>{{ $t('system.loggingIn') }}</span>
          </el-button>
        </el-form>

        <div class="form-footer">
          <span class="copyright">&copy; 2024 酒类供应链管理系统</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useI18n } from 'vue-i18n'
import authAPI from '@/api/auth'
import { setToken, setUser } from '@/utils/auth'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import { setLanguage, getLanguage } from '@/locales'

const router = useRouter()
const authStore = useAuthStore()
const { t } = useI18n()

const formRef = ref(null)
const loading = ref(false)
const currentLanguage = ref(getLanguage())
const rememberMe = ref(false)

const form = reactive({
  username: '',
  password: ''
})

const rules = computed(() => ({
  username: [
    { required: true, message: t('system.username') + ' ' + t('common.required'), trigger: 'blur' }
  ],
  password: [
    { required: true, message: t('system.password') + ' ' + t('common.required'), trigger: 'blur' }
  ]
}))

const particleStyle = (n) => {
  const hue = n % 2 === 0 ? '350' : '45'
  const size = 3 + Math.random() * 6
  return {
    '--delay': `${n * 0.8}s`,
    '--duration': `${12 + Math.random() * 8}s`,
    '--x-start': `${10 + Math.random() * 80}%`,
    '--y-start': `${60 + Math.random() * 40}%`,
    '--x-end': `${10 + Math.random() * 80}%`,
    '--y-end': `${Math.random() * 30}%`,
    '--size': `${size}px`,
    '--hue': hue,
    '--opacity': `${0.15 + Math.random() * 0.25}`
  }
}

const handleLanguageChange = (lang) => {
  currentLanguage.value = lang
  setLanguage(lang)
}

const handleLogin = async () => {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }

  loading.value = true
  try {
    const response = await authAPI.login(form.username, form.password)
    const { token, user } = response
    setToken(token)
    setUser(user)
    authStore.login({ token, user })
    ElMessage.success(t('common.success'))
    await router.push('/')
  } catch (error) {
    console.error('Login error:', error)
    ElMessage.error(error.message || t('system.loginError'))
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* ============================================
   Luxury Liquor Login Page
   Aesthetic: Editorial Magazine x Wine Brand
   ============================================ */

.login-page {
  display: flex;
  min-height: 100vh;
  background: #0F0A0A;
  font-family: 'DM Sans', 'Noto Serif SC', sans-serif;
  overflow: hidden;
}

/* === Left Brand Panel === */
.brand-panel {
  flex: 1;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background:
    radial-gradient(ellipse at 30% 20%, rgba(139, 26, 43, 0.15) 0%, transparent 60%),
    radial-gradient(ellipse at 70% 80%, rgba(139, 26, 43, 0.1) 0%, transparent 50%),
    linear-gradient(160deg, #0F0A0A 0%, #1A0E12 40%, #12090C 100%);
  overflow: hidden;
  padding: 60px;
}

/* Floating particles */
.particles {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.particle {
  position: absolute;
  width: var(--size);
  height: var(--size);
  left: var(--x-start);
  top: var(--y-start);
  background: radial-gradient(circle,
    hsla(var(--hue), 60%, 40%, var(--opacity)),
    hsla(var(--hue), 60%, 30%, 0)
  );
  border-radius: 50%;
  animation: float var(--duration) ease-in-out var(--delay) infinite;
  filter: blur(1px);
}

@keyframes float {
  0%, 100% {
    transform: translate(0, 0) scale(1);
    opacity: var(--opacity);
  }
  25% {
    transform: translate(calc(var(--x-end) - var(--x-start)), calc(var(--y-end) - var(--y-start))) scale(1.2);
    opacity: calc(var(--opacity) * 1.5);
  }
  50% {
    transform: translate(calc((var(--x-end) - var(--x-start)) * 0.5), calc((var(--y-end) - var(--y-start)) * 1.2)) scale(0.8);
    opacity: var(--opacity);
  }
  75% {
    transform: translate(calc((var(--x-end) - var(--x-start)) * -0.3), calc((var(--y-end) - var(--y-start)) * 0.6)) scale(1.1);
    opacity: calc(var(--opacity) * 0.8);
  }
}

/* Wine glass illustration */
.wine-art {
  position: relative;
  z-index: 1;
  margin-bottom: 40px;
  animation: fadeInUp 1s ease-out 0.3s both;
}

.wine-illustration {
  width: 200px;
  height: 300px;
  filter: drop-shadow(0 0 40px rgba(139, 26, 43, 0.3));
}

.glass-group {
  animation: glassSway 8s ease-in-out infinite;
  transform-origin: center bottom;
}

@keyframes glassSway {
  0%, 100% { transform: translate(200px, 300px) rotate(0deg); }
  50% { transform: translate(200px, 300px) rotate(1.5deg); }
}

/* Brand text */
.brand-text {
  text-align: center;
  z-index: 1;
  animation: fadeInUp 1s ease-out 0.5s both;
}

.brand-title {
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.title-cn {
  font-family: 'Noto Serif SC', serif;
  font-size: 42px;
  font-weight: 700;
  background: linear-gradient(135deg, #E8D5B0 0%, #C9A96E 40%, #A68B4B 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 6px;
  line-height: 1.2;
}

.title-en {
  font-family: 'Cormorant Garamond', serif;
  font-size: 13px;
  font-weight: 400;
  letter-spacing: 8px;
  color: rgba(201, 169, 110, 0.5);
  text-transform: uppercase;
}

.brand-divider {
  width: 60px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #C9A96E, transparent);
  margin: 24px auto;
}

.brand-tagline {
  font-family: 'Noto Serif SC', serif;
  font-size: 14px;
  font-weight: 300;
  color: rgba(200, 180, 160, 0.6);
  letter-spacing: 4px;
  margin: 0;
}

/* Bottom features */
.brand-features {
  position: absolute;
  bottom: 40px;
  display: flex;
  gap: 48px;
  z-index: 1;
  animation: fadeInUp 1s ease-out 0.7s both;
}

.feature {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  opacity: 0.5;
  transition: all 0.4s ease;
  cursor: default;
}

.feature:hover {
  opacity: 1;
  transform: translateY(-4px);
}

.feature-icon {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(201, 169, 110, 0.2);
  border-radius: 12px;
  color: #C9A96E;
  transition: all 0.3s ease;
}

.feature:hover .feature-icon {
  border-color: rgba(201, 169, 110, 0.5);
  background: rgba(201, 169, 110, 0.05);
  box-shadow: 0 4px 20px rgba(201, 169, 110, 0.1);
}

.feature span {
  font-size: 12px;
  font-weight: 500;
  color: rgba(200, 180, 160, 0.6);
  letter-spacing: 1px;
}

/* === Right Form Panel === */
.form-panel {
  width: 480px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0F0A0A;
  position: relative;
  border-left: 1px solid rgba(201, 169, 110, 0.08);
}

.form-panel::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 1px;
  height: 100%;
  background: linear-gradient(to bottom, transparent, rgba(201, 169, 110, 0.15), transparent);
}

.form-container {
  width: 100%;
  max-width: 360px;
  padding: 40px;
  animation: fadeInRight 0.8s ease-out 0.4s both;
}

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes fadeInRight {
  from { opacity: 0; transform: translateX(20px); }
  to { opacity: 1; transform: translateX(0); }
}

/* Form logo */
.form-logo {
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 32px;
  opacity: 0.8;
}

/* Form title */
.form-title {
  font-family: 'Noto Serif SC', serif;
  font-size: 28px;
  font-weight: 600;
  color: #E8E0D6;
  margin: 0 0 8px 0;
  letter-spacing: 2px;
}

.form-subtitle {
  font-size: 14px;
  color: rgba(200, 180, 160, 0.4);
  margin: 0 0 40px 0;
  letter-spacing: 0.5px;
}

/* Form items */
.login-form {
  margin: 0;
}

.form-item {
  margin-bottom: 24px;
}

.input-label {
  display: block;
  font-size: 12px;
  font-weight: 500;
  color: rgba(200, 180, 160, 0.5);
  letter-spacing: 1px;
  text-transform: uppercase;
  margin-bottom: 8px;
}

:deep(.el-input__wrapper) {
  background: rgba(255, 255, 255, 0.03) !important;
  box-shadow: 0 0 0 1px rgba(201, 169, 110, 0.12) !important;
  border-radius: 12px !important;
  padding: 4px 16px;
  transition: all 0.3s ease;
  height: 48px;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px rgba(201, 169, 110, 0.25) !important;
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px rgba(201, 169, 110, 0.4), 0 0 20px rgba(201, 169, 110, 0.05) !important;
}

:deep(.el-input__inner) {
  color: #E8E0D6;
  font-size: 15px;
  font-family: 'DM Sans', sans-serif;
}

:deep(.el-input__inner::placeholder) {
  color: rgba(200, 180, 160, 0.25);
}

:deep(.el-input__prefix) {
  color: rgba(200, 180, 160, 0.35);
  margin-right: 8px;
}

:deep(.el-input__prefix svg) {
  stroke: rgba(200, 180, 160, 0.35);
}

:deep(.el-input.is-focus .el-input__prefix) {
  color: #C9A96E;
}

:deep(.el-input.is-focus .el-input__prefix svg) {
  stroke: #C9A96E;
}

:deep(.el-input__suffix) {
  color: rgba(200, 180, 160, 0.35);
}

/* Form options */
.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
}

:deep(.el-checkbox__label) {
  color: rgba(200, 180, 160, 0.4);
  font-size: 13px;
}

:deep(.el-checkbox__inner) {
  background: transparent;
  border-color: rgba(201, 169, 110, 0.2);
  border-radius: 4px;
}

:deep(.el-checkbox__input.is-checked .el-checkbox__inner) {
  background-color: #8B1A2B;
  border-color: #8B1A2B;
}

.forgot-link {
  font-size: 13px;
  color: rgba(201, 169, 110, 0.5);
  text-decoration: none;
  transition: color 0.3s ease;
}

.forgot-link:hover {
  color: #C9A96E;
}

/* Login button */
.login-btn {
  width: 100%;
  height: 52px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 3px;
  background: linear-gradient(135deg, #8B1A2B 0%, #6B1525 100%);
  border: 1px solid rgba(201, 169, 110, 0.15);
  border-radius: 12px;
  color: #E8D5B0;
  position: relative;
  overflow: hidden;
  transition: all 0.4s ease;
  margin-top: 0;
}

.login-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(201, 169, 110, 0.1), transparent);
  transition: left 0.6s ease;
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(139, 26, 43, 0.4), 0 0 40px rgba(139, 26, 43, 0.15);
  border-color: rgba(201, 169, 110, 0.3);
  background: linear-gradient(135deg, #9B2A3B 0%, #7B2535 100%);
}

.login-btn:hover::before {
  left: 100%;
}

.login-btn:active {
  transform: translateY(0);
}

/* Form footer */
.form-footer {
  text-align: center;
  margin-top: 48px;
  padding-top: 24px;
  border-top: 1px solid rgba(201, 169, 110, 0.06);
}

.copyright {
  font-size: 11px;
  color: rgba(200, 180, 160, 0.2);
  letter-spacing: 1px;
}

/* === Language Switcher === */
.language-switcher {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 100;
}

.language-trigger {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(201, 169, 110, 0.12);
  border-radius: 20px;
  color: rgba(201, 169, 110, 0.5);
  cursor: pointer;
  font-size: 13px;
  transition: all 0.3s ease;
}

.language-trigger:hover {
  background: rgba(201, 169, 110, 0.05);
  border-color: rgba(201, 169, 110, 0.25);
  color: #C9A96E;
}

/* === Responsive === */
@media (max-width: 1024px) {
  .brand-panel {
    display: none;
  }

  .form-panel {
    width: 100%;
    border-left: none;
  }

  .form-panel::before {
    display: none;
  }

  .login-page {
    justify-content: center;
  }

  .form-container {
    max-width: 400px;
  }
}

@media (max-width: 480px) {
  .form-container {
    padding: 24px;
  }

  .form-title {
    font-size: 24px;
  }

  .form-logo {
    display: none;
  }
}

/* === Dropdown Styles === */
:deep(.el-dropdown-menu) {
  background: rgba(20, 15, 15, 0.95);
  border: 1px solid rgba(201, 169, 110, 0.15);
  border-radius: 8px;
  backdrop-filter: blur(20px);
}

:deep(.el-dropdown-menu__item) {
  color: rgba(200, 180, 160, 0.6);
  font-size: 13px;
}

:deep(.el-dropdown-menu__item:hover) {
  background: rgba(201, 169, 110, 0.08);
  color: #C9A96E;
}

:deep(.el-dropdown-menu__item.is-active) {
  color: #C9A96E;
  font-weight: 600;
}
</style>
