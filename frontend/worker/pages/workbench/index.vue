<template>
  <view class="page-shell tab-page-shell">
    <view class="workbench-profile-card">
      <view class="workbench-profile-card__main">
        <view class="workbench-profile-card__avatar-wrap">
          <image
            v-if="user?.avatar_url"
            :src="toAbsoluteUrl(user.avatar_url)"
            mode="aspectFill"
            class="workbench-profile-card__avatar"
          />
          <view v-else class="workbench-profile-card__avatar workbench-profile-card__avatar--placeholder">
            {{ displayName.slice(0, 1) || '我' }}
          </view>
        </view>
        <view class="workbench-profile-card__copy">
          <view class="workbench-profile-card__meta">{{ greetingText }} · {{ roleLabel }}</view>
          <view class="workbench-profile-card__name">{{ displayName }}</view>
          <view class="workbench-profile-card__store">{{ companyName }}</view>
        </view>
      </view>
      <view class="workbench-profile-card__summary">
        <view class="workbench-profile-chip">
          <text class="workbench-profile-chip__value">{{ assignedTasks.length }}</text>
          <text class="workbench-profile-chip__label">待处理</text>
        </view>
        <view class="workbench-profile-chip">
          <text class="workbench-profile-chip__value">{{ handoffTasks.length }}</text>
          <text class="workbench-profile-chip__label">可移交</text>
        </view>
        <view class="workbench-profile-chip">
          <text class="workbench-profile-chip__value">{{ dashboardStatus }}</text>
          <text class="workbench-profile-chip__label">当前状态</text>
        </view>
      </view>
    </view>

    <view class="surface-card menu-panel">
      <view class="section-head menu-panel__head">
        <view>
          <view class="section-title">常用功能</view>
          <view class="section-desc">像首页功能宫格一样，先点入口，再处理任务。</view>
        </view>
      </view>
      <view class="menu-grid">
        <view class="menu-item" @click="scanAndOpen">
          <view class="menu-item__icon menu-item__icon--scan"></view>
          <text class="menu-item__label">立即扫码</text>
        </view>
        <view class="menu-item" @click="openManualSubmit">
          <view class="menu-item__icon menu-item__icon--manual"></view>
          <text class="menu-item__label">手动录入</text>
        </view>
        <view class="menu-item" @click="scrollToPending">
          <view class="menu-item__icon menu-item__icon--task"></view>
          <text class="menu-item__label">我的任务</text>
        </view>
        <view class="menu-item" @click="scrollToHandoff">
          <view class="menu-item__icon menu-item__icon--handoff"></view>
          <text class="menu-item__label">移交二维码</text>
        </view>
      </view>
    </view>

    <view class="task-board">
      <view class="task-board__headline">
        <view>
          <view class="section-title">任务看板</view>
          <view class="section-desc">下面是你现在最该处理的块状任务，点进去就能干活。</view>
        </view>
        <view class="count-chip count-chip--pending">{{ assignedTasks.length }} 待处理</view>
      </view>
    </view>

    <view id="pending-section" v-if="assignedTasks.length" class="surface-card task-section">
      <view class="section-head">
        <view>
          <view class="section-title">待处理任务</view>
          <view class="section-desc">按块展示，点哪一块就进哪一单。</view>
        </view>
        <view class="section-tag section-tag--accent">按优先顺序处理</view>
      </view>

      <view class="task-block-grid">
        <view
          v-for="item in assignedTasks"
          :key="item.id"
          class="task-block"
          @click="openTask(item.product_code)"
        >
          <view class="task-block__badge">待处理</view>
          <view class="task-block__title">{{ item.product_name }}</view>
          <view class="task-block__code">{{ item.product_code }}</view>
          <view class="task-block__tip">{{ roleActionHint }}</view>
          <view class="task-block__action">去处理</view>
        </view>
      </view>
    </view>

    <view v-else class="surface-card task-section task-section--empty">
      <view class="section-title">当前没有待处理任务</view>
      <view class="section-desc">如果是运输、工厂、商店，可以直接点上面的功能菜单扫码进入订单。</view>
    </view>

    <view id="handoff-section" v-if="handoffTasks.length" class="surface-card task-section">
      <view class="section-head">
        <view>
          <view class="section-title">移交二维码</view>
          <view class="section-desc">处理完成后的单子放在这里，点开就能给下一环节扫码。</view>
        </view>
        <view class="section-tag">{{ handoffTasks.length }} 条</view>
      </view>

      <view class="task-block-grid task-block-grid--handoff">
        <view
          v-for="item in handoffTasks"
          :key="`handoff-${item.id || item.product_code}`"
          class="task-block task-block--handoff"
          @click="openQrModal(item)"
        >
          <view class="task-block__badge task-block__badge--handoff">{{ getHandoffTag(item) }}</view>
          <view class="task-block__title">{{ item.product_name }}</view>
          <view class="task-block__code">{{ item.product_code }}</view>
          <view class="task-block__tip">{{ getHandoffTip(item) }}</view>
          <view class="task-block__action task-block__action--handoff">看二维码</view>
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
const companyName = computed(() => user.value?.company_name || '还没填写店名/单位')
const greetingText = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})
const roleShortText = computed(() => roleLabel.value.replace('部门', '') || '业务')
const dashboardStatus = computed(() => (assignedTasks.value.length ? '忙碌' : '空闲'))
const roleActionText = computed(() => {
  if (role.value === 'farmer') {
    return '先录入种植与采收信息，再把交接二维码给运输方扫码。'
  }
  if (role.value === 'logistics') {
    return '扫码接单后补运输记录，完成后把交接二维码传给工厂。'
  }
  if (role.value === 'factory') {
    return '扫码进入当前单据，补充加工环节，再继续移交到商店。'
  }
  if (role.value === 'store') {
    return '优先处理到店商品，补齐销售信息后即可生成消费者查看码。'
  }
  return '扫一扫或输入编号，直接开始处理当前单子。'
})
const roleActionHint = computed(() => {
  if (role.value === 'farmer') return '先录信息，再交给运输'
  if (role.value === 'logistics') return '补运输信息并移交工厂'
  if (role.value === 'factory') return '补加工信息并移交商店'
  if (role.value === 'store') return '完成门店信息并生成查看码'
  return '进入后即可继续处理'
})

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

function scrollToPending() {
  try {
    uni.pageScrollTo({
      selector: '#pending-section',
      duration: 220,
    })
  } catch (_error) {}
}

function scrollToHandoff() {
  try {
    uni.pageScrollTo({
      selector: '#handoff-section',
      duration: 220,
    })
  } catch (_error) {}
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
.workbench-profile-card {
  display: grid;
  gap: 20rpx;
  padding: 28rpx 26rpx;
  border-radius: 32rpx;
  background: linear-gradient(135deg, #1877ff 0%, #39a8ff 100%);
  box-shadow: 0 20rpx 40rpx rgba(29, 102, 194, 0.18);
}

.workbench-profile-card__main {
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.workbench-profile-card__avatar {
  width: 96rpx;
  height: 96rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.24);
}

.workbench-profile-card__avatar--placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
  font-size: 36rpx;
  font-weight: 700;
}

.workbench-profile-card__copy {
  min-width: 0;
  flex: 1;
}

.workbench-profile-card__meta {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.82);
}

.workbench-profile-card__name {
  margin-top: 10rpx;
  font-size: 42rpx;
  line-height: 1.2;
  font-weight: 700;
  color: #ffffff;
}

.workbench-profile-card__store {
  margin-top: 10rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: rgba(255, 255, 255, 0.86);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.workbench-profile-card__summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12rpx;
}

.workbench-profile-chip {
  display: grid;
  gap: 8rpx;
  padding: 18rpx 12rpx 16rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.16);
  backdrop-filter: blur(8rpx);
}

.workbench-profile-chip__value {
  display: block;
  font-size: 34rpx;
  line-height: 1;
  font-weight: 700;
  color: #ffffff;
  text-align: center;
}

.workbench-profile-chip__label {
  display: block;
  color: rgba(255, 255, 255, 0.82);
  font-size: 20rpx;
  text-align: center;
}

.menu-panel {
  margin-top: 18rpx;
}

.menu-panel__head {
  margin-bottom: 18rpx;
}

.menu-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12rpx;
}

.menu-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  padding: 16rpx 8rpx 10rpx;
  border-radius: 22rpx;
  background: linear-gradient(180deg, #ffffff 0%, #f7faff 100%);
  border: 1rpx solid #e2ebf8;
}

.menu-item__icon {
  position: relative;
  width: 68rpx;
  height: 68rpx;
  border-radius: 999rpx;
  background: linear-gradient(180deg, #eef6ff 0%, #dcecff 100%);
}

.menu-item__icon::before,
.menu-item__icon::after {
  position: absolute;
  content: '';
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
}

.menu-item__icon--scan::before {
  width: 28rpx;
  height: 28rpx;
  border: 4rpx solid #1877ff;
  border-radius: 10rpx;
}

.menu-item__icon--scan::after {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #1877ff;
}

.menu-item__icon--manual::before {
  width: 28rpx;
  height: 34rpx;
  border-radius: 8rpx;
  border: 4rpx solid #1877ff;
}

.menu-item__icon--manual::after {
  width: 16rpx;
  height: 4rpx;
  margin-top: 6rpx;
  background: #1877ff;
  box-shadow: 0 -10rpx 0 #1877ff, 0 10rpx 0 #1877ff;
}

.menu-item__icon--task::before {
  width: 34rpx;
  height: 26rpx;
  border-radius: 8rpx;
  border: 4rpx solid #1877ff;
}

.menu-item__icon--task::after {
  width: 18rpx;
  height: 4rpx;
  background: #1877ff;
  box-shadow: 0 -10rpx 0 #1877ff, 0 10rpx 0 #1877ff;
}

.menu-item__icon--handoff::before {
  width: 30rpx;
  height: 30rpx;
  border: 4rpx solid #1877ff;
  border-right-color: transparent;
  border-radius: 50%;
}

.menu-item__icon--handoff::after {
  width: 0;
  height: 0;
  border-top: 8rpx solid transparent;
  border-bottom: 8rpx solid transparent;
  border-left: 12rpx solid #1877ff;
  margin-left: 14rpx;
}

.menu-item__label {
  color: #50657e;
  font-size: 22rpx;
  line-height: 1.35;
  text-align: center;
}

.count-chip--pending {
  background: #edf5ff;
  color: #1877ff;
}

.task-board {
  margin-top: 18rpx;
  padding: 28rpx;
  border-radius: 30rpx;
  background: linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
  border: 1rpx solid #dce8f6;
  box-shadow: 0 16rpx 36rpx rgba(29, 87, 157, 0.05);
}

.task-board__headline {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
}

.task-section {
  margin-top: 18rpx;
}

.task-section--empty {
  margin-top: 18rpx;
}

.task-block-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18rpx;
  margin-top: 22rpx;
}

.task-block {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  min-height: 210rpx;
  padding: 24rpx;
  border-radius: 28rpx;
  background: linear-gradient(180deg, #ffffff 0%, #f7faff 100%);
  border: 1rpx solid #dde8f7;
  box-shadow: 0 12rpx 28rpx rgba(29, 87, 157, 0.05);
}

.task-block--handoff {
  background: linear-gradient(180deg, #f6faff 0%, #eef5ff 100%);
}

.task-block__badge,
.task-badge {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: #edf5ff;
  color: #1877ff;
  font-size: 20rpx;
  font-weight: 700;
}

.task-block__badge--handoff,
.task-badge--handoff {
  background: #e8f1ff;
  color: #3a86f7;
}

.task-block__title,
.task-title {
  margin-top: 16rpx;
  font-size: 30rpx;
  font-weight: 700;
  color: #20324a;
}

.task-block__code,
.task-code {
  margin-top: 12rpx;
  font-size: 22rpx;
  color: #7e90a6;
  word-break: break-all;
}

.task-block__tip,
.task-tip {
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #70849d;
}

.task-block__action,
.task-link {
  margin-top: auto;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: #edf5ff;
  font-size: 24rpx;
  font-weight: 600;
  color: #1877ff;
}

.task-block__action--handoff {
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  background: #e2efff;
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
  border-radius: 32rpx;
  background: linear-gradient(180deg, #ffffff 0%, #f9fbff 100%);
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
  color: #7a8fa6;
}

.section-tag--accent {
  background: #edf5ff;
  color: #1877ff;
}

@media (max-width: 560px) {
  .task-block-grid {
    grid-template-columns: 1fr;
  }

  .workbench-profile-card__summary {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12rpx;
  }

  .workbench-profile-chip {
    padding: 16rpx 14rpx 14rpx;
    border-radius: 20rpx;
  }

  .workbench-profile-chip__value {
    font-size: 30rpx;
  }

  .workbench-profile-chip__label {
    font-size: 18rpx;
  }

  .menu-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 10rpx;
  }

  .menu-item {
    padding-left: 4rpx;
    padding-right: 4rpx;
  }

  .menu-item__label {
    font-size: 20rpx;
  }

  .task-board__headline,
  .section-head {
    flex-direction: column;
    align-items: flex-start;
  }

  .count-chip--pending {
    margin-top: 8rpx;
  }
}

@media (max-width: 380px) {
  .menu-grid {
    grid-template-columns: 1fr;
  }
}
</style>
