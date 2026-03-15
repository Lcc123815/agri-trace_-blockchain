<template>
  <view class="page-shell">
    <view class="hero-panel">
      <view class="hero-chip">{{ roleLabel }}填写页</view>
      <view class="hero-title">{{ pageTitle }}</view>
      <view class="hero-desc">扫码后先看商品信息，再把这一环要填的内容补完整。</view>
    </view>

    <view class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">扫码或输入商品编号</view>
          <view class="section-desc">可以直接扫码，也可以手动输入编号。</view>
        </view>
        <view class="section-tag">步骤 1</view>
      </view>

      <view class="field">
        <view class="label">商品编号</view>
        <input v-model="productCode" class="input" placeholder="请输入或扫码识别商品编号" />
      </view>

      <view class="action-row">
        <button class="primary-btn" @click="scanProductCode">扫码识别</button>
        <button class="ghost-btn" @click="loadProduct">查询商品</button>
      </view>
    </view>

    <view v-if="productInfo" class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">{{ productInfo.product_name }}</view>
          <view class="section-desc">编号 {{ productInfo.product_code }}</view>
        </view>
        <view class="status-pill">{{ productInfo.expected_stage }}</view>
      </view>

      <view class="mini-grid">
        <view class="mini-card">
          <view class="mini-card__label">当前状态</view>
          <view class="mini-card__value">{{ productInfo.current_status }}</view>
        </view>
        <view class="mini-card">
          <view class="mini-card__label">下一阶段</view>
          <view class="mini-card__value">{{ productInfo.expected_stage }}</view>
        </view>
      </view>

      <view v-if="productInfo.upstream_stages?.length" class="timeline">
        <view class="timeline-title">上游记录</view>
        <view v-for="(stageItem, index) in productInfo.upstream_stages" :key="index" class="timeline-item">
          <view class="timeline-dot"></view>
          <view class="timeline-body">
            <view class="timeline-name">{{ stageItem.stage_type }} · {{ stageItem.operator_name }}</view>
            <view class="timeline-time">{{ stageItem.created_at }}</view>
            <view v-if="stageItem.images?.length" class="timeline-images">
              <image
                v-for="imagePath in stageItem.images"
                :key="imagePath"
                :src="toAbsoluteUrl(imagePath)"
                mode="aspectFill"
                class="timeline-image"
              />
            </view>
          </view>
        </view>
      </view>
    </view>

    <view v-if="productInfo" class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">填写{{ roleLabel }}信息</view>
          <view class="section-desc">把现场关键信息填完整，后面查起来更清楚。</view>
        </view>
        <view class="section-tag">步骤 2</view>
      </view>

      <view class="profile-inline">
        <view class="profile-inline__title">当前填写人</view>
        <view class="profile-inline__row">
          <view class="profile-inline__item">
            <view class="profile-inline__label">姓名</view>
            <view class="profile-inline__value">{{ userProfile.real_name || '未填写' }}</view>
          </view>
          <view class="profile-inline__item">
            <view class="profile-inline__label">单位</view>
            <view class="profile-inline__value">{{ userProfile.company_name || '未填写' }}</view>
          </view>
        </view>
        <view class="profile-inline__item">
          <view class="profile-inline__label">电话</view>
          <view class="profile-inline__value">{{ userProfile.contact_phone || '未填写' }}</view>
        </view>
        <view v-if="profileIncomplete" class="profile-inline__tip">
          资料还没补全，可以先返回首页保存姓名和电话，提交时会自动带入。
        </view>
      </view>

      <view class="field" v-for="field in fields" :key="field.key">
        <view class="label">{{ field.label }}<text v-if="field.required" class="required">*</text></view>
        <view class="helper-text">{{ field.placeholder }}</view>
        <view
          v-if="field.type === 'location'"
          class="picker-field"
          @click="chooseLocationField(field.key)"
        >
          <text :class="form[field.key] ? 'picker-field__value' : 'picker-field__placeholder'">
            {{ form[field.key] || field.placeholder }}
          </text>
          <text class="picker-field__action">获取定位</text>
        </view>
        <picker
          v-else-if="field.type === 'date'"
          mode="date"
          :value="form[field.key]"
          @change="({ detail }) => updateFieldValue(field.key, detail.value)"
        >
          <view class="picker-field">
            <text :class="form[field.key] ? 'picker-field__value' : 'picker-field__placeholder'">
              {{ form[field.key] || field.placeholder }}
            </text>
            <text class="picker-field__action">选择日期</text>
          </view>
        </picker>
        <picker
          v-else-if="field.type === 'select'"
          :range="field.options || []"
          @change="({ detail }) => updateFieldValue(field.key, field.options[detail.value])"
        >
          <view class="picker-field">
            <text :class="form[field.key] ? 'picker-field__value' : 'picker-field__placeholder'">
              {{ form[field.key] || field.placeholder }}
            </text>
            <text class="picker-field__action">选择</text>
          </view>
        </picker>
        <textarea
          v-else-if="isLongField(field.key)"
          v-model="form[field.key]"
          class="textarea"
          :placeholder="field.placeholder"
        />
        <view v-else-if="field.unit" class="input-suffix">
          <input
            v-model="form[field.key]"
            class="input input--with-suffix"
            :placeholder="field.placeholder"
            @blur="normalizeFieldValue(field)"
          />
          <text class="input-suffix__text">{{ field.unit }}</text>
        </view>
        <input
          v-else
          v-model="form[field.key]"
          class="input"
          :placeholder="field.placeholder"
          @blur="normalizeFieldValue(field)"
        />
      </view>

      <view class="field">
        <view class="label">{{ role === 'farmer' ? '作物图片' : '现场图片' }}</view>
        <view class="helper-text">{{ role === 'farmer' ? '拍清楚作物和产地环境，传 1 到 3 张就行。' : '建议传 1 到 3 张，选最清楚的就行。' }}</view>
        <view class="image-list">
          <view v-for="(item, index) in imagePaths" :key="item" class="image-item">
            <image :src="item" mode="aspectFill" class="image-preview" />
            <view class="image-remove" @click="removeImage(index)">移除</view>
          </view>
          <view class="image-picker" @click="chooseImages">
            <view class="image-picker__plus">+</view>
            <view class="image-picker__text">添加图片</view>
          </view>
        </view>
      </view>

      <button class="primary-btn submit-btn" :loading="submitting" @click="submitForm">提交并生成二维码</button>
    </view>

    <view v-if="result.qrUrl" class="surface-card">
      <view class="section-head">
        <view>
          <view class="section-title">提交成功</view>
          <view class="section-desc">{{ nextLabel }}</view>
        </view>
        <view class="section-tag">完成</view>
      </view>
      <view class="result-wrap">
        <image :src="result.qrUrl" mode="widthFix" class="result-qr" />
      </view>
      <view class="hash-block">区块哈希：{{ result.block_hash || '-' }}</view>
      <button class="ghost-btn" @click="backWorkbench">返回工作台</button>
    </view>
  </view>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get, post, postForm, upload } from '../../common/http'
import { getUser } from '../../common/auth'
import { toAbsoluteUrl } from '../../common/config'
import { scanPayloadWithFallback } from '../../common/qr'
import { getSubmitFields, ROLE_ENDPOINTS, ROLE_LABELS } from '../../common/roles'

const user = ref(null)
const role = ref('')
const productCode = ref('')
const productInfo = ref(null)
const imagePaths = ref([])
const submitting = ref(false)
const result = ref({
  block_hash: '',
  qrUrl: '',
})
const form = reactive({})

const fields = computed(() => getSubmitFields(role.value))
const roleLabel = computed(() => ROLE_LABELS[role.value] || '当前角色')
const pageTitle = computed(() => `${roleLabel.value}扫码提交`)
const nextLabel = computed(() => ROLE_ENDPOINTS[role.value]?.nextLabel || '下一环节二维码')
const userProfile = computed(() => user.value || {})
const profileIncomplete = computed(() => {
  return !userProfile.value.real_name || !userProfile.value.contact_phone
})

onLoad((options) => {
  const currentUser = getUser()
  if (!currentUser) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  user.value = currentUser
  role.value = currentUser.role
  resetFormByRole()
  applyUserProfileDefaults()

  const scanned = options?.scanned === '1'

  if (options?.product_code) {
    productCode.value = decodeURIComponent(options.product_code)
    loadProduct(scanned)
  }
})

function resetFormByRole() {
  const next = {}
  getSubmitFields(role.value).forEach((item) => {
    next[item.key] = ''
  })
  Object.keys(form).forEach((key) => {
    delete form[key]
  })
  Object.assign(form, next)
}

function applyUserProfileDefaults() {
  /*
  2026-03-15
  运输环节最容易出现“明明登录人就是司机/联系人，却还要重复手填姓名电话”的问题。
  这里仅回填能稳定从当前账号资料拿到的字段，避免把业务字段瞎猜进去。
  修改时注意：
  1. 只填空值，别覆盖用户已经手工改过的内容。
  2. 仅做弱默认值，不要把车辆信息这类无法可靠推断的数据强塞进去。
  */
  if (role.value !== 'logistics') {
    return
  }

  const profile = user.value || {}
  if (!form.driver_name && profile.real_name) {
    form.driver_name = profile.real_name
  }
  if (!form.driver_phone && profile.contact_phone) {
    form.driver_phone = profile.contact_phone
  }
  if (!form.departure_time) {
    form.departure_time = formatNowForSubmit()
  }
}

function isLongField(key) {
  return ['remarks', 'fertilizer', 'quality_report'].includes(key)
}

function updateFieldValue(key, value) {
  form[key] = value || ''
}

function normalizeFieldValue(field) {
  if (!field?.key) {
    return
  }

  const raw = String(form[field.key] || '').trim()
  if (!raw) {
    form[field.key] = ''
    return
  }

  if (field.key === 'transport_temp') {
    form[field.key] = normalizeTransportUnit(raw, '℃')
    return
  }

  if (field.key === 'transport_distance') {
    form[field.key] = normalizeTransportUnit(raw, '公里')
    return
  }

  if (field.key === 'sale_price') {
    form[field.key] = normalizeTransportUnit(raw, '元/斤')
    return
  }

  if (field.key === 'stock_quantity') {
    form[field.key] = normalizeTransportUnit(raw, '箱')
    return
  }

  if (field.key === 'estimated_arrival') {
    form[field.key] = normalizeDuration(raw)
  }
}

function normalizeTransportUnit(value, unit) {
  const compact = value.replace(/\s+/g, '')
  if (!compact) {
    return ''
  }
  if (compact.endsWith(unit)) {
    return compact
  }
  if (unit === '℃' && compact.endsWith('度')) {
    return `${compact.slice(0, -1)}℃`
  }
  return `${compact}${unit}`
}

function normalizeDuration(value) {
  const compact = value.replace(/\s+/g, '')
  if (!compact) {
    return ''
  }
  if (/[天小时分钟]/.test(compact)) {
    return compact
  }
  if (/^\d+(\.\d+)?$/.test(compact)) {
    return `${compact}小时`
  }
  return compact
}

function formatNowForSubmit() {
  const now = new Date()
  const yyyy = now.getFullYear()
  const mm = String(now.getMonth() + 1).padStart(2, '0')
  const dd = String(now.getDate()).padStart(2, '0')
  const hh = String(now.getHours()).padStart(2, '0')
  const mi = String(now.getMinutes()).padStart(2, '0')
  return `${yyyy}-${mm}-${dd} ${hh}:${mi}`
}

function supportsBrowserGeolocation() {
  return typeof window !== 'undefined' && typeof navigator !== 'undefined' && !!navigator.geolocation
}

function getBrowserLocation() {
  return new Promise((resolve, reject) => {
    if (!supportsBrowserGeolocation()) {
      reject(new Error('当前浏览器不支持定位'))
      return
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        resolve({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        })
      },
      (error) => {
        let message = '浏览器定位失败'
        if (error?.code === 1) {
          message = '请先允许浏览器获取定位权限'
        } else if (error?.code === 2) {
          message = '当前位置获取失败，请稍后重试'
        } else if (error?.code === 3) {
          message = '定位超时，请重试'
        }
        reject(new Error(message))
      },
      {
        enableHighAccuracy: true,
        timeout: 8000,
        maximumAge: 0,
      }
    )
  })
}

function chooseLocationField(key) {
  /*
  2026-03-12
  农户产地优先直接获取当前位置，减少用户额外点地图的步骤。
  如果环境无法直接返回详细地址，就至少保留经纬度，保证这条记录有真实定位信息。
  2026-03-15
  H5 环境里 `uni.getLocation` 在部分浏览器/本地 IP 访问下经常直接失败。
  所以这里先走浏览器原生定位兜底，拿不到详细地址也至少写入经纬度，
  避免用户看到“定位失败”却完全没法继续填表。
  */
  if (supportsBrowserGeolocation()) {
    getBrowserLocation()
      .then(async ({ latitude, longitude }) => {
        try {
          const data = await get('/api/trace/reverse-geocode', {
            lat: latitude,
            lon: longitude,
          })
          form[key] = data?.display_name || `当前位置 ${Number(latitude).toFixed(6)}, ${Number(longitude).toFixed(6)}`
        } catch (_error) {
          form[key] = `当前位置 ${Number(latitude).toFixed(6)}, ${Number(longitude).toFixed(6)}`
          uni.showToast({
            title: '已获取坐标，地名解析失败',
            icon: 'none',
            duration: 2200,
          })
        }
      })
      .catch((error) => {
        uni.showToast({
          title: error?.message || '浏览器定位失败，请检查权限',
          icon: 'none',
          duration: 2500,
        })
      })
    return
  }

  uni.getLocation({
    type: 'gcj02',
    isHighAccuracy: true,
    geocode: true,
    highAccuracyExpireTime: 5000,
    success: ({ address, latitude, longitude, province, city, district }) => {
      const locationText = [province, city, district, address]
        .filter(Boolean)
        .join(' ')
        .trim()
      const displayText = locationText || `当前位置 ${Number(latitude).toFixed(6)}, ${Number(longitude).toFixed(6)}`
      form[key] = displayText
    },
    fail: () => {
      uni.showToast({
        title: '定位失败，请打开定位权限或手动填写',
        icon: 'none',
        duration: 2500,
      })
    },
  })
}

async function loadProduct(fromScan = false) {
  if (!productCode.value) {
    uni.showToast({ title: '请输入商品编号', icon: 'none' })
    return
  }

  try {
    if (fromScan) {
      await acknowledgeStageScan()
    }
    const data = await get(`/api/trace/scan/${productCode.value}`, { stage: role.value })
    if (data.expected_stage !== role.value) {
      uni.showToast({ title: `当前应由 ${data.expected_stage} 处理`, icon: 'none' })
      return
    }
    productInfo.value = data
    applyUserProfileDefaults()
  } catch (error) {
    uni.showToast({ title: error?.detail || '查询失败', icon: 'none' })
  }
}

async function scanProductCode() {
  try {
    const parsed = await scanPayloadWithFallback()
    productCode.value = parsed.productCode || ''
    if (!productCode.value) {
      uni.showToast({ title: '二维码未包含商品编号', icon: 'none' })
      return
    }
    loadProduct(true)
  } catch (error) {
    uni.showToast({
      title: error?.message || '扫码失败，请手动输入编号',
      icon: 'none',
      duration: 2500,
    })
  }
}

async function acknowledgeStageScan() {
  /*
  2026-03-12
  只有真实扫码进入下游环节时才推进状态。
  手动输入商品编号仅用于查看，不应该把进度从上一个角色挪走。
  */
  if (!['logistics', 'factory', 'store'].includes(role.value)) {
    return
  }

  try {
    await post(`/api/trace/scan/ack/${productCode.value}`, {})
  } catch (error) {
    if (error?.detail === 'Product is not waiting for this scan') {
      throw error
    }
    if (error?.detail === '当前二维码已被下游扫码确认') {
      return
    }
  }
}

function chooseImages() {
  uni.chooseImage({
    count: 3,
    success: ({ tempFilePaths }) => {
      imagePaths.value = [...imagePaths.value, ...tempFilePaths].slice(0, 3)
    },
  })
}

function removeImage(index) {
  imagePaths.value.splice(index, 1)
}

async function submitForm() {
  if (!productInfo.value) {
    uni.showToast({ title: '请先查询商品', icon: 'none' })
    return
  }

  const missingField = fields.value.find((item) => item.required && !String(form[item.key] || '').trim())
  if (missingField) {
    uni.showToast({ title: `请填写${missingField.label}`, icon: 'none' })
    return
  }

  submitting.value = true
  try {
    fields.value.forEach((field) => {
      normalizeFieldValue(field)
    })

    const payload = {
      product_code: productCode.value,
      ...form,
    }
    const submitUrl = ROLE_ENDPOINTS[role.value]?.submit
    const data = imagePaths.value.length
      ? await upload(submitUrl, payload, imagePaths.value)
      : await postForm(submitUrl, payload)
    result.value = {
      block_hash: data.block_hash || '',
      qrUrl: toAbsoluteUrl(data.next_qr_code || data.consumer_qr_code || ''),
    }
    uni.showToast({ title: '提交成功', icon: 'success' })
  } catch (error) {
    uni.showToast({ title: error?.detail || '提交失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

function backWorkbench() {
  uni.reLaunch({ url: '/pages/workbench/index' })
}
</script>

<style scoped lang="scss">
.timeline {
  margin-top: 24rpx;
}

.profile-inline {
  margin-bottom: 12rpx;
  padding: 22rpx;
  border-radius: 18rpx;
  background: #f7fbf9;
  border: 1rpx solid #e2eee8;
}

.profile-inline__title {
  font-size: 24rpx;
  font-weight: 700;
  color: #2a4a40;
}

.profile-inline__row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14rpx;
  margin-top: 16rpx;
}

.profile-inline__item {
  margin-top: 16rpx;
}

.profile-inline__label {
  font-size: 20rpx;
  color: #8aa19a;
}

.profile-inline__value {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #223a31;
  word-break: break-all;
}

.profile-inline__tip {
  margin-top: 18rpx;
  font-size: 22rpx;
  line-height: 1.7;
  color: #71a090;
}

.picker-field {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  margin-top: 14rpx;
  min-height: 88rpx;
  padding: 0 4rpx;
  border-bottom: 2rpx solid #d8ddd5;
}

.picker-field__placeholder {
  font-size: 27rpx;
  color: #a9b7b2;
}

.input-suffix {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.input--with-suffix {
  flex: 1;
}

.input-suffix__text {
  flex-shrink: 0;
  font-size: 24rpx;
  color: #7f9790;
}

.picker-field__value {
  flex: 1;
  font-size: 27rpx;
  color: #233226;
  word-break: break-all;
}

.picker-field__action {
  flex-shrink: 0;
  font-size: 22rpx;
  color: #71a090;
}

.timeline-title {
  font-size: 24rpx;
  font-weight: 700;
  color: #2f4032;
}

.timeline-item {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  margin-top: 18rpx;
}

.timeline-dot {
  width: 18rpx;
  height: 18rpx;
  margin-top: 8rpx;
  border-radius: 50%;
  background: #9aa199;
  box-shadow: 0 0 0 8rpx rgba(154, 161, 153, 0.12);
}

.timeline-images {
  display: flex;
  gap: 12rpx;
  flex-wrap: wrap;
  margin-top: 14rpx;
}

.timeline-image {
  width: 132rpx;
  height: 132rpx;
  border-radius: 16rpx;
  background: #eef2ef;
}

@media (max-width: 560px) {
  .profile-inline__row {
    grid-template-columns: 1fr;
  }
}

.timeline-body {
  flex: 1;
  padding-bottom: 8rpx;
  border-bottom: 2rpx solid rgba(111, 123, 111, 0.1);
}

.timeline-name {
  font-size: 25rpx;
  font-weight: 600;
  color: #253427;
}

.timeline-time {
  margin-top: 8rpx;
  font-size: 21rpx;
  color: #7a8678;
}

.image-list {
  display: flex;
  flex-wrap: wrap;
  gap: 18rpx;
  margin-top: 16rpx;
}

.image-item,
.image-picker {
  width: 200rpx;
  height: 200rpx;
  border-radius: 24rpx;
  overflow: hidden;
}

.image-item {
  position: relative;
  background: #eeefea;
}

.image-preview {
  width: 100%;
  height: 100%;
}

.image-remove {
  position: absolute;
  right: 0;
  bottom: 0;
  padding: 10rpx 16rpx;
  background: rgba(24, 33, 27, 0.72);
  color: #fffef8;
  font-size: 21rpx;
  border-top-left-radius: 20rpx;
}

.image-picker {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  background: #f3f4ef;
  border: 2rpx dashed rgba(111, 123, 111, 0.16);
}

.image-picker__plus {
  font-size: 42rpx;
  color: #7d847d;
}

.image-picker__text {
  font-size: 22rpx;
  color: #7d847d;
}

.submit-btn {
  margin-top: 30rpx;
}

.result-wrap {
  margin-top: 24rpx;
  border-radius: 28rpx;
  padding: 26rpx;
  background: #f3f4ef;
}

.result-qr {
  width: 420rpx;
  margin: 0 auto;
}

.hash-block {
  margin-top: 18rpx;
  padding: 22rpx 20rpx;
  border-radius: 22rpx;
  background: #f3f4ef;
  font-size: 22rpx;
  line-height: 1.75;
  color: #627162;
  word-break: break-all;
}
</style>
