<template>
  <view class="page-shell">
    <view class="hero-plain">
      <view class="hero-plain__meta">平台入驻</view>
      <view class="hero-plain__title">{{ inviteInfo.role ? `${roleLabel(inviteInfo.role)}入驻` : '入驻申请' }}</view>
      <view class="hero-plain__desc">
        {{ inviteInfo.role ? `申请角色：${roleLabel(inviteInfo.role)}` : '请填写资料并提交给管理员审核。' }}
      </view>
    </view>

    <view class="surface-card">
      <view class="section-title">入驻资料</view>
      <view class="section-desc">管理员审核通过后，会按邀请角色为你开通账号。</view>

      <view class="field-grid">
        <view class="field">
          <view class="label">真实头像</view>
          <view class="avatar-editor">
            <image
              v-if="form.avatar_url"
              :src="toAbsoluteUrl(form.avatar_url)"
              mode="aspectFill"
              class="avatar-editor__image"
            />
            <view v-else class="avatar-editor__placeholder">上传头像</view>
            <button class="ghost-btn avatar-editor__button" :loading="uploadingAvatar" @click="chooseAvatar">
              {{ form.avatar_url ? '重新上传' : '选择头像' }}
            </button>
          </view>
        </view>
        <view class="field">
          <view class="label">登录账号</view>
          <input v-model="form.username" class="input" placeholder="请设置登录账号" />
        </view>
        <view class="field">
          <view class="label">登录密码</view>
          <input v-model="form.password" password class="input" placeholder="请设置登录密码" />
        </view>
        <view class="field">
          <view class="label">姓名</view>
          <input v-model="form.real_name" class="input" placeholder="请输入姓名" />
        </view>
        <view class="field">
          <view class="label">单位名称</view>
          <input v-model="form.company_name" class="input" placeholder="请输入单位名称" />
        </view>
        <view class="field">
          <view class="label">联系电话</view>
          <input v-model="form.contact_phone" type="number" class="input" placeholder="请输入联系电话" />
        </view>
      </view>

      <button class="primary-btn save-btn" :loading="submitting" @click="submitApplication">提交入驻申请</button>
    </view>
  </view>
</template>

<script setup>
import { onLoad } from '@dcloudio/uni-app'
import { reactive, ref } from 'vue'
import { get, post, uploadSingle } from '../../common/http'
import { toAbsoluteUrl } from '../../common/config'
import { ROLE_LABELS } from '../../common/roles'

const token = ref('')
const submitting = ref(false)
const uploadingAvatar = ref(false)
const inviteInfo = ref({})
const form = reactive({
  avatar_url: '',
  username: '',
  password: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
})

onLoad(async (options) => {
  token.value = options?.token || ''
  if (!token.value) {
    uni.showToast({ title: '邀请链接无效', icon: 'none' })
    return
  }
  await loadInvite()
})

async function loadInvite() {
  try {
    inviteInfo.value = await get(`/api/onboarding/invites/${token.value}`)
  } catch (error) {
    uni.showToast({ title: error?.detail || '邀请链接无效', icon: 'none', duration: 2500 })
  }
}

async function submitApplication() {
  if (!form.username || !form.password || !form.real_name || !form.company_name || !form.contact_phone) {
    uni.showToast({ title: '请填写完整资料', icon: 'none' })
    return
  }
  submitting.value = true
  try {
    await post(`/api/onboarding/invites/${token.value}/apply`, form)
    uni.showToast({ title: '申请已提交', icon: 'success' })
  } catch (error) {
    uni.showToast({ title: error?.detail || '提交失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function chooseAvatar() {
  uni.chooseImage({
    count: 1,
    success: async ({ tempFilePaths }) => {
      const filePath = tempFilePaths?.[0]
      if (!filePath || !token.value) {
        return
      }
      uploadingAvatar.value = true
      try {
        const data = await uploadSingle(`/api/onboarding/invites/${token.value}/avatar-upload`, filePath)
        form.avatar_url = data.avatar_url || ''
        uni.showToast({ title: '头像已上传', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error?.detail || '头像上传失败', icon: 'none' })
      } finally {
        uploadingAvatar.value = false
      }
    },
  })
}

function roleLabel(role) {
  return ROLE_LABELS[role] || role
}
</script>

<style scoped lang="scss">
.hero-plain {
  padding: 6rpx 4rpx 10rpx;
}

.hero-plain__meta {
  font-size: 24rpx;
  color: #7e9f98;
}

.hero-plain__title {
  margin-top: 14rpx;
  font-size: 50rpx;
  line-height: 1.14;
  font-weight: 700;
  color: #18392f;
}

.hero-plain__desc {
  margin-top: 14rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: #8aa29b;
}

.field-grid {
  display: grid;
  gap: 22rpx;
}

.save-btn {
  margin-top: 24rpx;
}

.avatar-editor {
  display: flex;
  align-items: center;
  gap: 20rpx;
  margin-top: 16rpx;
}

.avatar-editor__image,
.avatar-editor__placeholder {
  width: 112rpx;
  height: 112rpx;
  border-radius: 50%;
}

.avatar-editor__image {
  background: #eaf2ee;
}

.avatar-editor__placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #eef5f1;
  color: #88a097;
  font-size: 22rpx;
}

.avatar-editor__button {
  min-width: 180rpx;
}
</style>
