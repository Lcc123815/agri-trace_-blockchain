<template>
  <div class="p-6 bg-gray-50 min-h-screen">
    <div class="mb-6">
      <h1 class="text-3xl font-bold text-gray-800">商店入库信息填写</h1>
      <p class="text-gray-500 mt-1">扫描商品二维码并填写入库信息</p>
    </div>

    <el-card shadow="never" class="max-w-2xl mx-auto">
      <div class="text-center py-8">
        <el-input
          v-model="productCode"
          placeholder="请输入或扫描商品编号"
          size="large"
          class="mb-4"
          style="max-width: 400px"
        >
          <template #append>
            <el-button type="primary" @click="scanProduct" :loading="scanning">
              <el-icon><Search /></el-icon>
              扫描
            </el-button>
          </template>
        </el-input>
        <div class="mt-3 space-x-2">
          <el-button type="success" @click="openScanner">
            <el-icon><Camera /></el-icon>
            打开摄像头扫码
          </el-button>
          <el-upload
            :auto-upload="false"
            :show-file-list="false"
            accept="image/*"
            :on-change="handleQRImageUpload"
          >
            <el-button type="primary">
              <el-icon><Upload /></el-icon>
              上传二维码图片
            </el-button>
          </el-upload>
        </div>
      </div>

      <div v-if="productInfo" class="mt-6">
        <el-divider content-position="left">商品信息</el-divider>
        
        <div v-if="productInfo.template_images && productInfo.template_images.length > 0" class="mb-4">
          <p class="text-sm text-gray-600 mb-2">商品图片：</p>
          <div class="flex gap-3 flex-wrap">
            <el-image
              v-for="(img, idx) in productInfo.template_images"
              :key="idx"
              :src="getResourceUrl(img)"
              :preview-src-list="getResourceUrls(productInfo.template_images)"
              fit="cover"
              class="w-32 h-32 rounded-lg border-2 border-gray-200"
            />
          </div>
        </div>

        <el-descriptions :column="2" border>
          <el-descriptions-item label="商品编号">{{ productInfo.product_code }}</el-descriptions-item>
          <el-descriptions-item label="商品名称">{{ productInfo.product_name }}</el-descriptions-item>
          <el-descriptions-item label="类别">{{ productInfo.category || '-' }}</el-descriptions-item>
          <el-descriptions-item label="当前状态">
            <el-tag>{{ getStatusLabel(productInfo.current_status) }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <div v-if="productInfo.upstream_stages && productInfo.upstream_stages.length > 0" class="mt-4">
          <el-divider content-position="left">完整溯源链</el-divider>
          <el-timeline>
            <el-timeline-item
              v-for="(stage, idx) in productInfo.upstream_stages"
              :key="idx"
              :timestamp="formatDate(stage.created_at)"
              placement="top"
            >
              <el-card shadow="never" class="bg-green-50">
                <h4 class="font-bold text-sm">{{ getStageTitle(stage.stage_type) }}</h4>
                <p class="text-xs text-gray-600 mt-1">
                  操作人：{{ stage.operator_name }}
                  <span v-if="stage.operator_company"> ({{ stage.operator_company }})</span>
                </p>
                <div class="mt-2 text-xs">
                  <div v-for="(value, key) in stage.stage_data" :key="key" class="text-gray-700">
                    <span class="font-medium">{{ key }}:</span> {{ value }}
                  </div>
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </div>

        <el-divider content-position="left">填写入库信息</el-divider>
        <el-alert type="success" :closable="false" class="mb-4">
          <template #title>
            <span class="text-sm">这是溯源链的最后一环，填写完成后商品即可上架销售</span>
          </template>
        </el-alert>

        <el-form :model="formData" label-width="120px" class="mt-4">
          <el-form-item label="入库时间" required>
            <el-date-picker
              v-model="formData.storage_time"
              type="datetime"
              placeholder="选择入库时间"
              value-format="YYYY-MM-DD HH:mm:ss"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="货架位置">
            <el-input v-model="formData.shelf_location" placeholder="如：A区3号货架" clearable />
          </el-form-item>
          <el-form-item label="销售价格">
            <el-input v-model="formData.sale_price" placeholder="如：29.9元/斤" clearable />
          </el-form-item>
          <el-form-item label="库存数量">
            <el-input v-model="formData.stock_quantity" placeholder="如：100件" clearable />
          </el-form-item>
          <el-form-item label="存储条件">
            <el-input v-model="formData.storage_condition" placeholder="如：冷藏保存 2-8℃" clearable />
          </el-form-item>
          <el-form-item label="现场照片">
            <el-upload
              v-model:file-list="fileList"
              :auto-upload="false"
              list-type="picture-card"
              :limit="5"
              accept="image/*"
            >
              <el-icon><Plus /></el-icon>
            </el-upload>
            <div class="text-xs text-gray-500 mt-1">请上传商品陈列照片（可选）</div>
          </el-form-item>
          <el-form-item label="备注说明">
            <el-input v-model="formData.remarks" type="textarea" :rows="3" placeholder="其他需要说明的信息" clearable />
          </el-form-item>
          <el-form-item>
            <el-button type="success" size="large" @click="submitData" :loading="submitting" class="w-full">
              <el-icon class="mr-1"><Upload /></el-icon>
              提交并完成溯源链
            </el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>

    <el-dialog v-model="showSuccessDialog" title="溯源链完成" width="500px" :close-on-click-modal="false">
      <div class="text-center">
        <el-result icon="success" title="信息已提交并上链，溯源链已完成">
          <template #sub-title>
            <p class="text-sm">区块哈希：<span class="font-mono text-xs">{{ blockHash }}</span></p>
          </template>
        </el-result>
        <el-divider />
        <div class="mb-4">
          <p class="text-base font-bold text-gray-800 mb-3">消费者扫描此二维码</p>
          <p class="text-sm text-gray-600 mb-4">消费者可扫描此二维码查看完整溯源信息</p>
        </div>
        <div class="bg-gray-50 p-6 inline-block rounded-lg">
          <canvas ref="qrcodeCanvas" class="mx-auto"></canvas>
        </div>
        <div class="mt-4">
          <el-button type="primary" @click="downloadQR">
            <el-icon><Upload /></el-icon>
            下载二维码
          </el-button>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="resetForm">继续填写下一个</el-button>
      </template>
    </el-dialog>

    <!-- 摄像头扫码对话框 -->
    <el-dialog v-model="showQRScanner" title="扫描二维码" width="600px" @close="stopCamera">
      <div class="text-center">
        <div v-if="!cameraError" class="qr-scanner-container">
          <video ref="videoElement" class="w-full rounded-lg border-2 border-gray-300" autoplay playsinline style="max-height: 400px;"></video>
          <canvas ref="canvasElement" class="hidden"></canvas>
          <p class="text-sm text-gray-500 mt-4">请将二维码对准摄像头</p>
        </div>
        <div v-else class="p-8">
          <el-result icon="error" title="无法访问摄像头" :sub-title="cameraError">
            <template #extra>
              <el-button type="primary" @click="startCamera">重试</el-button>
            </template>
          </el-result>
        </div>
      </div>
      <template #footer>
        <el-button @click="stopCamera">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Plus, Upload, Camera } from '@element-plus/icons-vue'
import http from '@/api/http'
import { getResourceUrl, getResourceUrls } from '@/config'
import QRCode from 'qrcode'
import jsQR from 'jsqr'

const scanning = ref(false)
const submitting = ref(false)
const productCode = ref('')
const productInfo = ref<any>(null)
const fileList = ref<any[]>([])
const showSuccessDialog = ref(false)
const showQRScanner = ref(false)
const blockHash = ref('')
const nextQRUrl = ref('')
const qrcodeCanvas = ref<HTMLCanvasElement | null>(null)
const videoElement = ref<HTMLVideoElement | null>(null)
const canvasElement = ref<HTMLCanvasElement | null>(null)
const cameraError = ref('')
let videoStream: MediaStream | null = null
let scanInterval: number | null = null

const formData = ref({
  storage_time: '',
  shelf_location: '',
  sale_price: '',
  stock_quantity: '',
  storage_condition: '',
  remarks: ''
})

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

function getStatusLabel(status: string) {
  const map: Record<string, string> = {
    created: '等待农户',
    farmer_done: '等待运输',
    logistics_done: '等待工厂',
    factory_done: '等待商店',
    completed: '已完成'
  }
  return map[status] || status
}

function getStageTitle(stageType: string) {
  const map: Record<string, string> = {
    admin_create: '管理员创建',
    farmer: '农户种植',
    logistics: '运输配送',
    factory: '工厂加工',
    store: '商店入库'
  }
  return map[stageType] || stageType
}

async function scanProduct() {
  if (!productCode.value) {
    ElMessage.warning('请输入商品编号')
    return
  }

  scanning.value = true
  try {
    const res = await http.get(`/trace/scan/${productCode.value}`, {
      params: { stage: 'store' }
    })
    productInfo.value = res.data

    if (res.data.expected_stage !== 'store') {
      ElMessage.warning('该商品当前不在商店入库阶段')
      productInfo.value = null
      return
    }

    ElMessage.success('商品信息加载成功，请填写入库信息')
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '扫描失败')
    productInfo.value = null
  } finally {
    scanning.value = false
  }
}

async function submitData() {
  if (!formData.value.storage_time) {
    ElMessage.warning('请填写入库时间')
    return
  }

  submitting.value = true
  try {
    const data = new FormData()
    data.append('product_code', productCode.value)
    data.append('storage_time', formData.value.storage_time)
    
    if (formData.value.shelf_location) data.append('shelf_location', formData.value.shelf_location)
    if (formData.value.sale_price) data.append('sale_price', formData.value.sale_price)
    if (formData.value.stock_quantity) data.append('stock_quantity', formData.value.stock_quantity)
    if (formData.value.storage_condition) data.append('storage_condition', formData.value.storage_condition)
    if (formData.value.remarks) data.append('remarks', formData.value.remarks)

    fileList.value.forEach(file => {
      if (file.raw) data.append('images', file.raw)
    })

    const res = await http.post('/trace/store/submit', data, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    blockHash.value = res.data.block_hash
    nextQRUrl.value = getResourceUrl(res.data.consumer_qr_code)
    showSuccessDialog.value = true
    
    await nextTick()
    if (qrcodeCanvas.value) {
      await QRCode.toCanvas(qrcodeCanvas.value, productCode.value, {
        width: 280,
        margin: 2
      })
    }
  } catch (e: any) {
    console.error('提交错误:', e)
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

function downloadQR() {
  if (qrcodeCanvas.value) {
    const link = document.createElement('a')
    link.download = `${productCode.value}_consumer_qrcode.png`
    link.href = qrcodeCanvas.value.toDataURL()
    link.click()
  }
}

async function startCamera() {
  cameraError.value = ''
  try {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      throw new Error('浏览器不支持摄像头访问')
    }

    videoStream = await navigator.mediaDevices.getUserMedia({ 
      video: { 
        facingMode: 'environment',
        width: { ideal: 1280 },
        height: { ideal: 720 }
      } 
    })
    
    await nextTick()
    
    if (videoElement.value) {
      videoElement.value.srcObject = videoStream
      await videoElement.value.play()
      startScanning()
      ElMessage.success('摄像头已启动，请对准二维码')
    }
  } catch (err: any) {
    console.error('摄像头访问失败:', err)
    let errorMsg = '无法访问摄像头'
    if (err.name === 'NotAllowedError') {
      errorMsg = '摄像头权限被拒绝，请在浏览器设置中允许访问摄像头'
    } else if (err.name === 'NotFoundError') {
      errorMsg = '未检测到摄像头设备'
    } else if (err.name === 'NotReadableError') {
      errorMsg = '摄像头正被其他应用占用'
    }
    cameraError.value = errorMsg
    ElMessage.error(errorMsg)
  }
}

function startScanning() {
  if (scanInterval) return
  scanInterval = window.setInterval(() => {
    if (videoElement.value && canvasElement.value && videoElement.value.readyState === videoElement.value.HAVE_ENOUGH_DATA) {
      const canvas = canvasElement.value
      const video = videoElement.value
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      const ctx = canvas.getContext('2d')
      if (ctx) {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
        const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height)
        const code = jsQR(imageData.data, imageData.width, imageData.height)
        if (code) {
          productCode.value = code.data
          stopCamera()
          ElMessage.success('扫码成功！')
          scanProduct()
        }
      }
    }
  }, 300)
}

function stopCamera() {
  if (scanInterval) {
    clearInterval(scanInterval)
    scanInterval = null
  }
  if (videoStream) {
    videoStream.getTracks().forEach(track => track.stop())
    videoStream = null
  }
  if (videoElement.value) {
    videoElement.value.srcObject = null
  }
  showQRScanner.value = false
}

async function openScanner() {
  showQRScanner.value = true
  await nextTick()
  setTimeout(() => {
    startCamera()
  }, 100)
}

async function handleQRImageUpload(file: any) {
  try {
    const reader = new FileReader()
    reader.onload = (e) => {
      const img = new Image()
      img.onload = () => {
        const canvas = document.createElement('canvas')
        canvas.width = img.width
        canvas.height = img.height
        const ctx = canvas.getContext('2d')
        if (ctx) {
          ctx.drawImage(img, 0, 0)
          const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height)
          const code = jsQR(imageData.data, imageData.width, imageData.height)
          if (code) {
            productCode.value = code.data
            ElMessage.success('二维码识别成功！')
            scanProduct()
          } else {
            ElMessage.error('未识别到二维码，请上传清晰的二维码图片')
          }
        }
      }
      img.src = e.target?.result as string
    }
    reader.readAsDataURL(file.raw)
  } catch (err) {
    console.error('二维码识别失败:', err)
    ElMessage.error('二维码识别失败')
  }
}

onUnmounted(() => {
  stopCamera()
})

function resetForm() {
  showSuccessDialog.value = false
  productCode.value = ''
  productInfo.value = null
  formData.value = {
    storage_time: '',
    shelf_location: '',
    sale_price: '',
    stock_quantity: '',
    storage_condition: '',
    remarks: ''
  }
  fileList.value = []
}
</script>
