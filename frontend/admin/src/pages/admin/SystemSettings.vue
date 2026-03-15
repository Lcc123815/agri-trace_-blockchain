<template>
  <div class="page-wrap">
    <div class="page-head">
      <div>
        <h1>系统配置</h1>
        <p>这里配置后台名称和基础联系信息，保存后顶部会同步更新。</p>
      </div>
    </div>

    <el-card shadow="never" class="panel-card">
      <el-form :model="form" label-width="112px" class="settings-form">
        <div class="settings-block">
          <div class="settings-block__head">
            <h3>基础信息</h3>
            <p>这里只保留系统名称和基础联系信息，AI 和知识库配置已单独放到配置中心里。</p>
          </div>
          <el-form-item label="系统名称">
            <el-input v-model="form.system_name" placeholder="输入系统名称" />
          </el-form-item>
          <el-form-item label="副标题">
            <el-input v-model="form.system_subtitle" placeholder="输入一句简短说明" />
          </el-form-item>
          <el-form-item label="单位名称">
            <el-input v-model="form.company_name" placeholder="输入平台所属单位" />
          </el-form-item>
          <el-form-item label="联系电话">
            <el-input v-model="form.contact_phone" placeholder="输入联系手机号或座机" />
          </el-form-item>
          <el-form-item label="联系邮箱">
            <el-input v-model="form.contact_email" placeholder="输入联系邮箱" />
          </el-form-item>
        </div>
      </el-form>

      <div class="page-actions">
        <el-button type="primary" @click="saveSettings" :loading="saving">保存配置</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

const saving = ref(false)
const form = ref({
  system_name: '',
  system_subtitle: '',
  company_name: '',
  contact_phone: '',
  contact_email: '',
})

async function loadSettings() {
  const res = await http.get('/admin/system-settings')
  form.value = {
    system_name: res.data.system_name || '',
    system_subtitle: res.data.system_subtitle || '',
    company_name: res.data.company_name || '',
    contact_phone: res.data.contact_phone || '',
    contact_email: res.data.contact_email || '',
  }
}

async function saveSettings() {
  saving.value = true
  try {
    await http.put('/admin/system-settings', form.value)
    ElMessage.success('系统配置已保存')
    window.dispatchEvent(new CustomEvent('admin-settings-updated'))
    await loadSettings()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  try {
    await loadSettings()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '配置加载失败')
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

.settings-form {
  max-width: 720px;
}

.settings-block {
  padding: 6px 0 2px;
}

.settings-block__head {
  margin-bottom: 18px;
}

.settings-block__head h3 {
  margin: 0;
  color: #22302b;
  font-size: 18px;
}

.settings-block__head p {
  margin: 6px 0 0;
  color: #7c8e86;
  font-size: 13px;
  line-height: 1.7;
}

.page-actions {
  margin-top: 8px;
  display: flex;
  justify-content: flex-end;
}
</style>
