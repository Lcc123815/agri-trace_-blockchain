<template>
  <view class="page-shell tab-page-shell profile-page">
    <view class="profile-top">
      <view class="profile-nav">我的</view>
      <view class="profile-user-card" @click="openProfileManage('form')">
        <view class="profile-user-card__main">
          <view class="profile-user-card__avatar-wrap">
            <image
              v-if="profileForm.avatar_url"
              :src="toAbsoluteUrl(profileForm.avatar_url)"
              mode="aspectFill"
              class="profile-user-card__avatar"
            />
            <view v-else class="profile-user-card__avatar profile-user-card__avatar--placeholder">
              {{ displayName.slice(0, 1) || '我' }}
            </view>
          </view>
          <view class="profile-user-card__copy">
            <view class="profile-user-card__name">{{ displayName }}</view>
            <view class="profile-user-card__meta">{{ roleLabel }} · {{ greetingText }}</view>
            <view class="profile-user-card__desc">{{ companyText }}</view>
          </view>
        </view>
        <view class="profile-user-card__status">{{ profileCompletionLabel }}</view>
      </view>
    </view>

    <view class="profile-assets">
      <view class="profile-assets__item">
        <text class="profile-assets__value">{{ pendingRequestCount }}</text>
        <text class="profile-assets__label">待审核</text>
      </view>
      <view class="profile-assets__item">
        <text class="profile-assets__value">{{ approvedRequestCount }}</text>
        <text class="profile-assets__label">已通过</text>
      </view>
      <view class="profile-assets__item">
        <text class="profile-assets__value">{{ requestHistory.length }}</text>
        <text class="profile-assets__label">申请记录</text>
      </view>
    </view>

    <view class="surface-card profile-service-card">
      <view class="profile-panel__title">我的服务</view>
      <view class="profile-service-grid">
        <view class="profile-service-item" @click="submitAvatarChange">
          <view class="profile-service-item__icon profile-service-item__icon--avatar"></view>
          <text class="profile-service-item__label">换头像</text>
        </view>
        <view class="profile-service-item" @click="openProfileManage('form')">
          <view class="profile-service-item__icon profile-service-item__icon--edit"></view>
          <text class="profile-service-item__label">改资料</text>
        </view>
        <view class="profile-service-item" @click="openProfileManage('history')">
          <view class="profile-service-item__icon profile-service-item__icon--history"></view>
          <text class="profile-service-item__label">申请记录</text>
        </view>
        <view class="profile-service-item" @click="logout">
          <view class="profile-service-item__icon profile-service-item__icon--logout"></view>
          <text class="profile-service-item__label">退出登录</text>
        </view>
      </view>
    </view>

    <view class="surface-card profile-menu-card">
      <view class="profile-panel__title">资料与账号</view>
      <view class="profile-menu-list">
        <view class="profile-menu-item" @click="openProfileManage('form')">
          <view class="profile-menu-item__left">
            <view class="profile-menu-item__title">基础资料</view>
            <view class="profile-menu-item__desc">姓名、单位、电话</view>
          </view>
          <view class="profile-menu-item__right">{{ profileCompletionLabel }}</view>
        </view>
        <view class="profile-menu-item" @click="submitAvatarChange">
          <view class="profile-menu-item__left">
            <view class="profile-menu-item__title">头像设置</view>
            <view class="profile-menu-item__desc">选图后自动发起头像审核申请</view>
          </view>
          <view class="profile-menu-item__right">去上传</view>
        </view>
        <view class="profile-menu-item" @click="openProfileManage('history')">
          <view class="profile-menu-item__left">
            <view class="profile-menu-item__title">最近审核状态</view>
            <view class="profile-menu-item__desc">查看最近一次资料申请结果</view>
          </view>
          <view class="profile-menu-item__right">{{ latestRequestLabel }}</view>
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
const pendingRequestCount = computed(() => requestHistory.value.filter((item) => item.status === 'pending').length)
const approvedRequestCount = computed(() => requestHistory.value.filter((item) => item.status === 'approved').length)
const companyText = computed(() => profileForm.company_name?.trim() || '还没填写单位信息')
const latestRequestLabel = computed(() => {
  const latest = requestHistory.value[0]
  return latest ? requestStatusLabel(latest.status) : '暂无'
})
const profileCompletionLabel = computed(() => {
  const fields = [profileForm.avatar_url, profileForm.real_name, profileForm.company_name, profileForm.contact_phone]
  const filledCount = fields.filter((item) => String(item || '').trim()).length
  return filledCount >= 4 ? '已完善' : '待完善'
})
const greetingText = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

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

function submitAvatarChange() {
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
        const nextAvatarUrl = data.avatar_url || ''
        if (!nextAvatarUrl) {
          throw new Error('头像上传失败')
        }
        profileForm.avatar_url = nextAvatarUrl
        /*
        2026-03-19
        用户明确要求“换头像”不要再多点一步提交。
        这里上传成功后直接复用资料变更申请接口，把当前资料连同新头像一起提交审核。
        后面如果继续拆接口，至少要保留“选图即发起申请”这个交互，不要改回双步骤。
        */
        await post('/api/profile-change-requests', {
          avatar_url: nextAvatarUrl,
          real_name: profileForm.real_name,
          company_name: profileForm.company_name,
          contact_phone: profileForm.contact_phone,
          reason: '更新头像',
        })
        uni.showToast({ title: '头像申请已提交', icon: 'success' })
        await loadRequestHistory()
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
    'request-card__status--pending': status === 'pending',
    'request-card__status--approved': status === 'approved',
    'request-card__status--rejected': status === 'rejected',
  }
}

function logout() {
  clearSession()
  uni.reLaunch({ url: '/pages/login/index' })
}

function openProfileManage(mode) {
  uni.navigateTo({
    url: `/pages/profile/manage?mode=${encodeURIComponent(mode)}`,
  })
}
</script>

<style scoped lang="scss">
.profile-page {
  padding-top: 0;
}

.profile-top {
  margin: 0 -28rpx;
  padding: 24rpx 28rpx 128rpx;
  background: linear-gradient(180deg, #1877ff 0%, #39a8ff 100%);
}

.profile-nav {
  text-align: center;
  color: #ffffff;
  font-size: 34rpx;
  font-weight: 700;
}

.profile-user-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
  margin-top: 26rpx;
  padding: 30rpx 28rpx;
  border-radius: 30rpx;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(247, 251, 255, 0.98) 100%);
  box-shadow: 0 22rpx 44rpx rgba(8, 74, 147, 0.16);
}

.profile-user-card__main {
  display: flex;
  align-items: center;
  gap: 20rpx;
  min-width: 0;
  flex: 1;
}

.profile-user-card__avatar {
  width: 104rpx;
  height: 104rpx;
  border-radius: 50%;
  background: #dfeeff;
}

.profile-user-card__avatar--placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #1877ff;
  font-size: 42rpx;
  font-weight: 700;
}

.profile-user-card__copy {
  min-width: 0;
  flex: 1;
}

.profile-user-card__name {
  color: #1b2d42;
  font-size: 40rpx;
  font-weight: 700;
  line-height: 1.2;
}

.profile-user-card__meta,
.profile-user-card__desc {
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.6;
  color: #6b7d92;
}

.profile-user-card__desc {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.profile-user-card__status {
  flex: 0 0 auto;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: #edf5ff;
  color: #1877ff;
  font-size: 22rpx;
}

.profile-assets {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0;
  margin-top: -82rpx;
  margin-bottom: 18rpx;
  overflow: hidden;
  border-radius: 26rpx;
  background: #ffffff;
  box-shadow: 0 18rpx 36rpx rgba(27, 72, 122, 0.08);
}

.profile-assets__item {
  display: grid;
  gap: 8rpx;
  padding: 26rpx 12rpx 22rpx;
  text-align: center;
}

.profile-assets__item + .profile-assets__item {
  border-left: 1rpx solid #edf1f7;
}

.profile-assets__value {
  color: #1e2f45;
  font-size: 38rpx;
  font-weight: 700;
  line-height: 1;
}

.profile-assets__label {
  color: #7c8da1;
  font-size: 22rpx;
}

.profile-service-card,
.profile-menu-card {
  margin-top: 18rpx;
}

.profile-panel__title {
  color: #1f2f43;
  font-size: 30rpx;
  font-weight: 700;
}

.profile-panel__desc {
  margin-top: 10rpx;
  color: #7e8fa2;
  font-size: 23rpx;
  line-height: 1.7;
}

.profile-service-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10rpx;
  margin-top: 22rpx;
}

.profile-service-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  padding: 16rpx 6rpx 10rpx;
}

.profile-service-item__icon {
  position: relative;
  width: 72rpx;
  height: 72rpx;
  border-radius: 24rpx;
  background: linear-gradient(180deg, #eff6ff 0%, #e2f0ff 100%);
}

.profile-service-item__icon::before,
.profile-service-item__icon::after {
  position: absolute;
  content: '';
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}

.profile-service-item__icon--avatar::before {
  width: 18rpx;
  height: 18rpx;
  margin-top: -10rpx;
  border-radius: 50%;
  background: #1877ff;
}

.profile-service-item__icon--avatar::after {
  width: 30rpx;
  height: 16rpx;
  margin-top: 12rpx;
  border-radius: 16rpx 16rpx 10rpx 10rpx;
  background: #1877ff;
}

.profile-service-item__icon--edit::before {
  width: 30rpx;
  height: 8rpx;
  background: #1877ff;
  transform: translate(-50%, -50%) rotate(-35deg);
  border-radius: 8rpx;
}

.profile-service-item__icon--edit::after {
  width: 12rpx;
  height: 12rpx;
  margin-left: 12rpx;
  margin-top: -10rpx;
  background: #1877ff;
  transform: translate(-50%, -50%) rotate(-35deg);
  clip-path: polygon(0 50%, 100% 0, 100% 100%);
}

.profile-service-item__icon--history::before {
  width: 30rpx;
  height: 30rpx;
  border: 4rpx solid #1877ff;
  border-radius: 50%;
}

.profile-service-item__icon--history::after {
  width: 4rpx;
  height: 14rpx;
  margin-top: -2rpx;
  background: #1877ff;
  box-shadow: 8rpx 8rpx 0 0 #1877ff;
  transform-origin: center bottom;
}

.profile-service-item__icon--logout::before {
  width: 28rpx;
  height: 28rpx;
  border: 4rpx solid #1877ff;
  border-right-color: transparent;
  border-radius: 50%;
}

.profile-service-item__icon--logout::after {
  width: 0;
  height: 0;
  margin-left: 16rpx;
  border-top: 8rpx solid transparent;
  border-bottom: 8rpx solid transparent;
  border-left: 12rpx solid #1877ff;
}

.profile-service-item__label {
  color: #5b6d83;
  font-size: 21rpx;
  text-align: center;
}

.profile-menu-list {
  margin-top: 12rpx;
}

.profile-menu-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding: 24rpx 0;
  border-top: 1rpx solid #edf1f6;
}

.profile-menu-item:first-child {
  border-top: 0;
}

.profile-menu-item__left {
  min-width: 0;
  flex: 1;
}

.profile-menu-item__title {
  color: #1f2f43;
  font-size: 28rpx;
  font-weight: 600;
}

.profile-menu-item__desc {
  margin-top: 8rpx;
  color: #8696a8;
  font-size: 22rpx;
  line-height: 1.6;
}

.profile-menu-item__right {
  color: #1877ff;
  font-size: 22rpx;
  white-space: nowrap;
}

@media (max-width: 560px) {
  .profile-top {
    padding-bottom: 118rpx;
  }

  .profile-user-card {
    align-items: flex-start;
    padding: 26rpx 22rpx;
  }

  .profile-user-card__avatar {
    width: 92rpx;
    height: 92rpx;
  }

  .profile-user-card__name {
    font-size: 36rpx;
  }

  .profile-assets__value {
    font-size: 34rpx;
  }

  .profile-service-grid {
    gap: 6rpx;
  }

}
</style>
