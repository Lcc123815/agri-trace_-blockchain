<template>
  <view class="page-shell">
    <view class="hero-panel">
      <view class="hero-chip">溯源查询</view>
      <view class="hero-title">扫一下，看看商品经过了哪些环节</view>
      <view class="hero-desc">最终二维码会把商品一路经过的环节展示出来，方便查看。</view>
    </view>

    <view class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">输入或扫描商品编号</view>
          <view class="section-desc">电脑上可以选二维码图片，手机上可以直接扫码。</view>
        </view>
        <view class="section-tag">查询</view>
      </view>
      <view class="field">
        <view class="label">商品编号</view>
        <input v-model="productCode" class="input" placeholder="请输入商品编号" />
      </view>
      <view class="action-row">
        <button class="primary-btn" @click="scanConsumerCode">扫码查询</button>
        <button class="ghost-btn" @click="loadTrace">查询详情</button>
      </view>
    </view>

    <view v-if="detail" class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">{{ detail.product_name }}</view>
          <view class="section-desc">{{ detail.description || '该商品已记录完整链路信息。' }}</view>
        </view>
        <view class="status-pill">{{ detail.current_status }}</view>
      </view>

      <view class="mini-grid">
        <view class="mini-card">
          <view class="mini-card__label">商品编号</view>
          <view class="mini-card__value">{{ detail.product_code }}</view>
        </view>
        <view class="mini-card">
          <view class="mini-card__label">阶段数量</view>
          <view class="mini-card__value">{{ detail.upstream_stages?.length || 0 }}</view>
        </view>
      </view>

      <view class="trace-list">
        <view v-for="(stageItem, index) in detail.upstream_stages" :key="index" class="trace-item">
          <view class="trace-index">{{ index + 1 }}</view>
          <view class="trace-body">
            <view class="trace-title">{{ stageItem.stage_type }}</view>
            <view class="trace-meta">{{ stageItem.operator_name }}{{ stageItem.operator_company ? ` · ${stageItem.operator_company}` : '' }}</view>
            <view class="trace-meta">{{ stageItem.created_at }}</view>
            <view v-if="(stageItem.image_urls && stageItem.image_urls.length) || (stageItem.images && stageItem.images.length)" class="trace-images">
              <image
                v-for="imagePath in (stageItem.image_urls && stageItem.image_urls.length ? stageItem.image_urls : stageItem.images)"
                :key="imagePath"
                :src="imagePath.startsWith('http') ? imagePath : toAbsoluteUrl(imagePath)"
                mode="aspectFill"
                class="trace-image"
              />
            </view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get } from '../../common/http'
import { toAbsoluteUrl } from '../../common/config'
import { scanPayloadWithFallback } from '../../common/qr'

const productCode = ref('')
const detail = ref(null)

onLoad((options) => {
  if (options?.product_code) {
    productCode.value = decodeURIComponent(options.product_code)
    loadTrace()
  }
})

async function loadTrace() {
  if (!productCode.value) {
    uni.showToast({ title: '请输入商品编号', icon: 'none' })
    return
  }

  try {
    detail.value = await get(`/api/trace/scan/${productCode.value}`)
  } catch (error) {
    uni.showToast({ title: error?.detail || '查询失败', icon: 'none' })
  }
}

async function scanConsumerCode() {
  try {
    const parsed = await scanPayloadWithFallback()
    productCode.value = parsed.productCode || ''
    if (!productCode.value) {
      uni.showToast({ title: '二维码未包含商品编号', icon: 'none' })
      return
    }
    loadTrace()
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
.trace-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-top: 24rpx;
}

.trace-item {
  display: flex;
  gap: 18rpx;
  padding: 22rpx;
  border-radius: 18rpx;
  background: #f3f4ef;
}

.trace-index {
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  background: #e8eae5;
  color: #666d66;
  font-size: 22rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.trace-body {
  flex: 1;
}

.trace-title {
  font-size: 27rpx;
  font-weight: 700;
  color: #223226;
}

.trace-meta {
  margin-top: 8rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #6f7d71;
}

.trace-images {
  display: flex;
  gap: 12rpx;
  flex-wrap: wrap;
  margin-top: 16rpx;
}

.trace-image {
  width: 148rpx;
  height: 148rpx;
  border-radius: 16rpx;
  background: #e9efeb;
}
</style>
