<template>
  <div class="login-shell h-screen w-full flex overflow-hidden font-sans">
    <div class="login-brand flex-1 hidden md:flex flex-col items-center justify-center relative">
      <div class="login-brand__orb login-brand__orb--large"></div>
      <div class="login-brand__orb login-brand__orb--small"></div>

      <div class="z-10 flex flex-col items-center text-center px-8">
        <div class="login-brand__icon">
          <img
            v-if="systemSetting.system_logo_url"
            :src="getResourceUrl(systemSetting.system_logo_url)"
            alt="系统 Logo"
            class="login-brand__logo-image"
          />
          <svg v-else class="w-9 h-9" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3l7 4v5c0 4.97-3.058 7.976-7 9-3.942-1.024-7-4.03-7-9V7l7-4z"></path>
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.5 12.5l1.8 1.8 3.7-4.1"></path>
          </svg>
        </div>

        <h2 class="text-[30px] font-bold text-white mb-4 tracking-wide">欢迎使用{{ systemSetting.system_name || '农产品溯源系统' }}</h2>
        <p class="login-brand__desc">{{ systemSetting.system_subtitle || '把商品建档、扫码流转、审核审批都收进一个更清楚的后台入口。' }}</p>
      </div>
    </div>

    <div class="login-panel w-full md:w-[420px] lg:w-[480px] flex flex-col justify-center px-10 sm:px-14 relative z-20">
      <div class="flex flex-col items-center mb-6 w-full">
        <div class="login-panel__logo w-16 h-16 rounded-full flex items-center justify-center mb-4">
          <img
            v-if="systemSetting.system_logo_url"
            :src="getResourceUrl(systemSetting.system_logo_url)"
            alt="系统 Logo"
            class="login-panel__logo-image"
          />
          <svg v-else class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path>
          </svg>
        </div>
        <h1 class="text-xl font-bold text-slate-800">{{ systemSetting.system_name || '农产品溯源系统' }}</h1>

        <div class="flex items-center w-full mt-10 mb-2">
          <div class="flex-1 h-px bg-slate-100"></div>
          <span class="px-4 text-xs text-slate-400">账号登录</span>
          <div class="flex-1 h-px bg-slate-100"></div>
        </div>
      </div>

      <!-- 表单区域 -->
      <el-form :model="form" @submit.prevent class="w-full mt-4">
        <el-form-item class="mb-5">
          <el-input 
            v-model="form.username" 
            placeholder="请输入账号" 
            size="large"
            autocomplete="username"
            class="!h-12 text-md custom-input"
          >
            <template #prefix>
              <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
              </svg>
            </template>
          </el-input>
        </el-form-item>
        
        <el-form-item class="mb-8">
          <el-input 
            v-model="form.password" 
            type="password" 
            placeholder="请输入密码" 
            size="large"
            autocomplete="current-password"
            show-password
            class="!h-12 text-md custom-input"
          >
            <template #prefix>
              <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path>
              </svg>
            </template>
          </el-input>
        </el-form-item>

        <el-form-item>
          <el-button 
            type="primary" 
            class="login-submit w-full !h-12 !text-base !font-medium !rounded-md !border-none transition-colors" 
            :loading="loading" 
            @click="onSubmit"
          >
            登 录
          </el-button>
        </el-form-item>
      </el-form>

      <div class="flex justify-between items-center mt-2 text-xs text-gray-400">
        <a href="#" class="hover:text-[#39a77c] transition-colors">忘记密码？</a>
        <div>
          还没有账号？<router-link to="/register" class="text-[#39a77c] hover:underline">立即注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { API_BASE_URL, getResourceUrl } from '@/config'

const router = useRouter()

const form = reactive({
  username: '',
  password: '',
})

const loading = ref(false)
const systemSetting = ref({
  system_name: '农产品溯源系统',
  system_subtitle: '',
  system_logo_url: '',
})

async function loadPublicSystemSetting() {
  try {
    const res = await axios.get(`${API_BASE_URL}/api/admin/system-settings/public`)
    systemSetting.value = {
      system_name: res.data.system_name || '农产品溯源系统',
      system_subtitle: res.data.system_subtitle || '',
      system_logo_url: res.data.system_logo_url || '',
    }
    document.title = systemSetting.value.system_name || '农产品溯源系统'
  } catch (_error) {
    document.title = '农产品溯源系统'
  }
}

async function onSubmit() {
  if (!form.username || !form.password) {
    ElMessage.warning('请输入账号和密码')
    return
  }
  loading.value = true
  try {
    const params = new URLSearchParams()
    params.append('username', form.username)
    params.append('password', form.password)
    params.append('grant_type', 'password')

    const res = await axios.post('/api/auth/token', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })

    const token = res.data.access_token as string
    if (!token) {
      throw new Error('未获取到访问令牌')
    }
    localStorage.setItem('admin_token', token)
    ElMessage.success('登录成功')
    
    // 获取用户信息并根据角色跳转
    const userRes = await axios.get('/api/auth/me', {
      headers: { Authorization: `Bearer ${token}` }
    })
    const userRole = userRes.data.role
    
    if (userRole === 'super_admin' || userRole === 'admin') {
      router.replace({ path: '/admin/products' })
      return
    }

    localStorage.removeItem('admin_token')
    ElMessage.warning('非管理员请使用 uniapp 端登录')
    router.replace({ path: '/mobile-access' })
  } catch (e: any) {
    console.error(e)
    ElMessage.error(e?.response?.data?.detail || e?.message || '登录失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadPublicSystemSetting()
})
</script>

<style scoped>
:root {
  color-scheme: light;
}

.login-shell {
  background: linear-gradient(135deg, #f5fbf7 0%, #fbfdfb 100%);
}

.login-brand {
  background:
    radial-gradient(circle at 20% 18%, rgba(255, 255, 255, 0.18), transparent 28%),
    linear-gradient(135deg, #2b8a66 0%, #39a77c 55%, #88d4b4 100%);
}

.login-brand__orb {
  position: absolute;
  border-radius: 9999px;
  background: rgba(255, 255, 255, 0.12);
  pointer-events: none;
}

.login-brand__orb--large {
  top: -120px;
  left: -40px;
  width: 360px;
  height: 360px;
}

.login-brand__orb--small {
  right: 52px;
  bottom: 42px;
  width: 220px;
  height: 220px;
}

.login-brand__icon {
  width: 156px;
  height: 156px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 32px;
  padding: 14px;
  border-radius: 999px;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.16);
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.14),
    0 18px 36px rgba(28, 85, 54, 0.16);
  overflow: hidden;
}

.login-brand__logo-image,
.login-panel__logo-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 999px;
}

.login-brand__desc {
  max-width: 420px;
  color: rgba(255, 255, 255, 0.76);
  font-size: 14px;
  line-height: 1.85;
}

.login-panel {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(248, 252, 249, 0.98));
  box-shadow: -12px 0 40px rgba(15, 23, 42, 0.06);
}

.login-panel__logo {
  color: #2f946d;
  background: linear-gradient(135deg, #edf9f2 0%, #dff3e7 100%);
  border: 3px solid #cdebd9;
  overflow: hidden;
  width: 96px !important;
  height: 96px !important;
  padding: 8px;
  border-radius: 999px !important;
  box-shadow: 0 14px 28px rgba(43, 138, 102, 0.12);
}

.login-submit {
  background: linear-gradient(135deg, #2c9a70, #54bb8f) !important;
  box-shadow: 0 12px 24px rgba(44, 154, 112, 0.18);
}

:deep(.custom-input .el-input__wrapper) {
  padding-left: 12px;
  background-color: #f3faf6;
  box-shadow: none;
  transition: all 0.3s;
}

:deep(.custom-input .el-input__wrapper:hover) {
  background-color: #eaf6ef;
}

:deep(.custom-input .el-input__wrapper.is-focus) {
  background-color: #ffffff;
  box-shadow: 0 0 0 1px #39a77c inset !important;
}

:deep(.custom-input input:-webkit-autofill) {
  -webkit-box-shadow: 0 0 0 1000px #f3faf6 inset !important;
}
</style>
