<template>
  <view class="page-shell tab-page-shell">
    <view class="hero-plain">
      <view class="hero-plain__meta">{{ roleLabel }}</view>
      <view class="hero-plain__title">{{ displayName }}</view>
      <view class="hero-plain__desc">扫一扫或输入编号，直接开始处理当前单子。</view>
    </view>

    <view class="surface-card actions-card">
      <view class="section-head">
        <view>
          <view class="section-title">开始处理</view>
          <view class="section-desc">扫码推进流转，手动输入只做查看和填写。</view>
        </view>
        <view class="count-chip count-chip--pending">{{ assignedTasks.length }} 待处理</view>
      </view>

      <view class="action-grid">
        <view class="entry-card entry-card--scan" @click="scanAndOpen">
          <view class="entry-card__label">扫码</view>
          <view class="entry-card__title">立即扫码</view>
          <view class="entry-card__desc">运输、工厂、商店扫码后，订单才会继续往下走。</view>
        </view>
        <view class="entry-card" @click="openManualSubmit">
          <view class="entry-card__label">手动输入</view>
          <view class="entry-card__title">输入编号</view>
          <view class="entry-card__desc">码损坏或看不清时用这个，不会自动推进状态。</view>
        </view>
      </view>
    </view>

    <view v-if="assignedTasks.length" class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">待处理任务</view>
          <view class="section-desc">点进去就能开始填写。</view>
        </view>
      </view>

      <view class="list-stack">
        <view
          v-for="item in assignedTasks"
          :key="item.id"
          class="task-card"
          @click="openTask(item.product_code)"
        >
          <view class="task-main">
            <view class="task-badge">待处理</view>
            <view class="task-title">{{ item.product_name }}</view>
            <view class="task-code">{{ item.product_code }}</view>
          </view>
          <view class="task-link">去处理</view>
        </view>
      </view>
    </view>

    <view v-else class="surface-card">
      <view class="section-title">当前没有待处理任务</view>
      <view class="section-desc">如果是运输、工厂、商店，可以直接扫码进入对应订单。</view>
    </view>

    <view v-if="handoffTasks.length" class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">移交二维码</view>
          <view class="section-desc">已经处理完成的单子，可以直接点开给下一阶段扫码。</view>
        </view>
        <view class="section-tag">{{ handoffTasks.length }} 条</view>
      </view>

      <view class="list-stack">
        <view
          v-for="item in handoffTasks"
          :key="`handoff-${item.id || item.product_code}`"
          class="task-card task-card--handoff"
          @click="openQrModal(item)"
        >
          <view class="task-main">
            <view class="task-badge task-badge--handoff">{{ getHandoffTag(item) }}</view>
            <view class="task-title">{{ item.product_name }}</view>
            <view class="task-code">{{ item.product_code }}</view>
            <view class="task-tip">{{ getHandoffTip(item) }}</view>
          </view>
          <view class="task-link">看二维码</view>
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

        <view class="task-badge task-badge--handoff">{{ getHandoffTag(activeRecord) }}</view>

        <view v-if="activeRecord.qr_code" class="qr-modal__body">
          <image :src="toAbsoluteUrl(activeRecord.qr_code)" mode="widthFix" class="qr-modal__image" />
          <view class="qr-modal__text">{{ getHandoffTip(activeRecord) }}</view>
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
import { scanPayloadWithFallback } from '../../common/qr'
import { ROLE_ENDPOINTS, ROLE_LABELS } from '../../common/roles'

const user = ref(null)
const assignedTasks = ref([])
const handoffTasks = ref([])
const activeRecord = ref(null)

const role = computed(() => user.value?.role || '')
const roleLabel = computed(() => ROLE_LABELS[role.value] || '业务角色')
const displayName = computed(() => user.value?.real_name || user.value?.username || '未登录用户')

onMounted(async () => {
  const currentUser = getUser()
  if (!currentUser) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  user.value = currentUser
  await Promise.all([loadAssignedTasks(), loadHandoffTasks()])
})

async function loadAssignedTasks() {
  const taskUrl = ROLE_ENDPOINTS[role.value]?.tasks
  if (!taskUrl) {
    assignedTasks.value = []
    return
  }

  try {
    assignedTasks.value = await get(taskUrl)
  } catch (error) {
    uni.showToast({ title: error?.detail || '加载任务失败', icon: 'none' })
  }
}

async function loadHandoffTasks() {
  const historyUrl = ROLE_ENDPOINTS[role.value]?.history
  if (!historyUrl) {
    handoffTasks.value = []
    return
  }

  try {
    const rows = await get(historyUrl)
    handoffTasks.value = (rows || []).filter((item) => item?.qr_code)
  } catch (error) {
    uni.showToast({ title: error?.detail || '加载移交码失败', icon: 'none' })
  }
}

function openTask(productCode) {
  uni.navigateTo({
    url: `/pages/submit/index?product_code=${encodeURIComponent(productCode)}&stage=${role.value}`,
  })
}

function openManualSubmit() {
  uni.navigateTo({
    url: `/pages/submit/index?stage=${role.value}`,
  })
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

function getHandoffTag(item) {
  return item?.qr_type === 'consumer' ? '消费者查看码' : '下一阶段交接码'
}

function getHandoffTip(item) {
  if (item?.qr_type === 'consumer') {
    return '这张码给消费者查看完整溯源。'
  }
  if (role.value === 'farmer') {
    return '把这张码给运输方扫码接单。'
  }
  if (role.value === 'logistics') {
    return '把这张码给工厂扫码接单。'
  }
  if (role.value === 'factory') {
    return '把这张码给商店扫码接单。'
  }
  return '这张码用于下一阶段继续流转。'
}

async function scanAndOpen() {
  /*
  2026-03-12
  首页扫码入口优先直接调用 uni.scanCode。
  只有当前环境实在不支持时，才走图片识别降级，避免用户点了扫码却不像在真正扫码。
  */
  try {
    const parsed = await scanPayloadWithFallback()
    const productCode = parsed.productCode
    const stage = parsed.stage || role.value
    if (!productCode) {
      uni.showToast({ title: '二维码未解析出商品编号', icon: 'none' })
      return
    }
    uni.navigateTo({
      url: `/pages/submit/index?product_code=${encodeURIComponent(productCode)}&stage=${stage}&scanned=1`,
    })
  } catch (error) {
    uni.showToast({
      title: error?.message || '扫码失败，请手动输入编号',
      icon: 'none',
      duration: 2500,
    })
  }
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

.actions-card {
  margin-top: 18rpx;
}

.count-chip {
  padding: 8rpx 18rpx;
  border-radius: 999rpx;
  background: #edf8f3;
  color: #67a08f;
  font-size: 22rpx;
}

.count-chip--pending {
  background: #fff3e6;
  color: #d77a2f;
}

.action-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18rpx;
  margin-top: 22rpx;
}

.entry-card {
  min-height: 176rpx;
  padding: 24rpx;
  border-radius: 22rpx;
  background: linear-gradient(180deg, #f8fcfa 0%, #f1f8f4 100%);
  border: 1rpx solid #e0eee7;
}

.entry-card--scan {
  background: linear-gradient(180deg, #eef9f5 0%, #e5f4ef 100%);
  border-color: #cbe7dc;
}

.entry-card__label {
  font-size: 22rpx;
  color: #84a69d;
}

.entry-card__title {
  margin-top: 12rpx;
  font-size: 34rpx;
  font-weight: 700;
  color: #18372f;
}

.entry-card__desc {
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #7f9790;
}

.task-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 24rpx 22rpx;
  border-radius: 20rpx;
  background: #f7fbf9;
  border: 1rpx solid #e2eee8;
}

.task-card--handoff {
  align-items: flex-start;
}

.task-main {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.task-badge {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  padding: 6rpx 14rpx;
  border-radius: 999rpx;
  background: #fff2e2;
  color: #d97b2f;
  font-size: 20rpx;
  font-weight: 700;
}

.task-badge--handoff {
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

.task-tip {
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #7f9790;
}

.task-link {
  font-size: 24rpx;
  font-weight: 600;
  color: #2c8f70;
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

@media (max-width: 560px) {
  .action-grid {
    grid-template-columns: 1fr;
  }
}
</style>
