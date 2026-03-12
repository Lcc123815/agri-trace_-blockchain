<template>
  <view class="page-shell tab-page-shell">
    <view class="hero-plain">
      <view class="hero-plain__meta">处理记录</view>
      <view class="hero-plain__title">最近处理</view>
      <view class="hero-plain__desc">{{ historyTips }}</view>
    </view>

    <view class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">记录列表</view>
          <view class="section-desc">这里显示你最近提交过的商品。</view>
        </view>
        <view class="section-tag">{{ historyTasks.length }} 条</view>
      </view>

      <view v-if="loading" class="empty-block">加载中...</view>
      <view v-else-if="!historyTasks.length" class="empty-block">暂无记录，先去首页处理一单。</view>
      <view v-else class="list-stack">
        <view
          v-for="item in historyTasks"
          :key="item.id || item.product_code"
          class="history-card"
          @click="openQrModal(item)"
        >
          <view class="history-main">
            <view class="history-top">
              <view class="task-title">{{ item.product_name }}</view>
              <view class="history-tag" :class="item.qr_type === 'consumer' ? 'history-tag--consumer' : 'history-tag--handoff'">
                {{ getStatusLabel(item) }}
              </view>
            </view>
            <view class="task-code">{{ item.product_code }}</view>
            <view class="history-tip">
              {{ item.qr_code ? '点击查看二维码' : '当前没有可展示的二维码' }}
            </view>
          </view>
          <view class="history-right">
            <view class="status-pill">{{ item.current_status || '已提交' }}</view>
          </view>
        </view>
      </view>
    </view>

    <view v-if="activeRecord" class="qr-modal-mask" @click="closeQrModal">
      <view class="qr-modal" @click.stop>
        <view class="qr-modal__head">
          <view>
            <view class="section-title">{{ activeRecord.product_name }}</view>
            <view class="section-desc">{{ activeRecord.product_code }}</view>
          </view>
          <view class="section-tag" @click="closeQrModal">关闭</view>
        </view>

        <view class="history-tag" :class="activeRecord.qr_type === 'consumer' ? 'history-tag--consumer' : 'history-tag--handoff'">
          {{ getStatusLabel(activeRecord) }}
        </view>

        <view v-if="activeRecord.qr_code" class="qr-modal__body">
          <image :src="toAbsoluteUrl(activeRecord.qr_code)" mode="widthFix" class="qr-modal__image" />
          <view class="qr-modal__text">
            {{ activeRecord.qr_type === 'consumer' ? '这张码给消费者查看完整溯源。' : '把这张码给下一环节扫码。' }}
          </view>
        </view>
        <view v-else class="empty-block">当前没有可展示的二维码</view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { get } from '../../common/http'
import { getUser } from '../../common/auth'
import { toAbsoluteUrl } from '../../common/config'
import { ROLE_ENDPOINTS } from '../../common/roles'

const user = ref(null)
const historyTasks = ref([])
const loading = ref(false)
const activeRecord = ref(null)

const role = computed(() => user.value?.role || '')
const historyTips = computed(() => {
  if (role.value === 'farmer') {
    return '农户这里会显示你已经提交过种植信息的商品。'
  }
  return '运输、工厂、商店在这里看自己处理过的订单。'
})

onMounted(async () => {
  const currentUser = getUser()
  if (!currentUser) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  user.value = currentUser
  await loadHistory()
})

async function loadHistory() {
  const historyUrl = ROLE_ENDPOINTS[role.value]?.history
  if (!historyUrl) {
    historyTasks.value = []
    return
  }

  loading.value = true
  try {
    historyTasks.value = await get(historyUrl)
  } catch (error) {
    uni.showToast({ title: error?.detail || '加载记录失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function getStatusLabel(item) {
  if (item?.qr_type === 'consumer') {
    return '已完成'
  }
  if (role.value === 'farmer') {
    return item?.is_scanned ? '运输已扫码' : '等待运输中'
  }
  if (role.value === 'logistics') {
    return item?.current_status === 'logistics_filled' ? '等待工厂中' : '工厂已扫码'
  }
  if (role.value === 'factory') {
    return item?.current_status === 'factory_filled' ? '等待商店中' : '商店已扫码'
  }
  return '已完成'
}

function openQrModal(item) {
  if (!item?.qr_code) {
    uni.showToast({ title: '当前没有二维码', icon: 'none' })
    return
  }
  activeRecord.value = item
}

function closeQrModal() {
  activeRecord.value = null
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

.history-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
  padding: 24rpx 22rpx;
  border-radius: 20rpx;
  background: #f7fbf9;
  border: 1rpx solid #e2eee8;
}

.history-main,
.history-right {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.history-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.history-tag {
  flex-shrink: 0;
  padding: 6rpx 14rpx;
  border-radius: 999rpx;
  font-size: 20rpx;
  font-weight: 700;
}

.history-tag--handoff {
  background: #fff3e6;
  color: #d77a2f;
}

.history-tag--consumer {
  background: #e8f6ef;
  color: #4f9b76;
}

.task-title {
  font-size: 28rpx;
  font-weight: 700;
  color: #20352d;
}

.task-code {
  font-size: 22rpx;
  color: #91a49e;
  word-break: break-all;
}

.history-tip {
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #7b938b;
}

.qr-modal-mask {
  position: fixed;
  inset: 0;
  z-index: 30;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24rpx;
  background: rgba(26, 34, 30, 0.32);
}

.qr-modal {
  width: 100%;
  max-width: 620rpx;
  padding: 28rpx 24rpx;
  border-radius: 28rpx;
  background: #fcfefd;
}

.qr-modal__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
}

.qr-modal__body {
  margin-top: 22rpx;
  text-align: center;
}

.qr-modal__image {
  width: 320rpx;
}

.qr-modal__text {
  margin-top: 16rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #7b938b;
}
</style>
