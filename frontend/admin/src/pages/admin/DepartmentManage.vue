<template>
  <div class="page-wrap">
    <div class="page-head">
      <div>
        <h1>{{ currentGroup.title }}</h1>
        <p>{{ currentGroup.desc }}</p>
      </div>
      <div class="page-head__right">
        <el-tag effect="plain">{{ users.length }} 人</el-tag>
        <el-button type="primary" plain @click="showAddDialog">添加人员</el-button>
      </div>
    </div>

    <el-card shadow="never" class="department-card">
      <el-table :data="users" size="small">
        <el-table-column prop="username" label="账号" min-width="140" />
        <el-table-column prop="real_name" label="姓名" width="110" />
        <el-table-column prop="company_name" label="单位" min-width="180" />
        <el-table-column prop="contact_phone" label="电话" width="130" />
        <el-table-column label="状态" width="86">
          <template #default="{ row }">
            <el-tag size="small" :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '正常' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="right">
          <template #default="{ row }">
            <el-button text @click="editUser(row)">编辑</el-button>
            <el-button text :type="row.is_active ? 'danger' : 'success'" @click="toggleStatus(row)">
              {{ row.is_active ? '停用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showDialog" :title="dialogTitle" width="500px">
      <el-form :model="formData" label-width="90px">
        <el-form-item label="账号" required>
          <el-input v-model="formData.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="密码" :required="!isEdit">
          <el-input v-model="formData.password" type="password" :placeholder="isEdit ? '不修改请留空' : '请输入密码'" />
        </el-form-item>
        <el-form-item label="姓名" required>
          <el-input v-model="formData.real_name" />
        </el-form-item>
        <el-form-item label="单位" required>
          <el-input v-model="formData.company_name" />
        </el-form-item>
        <el-form-item label="电话" required>
          <el-input v-model="formData.contact_phone" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="saveUser" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '@/api/http'

const route = useRoute()
const groups: Record<string, { title: string; desc: string }> = {
  farmer: { title: '农户部门', desc: '负责种植和上游信息填写。' },
  logistics: { title: '运输部门', desc: '负责扫码接单和运输过程填写。' },
  factory: { title: '工厂部门', desc: '负责加工、质检和包装信息。' },
  store: { title: '商店部门', desc: '负责入库和最终上架信息。' },
}

const saving = ref(false)
const showDialog = ref(false)
const isEdit = ref(false)
const users = ref<any[]>([])
const formData = ref({
  id: 0,
  username: '',
  password: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
})

const currentRole = computed(() => String(route.meta.section || 'farmer'))
const currentGroup = computed(() => groups[currentRole.value] || groups.farmer)
const dialogTitle = computed(() => `${isEdit.value ? '编辑' : '添加'}${currentGroup.value.title.replace('部门', '')}`)

async function loadUsers() {
  const res = await http.get('/admin/users/', { params: { role: currentRole.value } })
  users.value = res.data
}

function resetForm() {
  formData.value = {
    id: 0,
    username: '',
    password: '',
    real_name: '',
    company_name: '',
    contact_phone: '',
  }
}

function showAddDialog() {
  isEdit.value = false
  resetForm()
  showDialog.value = true
}

function editUser(user: any) {
  isEdit.value = true
  formData.value = {
    id: user.id,
    username: user.username,
    password: '',
    real_name: user.real_name || '',
    company_name: user.company_name || '',
    contact_phone: user.contact_phone || '',
  }
  showDialog.value = true
}

async function saveUser() {
  if (!formData.value.username || !formData.value.real_name || !formData.value.company_name) {
    ElMessage.warning('请填写完整信息')
    return
  }
  if (!isEdit.value && !formData.value.password) {
    ElMessage.warning('请输入密码')
    return
  }

  saving.value = true
  try {
    if (isEdit.value) {
      await http.put(`/admin/users/${formData.value.id}`, {
        real_name: formData.value.real_name,
        company_name: formData.value.company_name,
        contact_phone: formData.value.contact_phone,
      })
    } else {
      await http.post('/admin/users/', {
        username: formData.value.username,
        password: formData.value.password,
        role: currentRole.value,
        real_name: formData.value.real_name,
        company_name: formData.value.company_name,
        contact_phone: formData.value.contact_phone,
      })
    }
    ElMessage.success('保存成功')
    showDialog.value = false
    await loadUsers()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function toggleStatus(user: any) {
  try {
    await ElMessageBox.confirm(
      `确定要${user.is_active ? '停用' : '启用'}该用户吗？`,
      '提示',
      { type: 'warning' },
    )
    await http.put(`/admin/users/${user.id}`, {
      is_active: !user.is_active,
    })
    ElMessage.success('操作成功')
    await loadUsers()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error?.response?.data?.detail || '操作失败')
    }
  }
}

watch(() => route.fullPath, () => {
  showDialog.value = false
  loadUsers().catch((error: any) => {
    ElMessage.error(error?.response?.data?.detail || '部门数据加载失败')
  })
})

onMounted(async () => {
  try {
    await loadUsers()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '部门数据加载失败')
  }
})
</script>

<style scoped>
.page-wrap {
  display: grid;
  gap: 16px;
  padding: 20px;
}

.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.page-head h1 {
  margin: 0;
  font-size: 28px;
  color: #24322c;
}

.page-head p {
  margin: 8px 0 0;
  color: #7f9088;
  font-size: 13px;
}

.page-head__right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.department-card {
  border-radius: 24px;
  border-color: #e5efea;
}

@media (max-width: 900px) {
  .page-head {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
