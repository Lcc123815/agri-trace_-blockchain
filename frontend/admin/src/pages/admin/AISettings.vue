<template>
  <div class="page-wrap">
    <div class="page-head">
      <div>
        <h1>AI配置与知识库</h1>
        <p>这里统一配置客服模型和客服说明。给普通人用时，直接写“AI 应该怎么回答用户”就行。</p>
      </div>
      <div class="page-head-actions">
        <el-button @click="loadSettings">重新加载</el-button>
        <el-button type="primary" @click="saveAll" :loading="saving">保存配置</el-button>
      </div>
    </div>

    <div class="grid-panels">
      <div class="panel-column">
        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="panel-head">
              <span>AI配置</span>
              <el-tag effect="plain">模型接入</el-tag>
            </div>
          </template>

          <el-form :model="form" label-width="110px" class="settings-form">
            <el-form-item label="服务商">
              <el-input v-model="form.service_model_provider" placeholder="例如 SiliconFlow、Qwen、OpenAI 兼容平台" />
            </el-form-item>
            <el-form-item label="模型名称">
              <el-input v-model="form.service_model_name" placeholder="例如 Qwen/Qwen3-VL-235B-A22B-Instruct" />
            </el-form-item>
            <el-form-item label="模型地址">
              <el-input v-model="form.service_model_base_url" placeholder="例如 https://api.siliconflow.cn/v1" />
            </el-form-item>
            <el-form-item label="接口密钥">
              <el-input v-model="form.service_model_api_key" type="password" show-password placeholder="输入 API Key" />
            </el-form-item>
          </el-form>
        </el-card>

        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="panel-head">
              <span>测试对话</span>
              <el-tag type="info" effect="plain">单轮测试</el-tag>
            </div>
          </template>

          <div class="chat-box">
            <div class="chat-bubble chat-bubble--user">
              <strong>测试问题</strong>
              <el-input
                v-model="testMessage"
                type="textarea"
                :rows="4"
                placeholder="例如：运输方扫码后为什么没有流转到工厂？"
              />
            </div>

            <div class="page-actions page-actions--left">
              <el-button type="primary" @click="runTestChat" :loading="testing">发送测试</el-button>
              <el-button @click="saveAll" :loading="saving">保存全部配置</el-button>
            </div>

            <div class="chat-bubble chat-bubble--assistant">
              <strong>模型回复</strong>
              <p v-if="testReply">{{ testReply }}</p>
              <p v-else class="placeholder-text">这里会显示模型返回内容，方便你检查 AI 配置和客服说明是否真正生效。</p>
            </div>
          </div>
        </el-card>
      </div>

      <div class="panel-column">
        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="panel-head">
              <span>知识库配置</span>
              <el-tag type="success" effect="plain">客服说明</el-tag>
            </div>
          </template>

          <el-form :model="form" label-width="110px" class="settings-form">
            <el-form-item label="客服说明">
              <el-input
                v-model="form.service_knowledge_base"
                type="textarea"
                :rows="16"
                placeholder="直接写给 AI 看就行，例如：1. 只回答平台入驻、扫码流转、商品溯源、资料审核。2. 不要回答种植技术或法律承诺。3. 如果用户问不到这里的内容，就引导联系管理员。"
              />
            </el-form-item>
          </el-form>

          <div class="tips-list">
            <div class="tip-item">
              <strong>建议写得像客服培训稿</strong>
              <p>比如：用户问扫码为什么没流转，就先解释需要下一环节真实扫码确认，再提醒检查当前状态。</p>
            </div>
            <div class="tip-item">
              <strong>明确能答什么</strong>
              <p>例如：平台入驻、扫码流转、商品溯源、资料审核。</p>
            </div>
            <div class="tip-item">
              <strong>明确不能乱答什么</strong>
              <p>例如：种植技术、法律承诺、价格预测，答不上来就引导联系管理员。</p>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

const saving = ref(false)
const testing = ref(false)
const testMessage = ref('你好，请介绍一下你能处理哪些平台问题？')
const testReply = ref('')
const form = ref({
  system_name: '',
  system_subtitle: '',
  system_logo_url: '',
  company_name: '',
  contact_phone: '',
  contact_email: '',
  service_model_name: '',
  service_model_provider: '',
  service_model_base_url: '',
  service_model_api_key: '',
  service_knowledge_base: '',
})

async function loadSettings() {
  const [baseRes, aiRes] = await Promise.all([
    http.get('/admin/system-settings'),
    http.get('/admin/system-settings/ai-config'),
  ])
  form.value = {
    system_name: baseRes.data.system_name || '',
    system_subtitle: baseRes.data.system_subtitle || '',
    system_logo_url: baseRes.data.system_logo_url || '',
    company_name: baseRes.data.company_name || '',
    contact_phone: baseRes.data.contact_phone || '',
    contact_email: baseRes.data.contact_email || '',
    service_model_name: aiRes.data.service_model_name || '',
    service_model_provider: aiRes.data.service_model_provider || '',
    service_model_base_url: aiRes.data.service_model_base_url || '',
    service_model_api_key: aiRes.data.service_model_api_key || '',
    service_knowledge_base: aiRes.data.service_knowledge_base || '',
  }
}

async function saveAll() {
  saving.value = true
  try {
    await Promise.all([
      http.put('/admin/system-settings', {
        system_name: form.value.system_name,
        system_subtitle: form.value.system_subtitle,
        system_logo_url: form.value.system_logo_url,
        company_name: form.value.company_name,
        contact_phone: form.value.contact_phone,
        contact_email: form.value.contact_email,
      }),
      http.put('/admin/system-settings/ai-config', {
        service_model_name: form.value.service_model_name,
        service_model_provider: form.value.service_model_provider,
        service_model_base_url: form.value.service_model_base_url,
        service_model_api_key: form.value.service_model_api_key,
        service_knowledge_base: form.value.service_knowledge_base,
      }),
    ])
    ElMessage.success('AI配置与知识库已保存')
    await loadSettings()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function runTestChat() {
  if (!testMessage.value.trim()) {
    ElMessage.warning('请先输入测试问题')
    return
  }

  testing.value = true
  try {
    await saveAll()
    const res = await http.post(
      '/admin/system-settings/test-chat',
      {
        message: testMessage.value,
      },
      {
        timeout: 70000,
      },
    )
    testReply.value = res.data.reply || ''
    ElMessage.success('测试成功')
  } catch (error: any) {
    testReply.value = ''
    if (error?.code === 'ECONNABORTED') {
      ElMessage.error('测试超时，当前模型响应太慢，请稍后重试或换更快的模型')
      return
    }
    ElMessage.error(error?.response?.data?.detail || '测试失败')
  } finally {
    testing.value = false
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

.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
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
  line-height: 1.7;
}

.page-head-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.grid-panels {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  align-items: start;
}

.panel-column {
  display: grid;
  gap: 16px;
  align-content: start;
}

.panel-card {
  border-radius: 24px;
  border-color: #e6efeb;
  height: fit-content;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.settings-form {
  max-width: 100%;
}

.tips-list {
  display: grid;
  gap: 12px;
}

.tip-item {
  padding: 14px 16px;
  border-radius: 18px;
  background: #f8fbf9;
  border: 1px solid #e8f0eb;
}

.tip-item strong {
  color: #22302b;
  font-size: 14px;
}

.tip-item p {
  margin: 6px 0 0;
  color: #6f837a;
  font-size: 13px;
  line-height: 1.7;
}

.chat-box {
  display: grid;
  gap: 14px;
}

.chat-bubble {
  padding: 14px 16px;
  border-radius: 18px;
  border: 1px solid #e8f0eb;
}

.chat-bubble strong {
  display: block;
  margin-bottom: 10px;
  color: #22302b;
  font-size: 14px;
}

.chat-bubble--assistant p {
  margin: 0;
  color: #5f746a;
  font-size: 13px;
  line-height: 1.8;
  white-space: pre-wrap;
}

.placeholder-text {
  color: #8ea097 !important;
}

.page-actions {
  margin-top: 8px;
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.page-actions--left {
  justify-content: flex-start;
}

@media (max-width: 1100px) {
  .page-head {
    flex-direction: column;
  }

  .page-head-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .grid-panels {
    grid-template-columns: 1fr;
  }
}
</style>
