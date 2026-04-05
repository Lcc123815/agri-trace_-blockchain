<template>
  <div class="trace-page min-h-screen pb-12 font-sans selection:bg-emerald-200">
    
    <!-- 1. 全景商品大图 (沉浸式顶图) -->
    <div class="relative w-full h-[280px] bg-gray-200">
      <van-image
        width="100%"
        height="100%"
        fit="cover"
        :src="coverImage"
        class="block"
      >
        <template v-slot:error>
          <div class="w-full h-full bg-gray-100 flex flex-col items-center justify-center text-gray-400">
            <van-icon name="photo-o" size="48" />
            <span class="text-sm mt-2">暂无商品图片</span>
          </div>
        </template>
        <template v-slot:loading>
          <div class="w-full h-full bg-gray-100 flex flex-col items-center justify-center">
            <van-loading type="spinner" size="24px" color="#10b981" />
          </div>
        </template>
      </van-image>
      <div class="absolute inset-x-0 top-0 flex items-start justify-between px-4 pt-4 z-10">
        <div class="trace-floating-chip">
          <van-icon name="certificate" size="14" />
          <span>可信溯源</span>
        </div>
        <div class="trace-floating-chip trace-floating-chip--soft">
          <van-icon name="eye-o" size="14" />
          <span>{{ stages.length }} 个环节</span>
        </div>
      </div>
      <!-- 底部柔和遮罩，让上浮卡片过渡更自然 -->
      <div class="absolute bottom-0 w-full h-24 bg-gradient-to-t from-black/40 to-transparent"></div>
    </div>

    <!-- 错误提示 -->
    <div v-if="error" class="px-4 -mt-16 relative z-20">
      <div class="bg-[#fdfefb] rounded-xl p-8 shadow-sm text-center border border-[#e5efe3]">
        <van-icon name="warning" size="48" color="#f87171" />
        <p class="mt-4 text-gray-600">{{ error }}</p>
      </div>
    </div>

    <div v-else-if="productData" class="relative z-20 -mt-12">
      
      <!-- 2. 悬浮主信息卡片 -->
      <div class="trace-hero-card mx-3 p-4 relative overflow-hidden">
        <!-- 认证印章背景 (提升公信力) -->
        <van-icon name="passed" class="absolute top-2 right-2 opacity-5 text-emerald-600 text-[100px] pointer-events-none" />
        
        <div class="flex items-start justify-between relative z-10">
          <h1 class="text-xl font-bold text-gray-900 leading-tight flex-1 mr-4">
            {{ productData.product_name || '优质农产溯源' }}
          </h1>
        </div>

        <div class="mt-3 flex flex-wrap gap-2 relative z-10">
          <span class="trace-meta-chip trace-meta-chip--emerald">
            {{ productData.category || '精选优品' }}
          </span>
          <span class="trace-meta-chip trace-meta-chip--blue">
            正品保障
          </span>
          <span class="trace-meta-chip trace-meta-chip--amber">
            {{ getCurrentStatusLabel(productData.current_status) }}
          </span>
        </div>

        <div class="trace-summary-grid relative z-10">
          <div class="trace-summary-item">
            <span class="trace-summary-item__label">已记录环节</span>
            <strong class="trace-summary-item__value">{{ stages.length }}</strong>
          </div>
          <div class="trace-summary-item">
            <span class="trace-summary-item__label">最新阶段</span>
            <strong class="trace-summary-item__value">{{ stages[0] ? (stages[0].stage_type_label || getStageFriendlyName(stages[0].stage_type)) : '待更新' }}</strong>
          </div>
        </div>

        <div class="mt-4 pt-4 border-t border-dashed border-gray-100 flex items-center justify-between text-xs text-gray-500 relative z-10">
          <div class="flex items-center gap-1">
            <van-icon name="scan" size="14" />
            <span>溯源码：{{ productCode }}</span>
          </div>
          <div class="flex items-center gap-1 text-emerald-500 font-medium">
            <van-icon name="shield-o" size="14" />
            <span>绿码认证</span>
          </div>
        </div>
      </div>

      <!-- 3. 区块链公信力横幅 (Woozan经典元素) -->
      <div class="mx-3 mt-3 bg-gradient-to-r from-emerald-50 to-green-50 rounded-xl p-3 flex items-center gap-3 border border-emerald-100/50">
        <div class="w-10 h-10 rounded-full bg-emerald-500 flex items-center justify-center shrink-0 shadow-sm">
          <van-icon name="peer-pay" size="20" color="#fff" />
        </div>
        <div class="flex-1">
          <h3 class="text-sm font-bold text-emerald-800">区块链溯源数据中心</h3>
          <p class="text-[10px] text-emerald-600/80 mt-0.5">该商品全生命周期数据已上链，不可篡改</p>
        </div>
      </div>

      <!-- 4. 产品详情区块 -->
      <div v-if="productData.description || (productData.template_images && productData.template_images.length > 1)" class="trace-section-card mx-3 mt-3 p-4">
        <h2 class="text-[15px] font-bold text-gray-800 mb-3 flex items-center gap-2">
          <span class="w-1 h-3.5 bg-emerald-500 rounded-sm"></span>
          产品详情
        </h2>
        
        <p v-if="productData.description" class="text-sm text-gray-600 leading-relaxed text-justify mb-3">
          {{ productData.description }}
        </p>

        <!-- 多图展示 (小图相册) -->
        <div v-if="productData.template_images?.length > 1" class="flex gap-2 overflow-x-auto pb-1 hide-scrollbar">
          <van-image
            v-for="(img, idx) in productData.template_images"
            :key="idx"
            width="90"
            height="90"
            fit="cover"
            radius="8"
            :src="getResourceUrl(img)"
            @click="previewImages(productData.template_images.map((i: string) => getResourceUrl(i)), idx)"
            class="shrink-0 border border-gray-50"
          />
        </div>
      </div>

      <!-- 5. 溯源档案区块 (核心时光轴) -->
      <div class="trace-section-card trace-section-card--timeline mx-3 mt-3 p-4 mb-6">
        <h2 class="text-[15px] font-bold text-gray-800 mb-5 flex items-center gap-2">
          <span class="w-1 h-3.5 bg-emerald-500 rounded-sm"></span>
          溯源档案
        </h2>

        <!-- 时光轴容器 -->
        <div class="relative pl-3">
          <!-- 左侧垂直线条 -->
          <div class="absolute top-2 bottom-4 left-[17px] w-[1px] bg-gray-200"></div>

          <!-- 时光轴节点 -->
          <div v-for="(stage, index) in stages" :key="index" class="relative pl-10 mb-8 last:mb-0">
            <!-- 节点圆点 -->
            <div class="trace-stage-badge absolute left-0 top-0.5 z-10" :class="getStageAccentClass(stage.stage_type, index)">
              <van-icon :name="getStageIcon(stage.stage_type)" size="14" />
            </div>

            <!-- 阶段名称与时间 (优先使用后端传来的 stage_type_label) -->
            <div class="flex items-start justify-between mb-2 gap-3">
              <div>
                <h3 class="text-sm font-bold text-gray-800" :class="{'text-emerald-700': index === 0}">
                  {{ stage.stage_type_label || getStageFriendlyName(stage.stage_type) }}
                </h3>
                <p class="text-[11px] text-gray-400 mt-1">{{ getStageTagline(stage.stage_type) }}</p>
              </div>
              <span class="trace-stage-time">{{ formatFriendlyDate(stage.created_at) }}</span>
            </div>

            <!-- 数据卡片内容区 -->
            <div class="trace-stage-card rounded-[18px] p-3.5">
              
              <!-- 经手人信息 -->
              <div class="flex items-center gap-2.5 mb-3 pb-3 border-b border-gray-200/60">
                <!-- 操作员头像或默认首字母 -->
                <van-image 
                  v-if="stage.operator_avatar_full_url || stage.operator_avatar_url" 
                  :src="stage.operator_avatar_full_url || getResourceUrl(stage.operator_avatar_url)" 
                  round 
                  width="28" 
                  height="28" 
                  class="border border-gray-200 shadow-sm"
                />
                <div v-else class="w-7 h-7 rounded-full bg-emerald-100 flex items-center justify-center text-emerald-600 font-bold text-[11px] shadow-inner">
                  {{ stage.operator_name?.charAt(0) || '员' }}
                </div>
                
                <div class="flex flex-col">
                  <span class="text-xs text-gray-700 font-bold">{{ stage.operator_name || '系统记录' }}</span>
                  <span v-if="stage.operator_company" class="text-[10px] text-gray-400">{{ stage.operator_company }}</span>
                </div>

                <!-- 拨号与复制操作按钮 -->
                <div 
                  v-if="stage.operator_phone" 
                  @click="showPhoneAction(stage.operator_phone)" 
                  class="ml-auto w-7 h-7 bg-emerald-50 rounded-full flex items-center justify-center text-emerald-500 shadow-sm border border-emerald-100/50 cursor-pointer active:bg-emerald-100 transition-colors"
                >
                  <van-icon name="phone-o" size="14" />
                </div>
              </div>

              <!-- 动态数据键值对 -->
              <div v-if="stage.stage_data && Object.keys(stage.stage_data).length > 0" class="space-y-1.5 mb-3">
                <div v-for="(value, key) in stage.stage_data" :key="key" class="flex text-xs">
                  <span class="text-gray-400 w-20 shrink-0">{{ translateKey(key) }}</span>
                  <span class="text-gray-700 font-medium break-all">{{ formatStageValue(key, value) }}</span>
                </div>
              </div>

              <!-- 现场照片 -->
              <div v-if="(stage.image_urls && stage.image_urls.length > 0) || (stage.images && stage.images.length > 0)" class="mt-2">
                <div class="flex gap-2 overflow-x-auto pb-1 hide-scrollbar">
                  <van-image
                    v-for="(imgUrl, imgIdx) in (stage.image_urls || stage.images.map((i: string) => getResourceUrl(i)))"
                    :key="imgIdx"
                    width="60"
                    height="60"
                    fit="cover"
                    radius="4"
                    :src="imgUrl"
                    @click="previewImages(stage.image_urls || stage.images.map((i: string) => getResourceUrl(i)), imgIdx)"
                    class="shrink-0 border border-gray-200"
                  />
                </div>
              </div>

              <!-- 链上哈希 -->
              <div v-if="stage.block_hash" class="mt-3 pt-2 border-t border-dashed border-gray-200">
                <p class="text-[10px] text-gray-400 flex items-center gap-1">
                  <van-icon name="link-o" />
                  上链存证：<span class="font-mono">{{ stage.block_hash.substring(0, 16) }}...</span>
                </p>
              </div>

            </div>
          </div>
        </div>
      </div>

      <!-- 底部版权与技术支持 -->
      <div class="trace-footer py-6 text-center mx-3 rounded-2xl">
        <p class="text-xs text-gray-400 mb-1">由区块链溯源公共服务平台提供技术支持</p>
        <div class="flex items-center justify-center gap-1 text-[10px] text-gray-300">
          <van-icon name="safe-pay" />
          <span>数据真实 · 加密存储 · 无法篡改</span>
        </div>
      </div>

    </div>

    <!-- 图片预览组件 -->
    <van-image-preview v-model:show="preview.show" :images="preview.images" :start-position="preview.start" />

    <!-- 电话操作面板 -->
    <van-action-sheet
      v-model:show="phoneActionSheet.show"
      :actions="phoneActionSheet.actions"
      :description="`联系电话：${phoneActionSheet.phone}`"
      cancel-text="取消"
      close-on-click-action
      @select="onPhoneActionSelect"
    />

    <div class="service-fab" @click="serviceChat.show = true">
      <van-icon name="service-o" size="22" />
      <span>客服</span>
    </div>

    <div v-if="serviceChat.show" class="service-panel-mask" @click="serviceChat.show = false">
      <div class="service-panel" :class="{ 'service-panel--thinking': serviceChat.loading }" @click.stop>
        <div class="service-panel__head">
          <div>
            <strong>在线客服</strong>
            <p>有问题可以直接问，我会先查看当前商品档案，再尽量温柔清楚地回复你。</p>
          </div>
          <button class="service-panel__close" @click="serviceChat.show = false">
            <van-icon name="cross" size="18" />
          </button>
        </div>

        <div ref="serviceBodyRef" class="service-panel__body">
          <div
            v-for="(item, idx) in serviceChat.messages"
            :key="`${item.role}-${idx}`"
            class="service-msg"
            :class="item.role === 'user' ? 'service-msg--user' : 'service-msg--assistant'"
          >
            <span class="service-msg__role">{{ item.role === 'user' ? '我' : '客服' }}</span>
            <p>{{ item.content }}</p>
          </div>
          <div v-if="serviceChat.loading" class="service-thinking">
            <span class="service-thinking__dot"></span>
            <span>AI 正在思考回复...</span>
          </div>
        </div>

        <div class="service-panel__composer">
          <textarea
            v-model="serviceChat.message"
            class="service-panel__input"
            placeholder="例如：为什么扫码后没有流转到下一环节？"
          />
          <button class="service-panel__send" :disabled="serviceChat.loading" @click="sendServiceChat">
            {{ serviceChat.loading ? '发送中...' : '发送' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 全局加载 -->
    <div v-if="loading" class="fixed inset-0 bg-[#eef7ee] flex flex-col items-center justify-center z-50">
      <van-loading type="spinner" color="#10b981" size="30px" />
      <p class="mt-4 text-gray-500 text-sm">正在加载溯源档案...</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import { 
  Toast, 
  Icon as VanIcon, 
  Image as VanImage, 
  Loading as VanLoading, 
  ImagePreview as VanImagePreview,
  ActionSheet as VanActionSheet
} from 'vant'

// ===== 基础配置 =====
const rawApiBaseUrl = import.meta.env.VITE_API_BASE_URL
const defaultBaseUrl = typeof window !== 'undefined' ? window.location.origin : ''
const API_BASE_URL = rawApiBaseUrl === undefined ? defaultBaseUrl : rawApiBaseUrl

function getResourceUrl(path: string): string {
  if (!path) return ''
  // 已经是完整网络路径，直接返回
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:image')) {
    return path
  }
  
  // 核心修复逻辑：防止出现 //uploads 这种双斜杠导致图片加载失败
  const baseUrl = API_BASE_URL.replace(/\/+$/, '')
  const cleanPath = path.replace(/^\/+/, '')
  
  return `${baseUrl}/${cleanPath}`
}

// ===== 状态管理 =====
const productCode = ref('')
const productData = ref<any>(null)
const stages = ref<any[]>([])

function sortStagesLatestFirst(items: any[]): any[] {
  return [...(items || [])].sort((a, b) => {
    const timeA = new Date(a?.created_at || 0).getTime()
    const timeB = new Date(b?.created_at || 0).getTime()
    return timeB - timeA
  })
}
const loading = ref(false)
const error = ref<string | null>(null)
const serviceBodyRef = ref<HTMLElement | null>(null)

const preview = reactive<{ show: boolean; images: string[]; start: number }>({
  show: false,
  images: [],
  start: 0,
})

const phoneActionSheet = reactive({
  show: false,
  phone: '',
  actions: [
    { name: '复制号码', color: '#10b981' },
    { name: '呼叫拨打' }
  ]
})

const serviceChat = reactive({
  show: false,
  message: '',
  loading: false,
  messages: [
    {
      role: 'assistant',
      content: '你好呀，我是溯源客服。我会先结合你当前看到的这件商品资料，再帮你回答流转、扫码和溯源相关问题。',
    },
  ] as Array<{ role: 'user' | 'assistant'; content: string }>,
})

// ===== 计算属性：首图提取 =====
const coverImage = computed(() => {
  // 1. 优先提取：溯源环节中“农户(farmer)”上传的第一张现场照片 (优先使用后端绝对路径 image_urls)
  const farmerStage = stages.value.find(s => s.stage_type === 'farmer')
  if (farmerStage) {
    if (farmerStage.image_urls && farmerStage.image_urls.length > 0) {
      return farmerStage.image_urls[0]
    }
    if (farmerStage.images && farmerStage.images.length > 0) {
      return getResourceUrl(farmerStage.images[0])
    }
  }

  // 2. 备选提取：如果农户没传，使用源头建档的商品模板图
  if (productData.value?.template_images && productData.value.template_images.length > 0) {
    return getResourceUrl(productData.value.template_images[0])
  }
  
  // 3. 兜底提取：高清农产默认图 (稳定图源)
  return 'https://images.unsplash.com/photo-1592982537447-7440770cbfc9?q=80&w=600&auto=format&fit=crop'
})

// ===== 业务逻辑工具函数 =====

function getProductCodeFromUrl(): string | null {
  const url = new URL(window.location.href)
  const fromQuery = url.searchParams.get('code') || url.searchParams.get('product_code')
  if (fromQuery) return fromQuery

  if (url.hash && url.hash.includes('?')) {
    const hashQuery = url.hash.split('?')[1] || ''
    const hashParams = new URLSearchParams(hashQuery)
    const fromHash = hashParams.get('code') || hashParams.get('product_code')
    if (fromHash) return fromHash
  }

  const segments = url.pathname.split('/').filter(Boolean)
  if (segments.length >= 2 && segments[segments.length - 2] === 'trace') {
    return segments[segments.length - 1] || null
  }
  const last = segments[segments.length - 1]
  if (!last || last === 'trace') return null
  return last
}

function translateKey(key: string): string {
  const dict: Record<string, string> = {
    planting_location: '作业地点',
    planting_date: '作业时间',
    planting_method: '种植方式',
    temperature: '环境温度',
    humidity: '环境湿度',
    fertilizer: '施用肥料',
    pesticide: '病虫害防治',
    harvest_date: '采摘时间',
    batch_number: '产品批次',
    quality_status: '质检结果',
    vehicle_info: '车辆信息',
    driver_name: '司机姓名',
    driver_phone: '司机电话',
    departure_time: '发车时间',
    estimated_arrival: '预估运输时长',
    transport_temp: '运输温度',
    transport_distance: '运输距离',
    remarks: '补充说明',
    process_method: '加工工艺',
    process_time: '加工时间',
    quality_report: '质检报告',
    shelf_life: '保质期',
    package_spec: '包装规格',
    storage_time: '入库时间',
    shelf_location: '货架位置',
    sale_price: '销售价格',
    stock_quantity: '库存数量',
    storage_condition: '储存条件'
  }
  return dict[key] || key
}

function cleanValue(val: any): string {
  if (!val || val === 'undefined' || val === 'undefined,undefined' || val === 'null') {
    return '暂无记录'
  }
  return String(val)
}

function formatStageValue(key: string, val: any): string {
  const text = cleanValue(val)
  if (text === '暂无记录') {
    return text
  }

  if (key === 'transport_temp') {
    return normalizeDisplayUnit(text, '℃')
  }
  if (key === 'transport_distance') {
    return normalizeDisplayUnit(text, '公里')
  }
  if (key === 'estimated_arrival') {
    return normalizeDurationDisplay(text)
  }
  return text
}

function normalizeDisplayUnit(value: string, unit: string): string {
  const compact = value.replace(/\s+/g, '')
  if (!compact) {
    return '暂无记录'
  }
  if (compact.endsWith(unit)) {
    return compact
  }
  if (unit === '℃' && compact.endsWith('度')) {
    return `${compact.slice(0, -1)}℃`
  }
  if (/[a-zA-Z一-龥]+$/.test(compact)) {
    return compact
  }
  return `${compact}${unit}`
}

function normalizeDurationDisplay(value: string): string {
  const compact = value.replace(/\s+/g, '')
  if (!compact) {
    return '暂无记录'
  }
  if (/[天小时分钟]/.test(compact)) {
    return compact
  }
  if (/^\d+(\.\d+)?$/.test(compact)) {
    return `${compact}小时`
  }
  return compact
}

function getStageFriendlyName(stageType: string): string {
  const map: Record<string, string> = {
    admin_create: '源头建档发证',
    farmer: '原产地种植采摘',
    logistics: '冷链物流运输',
    factory: '精细加工检测',
    store: '专柜授权上架',
    quality_check: '权威质检认证'
  }
  return map[stageType] || '档案更新'
}

function getCurrentStatusLabel(status?: string): string {
  const map: Record<string, string> = {
    created: '待建档',
    farmer_filled: '农户已提交',
    farmer_done: '待运输接单',
    logistics_filled: '运输已提交',
    logistics_done: '待工厂接单',
    factory_filled: '工厂已提交',
    factory_done: '待商店接单',
    store_filled: '商店已提交',
    store_done: '待消费者查看',
    completed: '已完成'
  }
  return map[status || ''] || '档案更新中'
}

function getStageIcon(stageType: string): string {
  const map: Record<string, string> = {
    admin_create: 'records-o',
    farmer: 'leaf-o',
    logistics: 'logistics',
    factory: 'setting-o',
    store: 'shop-o',
    quality_check: 'passed'
  }
  return map[stageType] || 'description'
}

function getStageAccentClass(stageType: string, index: number): string {
  const map: Record<string, string> = {
    admin_create: 'trace-stage-badge--slate',
    farmer: 'trace-stage-badge--emerald',
    logistics: 'trace-stage-badge--sky',
    factory: 'trace-stage-badge--amber',
    store: 'trace-stage-badge--rose',
    quality_check: 'trace-stage-badge--violet'
  }
  return `${map[stageType] || 'trace-stage-badge--default'} ${index === 0 ? 'trace-stage-badge--active' : ''}`
}

function getStageTagline(stageType: string): string {
  const map: Record<string, string> = {
    admin_create: '完成源头建档与编码生成',
    farmer: '记录产地与种植采收信息',
    logistics: '记录运输交接与冷链过程',
    factory: '记录加工与质检节点',
    store: '记录入库与销售上架信息',
    quality_check: '记录检测与认证结果'
  }
  return map[stageType] || '链路信息已同步归档'
}

function formatFriendlyDate(dateStr: string): string {
  const date = new Date(dateStr)
  const month = (date.getMonth() + 1).toString().padStart(2, '0')
  const day = date.getDate().toString().padStart(2, '0')
  const hour = date.getHours().toString().padStart(2, '0')
  const minute = date.getMinutes().toString().padStart(2, '0')
  return `${date.getFullYear()}-${month}-${day} ${hour}:${minute}`
}

function previewImages(images: string[], startIndex = 0) {
  if (!images?.length) return
  preview.images = images
  preview.start = startIndex
  preview.show = true
}

// 电话点击展示面板
function showPhoneAction(phone: string) {
  phoneActionSheet.phone = phone
  phoneActionSheet.show = true
}

// 电话面板操作回调
function onPhoneActionSelect(action: any) {
  if (action.name === '复制号码') {
    copyToClipboard(phoneActionSheet.phone)
  } else if (action.name === '呼叫拨打') {
    window.location.href = `tel:${phoneActionSheet.phone}`
  }
}

// 兼容性剪贴板复制方法
function copyToClipboard(text: string) {
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(() => {
      Toast.success('复制成功')
    }).catch(() => {
      Toast.fail('复制失败')
    })
  } else {
    // 降级方案 (兼容某些移动端内置浏览器)
    const textArea = document.createElement("textarea")
    textArea.value = text
    textArea.style.position = "fixed"
    textArea.style.left = "-999999px"
    textArea.style.top = "-999999px"
    document.body.appendChild(textArea)
    textArea.focus()
    textArea.select()
    try {
      document.execCommand('copy')
      Toast.success('复制成功')
    } catch (err) {
      Toast.fail('复制失败')
    }
    textArea.remove()
  }
}

async function sendServiceChat() {
  const question = serviceChat.message.trim()
  if (!question) {
    Toast('请输入问题')
    return
  }

  serviceChat.messages.push({
    role: 'user',
    content: question,
  })
  serviceChat.message = ''
  serviceChat.loading = true
  try {
    const res = await fetch(`${API_BASE_URL}/api/admin/system-settings/public-chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: question,
        history: serviceChat.messages.slice(0, -1),
        product_id: productData.value?.product_id || null,
        product_code: productCode.value || productData.value?.product_code || null,
      }),
    })

    const data = await res.json()
    if (!res.ok) {
      throw new Error(data?.detail || '客服暂时不可用')
    }

    serviceChat.messages.push({
      role: 'assistant',
      content: data.reply || '已收到，但暂时没有生成回复。',
    })
  } catch (error: any) {
    console.error(error)
    serviceChat.messages.push({
      role: 'assistant',
      content: error?.message || '客服暂时不可用，请稍后再试',
    })
    Toast.fail(error?.message || '客服暂时不可用，请稍后再试')
  } finally {
    serviceChat.loading = false
  }
}

function scrollServiceToBottom() {
  nextTick(() => {
    if (!serviceBodyRef.value) {
      return
    }
    serviceBodyRef.value.scrollTop = serviceBodyRef.value.scrollHeight
  })
}

// ===== API请求 =====
async function fetchTrace() {
  const code = getProductCodeFromUrl()
  if (!code) {
    error.value = '未检测到溯源码，请重新扫描商品二维码'
    return
  }

  productCode.value = code
  loading.value = true
  error.value = null
  
  try {
    const res = await fetch(`${API_BASE_URL}/api/trace/scan/${encodeURIComponent(code)}`)
    if (!res.ok) {
      throw new Error('未查询到该商品信息，请确认溯源码无误')
    }
    const data = await res.json()
    
    productData.value = {
      product_id: data.product_id,
      product_code: data.product_code,
      product_name: data.product_name,
      category: data.category,
      description: data.description,
      template_images: data.template_images || [],
      current_status: data.current_status
    }
    
    stages.value = sortStagesLatestFirst(data.upstream_stages || [])
    
  } catch (e: any) {
    console.error(e)
    error.value = e?.message || '网络通讯异常，请稍后重试'
    Toast.fail('获取档案失败')
  } finally {
    setTimeout(() => {
      loading.value = false
    }, 400)
  }
}

// ===== 初始化 =====
onMounted(() => {
  fetchTrace()
})

watch(
  () => [serviceChat.show, serviceChat.loading, serviceChat.messages.length],
  () => {
    if (!serviceChat.show) {
      return
    }
    scrollServiceToBottom()
  },
)
</script>

<style scoped>
.trace-page {
  background:
    radial-gradient(circle at top left, rgba(196, 232, 208, 0.9), transparent 34%),
    radial-gradient(circle at top right, rgba(228, 242, 220, 0.9), transparent 28%),
    linear-gradient(180deg, #edf7ef 0%, #f6fbf6 38%, #f2f8f1 100%);
}

.trace-floating-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 10px;
  border-radius: 999px;
  backdrop-filter: blur(10px);
  background: rgba(16, 24, 20, 0.36);
  color: #f7fffb;
  font-size: 12px;
  line-height: 1;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.16);
}

.trace-floating-chip--soft {
  background: rgba(248, 253, 250, 0.84);
  color: #275b47;
}

.trace-hero-card {
  background: rgba(253, 254, 251, 0.96);
  border: 1px solid #e5efe3;
  border-radius: 24px;
  box-shadow: 0 18px 38px rgba(35, 74, 53, 0.08);
}

.trace-meta-chip {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  border: 1px solid transparent;
}

.trace-meta-chip--emerald {
  background: #ecfaf2;
  color: #1f8a5b;
  border-color: #caeeda;
}

.trace-meta-chip--blue {
  background: #eef5ff;
  color: #356bc4;
  border-color: #d9e8ff;
}

.trace-meta-chip--amber {
  background: #fff5e7;
  color: #c47b25;
  border-color: #f8dfba;
}

.trace-summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-top: 14px;
}

.trace-summary-item {
  padding: 12px 14px;
  border-radius: 16px;
  background: linear-gradient(180deg, #f8fcf8 0%, #f1f8f2 100%);
  border: 1px solid #e3efe5;
}

.trace-summary-item__label {
  display: block;
  font-size: 11px;
  color: #7b9486;
}

.trace-summary-item__value {
  display: block;
  margin-top: 6px;
  font-size: 14px;
  color: #18392f;
}

.trace-section-card {
  background: rgba(253, 254, 251, 0.96);
  border: 1px solid #e5efe3;
  border-radius: 22px;
  box-shadow: 0 16px 32px rgba(35, 74, 53, 0.06);
}

.trace-section-card--timeline {
  box-shadow: 0 22px 44px rgba(35, 74, 53, 0.07);
}

.trace-stage-card {
  background: linear-gradient(180deg, #fbfefb 0%, #f5fbf6 100%);
  border: 1px solid #e4efe5;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.7);
}

.trace-stage-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  color: #fff;
  box-shadow: 0 10px 22px rgba(38, 74, 57, 0.14);
  border: 2px solid rgba(255, 255, 255, 0.95);
}

.trace-stage-badge--active {
  transform: scale(1.08);
}

.trace-stage-badge--slate {
  background: linear-gradient(135deg, #7b8a96 0%, #5b6974 100%);
}

.trace-stage-badge--emerald {
  background: linear-gradient(135deg, #20b16a 0%, #14804c 100%);
}

.trace-stage-badge--sky {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
}

.trace-stage-badge--amber {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.trace-stage-badge--rose {
  background: linear-gradient(135deg, #ef5f7a 0%, #d93d62 100%);
}

.trace-stage-badge--violet {
  background: linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%);
}

.trace-stage-badge--default {
  background: linear-gradient(135deg, #7b8a96 0%, #5b6974 100%);
}

.trace-stage-time {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  padding: 5px 10px;
  border-radius: 999px;
  background: #f3f8f3;
  border: 1px solid #dfece1;
  color: #7b9486;
  font-size: 11px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, Liberation Mono, Courier New, monospace;
}

.trace-footer {
  background: linear-gradient(180deg, rgba(250, 253, 249, 0.75) 0%, rgba(239, 247, 238, 0.92) 100%);
  border: 1px solid rgba(229, 239, 227, 0.9);
}

.service-fab {
  position: fixed;
  right: 16px;
  bottom: 22px;
  z-index: 45;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 12px 14px;
  border-radius: 999px;
  background: linear-gradient(135deg, #22b573 0%, #16945b 100%);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  box-shadow: 0 16px 30px rgba(25, 110, 70, 0.22);
}

.service-panel-mask {
  position: fixed;
  inset: 0;
  z-index: 55;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding: 16px;
  background: rgba(16, 24, 20, 0.28);
}

.service-panel {
  width: 100%;
  max-width: 520px;
  border-radius: 24px;
  background: #fcfffc;
  border: 1px solid #e5efe3;
  box-shadow: 0 24px 48px rgba(24, 56, 43, 0.14);
  overflow: hidden;
  position: relative;
}

.service-panel::before {
  content: '';
  position: absolute;
  inset: -2px;
  border-radius: 26px;
  padding: 2px;
  background: linear-gradient(120deg, #52d9ff, #7b61ff, #ff6ec7, #ffd166, #52d9ff);
  background-size: 240% 240%;
  opacity: 0;
  transition: opacity 0.25s ease;
  animation: service-rainbow 2.4s linear infinite;
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
          mask-composite: exclude;
  pointer-events: none;
}

.service-panel--thinking::before {
  opacity: 1;
}

.service-panel__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 16px 12px;
  border-bottom: 1px solid #eef3ee;
}

.service-panel__head strong {
  display: block;
  color: #18392f;
  font-size: 16px;
}

.service-panel__head p {
  margin: 6px 0 0;
  color: #7d9287;
  font-size: 12px;
  line-height: 1.6;
}

.service-panel__close {
  border: 0;
  background: transparent;
  color: #6d8478;
}

.service-panel__body {
  padding: 16px;
  max-height: 42vh;
  overflow-y: auto;
  background: linear-gradient(180deg, #fbfefb 0%, #f6faf7 100%);
  display: grid;
  gap: 10px;
}

.service-msg {
  padding: 12px 14px;
  border-radius: 18px;
  border: 1px solid #e7efea;
}

.service-msg__role {
  display: inline-block;
  margin-bottom: 6px;
  font-size: 11px;
  font-weight: 700;
  color: #7e9488;
}

.service-msg--assistant {
  background: #ffffff;
}

.service-msg--user {
  margin-left: auto;
  background: linear-gradient(180deg, #effaf4 0%, #e6f7ef 100%);
  border-color: #d6ecdf;
}

.service-msg p {
  margin: 0;
  color: #466055;
  font-size: 13px;
  line-height: 1.8;
  white-space: pre-wrap;
}

.service-thinking {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid #e6eee8;
  color: #6f877b;
  font-size: 12px;
}

.service-thinking__dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: linear-gradient(135deg, #37c97e 0%, #6a7bff 100%);
  animation: service-pulse 1.2s ease-in-out infinite;
}

.service-panel__composer {
  padding: 12px 16px 16px;
  display: grid;
  gap: 10px;
  background: #fcfffc;
}

.service-panel__input {
  width: 100%;
  min-height: 88px;
  padding: 12px 14px;
  border: 1px solid #dfeae2;
  border-radius: 16px;
  resize: none;
  color: #244236;
  background: #f9fcfa;
}

.service-panel__send {
  height: 42px;
  border: 0;
  border-radius: 14px;
  background: linear-gradient(135deg, #22b573 0%, #16945b 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
}

.service-panel__send:disabled {
  opacity: 0.65;
}

@keyframes service-rainbow {
  0% {
    background-position: 0% 50%;
  }
  100% {
    background-position: 200% 50%;
  }
}

@keyframes service-pulse {
  0%, 100% {
    transform: scale(0.9);
    opacity: 0.6;
  }
  50% {
    transform: scale(1.15);
    opacity: 1;
  }
}

.hide-scrollbar::-webkit-scrollbar {
  display: none;
}
.hide-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>
