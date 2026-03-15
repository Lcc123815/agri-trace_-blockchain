<template>
  <div class="page-wrap">
    <div class="page-head">
      <div>
        <h1>区块链看板</h1>
        <p>把区块、流转环节、扫码次数和溯源查看次数放到一个页面里看。</p>
      </div>
    </div>

    <div class="summary-grid">
      <div class="summary-card">
        <span>区块总数</span>
        <strong>{{ overview.summary.block_count }}</strong>
      </div>
      <div class="summary-card">
        <span>商品总数</span>
        <strong>{{ overview.summary.product_count }}</strong>
      </div>
      <div class="summary-card accent">
        <span>扫码次数</span>
        <strong>{{ overview.summary.scan_count }}</strong>
      </div>
      <div class="summary-card accent">
        <span>溯源查看次数</span>
        <strong>{{ overview.summary.trace_view_count }}</strong>
      </div>
    </div>

    <div class="content-grid">
      <el-card shadow="never" class="panel-card product-chain-panel">
        <template #header>
          <div class="panel-head">
            <span>商品链路看板</span>
            <el-tag type="success" effect="plain">按商品查看</el-tag>
          </div>
        </template>

        <div class="product-chain-list">
          <div v-for="item in overview.product_chains" :key="item.product_code" class="product-chain-card">
            <div class="product-chain-card__head">
              <div>
                <strong>{{ item.product_name }}</strong>
                <p>{{ item.product_code }}<span v-if="item.category"> · {{ item.category }}</span></p>
              </div>
              <div class="product-chain-card__meta">
                <span>{{ getStatusLabel(item.current_status) }}</span>
                <small>扫码 {{ item.scan_count }} / 查看 {{ item.trace_view_count }}</small>
              </div>
            </div>

            <div class="product-stage-flow">
              <div v-for="stage in item.stages" :key="stage.id" class="product-stage-node">
                <div class="product-stage-node__badge">{{ getStageShortLabel(stage.stage_type) }}</div>
                <div class="product-stage-node__body">
                  <strong>{{ getStageLabel(stage.stage_type) }}</strong>
                  <p>{{ stage.operator_name }}<span v-if="stage.operator_company"> · {{ stage.operator_company }}</span></p>
                  <p>{{ formatTime(stage.created_at) }}</p>
                  <code>{{ shortenHash(stage.block_hash) }}</code>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <el-card shadow="never" class="panel-card">
        <template #header>
          <div class="panel-head">
            <span>最近区块</span>
            <el-tag type="success" effect="plain">链上记录</el-tag>
          </div>
        </template>
        <div class="block-chain">
          <div v-for="block in overview.blocks" :key="block.id" class="block-item">
            <div class="block-badge">#{{ block.block_index }}</div>
            <div class="block-body">
              <strong>{{ getStageLabel(block.stage_type) }} · {{ block.product_code }}</strong>
              <p>{{ formatTime(block.timestamp) }}</p>
              <div class="hash-row">
                <span>当前哈希</span>
                <code>{{ shortenHash(block.hash) }}</code>
              </div>
              <div class="hash-row">
                <span>上一个</span>
                <code>{{ shortenHash(block.previous_hash) }}</code>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <div class="right-panels">
        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="panel-head">
              <span>商品热度</span>
              <el-tag type="warning" effect="plain">扫码 / 查看</el-tag>
            </div>
          </template>
          <el-table :data="overview.products" size="small">
            <el-table-column prop="product_name" label="商品" min-width="130" />
            <el-table-column label="状态" width="110">
              <template #default="{ row }">
                {{ getStatusLabel(row.current_status) }}
              </template>
            </el-table-column>
            <el-table-column prop="scan_count" label="扫码" width="70" />
            <el-table-column prop="trace_view_count" label="查看" width="70" />
          </el-table>
        </el-card>

        <el-card shadow="never" class="panel-card">
          <template #header>
            <div class="panel-head">
              <span>最近上链环节</span>
              <el-tag effect="plain">流转进度</el-tag>
            </div>
          </template>
          <div class="stage-list">
            <div v-for="stage in overview.recent_stages" :key="stage.id" class="stage-item">
              <div>
                <strong>{{ getStageLabel(stage.stage_type) }} · {{ stage.operator_name }}</strong>
                <p>{{ stage.product_code }} · {{ formatTime(stage.created_at) }}</p>
              </div>
              <code>{{ shortenHash(stage.block_hash) }}</code>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

const overview = ref({
  summary: {
    block_count: 0,
    product_count: 0,
    stage_count: 0,
    scan_count: 0,
    trace_view_count: 0,
  },
  blocks: [] as any[],
  products: [] as any[],
  recent_stages: [] as any[],
  product_chains: [] as any[],
})

function getStageLabel(stage: string) {
  const map: Record<string, string> = {
    admin_create: '管理员创建',
    farmer: '农户',
    logistics: '运输',
    factory: '工厂',
    store: '商店',
  }
  return map[stage] || stage
}

function getStageShortLabel(stage: string) {
  const map: Record<string, string> = {
    admin_create: '建档',
    farmer: '农户',
    logistics: '运输',
    factory: '工厂',
    store: '商店',
  }
  return map[stage] || '环节'
}

function getStatusLabel(status: string) {
  const map: Record<string, string> = {
    created: '待农户',
    farmer_filled: '等运输扫码',
    farmer_done: '运输处理中',
    logistics_filled: '等工厂扫码',
    logistics_done: '工厂处理中',
    factory_filled: '等商店扫码',
    factory_done: '商店处理中',
    completed: '已完成',
  }
  return map[status] || status
}

function shortenHash(hash?: string) {
  if (!hash) return '-'
  if (hash.length <= 18) return hash
  return `${hash.slice(0, 10)}...${hash.slice(-6)}`
}

function formatTime(value?: string) {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  const pad = (num: number) => String(num).padStart(2, '0')
  return `${date.getMonth() + 1}-${date.getDate()} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

async function loadOverview() {
  const res = await http.get('/admin/blockchain/overview')
  overview.value = res.data
}

onMounted(async () => {
  try {
    await loadOverview()
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '区块链数据加载失败')
  }
})
</script>

<style scoped>
.page-wrap {
  display: grid;
  gap: 16px;
  padding: 20px;
}

.page-head h1 {
  margin: 0;
  font-size: 28px;
  color: #24332c;
}

.page-head p {
  margin: 8px 0 0;
  color: #7d8e87;
  font-size: 13px;
}

.summary-grid,
.content-grid {
  display: grid;
  gap: 16px;
}

.summary-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.summary-card,
.panel-card {
  border: 1px solid #e5efea;
  border-radius: 24px;
  background: #ffffff;
}

.summary-card {
  padding: 18px 20px;
}

.summary-card span {
  color: #83958d;
  font-size: 12px;
}

.summary-card strong {
  display: block;
  margin-top: 10px;
  color: #22322b;
  font-size: 30px;
}

.summary-card.accent {
  background: linear-gradient(135deg, #fbfdf8 0%, #f4faf7 100%);
}

.content-grid {
  grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
}

.right-panels {
  display: grid;
  gap: 16px;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.block-chain,
.stage-list,
.product-chain-list {
  display: grid;
  gap: 12px;
}

.product-chain-panel {
  grid-column: 1 / -1;
}

.product-chain-card {
  padding: 16px;
  border-radius: 20px;
  background: linear-gradient(180deg, #fcfefc 0%, #f6faf7 100%);
  border: 1px solid #e6efea;
}

.product-chain-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.product-chain-card__head strong {
  color: #24332c;
  font-size: 16px;
}

.product-chain-card__head p,
.product-chain-card__meta small {
  margin: 6px 0 0;
  color: #7d8e87;
  font-size: 12px;
}

.product-chain-card__meta {
  text-align: right;
}

.product-chain-card__meta span {
  display: inline-flex;
  padding: 6px 10px;
  border-radius: 999px;
  background: #eef7f1;
  color: #2d6b56;
  font-size: 12px;
  font-weight: 600;
}

.product-stage-flow {
  display: grid;
  gap: 10px;
}

.product-stage-node {
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr);
  gap: 12px;
  align-items: center;
  padding: 12px;
  border-radius: 18px;
  background: #fff;
  border: 1px solid #eaf1ed;
}

.product-stage-node__badge {
  display: grid;
  place-items: center;
  min-height: 48px;
  border-radius: 14px;
  background: linear-gradient(135deg, #e6f4ec 0%, #eaf2ff 100%);
  color: #2b6553;
  font-size: 13px;
  font-weight: 700;
}

.product-stage-node__body strong {
  color: #24332c;
  font-size: 14px;
}

.product-stage-node__body p {
  margin: 4px 0 0;
  color: #82938b;
  font-size: 12px;
}

.product-stage-node__body code {
  display: inline-block;
  margin-top: 6px;
}

.block-item,
.stage-item {
  display: grid;
  gap: 10px;
  padding: 14px;
  border-radius: 18px;
  background: #f7faf8;
}

.block-item {
  grid-template-columns: 74px minmax(0, 1fr);
}

.block-badge {
  display: grid;
  place-items: center;
  border-radius: 16px;
  background: linear-gradient(135deg, #e6f4ec 0%, #eaf2ff 100%);
  color: #2b6553;
  font-weight: 700;
}

.block-body strong,
.stage-item strong {
  color: #24332c;
  font-size: 14px;
}

.block-body p,
.stage-item p {
  margin: 4px 0 0;
  color: #82938b;
  font-size: 12px;
}

.hash-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 8px;
  color: #7d8e87;
  font-size: 12px;
}

code {
  color: #50645a;
  font-size: 12px;
}

@media (max-width: 1100px) {
  .summary-grid,
  .content-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .summary-grid,
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
