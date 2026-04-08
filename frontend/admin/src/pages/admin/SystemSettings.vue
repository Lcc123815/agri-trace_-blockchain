<template>
  <div class="page-wrap">
    <div class="page-head">
      <div>
        <h1>系统配置</h1>
        <p>这里统一维护平台基础信息与飞书推送配置，保存后会立即同步到后台。</p>
      </div>
    </div>

    <el-card shadow="never" class="panel-card">
      <el-form :model="form" label-width="112px" class="settings-form" autocomplete="off">
        <section class="settings-block">
          <div class="settings-block__head">
            <h3>基础信息</h3>
            <p>系统名称、Logo 与联系信息会同步展示在后台与公开页面。</p>
          </div>

          <el-form-item label="系统 Logo">
            <div class="logo-setting-row">
              <div class="logo-preview-card">
                <img
                  v-if="form.system_logo_url"
                  :src="getResourceUrl(form.system_logo_url)"
                  alt="系统 Logo"
                  class="logo-preview-image"
                />
                <div v-else class="logo-preview-fallback">
                  {{ form.system_name?.charAt(0) || '溯' }}
                </div>
              </div>
              <div class="logo-setting-copy">
                <el-upload
                  :show-file-list="false"
                  :auto-upload="false"
                  accept="image/*"
                  :on-change="uploadSystemLogo"
                  :disabled="!baseEditing"
                >
                  <el-button :loading="uploadingLogo" :disabled="!baseEditing">上传 Logo</el-button>
                </el-upload>
                <p>建议上传正方形图片，左上角与登录页会自动同步。</p>
              </div>
            </div>
          </el-form-item>

          <el-form-item label="二维码 Logo">
            <div class="logo-setting-row">
              <div class="qr-preview-card">
                <div class="qr-preview-grid"></div>
                <div class="qr-preview-mark">
                  <img
                    v-if="form.qr_logo_url"
                    :src="getResourceUrl(form.qr_logo_url)"
                    alt="二维码中心 Logo"
                    class="logo-preview-image"
                  />
                  <div v-else class="logo-preview-fallback logo-preview-fallback--qr">
                    {{ form.system_name?.charAt(0) || '溯' }}
                  </div>
                </div>
              </div>
              <div class="logo-setting-copy">
                <el-upload
                  :show-file-list="false"
                  :auto-upload="false"
                  accept="image/*"
                  :on-change="uploadQrLogo"
                  :disabled="!baseEditing"
                >
                  <el-button :loading="uploadingQrLogo" :disabled="!baseEditing">上传二维码 Logo</el-button>
                </el-upload>
                <p>建议上传透明背景 PNG，生成溯源码时会自动贴到二维码中心。</p>
              </div>
            </div>
          </el-form-item>

          <el-form-item label="系统名称">
            <el-input v-model="form.system_name" placeholder="输入系统名称" :disabled="!baseEditing" />
          </el-form-item>
          <el-form-item label="副标题">
            <el-input v-model="form.system_subtitle" placeholder="输入一句简短说明" :disabled="!baseEditing" />
          </el-form-item>
          <el-form-item label="单位名称">
            <el-input v-model="form.company_name" placeholder="输入平台所属单位" :disabled="!baseEditing" />
          </el-form-item>
          <el-form-item label="联系电话">
            <el-input v-model="form.contact_phone" placeholder="输入联系手机号或座机" :disabled="!baseEditing" />
          </el-form-item>
          <el-form-item label="联系邮箱">
            <el-input v-model="form.contact_email" placeholder="输入联系邮箱" :disabled="!baseEditing" />
          </el-form-item>

          <div class="section-actions">
            <el-button v-if="!baseEditing" @click="startBaseEditing">修改基础信息</el-button>
            <template v-else>
              <el-button @click="cancelBaseEditing">取消</el-button>
              <el-button type="primary" @click="saveBaseSettings()" :loading="baseSaving">保存基础信息</el-button>
            </template>
          </div>

          <el-form-item label="历史二维码">
            <div class="action-row">
              <el-button
                @click="rebuildQRCodes"
                :loading="rebuildingQRCodes"
                :disabled="baseEditing || feishuEditing"
              >
                重生成全部二维码
              </el-button>
              <span class="switch-text">上传新的二维码 Logo 后，可一键把历史溯源码全部重新生成。</span>
            </div>
          </el-form-item>
        </section>

        <section class="settings-block settings-block--split">
          <div class="settings-block__head">
            <h3>飞书推送</h3>
            <p>根据 skill 文档与后端接口，当前需要填写 Webhook 地址、签名密钥和开关状态。</p>
          </div>

          <el-form-item label="启用推送">
            <div class="switch-row">
              <el-switch v-model="form.feishu_push_enabled" @change="hasFeishuDraft = true" :disabled="!feishuEditing" />
              <span class="switch-text">开启后可使用飞书日报与测试消息能力</span>
            </div>
          </el-form-item>

          <el-form-item label="Webhook 地址">
            <el-input
              v-model="form.feishu_webhook_url"
              placeholder="https://open.feishu.cn/open-apis/bot/v2/hook/xxx"
              clearable
              @input="hasFeishuDraft = true"
              :disabled="!feishuEditing"
              name="feishu-webhook-url"
              autocomplete="off"
              autocapitalize="off"
              autocorrect="off"
              spellcheck="false"
              data-lpignore="true"
            />
          </el-form-item>

          <el-form-item label="签名密钥">
            <el-input
              v-model="form.feishu_webhook_secret"
              type="password"
              show-password
              placeholder="如机器人开启签名校验，请填写 secret"
              clearable
              @input="hasFeishuDraft = true"
              :disabled="!feishuEditing"
              name="feishu-webhook-secret"
              autocomplete="new-password"
              autocapitalize="off"
              autocorrect="off"
              spellcheck="false"
              data-lpignore="true"
            />
          </el-form-item>

          <el-form-item label="填写示例">
            <div class="hint-card">
              <code>{</code>
              <code>"feishu_webhook_url": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",</code>
              <code>"feishu_webhook_secret": "your-sign-secret",</code>
              <code>"feishu_push_enabled": true</code>
              <code>}</code>
            </div>
          </el-form-item>

          <el-form-item label="快速验证">
            <div class="action-row">
              <el-button @click="testFeishu" :loading="testingFeishu" :disabled="feishuEditing || !form.feishu_webhook_url">
                测试连通性
              </el-button>
              <el-button @click="pushStats" :loading="pushingFeishu" :disabled="feishuEditing || !form.feishu_webhook_url">
                推送统计报告
              </el-button>
              <span v-if="hasFeishuDraft" class="draft-tip">当前飞书配置有未保存修改，测试前会自动保存。</span>
            </div>
          </el-form-item>

          <div class="section-actions">
            <el-button v-if="!feishuEditing" @click="startFeishuEditing">修改飞书配置</el-button>
            <template v-else>
              <el-button @click="cancelFeishuEditing">取消</el-button>
              <el-button type="primary" @click="saveFeishuSettings()" :loading="feishuSaving">保存飞书配置</el-button>
            </template>
          </div>
        </section>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '@/api/http'
import { getResourceUrl } from '@/config'

interface SettingsForm {
  system_name: string
  system_subtitle: string
  system_logo_url: string
  qr_logo_url: string
  company_name: string
  contact_phone: string
  contact_email: string
  feishu_webhook_url: string
  feishu_webhook_secret: string
  feishu_push_enabled: boolean
}

const baseSaving = ref(false)
const feishuSaving = ref(false)
const uploadingLogo = ref(false)
const uploadingQrLogo = ref(false)
const testingFeishu = ref(false)
const pushingFeishu = ref(false)
const rebuildingQRCodes = ref(false)
const hasFeishuDraft = ref(false)
const baseEditing = ref(false)
const feishuEditing = ref(false)

const createForm = (): SettingsForm => ({
  system_name: '',
  system_subtitle: '',
  system_logo_url: '',
  qr_logo_url: '',
  company_name: '',
  contact_phone: '',
  contact_email: '',
  feishu_webhook_url: '',
  feishu_webhook_secret: '',
  feishu_push_enabled: false,
})

const form = ref<SettingsForm>(createForm())
const baseSnapshot = ref({
  system_name: '',
  system_subtitle: '',
  system_logo_url: '',
  qr_logo_url: '',
  company_name: '',
  contact_phone: '',
  contact_email: '',
})
const feishuSnapshot = ref({
  feishu_webhook_url: '',
  feishu_webhook_secret: '',
  feishu_push_enabled: false,
})

async function loadSettings() {
  const [baseRes, feishuRes] = await Promise.all([
    http.get('/admin/system-settings'),
    http.get('/admin/system-settings/feishu-config'),
  ])
  form.value = {
    system_name: baseRes.data.system_name || '',
    system_subtitle: baseRes.data.system_subtitle || '',
    system_logo_url: baseRes.data.system_logo_url || '',
    qr_logo_url: baseRes.data.qr_logo_url || '',
    company_name: baseRes.data.company_name || '',
    contact_phone: baseRes.data.contact_phone || '',
    contact_email: baseRes.data.contact_email || '',
    feishu_webhook_url: feishuRes.data.feishu_webhook_url || '',
    feishu_webhook_secret: feishuRes.data.feishu_webhook_secret || '',
    feishu_push_enabled: Boolean(feishuRes.data.feishu_push_enabled),
  }
  baseSnapshot.value = {
    system_name: form.value.system_name,
    system_subtitle: form.value.system_subtitle,
    system_logo_url: form.value.system_logo_url,
    qr_logo_url: form.value.qr_logo_url,
    company_name: form.value.company_name,
    contact_phone: form.value.contact_phone,
    contact_email: form.value.contact_email,
  }
  feishuSnapshot.value = {
    feishu_webhook_url: form.value.feishu_webhook_url,
    feishu_webhook_secret: form.value.feishu_webhook_secret,
    feishu_push_enabled: form.value.feishu_push_enabled,
  }
  baseEditing.value = false
  feishuEditing.value = false
  hasFeishuDraft.value = false
}

function startBaseEditing() {
  baseSnapshot.value = {
    system_name: form.value.system_name,
    system_subtitle: form.value.system_subtitle,
    system_logo_url: form.value.system_logo_url,
    qr_logo_url: form.value.qr_logo_url,
    company_name: form.value.company_name,
    contact_phone: form.value.contact_phone,
    contact_email: form.value.contact_email,
  }
  baseEditing.value = true
}

function cancelBaseEditing() {
  form.value = {
    ...form.value,
    ...baseSnapshot.value,
  }
  baseEditing.value = false
}

function startFeishuEditing() {
  feishuSnapshot.value = {
    feishu_webhook_url: form.value.feishu_webhook_url,
    feishu_webhook_secret: form.value.feishu_webhook_secret,
    feishu_push_enabled: form.value.feishu_push_enabled,
  }
  feishuEditing.value = true
}

function cancelFeishuEditing() {
  form.value = {
    ...form.value,
    ...feishuSnapshot.value,
  }
  hasFeishuDraft.value = false
  feishuEditing.value = false
}

async function uploadAsset(
  uploadFile: any,
  options: {
    endpoint: string
    field: 'system_logo_url' | 'qr_logo_url'
    loading: typeof uploadingLogo | typeof uploadingQrLogo
    successText: string
  },
) {
  if (!uploadFile?.raw || options.loading.value) {
    return
  }

  options.loading.value = true
  try {
    const data = new FormData()
    data.append('file', uploadFile.raw)
    const res = await http.post(options.endpoint, data, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    form.value[options.field] = res.data[options.field] || ''
    ElMessage.success(options.successText)
    window.dispatchEvent(new CustomEvent('admin-settings-updated'))
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || 'Logo 上传失败')
  } finally {
    options.loading.value = false
  }
}

async function uploadSystemLogo(uploadFile: any) {
  await uploadAsset(uploadFile, {
    endpoint: '/admin/system-settings/logo',
    field: 'system_logo_url',
    loading: uploadingLogo,
    successText: '系统 Logo 已更新',
  })
}

async function uploadQrLogo(uploadFile: any) {
  await uploadAsset(uploadFile, {
    endpoint: '/admin/system-settings/qr-logo',
    field: 'qr_logo_url',
    loading: uploadingQrLogo,
    successText: '二维码 Logo 已更新',
  })
}

async function saveBaseSettings(showMessage = true) {
  baseSaving.value = true
  try {
    const basePayload = {
      system_name: form.value.system_name,
      system_subtitle: form.value.system_subtitle,
      system_logo_url: form.value.system_logo_url,
      qr_logo_url: form.value.qr_logo_url,
      company_name: form.value.company_name,
      contact_phone: form.value.contact_phone,
      contact_email: form.value.contact_email,
    }
    await http.put('/admin/system-settings', basePayload)
    baseEditing.value = false
    if (showMessage) {
      ElMessage.success('基础信息已保存')
    }
    window.dispatchEvent(new CustomEvent('admin-settings-updated'))
    await loadSettings()
    return true
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
    return false
  } finally {
    baseSaving.value = false
  }
}

async function saveFeishuSettings(showMessage = true) {
  feishuSaving.value = true
  try {
    const feishuPayload = {
      feishu_webhook_url: form.value.feishu_webhook_url,
      feishu_webhook_secret: form.value.feishu_webhook_secret,
      feishu_push_enabled: form.value.feishu_push_enabled,
    }
    await http.put('/admin/system-settings/feishu-config', feishuPayload)
    hasFeishuDraft.value = false
    feishuEditing.value = false
    if (showMessage) {
      ElMessage.success('飞书配置已保存')
    }
    await loadSettings()
    return true
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
    return false
  } finally {
    feishuSaving.value = false
  }
}

async function ensureFeishuSaved() {
  if (!hasFeishuDraft.value) {
    return true
  }

  const ok = await saveFeishuSettings(false)
  if (ok) {
    ElMessage.success('飞书配置已自动保存')
  }
  return ok
}

async function testFeishu() {
  if (!(await ensureFeishuSaved())) {
    return
  }

  testingFeishu.value = true
  try {
    const { data } = await http.post('/admin/system-settings/feishu/test')
    ElMessage.success(data?.message || '测试消息已发送')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || error?.response?.data?.message || '测试失败')
  } finally {
    testingFeishu.value = false
  }
}

async function pushStats() {
  if (!(await ensureFeishuSaved())) {
    return
  }

  pushingFeishu.value = true
  try {
    const { data } = await http.post('/admin/system-settings/feishu/push-stats')
    ElMessage.success(data?.message || '统计报告已推送')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || error?.response?.data?.message || '推送失败')
  } finally {
    pushingFeishu.value = false
  }
}

async function rebuildQRCodes() {
  await ElMessageBox.confirm(
    '将按当前二维码 Logo 配置重生成所有历史溯源码，是否继续？',
    '重生成二维码',
    {
      type: 'warning',
      confirmButtonText: '继续',
      cancelButtonText: '取消',
    },
  )

  rebuildingQRCodes.value = true
  try {
    const { data } = await http.post('/admin/system-settings/rebuild-qrcodes')
    ElMessage.success(data?.message || '历史二维码已重生成')
  } catch (error: any) {
    if (error?.message === 'cancel') {
      return
    }
    ElMessage.error(error?.response?.data?.detail || error?.response?.data?.message || '重生成失败')
  } finally {
    rebuildingQRCodes.value = false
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
  border: 1px solid rgba(214, 225, 220, 0.8);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.74);
  backdrop-filter: blur(18px);
}

.settings-form {
  max-width: 760px;
}

.section-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 6px;
}

.settings-block {
  padding: 6px 0 2px;
}

.settings-block--split {
  margin-top: 8px;
  padding-top: 24px;
  border-top: 1px solid rgba(226, 234, 230, 0.9);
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

.logo-setting-row {
  display: flex;
  align-items: center;
  gap: 18px;
}

.logo-preview-card {
  width: 74px;
  height: 74px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: rgba(244, 248, 246, 0.92);
  border: 1px solid rgba(214, 225, 220, 0.95);
}

.qr-preview-card {
  position: relative;
  width: 92px;
  height: 92px;
  border-radius: 24px;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.94);
  border: 1px solid rgba(214, 225, 220, 0.95);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.9);
}

.qr-preview-grid {
  position: absolute;
  inset: 12px;
  border-radius: 16px;
  background:
    linear-gradient(90deg, rgba(48, 88, 75, 0.08) 50%, transparent 50%) 0 0 / 12px 12px,
    linear-gradient(rgba(48, 88, 75, 0.08) 50%, transparent 50%) 0 0 / 12px 12px;
}

.qr-preview-mark {
  position: absolute;
  inset: 28px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: 0 6px 18px rgba(34, 48, 43, 0.08);
}

.logo-preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.logo-preview-fallback {
  font-size: 28px;
  font-weight: 700;
  color: #30584b;
}

.logo-preview-fallback--qr {
  font-size: 20px;
}

.logo-setting-copy {
  display: grid;
  gap: 10px;
}

.logo-setting-copy p,
.switch-text {
  margin: 0;
  color: #7c8e86;
  font-size: 12px;
  line-height: 1.6;
}

.switch-row,
.action-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.draft-tip {
  color: #7c8e86;
  font-size: 12px;
  line-height: 1.6;
}

.hint-card {
  width: 100%;
  display: grid;
  gap: 4px;
  padding: 14px 16px;
  border-radius: 16px;
  border: 1px solid rgba(214, 225, 220, 0.9);
  background: rgba(248, 250, 249, 0.88);
}

.hint-card code {
  color: #395247;
  font-size: 12px;
  font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace;
  white-space: pre-wrap;
  word-break: break-all;
}

.page-actions {
  margin-top: 8px;
  display: flex;
  justify-content: flex-end;
}
</style>
