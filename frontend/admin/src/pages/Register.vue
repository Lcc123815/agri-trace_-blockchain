<template>
  <main class="register-shell">
    <section class="register-card">
      <h1>账号注册</h1>
      <p class="register-description">填写账号信息</p>

      <el-form :model="form" label-position="top" @submit.prevent>
        <el-form-item label="账号">
          <el-input v-model="form.username" placeholder="请输入账号" autocomplete="username" size="large" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.realName" placeholder="请输入姓名" autocomplete="name" size="large" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.phone" placeholder="请输入联系电话" autocomplete="tel" type="tel" size="large" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" placeholder="请设置密码" type="password" autocomplete="new-password" show-password size="large" />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="form.confirmPassword" placeholder="请再次输入密码" type="password" autocomplete="new-password" show-password size="large" />
        </el-form-item>
      </el-form>

      <el-alert title="注册提交功能暂未开放，请联系管理员开通账号。" type="info" :closable="false" show-icon />
      <p class="register-login">已有账号？<router-link to="/login">返回登录</router-link></p>
    </section>
  </main>
</template>

<script setup lang="ts">
import { reactive } from 'vue'

const form = reactive({
  username: '',
  realName: '',
  phone: '',
  password: '',
  confirmPassword: '',
})
</script>

<style scoped>
.register-shell {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px 20px;
  background: linear-gradient(135deg, #edf8f1 0%, #fbfdfb 100%);
}

.register-card {
  width: 100%;
  max-width: 460px;
  padding: 32px;
  border: 1px solid #e4eee8;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 16px 48px rgba(43, 138, 102, 0.08);
}

h1 {
  margin: 0;
  color: #1e293b;
  font-size: 26px;
  font-weight: 700;
}

.register-description {
  margin: 8px 0 24px;
  color: #64748b;
}

.register-login {
  margin: 24px 0 0;
  text-align: center;
  color: #64748b;
  font-size: 14px;
}

.register-login a {
  color: #39a77c;
}

.register-login a:hover {
  text-decoration: underline;
}
</style>
