<template>
  <div class="dashboard-page">
    <section class="overview-shell panel-surface">
      <div class="overview-copy">
        <div class="overview-badge">
          <el-icon><Grid /></el-icon>
          <span>{{ greeting }}，欢迎进入后台总览</span>
        </div>
        <h1>农产品溯源系统后台驾驶舱</h1>
        <p>
          这里优先展示商品建档、流转状态、扫码热度和待处理环节。先看商品链路，再进具体业务页处理会更顺手。
        </p>
        <div class="overview-tags">
          <span>商品建档</span>
          <span>流转状态</span>
          <span>扫码热度</span>
        </div>
      </div>
      <div class="overview-side">
        <div class="side-mini-card">
          <span>商品总量</span>
          <strong>{{ formatNumber(totalProductCount) }}</strong>
          <small>当前系统内已建档商品</small>
        </div>
        <div class="side-mini-card active">
          <span>完成率</span>
          <strong>{{ completedRate }}%</strong>
          <small>按商品已完成流转估算</small>
        </div>
      </div>
    </section>

    <section class="top-grid">
      <div class="metric-area">
        <div class="metric-row">
          <div
            v-for="card in summaryCards"
            :key="card.key"
            class="metric-card panel-surface hover-lift"
            :class="card.tone"
            @click="go(card.path)"
          >
            <div class="metric-head">
              <span class="metric-title">{{ card.title }}</span>
              <div class="metric-icon">
                <el-icon><component :is="card.icon" /></el-icon>
              </div>
            </div>
            <div class="metric-value-row">
              <strong>{{ formatNumber(card.value) }}</strong>
              <span class="metric-unit">{{ card.unit }}</span>
            </div>
            <div class="metric-foot">
              <span>{{ card.caption }}</span>
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
        </div>

        <div class="feature-panel panel-surface">
          <div class="section-head">
            <div>
              <h2>高频工作台</h2>
              <p>优先放商品建档、流转和审核入口，首页就能直接切过去。</p>
            </div>
          </div>
          <div class="feature-grid">
            <button
              v-for="item in quickEntries"
              :key="item.key"
              type="button"
              class="feature-item hover-lift"
              @click="go(item.path)"
            >
              <div
                class="feature-art"
                :class="item.artClass"
                :style="item.image ? {
                  '--feature-image-position': item.imagePosition,
                } : undefined"
              >
                <img
                  v-if="item.image"
                  :src="item.image"
                  :alt="item.title"
                  class="feature-art__image"
                />
                <div v-if="item.image" class="feature-art__overlay"></div>
                <div class="feature-art__badge">{{ item.artBadge }}</div>
                <div v-if="!item.image" class="feature-art__panel">
                  <el-icon><component :is="item.artIcon" /></el-icon>
                </div>
                <strong>{{ item.artTitle }}</strong>
                <small>{{ item.artHint }}</small>
              </div>
              <strong>{{ item.title }}</strong>
              <small>{{ item.desc }}</small>
            </button>
          </div>
        </div>
      </div>

      <aside class="donut-panel panel-surface">
        <div class="section-head compact">
          <div>
            <h2>数据统计</h2>
            <p>按商品流转状态汇总当前平台运行情况。</p>
          </div>
        </div>
        <div class="donut-wrap">
          <div class="donut-chart" :style="donutStyle">
            <div class="donut-center">
              <span>商品总数</span>
              <strong>{{ formatNumber(totalFocusCount) }}</strong>
            </div>
          </div>
          <div class="legend-list">
            <div v-for="item in donutItems" :key="item.key" class="legend-item">
              <div class="legend-main">
                <span class="legend-dot" :style="{ background: item.color }"></span>
                <span class="legend-label">{{ item.label }}</span>
              </div>
              <strong>{{ formatNumber(item.value) }}</strong>
            </div>
          </div>
        </div>
      </aside>
    </section>

    <section class="bottom-grid">
      <div class="chart-panel panel-surface">
        <div class="section-head">
          <div>
            <h2>商品热度</h2>
            <p>{{ activeChartMeta.description }}</p>
          </div>
          <div class="chart-tabs">
            <button
              v-for="tab in chartTabs"
              :key="tab.key"
              type="button"
              class="chart-tab-btn"
              :class="{ active: activeChartTab === tab.key }"
              @click="activeChartTab = tab.key"
            >
              {{ tab.label }}
            </button>
          </div>
        </div>

        <div class="chart-legend">
          <span><i class="legend-dot green"></i>{{ activeChartMeta.primaryLabel }}</span>
          <span><i class="legend-dot amber"></i>{{ activeChartMeta.secondaryLabel }}</span>
        </div>

        <div class="line-chart" @mouseleave="hoveredPointKey = ''">
          <svg
            class="line-chart__svg"
            :viewBox="`0 0 ${chartLayout.width} ${chartLayout.height}`"
            preserveAspectRatio="none"
          >
            <line
              v-for="axis in chartAxes"
              :key="axis.key"
              :x1="chartLayout.paddingX"
              :x2="chartLayout.width - chartLayout.paddingX"
              :y1="axis.y"
              :y2="axis.y"
              class="chart-grid-line"
            />
            <polyline :points="chartPrimaryLine" class="chart-line chart-line--green" />
            <polyline :points="chartSecondaryLine" class="chart-line chart-line--amber" />
            <rect
              v-for="point in chartPoints"
              :key="`${point.key}-hover`"
              :x="point.hitX"
              :y="chartLayout.top"
              :width="point.hitWidth"
              :height="chartLayout.height - chartLayout.top - chartLayout.bottom"
              class="chart-hover-zone"
              @mouseenter="hoveredPointKey = point.key"
            />
            <g v-for="point in chartPoints" :key="point.key" class="chart-point-group">
              <circle
                :cx="point.x"
                :cy="point.primaryY"
                r="5.5"
                class="chart-point chart-point--green"
                @mouseenter="hoveredPointKey = point.key"
              />
              <circle
                :cx="point.x"
                :cy="point.secondaryY"
                r="5.5"
                class="chart-point chart-point--amber"
                @mouseenter="hoveredPointKey = point.key"
              />
            </g>
          </svg>

          <div
            class="line-chart__labels"
            :style="{ gridTemplateColumns: `repeat(${Math.max(trendData.length, 1)}, minmax(0, 1fr))` }"
          >
            <span v-for="item in trendData" :key="item.key" class="line-chart__label">
              {{ item.label }}
            </span>
          </div>

          <div
            v-if="hoveredChartPoint"
            class="chart-tooltip"
            :style="{
              left: `${hoveredChartPoint.left}%`,
              top: `${hoveredChartPoint.top}%`,
            }"
          >
            <strong>{{ hoveredChartPoint.fullLabel }}</strong>
            <span>{{ activeChartMeta.primaryLabel }}：{{ formatNumber(hoveredChartPoint.primaryValue) }}</span>
            <span>{{ activeChartMeta.secondaryLabel }}：{{ formatNumber(hoveredChartPoint.secondaryValue) }}</span>
          </div>
        </div>
      </div>

      <div class="progress-panel panel-surface">
        <div class="section-head">
          <div>
            <h2>流转进度</h2>
            <p>看各环节积压和完成情况，方便判断该催哪一段链路。</p>
          </div>
          <div class="progress-tag">稳态运行</div>
        </div>

        <div class="progress-list">
          <div v-for="item in progressItems" :key="item.key" class="progress-item">
            <div class="progress-copy">
              <span>{{ item.label }}</span>
              <strong>{{ item.valueText }}</strong>
            </div>
            <div class="progress-track">
              <div class="progress-fill" :style="{ width: `${item.percent}%`, background: item.color }"></div>
            </div>
          </div>
        </div>

        <div v-if="pendingItems.length" class="pending-box">
          <div class="pending-head">
            <h3>当前重点关注</h3>
            <span>{{ pendingItems.length }} 项</span>
          </div>
          <button
            v-for="item in pendingItems"
            :key="item.key"
            type="button"
            class="pending-line"
            @click="go(item.path)"
          >
            <div class="pending-line-copy">
              <strong>{{ item.title }}</strong>
              <small>{{ item.desc }}</small>
            </div>
            <el-icon><ArrowRight /></el-icon>
          </button>
        </div>
        <div v-else class="empty-box">
          <el-icon><CircleCheckFilled /></el-icon>
          <span>当前没有待审核事项</span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import dashboardImage1 from '@/assets/dashboard/1.png'
import dashboardImage2 from '@/assets/dashboard/2.png'
import dashboardImage3 from '@/assets/dashboard/3.png'
import dashboardImage4 from '@/assets/dashboard/4.png'
import {
  ArrowRight,
  CircleCheckFilled,
  Box,
  EditPen,
  Grid,
  Link,
  Monitor,
  Van,
  User,
} from '@element-plus/icons-vue'

const router = useRouter()
const products = ref<any[]>([])
const users = ref<any[]>([])
const profileRequests = ref<any[]>([])
const invites = ref<any[]>([])
const applications = ref<any[]>([])
const activeChartTab = ref<'scan' | 'view' | 'create'>('scan')
const hoveredPointKey = ref('')

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const pendingProfileCount = computed(() => profileRequests.value.filter((item) => item.status === 'pending').length)
const pendingApplicationCount = computed(() => applications.value.filter((item) => item.status === 'pending').length)
const activeInviteCount = computed(() => invites.value.filter((item) => item.status === 'active').length)
const totalPendingCount = computed(() => pendingProfileCount.value + pendingApplicationCount.value)

const statusCount = computed(() => {
  const initial = {
    created: 0,
    farmer_filled: 0,
    farmer_done: 0,
    logistics_filled: 0,
    logistics_done: 0,
    factory_filled: 0,
    factory_done: 0,
    store_done: 0,
    completed: 0,
  }
  products.value.forEach((item) => {
    const key = item.current_status as keyof typeof initial
    if (key in initial) {
      initial[key] += 1
    }
  })
  return initial
})

const totalProductCount = computed(() => products.value.length)
const pendingAssignmentCount = computed(() => statusCount.value.created)
const circulatingProductCount = computed(() =>
  products.value.filter((item) => item.current_status !== 'created' && item.current_status !== 'completed').length
)
const completedProductCount = computed(() => statusCount.value.completed)
const totalScanCount = computed(() => products.value.reduce((sum, item) => sum + (item.scan_count || 0), 0))
const totalViewCount = computed(() => products.value.reduce((sum, item) => sum + (item.trace_view_count || 0), 0))
const totalFocusCount = computed(() => totalProductCount.value)
const completedRate = computed(() => {
  if (!totalProductCount.value) return 0
  return Math.round((completedProductCount.value / totalProductCount.value) * 100)
})

const pendingItems = computed(() => {
  const items = []
  if (pendingAssignmentCount.value) {
    items.push({
      key: 'created',
      title: `${pendingAssignmentCount.value} 个商品待下发`,
      desc: '商品已建档，还没有进入农户填写或后续流转。',
      path: '/admin/products',
    })
  }
  if (statusCount.value.farmer_filled + statusCount.value.logistics_filled + statusCount.value.factory_filled) {
    items.push({
      key: 'handoff',
      title: `${statusCount.value.farmer_filled + statusCount.value.logistics_filled + statusCount.value.factory_filled} 个商品待扫码接力`,
      desc: '有商品已经提交，正在等待下一环节扫码接单。',
      path: '/admin/products',
    })
  }
  if (pendingProfileCount.value) {
    items.push({
      key: 'profile',
      title: `${pendingProfileCount.value} 条资料审核`,
      desc: '用户资料修改申请还未处理，建议放在商品任务之后尽快清掉。',
      path: '/admin/users/profile-requests',
    })
  }
  return items
})

const summaryCards = computed(() => [
  {
    key: 'products',
    title: '商品总数',
    value: totalProductCount.value,
    unit: '件',
    caption: '进入商品管理',
    path: '/admin/products',
    icon: Box,
    tone: 'emerald',
  },
  {
    key: 'circulating',
    title: '流转中商品',
    value: circulatingProductCount.value,
    unit: '件',
    caption: '查看当前链路进度',
    path: '/admin/products',
    icon: Van,
    tone: 'amber',
  },
  {
    key: 'completed',
    title: '已完成商品',
    value: completedProductCount.value,
    unit: '件',
    caption: '查看完成链路',
    path: '/admin/blockchain',
    icon: Monitor,
    tone: 'teal',
  },
  {
    key: 'views',
    title: '扫码查看',
    value: totalViewCount.value,
    unit: '次',
    caption: '查看商品热度',
    path: '/admin/products',
    icon: Link,
    tone: 'teal',
  },
])

const quickEntries = [
  {
    key: 'products',
    title: '商品管理',
    desc: '建档、看状态、管二维码',
    path: '/admin/products',
    artClass: 'leafy',
    artIcon: Box,
    artBadge: '商品档案',
    artTitle: '建档与二维码',
    artHint: '录入、打印、分发',
    image: dashboardImage1,
    imagePosition: 'center 58%',
  },
  {
    key: 'blockchain',
    title: '区块链看板',
    desc: '查看商品链路和上链状态',
    path: '/admin/blockchain',
    artClass: 'corn',
    artIcon: Link,
    artBadge: '链路跟踪',
    artTitle: '上链与流转',
    artHint: '看节点、看哈希',
    image: dashboardImage2,
    imagePosition: 'center 52%',
  },
  {
    key: 'profile',
    title: '资料审核',
    desc: '处理资料修改申请',
    path: '/admin/users/profile-requests',
    artClass: 'tomato',
    artIcon: EditPen,
    artBadge: '资料变更',
    artTitle: '审核与回执',
    artHint: '处理修改申请',
    image: dashboardImage3,
    imagePosition: 'center 48%',
  },
  {
    key: 'onboarding',
    title: '入驻审核',
    desc: '审批外部入驻请求',
    path: '/admin/users/onboarding',
    artClass: 'pepper',
    artIcon: User,
    artBadge: '入驻申请',
    artTitle: '准入与开户',
    artHint: '外部角色审批',
    image: dashboardImage4,
    imagePosition: 'center 50%',
  },
]

const chartTabs = [
  { key: 'scan', label: '扫码热度' },
  { key: 'view', label: '查看热度' },
  { key: 'create', label: '建档节奏' },
] as const

const donutItems = computed(() => {
  return [
    { key: 'created', label: '待下发', value: pendingAssignmentCount.value, weight: Math.max(pendingAssignmentCount.value, 1), color: '#6ec3ff' },
    { key: 'circulating', label: '流转中', value: circulatingProductCount.value, weight: Math.max(circulatingProductCount.value, 1), color: '#82e6d1' },
    { key: 'store', label: '待消费者查看', value: statusCount.value.store_done, weight: Math.max(statusCount.value.store_done, 1), color: '#f4c56a' },
    { key: 'completed', label: '已完成', value: completedProductCount.value, weight: Math.max(completedProductCount.value, 1), color: '#34c98d' },
  ]
})

const donutStyle = computed(() => {
  const total = donutItems.value.reduce((sum, item) => sum + item.weight, 0)
  let offset = 0
  const parts = donutItems.value.map((item) => {
    const start = (offset / total) * 360
    offset += item.weight
    const end = (offset / total) * 360
    return `${item.color} ${start}deg ${end}deg`
  })
  return {
    background: `conic-gradient(${parts.join(', ')})`,
  }
})

const trendData = computed(() => {
  /*
   * 2026-03-19
   * 首页图表这里不再用“看起来像趋势”的假柱高。
   * 扫码/查看页签改成真实商品排行，建档节奏改成最近 7 天真实建档与更新数。
   * 这样首页不会误导人，后面如果后端补了按天访问日志接口，再把 scan/view 切回时间趋势即可。
   */
  const productsSnapshot = [...products.value]

  if (activeChartTab.value === 'scan') {
    return productsSnapshot
      .sort((a, b) => (b.scan_count || 0) - (a.scan_count || 0) || (b.trace_view_count || 0) - (a.trace_view_count || 0))
      .slice(0, 7)
      .reverse()
      .map((item, index) => ({
        key: `scan-${item.id || item.product_code || index}`,
        label: shortLabel(item.product_name || item.product_code || `商品${index + 1}`),
        fullLabel: item.product_name || item.product_code || `商品${index + 1}`,
        primaryValue: item.scan_count || 0,
        secondaryValue: item.trace_view_count || 0,
      }))
  }

  if (activeChartTab.value === 'view') {
    return productsSnapshot
      .sort((a, b) => (b.trace_view_count || 0) - (a.trace_view_count || 0) || (b.scan_count || 0) - (a.scan_count || 0))
      .slice(0, 7)
      .reverse()
      .map((item, index) => ({
        key: `view-${item.id || item.product_code || index}`,
        label: shortLabel(item.product_name || item.product_code || `商品${index + 1}`),
        fullLabel: item.product_name || item.product_code || `商品${index + 1}`,
        primaryValue: item.trace_view_count || 0,
        secondaryValue: item.scan_count || 0,
      }))
  }

  const days = Array.from({ length: 7 }, (_, index) => {
    const date = new Date()
    date.setHours(0, 0, 0, 0)
    date.setDate(date.getDate() - (6 - index))
    return date
  })

  return days.map((date, index) => {
    const dayKey = formatDayKey(date)
    const createdCount = productsSnapshot.filter((item) => formatDayKey(item.created_at) === dayKey).length
    const updatedCount = productsSnapshot.filter((item) => formatDayKey(item.updated_at) === dayKey).length
    return {
      key: `create-${dayKey}-${index}`,
      label: `${String(date.getMonth() + 1).padStart(2, '0')}/${String(date.getDate()).padStart(2, '0')}`,
      fullLabel: `${date.getMonth() + 1}月${date.getDate()}日`,
      primaryValue: createdCount,
      secondaryValue: updatedCount,
    }
  })
})

const activeChartMeta = computed(() => {
  if (activeChartTab.value === 'view') {
    return {
      primaryLabel: '查看次数',
      secondaryLabel: '扫码次数',
      description: '按商品真实查看次数排序，顺手对比对应扫码次数。',
    }
  }

  if (activeChartTab.value === 'create') {
    return {
      primaryLabel: '建档数量',
      secondaryLabel: '更新数量',
      description: '按最近 7 天真实建档和更新数看当前建档节奏。',
    }
  }

  return {
    primaryLabel: '扫码次数',
    secondaryLabel: '查看次数',
    description: '按商品真实扫码次数排序，顺手对比对应查看次数。',
  }
})

const chartLayout = {
  width: 760,
  height: 300,
  paddingX: 18,
  top: 18,
  bottom: 40,
}

const chartMaxValue = computed(() => {
  const maxValue = Math.max(...trendData.value.flatMap((item) => [item.primaryValue, item.secondaryValue]), 0)
  return Math.max(maxValue, 1)
})

const chartPoints = computed(() => {
  if (!trendData.value.length) return []

  const usableWidth = chartLayout.width - chartLayout.paddingX * 2
  const usableHeight = chartLayout.height - chartLayout.top - chartLayout.bottom
  const stepX = trendData.value.length > 1 ? usableWidth / (trendData.value.length - 1) : 0

  return trendData.value.map((item, index) => {
    const x = chartLayout.paddingX + stepX * index
    const primaryY = chartLayout.top + usableHeight - (item.primaryValue / chartMaxValue.value) * usableHeight
    const secondaryY = chartLayout.top + usableHeight - (item.secondaryValue / chartMaxValue.value) * usableHeight
    const bandWidth = trendData.value.length > 1 ? usableWidth / trendData.value.length : usableWidth

    return {
      ...item,
      x,
      primaryY,
      secondaryY,
      hitX: Math.max(chartLayout.paddingX, x - bandWidth / 2),
      hitWidth: Math.max(26, Math.min(bandWidth, chartLayout.width - chartLayout.paddingX * 2)),
      left: (x / chartLayout.width) * 100,
      top: (Math.min(primaryY, secondaryY) / chartLayout.height) * 100,
    }
  })
})

const chartPrimaryLine = computed(() => chartPoints.value.map((item) => `${item.x},${item.primaryY}`).join(' '))
const chartSecondaryLine = computed(() => chartPoints.value.map((item) => `${item.x},${item.secondaryY}`).join(' '))

const chartAxes = computed(() => {
  const usableHeight = chartLayout.height - chartLayout.top - chartLayout.bottom
  return [0, 0.5, 1].map((ratio, index) => ({
    key: `axis-${index}`,
    y: chartLayout.top + usableHeight * ratio,
  }))
})

const hoveredChartPoint = computed(() => {
  if (!hoveredPointKey.value) return null
  return chartPoints.value.find((item) => item.key === hoveredPointKey.value) || null
})

const progressItems = computed(() => {
  const totalProducts = Math.max(totalProductCount.value, 1)
  return [
    {
      key: 'created',
      label: '待农户处理',
      percent: Math.max(10, Math.round((pendingAssignmentCount.value / totalProducts) * 100)),
      valueText: `${pendingAssignmentCount.value} 件`,
      color: 'linear-gradient(90deg, #28c98b 0%, #43d6a1 100%)',
    },
    {
      key: 'farmer',
      label: '待运输接单',
      percent: Math.max(10, Math.round((statusCount.value.farmer_filled / totalProducts) * 100)),
      valueText: `${statusCount.value.farmer_filled} 件`,
      color: 'linear-gradient(90deg, #1fc98b 0%, #22b6e8 100%)',
    },
    {
      key: 'logistics',
      label: '待工厂接单',
      percent: Math.max(10, Math.round((statusCount.value.logistics_filled / totalProducts) * 100)),
      valueText: `${statusCount.value.logistics_filled} 件`,
      color: 'linear-gradient(90deg, #f0b64b 0%, #fdcf72 100%)',
    },
    {
      key: 'factory',
      label: '待商店接单',
      percent: Math.max(10, Math.round((statusCount.value.factory_filled / totalProducts) * 100)),
      valueText: `${statusCount.value.factory_filled} 件`,
      color: 'linear-gradient(90deg, #62c7ff 0%, #7de1d6 100%)',
    },
    {
      key: 'done',
      label: '已完成链路',
      percent: Math.max(10, completedRate.value),
      valueText: `${completedProductCount.value} 件`,
      color: 'linear-gradient(90deg, #22c55e 0%, #86efac 100%)',
    },
  ]
})

function formatNumber(value: number) {
  return new Intl.NumberFormat('zh-CN').format(value)
}

function shortLabel(value: string) {
  if (!value) return '-'
  return value.length > 6 ? `${value.slice(0, 6)}…` : value
}

function formatDayKey(value: string | Date | undefined | null) {
  if (!value) return ''
  const date = value instanceof Date ? value : new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

function go(path: string) {
  router.push(path)
}

async function loadAll() {
  const [productsRes, usersRes, profileRes, invitesRes, applicationsRes] = await Promise.all([
    http.get('/admin/products/list'),
    http.get('/admin/users/'),
    http.get('/admin/profile-change-requests'),
    http.get('/admin/onboarding-invites'),
    http.get('/admin/onboarding-applications'),
  ])
  products.value = productsRes.data
  users.value = usersRes.data
  profileRequests.value = profileRes.data
  invites.value = invitesRes.data
  applications.value = applicationsRes.data
}

onMounted(async () => {
  try {
    await loadAll()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '主面板加载失败')
  }
})
</script>

<style scoped>
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 22px;
  padding: 4px 0 28px;
  color: #1f2937;
}

.panel-surface {
  position: relative;
  border: 1px solid rgba(226, 232, 240, 0.9);
  border-radius: 24px;
  background:
    radial-gradient(circle at top left, rgba(73, 214, 167, 0.09), transparent 32%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(249, 251, 251, 0.98));
  box-shadow: 0 14px 40px rgba(15, 23, 42, 0.05);
}

.hover-lift {
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
  cursor: pointer;
}

.hover-lift:hover {
  transform: translateY(-4px);
  box-shadow: 0 18px 34px rgba(15, 23, 42, 0.08);
}

.overview-shell {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(260px, 0.75fr);
  gap: 18px;
  padding: 28px 30px;
}

.overview-copy h1 {
  margin: 12px 0 10px;
  font-size: 31px;
  line-height: 1.2;
  font-weight: 700;
  color: #172033;
}

.overview-copy p {
  max-width: 760px;
  margin: 0;
  color: #627083;
  font-size: 14px;
  line-height: 1.75;
}

.overview-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.84);
  border: 1px solid rgba(208, 237, 225, 0.95);
  color: #2d7a63;
  font-size: 13px;
}

.overview-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 18px;
}

.overview-tags span {
  padding: 7px 12px;
  border-radius: 999px;
  background: #f7fbf9;
  border: 1px solid #ebf2ef;
  font-size: 12px;
  color: #546273;
}

.overview-side {
  display: grid;
  gap: 14px;
}

.side-mini-card {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 112px;
  padding: 20px 22px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid #edf2f7;
}

.side-mini-card.active {
  background: linear-gradient(135deg, #27c58b 0%, #59d7aa 100%);
  color: #ffffff;
}

.side-mini-card span,
.side-mini-card small {
  font-size: 13px;
}

.side-mini-card strong {
  margin: 8px 0 6px;
  font-size: 34px;
  line-height: 1;
}

.side-mini-card small {
  color: inherit;
  opacity: 0.74;
}

.top-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.7fr) minmax(340px, 0.95fr);
  gap: 22px;
}

.metric-area {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.metric-card,
.feature-panel,
.donut-panel,
.chart-panel,
.progress-panel {
  padding: 22px;
}

.metric-card {
  flex: 1 1 0;
  min-height: 154px;
}

.metric-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
}

.metric-card.emerald { border-color: rgba(99, 221, 169, 0.42); }
.metric-card.amber { border-color: rgba(244, 195, 90, 0.42); }
.metric-card.teal { border-color: rgba(126, 226, 214, 0.42); }

.metric-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.metric-title {
  color: #69778a;
  font-size: 14px;
}

.metric-icon {
  width: 42px;
  height: 42px;
  border-radius: 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #f6faf8;
  color: #27ba82;
  font-size: 20px;
}

.metric-value-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-top: 24px;
}

.metric-value-row strong {
  font-size: 44px;
  line-height: 1;
  color: #172033;
}

.metric-unit {
  font-size: 14px;
  color: #8b97a8;
}

.metric-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 20px;
  padding-top: 14px;
  border-top: 1px dashed #e7eef2;
  color: #7b8796;
  font-size: 13px;
}

.feature-panel {
  grid-column: 1 / -1;
}

.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
}

.section-head.compact {
  margin-bottom: 18px;
}

.section-head h2 {
  margin: 0 0 6px;
  font-size: 20px;
  color: #172033;
}

.section-head p {
  margin: 0;
  color: #6d7a8c;
  font-size: 13px;
  line-height: 1.65;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.feature-item {
  appearance: none;
  border: 1px solid #edf1f4;
  border-radius: 20px;
  background: linear-gradient(180deg, #fff 0%, #fbfdfc 100%);
  padding: 18px 16px 16px;
  text-align: left;
}

.feature-item strong {
  display: block;
  margin-top: 14px;
  color: #1a2435;
  font-size: 16px;
}

.feature-item small {
  display: block;
  margin-top: 6px;
  color: #7b8798;
  line-height: 1.55;
}

.feature-art {
  position: relative;
  width: 100%;
  height: 116px;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  gap: 6px;
  padding: 14px 16px;
  border-radius: 18px;
  overflow: hidden;
  background: linear-gradient(135deg, #f3faf6 0%, #fff8e5 100%);
}

.feature-art__image,
.feature-art__overlay {
  position: absolute;
  inset: 0;
}

.feature-art__image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: var(--feature-image-position, center center);
  transform: scale(1.02);
}

.feature-art__overlay {
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.08), rgba(255, 255, 255, 0.38)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.04) 12%, rgba(255, 255, 255, 0.72) 100%);
}

.feature-art::before,
.feature-art::after {
  position: absolute;
  content: '';
}

.feature-art::before {
  right: -18px;
  top: -22px;
  width: 92px;
  height: 92px;
  border-radius: 50%;
  opacity: 0.75;
}

.feature-art::after {
  left: -18px;
  bottom: -26px;
  width: 108px;
  height: 72px;
  border-radius: 999px;
  opacity: 0.52;
}

.feature-art__badge,
.feature-art__panel,
.feature-art strong,
.feature-art small {
  position: relative;
  z-index: 1;
}

.feature-art__badge {
  align-self: flex-start;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  color: #506073;
  background: rgba(255, 255, 255, 0.76);
  border: 1px solid rgba(255, 255, 255, 0.88);
}

.feature-art__panel {
  width: 44px;
  height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 16px;
  color: #ffffff;
  box-shadow: 0 10px 20px rgba(15, 23, 42, 0.12);
  font-size: 22px;
}

.feature-art strong {
  color: #1a2435;
  font-size: 16px;
  line-height: 1.2;
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.28);
}

.feature-art small {
  color: #718094;
  font-size: 12px;
}

.feature-art.leafy::before,
.feature-art.leafy::after {
  background: linear-gradient(135deg, rgba(70, 197, 115, 0.18) 0%, rgba(47, 157, 87, 0.08) 100%);
}

.feature-art.leafy .feature-art__panel {
  background: linear-gradient(135deg, #46c573 0%, #2f9d57 100%);
}

.feature-art.corn::before {
  background: linear-gradient(135deg, rgba(255, 216, 108, 0.26) 0%, rgba(246, 184, 54, 0.1) 100%);
}

.feature-art.corn::after {
  background: linear-gradient(135deg, rgba(133, 216, 107, 0.22) 0%, rgba(78, 169, 83, 0.08) 100%);
}

.feature-art.corn .feature-art__panel {
  background: linear-gradient(135deg, #ffc94d 0%, #f0b12e 100%);
}

.feature-art.tomato::before,
.feature-art.tomato::after {
  background: linear-gradient(135deg, rgba(255, 122, 109, 0.2) 0%, rgba(237, 84, 70, 0.08) 100%);
}

.feature-art.tomato .feature-art__panel {
  background: linear-gradient(135deg, #ff7a6d 0%, #ed5446 100%);
}

.feature-art.pepper::before,
.feature-art.pepper::after {
  background: linear-gradient(135deg, rgba(255, 204, 77, 0.22) 0%, rgba(243, 158, 22, 0.08) 100%);
}

.feature-art.pepper .feature-art__panel {
  background: linear-gradient(135deg, #ffb93c 0%, #f39e16 100%);
}

.donut-wrap {
  display: grid;
  gap: 22px;
}

.donut-chart {
  position: relative;
  width: 260px;
  height: 260px;
  margin: 6px auto 0;
  border-radius: 50%;
}

.donut-chart::after {
  position: absolute;
  inset: 42px;
  content: '';
  background: linear-gradient(180deg, #ffffff 0%, #f8fbfb 100%);
  border-radius: 50%;
  box-shadow: inset 0 0 0 1px rgba(229, 236, 242, 0.9);
}

.donut-center {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.donut-center span {
  color: #7a8697;
  font-size: 13px;
}

.donut-center strong {
  margin-top: 8px;
  font-size: 40px;
  line-height: 1;
  color: #182133;
}

.legend-list {
  display: grid;
  gap: 14px;
}

.legend-item,
.legend-main {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.legend-main {
  justify-content: flex-start;
  gap: 10px;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex: 0 0 auto;
}

.legend-dot.green {
  background: #28cf91;
}

.legend-dot.amber {
  background: #ecaa34;
}

.legend-label {
  color: #5e6c7c;
  font-size: 14px;
}

.legend-item strong {
  font-size: 18px;
  color: #1b2536;
}

.bottom-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(320px, 0.95fr);
  gap: 22px;
}

.chart-tabs {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.chart-tab-btn,
.progress-tag {
  padding: 8px 14px;
  border-radius: 999px;
  border: 1px solid #e7edf1;
  background: #fbfdfd;
  color: #718093;
  font-size: 12px;
  cursor: pointer;
}

.chart-tab-btn.active,
.progress-tag {
  color: #239f73;
  border-color: rgba(39, 197, 139, 0.24);
  background: rgba(39, 197, 139, 0.08);
}

.chart-legend {
  display: flex;
  gap: 18px;
  margin-bottom: 12px;
  color: #6c7a8a;
  font-size: 13px;
}

.chart-legend span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.line-chart {
  position: relative;
  min-height: 308px;
  padding-top: 18px;
  border-top: 1px solid #edf1f4;
}

.line-chart__svg {
  width: 100%;
  height: 256px;
  overflow: visible;
}

.chart-grid-line {
  stroke: #e9eff4;
  stroke-width: 1;
}

.chart-line {
  fill: none;
  stroke-width: 3;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.chart-line--green {
  stroke: #22c98b;
}

.chart-line--amber {
  stroke: #f0b64b;
}

.chart-hover-zone {
  fill: transparent;
  cursor: pointer;
}

.chart-point {
  stroke: #ffffff;
  stroke-width: 2.5;
  cursor: pointer;
  transition: transform 0.18s ease, r 0.18s ease;
  transform-origin: center;
}

.chart-point:hover {
  transform: scale(1.08);
}

.chart-point--green {
  fill: #22c98b;
}

.chart-point--amber {
  fill: #f0b64b;
}

.line-chart__labels {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 12px;
  margin-top: 2px;
  padding: 0 6px;
}

.line-chart__label {
  text-align: center;
  color: #718094;
  font-size: 13px;
}

.chart-tooltip {
  position: absolute;
  z-index: 2;
  display: grid;
  gap: 5px;
  min-width: 138px;
  padding: 10px 12px;
  border-radius: 16px;
  border: 1px solid rgba(226, 232, 240, 0.92);
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 12px 30px rgba(15, 23, 42, 0.12);
  color: #536274;
  font-size: 12px;
  transform: translate(-50%, calc(-100% - 12px));
  pointer-events: none;
}

.chart-tooltip strong {
  color: #172033;
  font-size: 13px;
}

.progress-list {
  display: grid;
  gap: 18px;
}

.progress-item {
  display: grid;
  gap: 10px;
}

.progress-copy {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 14px;
}

.progress-copy span {
  color: #5f6d7d;
}

.progress-copy strong {
  color: #23aa79;
  font-size: 18px;
}

.progress-track {
  height: 13px;
  border-radius: 999px;
  overflow: hidden;
  background: linear-gradient(90deg, #edf6f2 0%, #f3f6f9 100%);
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
}

.pending-box {
  margin-top: 24px;
  padding: 18px;
  border-radius: 20px;
  background: linear-gradient(180deg, #fbfcfc 0%, #f7faf9 100%);
  border: 1px solid #eef2f5;
}

.pending-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.pending-head h3 {
  margin: 0;
  font-size: 16px;
  color: #192335;
}

.pending-head span {
  font-size: 12px;
  color: #6f7d8d;
}

.pending-line {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 0;
  border: 0;
  border-top: 1px dashed #e6edf0;
  background: transparent;
  text-align: left;
  color: inherit;
}

.pending-line:first-of-type {
  border-top: 0;
}

.pending-line-copy strong {
  display: block;
  color: #202a3c;
  font-size: 14px;
}

.pending-line-copy small {
  display: block;
  margin-top: 5px;
  color: #778598;
  line-height: 1.55;
}

.empty-box {
  margin-top: 24px;
  min-height: 120px;
  display: grid;
  place-items: center;
  gap: 8px;
  border-radius: 20px;
  background: #f9fcfb;
  border: 1px dashed #dbe8e2;
  color: #30b887;
}

.empty-box .el-icon {
  font-size: 26px;
}

@media (max-width: 1380px) {
  .top-grid,
  .bottom-grid,
  .overview-shell {
    grid-template-columns: 1fr;
  }

  .metric-row {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .feature-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .donut-wrap {
    grid-template-columns: minmax(240px, 280px) 1fr;
    align-items: center;
  }
}

@media (max-width: 920px) {
  .dashboard-page {
    gap: 18px;
  }

  .metric-area,
  .metric-row,
  .feature-grid,
  .donut-wrap {
    grid-template-columns: 1fr;
  }

  .overview-shell,
  .metric-card,
  .feature-panel,
  .donut-panel,
  .chart-panel,
  .progress-panel {
    padding: 18px;
  }

  .line-chart {
    overflow-x: auto;
  }

  .line-chart::-webkit-scrollbar {
    height: 6px;
  }

  .line-chart::-webkit-scrollbar-thumb {
    background: rgba(148, 163, 184, 0.35);
    border-radius: 999px;
  }
}
</style>
