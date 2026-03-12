<template>
  <div class="p-6 bg-gray-50 min-h-screen">
    <div class="mb-6">
      <h1 class="text-3xl font-bold text-gray-800">我的任务</h1>
      <p class="text-gray-500 mt-1">查看我处理的入库任务</p>
    </div>

    <el-card shadow="never">
      <el-table :data="completedTasks" v-loading="loading" stripe>
        <el-table-column prop="product_code" label="商品编号" width="200" />
        <el-table-column prop="product_name" label="商品名称" width="150" />
        <el-table-column prop="category" label="类别" width="100" />
        <el-table-column label="完成时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.completed_at) }}
          </template>
        </el-table-column>
        <el-table-column label="当前进度" width="150">
          <template #default="{ row }">
            <el-tag type="success">已完成</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row.product_code)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-if="completedTasks.length === 0" class="text-center py-8 text-gray-400">
        暂无已完成任务
      </div>
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="任务详情" width="800px">
      <div v-if="detailData">
        <el-descriptions title="商品信息" :column="2" border>
          <el-descriptions-item label="商品编号">{{ detailData.product.product_code }}</el-descriptions-item>
          <el-descriptions-item label="商品名称">{{ detailData.product.product_name }}</el-descriptions-item>
          <el-descriptions-item label="类别">{{ detailData.product.category || '-' }}</el-descriptions-item>
          <el-descriptions-item label="当前状态">
            <el-tag type="success">已完成</el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <div class="mt-6">
          <h3 class="text-lg font-bold mb-4">完整溯源链</h3>
          <el-timeline v-if="detailData.stages && detailData.stages.length > 0">
            <el-timeline-item
              v-for="stage in detailData.stages"
              :key="stage.stage_type"
              :timestamp="formatDate(stage.created_at)"
              placement="top"
            >
              <el-card>
                <h4 class="font-bold">{{ getStageTitle(stage.stage_type) }}</h4>
                <p class="text-sm text-gray-600 mt-1">
                  操作人：{{ stage.operator_name }}
                  <span v-if="stage.operator_company"> ({{ stage.operator_company }})</span>
                </p>
                <div class="mt-2 text-sm bg-gray-50 p-3 rounded">
                  <div v-for="(value, key) in stage.stage_data" :key="key">
                    <span class="font-medium">{{ key }}:</span> {{ value }}
                  </div>
                </div>
                <div v-if="stage.images && stage.images.length > 0" class="mt-2">
                  <p class="text-xs text-gray-600 mb-1">现场照片：</p>
                  <div class="flex gap-1 flex-wrap">
                    <el-image
                      v-for="(img, imgIdx) in stage.images"
                      :key="imgIdx"
                      :src="getResourceUrl(img)"
                      :preview-src-list="stage.images.map((i: string) => getResourceUrl(i))"
                      fit="cover"
                      class="w-16 h-16 rounded border"
                    />
                  </div>
                </div>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import { getResourceUrl } from '@/config'

const loading = ref(false)
const completedTasks = ref<any[]>([])
const showDetailDialog = ref(false)
const detailData = ref<any>(null)

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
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

async function loadTasks() {
  loading.value = true
  try {
    const res = await http.get('/store/completed-tasks')
    completedTasks.value = res.data
  } catch (e: any) {
    ElMessage.error('加载任务失败')
  } finally {
    loading.value = false
  }
}

async function viewDetail(productCode: string) {
  try {
    const res = await http.get(`/trace/scan/${productCode}`)
    detailData.value = {
      product: res.data,
      stages: res.data.upstream_stages || []
    }
    showDetailDialog.value = true
  } catch (e: any) {
    ElMessage.error('加载详情失败')
  }
}

onMounted(() => {
  loadTasks()
})
</script>
