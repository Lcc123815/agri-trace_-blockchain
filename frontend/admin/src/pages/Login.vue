<template>
  <div class="h-screen w-full flex overflow-hidden font-sans">
    <!-- 左侧品牌展示区 (浅绿色背景 + 装饰圆) -->
    <div class="flex-1 hidden md:flex flex-col items-center justify-center relative bg-[#eefaf0]">
      <!-- 装饰性背景圆形 -->
      <div class="absolute -top-32 -left-20 w-[400px] h-[400px] rounded-full bg-[#dcf2e0] opacity-80 pointer-events-none"></div>
      <div class="absolute bottom-12 right-12 w-[250px] h-[250px] rounded-full bg-[#dcf2e0] opacity-80 pointer-events-none"></div>

      <!-- 中心文案区 (图标已留空) -->
      <div class="z-10 flex flex-col items-center text-center px-8">
        <!-- 留空的图标区域，保持占位高度 -->
        <div class="w-32 h-32 mb-6"></div>
        
        <h2 class="text-[28px] font-bold text-gray-800 mb-4 tracking-wider">欢迎使用 农产品溯源系统</h2>
        <p class="text-gray-500 tracking-widest text-sm">高效 · 透明 · 安全的农产品全链路管理平台</p>
      </div>
    </div>

    <!-- 右侧登录表单区 (利用flex自动撑满高度，内部再垂直居中) -->
    <div class="w-full md:w-[420px] lg:w-[480px] bg-white shadow-[-10px_0_30px_rgba(0,0,0,0.05)] flex flex-col justify-center px-10 sm:px-14 relative z-20">
      
      <!-- 顶部盾牌Logo区 -->
      <div class="flex flex-col items-center mb-6 w-full">
        <div class="w-16 h-16 rounded-full bg-[#f0fdf4] border-[3px] border-[#bbf7d0] flex items-center justify-center mb-4 text-[#22c55e]">
          <!-- 安全/盾牌 图标 -->
          <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path>
          </svg>
        </div>
        <h1 class="text-xl font-bold text-gray-800">农产品溯源系统</h1>
        
        <!-- 分割线 -->
        <div class="flex items-center w-full mt-10 mb-2">
          <div class="flex-1 h-px bg-gray-100"></div>
          <span class="px-4 text-xs text-gray-400">账号登录</span>
          <div class="flex-1 h-px bg-gray-100"></div>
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
            class="w-full !h-12 !text-base !font-medium !rounded-md !bg-[#3b82f6] hover:!bg-[#2563eb] !border-none transition-colors" 
            :loading="loading" 
            @click="onSubmit"
          >
            登 录
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 底部辅助链接 -->
      <div class="flex justify-between items-center mt-2 text-xs text-gray-400">
        <a href="#" class="hover:text-[#3b82f6] transition-colors">忘记密码？</a>
        <div>
          还没有账号？<a href="#" class="text-[#3b82f6] hover:underline">立即注册</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const router = useRouter()

const form = reactive({
  username: '',
  password: '',
})

const loading = ref(false)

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
</script>

<style scoped>
/* 还原图中略带淡蓝色底色的输入框样式 */
:deep(.custom-input .el-input__wrapper) {
  padding-left: 12px;
  background-color: #f1f5f9; /* 淡蓝灰底色 */
  box-shadow: none; /* 移除默认边框 */
  transition: all 0.3s;
}
:deep(.custom-input .el-input__wrapper:hover) {
  background-color: #e2e8f0;
}
:deep(.custom-input .el-input__wrapper.is-focus) {
  background-color: #ffffff;
  box-shadow: 0 0 0 1px #3b82f6 inset !important; /* 聚焦时的蓝色边框 */
}
:deep(.custom-input input:-webkit-autofill) {
  -webkit-box-shadow: 0 0 0 1000px #f1f5f9 inset !important;
}
</style>
