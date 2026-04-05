<template>
  <view class="page-shell profile-manage-page">
    <view class="surface-card profile-manage-tabs">
      <view class="profile-manage-tabs__row">
        <view
          class="profile-manage-tabs__item"
          :class="{ 'profile-manage-tabs__item--active': activeTab === 'form' }"
          @click="setTab('form')"
        >
          编辑资料
        </view>
        <view
          class="profile-manage-tabs__item"
          :class="{ 'profile-manage-tabs__item--active': activeTab === 'history' }"
          @click="setTab('history')"
        >
          申请记录
        </view>
      </view>
    </view>

    <view v-if="activeTab === 'form'" class="surface-card profile-manage-card">
      <view class="profile-panel__title">编辑资料</view>
      <view class="profile-panel__desc">改完后提交申请，管理员通过后才会正式生效。</view>

      <view class="profile-form-panel">
        <view class="profile-field-list">
          <view class="profile-field-item">
            <view class="profile-field-item__label">姓名</view>
            <input
              v-model="profileForm.real_name"
              class="profile-field-item__input"
              placeholder="请输入你的姓名"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="profile-field-item">
            <view class="profile-field-item__label">单位名称</view>
            <input
              v-model="profileForm.company_name"
              class="profile-field-item__input"
              placeholder="请输入农场、车队、工厂或门店名"
              placeholder-class="input-placeholder"
            />
          </view>
          <view class="profile-field-item">
            <view class="profile-field-item__label">联系电话</view>
            <input
              v-model="profileForm.contact_phone"
              class="profile-field-item__input"
              type="number"
              placeholder="请输入联系电话"
              placeholder-class="input-placeholder"
            />
          </view>
        </view>

        <view class="profile-reason-block">
          <view class="profile-reason-block__label">申请说明</view>
          <textarea
            v-model="profileForm.reason"
            class="textarea profile-reason-block__textarea"
            placeholder="例如：更换门店联系电话、补齐姓名信息"
            placeholder-class="input-placeholder"
          />
        </view>
      </view>

      <button class="primary-btn profile-submit-btn" :loading="savingProfile" @click="saveProfile">提交修改申请</button>
    </view>

    <view v-else class="surface-card profile-manage-card">
      <view class="profile-panel__title">申请记录</view>
      <view class="profile-panel__desc">这里只放你自己的资料修改记录。</view>

      <view v-if="loadingRequests" class="empty-block">加载中...</view>
      <view v-else-if="!requestHistory.length" class="empty-block">暂无申请记录</view>
      <view v-else class="list-stack">
        <view v-for="item in requestHistory" :key="item.id" class="request-card">
          <view class="request-card__head">
            <view class="request-card__status" :class="requestStatusClass(item.status)">{{ requestStatusLabel(item.status) }}</view>
            <view class="request-card__time">{{ item.created_at }}</view>
          </view>
          <view class="request-card__line">
            <text>姓名</text>
            <text>{{ item.real_name || '-' }}</text>
          </view>
          <view class="request-card__line">
            <text>单位</text>
            <text>{{ item.company_name || '-' }}</text>
          </view>
          <view class="request-card__line">
            <text>电话</text>
            <text>{{ item.contact_phone || '-' }}</text>
          </view>
          <view v-if="item.review_comment" class="request-card__comment">审核意见：{{ item.review_comment }}</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get, post } from '../../common/http'
import { getUser, mergeUserProfile } from '../../common/auth'

const activeTab = ref('form')
const savingProfile = ref(false)
const loadingRequests = ref(false)
const requestHistory = ref([])
const profileForm = reactive({
  avatar_url: '',
  real_name: '',
  company_name: '',
  contact_phone: '',
  reason: '',
})

onLoad(async (options) => {
  const currentUser = getUser()
  if (!currentUser) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  syncProfileForm(currentUser)
  if (options?.mode === 'history') {
    activeTab.value = 'history'
  }
  await Promise.all([refreshCurrentUser(), loadRequestHistory()])
})

function setTab(tab) {
  activeTab.value = tab
}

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
    syncProfileForm(mergeUserProfile(latestUser))
  } catch (error) {
    uni.showToast({ title: error?.detail || '获取资料失败', icon: 'none' })
  }
}

async function saveProfile() {
  savingProfile.value = true
  try {
    /*
    2026-03-19
    编辑资料已经拆到独立页面，但提交接口仍然走同一条资料变更申请。
    这样首页保持轻量，资料编辑也不会丢掉原有审核链路。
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
    activeTab.value = 'history'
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
</script>

<style scoped lang="scss">
.profile-manage-page {
  padding-top: 18rpx;
}

.profile-manage-tabs,
.profile-manage-card {
  margin-top: 18rpx;
}

.profile-manage-tabs__row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12rpx;
}

.profile-manage-tabs__item {
  height: 76rpx;
  border-radius: 22rpx;
  background: #f3f7fc;
  color: #6f8398;
  font-size: 26rpx;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
}

.profile-manage-tabs__item--active {
  background: linear-gradient(135deg, #1877ff 0%, #2ab1ff 100%);
  color: #ffffff;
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

.profile-form-panel {
  display: grid;
  gap: 20rpx;
  margin-top: 20rpx;
}

.profile-field-list {
  overflow: hidden;
  border-radius: 24rpx;
  background: #ffffff;
  border: 1rpx solid #edf1f6;
}

.profile-field-item {
  display: grid;
  gap: 10rpx;
  padding: 24rpx 22rpx;
  border-top: 1rpx solid #edf1f6;
}

.profile-field-item:first-child {
  border-top: 0;
}

.profile-field-item__label {
  color: #8394a8;
  font-size: 22rpx;
}

.profile-field-item__input {
  width: 100%;
  min-height: 40rpx;
  color: #1f2f43;
  font-size: 30rpx;
  line-height: 1.5;
}

.profile-reason-block {
  padding: 24rpx 22rpx;
  border-radius: 24rpx;
  background: #f8fbff;
}

.profile-reason-block__label {
  color: #1f2f43;
  font-size: 28rpx;
  font-weight: 600;
}

.profile-reason-block__textarea {
  min-height: 150rpx;
  margin-top: 14rpx;
  padding: 0;
  background: transparent;
  font-size: 26rpx;
  color: #1f2f43;
  line-height: 1.7;
}

.profile-submit-btn {
  width: 100%;
  margin-top: 24rpx;
  background: linear-gradient(135deg, #1877ff 0%, #2ab1ff 100%);
}

.request-card {
  padding: 24rpx 22rpx;
  border-radius: 24rpx;
  background: #f9fbff;
  border: 1rpx solid #edf1f6;
}

.request-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}

.request-card__status {
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
}

.request-card__status--pending {
  background: #fff3e6;
  color: #d77a2f;
}

.request-card__status--approved {
  background: #e8f7ef;
  color: #3f9b6d;
}

.request-card__status--rejected {
  background: #fdeceb;
  color: #d35a52;
}

.request-card__time {
  color: #8999aa;
  font-size: 21rpx;
}

.request-card__line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding-top: 16rpx;
  margin-top: 16rpx;
  border-top: 1rpx dashed #e4ebf3;
  color: #1f2f43;
  font-size: 24rpx;
}

.request-card__line text:first-child {
  color: #8899ab;
}

.request-card__comment {
  margin-top: 16rpx;
  padding-top: 16rpx;
  border-top: 1rpx dashed #e4ebf3;
  color: #627385;
  font-size: 23rpx;
  line-height: 1.7;
}
</style>
