<template>
  <div class="log-page">
    <div class="page-head">
      <div>
        <h1>操作日志</h1>
        <p>把系统里的操作翻成中文，看起来更直观一点。</p>
      </div>
      <div class="head-stats">
        <div class="stat-chip">
          <span>日志数</span>
          <strong>{{ logs.length }}</strong>
        </div>
        <div class="stat-chip accent">
          <span>最近 100 条</span>
          <strong>已加载</strong>
        </div>
      </div>
    </div>

    <el-card shadow="never" class="toolbar-card">
      <div class="toolbar">
        <el-input
          v-model="filters.username"
          clearable
          placeholder="搜索账号"
          style="width: 180px"
          @keyup.enter="loadLogs"
        />
        <el-select v-model="filters.action" clearable placeholder="选择操作" style="width: 180px">
          <el-option
            v-for="option in actionOptions"
            :key="option.value"
            :label="option.label"
            :value="option.value"
          />
        </el-select>
        <el-select v-model="filters.resource_type" clearable placeholder="选择对象" style="width: 160px">
          <el-option label="商品" value="product" />
          <el-option label="用户" value="user" />
          <el-option label="资料申请" value="profile_request" />
          <el-option label="入驻申请" value="onboarding_application" />
          <el-option label="邀请链接" value="onboarding_invite" />
        </el-select>
        <el-button type="primary" plain @click="loadLogs">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </div>
    </el-card>

    <el-card shadow="never" class="table-card">
      <el-table :data="logs" border stripe size="small">
        <el-table-column prop="timestamp" label="时间" width="168">
          <template #default="{ row }">
            {{ formatDateTime(row.timestamp) }}
          </template>
        </el-table-column>
        <el-table-column prop="username" label="账号" width="110" />
        <el-table-column label="身份" width="92">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ getRoleLabel(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="做了什么" min-width="180">
          <template #default="{ row }">
            <div class="action-cell">
              <strong>{{ getActionLabel(row.action) }}</strong>
              <span>{{ getDetailsSummary(row) }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="对象" width="120">
          <template #default="{ row }">
            <span>{{ getResourceLabel(row.resource_type) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="编号" width="170">
          <template #default="{ row }">
            <span class="resource-code">{{ row.resource_id || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="来源" width="132">
          <template #default="{ row }">
            <span class="muted-text">{{ row.ip_address || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="详情" width="92" align="center">
          <template #default="{ row }">
            <el-button text @click="showDetails(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showDetailDialog" title="操作详情" width="540px">
      <div class="detail-list">
        <div v-for="item in currentDetailItems" :key="item.label" class="detail-item">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
      <div v-if="currentDetailsRaw" class="raw-detail">
        <p>原始内容</p>
        <pre>{{ currentDetailsRaw }}</pre>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '../api/http'

type LogRow = {
  id: number
  username: string
  role: string
  action: string
  resource_type: string
  resource_id?: string
  details?: string
  ip_address?: string
  timestamp: string
}

const logs = ref<LogRow[]>([])
const filters = ref({
  username: '',
  action: '',
  resource_type: '',
})

const actionOptions = [
  { label: '创建商品', value: 'create_product' },
  { label: '下发商品', value: 'assign_product' },
  { label: '确认扫码', value: 'acknowledge_stage_scan' },
  { label: '农户提交', value: 'farmer_submit' },
  { label: '运输提交', value: 'logistics_submit' },
  { label: '工厂提交', value: 'factory_submit' },
  { label: '商店提交', value: 'store_submit' },
  { label: '创建用户', value: 'create_user' },
  { label: '更新用户', value: 'update_user' },
  { label: '删除用户', value: 'delete_user' },
]

const showDetailDialog = ref(false)
const currentDetailItems = ref<{ label: string; value: string }[]>([])
const currentDetailsRaw = ref('')

function getRoleLabel(role: string) {
  const map: Record<string, string> = {
    super_admin: '超管',
    admin: '管理员',
    farmer: '农户',
    factory: '工厂',
    logistics: '运输',
    store: '商店',
    auditor: '审计',
  }
  return map[role] || role
}

function getActionLabel(action: string) {
  const map: Record<string, string> = {
    create_product: '创建了商品',
    assign_product: '下发了商品',
    acknowledge_stage_scan: '确认了交接扫码',
    farmer_submit: '提交了种植信息',
    logistics_submit: '提交了运输信息',
    factory_submit: '提交了加工信息',
    store_submit: '提交了入库信息',
    create_user: '创建了用户',
    update_user: '更新了用户',
    delete_user: '删除了用户',
  }
  return map[action] || action
}

function getResourceLabel(resourceType: string) {
  const map: Record<string, string> = {
    product: '商品',
    user: '用户',
    profile_request: '资料申请',
    onboarding_application: '入驻申请',
    onboarding_invite: '邀请链接',
  }
  return map[resourceType] || resourceType || '-'
}

function formatDateTime(value?: string) {
  if (!value) {
    return '-'
  }
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return value
  }
  const pad = (num: number) => String(num).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function parseDetails(details?: string) {
  if (!details) {
    return {}
  }
  try {
    return JSON.parse(details)
  } catch (_error) {
    return {}
  }
}

function toDisplayValue(value: unknown) {
  if (value === null || value === undefined || value === '') {
    return '-'
  }
  if (Array.isArray(value)) {
    return value.join('、') || '-'
  }
  return String(value)
}

function getDetailsSummary(row: LogRow) {
  const details = parseDetails(row.details)
  const summaryMap: Record<string, string> = {
    create_product: `商品名：${toDisplayValue(details.product_name)}`,
    assign_product: `下发给：${toDisplayValue(details.farmer_name)}`,
    acknowledge_stage_scan: `状态从 ${toDisplayValue(details.from_status)} 变为 ${toDisplayValue(details.to_status)}`,
    farmer_submit: `产地：${toDisplayValue(details.planting_location)}`,
    logistics_submit: `司机：${toDisplayValue(details.driver_name)}`,
    factory_submit: `加工方式：${toDisplayValue(details.process_method)}`,
    store_submit: `入库时间：${toDisplayValue(details.storage_time)}`,
    create_user: `账号：${toDisplayValue(details.username || row.resource_id)}`,
    update_user: `账号：${toDisplayValue(details.username || row.resource_id)}`,
    delete_user: `账号：${toDisplayValue(details.username || row.resource_id)}`,
  }
  return summaryMap[row.action] || (row.resource_id ? `编号：${row.resource_id}` : '暂无补充说明')
}

function toDetailLabel(key: string) {
  const map: Record<string, string> = {
    product_name: '商品名称',
    farmer_id: '农户 ID',
    farmer_name: '农户姓名',
    from_status: '原状态',
    to_status: '新状态',
    planting_location: '种植地点',
    planting_date: '种植日期',
    planting_method: '种植方式',
    driver_name: '司机姓名',
    driver_phone: '司机电话',
    vehicle_info: '车辆信息',
    departure_time: '发车时间',
    estimated_arrival: '预计到达',
    process_method: '加工方式',
    process_time: '加工时间',
    quality_report: '质检说明',
    storage_time: '入库时间',
    shelf_location: '货架位置',
    sale_price: '售价',
    stock_quantity: '库存数量',
    username: '账号',
    real_name: '姓名',
    company_name: '单位',
    contact_phone: '电话',
  }
  return map[key] || key
}

async function loadLogs() {
  try {
    const params: Record<string, string> = {}
    if (filters.value.username) {
      params.username = filters.value.username
    }
    if (filters.value.action) {
      params.action = filters.value.action
    }
    if (filters.value.resource_type) {
      params.resource_type = filters.value.resource_type
    }
    const res = await http.get('/admin/logs/operations', { params })
    logs.value = res.data
  } catch (_error: any) {
    ElMessage.error('加载日志失败')
  }
}

function resetFilters() {
  filters.value = {
    username: '',
    action: '',
    resource_type: '',
  }
  loadLogs()
}

/*
 * 2026-03-12
 * 这里保留一份“翻译后详情”和“原始内容”。
 * 管理员平时先看中文字段，后面真要排查接口或旧数据问题，再看原始 JSON。
 */
function showDetails(row: LogRow) {
  const details = parseDetails(row.details)
  currentDetailItems.value = [
    { label: '操作人', value: row.username || '-' },
    { label: '身份', value: getRoleLabel(row.role) },
    { label: '操作', value: getActionLabel(row.action) },
    { label: '对象', value: getResourceLabel(row.resource_type) },
    { label: '编号', value: row.resource_id || '-' },
    { label: '时间', value: formatDateTime(row.timestamp) },
  ]

  Object.entries(details).forEach(([key, value]) => {
    currentDetailItems.value.push({
      label: toDetailLabel(key),
      value: toDisplayValue(value),
    })
  })

  currentDetailsRaw.value = row.details ? JSON.stringify(details, null, 2) : ''
  showDetailDialog.value = true
}

onMounted(() => {
  loadLogs()
})
</script>

<style scoped>
.log-page {
  display: grid;
  gap: 14px;
  padding: 20px;
}

.page-head,
.toolbar-card,
.table-card {
  border-radius: 20px;
}

.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.page-head h1 {
  margin: 0;
  color: #1f2d27;
  font-size: 28px;
}

.page-head p {
  margin: 8px 0 0;
  color: #7a8d84;
  font-size: 13px;
}

.head-stats {
  display: flex;
  gap: 10px;
}

.stat-chip {
  min-width: 88px;
  padding: 12px 14px;
  border: 1px solid #dce9e3;
  border-radius: 18px;
  background: #fbfefd;
}

.stat-chip.accent {
  background: #f6fbf8;
}

.stat-chip span {
  display: block;
  color: #81958c;
  font-size: 12px;
}

.stat-chip strong {
  display: block;
  margin-top: 6px;
  color: #22312b;
  font-size: 15px;
}

.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

:deep(.el-card__body) {
  padding: 14px;
}

:deep(.el-table th.el-table__cell) {
  padding: 10px 0;
}

:deep(.el-table .el-table__cell) {
  padding: 9px 0;
}

.action-cell {
  display: grid;
  gap: 3px;
}

.action-cell strong {
  color: #24342d;
  font-size: 13px;
  font-weight: 600;
}

.action-cell span,
.muted-text,
.resource-code {
  color: #809189;
  font-size: 12px;
}

.resource-code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

.detail-list {
  display: grid;
  gap: 10px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 12px;
  border-radius: 14px;
  background: #f7faf8;
}

.detail-item span {
  color: #7d8f87;
  font-size: 13px;
}

.detail-item strong {
  color: #25352f;
  font-size: 13px;
  font-weight: 600;
  text-align: right;
}

.raw-detail {
  margin-top: 14px;
  padding: 12px;
  border-radius: 14px;
  background: #f7faf8;
}

.raw-detail p {
  margin: 0 0 8px;
  color: #7d8f87;
  font-size: 12px;
}

.raw-detail pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
  color: #4a5d54;
  font-size: 12px;
  line-height: 1.6;
}

@media (max-width: 900px) {
  .page-head {
    flex-direction: column;
  }
}
</style>
