<template>
  <div class="min-h-screen bg-[#f4f7f1] px-6 py-10">
    <div class="mx-auto max-w-3xl">
      <div class="rounded-[28px] bg-white p-8 shadow-[0_20px_60px_rgba(38,68,44,0.08)]">
        <div class="mb-6 inline-flex rounded-full bg-[#e8f3e9] px-4 py-2 text-sm font-medium text-[#2c6a3f]">
          移动端入口说明
        </div>
        <h1 class="text-3xl font-semibold tracking-[0.02em] text-[#1d3121]">非管理员角色请使用 uniapp 端</h1>
        <p class="mt-3 max-w-2xl text-sm leading-7 text-[#5a6b5f]">
          当前 Web 管理端只保留管理员能力。农户、运输方、工厂、商店请在 uniapp 中完成扫码、拍照上传、提交上链等现场操作，
          这样更符合移动场景，也方便后续接入原生扫码和相机能力。
        </p>

        <div class="mt-8 grid gap-4 md:grid-cols-2">
          <div class="rounded-2xl border border-[#e5efe3] bg-[#fbfdf9] p-5">
            <div class="text-sm font-semibold text-[#1d3121]">管理员 Web 端</div>
            <p class="mt-2 text-sm leading-6 text-[#617064]">
              用于商品模板创建、用户管理、商品下发、链路巡检和操作日志审计。
            </p>
          </div>
          <div class="rounded-2xl border border-[#e5efe3] bg-[#fbfdf9] p-5">
            <div class="text-sm font-semibold text-[#1d3121]">业务角色 uniapp 端</div>
            <p class="mt-2 text-sm leading-6 text-[#617064]">
              用于扫码识别、表单填写、图片上传、二维码交接和个人任务查看。
            </p>
          </div>
        </div>

        <div class="mt-8 rounded-2xl bg-[#1f3a29] p-6 text-white">
          <div class="text-base font-semibold">默认开发地址</div>
          <div class="mt-3 space-y-2 text-sm text-white/80">
            <p>管理端：`frontend/admin`</p>
            <p>uniapp 端：`frontend/uniapp`</p>
            <p>后端二维码落地地址可通过环境变量 `MOBILE_SCAN_BASE_URL`、`CONSUMER_TRACE_BASE_URL` 调整。</p>
          </div>
        </div>

        <div class="mt-8 flex flex-wrap gap-3">
          <el-button type="primary" @click="goLogin">返回登录</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

function goLogin() {
  localStorage.removeItem('admin_token')
  router.replace('/login')
}
</script>
