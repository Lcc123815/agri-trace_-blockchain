<template>
  <view class="page-shell login-page">
    <view class="brand-block">
      <view class="brand-chip">农产品区块链溯源系统</view>
      <view class="brand-title">移动端登录</view>
      <view class="brand-subtitle">扫码、填写、流转都在这里完成</view>
    </view>

    <view class="surface-card login-card">
      <view class="login-heading">
        <view class="login-title">账号登录</view>
        <view class="login-tip">请输入账号和密码</view>
      </view>

      <view class="field">
        <view class="label">账号</view>
        <input
          v-model="form.username"
          class="input login-input"
          placeholder="请输入账号"
          placeholder-class="input-placeholder"
        />
      </view>

      <view class="field">
        <view class="label">密码</view>
        <input
          v-model="form.password"
          class="input login-input"
          password
          placeholder="请输入密码"
          placeholder-class="input-placeholder"
        />
      </view>

      <button class="primary-btn login-btn" :loading="loading" @click="handleLogin">
        登录
      </button>
    </view>
  </view>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { postForm, get } from '../../common/http'
import { setToken, setUser, clearSession } from '../../common/auth'

const loading = ref(false)
const form = reactive({
  username: '',
  password: '',
})

async function handleLogin() {
  if (!form.username || !form.password) {
    uni.showToast({ title: '请输入账号和密码', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const tokenRes = await postForm('/api/auth/token', {
      username: form.username,
      password: form.password,
      grant_type: 'password',
    })

    setToken(tokenRes.access_token)
    const user = await get('/api/auth/me')

    if (user.role === 'admin' || user.role === 'super_admin') {
      clearSession()
      uni.showModal({
        title: '请使用 Web 管理端',
        content: '管理员账号只在 Web 管理端使用，移动端不开放管理员入口。',
        showCancel: false,
      })
      return
    }

    setUser(user)
    uni.reLaunch({ url: '/pages/workbench/index' })
  } catch (error) {
    uni.showToast({
      title: error?.detail || error?.message || '登录失败',
      icon: 'none',
    })
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  padding-top: 56rpx;
}

.brand-block {
  padding: 10rpx 8rpx 24rpx;
}

.brand-chip {
  display: inline-flex;
  align-items: center;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: #e8f4ef;
  color: #4f8f73;
  font-size: 22rpx;
  font-weight: 600;
}

.brand-title {
  margin-top: 26rpx;
  font-size: 52rpx;
  line-height: 1.16;
  font-weight: 700;
  color: #234437;
}

.brand-subtitle {
  margin-top: 14rpx;
  font-size: 24rpx;
  line-height: 1.7;
  color: #7b8f85;
}

.login-card {
  margin-top: 18rpx;
  padding: 34rpx 30rpx 30rpx;
  border-radius: 28rpx;
  background: #fcfefd;
  border-color: #e4eee8;
}

.login-heading {
  margin-bottom: 18rpx;
}

.login-title {
  font-size: 40rpx;
  font-weight: 700;
  color: #131713;
}

.login-tip {
  margin-top: 12rpx;
  font-size: 23rpx;
  color: #84a09a;
}

.field {
  margin-top: 28rpx;
}

.label {
  font-size: 25rpx;
  font-weight: 600;
  color: #365346;
}

:deep(.input-placeholder) {
  color: #b4c3bc;
}

.login-input {
  height: 88rpx;
  line-height: 88rpx;
  padding-top: 0;
  padding-bottom: 0;
  border-bottom: 2rpx solid #d7e7df;
}

.login-input:focus {
  border-bottom-color: #7eb8c4;
}

.login-btn {
  margin-top: 42rpx;
  background: linear-gradient(135deg, #8ccbb0, #77b7c3) !important;
  color: #ffffff !important;
}
</style>
