<template>
  <div class="p-6 bg-gray-50 min-h-screen">
    <!-- 页面标题 -->
    <div class="mb-6">
      <h1 class="text-3xl font-bold text-gray-800">商品管理</h1>
      <p class="text-gray-500 mt-1">创建商品模板并生成溯源二维码</p>
    </div>

    <!-- 操作栏 -->
    <div class="mb-6 flex justify-between items-center">
      <div class="flex gap-3">
        <el-select v-model="filterStatus" placeholder="筛选状态" style="width: 150px" clearable @change="loadProducts">
          <el-option label="全部" value="" />
          <el-option label="等待农户" value="created" />
          <el-option label="农户已完成" value="farmer_done" />
          <el-option label="运输已完成" value="logistics_done" />
          <el-option label="工厂已完成" value="factory_done" />
          <el-option label="已完成" value="completed" />
        </el-select>
      </div>
      <el-button type="primary" size="large" @click="showCreateDialog = true">
        <el-icon class="mr-1"><Plus /></el-icon>
        创建商品
      </el-button>
    </div>

    <!-- 商品列表 -->
    <el-card shadow="never" class="border-0">
      <el-table :data="products" v-loading="loading" stripe>
        <el-table-column prop="product_code" label="商品编号" width="200" />
        <el-table-column prop="product_name" label="商品名称" width="180" />
        <el-table-column prop="category" label="类别" width="120" />
        <el-table-column label="当前状态" width="150">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.current_status)">
              {{ getStatusLabel(row.current_status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="scan_count" label="扫码次数" width="96" />
        <el-table-column prop="trace_view_count" label="查看次数" width="96" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="350">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">查看详情</el-button>
            <el-button size="small" type="primary" @click="showQRCode(row)">查看二维码</el-button>
            <el-button 
              v-if="row.current_status === 'created'" 
              size="small" 
              type="success" 
              @click="showAssignDialog(row)"
            >
              下发给农户
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建商品对话框 -->
    <el-dialog v-model="showCreateDialog" title="创建商品模板" width="600px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="商品名称" required>
          <el-input v-model="createForm.product_name" placeholder="请输入商品名称" />
        </el-form-item>
        <el-form-item label="商品类别">
          <el-input v-model="createForm.category" placeholder="如：水果、蔬菜等" />
        </el-form-item>
        <el-form-item label="商品描述">
          <el-input v-model="createForm.description" type="textarea" :rows="3" placeholder="简要描述商品信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createProduct" :loading="creating">创建并生成二维码</el-button>
      </template>
    </el-dialog>

    <!-- 二维码显示对话框 -->
    <el-dialog v-model="showQRDialog" title="商品溯源二维码" width="450px">
      <div class="text-center">
        <div class="mb-4">
          <p class="text-sm text-gray-600">商品编号：<span class="font-mono font-bold">{{ currentProduct?.product_code }}</span></p>
          <p class="text-sm text-gray-600 mt-1">当前阶段：<el-tag size="small" :type="getStatusType(currentProduct?.current_status)">{{ getStatusLabel(currentProduct?.current_status) }}</el-tag></p>
        </div>
        <div class="bg-white p-4 inline-block rounded-lg shadow-sm">
          <img :src="currentQRUrl" alt="二维码" style="width: 280px; height: 280px;" />
        </div>
        <p class="text-xs text-gray-500 mt-4">请将此二维码发送给下一环节操作人员</p>
        <el-button type="primary" class="mt-4" @click="downloadQR">下载二维码</el-button>
      </div>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="商品溯源详情" width="900px">
      <div v-if="detailData">
        <!-- 商品信息 -->
        <el-descriptions title="商品信息" :column="2" border>
          <el-descriptions-item label="商品编号">{{ detailData.product.product_code }}</el-descriptions-item>
          <el-descriptions-item label="商品名称">{{ detailData.product.product_name }}</el-descriptions-item>
          <el-descriptions-item label="类别">{{ detailData.product.category || '-' }}</el-descriptions-item>
          <el-descriptions-item label="当前状态">
            <el-tag :type="getStatusType(detailData.product.current_status)">
              {{ getStatusLabel(detailData.product.current_status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="扫码次数">{{ detailData.product.scan_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="查看次数">{{ detailData.product.trace_view_count || 0 }}</el-descriptions-item>
          <el-descriptions-item label="创建人">{{ detailData.creator_name }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(detailData.product.created_at) }}</el-descriptions-item>
        </el-descriptions>

        <!-- 商品模板图片 -->
        <div v-if="detailData.product.template_images && detailData.product.template_images.length > 0" class="mt-4">
          <h4 class="text-sm font-bold mb-2 text-gray-700">商品图片</h4>
          <div class="flex gap-2 flex-wrap">
            <el-image
              v-for="(img, idx) in detailData.product.template_images"
              :key="idx"
              :src="getResourceUrl(img)"
              :preview-src-list="getResourceUrls(detailData.product.template_images)"
              fit="cover"
              class="w-24 h-24 rounded border"
            />
          </div>
        </div>

        <!-- 溯源链 -->
        <div class="mt-6">
          <h3 class="text-lg font-bold mb-4">溯源链</h3>
          <el-timeline>
            <el-timeline-item
              v-for="stage in detailData.stages"
              :key="stage.id"
              :timestamp="formatDate(stage.created_at)"
              placement="top"
            >
              <el-card>
                <div class="flex justify-between items-start mb-3">
                  <div class="flex-1">
                    <h4 class="font-bold text-base">{{ getStageTitle(stage.stage_type) }}</h4>
                    <p class="text-sm text-gray-600 mt-1">
                      操作人：{{ stage.operator_name }}
                      <span v-if="stage.operator_company"> ({{ stage.operator_company }})</span>
                    </p>
                    <p v-if="stage.operator_phone" class="text-sm text-gray-600">
                      联系电话：{{ stage.operator_phone }}
                    </p>
                  </div>
                  <el-tag v-if="stage.is_on_chain" type="success" size="small">已上链</el-tag>
                </div>
                
                <!-- 环节数据 -->
                <div class="mt-2 text-sm bg-gray-50 p-3 rounded">
                  <div v-for="(value, key) in stage.stage_data" :key="key" class="text-gray-700 mb-1">
                    <span class="font-medium">{{ getStageFieldLabel(String(key)) }}:</span> {{ formatStageFieldValue(String(key), value) }}
                  </div>
                </div>

                <!-- 环节图片 -->
                <div v-if="stage.images && stage.images.length > 0" class="mt-3">
                  <p class="text-xs text-gray-500 mb-2">现场照片：</p>
                  <div class="flex gap-2 flex-wrap">
                    <el-image
                      v-for="(img, idx) in stage.images"
                      :key="idx"
                      :src="getResourceUrl(img)"
                      :preview-src-list="getResourceUrls(stage.images)"
                      fit="cover"
                      class="w-20 h-20 rounded border"
                    />
                  </div>
                </div>

                <!-- 区块哈希 -->
                <div v-if="stage.block_hash" class="mt-2 text-xs text-gray-400">
                  区块哈希：{{ stage.block_hash }}
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
    </el-dialog>

    <!-- 下发给农户对话框 -->
    <el-dialog v-model="showAssignDialogVisible" title="下发商品给农户" width="500px">
      <el-form label-width="100px">
        <el-form-item label="商品编号">
          <el-input :value="assignProduct?.product_code" disabled />
        </el-form-item>
        <el-form-item label="商品名称">
          <el-input :value="assignProduct?.product_name" disabled />
        </el-form-item>
        <el-form-item label="选择农户" required>
          <el-select v-model="selectedFarmerId" placeholder="请选择农户" style="width: 100%">
            <el-option
              v-for="farmer in farmers"
              :key="farmer.id"
              :label="`${farmer.real_name || farmer.username} (${farmer.company_name || '无公司'})`"
              :value="farmer.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAssignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="assignToFarmer" :loading="assigning">确认下发</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import http from '@/api/http'
import { getResourceUrl, getResourceUrls } from '@/config'

const loading = ref(false)
const creating = ref(false)
const assigning = ref(false)
const products = ref<any[]>([])
const farmers = ref<any[]>([])
const filterStatus = ref('')

const showCreateDialog = ref(false)
const showQRDialog = ref(false)
const showDetailDialog = ref(false)
const showAssignDialogVisible = ref(false)

const createForm = ref({
  product_name: '',
  category: '',
  description: ''
})

const currentProduct = ref<any>(null)
const assignProduct = ref<any>(null)
const selectedFarmerId = ref<number | null>(null)
const currentQRUrl = ref('')
const detailData = ref<any>(null)

function getStatusLabel(status: string) {
  const map: Record<string, string> = {
    created: '等待农户',
    farmer_filled: '农户已提交',
    farmer_done: '等待运输',
    logistics_filled: '运输已提交',
    logistics_done: '等待工厂',
    factory_filled: '工厂已提交',
    factory_done: '等待商店',
    store_filled: '商店已提交',
    store_done: '待消费者查看',
    completed: '已完成'
  }
  return map[status] || status
}

function getStatusType(status: string) {
  const map: Record<string, any> = {
    created: 'info',
    farmer_filled: 'success',
    farmer_done: 'warning',
    logistics_filled: 'success',
    logistics_done: 'warning',
    factory_filled: 'success',
    factory_done: 'warning',
    store_filled: 'success',
    store_done: 'success',
    completed: 'success'
  }
  return map[status] || 'info'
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

function getStageFieldLabel(key: string) {
  const map: Record<string, string> = {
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
  return map[key] || key
}

function formatStageFieldValue(key: string, value: unknown) {
  const text = cleanStageFieldValue(value)
  if (text === '暂无记录') {
    return text
  }
  if (key === 'transport_temp') {
    return normalizeStageUnit(text, '℃')
  }
  if (key === 'transport_distance') {
    return normalizeStageUnit(text, '公里')
  }
  if (key === 'estimated_arrival') {
    return normalizeStageDuration(text)
  }
  return text
}

function cleanStageFieldValue(value: unknown) {
  const text = String(value ?? '').trim()
  if (!text || text === 'undefined' || text === 'null' || text === 'undefined,undefined') {
    return '暂无记录'
  }
  return text
}

function normalizeStageUnit(value: string, unit: string) {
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

function normalizeStageDuration(value: string) {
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

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

async function loadProducts() {
  loading.value = true
  try {
    const res = await http.get('/admin/products/list', {
      params: { status: filterStatus.value || undefined }
    })
    products.value = res.data
  } catch (e: any) {
    ElMessage.error('加载商品列表失败')
  } finally {
    loading.value = false
  }
}

async function createProduct() {
  if (!createForm.value.product_name) {
    ElMessage.warning('请输入商品名称')
    return
  }

  creating.value = true
  try {
    const formData = new FormData()
    formData.append('product_name', createForm.value.product_name)
    if (createForm.value.category) formData.append('category', createForm.value.category)
    if (createForm.value.description) formData.append('description', createForm.value.description)

    const res = await http.post('/admin/products/create', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })

    ElMessage.success('商品创建成功')
    showCreateDialog.value = false
    createForm.value = { product_name: '', category: '', description: '' }
    loadProducts()

    // 显示二维码
    currentProduct.value = res.data
    showQRCode(res.data)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '创建失败')
  } finally {
    creating.value = false
  }
}

function showQRCode(product: any) {
  currentProduct.value = product
  currentQRUrl.value = getResourceUrl(`api/admin/products/${product.product_code}/qrcode`)
  showQRDialog.value = true
}

async function viewDetail(product: any) {
  try {
    const res = await http.get(`/admin/products/${product.product_code}`)
    detailData.value = res.data
    showDetailDialog.value = true
  } catch (e: any) {
    ElMessage.error('加载详情失败')
  }
}

function downloadQR() {
  const link = document.createElement('a')
  link.href = currentQRUrl.value
  link.download = `${currentProduct.value.product_code}_qrcode.png`
  link.click()
}

async function loadFarmers() {
  try {
    const res = await http.get('/admin/users/', {
      params: { role: 'farmer' }
    })
    farmers.value = res.data
  } catch (e: any) {
    ElMessage.error('加载农户列表失败')
  }
}

function showAssignDialog(product: any) {
  assignProduct.value = product
  selectedFarmerId.value = null
  showAssignDialogVisible.value = true
  loadFarmers()
}

async function assignToFarmer() {
  if (!selectedFarmerId.value) {
    ElMessage.warning('请选择农户')
    return
  }

  assigning.value = true
  try {
    await http.post(`/admin/products/${assignProduct.value.product_code}/assign`, {
      farmer_id: selectedFarmerId.value
    })
    ElMessage.success('下发成功')
    showAssignDialogVisible.value = false
    loadProducts()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '下发失败')
  } finally {
    assigning.value = false
  }
}

onMounted(() => {
  loadProducts()
})
</script>
