<template>
  <div class="dashboard-page">
    
    <!-- 顶部迎宾卡片 -->
    <div class="hero-card shadow-panel">
      <!-- 装饰性光晕背景 -->
      <div class="hero-glow"></div>
      
      <div class="hero-content">
        <div class="hero-eyebrow">
          <el-icon><Clock /></el-icon>
          <span>{{ greeting }}，管理员</span>
        </div>
        <h1>后台管理总览</h1>
        <p class="hero-text">
          欢迎回来。常用入口和待处理事项已为您整理在此，建议优先处理待审核项。
        </p>
      </div>
      
    </div>

    <!-- 核心数据统计网格 -->
    <div class="stat-grid">
      <!-- 用户总数 -->
      <div class="stat-card shadow-sm hover-lift" @click="go('/admin/users/list')">
        <div class="stat-icon bg-emerald-50 text-emerald-500">
          <el-icon><User /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-label">用户总数</span>
          <strong>{{ users.length }}</strong>
        </div>
        <div class="stat-action">进入管理 <el-icon><ArrowRight /></el-icon></div>
      </div>

      <!-- 资料待审核 (高亮) -->
      <div class="stat-card shadow-sm hover-lift accent-orange" @click="go('/admin/users/profile-requests')">
        <div class="stat-icon bg-orange-50 text-orange-500">
          <el-icon><EditPen /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-label">资料待审核</span>
          <strong>{{ pendingProfileCount }}</strong>
        </div>
        <div class="stat-action">立即处理 <el-icon><ArrowRight /></el-icon></div>
      </div>

      <!-- 入驻待审核 (高亮) -->
      <div class="stat-card shadow-sm hover-lift accent-orange" @click="go('/admin/users/onboarding')">
        <div class="stat-icon bg-orange-50 text-orange-500">
          <el-icon><Stamp /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-label">入驻待审核</span>
          <strong>{{ pendingApplicationCount }}</strong>
        </div>
        <div class="stat-action">立即处理 <el-icon><ArrowRight /></el-icon></div>
      </div>

      <!-- 有效邀请 -->
      <div class="stat-card shadow-sm hover-lift" @click="go('/admin/users/invites')">
        <div class="stat-icon bg-blue-50 text-blue-500">
          <el-icon><Link /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-label">有效邀请</span>
          <strong>{{ activeInviteCount }}</strong>
        </div>
        <div class="stat-action">查看链接 <el-icon><ArrowRight /></el-icon></div>
      </div>
    </div>

    <!-- 底部双列面板 -->
    <div class="panel-grid">
      
      <!-- 左侧：快捷入口 -->
      <section class="panel-card shadow-panel">
        <div class="panel-head">
          <div class="head-title">
            <div class="title-icon bg-green-50 text-green-600"><el-icon><Menu /></el-icon></div>
            <div>
              <h2>快捷入口</h2>
              <p>高频管理流程直达</p>
            </div>
          </div>
        </div>
        <div class="quick-grid">
          <div class="quick-card hover-lift" @click="go('/admin/users/list')">
            <el-icon class="qc-icon"><Avatar /></el-icon>
            <div class="qc-content">
              <strong>用户管理</strong>
              <span>查看账号和状态</span>
            </div>
          </div>
          <div class="quick-card hover-lift" @click="go('/admin/users/profile-requests')">
            <el-icon class="qc-icon"><Document /></el-icon>
            <div class="qc-content">
              <strong>资料审核</strong>
              <span>处理资料修改申请</span>
            </div>
          </div>
          <div class="quick-card hover-lift" @click="go('/admin/users/invites')">
            <el-icon class="qc-icon"><Share /></el-icon>
            <div class="qc-content">
              <strong>邀请入驻</strong>
              <span>生成和复制入驻链接</span>
            </div>
          </div>
          <div class="quick-card hover-lift" @click="go('/admin/users/onboarding')">
            <el-icon class="qc-icon"><List /></el-icon>
            <div class="qc-content">
              <strong>入驻审核</strong>
              <span>审核外部入驻申请</span>
            </div>
          </div>
        </div>
      </section>

      <!-- 右侧：待处理事项 -->
      <section class="panel-card shadow-panel">
        <div class="panel-head">
          <div class="head-title">
            <div class="title-icon bg-orange-50 text-orange-500"><el-icon><Bell /></el-icon></div>
            <div>
              <h2>最近待处理</h2>
              <p>需要您关注的待办事项</p>
            </div>
          </div>
          <el-tag v-if="pendingItems.length" type="warning" effect="light" round>
            {{ pendingItems.length }} 项待办
          </el-tag>
        </div>

        <div v-if="pendingItems.length" class="pending-list">
          <div
            v-for="item in pendingItems"
            :key="item.key"
            class="pending-item hover-lift"
            @click="go(item.path)"
          >
            <div class="pending-icon">
              <el-icon><WarningFilled /></el-icon>
            </div>
            <div class="pending-content">
              <strong>{{ item.title }}</strong>
              <p>{{ item.desc }}</p>
            </div>
            <div class="pending-arrow">
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
        </div>
        
        <div v-else class="empty-panel">
          <el-icon class="empty-icon"><CircleCheckFilled /></el-icon>
          <h3>太棒了！</h3>
          <p>当前没有任何需要待审核的内容。</p>
        </div>
      </section>
      
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

// 按需引入 Element Plus 图标
import { 
  Clock, Goods, DocumentChecked, User, EditPen, 
  Stamp, Link, ArrowRight, Menu, Avatar, 
  Document, Share, List, Bell, WarningFilled, 
  CircleCheckFilled 
} from '@element-plus/icons-vue'

const router = useRouter()
const users = ref<any[]>([])
const profileRequests = ref<any[]>([])
const invites = ref<any[]>([])
const applications = ref<any[]>([])

// 动态问候语
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const pendingProfileCount = computed(() => profileRequests.value.filter((item) => item.status === 'pending').length)
const pendingApplicationCount = computed(() => applications.value.filter((item) => item.status === 'pending').length)
const activeInviteCount = computed(() => invites.value.filter((item) => item.status === 'active').length)

const pendingItems = computed(() => {
  const items = []
  if (pendingProfileCount.value) {
    items.push({
      key: 'profile',
      title: `${pendingProfileCount.value} 条资料修改申请`,
      desc: '用户提交了姓名、单位、电话或头像修改申请。',
      path: '/admin/users/profile-requests',
    })
  }
  if (pendingApplicationCount.value) {
    items.push({
      key: 'onboarding',
      title: `${pendingApplicationCount.value} 条入驻申请`,
      desc: '新用户等待管理员审核后创建账号。',
      path: '/admin/users/onboarding',
    })
  }
  return items
})

function go(path: string) {
  router.push(path)
}

async function loadAll() {
  const [usersRes, profileRes, invitesRes, applicationsRes] = await Promise.all([
    http.get('/admin/users/'),
    http.get('/admin/profile-change-requests'),
    http.get('/admin/onboarding-invites'),
    http.get('/admin/onboarding-applications'),
  ])
  users.value = usersRes.data
  profileRequests.value = profileRes.data
  invites.value = invitesRes.data
  applications.value = applicationsRes.data
}

onMounted(async () => {
  try {
    await loadAll()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '主面板加载失败')
  }
})
</script>

<style scoped>
/* ========== 全局与布局 ========== */
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 8px 4px 24px;
  font-family: var(--el-font-family);
}

/* 阴影与悬浮动效工具类 */
.shadow-panel {
  box-shadow: 0 4px 24px 0 rgba(0, 0, 0, 0.02), 0 1px 3px 0 rgba(0, 0, 0, 0.01);
}
.shadow-sm {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.02);
}
.hover-lift {
  transition: all 0.25s cubic-bezier(0.02, 0.01, 0.47, 1);
  cursor: pointer;
}
.hover-lift:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px 0 rgba(0, 0, 0, 0.05);
}

/* ========== 1. 顶部迎宾卡片 ========== */
.hero-card {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 36px 40px;
  border-radius: 20px;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  color: #ffffff;
  overflow: hidden;
}

.hero-glow {
  position: absolute;
  top: -50px;
  right: -50px;
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(16,185,129,0.15) 0%, rgba(0,0,0,0) 70%);
  border-radius: 50%;
  pointer-events: none;
}

.hero-content {
  position: relative;
  z-index: 1;
}

.hero-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  margin-bottom: 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  color: #94a3b8;
  font-size: 13px;
  backdrop-filter: blur(4px);
}

.hero-card h1 {
  margin: 0 0 12px;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.hero-text {
  margin: 0;
  max-width: 560px;
  color: #cbd5e1;
  font-size: 15px;
  line-height: 1.6;
}

.hero-actions {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 16px;
}

/* ========== 2. 数据统计网格 ========== */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 20px;
}

.stat-card {
  position: relative;
  padding: 24px;
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #f1f5f9;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  margin-bottom: 16px;
}

/* 颜色辅助类 */
.bg-emerald-50 { background-color: #ecfdf5; }
.text-emerald-500 { color: #10b981; }
.bg-orange-50 { background-color: #fff7ed; }
.text-orange-500 { color: #f97316; }
.bg-blue-50 { background-color: #eff6ff; }
.text-blue-500 { color: #3b82f6; }

.stat-info {
  flex-grow: 1;
}

.stat-label {
  display: block;
  color: #64748b;
  font-size: 14px;
  margin-bottom: 8px;
}

.stat-card strong {
  display: block;
  color: #0f172a;
  font-size: 32px;
  line-height: 1;
  font-weight: 700;
}

.stat-action {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px dashed #f1f5f9;
  color: #94a3b8;
  font-size: 13px;
  transition: color 0.2s;
}

.stat-card:hover .stat-action {
  color: #10b981;
}

/* 带有待办事项的醒目卡片 */
.stat-card.accent-orange {
  border-color: #ffedd5;
  background: linear-gradient(to bottom right, #ffffff, #fffcf8);
}
.stat-card.accent-orange:hover .stat-action {
  color: #f97316;
}

/* ========== 3. 底部双列面板 ========== */
.panel-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 20px;
}

.panel-card {
  background: #ffffff;
  border-radius: 20px;
  padding: 28px;
  border: 1px solid #f1f5f9;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.head-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.title-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.bg-green-50 { background-color: #f0fdf4; }
.text-green-600 { color: #16a34a; }

.panel-head h2 {
  margin: 0 0 4px;
  color: #0f172a;
  font-size: 18px;
  font-weight: 600;
}

.panel-head p {
  margin: 0;
  color: #64748b;
  font-size: 13px;
}

/* 快捷入口网格 */
.quick-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.quick-card {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 16px;
  border: 1px solid #f1f5f9;
}

.qc-icon {
  font-size: 24px;
  color: #64748b;
  padding: 10px;
  background: #ffffff;
  border-radius: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  transition: all 0.2s;
}

.quick-card:hover .qc-icon {
  color: #10b981;
  transform: scale(1.05);
}

.qc-content strong {
  display: block;
  margin-bottom: 6px;
  color: #1e293b;
  font-size: 15px;
}

.qc-content span {
  display: block;
  color: #64748b;
  font-size: 12px;
  line-height: 1.5;
}

/* 待处理列表 */
.pending-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.pending-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px 20px;
  background: #fffcf8;
  border: 1px solid #ffedd5;
  border-radius: 16px;
}

.pending-icon {
  font-size: 24px;
  color: #f59e0b;
}

.pending-content {
  flex-grow: 1;
}

.pending-content strong {
  display: block;
  margin-bottom: 4px;
  color: #334155;
  font-size: 15px;
}

.pending-content p {
  margin: 0;
  color: #64748b;
  font-size: 13px;
  line-height: 1.5;
}

.pending-arrow {
  color: #cbd5e1;
  font-size: 18px;
}

/* 空状态 */
.empty-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 20px;
  text-align: center;
  background: #f8fafc;
  border-radius: 16px;
  border: 1px dashed #e2e8f0;
}

.empty-icon {
  font-size: 48px;
  color: #10b981;
  margin-bottom: 16px;
  opacity: 0.8;
}

.empty-panel h3 {
  margin: 0 0 8px;
  color: #1e293b;
  font-size: 16px;
}

.empty-panel p {
  margin: 0;
  color: #64748b;
  font-size: 14px;
}

/* ========== 响应式设计 ========== */
@media (max-width: 1200px) {
  .stat-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .panel-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .hero-card {
    flex-direction: column;
    align-items: flex-start;
    padding: 24px;
  }
  .hero-actions {
    width: 100%;
    flex-direction: column;
  }
  .hero-actions .el-button {
    width: 100%;
    margin-left: 0 !important;
  }
  .stat-grid,
  .quick-grid {
    grid-template-columns: 1fr;
  }
}
</style>