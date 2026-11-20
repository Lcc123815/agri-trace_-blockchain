import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import Login from '@/pages/Login.vue'
import UserList from '@/pages/UserList.vue'
import OperationLogs from '@/pages/OperationLogs.vue'
import MobileAccessGuide from '@/pages/MobileAccessGuide.vue'

// 管理员页面
import Dashboard from '@/pages/admin/Dashboard.vue'
import ProductManage from '@/pages/admin/ProductManage.vue'
import DepartmentManage from '@/pages/admin/DepartmentManage.vue'
import AdminProfile from '@/pages/admin/AdminProfile.vue'
import SystemSettings from '@/pages/admin/SystemSettings.vue'
import AISettings from '@/pages/admin/AISettings.vue'
import BlockchainOverview from '@/pages/admin/BlockchainOverview.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/pages/Register.vue'),
  },
  {
    path: '/',
    redirect: '/admin/dashboard',
  },
  {
    path: '/admin',
    redirect: '/admin/dashboard',
  },
  {
    path: '/mobile-access',
    name: 'MobileAccessGuide',
    component: MobileAccessGuide,
  },
  // 管理员页面
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: Dashboard,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/products',
    name: 'ProductManage',
    component: ProductManage,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/departments',
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
    redirect: '/admin/departments/farmer',
  },
  {
    path: '/admin/departments/farmer',
    name: 'DepartmentFarmer',
    component: DepartmentManage,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'farmer' },
  },
  {
    path: '/admin/departments/logistics',
    name: 'DepartmentLogistics',
    component: DepartmentManage,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'logistics' },
  },
  {
    path: '/admin/departments/factory',
    name: 'DepartmentFactory',
    component: DepartmentManage,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'factory' },
  },
  {
    path: '/admin/departments/store',
    name: 'DepartmentStore',
    component: DepartmentManage,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'store' },
  },
  {
    path: '/admin/blockchain',
    name: 'BlockchainOverview',
    component: BlockchainOverview,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/users',
    redirect: '/admin/users/list',
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/users/list',
    name: 'UserList',
    component: UserList,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'users' },
  },
  {
    path: '/admin/users/profile-requests',
    name: 'UserProfileRequests',
    component: UserList,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'profile' },
  },
  {
    path: '/admin/users/invites',
    name: 'UserInvites',
    component: UserList,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'invite' },
  },
  {
    path: '/admin/users/onboarding',
    name: 'UserOnboarding',
    component: UserList,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'], section: 'onboarding' },
  },
  {
    path: '/admin/logs',
    name: 'OperationLogs',
    component: OperationLogs,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/profile',
    name: 'AdminProfile',
    component: AdminProfile,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/settings',
    name: 'SystemSettings',
    component: SystemSettings,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
  {
    path: '/admin/ai-settings',
    name: 'AISettings',
    component: AISettings,
    meta: { requiresAuth: true, roles: ['super_admin', 'admin'] },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('admin_token')
  if (to.meta.requiresAuth && !token) {
    next({ path: '/login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})

export default router
