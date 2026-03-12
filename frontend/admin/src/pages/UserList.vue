<template>
  <div class="p-6">
    <div class="mb-5 flex justify-between items-center">
      <div>
        <h1 class="text-2xl font-bold">{{ sectionTitle }}</h1>
        <p class="text-sm text-gray-500 mt-1">{{ sectionDescription }}</p>
      </div>
      <el-button v-if="currentSection === 'users'" type="primary" @click="showCreateDialog = true">新建用户</el-button>
      <el-button v-else-if="currentSection === 'invite'" type="primary" @click="showInviteDialog = true">生成邀请链接</el-button>
    </div>

    <el-card shadow="never">
      <template v-if="currentSection === 'users'">
        <el-table :data="users" border stripe>
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column label="头像" width="84">
            <template #default="{ row }">
              <el-avatar v-if="row.avatar_url" :src="toAbsoluteUrl(row.avatar_url)" :size="40" />
              <el-avatar v-else :size="40">{{ (row.real_name || row.username || '?').slice(0, 1) }}</el-avatar>
            </template>
          </el-table-column>
          <el-table-column prop="username" label="用户名" width="140" />
          <el-table-column prop="real_name" label="姓名" width="120" />
          <el-table-column prop="company_name" label="单位" min-width="180" />
          <el-table-column prop="contact_phone" label="电话" width="140" />
          <el-table-column prop="role" label="角色" width="110">
            <template #default="{ row }">
              <el-tag :type="getRoleType(row.role)">{{ getRoleLabel(row.role) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="is_active" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'danger'">{{ row.is_active ? '启用' : '禁用' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180">
            <template #default="{ row }">
              <el-button size="small" @click="editUser(row)">编辑</el-button>
              <el-button size="small" type="danger" @click="deleteUser(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </template>

      <template v-else-if="currentSection === 'profile'">
        <el-table :data="profileRequests" border stripe>
          <el-table-column prop="username" label="账号" width="140" />
          <el-table-column label="头像" width="160">
            <template #default="{ row }">
              <div class="flex gap-2">
                <el-avatar :src="row.current_avatar_url ? toAbsoluteUrl(row.current_avatar_url) : ''" :size="36">
                  {{ (row.username || '?').slice(0, 1) }}
                </el-avatar>
                <el-avatar v-if="row.avatar_url" :src="toAbsoluteUrl(row.avatar_url)" :size="36" />
              </div>
            </template>
          </el-table-column>
          <el-table-column label="当前资料" min-width="220">
            <template #default="{ row }">
              <div>{{ row.current_real_name || '-' }}</div>
              <div class="text-gray-500">{{ row.current_company_name || '-' }}</div>
              <div class="text-gray-500">{{ row.current_contact_phone || '-' }}</div>
            </template>
          </el-table-column>
          <el-table-column label="申请修改为" min-width="220">
            <template #default="{ row }">
              <div>{{ row.real_name || '-' }}</div>
              <div class="text-gray-500">{{ row.company_name || '-' }}</div>
              <div class="text-gray-500">{{ row.contact_phone || '-' }}</div>
            </template>
          </el-table-column>
          <el-table-column prop="reason" label="说明" min-width="180" />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getReviewType(row.status)">{{ getReviewLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180">
            <template #default="{ row }">
              <el-button size="small" type="success" :disabled="row.status !== 'pending'" @click="reviewProfile(row, 'approved')">通过</el-button>
              <el-button size="small" type="danger" :disabled="row.status !== 'pending'" @click="reviewProfile(row, 'rejected')">驳回</el-button>
            </template>
          </el-table-column>
        </el-table>
      </template>

      <template v-else-if="currentSection === 'invite'">
        <el-table :data="invites" border stripe>
          <el-table-column prop="role" label="角色" width="120">
            <template #default="{ row }">
              <el-tag>{{ getRoleLabel(row.role) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="expires_at" label="过期时间" width="180" />
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === 'active' ? 'success' : 'info'">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="邀请链接" min-width="280">
            <template #default="{ row }">
              <div class="truncate">{{ row.invite_url }}</div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button size="small" @click="copyInvite(row.invite_url)">复制链接</el-button>
            </template>
          </el-table-column>
        </el-table>
      </template>

      <template v-else>
        <el-table :data="applications" border stripe>
          <el-table-column label="头像" width="84">
            <template #default="{ row }">
              <el-avatar v-if="row.avatar_url" :src="toAbsoluteUrl(row.avatar_url)" :size="40" />
              <el-avatar v-else :size="40">{{ (row.real_name || row.username || '?').slice(0, 1) }}</el-avatar>
            </template>
          </el-table-column>
          <el-table-column prop="username" label="申请账号" width="150" />
          <el-table-column prop="real_name" label="姓名" width="120" />
          <el-table-column prop="company_name" label="单位" min-width="180" />
          <el-table-column prop="contact_phone" label="电话" width="140" />
          <el-table-column prop="role" label="角色" width="120">
            <template #default="{ row }">
              <el-tag>{{ getRoleLabel(row.role) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="getReviewType(row.status)">{{ getReviewLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180">
            <template #default="{ row }">
              <el-button size="small" type="success" :disabled="row.status !== 'pending'" @click="reviewApplication(row, 'approved')">通过</el-button>
              <el-button size="small" type="danger" :disabled="row.status !== 'pending'" @click="reviewApplication(row, 'rejected')">驳回</el-button>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </el-card>

    <el-dialog v-model="showCreateDialog" title="新建用户" width="500px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="用户名"><el-input v-model="createForm.username" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="createForm.password" type="password" /></el-form-item>
        <el-form-item label="真实姓名"><el-input v-model="createForm.real_name" /></el-form-item>
        <el-form-item label="单位名称"><el-input v-model="createForm.company_name" /></el-form-item>
        <el-form-item label="联系电话"><el-input v-model="createForm.contact_phone" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="createForm.role" style="width: 100%">
            <el-option label="平台管理员" value="admin" />
            <el-option label="种植户" value="farmer" />
            <el-option label="工厂" value="factory" />
            <el-option label="运输方" value="logistics" />
            <el-option label="商店" value="store" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showEditDialog" title="编辑用户" width="500px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="用户名"><el-input v-model="editForm.username" disabled /></el-form-item>
        <el-form-item label="真实姓名"><el-input v-model="editForm.real_name" /></el-form-item>
        <el-form-item label="单位名称"><el-input v-model="editForm.company_name" /></el-form-item>
        <el-form-item label="联系电话"><el-input v-model="editForm.contact_phone" /></el-form-item>
        <el-form-item label="状态"><el-switch v-model="editForm.is_active" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showInviteDialog" title="生成邀请链接" width="520px">
      <el-form :model="inviteForm" label-width="100px">
        <el-form-item label="角色">
          <el-select v-model="inviteForm.role" style="width: 100%">
            <el-option label="种植户" value="farmer" />
            <el-option label="运输方" value="logistics" />
            <el-option label="工厂" value="factory" />
            <el-option label="商店" value="store" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="inviteForm.note" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showInviteDialog = false">取消</el-button>
        <el-button type="primary" @click="createInvite">生成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api/http'
import { API_BASE_URL } from '../config'

const route = useRoute()
const users = ref<any[]>([])
const profileRequests = ref<any[]>([])
const invites = ref<any[]>([])
const applications = ref<any[]>([])
const showCreateDialog = ref(false)
const showEditDialog = ref(false)
const showInviteDialog = ref(false)

const createForm = ref({
  username: '',
  password: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
  role: 'farmer',
})

const editForm = ref({
  id: 0,
  username: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
  is_active: true,
})

const inviteForm = ref({
  role: 'farmer',
  note: '',
  expires_in_days: 7,
})

/*
 * 2026-03-12
 * 这里改成由路由决定内容区，而不是页内 tabs。
 * 这样侧边栏二级菜单和内容展示会保持同步，后面继续拆页面时不要再改回本地 tab 状态。
 */
const currentSection = computed(() => String(route.meta.section || 'users'))
const pendingProfileCount = computed(() => profileRequests.value.filter((item) => item.status === 'pending').length)
const pendingApplicationCount = computed(() => applications.value.filter((item) => item.status === 'pending').length)
const sectionTitle = computed(() => {
  return {
    users: '用户',
    profile: `审核${pendingProfileCount.value ? ` (${pendingProfileCount.value})` : ''}`,
    invite: '邀请',
    onboarding: `入驻审核${pendingApplicationCount.value ? ` (${pendingApplicationCount.value})` : ''}`,
  }[currentSection.value] || '用户管理'
})
const sectionDescription = computed(() => {
  return {
    users: '查看账号、头像、单位和启用状态。',
    profile: '处理用户提交的资料修改申请。',
    invite: '生成入驻链接并复制给外部用户。',
    onboarding: '审核入驻申请，通过后系统会创建正式账号。',
  }[currentSection.value] || '管理后台账号和审核流程。'
})

function getRoleLabel(role: string) {
  const map: Record<string, string> = {
    super_admin: '超级管理员',
    admin: '平台管理员',
    farmer: '种植户',
    factory: '工厂',
    logistics: '运输方',
    store: '商店',
    auditor: '审计员',
  }
  return map[role] || role
}

function getRoleType(role: string) {
  const map: Record<string, string> = {
    super_admin: 'danger',
    admin: 'warning',
    farmer: 'success',
    factory: 'primary',
    logistics: 'info',
    store: '',
  }
  return map[role] || ''
}

function getReviewLabel(status: string) {
  return {
    pending: '待审核',
    approved: '已通过',
    rejected: '已驳回',
  }[status] || status
}

function getReviewType(status: string) {
  return {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
  }[status] || 'info'
}

async function loadAll() {
  await Promise.all([loadUsers(), loadProfileRequests(), loadInvites(), loadApplications()])
}

async function loadUsers() {
  const res = await http.get('/admin/users/')
  users.value = res.data
}

async function loadProfileRequests() {
  const res = await http.get('/admin/profile-change-requests')
  profileRequests.value = res.data
}

async function loadInvites() {
  const res = await http.get('/admin/onboarding-invites')
  invites.value = res.data
}

async function loadApplications() {
  const res = await http.get('/admin/onboarding-applications')
  applications.value = res.data
}

async function handleCreate() {
  if (!createForm.value.username || !createForm.value.password) {
    ElMessage.warning('请填写用户名和密码')
    return
  }
  await http.post('/admin/users/', createForm.value)
  ElMessage.success('创建成功')
  showCreateDialog.value = false
  createForm.value = { username: '', password: '', real_name: '', company_name: '', contact_phone: '', role: 'farmer' }
  await loadUsers()
}

function editUser(row: any) {
  editForm.value = {
    id: row.id,
    username: row.username,
    real_name: row.real_name || '',
    company_name: row.company_name || '',
    contact_phone: row.contact_phone || '',
    is_active: row.is_active,
  }
  showEditDialog.value = true
}

async function handleUpdate() {
  await http.put(`/admin/users/${editForm.value.id}`, {
    real_name: editForm.value.real_name,
    company_name: editForm.value.company_name,
    contact_phone: editForm.value.contact_phone,
    is_active: editForm.value.is_active,
  })
  ElMessage.success('更新成功')
  showEditDialog.value = false
  await loadUsers()
}

async function deleteUser(row: any) {
  await ElMessageBox.confirm('确定删除该用户吗？', '提示', { type: 'warning' })
  await http.delete(`/admin/users/${row.id}`)
  ElMessage.success('删除成功')
  await loadUsers()
}

async function reviewProfile(row: any, action: 'approved' | 'rejected') {
  await http.post(`/admin/profile-change-requests/${row.id}/review`, { action })
  ElMessage.success(action === 'approved' ? '已通过' : '已驳回')
  await Promise.all([loadProfileRequests(), loadUsers()])
}

async function createInvite() {
  const res = await http.post('/admin/onboarding-invites', inviteForm.value)
  ElMessage.success('邀请链接已生成')
  showInviteDialog.value = false
  await loadInvites()
  copyInvite(res.data.invite_url)
}

async function reviewApplication(row: any, action: 'approved' | 'rejected') {
  await http.post(`/admin/onboarding-applications/${row.id}/review`, { action })
  ElMessage.success(action === 'approved' ? '已通过并创建账号' : '已驳回')
  await Promise.all([loadApplications(), loadUsers(), loadInvites()])
}

async function copyInvite(url: string) {
  await navigator.clipboard.writeText(url)
  ElMessage.success('邀请链接已复制')
}

function toAbsoluteUrl(path: string) {
  if (!path) {
    return ''
  }
  if (/^https?:\/\//.test(path)) {
    return path
  }
  return `${API_BASE_URL}/${String(path).replace(/^\//, '')}`
}

onMounted(async () => {
  try {
    await loadAll()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '加载失败')
  }
})

watch(() => route.fullPath, () => {
  if (showCreateDialog.value) {
    showCreateDialog.value = false
  }
  if (showEditDialog.value) {
    showEditDialog.value = false
  }
  if (showInviteDialog.value) {
    showInviteDialog.value = false
  }
})
</script>
