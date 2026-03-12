<template>
  <div class="min-h-screen bg-[#F7F8FA] pb-12 font-sans selection:bg-emerald-200">
    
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
      <!-- 底部柔和遮罩，让上浮卡片过渡更自然 -->
      <div class="absolute bottom-0 w-full h-24 bg-gradient-to-t from-black/40 to-transparent"></div>
    </div>

    <!-- 错误提示 -->
    <div v-if="error" class="px-4 -mt-16 relative z-20">
      <div class="bg-white rounded-xl p-8 shadow-sm text-center">
        <van-icon name="warning" size="48" color="#f87171" />
        <p class="mt-4 text-gray-600">{{ error }}</p>
      </div>
    </div>

    <div v-else-if="productData" class="relative z-20 -mt-12">
      
      <!-- 2. 悬浮主信息卡片 -->
      <div class="mx-3 bg-white rounded-xl shadow-sm p-4 relative overflow-hidden">
        <!-- 认证印章背景 (提升公信力) -->
        <van-icon name="passed" class="absolute top-2 right-2 opacity-5 text-emerald-600 text-[100px] pointer-events-none" />
        
        <div class="flex items-start justify-between relative z-10">
          <h1 class="text-xl font-bold text-gray-900 leading-tight flex-1 mr-4">
            {{ productData.product_name || '优质农产溯源' }}
          </h1>
        </div>

        <div class="mt-3 flex flex-wrap gap-2 relative z-10">
          <span class="px-2 py-0.5 bg-emerald-50 text-emerald-600 text-xs rounded border border-emerald-100 font-medium">
            {{ productData.category || '精选优品' }}
          </span>
          <span class="px-2 py-0.5 bg-blue-50 text-blue-600 text-xs rounded border border-blue-100 font-medium">
            正品保障
          </span>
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
      <div v-if="productData.description || (productData.template_images && productData.template_images.length > 1)" class="mx-3 mt-3 bg-white rounded-xl shadow-sm p-4">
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
      <div class="mx-3 mt-3 bg-white rounded-xl shadow-sm p-4 mb-6">
        <h2 class="text-[15px] font-bold text-gray-800 mb-5 flex items-center gap-2">
          <span class="w-1 h-3.5 bg-emerald-500 rounded-sm"></span>
          溯源档案
        </h2>

        <!-- 时光轴容器 -->
        <div class="relative pl-3">
          <!-- 左侧垂直线条 -->
          <div class="absolute top-2 bottom-4 left-[17px] w-[1px] bg-gray-200"></div>

          <!-- 时光轴节点 -->
          <div v-for="(stage, index) in stages" :key="index" class="relative pl-8 mb-8 last:mb-0">
            <!-- 节点圆点 -->
            <div class="absolute left-0 top-1 w-[11px] h-[11px] rounded-full border-2 border-white shadow-sm z-10"
                 :class="index === 0 ? 'bg-emerald-500 w-[13px] h-[13px] -left-[1px]' : 'bg-gray-300'">
            </div>

            <!-- 阶段名称与时间 (优先使用后端传来的 stage_type_label) -->
            <div class="flex items-center justify-between mb-2">
              <h3 class="text-sm font-bold text-gray-800" :class="{'text-emerald-600': index === 0}">
                {{ stage.stage_type_label || getStageFriendlyName(stage.stage_type) }}
              </h3>
              <span class="text-[11px] text-gray-400 font-mono">{{ formatFriendlyDate(stage.created_at) }}</span>
            </div>

            <!-- 数据卡片内容区 -->
            <div class="bg-[#F8FAFC] rounded-lg p-3 border border-gray-100">
              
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
                  <span class="text-gray-700 font-medium break-all">{{ cleanValue(value) }}</span>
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
      <div class="py-6 text-center">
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

    <!-- 全局加载 -->
    <div v-if="loading" class="fixed inset-0 bg-white flex flex-col items-center justify-center z-50">
      <van-loading type="spinner" color="#10b981" size="30px" />
      <p class="mt-4 text-gray-500 text-sm">正在加载溯源档案...</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, computed } from 'vue'
import { 
  Toast, 
  Icon as VanIcon, 
  Image as VanImage, 
  Loading as VanLoading, 
  ImagePreview as VanImagePreview,
  ActionSheet as VanActionSheet
} from 'vant'

// ===== 基础配置 =====
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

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
const loading = ref(false)
const error = ref<string | null>(null)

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
  const fromQuery = url.searchParams.get('code')
  if (fromQuery) return fromQuery
  const segments = url.pathname.split('/').filter(Boolean)
  return segments[segments.length - 1] || null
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
    quality_status: '质检结果'
  }
  return dict[key] || key
}

function cleanValue(val: any): string {
  if (!val || val === 'undefined' || val === 'undefined,undefined' || val === 'null') {
    return '暂无记录'
  }
  return String(val)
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
      product_code: data.product_code,
      product_name: data.product_name,
      category: data.category,
      description: data.description,
      template_images: data.template_images || [],
      current_status: data.current_status
    }
    
    stages.value = data.upstream_stages || []
    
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
</script>

<style scoped>
.hide-scrollbar::-webkit-scrollbar {
  display: none;
}
.hide-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>