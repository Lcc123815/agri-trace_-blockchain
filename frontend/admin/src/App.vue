<template>
  <div v-if="!isPublicPage" class="app-shell">
    <el-container v-if="userInfo" class="shell-frame">
      
      <!-- 纯白精致侧边栏 -->
      <el-aside width="220px" class="shell-aside">
        
        <!-- 品牌 Logo 区域 -->
        <div class="brand-card">
          <div class="brand-mark shadow-sm">
            <span class="mark-text">{{ systemSetting.system_name?.charAt(0) || '溯' }}</span>
          </div>
          <div class="brand-text">
            <strong>{{ systemSetting.system_name || '溯源管理系统' }}</strong>
            <p>{{ systemSetting.system_subtitle || '管理员后台' }}</p>
          </div>
        </div>

        <!-- 导航菜单 -->
        <el-menu 
          :default-active="currentRoute" 
          class="side-menu" 
          router
          unique-opened
        >
          <template v-if="isAdmin">
            <el-menu-item index="/admin/dashboard">
              <el-icon><DataBoard /></el-icon>
              <span>主面板</span>
            </el-menu-item>
            
            <el-menu-item index="/admin/products">
              <el-icon><Box /></el-icon>
              <span>商品管理</span>
            </el-menu-item>

            <el-menu-item index="/admin/blockchain">
              <el-icon><Connection /></el-icon>
              <span>区块链看板</span>
            </el-menu-item>
            
            <el-sub-menu index="/admin/departments">
              <template #title>
                <el-icon><OfficeBuilding /></el-icon>
                <span>部门管理</span>
              </template>
              <el-menu-item index="/admin/departments/farmer">
                <span class="sub-dot"></span>农户部门
              </el-menu-item>
              <el-menu-item index="/admin/departments/logistics">
                <span class="sub-dot"></span>运输部门
              </el-menu-item>
              <el-menu-item index="/admin/departments/factory">
                <span class="sub-dot"></span>工厂部门
              </el-menu-item>
              <el-menu-item index="/admin/departments/store">
                <span class="sub-dot"></span>商店部门
              </el-menu-item>
            </el-sub-menu>
            
            <el-sub-menu index="/admin/users">
              <template #title>
                <el-icon><User /></el-icon>
                <span>用户管理</span>
              </template>
              <el-menu-item index="/admin/users/list">
                <span class="sub-dot"></span>用户列表
              </el-menu-item>
              <el-menu-item index="/admin/users/profile-requests">
                <span class="sub-dot"></span>资料审核
              </el-menu-item>
              <el-menu-item index="/admin/users/invites">
                <span class="sub-dot"></span>邀请入驻
              </el-menu-item>
              <el-menu-item index="/admin/users/onboarding">
                <span class="sub-dot"></span>入驻审核
              </el-menu-item>
            </el-sub-menu>
            
            <el-menu-item index="/admin/logs">
              <el-icon><Document /></el-icon>
              <span>操作日志</span>
            </el-menu-item>
          </template>
        </el-menu>

        <!-- 侧边栏底部信息 -->
        <div class="aside-foot">
          <div class="foot-card">
            <span class="company-name">{{ systemSetting.company_name || '后台管理系统' }}</span>
            <small class="contact-info">{{ systemSetting.contact_phone || '请在配置中完善信息' }}</small>
          </div>
        </div>
      </el-aside>

      <!-- 右侧内容区 -->
      <el-container class="shell-main">
        
        <!-- 顶栏 -->
        <el-header class="shell-header">
          <div class="header-card">
            <div class="header-titles">
              <div>
                <p class="header-eyebrow">{{ systemSetting.system_name || '后台管理系统' }}</p>
                <h1>{{ currentPageTitle }}</h1>
              </div>
              <el-tag size="small" type="success" effect="light" round class="header-tag">
                {{ systemSetting.system_subtitle || '管理员后台' }}
              </el-tag>
            </div>
            
            <div class="header-tools">
              <el-button class="setting-btn" text @click="router.push('/admin/settings')">
                <el-icon class="el-icon--left"><Setting /></el-icon>系统配置
              </el-button>
              
              <div class="header-divider"></div>
              
              <el-dropdown trigger="click" class="profile-dropdown">
                <div class="profile-entry hover-lift">
                  <el-avatar :size="32" class="profile-avatar shadow-sm" :src="userInfo.avatar_url ? getResourceUrl(userInfo.avatar_url) : ''">
                    {{ userInfo.real_name?.charAt(0) || userInfo.username?.charAt(0) }}
                  </el-avatar>
                  <div class="profile-info">
                    <strong>{{ userInfo.real_name || userInfo.username }}</strong>
                    <p>{{ getRoleLabel(userInfo.role) }}</p>
                  </div>
                  <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
                </div>
                
                <template #dropdown>
                  <el-dropdown-menu class="custom-dropdown">
                    <el-dropdown-item @click="router.push('/admin/profile')">
                      <el-icon><UserFilled /></el-icon>管理员资料
                    </el-dropdown-item>
                    <el-dropdown-item @click="router.push('/admin/settings')">
                      <el-icon><Setting /></el-icon>系统配置
                    </el-dropdown-item>
                    <el-dropdown-item divided @click="logout" class="text-danger">
                      <el-icon><SwitchButton /></el-icon>退出登录
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </el-header>

        <!-- 核心路由视图 -->
        <el-main class="shell-content">
          <div class="content-wrapper">
            <router-view />
          </div>
        </el-main>
        
      </el-container>
    </el-container>
    
    <!-- 全局 Loading 态 -->
    <div v-else class="loading-state">
      <div class="loading-box shadow-sm">
        <el-icon class="is-loading text-emerald-500" :size="40"><Loading /></el-icon>
        <p>正在初始化系统...</p>
      </div>
    </div>
  </div>
  
  <!-- 登录页/公共页布局 -->
  <div v-else class="public-shell">
    <router-view />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  Box, Connection, DataBoard, Document, Loading, OfficeBuilding, User, 
  Setting, ArrowDown, UserFilled, SwitchButton 
} from '@element-plus/icons-vue'
import http from './api/http'
import { getResourceUrl } from './config/index'

const router = useRouter()
const route = useRoute()

const userInfo = ref<any>(null)
const systemSetting = ref({
  system_name: '农产品溯源系统',
  system_subtitle: '管理员后台',
  company_name: '',
  contact_phone: '',
})

const isPublicPage = computed(() => ['/login', '/mobile-access'].includes(route.path))
const currentRoute = computed(() => route.path)
const currentPageTitle = computed(() => {
  return {
    '/admin/dashboard': '主面板',
    '/admin/products': '商品管理',
    '/admin/blockchain': '区块链看板',
    '/admin/departments/farmer': '农户部门',
    '/admin/departments/logistics': '运输部门',
    '/admin/departments/factory': '工厂部门',
    '/admin/departments/store': '商店部门',
    '/admin/users/list': '用户管理',
    '/admin/users/profile-requests': '资料审核',
    '/admin/users/invites': '邀请入驻',
    '/admin/users/onboarding': '入驻审核',
    '/admin/logs': '操作日志',
    '/admin/profile': '管理员资料',
    '/admin/settings': '系统配置',
  }[route.path] || '后台管理'
})

const isAdmin = computed(() =>
  userInfo.value?.role === 'super_admin' || userInfo.value?.role === 'admin'
)

function getRoleLabel(role: string) {
  const map: Record<string, string> = {
    super_admin: '系统超管',
    admin: '平台管理',
  }
  return map[role] || role
}

async function loadUserInfo() {
  try {
    const res = await http.get('/auth/me')
    const nextUser = res.data
    if (nextUser.role !== 'super_admin' && nextUser.role !== 'admin') {
      localStorage.removeItem('admin_token')
      userInfo.value = null
      router.replace('/mobile-access')
      return
    }
    userInfo.value = nextUser
  } catch (_error) {
    if (!isPublicPage.value) {
      localStorage.removeItem('admin_token')
      router.push('/login')
    }
  }
}

async function loadSystemSetting() {
  if (isPublicPage.value) {
    return
  }
  try {
    const res = await http.get('/admin/system-settings')
    systemSetting.value = {
      system_name: res.data.system_name || '农产品溯源系统',
      system_subtitle: res.data.system_subtitle || '管理员后台',
      company_name: res.data.company_name || '',
      contact_phone: res.data.contact_phone || '',
    }
    document.title = systemSetting.value.system_name
  } catch (_error) {
    document.title = '农产品溯源管理系统'
  }
}

function handleSettingsUpdated() {
  loadUserInfo()
  loadSystemSetting()
}

function logout() {
  localStorage.removeItem('admin_token')
  userInfo.value = null
  ElMessage.success('已安全退出系统')
  router.push('/login')
}

watch(() => route.path, (newPath) => {
  if (newPath !== '/login' && !userInfo.value) {
    if (newPath === '/mobile-access') {
      return
    }
    loadUserInfo()
  }
  if (!['/login', '/mobile-access'].includes(newPath)) {
    loadSystemSetting()
  }
})

onMounted(() => {
  window.addEventListener('admin-settings-updated', handleSettingsUpdated)
  if (!isPublicPage.value) {
    loadUserInfo()
    loadSystemSetting()
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('admin-settings-updated', handleSettingsUpdated)
})
</script>

<style>
/* 保证基础字体干净现代 */
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, 'Segoe UI', Arial, sans-serif;
  background: #F4F7F6;
}

/*
 * 2026-03-12
 * 管理端统一把表单控件和按钮做得稍大一点、圆一点。
 * 用户反馈当前输入框偏小、按钮偏扁，所以这里用全局样式统一修正，避免每页单独改一遍。
 */
.el-input__wrapper,
.el-textarea__inner,
.el-select__wrapper,
.el-input-number,
.el-date-editor.el-input__wrapper {
  border-radius: 14px !important;
}

.el-input__wrapper,
.el-select__wrapper,
.el-date-editor.el-input__wrapper {
  min-height: 44px !important;
  padding-left: 14px !important;
  padding-right: 14px !important;
  box-shadow: 0 0 0 1px #e5efea inset !important;
}

.el-textarea__inner {
  min-height: 120px !important;
  padding: 14px !important;
  box-shadow: 0 0 0 1px #e5efea inset !important;
}

.el-button {
  min-height: 40px;
  padding: 0 18px;
  border-radius: 14px !important;
  font-weight: 600;
}

.el-button--small {
  min-height: 34px;
  padding: 0 14px;
  border-radius: 12px !important;
}

.el-card {
  border-radius: 22px !important;
}
</style>

<style scoped>
/* ========== 全局架构 ========== */
.app-shell,
.shell-frame,
.public-shell {
  min-height: 100vh;
}

.shell-frame {
  height: 100vh;
  background: #F4F7F6;
  overflow: hidden;
}

/* ========== 侧边栏 (精白主题) ========== */
.shell-aside {
  flex: 0 0 220px !important;
  width: 220px !important;
  height: 100vh;
  position: sticky;
  top: 0;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #edf2f0;
  box-shadow: 2px 0 16px 0 rgba(16, 185, 129, 0.02);
  z-index: 10;
  transition: width 0.3s;
}

/* 品牌 Logo 卡片 */
.brand-card {
  height: 72px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 20px;
  margin-bottom: 8px;
}

.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.mark-text {
  color: #ffffff;
  font-size: 18px;
  font-weight: 900;
  font-family: '楷体', serif; /* 让单个汉字Logo更有质感 */
}

.brand-text {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.brand-text strong {
  color: #1e293b;
  font-size: 15px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0.5px;
}

.brand-text p {
  margin: 3px 0 0;
  color: #94a3b8;
  font-size: 11px;
}

/* 精致导航菜单 */
.side-menu {
  border-right: none;
  background: transparent;
  padding: 0 12px;
  flex: 1;
  overflow-y: auto;
}

.side-menu::-webkit-scrollbar {
  display: none; /* 隐藏滚动条，保持精致 */
}

/* 胶囊菜单项 */
:deep(.side-menu .el-menu-item),
:deep(.side-menu .el-sub-menu__title) {
  height: 44px;
  line-height: 44px;
  margin-bottom: 6px;
  border-radius: 10px;
  color: #64748b;
  font-size: 14px;
  transition: all 0.2s ease;
}

:deep(.side-menu .el-menu-item:hover),
:deep(.side-menu .el-sub-menu__title:hover) {
  background-color: #f8fafc;
  color: #10b981;
}

/* 激活状态：微绿底色 + 翠绿文字 */
:deep(.side-menu .el-menu-item.is-active) {
  background-color: #ecfdf5;
  color: #10b981;
  font-weight: 600;
}

:deep(.side-menu .el-icon) {
  margin-right: 12px;
  font-size: 18px;
  transition: transform 0.2s;
}

:deep(.side-menu .el-menu-item.is-active .el-icon) {
  transform: scale(1.1);
}

/* 子菜单定制 */
:deep(.side-menu .el-sub-menu .el-menu) {
  background: transparent;
  padding: 4px 0 4px 10px;
}

:deep(.side-menu .el-sub-menu .el-menu-item) {
  height: 40px;
  line-height: 40px;
  min-width: 0;
  font-size: 13px;
  padding-left: 44px !important;
}

.sub-dot {
  display: inline-block;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background-color: #cbd5e1;
  margin-right: 10px;
  transition: all 0.2s;
}

:deep(.el-menu-item.is-active) .sub-dot {
  background-color: #10b981;
  transform: scale(1.2);
}

/* 侧边栏底部 */
.aside-foot {
  padding: 16px;
  margin-top: auto;
}

.foot-card {
  padding: 14px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px dashed #e2e8f0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.company-name {
  color: #334155;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.contact-info {
  color: #94a3b8;
  font-size: 11px;
}

/* ========== 右侧主区域 ========== */
.shell-main {
  background: transparent;
  display: flex;
  flex-direction: column;
  min-width: 0;
  height: 100vh;
  overflow: hidden;
}

/* 顶栏 */
.shell-header {
  height: auto !important;
  padding: 16px 24px 12px;
  background: transparent;
  flex-shrink: 0;
}

.header-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 16px 20px;
  border-radius: 22px;
  border: 1px solid #e7efeb;
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(8px);
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.04);
}

.header-titles {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-eyebrow {
  margin: 0 0 4px;
  color: #8aa095;
  font-size: 12px;
}

.header-titles h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  color: #1e293b;
  letter-spacing: 0.5px;
}

.header-tag {
  border: none;
  background-color: #ecfdf5;
  color: #10b981;
}

/* 右侧工具栏 */
.header-tools {
  display: flex;
  align-items: center;
  gap: 8px;
}

.setting-btn {
  color: #64748b;
  font-size: 14px;
}
.setting-btn:hover {
  color: #10b981;
  background-color: #ecfdf5;
}

.header-divider {
  width: 1px;
  height: 20px;
  background-color: #cbd5e1;
  margin: 0 12px;
}

.profile-dropdown {
  outline: none;
}

.profile-entry {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 12px 6px 6px;
  background: #ffffff;
  border: 1px solid #f1f5f9;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.2s;
}

.profile-entry:hover {
  border-color: #e2e8f0;
  background: #f8fafc;
}

.profile-avatar {
  background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
  color: #ffffff;
  font-weight: bold;
}

.profile-info {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.profile-info strong {
  color: #1e293b;
  font-size: 13px;
  line-height: 1.2;
}

.profile-info p {
  margin: 2px 0 0;
  color: #94a3b8;
  font-size: 11px;
}

.dropdown-arrow {
  color: #94a3b8;
  font-size: 12px;
  margin-left: 4px;
}

/* 路由内容区 */
.shell-content {
  padding: 0 24px 24px;
  background: transparent;
  flex: 1;
  overflow: auto;
}

.content-wrapper {
  min-height: 100%;
}

/* ========== 通用工具类 ========== */
.shadow-sm {
  box-shadow: 0 2px 8px 0 rgba(0, 0, 0, 0.04);
}

.hover-lift {
  transition: transform 0.2s cubic-bezier(0.02, 0.01, 0.47, 1), box-shadow 0.2s;
}

.hover-lift:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px 0 rgba(0, 0, 0, 0.06);
}

.text-danger {
  color: #ef4444 !important;
}

/* ========== 加载态 ========== */
.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #F4F7F6;
}

.loading-box {
  background: #ffffff;
  padding: 40px 60px;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.text-emerald-500 {
  color: #10b981;
}

.loading-box p {
  margin: 0;
  color: #64748b;
  font-size: 14px;
  letter-spacing: 1px;
}

@media (max-width: 1200px) {
  .header-card {
    flex-direction: column;
    align-items: stretch;
  }

  .header-tools {
    justify-content: flex-end;
  }
}
</style>
