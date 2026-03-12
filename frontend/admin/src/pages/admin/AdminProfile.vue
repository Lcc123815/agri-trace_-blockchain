<template>
  <div class="page-wrap">
    <div class="page-head">
      <div>
        <h1>管理员资料</h1>
        <p>修改右上角展示的信息，也可以在这里改登录密码。</p>
      </div>
    </div>

    <el-card shadow="never" class="panel-card">
      <el-form :model="form" label-width="90px" class="profile-form">
        <el-form-item label="头像">
          <div class="avatar-row">
            <el-avatar :size="74" :src="form.avatar_url ? getResourceUrl(form.avatar_url) : ''" class="avatar-preview">
              {{ form.real_name?.charAt(0) || form.username?.charAt(0) }}
            </el-avatar>
            <el-upload
              :show-file-list="false"
              :auto-upload="false"
              accept="image/*"
              :on-change="handleAvatarChange"
            >
              <el-button plain>上传头像</el-button>
            </el-upload>
          </div>
        </el-form-item>
        <el-form-item label="账号">
          <el-input :model-value="form.username" disabled />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.real_name" placeholder="输入管理员姓名" />
        </el-form-item>
        <el-form-item label="单位">
          <el-input v-model="form.company_name" placeholder="输入单位名称" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="form.contact_phone" placeholder="输入联系电话" />
        </el-form-item>
        <el-divider content-position="left">修改密码</el-divider>
        <el-form-item label="当前密码">
          <el-input v-model="form.current_password" type="password" show-password placeholder="不改密码可以留空" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="form.new_password" type="password" show-password placeholder="输入新的登录密码" />
        </el-form-item>
      </el-form>

      <div class="page-actions">
        <el-button type="primary" @click="saveProfile" :loading="saving">保存资料</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import { getResourceUrl } from '@/config'

const saving = ref(false)
const uploading = ref(false)
const form = ref({
  username: '',
  avatar_url: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
  current_password: '',
  new_password: '',
})

async function loadProfile() {
  const res = await http.get('/auth/me')
  form.value.username = res.data.username || ''
  form.value.avatar_url = res.data.avatar_url || ''
  form.value.real_name = res.data.real_name || ''
  form.value.company_name = res.data.company_name || ''
  form.value.contact_phone = res.data.contact_phone || ''
}

async function handleAvatarChange(uploadFile: any) {
  if (!uploadFile?.raw || uploading.value) {
    return
  }
  uploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', uploadFile.raw)
    const res = await http.post('/auth/me/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    form.value.avatar_url = res.data.avatar_url || ''
    window.dispatchEvent(new CustomEvent('admin-settings-updated'))
    ElMessage.success('头像已更新')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '头像上传失败')
  } finally {
    uploading.value = false
  }
}

async function saveProfile() {
  saving.value = true
  try {
    await http.put('/auth/me', {
      real_name: form.value.real_name,
      company_name: form.value.company_name,
      contact_phone: form.value.contact_phone,
      current_password: form.value.current_password || undefined,
      new_password: form.value.new_password || undefined,
    })
    form.value.current_password = ''
    form.value.new_password = ''
    window.dispatchEvent(new CustomEvent('admin-settings-updated'))
    ElMessage.success('资料已保存')
    await loadProfile()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  try {
    await loadProfile()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '资料加载失败')
  }
})
</script>

<style scoped>
.page-wrap {
  display: grid;
  gap: 16px;
  padding: 20px;
}

.page-head h1 {
  margin: 0;
  color: #22302b;
  font-size: 28px;
}

.page-head p {
  margin: 8px 0 0;
  color: #7c8e86;
  font-size: 13px;
}

.panel-card {
  border-radius: 24px;
  border-color: #e6efeb;
}

.profile-form {
  max-width: 640px;
}

.avatar-row {
  display: flex;
  align-items: center;
  gap: 16px;
}

.avatar-preview {
  border: 1px solid #e6efeb;
  background: linear-gradient(135deg, #e7f5ee 0%, #edf5ff 100%);
  color: #2a6d59;
}

.page-actions {
  margin-top: 8px;
  display: flex;
  justify-content: flex-end;
}
</style>
