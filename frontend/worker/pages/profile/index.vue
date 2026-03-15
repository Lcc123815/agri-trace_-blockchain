<template>
  <view class="page-shell tab-page-shell">
    <view class="hero-plain">
      <view class="hero-plain__meta">我的资料</view>
      <view class="hero-plain__title">{{ displayName }}</view>
      <view class="hero-plain__desc">把姓名、单位、电话补全，后面填写时会自动带上。</view>
    </view>

    <view class="surface-card profile-card">
      <view class="section-head">
        <view>
          <view class="section-title">基础信息</view>
          <view class="section-desc">这些资料会跟着当前账号进入提交记录。</view>
        </view>
        <view class="section-tag">{{ roleLabel }}</view>
      </view>

      <view class="field-grid">
        <view class="field">
          <view class="label">真实头像</view>
          <view class="avatar-editor">
            <image
              v-if="profileForm.avatar_url"
              :src="toAbsoluteUrl(profileForm.avatar_url)"
              mode="aspectFill"
              class="avatar-editor__image"
            />
            <view v-else class="avatar-editor__placeholder">上传头像</view>
            <button class="ghost-btn avatar-editor__button" :loading="uploadingAvatar" @click="chooseAvatar">
              {{ profileForm.avatar_url ? '重新上传' : '选择头像' }}
            </button>
          </view>
        </view>
        <view class="field">
          <view class="label">姓名</view>
          <input
            v-model="profileForm.real_name"
            class="input"
            placeholder="请输入你的姓名"
            placeholder-class="input-placeholder"
          />
        </view>
        <view class="field">
          <view class="label">单位名称</view>
          <input
            v-model="profileForm.company_name"
            class="input"
            placeholder="请输入农场、车队、工厂或门店名"
            placeholder-class="input-placeholder"
          />
        </view>
        <view class="field">
          <view class="label">联系电话</view>
          <input
            v-model="profileForm.contact_phone"
            class="input"
            type="number"
            placeholder="请输入联系电话"
            placeholder-class="input-placeholder"
          />
        </view>
        <view class="field">
          <view class="label">申请说明</view>
          <textarea
            v-model="profileForm.reason"
            class="textarea"
            placeholder="可简单说明为什么需要修改这些信息"
            placeholder-class="input-placeholder"
          />
        </view>
      </view>

      <button class="primary-btn save-btn" :loading="savingProfile" @click="saveProfile">
        提交修改申请
      </button>
      <button class="ghost-btn logout-btn" @click="logout">退出登录</button>
    </view>

    <view class="surface-card history-card">
      <view class="section-head">
        <view>
          <view class="section-title">申请记录</view>
          <view class="section-desc">资料修改需要管理员审核，审核通过后才会生效。</view>
        </view>
      </view>

      <view v-if="loadingRequests" class="empty-block">加载中...</view>
      <view v-else-if="!requestHistory.length" class="empty-block">暂无申请记录</view>
      <view v-else class="list-stack">
        <view v-for="item in requestHistory" :key="item.id" class="request-card">
          <view class="request-card__head">
            <view class="status-pill" :class="requestStatusClass(item.status)">{{ requestStatusLabel(item.status) }}</view>
            <view class="subtle-text">{{ item.created_at }}</view>
          </view>
          <view class="subtle-text">姓名：{{ item.real_name || '-' }}</view>
          <view class="subtle-text">单位：{{ item.company_name || '-' }}</view>
          <view class="subtle-text">电话：{{ item.contact_phone || '-' }}</view>
          <view v-if="item.review_comment" class="subtle-text">审核意见：{{ item.review_comment }}</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { get, post, uploadSingle } from '../../common/http'
import { clearSession, getUser, mergeUserProfile } from '../../common/auth'
import { toAbsoluteUrl } from '../../common/config'
import { ROLE_LABELS } from '../../common/roles'

const user = ref(null)
const savingProfile = ref(false)
const uploadingAvatar = ref(false)
const loadingRequests = ref(false)
const requestHistory = ref([])
const profileForm = reactive({
  avatar_url: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
  reason: '',
})

const roleLabel = computed(() => ROLE_LABELS[user.value?.role] || '业务角色')
const displayName = computed(() => profileForm.real_name?.trim() || user.value?.username || '未登录用户')

onMounted(async () => {
  const currentUser = getUser()
  if (!currentUser) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  user.value = currentUser
  syncProfileForm(currentUser)
  await Promise.all([refreshCurrentUser(), loadRequestHistory()])
})

function syncProfileForm(currentUser) {
  profileForm.avatar_url = currentUser?.avatar_url || ''
  profileForm.real_name = currentUser?.real_name || ''
  profileForm.company_name = currentUser?.company_name || ''
  profileForm.contact_phone = currentUser?.contact_phone || ''
  profileForm.reason = ''
}

async function refreshCurrentUser() {
  try {
    const latestUser = await get('/api/auth/me')
    user.value = mergeUserProfile(latestUser)
    syncProfileForm(user.value)
  } catch (error) {
    uni.showToast({ title: error?.detail || '获取资料失败', icon: 'none' })
  }
}

async function saveProfile() {
  savingProfile.value = true
  try {
    /*
    2026-03-12
    我的页面是用户自己维护资料的唯一入口。
    保存后要立即回写本地缓存，否则提交页拿到的还是旧姓名和电话。
    */
    await post('/api/profile-change-requests', {
      avatar_url: profileForm.avatar_url,
      real_name: profileForm.real_name,
      company_name: profileForm.company_name,
      contact_phone: profileForm.contact_phone,
      reason: profileForm.reason,
    })
    profileForm.reason = ''
    uni.showToast({ title: '申请已提交', icon: 'success' })
    await loadRequestHistory()
  } catch (error) {
    uni.showToast({ title: error?.detail || '提交失败', icon: 'none' })
  } finally {
    savingProfile.value = false
  }
}

async function loadRequestHistory() {
  loadingRequests.value = true
  try {
    requestHistory.value = await get('/api/profile-change-requests/me')
  } catch (error) {
    uni.showToast({ title: error?.detail || '加载申请记录失败', icon: 'none' })
  } finally {
    loadingRequests.value = false
  }
}

function chooseAvatar() {
  uni.chooseImage({
    count: 1,
    success: async ({ tempFilePaths }) => {
      const filePath = tempFilePaths?.[0]
      if (!filePath) {
        return
      }
      uploadingAvatar.value = true
      try {
        const data = await uploadSingle('/api/profile-change-requests/avatar-upload', filePath)
        profileForm.avatar_url = data.avatar_url || ''
        uni.showToast({ title: '头像已上传', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error?.detail || '头像上传失败', icon: 'none' })
      } finally {
        uploadingAvatar.value = false
      }
    },
  })
}

function requestStatusLabel(status) {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已驳回',
  }
  return map[status] || status
}

function requestStatusClass(status) {
  return {
    'status-pill--pending': status === 'pending',
    'status-pill--approved': status === 'approved',
    'status-pill--rejected': status === 'rejected',
  }
}

function logout() {
  clearSession()
  uni.reLaunch({ url: '/pages/login/index' })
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

.profile-card {
  margin-top: 18rpx;
}

.field-grid {
  display: grid;
  gap: 22rpx;
}

.save-btn {
  margin-top: 24rpx;
}

.logout-btn {
  margin-top: 16rpx;
}

.history-card {
  margin-top: 18rpx;
}

.request-card {
  padding: 20rpx 18rpx;
  border-radius: 18rpx;
  background: #f8fbfa;
  border: 1rpx solid #e3eee9;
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

.request-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
  margin-bottom: 10rpx;
}

:deep(.status-pill--pending) {
  background: #fff3e6;
  color: #d77a2f;
}

:deep(.status-pill--approved) {
  background: #e8f6ef;
  color: #4f9b76;
}

:deep(.status-pill--rejected) {
  background: #fdecea;
  color: #d35a52;
}
</style>
